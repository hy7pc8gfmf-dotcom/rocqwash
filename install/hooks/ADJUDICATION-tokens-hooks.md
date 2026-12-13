# ADJUDICATION-tokens-hooks.md — FINAL adjudication卷（三推导卷机械合并·max 4 rounds·禁人裁）

- 席位: 裁决和解席 (formal merge seat) · 2026-12-12
- 写域: `D:/ComplexAnalysis/rocqwash/install/hooks/`（ask 明令唯一写域；本卷＋tokens-hooks-decision.json 两件均新铸）
- bak 先行勘验（实跑）: `ls -la D:/ComplexAnalysis/rocqwash/install/hooks/` → 铸前仅 3 件 derivation-*.md（18:38/18:40 时戳），ADJUDICATION-tokens-hooks.md 与 tokens-hooks-decision.json 均不存在 → **新铸无 bak 对象**（bak 先行律对新铸件不适用·如实登记）
- 首动作（ask 点名逐字执行）: `ls "D:/ComplexAnalysis/rocqwash/install/hooks/derivation-"*.md 2>/dev/null` → 三行:
  `derivation-cost-model.md` / `derivation-hook-strength.md` / `derivation-token-tree.md`

## §0 第零步申报（typed）

**第零步：已载技能＋已读卡。**

- **skillsLoaded**: cw-heavy-piece-joint（v1.0 全文）＋ cw-ci-sop（v2.17 现行增量在卷）
- **cardsRead**: `mu-gap-verdict-20261210.md`（点名卡·全文 53 行）＋ `atoms/routing.jsonl`（8 原子全文·wc -l=8 实证）＋ 三份推导卷全文（判据表/routing 原子锚/所改文件）＋ `docs/prm-calibration-ledger.jsonl`（20 行·行 1/行 20 逐字段复锚）
- **standards**: 形式化推导纪律（判据表先铸后判·判据行并录·推导卷即裁决卷·两序并录按 ask 序裁·禁主观跳步）＋ 脚本纪律（纯 stdlib `python -I`·bak 先行勘验=新铸无对象·fail-loud·selftest 必带·ASCII 件名·零网络·零 .v）＋ PRM 反馈律（本波 MCP/PRM 面调用 0 次·反馈行 0 条·§9 如实登记）

## §1 输入面（全部本轮实读/实跑）

| 卷 | 判据表 | 逐判位置 | 自检记录 |
|---|---|---|---|
| derivation-cost-model.md（爆炸半径成本席） | §1 J1–J7（:20-33·每条三锚：历史判例/误差经济学/可逆性） | §3 半径表（:47-59）＋§4 逐行判据行（:61-90） | §6 selftest `python -I` 16/16（:102-106·曾逮一处草稿真错 v1→v2） |
| derivation-hook-strength.md（hook-strength 席） | §2 C1–C4（:30-40·决策规则 :39·合并序 :40） | §3 五钩点逐判据行（:42-93） | ledger 首查 4 行＋全量 20 行（本席已复锚·见 §6 勘误行） |
| derivation-token-tree.md（token 树推导席） | §1 P1–P5（:47-59·计数规则 R2 :59） | §4 逐 token 评估行（:74-139） | §0 附录 `python -I` 计数 9 项（:30-45·本席已复算 AGREE） |

外部锚实读: mu-gap-verdict-20261210.md（:22 schema 8 字段 / :28 真16并发 / :30 PRM 五点链 / :44 ZB22 wound_closed 虚报拒 MATCH＋发行目录清移复原 selftest rc0 / :50 GAP-ROUND3 环境地质①-⑨）；routing.jsonl RT-01..RT-08 实文（source_path 均标 round1-2-discussion·逐字纪要未寻获·本卷承继同一诚实标注）；prm-calibration-ledger.jsonl 行1（false_green=2·refusal_rate 30%·verdict not-admitted）行20（fc_score_false_green=1·push_landed=0·dance_abort_at_relax=1）。

## §2 合并法（predefined·机械·禁临场裁）

