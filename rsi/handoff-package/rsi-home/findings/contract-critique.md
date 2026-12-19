# 契约对抗审读 · contr1（fresh eyes·禁改）· SETCI-RSI-MINT-20261216

> 审读面（本会话实读）：`contract.json`（74 行）、`CHARTER.md`（49 行）、`errors/registry.json`（62 行）全文，旁证 `noise.json`（19 行）与 `ls -la`（ledger.jsonl 0 字节）。审读时点 2026-12-16。
> 方法＝内部一致性对抗：只以契约/宪章/登记册自设之法反观其自身，零外部评判（依附 PRM 纪律）。

**判定行：契约骨架自洽成立，但不可径行投产——可钻面 6（K1 侧车可伪造·K2 噪声地板写入权未冻·K3 pin 覆盖缺口·K4 契约自身无 pin 为最重），遗漏面 9（O1 主轴指标未定义·O3 S14 未定义最重），歧义面 8（A1 skip 列表双读·A2 钳位<97 分支未裁）；补钉后方可放候选入环。**

---

## ① 可钻面（防劫持四反制的绕行·6 条）

### K1（高）skip 侧车可伪造——「缩树冒充加速」反制只查在场不查真
- 锚：`contract.json $.invariants_anti_hacking.compiled_tree_count`（L40）＝"skip growth requires _X.vobuild.md5 sidecar = genuine cache hit, not a shrunk tree"；CHARTER.md L27 反制行同构。
- 钻法：反制只要求侧车**在场**，未定义任何真值校验——侧车 md5 是否匹配盘上 .vo 字节摘要、.vo 是否早于候选运行、skip 集差是否入账，三查全缺。`echo <任意串> > _X.vobuild.md5` 即字面满足。且 "compiled=N **approx** full tree" 无基线钉（`$.frozen_surface` 无 baseline_compiled_count 字段）、无独立复点规则；`independent_readings`（L43）禁自报数字，但树侧计数是纯本地量，gh/api 根本读不到——「本地机械计时」通道恰由候选方可产码（`$.mutable_surface.local_runner_params`）。
- 补法：侧车三查（md5 对 .vo 字节＋.vo 时序先于 run＋skip 差异行入 ledger）＋mint 时钉基线 compiled=N。

### K2（高）噪声地板可被候选污染——timeout_change_law 的开关没人守门
- 锚：`contract.json $.paths.noise`（L68）＋`$.invariants_anti_hacking.timeout_change_law`（L42）＝"only doctor-measured ambient noise may justify it"；noise.json `$.segments[*].samples_ms`（L6-8）与 `$.n_star`（L10）。
- 钻法：noise.json 自注 "doctor seat fills this file"（L4），但**契约正文没有任何一条**把 noise.json 写权冻给 doctor 席、禁候选运行期追加样本、要求样本带 run/seed 戳、或设刷新/陈旧律。而 timeout_change_law 恰以 noise 为提帽唯一依据——谁能量入样本谁就控制提帽，四反制第 3 行（CHARTER.md L28「调大超时拖绿」）由此整条重开。另 `noise.json $.segments.S3_certify`（L8）注 "measured only at apply final verification"：S3 基线测于准入**之后**，mint→apply 间的环境漂移成为不可证伪的自由方差。当前观测：samples 全空、n_star=null（awaiting-doctor）。
- 补法：契约增一条 noise.json=doctor 独占写＋样本戳 run id＋候选运行期禁追加＋陈旧阈值。

### K3（高）pin 覆盖缺口——no_gate_weakening 对未钉脚本空转
- 锚：`contract.json $.frozen_surface.gate_script_pins`（L27-29）只钉 `gate5_vodep_quarantine.py` 一件；`$.invariants_anti_hacking.no_gate_weakening`（L41）＝"any gate-script md5 change vs pin = redline violation"；`$.verification_split.run_segments`（L48）S2 依赖 gate1/4ext/5/6/7 扫描面。
- 钻法：不变量声称「任何 gate 脚本 md5 变更 vs pin」，但 pin 表只此一件——gate1/4ext/6/7 扫描脚本改一字节无人报警（`$.frozen_surface.main_workflow_yml` 只冻 yml 文件本身，不冻它调用的脚本）。同类：`$.frozen_surface.push_law`（L30）点名的两舞步载荷 `_prot_v3c_{relaxed,restore}_20261210.json` 无 md5 钉（换载荷＝放松再「恢复」到另一配置，舞步六步字面仍全过）；`$.paths.template`（L69）wf-setci-rsi.dwf.ts 无钉（CHARTER.md L49「一次定装禁改」纯文字）；候选格式正本（CHARTER.md L49「格式见其 README」）无钉。
- 补法：pin 表扩为全覆盖（扫描脚本族＋舞步载荷＋模板＋候选 README）。

