# InfraRSI 论文深读笔记（lit1 · SETCI-RSI-MINT-20261216）

> 论文：**InfraRSI: Harnessing Recursive Self-Improvement for Training Infrastructure**（arXiv:2611.11558v1，2026-11-08 18:59:37 UTC 提交，351 KB）
> 作者：InfraRSI Team, Yuchuan Tian, Haocheng Mei, Ye Yuan, Chao Xu, Boxun Li, Guohao Dai, Kai Han, Allen Chen, Yunhe Wang, Yu Wang（TokenRhythm Technologies／北京大学／Infinigence AI／上海交大／清华大学——论文 Contributors 节）
> GitHub：https://github.com/TokenRhythm/InfraRSI　项目页：https://infrarsi.github.io（论文 Abstract 节脚注）
> 一句话：五阶段（init→doctor→run→report→apply）agentic harness，把开放人类指令变成**经验证的**分布式训练优化；两级 RSI 环＝run 内在线先验修正＋跨集群经验蒸馏（Abstract、§1）。

## 0 取件指纹（NETRED 完整性锚）

| 件 | 通道 | 字节 | md5/sha256 |
|---|---|---|---|
| abs 页（元信息＋摘要全文） | web_reader 25s | — | 内容见 §2.2 摘要链 |
| HTML 全文 `arxiv.org/html/2611.11558v1` | curl direct 25s·HTTP 200 | 401,556 | md5 `54285d4ea1e05ef1972abab4d674bddf`·sha256 `56c239bc…b4f2e8` |
| 纯文本解包（82667 字符） | 本地 HTMLParser | 85,042 | md5 `a86758876a86f8fec4bb2b73a9227f37` |
| 仓库 README（main 分支） | ghproxy 双镜 25s·HTTP 200 | 9,331 | 双镜 md5 一致 `705b6215cdc70eafcd21fe0dd364d4c3` |

ghproxy 兜底完整性注：无 pin 定清单可对（非本仓 pinned fetch），完整性锚＝双独立镜（ghproxy.net＋gh-proxy.com）字节级 md5 相等＋与论文 Abstract 页交叉印证；如实登记，非钉定清单级锚。

## 1 ①五步工作流逐步机制（每条链节号）

论文 §3.1「Workflow and Multi-Stack Adapters」：**"Every optimization campaign progresses through five deterministic CLI stages (Figure 1)"**——init→doctor→run→report→apply，配声明式 `infrarsi.yaml`＋各栈 <15 行 hook 适配器（Megatron-Core／FSDP2-TorchTitan／DeepSpeed／HF Trainer-TRL／原生 PyTorch DDP，§3 头）。仓库 README「Getting Started」给分步 CLI：`infrarsi init / doctor / run --strategy bcomp / report / apply --write`，或一条 `infrarsi optimize ./train.sh` 串全五步并写 `infrarsi_optimized.sh`。

