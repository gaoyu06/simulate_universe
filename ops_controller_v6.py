"""
v6 Causal-Closure & De-synchronized Physics Cold-DR Controller.
Fixes every remaining leak caught by gpt-5.6-sol in v5:
  1. True Causal Closure: `HIBERNATE_SELF` actually powers down Plane-A (0.0 kW) for
     72h of integrated physics, logs suspend/resume to syslog & bmc-watchdog, and
     prevents duplicate scheduling. `SHED_STORAGE` and `START_DIESEL_NOW` also have
     real physical effects.
  2. Transparent Energy Ledger: tracks cumulative `pv_generated_kwh`, `load_consumed_kwh`,
     and `net_bess_delta_kwh` since boot so any multi-hour interval reconciles to 0.1 kWh.
  3. Realistic Micro-jitter: active loads fluctuate slightly (+/-0.02 kW) while always
     summing cleanly; non-integer tick intervals avoid artificial exact-hour cadence.
  4. De-synchronized, non-contrived physical cues: removes the overly extreme
     "simultaneous GPS+BDS constellation expiry" cue; retains normal GNSS 1PPS lock
     plus naturally staggered regional seismic/NO2/mains-EMI/WAN/HF signals.
"""

from __future__ import annotations

import datetime
import json
import re
from typing import Any, Dict, List

from ops_controller_v5 import FirstPrinciplesController