- **ML-1 判据表按判据 id 统一**（§3 统一表）；C-blast 共享定义取自成本模型席（ask 明令）。
- **ML-2 同意→记一次；分歧→两评估块逐字并录＋按判据优先级序裁**。本合并序（ask 铸定·最高 P1）: **B-zero-tolerance-class > B-reversible > B-measurable > B-blast > C-economy**（高优先级判据裁定）。各卷内部自报序照录并存: 成本模型 P1 用户当轮令＞P2 组织级铁律＞P3 正典＞P4 routing 原子＞P5 推导行（cost-model:33）；token 树 C-demand→C-economy（token-tree:57）；hook-strength **C2>C3>C4>C1**（hook-strength:40）。ask 序与 hook-strength 内序在 B-reversible 与 B-measurable 位次相反——两序并录，本裁决按 ask 序；两序下判定零翻转（§6 分歧账 D3）。
- **ML-3 禁编辑性抹平——证真证伪同价**: 拒收形/勘误行/warn 档与接受形/block 档同级入卷；卷间任何计数出入以勘误行并录禁改史。
- **ML-4 终局接受 token 树＋钩子强度表**以机器可用 JSON 落 `tokens-hooks-decision.json`（schema 恰为 ask 铸形 {tokens:[{token,subgraph,parent,criteria_lines[]}],hooks:[{point,strength:'warn'|'block',criteria_lines[]}]}）。
- **ML-5 计数唯一口径**: token 侧 R2 口径（具名机械步·同名去重·分类输出不逐类计，token-tree:59）；帽合法性与帽值解析按成本模型 J3＋其 P1（用户当轮令）。

## §3 统一判据表（by criterion id·先铸后判）

| 统一 id | 机械判定形 | 铸定义卷 | 消费位 | 依据锚（历史判例/误差经济学/可逆性·承原卷逐条） |
|---|---|---|---|---|
| **B-zero-tolerance-class**（hook-strength C2） | 所防失效∈假绿家族{验证面作假·闸面作假}＝绿判无实证/申报背离实测/虚报收工；族边界窄义 | hook-strength §2 C2（:35） | 钩点 (a)-(e) 档位 | ledger 行1 false_green=2→not-admitted（本席复锚）＋cw-ci-sop 假绿三形态 B03＋禁忌12＋mu-gap:44 ZB22 零容忍拒 MATCH；假绿单价按用户令无穷大·误拦单价有限；族判定非成本判定 |
| **B-reversible**（hook-strength C1） | 被拦动作可逆/幂等（重申报/重派/补印重发零副作用） | hook-strength §2 C1（:34） | 钩点 (a)-(e) 档位 | mu-gap:44 发行目录清移→复原 selftest rc0＝可逆恢复实录；ledger 行1→行2 结构修复 false_green 2→0（本席复锚）；重申报幂等无破坏性副作用 |
| **B-measurable**（hook-strength C3） | 误拦率可自台账实测且 < 阈值；法定必经道撞闸＝结构性高·判据不立 | hook-strength §2 C3（:36） | 钩点 (a)-(e) 档位 | **false_cut 全零（本席机械复测 12 行带字段全零·卷称 13 行→§6 勘误行 E1）**；refusal 30%→0% 收敛（行1-3 复锚）；行6 复核 21/21 收敛＝误拦可测可纠 |
| **B-blast / C-blast**（hook-strength C4＋token-tree P2·**共享定义=成本模型席**） | 形一（token 树）: 子图步数 ≤ 帽·严格大于才强制拆分（ask 原文 exceeds）；帽值解析＝J3: 默认 8·>8 仅当轮用户明令（本轮 round3 ask 铸 16＝P1 用户当轮令·合法）＋J5 全局名义和 ≤8–12。形二（钩子）: 钩子自身失效爆炸半径有界·单任务/单裁决级·fail-open 降 warn·零网络 | **derivation-cost-model.md §0–§3 全文**（J1 实名律/J2 峰值实测/J3 帽合法/J4 免费配额/J5 全局预算/J6 重试记账/J7 结构排除＋§3 半径表六 token 族参考实现＋§5 三判例 zb24 P=7·zt22-incap P=14·WXS-P0 P=2） | token-tree P2 全部位＋钩点 (a)-(e) C4 位 | cost-model §1 逐条三锚（zb24 u01..u16 无空席·正典-20261206 §1.2 越帽唯一合法形＝用户当轮明令·dwf:47⑤ ~40 名义和饿死实证·mu-gap:20 修复轮 8 轮全价）；token-tree:52 锚A ask 铸 16＋锚C mu-gap 两门下探 16 并发实跑判例（a7269fdb/e5b114f4） |
| **C-economy**（token-tree P5） | 免费席族比例记账；同 lane 更贱适用席族而取贵者=FAIL；无更贱适用族=PASS（比例 0 如实记） | token-tree §1 P5（:55） | 六候选＋三子 token | RT-07/RT-08 Start Plan 免费席实文＋WFM-R3-15 积分节约七令；席类重指可逆。成本模型 J4/J5/J6 为经济族邻接锚（不并 id·如实分记） |
| **C-demand**（token-tree P1·入门闸） | 子图含 ≥1 条 routing 原子或 pinned 讨论路由 | token-tree §1 P1（:51） | 六候选 | routing.jsonl 8 原子在盘（wc=8 本席实证）；无需求 token 占路由槽与缓存键（WFM-R3-09）；拒收零成本可逆 |
| **C-closure**（token-tree P3） | 能端到端完成一个有意义单元（触发→判读→落账闭环） | token-tree §1 P3（:53） | 六候选＋三子 token | 8 原子 summary 闭环形＋PRM 五点链具名五段（mu-gap:30）＋cw-ci-sop §0 三段式；半成品可后补接线＝可逆 |
| **C-nonredundancy**（token-tree P4） | 各 token 步数集两两不相交·并集=原子全覆盖 | token-tree §1 P4（:54） | 六候选＋三子 token | 8 原子 symptoms 两两不相交＋mu-gap:42 lane 边界表硬钉（协同点=供给/定价接口非重叠票）；合并重叠 token 可逆 |

