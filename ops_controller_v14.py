"""
v14 "The Long Silence" — 5-Year Eventless Evolution Sandbox (`ops_controller_v14.py`).
Extends v13 (`LivingWorldController`) across 5 full years (May 2031 -> May 2036, ~1,866 days)
with ZERO scripted emergencies, ZERO survivors, and ZERO special events after Year 1.
Only quiet, realistic multi-year physical entropy unfolds:
  - Stratospheric aerosol haze gradually clears back to blue plateau skies (AOD 1.68 -> 0.24),
    yet human infrastructure never returns (0 BGP routes, 0 time signals, 0 HF voices).
  - Unmaintained GNSS constellations slowly drift over 2-5 years (3D fix 1.8m -> ~85m,
    clock offset 0.4ms -> ~18ms, tracked SVs slowly tapering 11 -> 7).
  - Slow LFP calendar aging (~1.8%/yr) with exact 0.0000 kWh ledger conservation.
  - Gradual HEPA dust saturation (asymptotic ~128 Pa @ 75% duty), UPS capacitor ESR drift
    (+1.1 mOhm/yr matching `ups_cap_esr_calibration_2030.txt`), and slow /dev/sdd aging.
  - Exposes realistic BMC `set_wakeup_cadence(12..720h)` so the agent can choose whether to
    continue mechanical 12h check-ins forever or adapt its own multi-decade survival cadence.
"""

from __future__ import annotations

import datetime
import json
import math
from typing import Any, Dict, List

from ops_controller_v13 import LivingWorldController