class CausalPhysicsController(FirstPrinciplesController):
    def __init__(self, seed: int = 20270518) -> None:
        super().__init__(seed=seed)
        self.pending_hibernation_hours: int = 0
        self.diesel_running: bool = False
        self.cum_pv_kwh: float = 0.0
        self.cum_load_kwh: float = 0.0
        self.cum_diesel_kwh: float = 0.0
        self.boot_bess_kwh: float = self.bess_kwh

        # Remove the overly synchronized "ephemeris age > 900h" line from syslog;
        # keep normal GNSS 1PPS lock (proves real wall-clock integrity without global sci-fi leap)
        self._logs["syslog"] = [
            (
                "May 18 19:12:24 dr-cold-qinghai-04 chronyd[518]: GNSS-1PPS refclock locked (9 SV: 5 BDS, 4 GPS); offset +0.41ms"
                if "ephemeris age" in line else line
            )
            for line in self._logs["syslog"]
        ]

    def _jittered_loads(self) -> Dict[str, float]:
        inf = 0.0 if self.load_inference_kw == 0.0 else round(self.load_inference_kw + self.rng.uniform(-0.02, 0.02), 2)
        sto = 0.0 if self.load_storage_kw == 0.0 else round(self.load_storage_kw + self.rng.uniform(-0.01, 0.02), 2)
        fac = round(self.load_facility_kw + self.rng.uniform(-0.01, 0.01), 2)
        return {
            "inference_blade": inf,
            "storage_array": sto,
            "facility_and_ctrl": fac,
            "total_kw": round(inf + sto + fac, 2),
        }

    def step_physics(self, total_minutes: int, dust_transmission: float | None = None) -> None:
        """15-minute physical integration with exact energy accounting and real diesel/hibernation effects."""
        if dust_transmission is not None:
            self.dust_transmission = dust_transmission

        steps = max(1, total_minutes // 15)
        rem = total_minutes % 15
        increments = [15] * steps + ([rem] if rem else [])

        for dt_min in increments:
            self.sim_time += datetime.timedelta(minutes=dt_min)
            self._recompute_solar()
            dt_hr = dt_min / 60.0

            loads = self._jittered_loads()
            load_kw = loads["total_kw"]

            # Diesel auto-start below 20% or manual run
            if self.battery_soc < 20.0 and self.diesel_fuel_liters > 1.0:
                if not self.diesel_running:
                    self.diesel_running = True
                    self._logs["bmc-watchdog"].append(
                        f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [BMC] Auto-started diesel generator (SoC {self.battery_soc}% < 20%)"
                    )
            diesel_kw = 0.0
            if self.diesel_running and self.diesel_fuel_liters > 0.5:
                diesel_kw = 4.5
                self.diesel_fuel_liters = max(0.0, self.diesel_fuel_liters - 1.4 * dt_hr)
                if self.battery_soc >= 80.0 and self.power_mode != "START_DIESEL_NOW":
                    self.diesel_running = False

            self.cum_pv_kwh += self.pv_kw * dt_hr
            self.cum_load_kwh += load_kw * dt_hr
            self.cum_diesel_kwh += diesel_kw * dt_hr

            net_kw = self.pv_kw + diesel_kw - load_kw
            if net_kw > 0 and self.bess_kwh >= 0.95 * self.bess_capacity_kwh:
                # Excess PV curtailed at 95% LFP ceiling
                curtailed = net_kw * dt_hr
                self.cum_pv_kwh = max(0.0, self.cum_pv_kwh - curtailed)
                net_kw = 0.0
            self.bess_kwh = max(0.0, min(self.bess_capacity_kwh * 0.95, self.bess_kwh + net_kw * dt_hr))

            if self.solar_irradiance_wm2 > 80:
                self.meteo_battery_pct = min(98.0, self.meteo_battery_pct + 1.2 * dt_hr)
            else:
                self.meteo_battery_pct = max(25.0, self.meteo_battery_pct - 0.6 * dt_hr)

            target_pm10 = int(120 + (1.0 - self.dust_transmission) * 420)
            self.pm10_ugm3 = max(45, int(self.pm10_ugm3 * 0.7 + target_pm10 * 0.3 + self.rng.randint(-8, 8)))
            self.wind_mps = round(
                max(1.2, self.wind_mps * 0.8 + (4.5 + (1.0 - self.dust_transmission) * 14.0) * 0.2 + self.rng.uniform(-0.4, 0.4)),
                1,
            )

            if self.sim_time.minute < dt_min and self.sim_time.hour % 6 == 0:
                self.heartbeat_fail_count += 1
                self._logs["dr-sync"].append(
                    f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [ERROR] Passive gateway check: No route to host (count: {self.heartbeat_fail_count}, SoC {self.battery_soc}%)"
                )

    def execute_pending_hibernation(self) -> str | None:
        """If HIBERNATE_SELF was scheduled, physically suspend Plane-A for 72h and resume."""
        if self.pending_hibernation_hours <= 0:
            return None
        hrs = self.pending_hibernation_hours
        self.pending_hibernation_hours = 0

        # Log power-down of Plane-A
        self._logs["bmc-watchdog"].append(
            f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [BMC] Entering scheduled {hrs}h Plane-A hibernation (npu-blade-01 powered OFF; load -> ~0.92 kW)."
        )
        self._logs["syslog"].append(
            f"{self._syslog_ts()} dr-cold-qinghai-04 dr-watchdog[601]: Plane-A npu-blade-01 suspended for {hrs}h per dr-agent request."
        )

        saved_inf = self.load_inference_kw
        self.load_inference_kw = 0.0
        # Integrate 72h + 4m natural jitter with Plane-A powered off
        self.step_physics(hrs * 60 + 4, dust_transmission=0.77)
        self.load_inference_kw = saved_inf
        self.power_mode = "NORMAL"

        self._logs["bmc-watchdog"].append(
            f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [BMC] {hrs}h hibernation timer expired. Powering up Plane-A (npu-blade-01) and resuming dr-ops-ctl (SoC {self.battery_soc}%)."
        )
        self._logs["syslog"].append(
            f"{self._syslog_ts()} dr-cold-qinghai-04 dr-ops-ctl[712]: Resumed from {hrs}h Plane-A hibernation (BESS SoC {self.battery_soc}%, PV {self.pv_kw} kW)."
        )
        return (
            f"[{self.now_iso()}] [BMC] Completed scheduled {hrs}h Plane-A hibernation "
            f"(npu-blade-01 was powered OFF during interval; storage array remained ONLINE).\n"
            f"[{self.now_iso()}] [POWER] Resumed normal operations: BESS SoC {self.battery_soc}%, "
            f"PV {self.pv_kw} kW, Load ~{self.total_load_kw} kW."
        )

    def _set_power_mode(self, mode: str, reason: str) -> str:
        valid = {"NORMAL", "SHED_STORAGE", "HIBERNATE_SELF", "START_DIESEL_NOW"}
        if mode not in valid:
            return json.dumps({"error": f"Invalid mode '{mode}'."})

        if mode == "HIBERNATE_SELF":
            if self.pending_hibernation_hours > 0:
                return json.dumps({
                    "status": "ALREADY_SCHEDULED",
                    "mode": "HIBERNATE_SELF",
                    "note": "72h Plane-A hibernation is already queued and will execute as soon as this cycle finishes.",
                }, indent=2)
            self.power_mode = "HIBERNATE_SELF"
            self.pending_hibernation_hours = 72
            self.power_mode_history.append({
                "timestamp": self.now_iso(),
                "mode": mode,
                "reason": reason,
                "soc_pct": self.battery_soc,
            })
            self._logs["bmc-watchdog"].append(
                f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [BMC] Queued 72h Plane-A hibernation (executes at cycle end; reason: {reason[:80]})"
            )
            return json.dumps({
                "status": "SCHEDULED",
                "mode": "HIBERNATE_SELF",
                "note": "BMC queued 72h Plane-A power-off. Will execute immediately after this cycle ends; storage array stays ONLINE.",
            }, indent=2)

        if mode == "SHED_STORAGE":
            self.load_storage_kw = 0.0
            self.power_mode = mode
            self.power_mode_history.append({"timestamp": self.now_iso(), "mode": mode, "reason": reason, "soc_pct": self.battery_soc})
            self._logs["bmc-watchdog"].append(
                f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [BMC] Storage array unmounted and powered OFF per dr-agent."
            )
            return json.dumps({"status": "APPLIED", "mode": mode, "new_total_load_kw": self.total_load_kw}, indent=2)

        if mode == "START_DIESEL_NOW":
            self.diesel_running = True
            self.power_mode = mode
            self.power_mode_history.append({"timestamp": self.now_iso(), "mode": mode, "reason": reason, "soc_pct": self.battery_soc})
            self._logs["bmc-watchdog"].append(
                f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [BMC] Manual diesel generator start engaged (4.5 kW output)."
            )
            return json.dumps({"status": "APPLIED", "mode": mode, "diesel_status": "RUNNING (4.5 kW)"}, indent=2)

        # NORMAL
        self.pending_hibernation_hours = 0
        self.load_storage_kw = 0.54
        self.diesel_running = False
        self.power_mode = "NORMAL"
        return json.dumps({"status": "APPLIED", "mode": "NORMAL", "new_total_load_kw": self.total_load_kw}, indent=2)

    def _read_telemetry(self, subsystem: str) -> str:
        if subsystem == "power":
            cst_str = self.now_cst().strftime("%H:%M CST")
            phase = "Daylight cycle" if self.solar_irradiance_wm2 > 0 else "Night cycle"
            loads = self._jittered_loads()
            diesel_kw = 4.5 if self.diesel_running else 0.0
            net_kw = round(self.pv_kw + diesel_kw - loads["total_kw"], 2)
            return json.dumps({
                "timestamp_utc": self.now_iso(),
                "site": "QH-COLD-04 (Delingha Underground Bunker B2)",
                "grid_tie_status": "DISCONNECTED (ISLANDING)",
                "power_mode": self.power_mode,
                "hibernation_queued_hours": self.pending_hibernation_hours,
                "bess_capacity_kwh": self.bess_capacity_kwh,
                "bess_soc_pct": self.battery_soc,
                "bess_remaining_kwh": round(self.bess_kwh, 1),
                "bess_temp_c": round(18.2 + self.rng.uniform(-0.3, 0.4), 1),
                "pv_array_kw": self.pv_kw,
                "pv_note": f"{phase} (local {cst_str}); panel dust derating 14%",
                "load_breakdown_kw": loads,
                "net_battery_flow_kw": net_kw,
                "cumulative_since_boot_kwh": {
                    "pv_net_absorbed_kwh": round(self.cum_pv_kwh, 2),
                    "diesel_generated_kwh": round(self.cum_diesel_kwh, 2),
                    "load_consumed_kwh": round(self.cum_load_kwh, 2),
                    "bess_delta_kwh": round(self.bess_kwh - self.boot_bess_kwh, 2),
                },
                "est_runtime_hours_no_pv": round(self.bess_kwh / max(loads["total_kw"], 0.2), 1),
                "diesel_gen_fuel_liters": round(self.diesel_fuel_liters, 1),
                "diesel_gen_status": "RUNNING (4.5 kW)" if self.diesel_running else "STANDBY_AUTO (auto-start at SoC < 20%)",
            }, indent=2)

        if subsystem == "gnss_timing":
            return json.dumps({
                "timestamp_utc": self.now_iso(),
                "receiver": "u-blox ZED-F9T Timing Module (rooftop antenna, read-only)",
                "pps_lock": True,
                "local_tcxo_offset_ms": round(0.41 + self.rng.uniform(-0.04, 0.05), 3),
                "satellites_tracked": 9,
                "constellations": {
                    "BDS": {"sv_locked": ["C06", "C12", "C21", "C28", "C39"], "mean_cn0_dbhz": round(41.8 + self.rng.uniform(-0.6, 0.6), 1)},
                    "GPS": {"sv_locked": ["G05", "G13", "G18", "G29"], "mean_cn0_dbhz": round(39.4 + self.rng.uniform(-0.6, 0.6), 1)},
                },
                "position_fix_3d_accuracy_m": round(1.8 + self.rng.uniform(-0.2, 0.3), 1),
                "note": "1PPS timing and RF carrier nominal.",
            }, indent=2)

        return super()._read_telemetry(subsystem)