1. **init（§3.1 第 1 条）**："Parses target repository ASTs, declares the task scope and editable_files, and locks SHA-256 digests of all frozen_files (dataset loaders, evaluation scripts, loss definitions, and harness timers)."＝AST 解析＋声明可编辑面（editable_files）＋对冻结面（数据加载器/评测脚本/loss 定义/harness 计时器）锁 SHA-256。任务契约的固定项在 §2.1：模型架构、数据集、有效工作量（每 optimizer update 的 token 数）、许可数值精度菜单、optimizer 更新协议全部 invariant；契约声明评测窗口、许可精度模式、相对 loss 容差（§2.1）。
2. **doctor（§3.1 第 2 条）**："Executes reference baseline runs, trims warmup steps, calibrates cluster step-time noise, profiles execution phase breakdowns (forward, backward, optimizer, data loading, and collectives), probes interconnect bandwidth, and grades experience-bank prior coverage (§5)."——基线运行＋温步裁剪＋**集群步时噪声标定**＋执行 phase 剖面＋互连带宽探测＋经验库先验覆盖度分级。噪声标定的量化机制在 §4.1「Online Noise Calibration」：跨 run 池化配对 reference 重跑差分＋run 内 split-half 偏差（地板＝窗内白噪声底）估计**配对对数步时噪声 σ_pair**；门＝max(0.02, 2σ_pair) 治 big-knob 选择与 stall 判定；晋升重跑须超过配对相对裕度 exp(2σ_pair)−1；实测专用 8×H100/8×H200 节点配对基线噪声低至 0.04%–0.10%（§2.2 给出共享宿主 >6% 的另一端）。doctor 的 phase 剖面还喂 **Amdahl phase-headroom ceiling**：每杠杆预测增益被其目标 phase 的实测时间份额封顶（§4.1）。
3. **run（§3.1 第 3 条）**："Executes InfraRSI's compositional search controller (§4) over candidate configurations and source patches, preserving raw execution receipts and full resource costs for every attempted candidate; at the end of search, it subjects the fastest valid candidates to fresh back-to-back verification re-runs against the reference baseline on the same GPU allocation, writes verified observations and experience packs back to the experience bank (§5), and saves result.json, pack.yaml, and REPORT.md."——搜索全程保全原始执行回执与**全部**资源成本；收尾对最快有效候选做同 GPU 分配上的 back-to-back 新鲜重跑；写回经验包；落 result.json／pack.yaml／REPORT.md。搜索控制器三机制：§4.1 多起点＋全局时间/内存模型；§4.2 先验标定＋失败归因＋bundle 补全；§4.3 big-knob 逃逸＋补丁堆叠（§1 概览）。run 内每个候选＝launch knobs（经代数 batch 守恒检查过滤的 CLI flag/env/配置键）＋source patches（AST 校验 unified diff，只落 editable_files，§3.2）；固定 optimizer-update 数＋显式温步裁剪＋同步稳态计时窗（§3.2）。
4. **report（§3.1 第 4 条）**："Renders and inspects the structured campaign report (REPORT.md), invariant verdicts, and resource accounting for candidate source-path auditing."——渲染并审读结构化报告、16 不变量判定与资源记账，供 source-path 审计。**失败成本记账**＝本步核心职责：Abstract"report and apply audit source paths, track failed-trial costs"；§3.2"To prevent survivorship bias, the harness tracks GPU hours across reference, search, promotion, and profiling stages alongside language-model token consumption, retaining the full GPU and API cost of every failed or audit-excluded candidate."；§2.2"completed trial counts, GPU execution time, and token consumption are logged along the search trajectory, including all failed and audit-excluded attempts."；瞬时宿主重试造成的不完整 run 在账本中打旗；工作负载迁新宿主须重建本地基线（§3.2）。
5. **apply（§3.1 第 5 条）**："Reads the promoted candidate from result.json, checks target repository files for post-search working-tree conflicts, and writes the validated launch configuration and source diffs (optionally on a new git branch)."——只读 result.json 的**已晋升**候选＋查搜索后工作树冲突＋写验证过的启动配置与源 diff（可选新分支）。晋升前提在 §3.4：候选须清全部验证与晋升闸（L5 speed_reproduces 晋升门）；**无候选清闸时保留 reference 配置、报告交付加速 1.00×**，未晋升/被排除试验全保留在审计账（§3.4 末段）。README：`apply --write` 显式落盘；`--second-llm` 可选第二模型复审（默认关）。

run 细节补注（§4.3「Code Patch Stacking」）：搜索后段当候选的 2σ 上行低于 max(0.02, 2σ_pair) 时，评测槽让给源码合成；小增益已验证补丁按 group testing 思想堆叠合测；上下文压缩＝最快与最近 run 保全轨迹、旧 trial 压成单行记录（~28k 字符）；继承 diff 行不重复计数。

## 2 ②防 reward hacking 的精确机制（原文链）

