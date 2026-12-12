# ADJUDICATION-orchestration —— 编排三卷裁决和解卷（机械合并·禁人裁）

- 卷面: `derivations/ADJUDICATION-orchestration.md`（本波写入件之一·写域仅 `D:/ComplexAnalysis/rocqwash/engine/orchestrator/derivations/`）
- 判定席: 裁决和解席（formal merge seat·max 4 rounds·机械合并·禁人裁）
- 判定日: 2026-12-12
- 输入卷（三卷·全文已读）:
  - `derivation-plan-tier.md`（155 行·档位推导·结论 T2）
  - `derivation-spawn-contract.md`（478 行·席出生契约 SPC-1..SPC-14）
  - `derivation-loop-contract.md`（236 行·迭代环契约 §1-§7）
- 合并法（ask 点名四条·逐条执行）:
  1. **判据按 id 统一**（criteria unified by id）——§2
  2. **分歧两方并录逐字**（divergences both-blocks verbatim）——§3
  3. **判据优先级序裁决**（criteria-precedence decides）——§1 声明·§4 执行
  4. **证真证伪同价**（proof-of-true and proof-of-false equal weight）——kill 证据与 pass 证据同一表格读出（§2 判词列·§4 淘汰行与胜出行同格式同权重）
- 决策面: `derivations/decision.json`（机器可用·五顶键严格形）——落位裁定见 §5

---

## §0 第零步申报（已载技能＋已读卡）

- skillsLoaded: `cw-heavy-piece-joint`（v1.0 全文·Skill 工具装载成功）＋ `cw-ci-sop`（v2.17 现行面·Skill 工具装载成功）
- cardsRead: `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`（点名卡·全文 57 行已读；grep 命中 MEMORY.md 索引行 1）
- named paths read: `D:/ComplexAnalysis/rocqwash/engine/rwf_spec.py`（docstring 契约 :3-171＋CLI main :851-867）＋ `D:/ComplexAnalysis/rocqwash/engine/rwf_run.py`（八段 :13-41＋journal/feedback 契约 :43-104）
- 裁决依据源: derivations/ 三卷全文＋本 ask 给定的合并法与 decision.json 键形＋§6 所列本席当场实跑输出

---

## §1 优先级序（本席声明·机械合并规则）

| 级 | 依据 | 用途 |
|----|------|------|
| P0 | 构造性宪法（形式化推导纪律·零跳步·计划形 schema 可机检·用户令 20261212 再申） | 一票否决级 |
| P1 | 引擎代码面 > 散文面（code is authoritative；spawn 卷 §5 优先规则·源锚 `carriers/README.md:42-44`） | 卷间 argv/行为分歧裁决 |
| P2 | 硬闸/禁忌级条款（cw-ci-sop 禁忌「违者即停」级）> 经验阈值（cw-heavy-piece-joint §八自承「一切阈值为经验值非机制推导」） | 环纪律判读 |
| P3 | 新判例 > 旧判例（判定日序） | 同源冲突平局 |

证真证伪同价: 被证伪的块（如 ADJ-X1 甲块 argv 字面）与被证真的块（如 T2 档位）在同一张表以同一格式并录——拒收不是丢弃，是记录在案的裁决。

---

## §2 统一判据表（按 id 统一·26 行）

统一规则: 三卷判据表按**实质同一性**并卷——实质相同的判据共享一行（来源 id 并注）；实质不同的判据即使短 id 撞名也分行（PT-C1 覆盖 ≠ SP-C1 四门 ≠ LP-C1 环条件）。27 源行 → 跨卷同质合并一对（SP-C10≡LP-C7，双方同引 `rwf_run.py:43-65/:1132-1151`·判词一致）→ **26 统一行**。全部 26 行判词 = held（三卷内部无判据级冲突）。

