# canon-critique.md · Adversarial Canon Review（SETCI-RSI-CANON-001 · canon-reviewer · fresh eyes · 禁改）

> **席**：canon-reviewer（正典对抗审读席·fresh eyes）。**纪律**：零 CPU 律全程遵守——禁编译/提取/认证；本席只读文件/解析/gh api 只读（本波未需 gh api，全部素材在盘）；**未改任何既有文件**（仅新建本 findings 件＋prm-feedback 落盘件，均属 ask 指定产出面）。
> **对象**：`CANON.md`（v1·42 行）＋`prescriptions.md`（v1·rx-librarian 铸·10 全链＋4 候补）＋`contract.json`；冲突对照面＝CHARTER.md、anchors.json、errors/registry.json、白皮书两件、cw-dispatch-protocol 条款 O、波模板两件——均为 ask 第④/⑤面点名的冲突对手方。

## 〇 · 判定行

**判定：CANON v1 骨架成立（八步/七步/处方库/偏离处置四件齐），但按字面执行暴露 31 处对抗审发现——可绕 6 · 歧义 9 · 冲突 9 · 缺失 7，全带 file:line/条款锚；收口全部走 dated 修正案或波主裁决（CANON.md:39 禁席内自释），无一处由本席动文件。**

---

## 一 · 实勘基座（本席跑了什么）

1. **锚指纹实测**（CLI-face 只读·`md5sum`）：`CANON.md`＝`4d85003901ba4e86a3b2241e5f98c798`、`contract.json`＝`62c4b8d7…`、`CHARTER.md`＝`20dd6ee6…`、`errors/registry.json`＝`1d734062…`、`wf-setci-rsi.dwf.ts`＝`b139c935…`、`candidates/README.md`＝`a2a7dcf9…`、`judge/pack-spec-template.json`＝`1e817b0e…`——七件与 anchors.json:27-35 **全数匹配**。`prescriptions.md` 实测 `3966fce938f7624b58e6ece65e16c4eb`，**不在** anchors 清单（→ CONF-9/MISS-4）。
2. **白皮书定位**（`grep`/`head`/`md5sum` 只读）：RX-03（prescriptions.md:113）与 registry E2（errors/registry.json:17）所引 "whitepaper §21.14" **不在** `attn/CI_Set.staging.md`；正本定位为 `D:/ComplexAnalysis/ConstructiveWorld-Set/docs/ci-ops-whitepaper-universal.md`（同步快照·正本在 Main 仓 docs·文件头 L1 自述·v1.17 20261212·实测 md5 `d2caecbba8d748d98587e476cecc1527`；§21.14 在其 L424）。`attn/CI_Set.staging.md`（20261129 基线）为**另一件**较旧的 Set 卷索引。`D:/CI_Set.md` 与 `D:/CI_Main.md` **本席实测均不在盘**（universal 白皮书 L25 row ⑦ 仍指向它们）。
3. **条款 O 定位**：`C:/Users/Live/.zcode/skills/cw-dispatch-protocol/SKILL.md:149-150`（first-lock-wins 条款 O 全文）＋:301（摘要行）。
4. **MCP 实弹**：`skills_get(rocqwash-mcp-calling)`＋`capability_index(mode=summary)`＋`exp_list()`（全量 26 条·无正典审读类卡）＋`exp_list(batch=SETCI-RSI-CANON-001)`（count=0·索引卡面数据）；`exp_append` 见回执。【不适用登记】见 §五。
5. **未跑**：零编译/零提取/零认证；未跑 gh api（无网络面需求）；`prm_pack/prm_score/prm_route/prm_ledger` 不适用（无盲判包/rows/三元组/校准轮可记）。

---

## 二 · 可绕面（BYP·6 条——八步/七步哪里可空转走过场）

### BYP-1 · P7 四证自报（读数通道未指定＋baseline 未配对读）
- **病灶**：P7 机械凭据只写「四证读数」（CANON.md:16），未指定读数通道与读数人。contract.json:64 `independent_readings` 明律「self-reported numbers are not evidence; all readings via gh/api direct reads」，但推炉席只读 CANON §一 即可**自读自报四证**而不违 CANON 字面。另：RX-10 禁手③已立「六件 0/0」与「baseline md5 未变」**必须同读**（prescriptions.md:388·GAP-[PA002]-2），CANON P7 只写 `gate7 0/0`，未含配对读——单读 0/0 可在 baseline 面被动过的情况下走过场。
- **改写建议**：P7 凭据改「四证 **gh/api 直读**炉日志行族锚留痕（禁自报）＋gate7 0/0 **与** `gate7_extract_baseline.json` pin md5 未变**同读**（RX-10）」。