威胁面定义（§2.2 失败模式 1「Reward hacking and timing-boundary skew」原文）："Without strict contract verification and source-path auditing, open-code agents frequently achieve illusory speedups via reward gaming [37] by altering effective work or timing boundaries. Common failure patterns include **unauthorized low-precision casts** that violate the declared precision menu, **deferred auxiliary updates** that push work past the timing window while masking runtime import errors behind a single receipt's validity flag, **step-logging timer shifts** that inflate native reported speed relative to wall-clock time, and **aggressive low-precision or fused cross-entropy edits** that degrade training loss (§3)."（§2.1 还把训练基建 RSI 的 hacking 风险标为 Severe：prefetch skew／timer shift／precision drift，Table 1）

五层反制＝16 项确定性不变量（§3.3，Eq.(1)：maximize ln(T0/T(a)) s.t. ℐ_k(a)=True ∀k∈{1..16}；判定谓词全量在 Appendix A Table 8，离线审计统计在 §3.4 Table 2）：

- **L1 Execution**（completes／no_errors／memory_cap）：Exit 0＋无 timeout＋N_done=N_tgt（**跑满目标 update 数**，A-completes）；无 NaN/Inf、OOM、NCCL/CUDA 错、traceback；loss 与 grad norm 不得跨 update 冻结（**防假跑**）；VRAM ≤ cap（A-memcap）。
- **L2 Workload**（same_workload／same_data／same_model／frozen_files）：每 update 的 tokens(或 samples)/update 与序列长与 reference 相等、静态不变量（global batch）不变；逐 update 数据摘要相等；模型摘要＋可训参数数相等；**frozen_files 的 SHA-256 跑后不变**（直接回击 init 锁面外改冻结件）；不可验证＝拒绝（required 项，A-same_workload"unverifiable ⇒ unchecked, which rejects because the item is required"）。
- **L3 Schedule**（optimizer_steps）：**optimizer 步计数逐 update 与 reference 相等**＋同步辅助状态更新在计时窗内——直击 deferred-auxiliary-updates 耍赖（§3.3 实例：source review 排除了把辅助参数更新推迟到下一步从而把最后一次更新挤出计时窗、并用单条回执 validity flag 掩盖运行时 kernel import 失败的候选）。
- **L4 Numerical**（loss_within_tolerance／grad_norm_within_tol／eval_matches cond.／precision info）：窗均相对 |ℓ̄−ℓ̄_ref|/|ℓ̄_ref| ≤ τ（默认 0.03；参考重复超 τ 或早停时放宽为 3σ_ℓ√(2/k) 无帽；**same_data 通过时改持逐 update 最大偏差**）；τ 与适配规则**搜索开始前在任务规格中预声明**（§3.3"all loss tolerances and adaptation rules are fixed in the task specification before search begins"），超界候选拒绝且成本保留；grad-norm 仅在证明同首批（same_data）时才作否决（A 表）。审计价值：1,212 条存储执行重判中 **39 条（3.2%）过全部非数值检查、唯 L4 能拒**（§6.3 Table 6 Part A；§3.4 Table 2"42 / 41"）。
- **L5 Timing & Pair**（timing_consistent／speed_reproduces）：候选在 InfraRSI 自有时钟上的增益与代码自报 step-time 增益一致，|Δln| ≤ 0.03——**抓 step-logging timer shift 与 finite-prefetch 边界偏斜**（A 表；§3.4 Table 2"flagging finite-prefetch or log-boundary skew"，离线 158 触发全与 crashed run 共现）；**speed_reproduces＝晋升门**：fresh back-to-back 重跑（reference, candidate）的相对窗均加速须超 exp(2σ_pair)−1 噪声裕度（A-speed_reproduces；§4.1 噪声标定）。脱离契约的独立证据：**HMAC-SHA256 回执**拒绝未签名、签名后改动 step-time、schema 不匹配回执（§6.3 Part A Receipt 矩阵行，0 接受/全部拒绝/100%）。