| 统一 id | 来源 id | 判据实质（一行） | 依据锚 | 判词 |
|---------|---------|------------------|--------|------|
| ADJ-C01 | PT-C1 | 覆盖: 查表面须覆盖现役请求类；T1 词表封死 14 scenario＋24 动作名，表外类实测存在（本推导类自身即表外） | PT 锚 A/C；本席实跑 routing.jsonl=8 行·index mcp_routing=14·total_docs=272 | held |
| ADJ-C02 | PT-C2 | 确定性: 计划形须 schema 可机检、逐步可引原子（零跳步律） | `rwf_spec.py:10-115`（严格形＋R1-R6）＋宪法形式化推导纪律 | held |
| ADJ-C03 | PT-C3 | 误差经济学: 错计划爆炸半径 vs GAP 拒收延误须有界 | 点名卡 :44（zb22 虚报 wound_closed=true·1847 件 115M 返工）；cw-heavy-piece-joint §4.8 | held |
| ADJ-C04 | PT-C4 | 生长: 档位须让 index 生长（沉淀环＝架构必需） | PT 锚 B/E＋PT 卷 §四.6-7 | held |
| ADJ-C05 | PT-C5 | 经济: 规划席成本 vs 人手铸计划成本；触发频度有界 | `task_intake.py` docstring（零 LLM 装配）；`rwf_run.py:24-29` | held |
| ADJ-C10 | SP-C1 | 第零步＝四门固定序（技能/卡/文书/约束）＋typed 申报模板收尾 | `task_intake.py:60-76, 605-624` | held |
| ADJ-C11 | SP-C2 | 技能装载三段: Skill 工具先行 → `skills_get` MCP 兜底 → 双败响亮登记禁静默 | `task_intake.py:436-457, 198-202` | held |
| ADJ-C12 | SP-C3 ≡ LP-G3 | PRM 判定在收口不在出生/派发（席级 P1 五点链·波级 P2 第六段）；无包窗口判 INSUFFICIENT 如实·禁 MATCH | `rwf_run.py:13-41`；`prm_close.py:5-19, 96-100`；点名卡 :22/:30 | held |
| ADJ-C13 | SP-C4 | 约束原子按 artifact-type A/B/C 族分组；标签无盘面正典·常设 GAP 行随块下发 | `task_intake.py:172-196, 460-503, 78-101`（GAP-[ROUND3]-INTAKE-ABC-FAMILY） | held |
| ADJ-C14 | SP-C5 | 候选卡帽 8＝硬顶；超 8 请求＝用法故障，禁静默截断 | `ask_transform.py:44-48, 147`；engine README:412-414 | held |
| ADJ-C15 | SP-C6 | typed 申报闸: 首回复缺报/虚报 skillsLoaded/cardsRead/standards＝机械拒收 | `task_intake.py:204-210`；engine README:256-258 | held |
| ADJ-C16 | SP-C7 | `result_schema_ref` 仅形检＋随槽下传；机械结果 schema 校验**未实现**；判读落 receipt_adjudicator 槽 | `rwf_spec.py:327-331`；`rwf_run.py:1113-1114`；REPLICATION-MAP.md:33（GAP-SPAWN-R2） | held |
| ADJ-C17 | SP-C8 | 模型席驱动＝第三 carrier 形: 落一文件＋registry 绑定即准入·零 runner 改动 | `dry_run.py:18-22`；carriers README:140-160；engine README:117-133, 389-393 | held |
| ADJ-C18 | SP-C9 | 结算货币＝spool 包 `{seat,state,evidence}`·state ∈ PASS\|FAIL\|SKIPPED-honest；不可达/拒席＝SKIPPED-honest 带因·禁伪造回执 | `dry_run.py:59-72, 110-116`；engine README:142-147 | held |
| ADJ-C19 | **SP-C10 ≡ LP-C7**（合并行） | 席结算＝content-hash 回放；journal 五键行只追加；resume=replay；同 step_id 末行＝现结算；零墙钟入卷 | `rwf_run.py:1132-1134, 1136-1151, 43-65`；`rwf_spec.py:142-158`（PH-C9-REPLAY-DIVERGE） | held |
| ADJ-C20 | SP-C11 ≡ LP §3.2 轮帽落位律 | 注入＝paths-not-contents: 槽表只携 path/id；轮次词面属易变值禁烘进 ask 模板（R2 屏含 CJK 轮次形）；可调常量进控制流 | `rwf_run.py:1022-1035, 1125-1131`；`rwf_spec.py:109-121`；workflow-mode 原子缓存七律四 | held |
| ADJ-C21 | SP-C12 | 签发 ask 字节在 hooks 前钉死（ask_sha256）；ask_transform 只追加（签发 ask 保持前缀位） | `rwf_run.py:1129-1131`；`ask_transform.py:30-39` | held |
| ADJ-C22 | SP-C13 ≡ LP §3.5 PRM 落位 ≡ PT §六 | 每次 PRM/MCP face 调用落一行九字段五类反馈行；空槽也跑；零调用＝零行如实·禁虚铸 | `rwf_run.py:66-75, 127-132, 1320-1328`；点名卡 :22（G1） | held |
| ADJ-C23 | SP-C14 ≡ PT §四.6 | 现役注册态: before_intake=task_intake.py·receipt_adjudicator=prm_close.py·其余三槽空；feedback_sink＝沉淀铸字员天然首任 | `engine/plugins/registry.json`（本席逐字实读·与两卷记载全同） | held |
| ADJ-C30 | LP-C1 | 环绿＝映射闸集全成员**同一盘面一致态**齐证；编译类＝四证合取（RC/PA/MAGIC/MTIME）缺一即非绿；mtime 单证无证据力 | cw-ci-sop born-in-place 绿判四件套＋假绿五变体族谱；`rwf_run.py:19-23` | held |
| ADJ-C31 | LP-C2 | 轮帽＝同目标重试 **3**；帽是给升级阀的·不是给盲改的（回归经验值·如实标注） | cw-heavy-piece-joint SKILL.md:109 | held |
| ADJ-C32 | LP-C3 | 升级阀＝同目标**连续两轮失败**→升级派工方附三要素；阀在帽内先响非帽尽才响 | cw-heavy-piece-joint SKILL.md:110/:41 | held |
| ADJ-C33 | LP-C4 | 螺旋信号＝同一错误信息 ≥2 轮；换错误逐个消灭＝新信息＝健康推进不属螺旋 | cw-ci-sop 禁忌 16；原子 batch-diagnose-before-serial-compile-20261125 | held |
| ADJ-C34 | LP-C5 | 分支路由以 round3 routing 原子为准·一跳到正本·不孤域裁 | `routing.jsonl` RT-01..RT-08（8 行本席实数）；cw-heavy-piece-joint §〇 三问 | held |
| ADJ-C35 | LP-C6 | 种子负例: 派发方封存 ≥3 假绿行混入第四轮试点判读集；lane 包禁带 data/；判席 MATCH 到负例＝判席面破（硬红·禁降级） | 点名卡 :48；:22（INSUFFICIENT 禁 MATCH 对全部行同一适用） | held |
| ADJ-C37 | LP-C8 | 报告标准: 每结论附 path:line 或命令＋输出；未实跑记「未运行」；缺口如实标注不代铸 | cw-heavy-piece-joint §4.8⑧；cw-ci-sop 禁忌 10 fail-loud | held |