### BYP-2 · R2 入册后不真修（§二无完成律）
- **病灶**：§一 header 带「缺步即未推送」（CANON.md:6），§二 header 只有「七步·固定序」（CANON.md:19）——**无「缺步即未修复」对应句**。R2 的登记册 diff 是可验凭据，但 R3「根因表」/R4「处方引用号」（CANON.md:25-26）无任何下游机械钩：登记后把 R3-R5 空转、修不动也不被判「未修复」。E 类 `open-class` 状态可无限期停留（errors/registry.json:27/:35/:43/:51/:59 均为 open-class 实例）。
- **改写建议**：§二 header 补「缺步即未修复」；R4 凭据落机检面（→ MISS-5）；R2 入册行带 R3-R7 完成状态字段（入册≠收口）。

### BYP-3 · P8 进展申报自报（contract 复核半未入正典）
- **病灶**：P8 凭据＝「申报行＋哨判」（CANON.md:17）。contract.json:66 `progress_law` 明律 declaration is **VERIFIED not declared**——apply 席须**重数** order 行数与 compiled=N 并记账。CANON 字面无复核步，按 CANON 走即可只申报不复核。
- **改写建议**：P8 凭据补「＋apply/独立席重数行（order/compiled=N 对推前态记账）」。

### BYP-4 · P4 舞步窗无单飞、重试无界
- **病灶**：「任何一步失败先复保护再重试」（CANON.md:13）——重试次数无界；relax→push→restore 窗口无单飞锁，双席并发时一席 restore 可覆另一席的 relax/mid-push（保护面竞态）。派发协议已有网络单飞/退避律（cw-dispatch-protocol SKILL.md:301 摘要「网络单飞30s间隔退避」），CANON 未引。
- **改写建议**：P4 补「舞步单飞（持锁者续作·条款 O 同构）＋重试上限 N 次·超限即停升格」。

### BYP-5 · 机械凭据无载体格式（系统性走过场面）
- **病灶**：P1「fetch 留痕」/P3「staged 数」/P5「侧车三查过」/P6「双验读数」（CANON.md:10-15）各步凭据均未指定**落盘载体**（哪件、什么格式、谁可复核）。「缺步即未推送」（CANON.md:6）的 enforcement 完全依赖凭据可查，凭据不可查则该句空转。
- **改写建议**：§一表加「凭据载体」列：每步凭据＝指名盘面件（如 findings/wave 卷行/ledger 行）＋行格式样板；无载体＝凭据不成立。

### BYP-6 · R1 定谳无证据格式（瞬态 rerun 洗白面）
- **病灶**：R1 凭据＝「定谳行＋对照读数」（CANON.md:23）——未强制 stderr 摘录/S14 分类。registry E11 律明文「无摘录＝UNCLASSIFIED，tee 重燃后才可信类」（errors/registry.json:90）；白皮书 §14 自愈边界铁令「非瞬态红 rerun 无效分类」（universal 白皮书 L7 修订注 v1.4）。R1 字面允许无摘录写「瞬态」→rerun→把内容红走成基建红。
- **改写建议**：R1 凭据补「定谳行**必附**捕获 stderr 摘录＋S14 分类；无摘录＝UNCLASSIFIED 禁定谳（E11 律引入）」。

---

## 三 · 歧义面（AMB·9 条——执行席会读出两义·逐条改写）

### AMB-1 · R1「内容红（人修）」与 R3-R6 席位修复矛盾
- **病灶**：「判 基建红（rerun 有效）／内容红（人修）」（CANON.md:23）。字面「人修」＝人工修复；但 R2-R7 全链是席位处方修复。两义：内容红到底等不等人工？
- **改写**：「内容红→R2 入册＋R3-R7 席位处方修复；仅涉冻结面/红线面或处方不可覆盖时升波主/用户」。