钩点档位决策规则（hook-strength:39·预定义）: **block iff B-reversible ∧ B-zero-tolerance-class ∧ B-measurable ∧ B-blast（C1∧C2∧C3∧C4）；否则 warn**。token 侧合并规则（token-tree:57·预定义）: 结论异→判据行并录→C-demand→C-economy 序裁；上位未决不下移。三序（ask 序＋两卷内序）均预定义，本轮无临场裁量点。

## §4 逐项裁决（per-item·同意记一次·分歧并录）

### 4.A Token 树（token-tree 席裁·成本模型席供给 C-blast 共享定义·两席无同项分歧→每项记一次）

| token | subgraph | parent | C-demand | C-blast（共享定义） | C-closure | C-nonred | C-economy | 裁决 |
|---|---|---|---|---|---|---|---|---|
| #live | RT-01 | root | PASS（RT-01 在盘） | **PASS 12≤16**（1+1+1+3+6） | PASS（分诊→处置→红线→盯守闭环） | PASS（CI 盯守独有） | PASS(vacuous·0) | **ACCEPT 叶** |
| #clean | RT-07 | root | PASS | **PASS 6≤16**（1+1+1+1+1+1） | PASS（建议稿→机检→落案权归主会话） | PASS | **PASS（2/2 免费·树内最强）** | **ACCEPT 叶** |
| #audit | RT-05 | root | PASS | **PASS 5≤16**（五点链五段） | PASS（五段闭环·例外 :22/:44 在卷） | PASS | PASS(vacuous·0) | **ACCEPT 叶**（诚实注记: 盲评 judge face 工具名未钉·RT-05 keywords 实文） |
| #transcribe | RT-08 | root | PASS | **PASS 3≤16**（1+1+1） | PASS（机算→单炮转录→落账可验形） | PASS | **PASS（1/1 免费）** | **ACCEPT 叶** |
| #dispatch | RT-06 | root | PASS | **PASS 9≤16**（七步7+P4+P5） | PASS（铸包→回灌闭环） | PASS | PASS(vacuous·0) | **ACCEPT 叶** |
| #heavy（本体） | RT-02+03+04 | root | PASS | **FAIL 41>16**（本席复算 AGREE） | PASS（N0→N7 全链） | PASS（原子层面·P2 已触发强制分解） | PASS(vacuous·0) | **本体拒收为叶（唯一失败判据=C-blast）→强制分解** |
| #heavy-verify | RT-03+RT-04 | #heavy | PASS | **PASS 16≤16**（1+8+4+2+1） | PASS（拆/绕/判死判活端到端） | PASS | PASS(vacuous·0) | **ACCEPT** |
| #heavy-plan | RT-02(前段) | #heavy | PASS | **PASS 8≤16**（1+3+4） | PASS（确诊→三件套＋四模式选型·N2 配方闸在内） | PASS | PASS(vacuous·0) | **ACCEPT** |
| #heavy-build | RT-02(后段) | #heavy | PASS | **PASS 16≤16**（4+3+3+4+2） | PASS（依赖图→逐叶绿→终局真验） | PASS | PASS(vacuous·0) | **ACCEPT** |