注: LP-C7（记账判据）并入 ADJ-C19 行（跨卷同质·判词一致）；无判据因优先级被杀——26 行全 held。

---

## §3 分歧并录（两方逐字·优先级合并）

### 3.1 源卷内携入（8 条·逐字引源卷·源席已机械合并·本席复核无矛盾维持原判）

**spawn 卷 §5（4 条·优先规则: code authoritative over prose）**——逐字:

> 1. **PRM face resolution order.**  `README-rwf-run.md:112-114` states `--prm-faces DIR` first; the code resolves the registry file `plugins/prm_faces.json` first (when it names all three faces), then `--prm-faces DIR` (`rwf_run.py:664-702`).  Merge (code wins): the spawn contract states registry-file-first; the doc discrepancy is already logged for the runner seat (`engine/README.md:466-470`).
> 2. **`result_schema_ref` "resolved by the engine at load".**  Claim: `rwf_spec.py:54-55`.  Actual: shape check only + slot carry; no mechanical validator (`REPLICATION-MAP.md:33`).  Merge (code wins): SPC-7 records the honest state; the claim is GAP-SPAWN-R2.
> 3. **PRM faces deployment path.**  `resolve_prm_faces` searches `--prm-faces DIR` and `plugins/prm_faces.json` (`rwf_run.py:664-702`), but the canonical faces directory on this machine is the PRM release tree (`PRM-release-package-20261212/faces`), not a repo-internal `faces/` (card mu-gap-verdict-20261210, "two debts" row; `prm_faces.json` names the four faces).  Merge: deployment debt, registered as **GAP-SPAWN-FACES-DEPLOY**; the wave launcher passes the canonical dir via `--prm-faces` or `prm_faces.json` content.
> 4. **carriers/README line-number drift.**  Cited runner line numbers have drifted (e.g. `_resolve_carrier` cited as `:523-539`, now `rwf_run.py:539-556`).  Merge: cosmetic staleness; docstrings win (`engine/README.md:472-476`).