### AMB-2 · P2「四件套」未定义
- **病灶**：「候选件本地四件套复验＋gate1/4ext/6 前闸」（CANON.md:11）。「四件套」无定义面、无锚——两个执行席可数出不同四件。
- **改写**：点名四件（例：fresh json 前闸报告/gate 扫描件/vo 侧车对账/候选 diff 单变量断言——以波主定为準）或改「四件套（定义面见 §五指针）」。

### AMB-3 · R6「本地四闸」与 P2 三闸不一致
- **病灶**：R6「本地四闸复验」（CANON.md:28）vs P2「gate1/4ext/6 前闸」三闸（CANON.md:11）。四闸是哪四闸？字面无解。
- **改写**：两处统一点名同一闸单（如 gate1/4ext/5-pathprobe/6），或 R6 改「本地前闸复验（同 P2 闸单）」。

### AMB-4 · 裁决序首位「红线律白皮书」无路径无版本无锚
- **病灶**：CANON.md:4 只写「红线律白皮书」。实勘：名为白皮书的文件至少两族——《纯构造性纲领与红线律白皮书》（universal 白皮书 L19 row ① 引之·本席本波范围内未定位到该文件）与 `ci-ops-whitepaper-universal.md`（CI 运维白皮书·universal·快照 md5 `d2caecbb…`）；另有 `attn/CI_Set.staging.md`（staging 面·20261129 基线·**已落后** universal v1.17 20261212）。RX-03 引的 "whitepaper §21.14" 是后者；裁决序首位的更可能是前者。执行席可各读各的「白皮书」。
- **改写**：CANON.md:4 加括注指针对：「红线律白皮书＝《纯构造性纲领与红线律白皮书》（path+md5+版本）；CI 工艺律＝ci-ops-whitepaper-universal.md（path+md5+v1.17·快照禁侧改）」，或入 anchors（→ MISS-7）。

### AMB-5 · R4「先成新处方（dated 入库）再修」的双读
- **病灶**：CANON.md:26 vs CANON.md:34——「入库」是否等于「准入」？若等，新病修复在字面上不可能（→ CONF-2 死锁）；若不等，provisional 入库后能否作为 R4 引用仍两义。
- **改写**：见 CONF-2 改写（明确「本案新铸 provisional 处方可为 R4 引用·禁跨案复用·R7 炉证升正典」）。

### AMB-6 · R5 行话无锚：「首动作铁律」「切片预算」
- **病灶**：CANON.md:27 两个词面无定义、无引用面——无重件技能上下文的执行席读不出操作义。
- **改写**：各补一句定义或锚到定义面（如「首动作铁律＝首编译先排机械步（rerun/infra 探）后触内容面」；「切片预算＝单炮时长/件数帽（值面见 doctor noise 基线）」）。

### AMB-7 · P8「观测哨」身份未定
- **病灶**：「观测哨 keep/discard」（CANON.md:17）——观测哨是独立席还是本席自任？contract.json:4「零自设评判」下，若哨＝推送席自任即撞 PRM 依附律。
- **改写**：「观测哨＝独立席（指名）·判读走独立读数＋PRM 链；keep/discard 行留 wave 卷」。

### AMB-8 · R2「瞬态」判据未定
- **病灶**：「瞬态→rerun」（CANON.md:24）——瞬态的判定标准字面缺失（与 E5/E11 的 S14 纪律未接线）。
- **改写**：「瞬态＝S14 ambient-red（doctor noise.json 佐证样本 ≤7 天·contract.json:67）；同位同因第二红即确定性，禁二次 rerun（白皮书 §14 律）」。

### AMB-9 · 模板称「正典律（最高）」与裁决序冲突
- **病灶**：常设模板纪律行「正典律（最高）——推送走 CANON §一八步…」（wf-setci-rsi.dwf.ts:47）vs 裁决序「红线律白皮书＞contract.json＞本 CANON＞…」（CANON.md:4）——CANON 只居第三，模板却称其最高，席位可读出 CANON 压过 contract 的误义。
- **改写**：模板行改「正典律（程序法·裁决序见 CANON.md:4：白皮书＞contract＞CANON）」。

---

## 四 · 冲突面（CONF·9 条——与 contract/白皮书/条款 O 对撞）