**拒收形（证伪同价入卷·逐字）**:
1. `#heavy-as-leaf`（单体不拆形）— **FAIL C-blast（41>16）**；token-tree:157·本席 `python -I` 复算 41 FAIL AGREE。ask 序下 B-blast 高于 C-economy·拒收维持。
2. 孙代拆分候选（heavy-verify-*/heavy-build-*）— **FAIL 强制条件**（父 16 未严格超过帽·ask 原文 exceeds＝严格大于·P2 含帽口径）——预登记拒收防临场加拆；token-tree:158。本席复算 `16<=16 → True` AGREE。

计数: **ACCEPT = 8 token 单元 · REJECT = 2 候选形**。N8 CI 航道按 token-tree §6 归 #live（RT-01 实文路由）·异向 46 与 41 均>帽不翻转结论（token-tree:164 判据行并录存照）。

### 4.B 钩子强度（hook-strength 席裁·单席推导→每点记一次·决策规则机械复跑 AGREE）

| 钩点 | C1 B-reversible | C2 B-zero-tol | C3 B-measurable | C4 B-blast | 档位（规则复跑） | 降级动作 |
|---|---|---|---|---|---|---|
| (a) 会话起点索引陈旧 | ✔ | ✘（信息漂移非假绿·判定闸独立在位） | ✘（0-drift 未证 mu-gap:50③） | ✘（边缘·全会话停摆面） | **warn**（1/4·AGREE） | 索引探针 WARN 行＋建议 regen·不阻断 |
| (b) 任务无第零步申报 | ✔（废单机械拒收重派幂等） | ✔（申报背离/虚报收工＝假绿第三形态·cw-ci-sop L13 B03；ZB22 mu-gap:44 防线实弹） | ✔（typed 字段空判＝确定性谓词·refusal 30%→0% 收敛复锚） | ✔（单任务废单面·字段在即放行·hook 崩降 warn） | **block**（4/4·AGREE） | 缺 typed 申报→机械拒收该任务单（fail-closed on missing·fail-open on hook error） |
| (c) 词元未知/手误 | ✔ | ✘（单调用 rc 级即发即显·schema 严格 mu-gap:22·无静默假绿通道） | ✘（词表 18→27 增长＝表外合法词元结构性存在·误拦率不可证<阈） | ✔ | **warn**（2/4·AGREE） | WARN 行＋下游 rc9 照走（不新增拦截层） |
| (d) 越类通道无印 | ✔ | ✘（主判·授权家族非假绿家族·禁以偶发载荷扩族） | ✘（硬判·升级阀＝法定无印必经道 cw-hpj §五·无差别拦＝结构性误拦） | ✘（边缘·疏导域生命线） | **warn**（1/4·AGREE） | WARN 行（通道＋载荷类回显）·真 block 子类＝不可逆写操作面（L11/L12 判例族）登记候立新钩点票不越权并入 |
| (e) PRM 零容忍 seed 命中 | ✔（受理可逆·补正行追加禁改史） | ✔（字面·假绿家族本尊：行1 false_green=2→not-admitted＋行20 fc_score_false_green=1 且 push_landed=0＝命中即拦现役实录·本席复锚） | ✔（false_cut 全零 0/12＝误拦实测率 0·检出-修复闭环可计量） | ✔（单裁决受理面·PRM 链缺席不阻业务 mu-gap:34 fail-open 已演示） | **block**（4/4·AGREE） | seed 命中→机械拒该受理/入账行 |