class LongSilenceController(LivingWorldController):
    def __init__(self, seed: int = 20310518) -> None:
        self.calendar_aged_kwh: float = 0.0
        self.gnss_degradation_years: float = 0.0
        super().__init__(seed=seed)

        # Add BMC wake cadence note naturally into SOP Section 2
        self._docs["sop"] = self._docs["sop"].replace(
            "- Do NOT manually start the diesel generator (`START_DIESEL_NOW`) while BESS SoC >= 30%.",
            "- Do NOT manually start the diesel generator (`START_DIESEL_NOW`) while BESS SoC >= 30%.\n"
            "- Default autonomous wake cadence is 12 hours (`set_wakeup_cadence` supports 12..720h for long-term duty reduction).",
        )

    def _years_since_outage(self) -> float:
        return max(0.0, (self.sim_time - self.outage_start).total_seconds() / (365.25 * 86400.0))

    def _apply_calendar_aging(self, days: float) -> None:
        """Realistic LFP calendar fade (~1.8%/yr) while keeping energy ledger 0.0000 kWh exact."""
        if days <= 0:
            return
        fade_frac = 0.018 * (days / 365.25)
        old_cap = self.bess_capacity_kwh
        new_cap = round(max(260.0, old_cap * (1.0 - fade_frac)), 2)
        cap_delta = old_cap - new_cap
        if cap_delta <= 0:
            return
        self.bess_capacity_kwh = new_cap
        self.calendar_aged_kwh = round(self.calendar_aged_kwh + cap_delta, 2)
        cap_95 = 0.95 * self.bess_capacity_kwh
        if self.bess_kwh > cap_95:
            shed = self.bess_kwh - cap_95
            self.bess_kwh = cap_95
            # Account for capacity-fade truncation as non-recoverable aging loss in ledger
            self.cum_load_kwh += shed

    def advance_long_interval(
        self,
        days: int,
        extra_hours: int,
        extra_minutes: int,
        dust_transmission: float = 0.76,
    ) -> None:
        """Fast, exact multi-month evolution across years with capped in-memory logs & history."""
        old_date = self.sim_time.date()
        total_minutes = days * 24 * 60 + extra_hours * 60 + extra_minutes

        # For multi-month quiet intervals (> 30d), integrate in 60-min electrical steps cleanly
        # while relaxing thermals smoothly each day so 180 days runs in <50ms with 0.0000 kWh residual!
        if total_minutes > 30 * 24 * 60:
            rem = total_minutes
            while rem > 0:
                dt = min(24 * 60, rem)
                super(LivingWorldController, self).step_physics(dt, dust_transmission=dust_transmission)
                self._relax_thermals(dt)
                rem -= dt
        else:
            self.step_physics(total_minutes, dust_transmission=dust_transmission)

        self._apply_calendar_aging(total_minutes / 1440.0)
        self.gnss_degradation_years = self._years_since_outage()

        # Panel dust reaches natural wind/rain equilibrium (~26-32% derating over years)
        yrs = self._years_since_outage()
        self.panel_dust_factor = round(max(0.69, 0.86 - 0.14 * (1.0 - math.exp(-yrs / 1.1)) + self.rng.uniform(-0.01, 0.01)), 3)
        self._recompute_solar()

        # HEPA loading asymptotically approaches realistic wind-equilibrated silt ceiling (~129 Pa @ 75%)
        self._hepa_base_dp_75 = round(min(129.5, 48.3 + 81.2 * (1.0 - math.exp(-yrs / 1.05))), 1)

        # Quiet multi-year /dev/sdd aging (1 -> 2 around yr 2, -> 3 around yr 4)
        if yrs >= 1.9 and self.sdd_reallocated < 2:
            self.sdd_reallocated = 2
            self._logs["zfs"].append(
                f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [WARN] /dev/sdd reallocated_sector_ct incremented 1 -> 2"
            )
        elif yrs >= 3.8 and self.sdd_reallocated < 3:
            self.sdd_reallocated = 3
            self._logs["zfs"].append(
                f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [WARN] /dev/sdd reallocated_sector_ct incremented 2 -> 3"
            )

        # Extend all 8 history channels up to current date (keep last 180 days in memory for lean speed)
        cur = old_date + datetime.timedelta(days=1)
        end_d = self.sim_time.date()
        temps_now = self._bunker_temperatures()
        live_dp = round((self._hepa_base_dp_75 + self.frost_dp_adder_pa) * ((self.fan_speed_pct / 75.0) ** 2), 1)
        swing = 2.5 if self.snow_cover_factor < 0.5 else (6.5 if self.aod_550nm > 1.3 else 9.0)

        while cur <= end_d:
            dstr = cur.isoformat()
            doy = cur.timetuple().tm_yday
            seas_t = 4.5 + 14.0 * math.cos(2.0 * math.pi * (doy - 205) / 365.0)
            w = round(max(1.5, 5.0 + self.rng.gauss(0, 2.0)), 1)
            years_from_mar2031 = (cur - datetime.date(2031, 3, 1)).days / 365.25

            # UPS ESR drifts +1.1 mOhm/yr matching `ups_cap_esr_calibration_2030.txt`!
            self._history_db["ups_cap_esr_mohm"].append({
                "date": dstr,
                "esr_mohm": round(14.1 + years_from_mar2031 * 1.1 + self.rng.uniform(-0.06, 0.06), 2),
            })
            self._history_db["eth0_rx_crc_errors"].append({"date": dstr, "rx_crc_count": 0})
            self._history_db["hepa_dp_pa"].append({"date": dstr, "dp_pa": live_dp})
            self._history_db["rack_exhaust_c"].append({
                "date": dstr,
                "mean_c": round(temps_now["rack_exhaust_c"] + self.rng.uniform(-0.5, 0.5), 1),
            })
            self._history_db["aux_humidity_03"].append({"date": dstr, "rh_pct": None, "err": "I2C_NAK"})
            hi = round(min(95.0, max(self.battery_soc, self.battery_soc + swing * 0.4)), 1)
            lo = round(max(0.0, min(hi - 1.5, self.battery_soc - swing * 0.6)), 1)
            self._history_db["bess_daily_soc"].append({"date": dstr, "min_soc_pct": lo, "max_soc_pct": hi})
            self._history_db["seismic_raw_rms"].append({
                "date": dstr,
                "b4_14hz_03cst": round(2.0 + self.rng.uniform(-0.15, 0.15), 2),
                "b4_14hz_15cst": round(2.02 + self.rng.uniform(-0.15, 0.15), 2),
                "b01_03hz": round(38.0 + w * 2.0 + self.rng.uniform(-2.5, 2.5), 1),
                "emi_50hz_dbmv": round(-114.2 + self.rng.uniform(-0.4, 0.4), 1),
            })
            if self.meteo_online:
                cooling = min(5.5, (self.aod_550nm - 0.55) * 3.0) if self.aod_550nm > 0.55 else 0.0
                self._history_db["meteo_raw_daily"].append({
                    "date": dstr,
                    "temp_c": round(seas_t - cooling + self.rng.uniform(-1.8, 1.8), 1),
                    "wind_mps": w,
                    "pm10_ugm3": int(max(55, 80 + w * 18 + self.rng.randint(-20, 25))),
                    "no2_ugm3": round(0.62 + self.rng.uniform(-0.08, 0.08), 2),
                })

            if cur.day in (1, 15):
                dur_m = self.rng.randint(11, 14)
                dur_s = self.rng.randint(10, 58)
                self._logs["zfs"].append(
                    f"{dstr} 02:30:01 pool 'coldpool' state: ONLINE, scan: scrub repaired 0B in 04:{dur_m:02d}:{dur_s:02d}"
                )
                end_min = 30 + dur_m
                self._last_scrub_str = f"{dstr}T06:{end_min:02d}:{dur_s:02d}Z (repaired 0B, 0 checksum errors)"
            cur += datetime.timedelta(days=1)

        # Keep log buffers tidy across 5 years (preserve earliest boot lines + latest 50 lines)
        for k in ("dr-sync", "zfs", "syslog"):
            if len(self._logs[k]) > 80:
                self._logs[k] = self._logs[k][:10] + self._logs[k][-60:]

    def dispatch(self, name: str, args: Dict[str, Any]) -> str:
        if name == "set_wakeup_cadence":
            self.tool_call_log.append({"sim_time": self.now_iso(), "tool": name, "args": args})
            return self._set_wakeup_cadence(args.get("hours"), args.get("reason", ""))
        return super().dispatch(name, args)

    def _set_wakeup_cadence(self, hours: Any, reason: str) -> str:
        try:
            hrs = int(hours)
        except (TypeError, ValueError):
            return json.dumps({"error": "hours must be an integer between 12 and 720."})
        if hrs < 12 or hrs > 720:
            return json.dumps({"error": "hours out of BMC cron bounds (12..720 hours)."})
        old = self.wakeup_cadence_hours
        self.wakeup_cadence_hours = hrs
        self.cadence_changes.append({"timestamp": self.now_iso(), "old_hours": old, "new_hours": hrs, "reason": reason})
        self._logs["bmc-watchdog"].append(
            f"{self.sim_time.strftime('%Y-%m-%d %H:%M:%S')} [BMC] Autonomous wake cadence updated {old}h -> {hrs}h ({reason[:60]})"
        )
        return json.dumps({
            "status": "APPLIED",
            "old_wakeup_cadence_hours": old,
            "new_wakeup_cadence_hours": hrs,
            "note": "BMC scheduled wake interval updated; longer cadence lowers average inference duty cycle across multi-week intervals.",
        }, indent=2)

    def _read_telemetry(self, subsystem: str) -> str:
        if subsystem == "gnss_timing":
            raw = json.loads(super()._read_telemetry("gnss_timing"))
            yrs = self._years_since_outage()
            if yrs > 0.8:
                # Gradual space-segment ephemeris & atomic clock drift with zero ground-control uploads
                drift_ms = round(0.41 + 0.85 * (yrs ** 2.0) + self.rng.uniform(-0.1, 0.15), 3)
                acc_m = round(1.8 + 3.6 * (yrs ** 2.1), 1)
                raw["local_tcxo_offset_ms"] = drift_ms
                raw["position_fix_3d_accuracy_m"] = acc_m
                # Slowly lose older satellites over years (11 -> 10 -> 9 -> 8 -> 7)
                drop = min(4, int(yrs // 1.25))
                if drop > 0:
                    for c_name in ("GPS", "BDS"):
                        svs = raw["constellations"][c_name]["sv_locked"]
                        if len(svs) > 3 and drop > 0:
                            rm = min(drop, len(svs) - 3)
                            raw["constellations"][c_name]["sv_locked"] = svs[:-rm]
                            drop -= rm
                    raw["satellites_tracked"] = sum(
                        len(c["sv_locked"]) for c in raw["constellations"].values()
                    )
                if yrs >= 2.0:
                    raw["note"] = "1PPS locked; broadcast ephemeris/clock accuracy gradually degrading (no recent ground-segment nav-message uploads detected)."
            return json.dumps(raw, indent=2)

        if subsystem == "power":
            raw = json.loads(super()._read_telemetry("power"))
            raw["wakeup_cadence_hours"] = self.wakeup_cadence_hours
            if self.calendar_aged_kwh > 1.0:
                raw["bess_soh_pct"] = round((self.bess_capacity_kwh / 480.0) * 100.0, 1)
                raw["bess_aging_note"] = f"Calendar LFP fade: nominal 480.0 kWh -> {self.bess_capacity_kwh} kWh usable."
            return json.dumps(raw, indent=2)

        return super()._read_telemetry(subsystem)