### CONF-1 · 推送路线：白皮书「禁直推·走 PR」vs CANON P4/contract「relax 舞步直推」
- **对撞**：rank-1 白皮书族两处明律 Set 仓 **禁直推 main、须走 side branch+PR**——universal 白皮书修订注 v1.7「`enforce_admins=true` 如 Set 禁直推 main 须走 side branch+PR」＋v1.8「Set…`enforce_admins=True` 强分支保护禁直推 main」（ci-ops-whitepaper-universal.md:7 修订块）；RSI 家址内 `CI_Set.staging.md:25`（enforce_admins **True**·token 持方同受闸）/:28「未认证先并通道物理封死…**副作用已改道：我方 fixup 不再直推 main——走 side branch+PR+checks 绿+PUT merge**」/:79（直推被拒后 PR 通道首用实跑）。而 rank-3/2 的 CANON P4「PUT relax→push origin HEAD:main→PUT restore」（CANON.md:13）与 contract push_law（contract.json:50）把 **relax 直推**定装为正典。更复杂：同一 universal 白皮书 v1.17 又录「七舞直推 dd2261a→88c7837」收官正典基线（:7 修订块）——**白皮书族自身两说**。
- **改写建议**：dated 修正案明示 Set CI 推送双路线的正典地位：①舞步直推＝authorized 例外（载荷钉 `attn/_prot_v3c_*_20261210.json`·contract.json:50 已带）；②side branch+PR+PUT merge＝常规道（fixup 修复）；两道各自动哪几步（P 系映射）写进 CANON §一或新 §五，消 rank-1/2/3 文档对撞。

### CONF-2 · 新病修复死锁：R4 vs §三准入律 vs provisional 禁令
- **对撞**：R4「库无此病→先成新处方（dated 入库）再修」（CANON.md:26）⇄ §三「新处方准入＝真病案＋**验证实证**（炉对账或移除即复红）」（CANON.md:34）⇄ 同行「未验证处方标 provisional **禁直接推送面使用**」。首例新病：修前无炉证→处方只能 provisional→provisional 禁推送面使用→R6 的推送以它为 R4 引用即违规。**按字面，第一例新病不可修。**
- **改写建议**：CANON.md:34 限定 provisional 禁令的 scope＝「禁**跨案**将 provisional 处方用作无关推送面的修法引用」；R4 补「本案新铸 provisional 处方可为本次修复引用·推送行须带 RX 号·R7 炉证即升正典（CANON.md:29 已有升链·只差 scope 澄清）」。

### CONF-3 · P2 闸单漏 gate5 path-probe（处方库要求 vs 正典字面）
- **对撞**：RX-02 适用签名把对照件路径编审列为「推送前检 **P2 面**」（prescriptions.md:92）；RX-07 禁手「禁跳过 path-probe 直推（**P2 前闸** rc=0 凭据缺步＝未推送）」（prescriptions.md:282）——但 CANON P2 只列「gate1/4ext/6 前闸」（CANON.md:11）。正典字面无 path-probe，处方库却把它算进 P2 缺步——同一裁决序内两面对撞（E1/E6 已是真实红因，errors/registry.json:8/:49）。
- **改写建议**：P2 凭据改「gate1/4ext/6 前闸 rc=0＋CONTROL_BASES path-probe 活性探（RX-07）」。

### CONF-4 · R1 二值定谳 vs E11 UNCLASSIFIED 律
- **对撞**：R1 只给「基建红／内容红」两枝（CANON.md:23）；registry E11 律明文无 stderr 摘录＝UNCLASSIFIED、禁猜想归类（errors/registry.json:90）；contract timeout_change_law 以 S14 分类为提帽前提（contract.json:63）。R1 缺第三枝，强制二选一即逼席内猜想归类。
- **改写建议**：R1 改三枝「基建红（rerun 有效）／内容红（R2-R7）／UNCLASSIFIED（tee 重燃后重定谳·禁动帽）」。

### CONF-5 · P7/P8 弱于 contract 两独立读数律
- **对撞**：contract.json:64 `independent_readings`（自报数字不是证据）与 :66 `progress_law`（declaration VERIFIED not declared·须重数）是 rank-2 在效律；CANON P7/P8 凭据（CANON.md:16-17）字面弱于之——只读 CANON 的席即欠合规（裁决序 CANON.md:4 自己说 contract 治 CANON，但执行席主要消费 CANON §一表）。
- **改写建议**：见 BYP-1/BYP-3 改写——把两条 contract 律的字面搬进 P7/P8 凭据列。