**loop 卷 §4（4 条 D1-D4·判据优先级序）**——逐字:

> | D1 | 「三轮 escalate 律」读法 | 字面: 满 3 轮即升级 | 修正: 同一错误 ≥2 轮才螺旋·换错误＝新信息＝健康推进 | cw-ci-sop 禁忌 16 为「违者即停」级；轮帽阈值为经验值（cw-heavy-piece-joint §八自承「一切阈值为经验值非机制推导」）；cards 原子明记「被误读」 | 阀＝同错误两败（硬）；帽＝3（预算界）；第三轮起同战术需新证据（SKILL.md:90）——三件并行不互代 |
> | D2 | 四证 vs 五证广度 | ask 点名四证 | REPL 假绿律列编译五证（另含日志零 Error） | 无实冲突: 绿判四件套第②证本就捆绑「日志 Closed＋无 Error 行」（cw-ci-sop:130） | 采用四证命名（与 ask 对齐）·PA 证内涵含零 Error 行·五证面作为四证②的展开注记 |
> | D3 | expect_rc 单值 vs 退码污染矛盾形 | 闸声明唯一可收退码 | 三证矛盾形（Closed＋vo 新＋EXIT=1）需单道复跑取干净码 | 互补两域: 前者是闸形规范（rwf_spec.py :66-68）·后者是病理处置（红件六桶 4） | rc 证＝「rc==expect_rc 且无证间矛盾」；矛盾态触发复跑分支·永不判绿（§3.1 条 4） |
> | D4 | 阀响时点 vs 帽尽时点 | 阀响即升级走人 | 阀响后帽未尽还可再一轮 | SKILL.md:41 为次序正典（「分诊＋升级阀未尽→按帽再一轮；已尽→派工方配方」） | 阀先响·升级材料随行；帽未尽可按帽再磨一轮·已尽即转派工方配方；墙族跨 ≥2 代短路优先于余帽（§3.2 次序正典） |

**plan-tier 卷 §五: 无**（逐字: 「三候选在优先级序下无存活分歧……无需合并仲裁」）。

### 3.2 本席新勘卷间分歧（2 条·当场实跑定谳）

**ADJ-X1·rwf_spec 调用 argv 形**（两方并录·P1 代码优先裁决）:

- 甲块（plan-tier 卷 :124 逐字）: 「首个 gate＝`python -I rwf_spec.py --spec plan.json`（expect_rc=0）」
- 乙块（spawn 卷 :402 逐字）: 「the spec face validates the wave before the runner takes it (`python -I engine/rwf_spec.py validate <spec.json>`, `carriers/README.md:155-157`)」
- **本席实跑定谳**: `rwf_spec.py:851-867` 实读（Read 本会话）——argparse 子命令 `validate`＋**位置参数** `spec`＋选项仅 `--journal`/`--step-id`；另有 `selftest` 子命令。`--spec` 旗标不存在。
- **机械合并（P1·代码优先）**: 正典形＝乙块 `validate <spec.json>`；甲块 argv 字面**证伪记拒**（甲块意图——计划先自验证的第一 gate——存活，仅 argv 字面按代码纠正）。计划卷后续铸造以乙形为准。

**ADJ-X2·routing 原子计数 8 vs 14**（两方并录·实测互容非矛盾）:

- 甲块（loop 卷 §0/§3.3 逐字）: 「round3 routing 原子为准……RT-01…RT-08 全 8 原子」
- 乙块（plan-tier 卷 锚 A/C 逐字）: 「`mcp_routing` = **14 条路由**……**8 条来自 round1-2-discussion**（与 atom_sources `routing.jsonl lines=8` 对上）＋ **6 条各锚一份具名文书**」
- **本席实跑定谳**: `grep -c "" routing.jsonl` = **8**；`python -I` 读 index.json → `mcp_routing= 14`、`total_docs= 272`。
- **机械合并**: 两面非矛盾——routing.jsonl 文件行（8）⊂ index mcp_routing 条目（14）。两块全真并录；查表腿匹配域＝index mcp_routing（14）∪ 沉淀流；环分支表锚位＝routing.jsonl 8 原子。以 PT 锚 C 出身分账为准源。

---

## §4 档位终审（判据优先级序执行录·逐项评估）