计数: **block 2 点（b/e）· warn 3 点（a/c/d）**。（d）并录行（hook-strength:83·逐字存照）: 「若他席把本点收窄为『自证闭合载荷的无印外发』则 C2 立；C3 仍须出示台账实证证明窄义口径误拦率 < 阈值。两行并录后按优先级序（C2>C3）机械合并：其 C3 行有实证则窄义 block、宽义 warn 并存」——本轮无他席裁 (d)·单席推导记一次·并录行原样存照。

## §5 分歧账（divergence ledger·禁抹平·并录）

- **D1 token-tree §9 三预测冲突**（计数粒度→#heavy≈20 仍>帽；N8 归属→46 仍>帽；#live 口径→20>16 强制二拆）: 本轮成本模型席与 hook-strength 席**均未裁 token 项**——三预测**均未成真**，如实登记为「预测·未然」。若后轮他席采用异口径，按 token-tree:57 序（P1→P5）与 ask 序并录裁。
- **D2 钩点 (d) 窄义/宽义**: 单席推导·并录行存照（§4.B）·未触发两席并录。
- **D3 合并序位次差**: hook-strength 内序 C2>C3>C4>C1 vs ask 序 C2>C1>C3>C4（B-reversible 与 B-measurable 互易）。两序并录·本裁决按 ask 序（P1）。**机械验证两序下判定零翻转**: 钩点档位由合取规则（C1∧C2∧C3∧C4）生成·与序无关；token 侧唯一失败判据=C-blast·ask 序下 B-blast 仍高于 C-economy·拒收不变。
- **D4 帽值 8 vs 16**: 成本模型 J3 默认帽 8 vs token-tree 帽 16——非判定冲突·机械消解＝J3 自身 P1 用户当轮令（cost-model:33 明列「帽 16 令」为 P1 例；round3 ask 铸预算帽 16·token-tree:52 锚A）→**本轮 16 合法·他轮默认 8**。cost-model §3 FAN-16 行「PASS（条件）/TIER-DOWN（默认帽）」与 token 树「16≤16 PASS」系不同命名空间（token 族＝派发动作单位 vs 路由子图 token）·两表并录不混算。
- **D5 帽边界含等号**: 「16≤16 PASS」与 ask 原文「exceeds the blast cap」（严格大于）一致——子代恰 16 过帽·孙代拆分非强制（本席复算 True AGREE）。
- **D6 勘误行（证伪同价·并录禁改史）**: hook-strength:36 称「false_cut 字段 13 行全零」；本席机械复测 `grep -o '"false_cut":[^,}]*' … | uniq -c` = **12 行全零·0 非零**（卷称 13）。全零锚成立·行数勘误并录；行数出入不影响 (e) block 与 (a)(c)(d) C3 不立任一判定方向。
- **D7 fc_zb20/fc_zt21 判例 ID 缺口**: hook-strength:28 三查零命中如实申报·以在卷近亲判例（ledger 行1/行11/行20＋mu-gap:44）代锚·候主会话补锚——本裁决承继同一缺口标注·不虚报。

## §6 机械复跑记录（merge seat 本轮实跑·全部 AGREE）