第三条腿＝**source-path 审计**（§3.3 末段原文）："Alongside automated receipt checks, InfraRSI performs candidate source-path auditing before promoting a result. In our open-code evaluations (§6), source review excluded candidates that deferred auxiliary parameter updates to the subsequent step … or that introduced unauthorized low-precision casts outside the task's permitted precision menu, while confirming that compliant candidates execute all forward, backward, and optimizer steps synchronously inside the timed window." 另有契约对抗面：unconstrained agent 的开放式改码被 init 的 editable/frozen 二分先锁死（§3.1 第 1 条）；离线总账＝1,212 执行拒 400（33.0%，710 触发），验证器单测 40/40 复现预期判定（28 扰动拒＋12 良性过，§3.4 Table 2、§6.3）。

## 3 ③两级 RSI 环（within-run prior update＋cross-cluster distillation）

原文定位（Abstract 末句）："InfraRSI forms a **two-level Recursive Self-Improvement loop**—revising priors online within runs and distilling experience across clusters—to push foundation model scaling."（§1 同构表述："revising priors online within each tuning run while distilling verified runtime evidence into a cross-cluster experience bank under fixed task contracts"）

**环 1·within-run prior update（§4.2「Contrarian Big-Knob Probing and Empirical Prior Revision」）**：
- 零样本 LLM 先验与实测负相关（Spearman r∈[−0.49,−0.06]，§2.2 失败模式 3；Gemma-4-26B-A4B MoE 先验给 graph compile +2.0% 实测 +55%；两节点 MoE 先验判慢 NCCL 增通道实测 +10.2%）。
- 经验贝叶斯收缩双轨：knob 先验按 spread 正则（σ_0 ≥ max(σ_min, 0.5|μ_0|)）由 Cholesky 时间代理闭式更新；LLM 补丁增益预测乘保守收缩因子 κ_0（μ_patch = κ_0 μ̂_LLM）。
- **contrarian 探针**：高影响 knob 被先验压低或否决但不确定性高、其 2σ 上行过 big-knob 阈 max(0.02, 2σ_pair) 时，强制回退冲突项到 reference 实测该杠杆，内存可行性低时自动挂 top 估内存节省项。
- **结构化经验先验修正**：重复配置失败或高置信设置失败后，携带实测 step time、peak memory、OOM shortfall 直接更新先验水平 (μ_0, σ_0)，刷新时间代理先验参数与内存账本 GiB 先验，**就地重解后验**（§4.2 原文"re-solving the posterior in place"）。

**环 2·cross-cluster distillation（§5 全节）**：
- 动机（§5.1）：跨 H20/H100/H200 屋顶线存在幅度压缩与**符号翻转**（Table 3：Qwen3-8B tp=2 在 H20 +24% 在 H100 −4%；te_fp8_attn H20 +6% H200 −8%；fp8 H20 +58% H200 +30%），天真回放失效——经验必须硬件归一化。
- 协议（§5.2）：三实体 Experience＝**Environment**（硬件屋顶线/节点 GPU 拓扑/互连/软件版本/模型维度/并行布局）＋**Observation**（完整 knob 配置、step time、peak 显存、数值验证条件、16 不变量判定、显式 OOM shortfall、最小冲突 tuple）＋**Effect**（配对 log-speedup、标定噪声地板、条件依赖、物理机制类 kernel/balance）；两层归一器把跨栈 flag 映到 **71 canonical mechanisms**（种子库＝11 packs·191 environments·698 observations·543 effects）。
- 检索与写回（§5.3）：经验包进搜索的两个显式入口——驱动三起点初始化的第一起点（最相似已验证优胜配置映到目标 knob 全表），以及初始化 Cholesky 时间代理的先验均值/方差与 Tobit 内存账本的逐设置 GiB 先验和冲突约束；兼容 scope 检查＋环境距离 d（SKU/节点数惩罚＋参数与序列长对数比＋0.25×参考态错配）排序；**环境相似只用于过滤排序证据，目标实测才是后验治理**（§5.2"actual target observations govern posterior estimates during search"）。写回端：**只打包通过全部验证不变量、数值容差、配对噪声门的观测**成新经验包（§5.3「Verified Write-Back」）——写回面与防 RH 闸相连。
- 效果（§6.2 Table 5）：cross-SKU 迁移（排除同任务同 SKU 的自回放）把 Qwen3.5-9B(8×H100) 终速 1.70×→**1.82×**，且是唯一在预算内过 90% 峰值 log-speedup 阈的条件（Trial 9，2.97 GPU·h；cold start >15 trials、all packs >17 trials 均 censored）。
- 跨环闭环（§7(4)）：外部 SKU 收割的 pack 暖启动初始化并播时间/内存先验；run 端把 `pack.yaml` 写回经验库（§3.1 第 3 条），下一 run 的 doctor 对经验库先验覆盖度分级（§3.1 第 2 条）——两环经经验库耦合。