| 候选 | P0/P1 杀伤 | P2 合判 | P3 复核 | 判词 |
|------|-----------|---------|---------|------|
| T1 纯查表 | 无宪法级违反（查表输出确定性合格·ADJ-C02 过） | **C1 覆盖实测不合格**（14 类封死·表外类实证存在）＋**C4 生长结构性缺失**（输出空间=输入空间·index 永不生长）→ P2 双杀 | C3 延误成本反噬（GAP 积压实录·点名卡 :50）佐证 | **rejected**（保留为 T2 失败分支的退化特例——T2 红分支严格不弱于 T1） |
| T2 查表先行＋受限规划席＋沉淀 | 无违反 | C1 覆盖=查表面∪规划通道·C4 沉淀即生长环·双合格 | C3 错误半径有界（rwf_spec 严格形/journal/gates/dry-run 既有机械件承载）＋C5 成本随覆盖单调降·无矛盾 | **accepted（终审档位）** |
| T3 自由 LLM 规划 | **P0 一票否决**: 无 schema 绑定 ⇒ 计划形不可机检 ⇒ 零跳步律违（ADJ-C02 宪法级） | 不再评估（优先级序上被杀候选不参与下游判据） | 不适用 | **rejected** |

**终审: plan_tier = T2**。这是 PT 卷 §四决策规则（P1·C2 一票 → P2·C1+C4 合判 → P3·C3+C5 复核）的自然读出，本席独立复核三卷后无新证据推翻——维持。

**T2 施行细则落点**（PT 卷 §四 1-9 条全收为决策面）: 查表腿（task_intake·registry 在役）／miss ⇒ GAP-[PLAN]-[n] 登记＝HP1 人审点／计划双件束（plan.json 过 rwf_spec 现役面＋derivation-plan-<id>.md 判据卷·判据可引机械 gate）／规划席＝普通 seat（carrier 派发·paths-not-contents）／规划红 ⇒ 落回 T1 行为／沉淀触发＝收口＋adjudicator 接受 ⇒ feedback_sink 铸新路由原子入 routing-sediment.jsonl／查表面即刻吃生长（fragment）·canonical 重建走既有审计＝HP2 人审点／journal 记账＋PRM 反馈九字段契约。

---

## §5 决策面 decision.json（落位裁定·含写域冲突并录）

**写域冲突（两方并录·机械合并）**:

- 甲块（ask 任务体逐字）: 「emit the machine-usable decision D:/ComplexAnalysis/rocqwash/engine/orchestrator/decision.json」
- 乙块（同一 ask 末行逐字）: 「Write-scope: D:/ComplexAnalysis/rocqwash/engine/orchestrator/derivations/ only.」
- **机械合并（P0/P1·约束性指令优先于散文路径提及）**: 决策面落位 `derivations/decision.json`（写域内）；orchestrator 根路径为**请求路径但越写域·本席不写**，如实并录于此——若需根位副本属派发方侧动作，非本席写域。

**decision.json 键形**（五顶键严格形·多键少键皆违形——与 rwf-wave/1 严格形同纪律）:

```
{ "plan_tier": "T2",
  "criteria_lines": [ 26 rows: {id, sources, rule, anchor, verdict} ],
  "spawn_contract": { four_gates, typed_declaration, constraint_families,
                      candidate_cap, prm_bands, packet_keys(16 strict),
                      receipt_shape, spawn_signature, result_schema_ref, gaps(4) },
  "loop_contract":  { green_condition, evidence_four, round_cap, escalation_valve,
                      spiral_signal, third_round_rule, wall_family_short_circuit,
                      branch_table_ref, gap_laws(5), seeded_negatives, journaling },
  "sedimentation":  { trigger, sink_slot, registration_state_today, artifact,
                      gate, lookup_surface, canonical_rebuild,
                      human_review_points(HP1/HP2), fallback } }
```

内容全英文 ASCII（机器面语域律）；判据行与 §2 表一一对应。

---

## §6 本席实跑命令与输出（全部为判定席当场实跑）