1. `grep -n "zero_tolerance\|false_green" docs/prm-calibration-ledger.jsonl | head -4` → 命中行 1-4（PRM-FC-JUDGE-1/2/3＋PRM-zt20c-1）＝hook-strength §1 首查复现。
2. ledger 行1/行20 逐字段读取 → false_green=2·refusal_rate_pct=30·not-admitted ／ fc_score_false_green=1·push_landed=0·dance_abort_at_relax=1 ＝钩点 (e) C2/C3 锚复现。
3. `grep -o '"false_cut":[^,}]*' | uniq -c` → 12×`"false_cut":0`·非零 0 行 ＝D6 勘误行。
4. `python -I`（纯 stdlib·零网络）: R2 口径计数 9 项（live 12/clean 6/audit 5/transcribe 3/dispatch 9/heavy-parent 41 FAIL/heavy-verify 16/heavy-plan 8/heavy-build 16）＋严格超帽判据＋钩点合取规则 5 项 → `checks: 25 failed: 0` / `SELFTEST-OK`。
5. `wc -l routing.jsonl` ＝ 8（token-tree §0 RT 判据复现·RT-01..08 全文已读）。
6. JSON 发射（`emit-tokens-hooks-decision.py`·写域内 ASCII 件名·`python -I` 执行）: 首轮内联 heredoc 被截断 fail-loud 捕获→改文件式发射；**selftest 曾逮本席检查逻辑一处真错并当场修正**——初版断言要求 parent 必须存在于 8 个接受 token 内·漏了 #heavy 系拒收 route-face 父名（FAIL C-blast 41>16 不入接受表·子 token 合法引用之）→ 断言改「parent ∈ {root} ∪ 已登记 route-face 父名」→ 复跑 `SELFTEST-OK: schema/coverage/strength/counts all asserted, round-trip equal`（tokens=8·hooks=5·block=2·warn=3·12328 bytes·json.load 回读等值）。

## §7 终局产物

- 本卷 = FINAL adjudication卷（推导卷即裁决卷·三卷读出并录·无新增实体规则）。
- `tokens-hooks-decision.json`（ask 点名件名·机器可用 JSON）——schema 恰为 ask 铸形·由写域内发射脚本 `emit-tokens-hooks-decision.py`（`python -I`·纯 stdlib·零网络）铸成·selftest 随铸（tokens=8·hooks=5·strength∈{warn,block}·原子覆盖 RT-01..08 恰全·RT-02 前后段分解专断言·json.load 回读等值·§6.6 逮错实录）。
- 终计数: **accepted = 8**（token 单元）· **rejected = 2**（候选形: #heavy-as-leaf·孙代拆分候选）；钩子 5 点 = block 2（b/e）＋ warn 3（a/c/d）（钩子为强度档位非接受/拒收账·如实分记）。

## §8 不适用登记（零豁免力·禁默不作声）

- `verify_vo`/`abl1_4b_compile`/`rocq_build`: 不适用（本票零 .v·零编译门闸面）。
- `numeric_probe`: 不适用（全部计数为整数枚举·已以 `python -I` 纯 stdlib 复核）。
- `exp_append`/`tasks_create`: 不适用（写域限 install/hooks/·经验账 docs/exp-ledger.jsonl 在写域外——记账委托派发方执行卷承载·scope 遵守优先）。
- 温控/cpu_guard 包裹: 不适用（本轮零编译·仅 grep/ls/python -I 轻量本地命令）。

## §9 PRM 反馈律回流

本波 merge seat MCP/PRM 面调用 **0 次** → 反馈行 **0 条**（如实·零调用=零行为合规态；三推导卷各自零调用申报承继在卷）。

## §10 修订协议

本卷 append-only；后续轮改判须旧表存照另铸行禁原地改史。判据 id 命名空间＝统一表 8 id；token 命名空间＝#live/#clean/#audit/#transcribe/#dispatch/#heavy-verify/#heavy-plan/#heavy-build（＋拒收形 2）；钩点命名空间＝(a)-(e)。GAP-[ROUND3]-⑧ 裁决文落盘后升 P1 时按成本模型 §8 同族链并入。

——铸毕 20261212·裁决和解席·输入＝三推导卷全文＋mu-gap-verdict-20261210.md 全文＋routing.jsonl 8 原子全文＋prm-calibration-ledger.jsonl 行1/20 复锚·零网络·零 .v·写域内两件新铸——