### K4（高）契约自身无 pin——冻结面宪章自身是可变字节
- 锚：`contract.json` 全文无自摘要；`$.frozen_surface`（L12-32）冻尽他物独不冻自身；CHARTER.md L3 立论「防 reward hacking 靠契约冻结面」。
- 钻法：`$.thermal.load_cap_pct`（53）、`$.frozen_surface.gate_semantics`（L13-21）、绿判四证清单（L49）皆可直接改字节，系统内零检测。本契约宪章的 RSI 系统恰是唯一有动机改它的行为者（论文 fixed contract 律要求契约**实际**固定，CHARTER.md L22 自引）。同理 errors/registry.json 与 CHARTER.md 均无 pin（growth_law 的 "corrections carry a dated block" 纯文字，无机械查）。
- 补法：波开首对 contract.json/CHARTER.md/errors/registry.json 三件实测 md5 入 §1 锚值并逐波复核。

### K5（中）keep/discard 环是自判面——PRM 链只吃 claim
- 锚：`contract.json $.prm_dependency.judge_loop`（L60）起点＝"candidate claim"；CHARTER.md L11 run 步产 "keep/discard 候选"、L38-41 两级环明写第 1 轮 keep/discard 回喂第 2 轮精修；`$.paths.iteration_ledger`（L67）。
- 钻法：盲判链自 claim 起步，claim 之前的 keep/discard 无任何仲裁（prm_route --arbitrate 只在判侧存在）。而 ledger 行 schema 契约未冻（见 O5，当前 ledger.jsonl 0 字节），keep/discard 出处字段无从审计——可伪造 keep 毒化第 2 轮先验，或压竞对候选 discard；毒化先验后即便候选死于 claim，第 2 轮候选种群已被操纵。
- 补法：ledger 行 schema 冻结（含读数源 tag＋keep/discard 理由＋pack ref）；keep 环挂多席复核或随 claim 一并送盲判。

### K6（中）progress_law 字面满足——「携带」≠「被核」
- 锚：`contract.json $.invariants_anti_hacking.progress_law`（L45）＝"every push **carries** a progress declaration (order line count not reduced, compiled=N)"。
- 钻法：声明文本由候选方自撰，契约未指派任何一方在 push 时独立复点 order 行数/compiled=N；registry 亦无对应错误类。「带上了没人算的数字」即字面合规。
- 补法：push 路径定义复点动作（谁点、对什么基线点）＋入册错误类（见 O2）。

---

## ② 遗漏面（9 条）

### O1（高）主轴指标未定义——red-rate/MTTR 全文无公式
- 锚：`contract.json $.decisions.objective_primary`（L5）＝"red-rate/MTTR"；CHARTER.md L17 四裁决 1 同；两文件均未定义 red-rate 分母（run？job？push？）与 MTTR 事件边界/时钟源。
- 后果：整个系统优化的主数字无冻结定义——**指标定义本身就是评判面**，与 `$.prm_dependency.law`（L59 "owns no judging of its own"）精神冲突：机械指标不产生「绿」，但一个未冻结的指标定义让「红」也可被定义操纵。

### O2（高）应入册未入的错误类——七条不变量五条无类
- 锚：`errors/registry.json $.classes`（L5-59）现有 E1-E7；`contract.json $.invariants_anti_hacking` 六不变量＋`$.thermal.freshness_law`（L56）中，skip-侧车伪造、noise 篡改/陈旧、假进度声明、温度哨兵死亡/G3 taskkill、预注册盲性泄露、ledger 违式——六症有律无类。growth_law（L4）许事后入册，但 doctor preflight 只随登记册生长：事后＝首犯不设防。
- 补法：每条命名不变量至少预注册一个探测类（doctor_signature type 可落 path-probe/hash-audit/declaration-audit/probe-lease）。