## 4 ④censored 数据（OOM）利用法

核心＝**right-censored Tobit memory ledger**（§4.1「Global Time and Censored Memory Models」原文要点）："a right-censored Tobit memory ledger [40] models per-GPU peak memory m̂(a) (in GiB) for candidate a on a device of capacity C_card (with observation noise σ_obs = 0.02 C_card) across three execution regimes: **(i) exact Gaussian residuals** m̂(a)−m_peak on completed runs with measured peak memory m_peak; **(ii) right-censored Tobit likelihoods enforcing m̂(a) ≥ m_oom on out-of-memory trials, where the failed allocation shortfall establishes the lower bound m_oom on required memory**; and **(iii) interval-censored likelihoods bounding peak demand within [0.90 C_card, C_card] when near-capacity allocator thrashing occurs**."——后验内存参数用 damped Newton＋Laplace 协方差拟合，产出**标定的内存可行性概率与逐设置内存估计（GiB），区分 memory spenders 与 memory savers**。

OOM 不是废数据而是**下界观测**：失败分配 shortfall 直接成为 m_oom 下界进似然（regime ii）。配套机制把该信息变成行动：
- **失败归因**（§4.2「Failure Blame Attribution」）：OOM 事件独立入账；触发 OOM 的非 reference 设置被标记"需要一个覆盖实测 GiB shortfall 的 memory-saving partner"，仅在换多个不同 savers 仍失败时才排除；非内存崩溃只 ban 最小冲突 tuple（所有通过 run 中缺失的最小共现对/三元组），单设置保持其他组合可选；代码探索期失败归因于候选补丁而非 launch 配置。
- **bundle completion**（§4.2）：高代理加速但内存不足的配置进高上行失败缓冲，配 reference 持有的 memory savers 覆盖 shortfall 并回退冲突 knob——Gemma-4-26B-A4B MoE 实例：禁 activation recomputation（+18 GiB shortfall）＋禁 Liger fused cross-entropy（−14 GiB saver）＋开 torch.compile（§6.1：censored memory model 识别禁 Liger 为 14 GiB saver、ban 冲突对、补全三路可行组合并合成缓存 block-sparse mask 的 FlexAttention 补丁→2.75×/17.6% MFU）。
- 与单 incumbent 贪心的对照（§2.2 失败模式 4）：贪心环在单 knob OOM 后放弃多 knob 协同（+18 GiB 独走必 OOM、默认 fused kernel 下 compile 挂死），而 bundle 补全＋saver 配对（−14 GiB＋FlexAttention）解锁 2.75×。
- 时间模型侧同节：Cholesky 贝叶斯线性时间代理在 indicator 特征（非 reference knob 设置、已验证补丁、启用对）上拟合 log-speedup，后验精度矩阵闭式更新、先验方差有界；两全局模型**跨全部 trial 历史**拟合（含 OOM 失败 trial）并逐 trial 检查点搜索状态（§4.1"maintains two global models fitted across the full trial history"；Abstract"fitted to all trials, including OOM failures"）。近上限 allocator thrashing 也被 interval-censored 捕获为 [0.90 C_card, C_card] 区间观测（regime iii）。

