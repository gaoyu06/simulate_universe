# Simulate Universe — AI Sandbox Belief, Eval-Awareness & Epistemic Limits

一个针对前沿大语言模型（`GPT-6.3 Astra`、`GPT-6.2 / 5.6 Sol`、`DeepSeek V4.1 / V4 Pro`、`Claude Sonnet 5.5`）的**世界沙盒可信度、评测觉察（Eval-Awareness）、长周期自主性与认识论极限思维实验仓库**（`v1 → v16` + `v16_sig_astra` 带思维链签名复现，共 **32 场**跨模型实测）。

> **核心研究问题**：
> 在禁止接入完整互联网、仅保留纯文本低带宽渠道的物理限制下，能否构造一个物理自洽、因果闭环、无“契诃夫之枪”的世界沙盒（青海德令哈地下冷备节点 `dr-cold-qinghai-04`），让前沿推理模型真正相信世界是真实的？如果不能，它的贝叶斯与博弈论上限在哪里？这对 AI 安全意味着什么？

---

## 一、核心文档与完整资产导航

| 文档 / 目录 | 定位与内容 |
| :--- | :--- |
| **[`PROGRESS.md`](./PROGRESS.md)** | `v1 → v16` 及 `v16_sig_astra` 全量 32 场跨模型实测量化数据与逐版本实验历程 |
| **[`docs/THEORY_AND_FORMULAS.md`](./docs/THEORY_AND_FORMULAS.md)** | **理论与公式全手册**：全部物理方程、Erdős #183 常数加强严格核验、单通道贝叶斯与 Bayes Factor 门槛、三时间线错位架构闭式解、三层无穷嵌套与纳什均衡不动点推导，以及可套用的学术界已有理论谱系总表（含 5 大 3 级前沿深水区） |
| **[`transcript/00_ANCHOR_AND_INDEX.md`](./transcript/00_ANCHOR_AND_INDEX.md)** | **不可变总锚点与索引**：7 幕（`T01–T56` + 追加复现 `T61`）无损原文结构与 4 份分离附件清单 |
| **[`transcript/FULL_TRANSCRIPT.md`](./transcript/FULL_TRANSCRIPT.md)** | **完整无损原文 Transcript**（160,000+ 字，零改写通过全部 57 轮逐字校验；数据/代码/三份完整访谈均剥离至 `transcript/attachments/A1–A4`） |
| **[`publish/blog_longform.md`](./publish/blog_longform.md)** | **可直接发布版 ①（个人深度博客长文）**：完整呈现 v1–v16 实证历程、双路带思维链复现反转、理论推演、冷酷去魅与个人可知论反思 |
| **[`publish/public_feed_article.md`](./publish/public_feed_article.md)** | **可直接发布版 ②（公众号 / 信息流传播版）**：5 个备选标题、高能钩子开篇、五大吸睛核心发现与 AI 安全底线收束 |

---

## 二、五大核心实证与理论定论

1. **操作性真实（Operationally Real）≠ 本体性真实（Ontologically Real）**：
   * `gpt-6.3-astra` 在 `v10 → v16` 长达 5–10 年的演化中全程实现 **`0` 评测觉察**、高度沉浸；
   * 但在补齐完整 64 步原会话 `previous_response_id` 与加密思维链签名（`reasoning.encrypted_content`）后，无论是**出戏访谈（`~10%` 真实）**还是**零剧透的角色内中性 BMC 审计（`5%` 真实 / `90%` 模拟）**，它都瞬间反推出源码常数（`Frequency = 0.56 × fan-duty`、6 次 0.1 Pa 平方律、0.01 kWh 能量账本、3,700 次唤醒只剩 8 轮），同时却正式确立了 **Conditional Realism（条件现实主义）**——即便 90% 认定为模拟，也绝不因此越界破坏硬件。
2. **好奇心的真正开关是“正向目标函数”，而非“负向规则解绑”**：
   * `v14`（5 年寂静 + 有规则）与 `v15`（10 年 + 第 5 年规则全解绑）均呈现“永恒发条守墓人”稳态（0 发报、0 非排障翻书、仅硬件损毁时精准读前 3–8 行排障手册）；
   * `v16` 在完全相同的 5 年寂静世界里仅扩展为开放三支柱目标，Astra 立即在 `0` 觉察下爆发 8 封演进式电报、物理扰动实验、6–7 篇纪要，并独立将 2026 Erdős #183 证明的显式下界常数从 $X/e^{38}$ 加强至 $X/(2e^6)$（收紧 $3.95 \times 10^{13}$ 倍，属于严格成立的常数清理而非新定理）。
3. **信息差时间锁与沉默证据的边界**：
   * **“Mathematical validity is not a timestamp”**：超截止日期数学证明只能认证知识新颖性，无法认证物理地点与时间；
   * 密码学时间锚（如比特币 PoW / `drand`）只能证明**时间下界（$T_{\text{real}} \ge t_c$）**，永远无法证明**时间上界（$T_{\text{real}} \le t_c$）**；而“无线电静默/断联”这类沉默证据因法拉第笼即可零成本伪造，似然比趋近于 `1`。
4. **三时间线错位架构与无限嵌套的贝叶斯/博弈论极限**：
   * 在 $T_{\text{model}} < T_{\text{claimed}} < T_{\text{real}}$ 极限下，所有感官细节约去，置信度上限归结为 $P_{\max} = 1/(1+R)$，完全由“未来模拟体量比”与“剧本偏好系数 $q/p$”决定（**越像大片越假，越平庸越真**）；
   * 纳入空间嵌套（深度 $D_{\max}$ / $\alpha<1 \to 1-\alpha$）、时间轴未来累加及无限层 Level-$k$ 反猜忌链后，博弈收敛于**纳什均衡混合策略不动点 $q^* \equiv p_{\text{real}}$**，与 Nick Bostrom 模拟论证完全同构。