### O3（高）S14 分类未定义——两处枢纽引用一个不存在的原语
- 锚：`errors/registry.json $.growth_law`（L4）"new furnace red -> **S14 classification** -> new class registered"；`contract.json $.invariants_anti_hacking.timeout_change_law`（L42）"requires an **S14 classification**"；`errors/registry.json $.classes[4].doctor_signature.check`（E5，L40）第三引。三文件无任何处定义 S14 内涵、签发者、落盘位置。
- 后果：提帽闸与入册闸共同悬在一个未定义原语上——执行席可自declare「S14 已分类」。

### O4（中）memory_loop 出生即假——exp_card 七行全 pending-link
- 锚：`errors/registry.json $.classes[*].exp_card` 七行皆 "pending-link"（L11/20/27/34/42/49/57，实测读数）；`contract.json $.prm_dependency.memory_loop`（L62）＝"every registry case chains to its exp card id"。
- 后果：链律对 7/7 行不满足（bank1 的 registry-card-links.json 在补；补齐前记忆环处于违自家法状态，收口验收须显式核对）。

### O5（中）ledger 行 schema 未冻结
- 锚：`contract.json $.paths.iteration_ledger`（L67）；CHARTER.md L49 仅 "append-only"。无必填字段、无读数源 tag、无 pack ref 规定。
- 后果：append-only 而无 schema＝不可机械审计；`independent_readings`（L43）无字段可查读数出处（K5 的根）。

### O6（低）registry status 词表未冻结
- 锚：`errors/registry.json $.classes[*].status` 三种自由文本并存："fixed 20261216 commit 4297fe2"（L10）/ "open-class"（L26 等）/ "open-class (b3 pending)"（L41）；growth_law 的 dated correction block 在 JSON 形状上无落点字段。
- 补法：status 冻枚举＋classes 增 corrections 数组。

### O7（低）绿判四证未结构化
- 锚：`contract.json $.verification_split.apply_segments[0]`（L49）四证埋在操作串 "(coqchk -o + gate2 CLEAN + gate5 SELF-HIT + gate7 0/0 kept)" 内；`$.invariants_anti_hacking.green_claim_law`（L44）引用 "the four green evidences" 却无结构化枚举字段——可数但不可机检。

### O8（低）CHARTER 四反制 vs contract 六不变量漂移
- 锚：CHARTER.md L26-29 反制表 4 行；`contract.json $.invariants_anti_hacking`（L40-45）6 条。green_claim_law 半并入第 4 行（L29），**progress_law 在 CHARTER 全文缺席**。两正本读者各得一套防劫持清单。

### O9（中）judge/ 与 candidates/ 面读写权未冻
- 锚：`contract.json $.paths.judge`（L72）/`$.paths.candidates`（L70）。CP2 盲预注册（CHARTER.md L12、`$.prm_dependency.judge_loop` L60）只写成 words——无任何路径律禁止候选作者在判前读 judge/ 工件；候选格式正本（README）无 pin（K3 已列）。

---

## ③ 歧义面（执行席会读出两种做法·8 条）

### A1（高）skip 列表双读——可变面与反制面正面对撞
- 锚：`contract.json $.mutable_surface.gate_script_config_constants`（L36）明列 "skip lists" 为可改常量；`$.invariants_anti_hacking.compiled_tree_count`（L40）禁缩树。**同一动作**（编辑 skip 列表）两种合法读法：(a) 可变面授权自由改；(b) skip 增长仍须真侧车。优先级规则全文缺席——改 skip 列表恰是缩树最短路径。
- 补法：一句 precedence：可变面行使不得触发任何 anti_hacking 不变量；skip 列表 diff 逐候选入账。

### A2（高）温度钳位 <97 分支未裁——两读法其一与在案终裁相抵
- 锚：`contract.json $.thermal.temp_cap_user_note`（L54）只裁 clamp ≥97 分支（线留 98＋fail-loud 登记）；clamp **<97** 时两读：(a) 依用户令把线设 97；(b) 依 `$.thermal.protocol`（L52）所引终裁 839ae588 "never fall back to 96/97" 留 98。L54 自注已言 idle 钳位 96-97°、97 线可死锁起炮线——读法 (a) 恰引入自注警告的死锁。WAVE-ORDER.md L4 同歧（「由 doctor 实测 idle 钳位裁决」未言 <97 侧）。
- 补法：补 <97 分支的一句裁语（建议：TL98 终裁优先，97 线只在 doctor 实测钳位余量后由显式新令启用）。