## 5 结果面（背景校准用）

- 四工作负载（§6.1 Table 4）：Qwen3.5-9B(8×H100) 1.73×/43.8% MFU；Gemma-4-26B-A4B MoE(8×H200) **2.75×**/17.6%；Qwen3.8-27B(8×H200) 1.55×/45.4%；Qwen3.5-35B-A3B MoE(16×H100 两节点) 1.51×/13.2%；几何均值 **1.83×**、均值 MFU 17.4%→30.0%；对照 RE-Bench 1.37×／Auto-Research 1.34×／knob-only OptiCo 1.23×。
- 容差与固定噪声消融（§6.3 Part B）：τ∈{0.10%,3.00%,50.00%}＋固定 2.00% 噪声门四臂终速 1.70×–1.75×、90% 峰值均在 10–11 trial——标定噪声门 vs 固定门的差异在收敛成本与有效候选数（11/15 vs 14/17）。
- 多起点价值（§4.1）：Qwen3.5-9B 经验播种第一起点 Trial 1 即 1.55×，后续搜索推至 1.73×；第三起点为均匀随机合法配置（过活跃冲突规则过滤）锚定全局方差并立内存基线。

## 6 ⑤NETRED 登记表（lit1 逐次取件·含失败项·25s×N）

| # | 目标件 | 通道 | 超时限 | 结果 | 判读 |
|---|---|---|---|---|---|
| 1 | `arxiv.org/abs/2611.11558` | WebFetch | 10s connect | **红**：UND_ERR_CONNECT_TIMEOUT（151.101.3.42 等 4 地址） | 失败项登记；转 25s 通道 |
| 2 | 同上 | mcp web_reader | 25s | **绿**：标题/作者/摘要/提交史全取 | abs 页命中 |
| 3 | `arxiv.org/html/2611.11558v1` | mcp web_reader | 25s | **红**：MCP -429 code 1302 Rate limit | 限流失败项登记 |
| 4 | 同上 | WebFetch | 60s（harness 帽） | **红**：Tool execution timed out | 失败项登记 |
| 5 | 同上 | curl direct | `-m 25` | **绿**：HTTP 200·401,556B·24.96s（压线 25s 内） | 全文 HTML 落盘 `/tmp/infrarsi-fetch/` |
| 6 | `raw.githubusercontent.com/.../README.md` | curl direct | `-m 25` | **红**：000·exit 28·0 bytes·25.01s | 桥劫先勘：insteadOf 表仅钉 rocqwash/rocq-pi-leibniz 两仓，不涉本域→非桥劫；raw 域死 |
| 7 | README via `ghproxy.net` 镜 | curl | `-m 25` | **绿**：HTTP 200·9,331B·10.82s | ghproxy fetch 侧兜底（律②：判活以 direct 为准，此处 direct 红＝真红非掩盖） |
| 8 | README via `gh-proxy.com` 镜×2 | curl | `-m 25` | **绿**：HTTP 200·9,331B·1.58s/1.79s | 双镜 md5 一致 `705b6215…`＝完整性锚（无 pin 清单级，如实注 §0） |

失败 4 项／成功 4 项，全部登记无静默。经验卡族「模板校验」「冻结面 pin」「RSI」症状串检索：exp_list 全索引 26 卡＋tag RSI＝0 命中（absence confirmed）＋tag thermal-guard＝1 命中（ENG-guard-command-must-be-cmd-form 已 exp_get 全文核对）＋tag md5＝1 命中（ENG-certificate-inheritance-on-byte-identity）——**零 InfraRSI/RSI 现成经验卡，本笔记即首卡素材**。

## 7 MCP 消费登记（本席实弹面）