| # | 命令（逐字） | 输出/判读 |
|---|--------------|-----------|
| 1 | `ls "D:/ComplexAnalysis/rocqwash/engine/orchestrator/derivations/"`（ask 点名首命令·原样） | `derivation-loop-contract.md`／`derivation-plan-tier.md`／`derivation-spawn-contract.md` |
| 2 | `grep -ril "mu-gap-verdict-20261210" <memory 根>` | `MEMORY.md`＋`mu-gap-verdict-20261210.md` 两命中 |
| 3 | `find "D:/ComplexAnalysis/rocqwash" -name "rwf_*.py"` | `engine/rwf_spec.py`·`engine/rwf_run.py`·`install/hooks/rwf_live_hook.py` |
| 4 | `wc -l` 五文件 | 三卷 155/478/236 行·rwf_spec.py 876 行·rwf_run.py 1886 行 |
| 5 | `grep -n "def main\|argparse\|add_argument\|sys.argv\|validate" rwf_spec.py` ＋ Read `rwf_spec.py:851-867` | CLI＝子命令 `validate`（位置参 spec＋--journal/--step-id）＋`selftest`——ADJ-X1 定谳锚 |
| 6 | `cat engine/plugins/registry.json` | 五槽原文: before_intake=["task_intake.py"]·receipt_adjudicator=["prm_close.py"]·其余三空——ADJ-C23 本席亲证 |
| 7 | `grep -c "" …atoms/routing.jsonl` | `8`——ADJ-X2 甲块实证 |
| 8 | `python -I -c …index.json…` | `mcp_routing= 14`·`total_docs= 272`——ADJ-X2 乙块实证（PT 锚 A 复算咬合） |

---

## §7 PRM/MCP 反馈行（本波如实）

本波（裁决和解席）**未调用任何 PRM/MCP face**——全部工作为文件读＋grep/python -I 实勘＋技能装载（§6 清单）。落反馈行数＝**0**（如实·不虚铸；虚报＝点名卡 G2 律同罪）。机制件在引擎: 九字段五类行落 `journal/<wave-id>.feedback.jsonl`（`rwf_run.py:67-75`）——后续波凡调用必循此回流。

---

## §8 诚实边界（未跑/未寻获/开放债·本席不代铸不代清）

1. **未跑**: 引擎自检全家（rwf_spec/rwf_run/task_intake/ask_transform/registry selftest）——本席零引擎代码改动·不触发回归义务；三卷所引 selftest 账（14/14·13/13·9/9·12/12）为源卷/卡面转抄非本席实测。无 gate 实执行·无 coqc 实编（本席为合并席·无工件过环）。
2. **未寻获**: 无——本席所需锚全部落位（三卷全文·点名卡·两引擎 face·registry.json·routing.jsonl·index.json）。
3. **开放债全录（自三卷携入·零新增零代清）**: GAP-SPAWN-R2（result-schema 机械校验缺位）·GAP-SPAWN-WIRE（逐席注入束未接线·`rwf_run.py:1157-1158`）·GAP-SPAWN-ASYNC（回放冻结为语义约束非已实现护栏）·GAP-SPAWN-FACES-DEPLOY（PRM faces 正典路径＝部署值）·GAP-[ROUND3]-INTAKE-ABC-FAMILY＋第六例外判据 GAP·PT 原子引用检查器（§四.3 后铸件·规格已裁定实现归后波）·PT 沉淀流 fragment 读取面（§四.7 未实现未测）·rwf PRM 收口 faces 路径定装债（正典＝PRM-发行包-20261212/faces）。
4. **阈值诚实声明**: 统一表内全部阈值（轮帽 3/阀两败/墙族 ≥2 代/候选帽 8）为回归经验值引用非机制推导（cw-heavy-piece-joint §八）——用前按现行盘面核对。

---

## §9 来源清单

- 实跑: §6 八项（含 ask 点名首命令原样）
- Read: 三源卷全文（155/478/236 行）·`rwf_spec.py`（:3-171 docstring＋:556-676＋:777-876）·`rwf_run.py`（:1-150）·`registry.json` 全文·点名卡全文 57 行
- Skill: cw-heavy-piece-joint v1.0 全文·cw-ci-sop v2.17 全文
- ask 自带材料: 合并法四条·decision.json 键形·accepted/rejected 语义·写域声明

——判毕 2026-12-12·26 判据全 held＋T2 收·T1/T3 拒·卷间分歧 2 条两方并录机械合并·零人裁
**终计: accepted = 27（26 统一判据 held＋1 终审档位 T2）·rejected = 3（T1·T3·ADJ-X1 甲块 argv 字面）·分歧记录 10 条（源卷 8 携入＋本席新勘 2）全数两方并录**