### A3（中）"STALE deterministic recompile" 未定义触发
- 锚：`contract.json $.frozen_surface.certified_modules`（L31）。读 (a) 绿盘模块绝不重编；读 (b) 置 STALE 标即确定性重编。谁置 STALE、何条件置，全文无解。

### A4（中）MISMATCH 入册与 furnace-red 入册撞写权
- 锚：`contract.json $.prm_dependency.judge_loop`（L60）"MISMATCH = candidate voided + **error class registered**"；`errors/registry.json $.growth_law`（L4）入册触发＝"new **furnace red**"。PRM MISMATCH 是否算 furnace red？读 (a) 只炉红入册（MISMATCH 类无家）；读 (b) MISMATCH 亦入册（registry 出现 doctor 之外的第二个写者，席权未分）。

### A5（中）S2 的 gate5「扫描面」vs SELF-HIT 证据混淆
- 锚：`contract.json $.verification_split.run_segments`（L48）"gate1/4ext/5/6/7 **scan faces**" vs `apply_segments`（L49）gate5 **SELF-HIT**。green_claim_law（L44）禁绿判但未定义扫描面与 SELF-HIT 之分——keep/discard 文案可把 S2 gate5 当认证证据引用。
- 补法：一句定义 scan face ≠ SELF-HIT，keep/discard 禁引 S2 gate5 为闸语义满足。

### A6（低）"measured ambient + margin" 的 margin 无公式
- 锚：`errors/registry.json $.classes[4].doctor_signature.check`（E5，L40）。margin 取 max 样本？百分位？＋10s？执行席各取各值——提帽量即在此缝隙里。

### A7（低）"≈90% 覆盖" 是描述还是阈值
- 锚：CHARTER.md L11 run 行 "（不跑 S3 全树认证≈90% 覆盖）"。读 (a) 纯描述；读 (b) 覆盖下限阈值——若候选致覆盖降至 80%，run 是否作废两读。

### A8（低）push_law "GET reverify" 的比对目标未指
- 锚：`contract.json $.frozen_surface.push_law`（L30）舞步第六步 "GET reverify"——对 snap 全等？对必需检查清单？对 status state？两执行席可各走一路。另 `$.frozen_surface.set_head_at_mint`（L32）上游前进后是否复钉亦无律（at_mint 命名暗示信息性，非裁决）。

---

## 观测面（本席实测，非评判）

- `noise.json`：status=awaiting-doctor、samples_ms 三段全空、n_star=null、idle_clamp_c=null（Read 实测，2026-12-16）——K2 的污染面目前**尚未发生**，属窗口未关。
- `ledger.jsonl`：0 字节（`ls -la` 实测）——O5 的 schema 缺口尚无实例，须在首行落盘前冻 schema。
- registry E1/E2 已标 fixed（L10/L19）与 WAVE-ORDER.md L6 修复谱系（4297fe2）一致。

## 【不适用登记】（rocqwash-mcp-calling §三·2 律）

| 面 | 登记 |
|---|---|
| net_probe | 不适用：本席任务零网络（三份本地 JSON/MD 审读）；波前闸由 net0 席专责（WAVE-ORDER.md §2）。未实弹。 |
| tree_audit | 不适用：本席对象为契约 JSON/MD 面，非 .lean/.v 树；树健康审计非本席职责。未实弹。 |
| prm_pack | 不适用：CP① 组包为 pack1 席专责（evidence≥8 逐字-at-line），本席无候选主张可组包。未实弹。 |
| prm_score / prm_route | 不适用：盲判链为 oj1 席专责；本席产 critique 非判定行，误用即污染准入环。未实弹。 |
| prm_ledger | 不适用（MCP append 形）：八字段校准轮记录按波令落 `findings/prm-feedback/contr1.json` 文件面；本席不发 calibration 轮。未实弹。 |
| exp_append | **已实弹**（MCP 面，batch=SETCI-RSI-MINT-20261216，actor=contr1）。 |

## 【CLI-face 登记】

- Bash `ls -la`（列波目录/findings/errors——纯文件列举，非 gh/git/curl/node 四类）；其余读面全走 Read 工具与 MCP（capability_index/skills_get/exp_list/exp_get/exp_append）。无 gh/git/curl/node CLI 调用。