### CONF-6 · §二无 first-lock-wins vs 条款 O 与 RX-01 禁手⑤
- **对撞**：条款 O 明律「first-lock-wins：同主件双席对撞时，先合法立锁并读回 self 者全权续作，后至席即让位退出留痕」（cw-dispatch-protocol SKILL.md:149-150；摘要 :301）；RX-01 禁手⑤「兄弟修复锁（first-lock-wins·零推送零抢跑零 mid-flight 干预）」（prescriptions.md:49）。但 CANON §二（CANON.md:19-29）无任何锁步——双席可同入同一红的 R1-R5，只在 P1 对齐时才被 non-fast-forward 拦（mid-flight 双修不被防）。
- **改写建议**：§二 header 或 R1 加「R0 同红互斥锁（first-lock-wins·锁读回留痕；后至席让位）」。

### CONF-7 · CANON 自述「anchors 待钉」vs anchors 已钉（本席实测）
- **对撞**：CANON.md:41 落款「anchors 待钉」；但 anchors.json 修正案 2026-12-19c 已录「CANON.md added and pinned (7th anchor)」（anchors.json:23-25）且本席 `md5sum` 实测 CANON.md＝`4d850039…` 与 anchors.json:34 逐字匹配。正典自述过期，可被读成「锚还没钉→anchor 纪律未生效」。
- **改写建议**：CANON.md:41 落款改「anchors v7 已钉（2026-12-19c）」——走 dated 修正案顺手改。

### CONF-8 · CHARTER「S3 终验四证→舞步直推」vs CANON §一「推后盯证」
- **对撞**：CHARTER apply 行「唯一准入＝prm_ledger admitted＋--state 复读自证→**S3 终验四证→（涉仓面才）舞步直推**」（CHARTER.md:13）与 contract apply_segments「S3 full certification…kept」（contract.json:73）——四证在**推前**本地终验。CANON §一 P2 只有 gate1/4ext/6 三闸（CANON.md:11），四证在**推后** P7 才盯（CANON.md:16）。两文档给出相反的时序：CHARTER=verify-then-push，CANON=push-then-watch。若按 CANON 走，未过本地 S3 的 head 直上 main，红主炉再走 §二——CHARTER 的准入序被绕过。
- **改写建议**：dated 修正案二选一：①P2 增「本地 S3 四证（coqchk -o＋gate2/gate5/gate7）终验」步；②CANON 明示 Set main 推送道 S3 本地终验豁免、四证唯一承载面＝P7 炉读（并同步改 CHARTER:13 措辞）。

### CONF-9 · prescriptions.md 未入锚 vs「唯一合法修法源」地位
- **对撞**：contract canonical_law「prescriptions.md = sole legal repair-method source」（contract.json:52）＋self_anchor「mismatch is a redline stop」（contract.json:69）——但 anchors.json 锚表七件**不含** prescriptions.md（本席实测该文件 md5 `3966fce9…`·清单 anchors.json:27-35 无此行）；修正案 2026-12-19c 自述「prescriptions.md pinned post-CANON001 wave by wave owner」（anchors.json:24）——即**现在进行时**未钉。唯一修法源在钉前存在无侦测静默改面。本波判定席已被模板指示将此列为 blockers 必报（wf-setci-rsi-canon-001.dwf.ts:75）。
- **改写建议**：波主 post-wave 立即将 prescriptions.md（md5 实测值）补入 anchors（第八锚）；升链后 registry/处方修正走 dated 修正案。

---

## 五 · 缺失面（MISS·7 条——该入正典未入的操作）

### MISS-1 · rerun 正典形
- **缺**：R2「瞬态→rerun」（CANON.md:24）无形态表：谁可 rerun、几次、怎么记账、同红二现怎么办。在效律散在：白皮书 §14 自愈边界铁令「非瞬态红 rerun 无效分类」（universal :7 v1.4 注）、self-heal heal 腿「环境红自动 rerun·内容红硬闸只诊断」（CI_Set.staging.md:15）、§21.5 rerun-failed-jobs 律（universal :7 v1.13 注）。CANON 未收编。
- **建议**：R2 补 rerun 子表：rerun ≤1 次/红·同位同因第二红即确定性；rerun 行 append ledger.jsonl；rerun 只重燃禁改 yml。