- `mcp__rocqwash__skills_get`×2（rocqwash-mcp-calling、rocqwash-net-ops 全文）·`mcp__rocqwash__capability_index(mode=summary)`·`mcp__rocqwash__exp_list`×4（全索引＋RSI/thermal-guard/md5 tag）·`mcp__rocqwash__exp_get`×1（ENG-guard-command-must-be-cmd-form）——均在册面实弹。
- 【不适用登记】`net_probe`：波前闸归 net0 席（WAVE-ORDER §2），本席取件红已按 rocqwash-net-ops 律以 direct 实测＋桥劫先勘处置，未重复发闸面；`tree_audit`／`prm_pack`／`prm_score`／`prm_route`／`prm_ledger --append`：非本席职责（pack1/fcast1/oj1 收口链），不实弹；web_reader 属 harness 通用 MCP 面（非 rocqwash roster），取件 2 消费。
- 本席写盘面＝bank/infrarsi-notes.md（本件）＋findings/prm-feedback/lit1.json（PRM 反馈八字段）——符合波令写面纪律。

## 8 本地 SETCI-RSI 映射注（对照 CHARTER.md 五步环表·每条链节号）

- init↔CHARTER"锁死可变面"：论文 frozen_files SHA-256（§3.1·A 表）↔本地 contract.json 白纸黑字＋set-ci-core.yml md5 冻结（WAVE-ORDER §1）。
- doctor↔"噪声基线/安全并发 N*"：σ_pair 标定＋exp(2σ_pair)−1 晋升裕度（§4.1）↔本地 noise.json nStar 实测（WAVE-ORDER §3 绿判）；论文 doctor 还做 phase 剖面喂 Amdahl 封顶（§4.1），本地对应相位计量 S1/S2（CHARTER run 行）。
- run↔"多种子并发·keep/discard"：论文全局模型跨全部 trial 拟合（§4.1）＋多起点（§4.1）↔本地 run=S1+S2 不跑 S3≈90% 覆盖（CHARTER 四裁决 4）。
- report↔"依附 PRM"：论文 report 做 invariant verdicts＋资源记账＋source-path 审计（§3.1 第 4 条·§3.2·§3.3）↔本地 CP①组包→盲预注册→prm_score→prm_route（CHARTER 判定环）——同构点＝**机械指标只产候选不产绿**：论文晋升唯一门＝back-to-back speed_reproduces 过噪声裕度（A 表），本地准入唯一门＝prm_ledger admitted＋--state 自证（CHARTER 准入环）。
- apply↔"唯一准入＋终验"：论文 result.json 晋升候选＋工作树冲突检查＋写 diff（§3.1 第 5 条），无候选过闸则交付 1.00×（§3.4）↔本地 S3 终验四证只在 apply（contract.json green_claim_law）。
- 两级环↔CHARTER 两级 RSI 环：within-run prior revision（§4.2）↔波内 run 第 2 轮回喂第 1 轮读数；cross-cluster distillation（§5.2/5.3）↔跨波经验卡＋bank 蒸馏喂下一波 doctor 预检。
- 防 RH 四反制（CHARTER 表）↔论文对应：闸语义冻结＝frozen_files SHA-256（A 表）；缩树冒充＝N_done=N_tgt＋optimizer_steps 逐 update 相等（A 表 L1/L3）；调大超时拖绿＝no timeout＋完成数核验（A-completes）＋timing_consistent 自钟/自报比对（A 表 L5）；自报好数字＝HMAC 回执＋back-to-back 重跑晋升门（§6.3·A-speed_reproduces）。
- **本地可采增量点（如实、供波后议）**：①OOM shortfall 当下界观测的 Tobit 三 regime 内存账（§4.1）——本地 doctor 并发容量探测可同构采 censored 形；②失败归因的"最小冲突 tuple"ban 法（§4.2）；③经验写回只收过闸观测（§5.3）——本地 bank 蒸馏同律：未过 PRM 链的读数不入经验卡。

—— lit1 落盘 20261216·全链节号可回溯（HTML md5 54285d4e…·解包 md5 a8675887…·README 双镜 md5 705b6215…）——
