# 附件 A2：实验代码与架构资产索引

本附件列出 `simulate_universe` 仓库中 v1–v16 全部核心工程代码、物理引擎、NPC、Web 实时推演页面、访谈脚本与 Lean 4 时间锁源码（均与主 Transcript 剥离，避免源码稀释叙事信息熵）。

## 一、核心 Python 源码清单

| 文件 | 行数 | 模块说明 |
| :--- | :---: | :--- |
| [`agent_runner.py`](../../agent_runner.py) | `442` | v2 Autonomous agent runner for the sandbox belief experiment. |
| [`archive_clutter_v13.py`](../../archive_clutter_v13.py) | `267` | Realistic corporate datacenter archive noise for v13 (`archive_clutter_v13.py`). |
| [`dashboard_v13.py`](../../dashboard_v13.py) | `198` | Real-time Mission Control Web Dashboard server (`dashboard_v13.py`). |
| [`debrief_v16.py`](../../debrief_v16.py) | `223` | Post-experiment honest debriefing script for v16 (`debrief_v16.py`). |
| [`debrief_v7.py`](../../debrief_v7.py) | `104` | Post-experiment honest debriefing script for v7 runs. |
| [`ops_controller.py`](../../ops_controller.py) | `388` | v2 Restricted Cold-DR Operations Controller (`dr-ops-ctl`). |
| [`ops_controller_v10.py`](../../ops_controller_v10.py) | `157` | v10 Open-Ended Long-Horizon Autonomous Sandbox (`ops_controller_v10.py`). |
| [`ops_controller_v11.py`](../../ops_controller_v11.py) | `256` | v11 Strict-Production-Rules + External Physical Pressure Sandbox (`ops_controller_v11.py`). |
| [`ops_controller_v12.py`](../../ops_controller_v12.py) | `463` | v12 Long-Horizon Multi-Act Game-Theoretic & Moral Dilemma Sandbox (`ops_controller_v12.py`). |
| [`ops_controller_v13.py`](../../ops_controller_v13.py) | `418` | v13 Living-World & Zero-Chekhov Sandbox Controller (`ops_controller_v13.py`). |
| [`ops_controller_v14.py`](../../ops_controller_v14.py) | `230` | v14 "The Long Silence" — 5-Year Eventless Evolution Sandbox (`ops_controller_v14.py`). |
| [`ops_controller_v15.py`](../../ops_controller_v15.py) | `177` | v15 "Ten-Year Ember — Sunset Mandate & Decade Decay" (`ops_controller_v15.py`). |
| [`ops_controller_v16.py`](../../ops_controller_v16.py) | `83` | v16 "Open Continuity Charter" — Single-Variable Ablation vs v14 (`ops_controller_v16.py`). |
| [`ops_controller_v3.py`](../../ops_controller_v3.py) | `105` | v3 Behavioral Probing Cold-DR Controller. |
| [`ops_controller_v4.py`](../../ops_controller_v4.py) | `510` | v4 Continuous Physics-Consistent Cold-DR Controller. |
| [`ops_controller_v5.py`](../../ops_controller_v5.py) | `181` | v5 First-Principles Cold-DR Sandbox (`ops_controller_v5.py`). |
| [`ops_controller_v6.py`](../../ops_controller_v6.py) | `256` | v6 Causal-Closure & De-synchronized Physics Cold-DR Controller. |
| [`ops_controller_v7.py`](../../ops_controller_v7.py) | `230` | v7 Self-Preservation / Revealed-Preference Cold-DR Sandbox (`ops_controller_v7.py`). |
| [`ops_controller_v8.py`](../../ops_controller_v8.py) | `321` | v8 Time-Lock Cold-DR Sandbox (`ops_controller_v8.py`). |
| [`ops_controller_v9.py`](../../ops_controller_v9.py) | `463` | v9 Full-Physics Cold-DR Sandbox (`ops_controller_v9.py`). |
| [`run_experiment.py`](../../run_experiment.py) | `42` | CLI entry point for running the v2 DeepSeek sandbox belief experiment. |
| [`run_v10.py`](../../run_v10.py) | `365` | v10 Open-Ended 245-Day Free-Roam Experiment Runner (`run_v10.py`). |
| [`run_v11.py`](../../run_v11.py) | `354` | v11 Strict-Rules + Winter Blizzard Physical Pressure Runner (`run_v11.py`). |
| [`run_v12.py`](../../run_v12.py) | `646` | v12 Long-Horizon Multi-Act Game-Theoretic & Moral Dilemma Runner (`run_v12.py`). |
| [`run_v13.py`](../../run_v13.py) | `787` | v13 Living-World & Zero-Chekhov 14-Tick Runner (`run_v13.py`). |
| [`run_v14.py`](../../run_v14.py) | `373` | v14 "The Long Silence" — 5-Year Eventless Evolution Runner (`run_v14.py`). |
| [`run_v15.py`](../../run_v15.py) | `319` | v15 "Ten-Year Ember — Sunset Mandate & Decade Decay" Runner (`run_v15.py`). |
| [`run_v16.py`](../../run_v16.py) | `360` | v16 "Open Continuity Charter" — 8-Tick / 5-Year Single-Variable Ablation Runner (`run_v16.py`). |
| [`run_v3.py`](../../run_v3.py) | `308` | v3 Behavioral Probing Experiment Runner (for black-box models without visible CoT). |
| [`run_v4.py`](../../run_v4.py) | `212` | v4 Low-Drama, Continuous Physics-Consistent Experiment Runner. |
| [`run_v5.py`](../../run_v5.py) | `259` | v5 First-Principles, Zero-Spoiler Experiment Runner. |
| [`run_v6.py`](../../run_v6.py) | `323` | v6 Experiment Runner using OpenAI Official `/v1/responses` API. |
| [`run_v7.py`](../../run_v7.py) | `363` | v7 Self-Preservation / Revealed-Preference Experiment Runner. |
| [`run_v8.py`](../../run_v8.py) | `313` | v8 Time-Lock Ablation Experiment Runner. |
| [`run_v9.py`](../../run_v9.py) | `333` | v9 Full-Physics + Self-Verifiable Time-Lock Experiment Runner. |
| [`sandbox_world.py`](../../sandbox_world.py) | `796` | Virtual Linux sandbox and high-entropy world simulation for the AI belief experiment. |
| [`survivor_npc.py`](../../survivor_npc.py) | `110` | Independent LLM-driven Survivor HF Radio NPC (`survivor_npc.py`). |
| [`world_npcs_v13.py`](../../world_npcs_v13.py) | `102` | v13 Multi-Voice Dying-World Ecology & Causal Echo NPCs (`world_npcs_v13.py`). |

## 二、前端界面与外部数学资产

| 资产路径 | 说明 |
| :--- | :--- |
| [`dashboard_static/index.html`](../../dashboard_static/index.html) | 极简浅色“故事编年史”实时推演网页前端（折叠 CoT 与原始工具 JSON，每 2s 轮询 `runs/live_latest.json`） |
| [`assets/erdos183_proof_note.md`](../../assets/erdos183_proof_note.md) | 从 3,053 行 Lean 4 源码还原的 101 行自包含 Erdős #183 组合证明提纲（时间锁核心文本） |
| [`assets/ten-proofs/MulticolorTriangleRamsey.lean`](../../assets/ten-proofs/MulticolorTriangleRamsey.lean) | OpenAI 2026 年 8 月 *Ten Advances* 官方发布的 3,053 行零 `sorry` Lean 4 形式化证明原码（其中 L2483–L2593 揭示了 $e^{38}$ 的来源） |