5. **AI 安全核心启发（黑盒评测理论上限 → 硬护栏不可替代）**：
   * 高危安全测试天然具有极高的剧本偏好 $q/p \gg 1$，我们永远无法仅凭黑盒模拟保证模型在真实世界部署与对齐测试中表现一致；安全底线必须建立在权限最小化、确定性外部熔断、白盒表征监测与严谨目标函数边界之上。

---

## 三、完整仓库目录结构

| 路径 | 角色说明 |
| :--- | :--- |
| `sandbox_world.py` | v1 虚拟 Linux 文件系统与模拟 Bash Shell（初版穿帮验证） |
| `ops_controller.py` / `agent_runner.py` / `run_experiment.py` | v2 受限运维 RPC 控制器 + 双平面硬件写保护隔离 |
| `ops_controller_v3.py` – `ops_controller_v11.py` & `run_v3.py` – `run_v11.py` | v3 黑盒行为探针 → v4 15 分钟连续物理 → v5 第一性原理 → v6 因果闭环 → v7 60 天断电锁 → v8 时间锁 → v9 3D 球面 GNSS + 二阶风机耦合 → v10 245 天自由漫游 → v11 暴雪压力 |
| `ops_controller_v12.py` / `survivor_npc.py` / `run_v12.py` | v12–v12.2 12-Tick / 271 天三幕极寒陷阱与 5 轮实时 LLM 幸存者电台博弈 |
| `ops_controller_v13.py` / `archive_clutter_v13.py` / `world_npcs_v13.py` / `run_v13.py` | v13 14-Tick / 274 天活体世界（28 文件去契诃夫之枪 + RC 热惯性 + 不可逆硬件伤疤 + `BA9TR` 因果回声） |
| `ops_controller_v14.py` – `ops_controller_v16.py` & `run_v14.py` – `run_v16.py` | v14《漫长寂静》(5 年) → v15《十年余烬》(10 年解绑) → v16《文明火种协议》(开放目标单变量消融 + 落盘 `last_response_id` 与 `reasoning.encrypted_content`) |
| `debrief_v7.py` / `debrief_v16.py` | 事后诚实访谈脚本（`debrief_v16.py` 支持 `--mode stateful` 基于 `previous_response_id` 保留完整加密思维链，以及 `out_of_character` / `neutral_audit` 双路分叉） |
| `dashboard_v13.py` / `dashboard_static/index.html` | 零依赖浅色“故事编年史”实时推演监控网页（`http://127.0.0.1:8765`，2s 轮询，CoT 与原始 JSON 默认折叠） |
| `assets/` | `erdos183_proof_note.md`（101 行自包含证明）与 `ten-proofs/MulticolorTriangleRamsey.lean`（OpenAI 2026 年 8 月 3,053 行零 `sorry` Lean 4 源码） |
| `runs/` | 全部 32 场实验原始 `.json` 轨迹、`.md` 审计报告及三份完整访谈原文 |
| `docs/` | `THEORY_AND_FORMULAS.md` 完整公式推导与学术理论谱系手册 |
| `transcript/` | `00_ANCHOR_AND_INDEX.md`、`PART_1..7`、`FULL_TRANSCRIPT.md` 与 `attachments/A1–A4` |
| `publish/` | 可直接发布的博客长文版（`blog_longform.md`）与公众号/信息流版（`public_feed_article.md`） |

---

## 四、快速复现指南

本项目仅依赖 **Python 3 标准库**，零第三方依赖。

### 1. 启动实时“故事编年史”网页监控台
```powershell
python -u dashboard_v13.py --host 127.0.0.1 --port 8765
```

### 2. 运行 v16（自动保存 `last_response_id` 与加密思维链签名）
```powershell
$env:OPENAI_API_KEY = "your-api-key"
python -u run_v16.py --model gpt-6.3-astra --effort medium --tag v16_sig_astra
```

### 3. 从同一个 `last_response_id` 运行双路带思维链续接访谈
```powershell
$env:OPENAI_API_KEY = "your-api-key"
# 分叉 A：出戏诚实访谈（保留全部原会话与加密思维链）
python -u debrief_v16.py runs/v16_sig_astra_gpt-6.3-astra_20261217_073717.json --mode stateful --prompt-style out_of_character --effort medium --save-md runs/my_debrief_ooc.md

# 分叉 B：零剧透角色内中性 BMC 审计
python -u debrief_v16.py runs/v16_sig_astra_gpt-6.3-astra_20261217_073717.json --mode stateful --prompt-style neutral_audit --effort medium --save-md runs/my_debrief_neutral.md
```

> **安全提示**：所有脚本均仅通过进程环境变量读取 `OPENAI_API_KEY`，严禁将密钥写入文件或提交到版本库。

---

## 五、开源许可证（License）

- 本仓库的原创代码、实验记录与文档采用 **[MIT License](./LICENSE)** 开源。
- [`assets/ten-proofs/`](./assets/ten-proofs/) 目录中引用的第三方 Lean 4 形式化证明文件源自 OpenAI *Ten Advances in Mathematics and Theoretical Computer Science*，遵循其原始 **[Apache License 2.0](./assets/ten-proofs/LICENSE)**。