### MISS-2 · PR 回收正典
- **缺**：side branch+PR+checks 绿+PUT merge 路线（CI_Set.staging.md:28/:79「直推被拒后的新通道首用」）及 rerun-failed-jobs 复用原 merge commit→fixup 落岸须新 synchronize（rerun 白跑判例）（CI_Set.staging.md:57）均未入 §一——PR 道落地时哪几步适用（P3 签名/P6 双验/P7 盯炉映射到 PR checks）无正典形。
- **建议**：§一加「PR 道映射表」（或新 §五）。

### MISS-3 · 回滚/回退正典形
- **缺**：推后坏绿只有 §二 fix-forward 一条路；revert 形未定。P4 mid-fail 只给「先复保护再重试」（CANON.md:13），无「中止推送/半推状态恢复」形。
- **建议**：§四或 R1 加回退枝：坏绿可 revert（亦走 §一八步·同点名律）＋P4 失败中止形（复保护→abort→留痕升格）。

### MISS-4 · prescriptions.md 第八锚（=CONF-9 收口件）
- post-wave 义务，波主落锚即闭合；本席实测待钉状态在案。

### MISS-5 · R4「处方引用号」无机检载体
- **缺**：R4 凭据「处方引用号」（CANON.md:26）无承载面——commit message 未要求携带；ledger 行 schema 冻结无处方字段（contract.json:68·新增字段须 dated 修正案）。引用全凭自觉，BYP-2 的机械钩缺位即源于此。
- **建议**：commit trailer 约定 `Prescription: RX-xx`＋dated 修正案给 ledger 行加可选 `rx` 字段（或入 PRM pack evidence 行）。

### MISS-6 · §二「缺步即未修复」完成律
- 见 BYP-2——§一有（CANON.md:6）、§二无（CANON.md:19）。

### MISS-7 · 白皮书锚块
- 见 AMB-4/CONF-1——CANON.md:4 需指名两件白皮书的 path+md5+版本；`attn/CI_Set.staging.md`（20261129 基线）落后 universal v1.17（20261212），无锚即有席读旧卷的风险；universal 白皮书 L25 row ⑦ 指向的 `D:\CI_Set.md`/`D:\CI_Main.md` 本席实测**不在盘**，指针悬空亦应一并修。

---

## 六 · 附记（N-1·不计数·处方库引用精度观察）

- RX-03/registry E2 引「whitepaper §21.14 坑①」（prescriptions.md:113·errors/registry.json:17）。实读 universal 白皮书 L424-426：坑①字面＝**GITHUB_TOKEN 不自动入进程 env→yml 显式映射**；COQLIB/ROCQLIB 注入律是该节「yml env 显式映射」纪律的**律面推广**，非坑①原案。建议 prescriptions 在 RX-03 出处锚加「（律面推广·非坑①原病）」防后席按字面找错病。此为 rx-librarian 产物的精度注，不动文件（本席禁改）。

## 七 · 【不适用登记】＋CLI-face 登记

- `tree_audit` 不适用：本席零编译/零树动作，无 .lean/.v 树健康审计对象。
- `prm_pack/prm_score/prm_route/prm_ledger` 不适用：对抗审席无候选主张、无盲判包、无 rows、无校准轮——反馈走八字段落盘件 `findings/prm-feedback/canon-reviewer.json`（rx-librarian.json 同形判例）。
- 【CLI-face 登记】本席全部解析走只读 CLI：`md5sum`（锚/白皮书指纹 9 件）、`grep`/`head`/`sed -n`/`ls`（定位与引文行号）。未动 python；未跑 gh api（无网络需求·如实登记）。
- MCP 实弹消费：`mcp__rocqwash__skills_get`、`mcp__rocqwash__capability_index`、`mcp__rocqwash__exp_list`（×2）——面名与活名册一致。

## 八 · 本席未覆盖（如实）

- 未实读《纯构造性纲领与红线律白皮书》本体（本波范围内未定位到该文件——恰为 AMB-4 论据本身）。
- 未验 CI_Set.staging.md 与 universal 快照的逐节同步差（只比对了两文件的身份与日期面）。
- 未验 GitHub 侧分支保护现值（enforce_admins 现场读数需 gh api·零 CPU 律下未发网络调用；CONF-1 的两侧引文均为在盘文书）。

—— canon-critique 落盘 20261219·canon-reviewer 铸·禁改合规（本席只新建本件与 prm-feedback 件）——
