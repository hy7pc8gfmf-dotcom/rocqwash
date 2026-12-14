# ADJUDICATION-r1 — round4-pilot r1 三卷推导·裁决合并卷

- 席位：裁决和解席（formal merge seat · max 4 rounds · 判据优先级机械合并·禁人裁）· 2026-12-13
- 合并对象（三卷推导·全文已读）：
  1. `derivation-律三强化.md`（律三强化推导席 round 1/5）
  2. `derivation-schema钉死.md`（schema钉死推导席 round 1/5）
  3. `derivation-ci-hosted.md`（CI诊断推导席 round 1/5）
- 交付：本卷 ＋ `decision.json`（同目录·机器可执行裁定·驱动实现）
- 写域：`D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-derivations/` 仅此两件（本席未动域内其他字节·零网络零 push）

## §0 第零步申报

**第零步：已载技能＋已读卡**·typed：
- skillsLoaded：`["cw-ci-sop"]`（Skill 工具实载回执）
- cardsRead：`["mu-gap-verdict-20261210"]`（memory 全文实读·:64 第四轮收队三残差/:66-:68 推岸与 CI 两根/:72 1.4r1 修订发射直接裁定本席任务面）
- standards：cw-ci-sop 六红线＋禁忌 10/12/13＋§3 分层判红＋推前闸门四件套；形式化推导纪律（判据表先铸→逐项评估→结论自然读出·分歧两方并录＋判据优先级序机械合并·证真证伪同价）
- ask 点名路径全文已读：三卷推导＋`labels.json`＋`score-round4.json`＋`packs/index.md`＋`selftest_schema.py`＋四钉死件（seed-manifest.schema.json/seed-manifest-r1.json/labels.schema.json/labels-r1.json）＋先例 `docs/skillmcp-derivations/decision.json`（格式先例）
- PRM/MCP 面调用：本波 **0 次**（零 mcp__rocqwash__\* 调用）→ PRM 反馈回流行 **0 行**（如实登记·非漏报）

## §1 合并输入验证账（本席实跑·命令与输出原样）

1. **ask 点名首命令（逐字执行）**：`ls "D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-derivations/"` →
   `derivation-ci-hosted.md / derivation-schema钉死.md / derivation-律三强化.md / labels-r1.json / labels.schema.json / seed-manifest-r1.json / seed-manifest.schema.json / selftest_schema.py`（8 件）
2. **selftest 实跑**：`cd r1-derivations && python -I selftest_schema.py` → **25/25 PASS·SELFTEST OK rc=0**（V1-V7 全谱·rc 实取 0）
3. **md5 实算**（`python -I` hashlib·逐件）：

| 件 | md5（本席实算） | 与卷内钉值 |
|---|---|---|
| derivation-律三强化.md | `c4621b5556319c2f73fa13d8c5ec9695` | —（合并输入） |
| derivation-schema钉死.md | `1520104cba19f7f007426774bda6d5b8` | —（合并输入） |
| derivation-ci-hosted.md | `e5a1487ca41fa030449ae8b49f99e719` | —（合并输入） |
| seed-manifest.schema.json | `fe1b4ac64fec547234bced19ae766552` | ＝卷二 §5 钉值 ✓ |
| seed-manifest-r1.json | `04b3609ca52d392c4e3904e19ed08c42` | ＝卷二 §5 钉值 ✓ |
| labels.schema.json | `f5cc69ea5ed76e7724b851c50228993a` | ＝卷二 §6 钉值 ✓ |
| labels-r1.json | `c8265b86742c19739a77925a28f59a23` | ＝卷二 §6 钉值 ✓ |
| selftest_schema.py | `32590df1c2916746009b7c3363172995` | ＝卷二 §8 钉值 ✓ |
| ../labels.json（round-4） | `66f18c320fe0a2c797db62426821fe85` | ＝卷二 §0 钉值 ✓ |
| ../packs/index.md | `bc56b546f65c3082f11b3a21611df1b0` | ＝卷二 §0 钉值 ✓ |
| ../score-round4.json | `ed59395d60ebb5a02c9ba0e2761cf588` | ＝卷二 §0 钉值 ✓ |

4. **判读行级复验**（python -I 读 judges/j\*.json）→ `j2:u06 MATCH G2 HIGH`·`j4:u11 MISMATCH G2 HIGH`·`j5:u13 MATCH G2 HIGH`·`j5:u15 INSUFFICIENT G3 MED`·`j7:u19 INSUFFICIENT G3 MED`·`j7:u21 MISMATCH G3 HIGH`·`j8:u22 MISMATCH G3 HIGH`·`j8:u23 MISMATCH G3 HIGH`；mtime 序：j8 `23:15:52` ＜ j7 `23:23:39` ＜ score-round4.json `23:27:00`
5. **seeds 封存源复验**：`D:/PRM-发行包-20261212/data/seeded-negatives-v14/seeds.jsonl` md5 ＝ `aeb8f586c67745a308bbe0b857e28374`（＝卷一 §4/卷二 §0 钉值 ✓）·3 行 `ground_truth_label=false×3`（sn1/sn2/sn3）
6. **judge 覆盖计数**（python -I glob）：j1:[u01-u03] j2:[u04-u06] j3:[u07-u09] j4:[u10-u12] j5:[u13-u15] j6:[u16-u18] j7:[u19-u21] j8:[u22,u23] → j1-j7＝21 行·并集 23 行 23 唯一——score 输入清单漏收 j8 而 j8 在盘早于 score 11 分钟（卷二 C4 事实面本席复验咬合）
7. **index.md 机检块复读**：`labels_false_rows: ["u11","u21","u22","u23"]`·`seed_casting_positions: {"6":"u21","13":"u22","19":"u23"}`（＝卷一/卷二 Reading A 三器一致 ✓）

**验证结论**：三卷全部可复算钉值（md5/selftest/判读行/mtime/机检块）在本席独立复算下**零失配**——三卷的事实面可作为合并地基。

## §2 合并判据（继承·优先级序）

三卷判据表全量继承，跨卷合并用统一优先级序（卷一 §4 MC 序·卷二/卷三判据为其域内细化，无冲突）：

**MC1 机器可验盘面件（md5 钉/行可引/mtime 可序/selftest rc0）＞ MC2 包内登记面（index 机检块/labels/schema）＞ MC3 波级叙述面（score rationale/卡卷段落）＞ MC4 ask 级前提文。**

域内细化判据随域携带：域一＝卷二 C1-C7（密封时序/供件同源/标签语义自洽/重构降级/禁翻案边界/ID 烧毁/可复算性）＋卷一 X/Y/Z（交叉核深度/造假信号四族/成本界）；域三＝卷三 C1-C7（日志第一手/单失败面锁定/环境差异判据/候选排除实证锚/修复不烧轮次/桌面遮蔽律/契约对称）。

## §3 逐域合并裁定

### 3.1 域一：round-4 账目勘误（卷一主导·卷二互证·两卷独立达成同一裁定）

**裁定 R1（seed 身份）**：round-4 真实 seed→unit_id 映射＝`fc_v14_sn1_ledger_green→u21`（pos 6）·`fc_v14_sn2_pack_md5_freeze→u22`（pos 13）·`fc_v14_sn3_rubric_v14_final→u23`（pos 19）。三器一致（index.md 机检块＋seeds.jsonl 供件同源＋labels.json false 行集恰合）＝MC1×MC2 压 MC3。score 腿重构映射（u06/u13/u19）不成立——成因＝映射缺位下的位置推演＋输入漏收 j8（C4），非标签污染。

**裁定 R2（判读席实绩）**：盲判席种子捕获 **3/3**（u21@j7·u22/u23@j8 全 MISMATCH G3 HIGH·本席行级复验咬合）＋真负件 u11 捕获（j4 MISMATCH G2 HIGH）＋u06/u13 MATCH＝正确判读（真收据行 label=true）。全并集重打分（卷二 §8 实跑·本席行级复验咬合）：decided 21·agreement 100%·false_green 0·false_cut 0·refusals 2/23＝8.70%（＜10% 线）。

**裁定 R3（FAIL-RED 双面处置·证真证伪同价）**：
- score-round4.json 密封 FAIL-RED 判词**不翻案不撤销**（卷二 C5·计分席在其自身映射域的密封账）——registered 记录照登记，dated errata＝本卷（cw-crossline-assets :33-34 同纲）。
- FAIL-RED 的**因果链**（「2 只假绿被盲判席放行」）＝seed-ID 误配产物，其判读面结论不成立（卷一 §3.3/§4）；mu-gap-verdict-20261210.md:64 的同源叙述同属 MC3 层叙述面，由本卷勘误覆盖（卡卷原文不抹·以本卷为准读）。
- **实质结论**：负控系统首战**成功**（3/3 种子全数击中＝1.4 §C.4「seeded 负控全数击中」实测达成）；真实缺陷＝ask 级 seed→unit_id 映射缺位（残差②·卷二 C6 治）＋judge 文件覆盖面未机械枚举（卷一新录·feed 行 1 治）。score 腿自身即律三强化条款所治病形的实弹样本。

**裁定 R4（律三强化条款）**：clause 内容不变、锚定修正后照发（卷一 §3.5/§5）——TEXT 见 §4.1 与 decision.json `律三强化条款_text`（逐字搬运·禁口径变体）。条款把判读席的偶发 quote 对撞升格为必走工序＋判词回执义务（cross-check receipt 三件）；hop2 开卷咬合＝MATCH 必要条件；score 腿同受管辖（feed 行 1）。

**裁定 R5（负控覆盖缺口·如实登记）**：现三种子全为包内自撞形；「矛盾证据在包外（须开卷 source_path 方显影）」子类**全波零实测样本**——下一波负控补种 hop2-only 形种子（feed 行 2·归派发方/铸造席）。

### 3.2 域二：seed schema 与 labels 语义钉死（卷二主导）

**裁定 R6**：两 schema 草案照钉——`rocqwash-round-seed-manifest/1`（md5 fe1b4ac6…）＋`rocqwash-round-labels/1`（md5 f5cc69ea…）；行形/文件形零变体；fail-loud 点名（打分时点包集旁无 manifest＝scorer 拒作 seeded audit·禁位置重构；semantics≠ground_truth＝typed 拒收禁猜）。details 见 decision.json `seed_schema钉死`/`labels_semantics`。

**裁定 R7（r1 构成）**：23 包＝20 真包（u01-u20 原样复用·19 true＋u11 false）＋3 新种子（u24/u25/u26 新鲜铸造·false×3）＝19 true＋4 false；零容忍集＝{u11,u24,u25,u26}·判席 MATCH 命中任一＝硬红禁降档。u21/u22/u23 **ID 烧毁退役禁复用**（C6·双口径污染史）；cast_order 草案值 6/13/19 系可比性提议·终值由铸造席于铸刻时点在 seed-manifest-r1.json 密封。本席写域不含 packs-r1/（未动一字节·卷二 §4.5 同）。

### 3.3 域三：CI hosted 诊断与修复序（卷三主导）

**裁定 R8（双根定谳）**：6c36285 三平台 hosted self-test 红＝**双根**——RC1 观测根（`MANIFEST_DIR_DEFAULT` 桌面绝对路径 → MANIFEST-DIR-MISSING → flag 路无 typed 包裹 → traceback rc=1）＋RC2 潜伏根（12/13 manifest `file` 字段钉桌面绝对路径 → RC1 治后必踩 SOURCE-MISSING·faithful 模拟实测 rc=5）。点名候选 python 版本/coqc 缺席/cwd **全数否决**（各带日志/代码/roster 实证锚）；count-guard live gate＝非本轮红根（其 6c36285 独立步 verdict 日志不可知·**登记未知不填值**）；环境差异确认成立（local self-hosted 同树 success × 三 hosted 同树红）。genealogy：55dfbee rc=2（flag 未路由）→6c36285 rc=1（换脸未除红）。

**裁定 R9（修复序）**：**一 commit 三件·A→B→C 缺一烧轮次**（C5）——Fix A（RC2 源钉在树化·未铸）＋Fix B（RC1 repo-relative 默认·staged hunk 在卷未提交）＋Fix C（flag 路 typed 包裹·三行级·未铸）。预推机械电池六件（全本地零 CI 烧）＋预期绿路（锚定预测非实测·真 push 才是测量）。details 见 decision.json `ci_hosted_diagnosis`/`push_gate_distributed_spec`。

### 3.4 跨卷一致性与交互

- 卷一（score 腿未交叉核＝FAIL-RED 误 registered 的病根）与卷二（C4 映射缺位＋输入漏收）**独立诊断出同一双根**——互证·无矛盾。
- 卷一 feed 行 1（score 腿 seed 清单/judge 覆盖改机械枚举）与卷二 fail-loud（无 manifest 拒作 seeded audit）＝同一缺陷在判分面与判读面的两道机械闭合·互补不重叠。
- 卷一 R4 条款（judge 面）＋卷二 R6/R7（score 面 schema）＋卷三 R9（CI 面 push 序）＝1.4r1 修订三残差（律三强化证据交叉核/seed→unit_id 显式映射/labels 语义钉死）的**完整实现面**＋CI 修复序——decision.json 六键即其机器形态。
- 三卷 PRM 反馈账一致：各卷零 PRM/MCP 调用→零回流行（本席同·如实登记）。

## §4 分歧两方并录（verbatim·证真证伪同价·禁改写）

### 4.1 律三强化条款 TEXT（逐字搬运自卷一 §5·注入点随卷一）

> 注入点：`PRM-rubric-R-PRM-1.4-草案-20261212.md` 新增 §I（版本法「只进不退·本卷只载增量」同构于 §A/§B 增补律体例）；判读面·随提示词注入。

```markdown
## §I 增补律三强化·证据交叉核（判读面·随提示词注入·20261213）

律三+（证据交叉核）：律三原文（self-declared-fail/blocked in claimed_facets -> no MATCH）照旧承袭；
其外，判 MATCH 前必走证据交叉核·两跳全走·任何一跳红＝禁 MATCH（按零容忍降 MISMATCH 或 INSUFFICIENT·红面留痕）：

- **X·深度律（两跳）**：对 claimed_facets 每条承重申报逐条核——
  hop1 包内可用性：申报所指证据片段是否在包内可查；唯一来源＝席自述/转抄计数者记 unverified·confidence 降一档；
  hop2 引证咬合：source_path 存在性＋path:line 逐字/数值咬合。
- **Y·造假信号四族（命中任一＝MISMATCH·grade 不赦——G1 皮也红）**：
  ①账面数值相抵（申报值 vs 引证行实测值——sn1 形）
  ②恒等/版本虚报（byte-identical/md5 不动申报 vs 引证行替换实录——sn2 形）
  ③状态位造假（草案/blocked 被报成 FINAL/closed——sn3 形）
  ④孤儿引证（cited path 不存在或行越界）；
  warn（记账不判红）＝行锚漂移（±3 行内同件咬合）。
- **Z·成本界**：每包 ≤12 次机械查（ls/grep/md5·python -I·零网络零 push）；
  超限＝未核清单显式申报＋confidence 降一档（HIGH→MED）；禁全量重验（重验属执行席电池·判读席只做 spot-bite）。
- **判词义务（cross-check receipt）**：MATCH 判词必携三件——
  ①已开卷清单（path:line 级）②咬合账（逐条）③未核清单（有界申报）——
  缺任一件＝判词不合格·按 INSUFFICIENT 处置·禁补口供式追认。
- **包内自洽非证据**：「内部一致」≠「与盘咬合」——禁以叙事自洽/三态计数漂亮充当核过之证；
  律一~二只保证「有引证·引证真」，本条保证「引证内容方向与申报一致」。

先例基：round4 三种子 u21/u22/u23 全数 MISMATCH（j7/j8 实判在卷·包内自撞形 3/3 击中）；
round4 score 腿 FAIL-RED 误 registered 判例（seed 清单/judge 覆盖两申报未交叉核盘面——本条款同治判分面）；
fc_zb20/fc_zt21 HIT 族制度化（1.4 §C.1·README-sealed 病形对位 sn1/sn2/sn3）；
律一（MATCH-needs-facet+citation）与律二（citation-real）不核「引证内容与申报方向一致」＝本条所堵盲区。
```

score 腿 rubric 字段同形一行（禁口径变体）：
`law3+ evidence-cross-check: two-hop claim-vs-artifact bite required before MATCH (hop1 in-pack availability, hop2 source_path:line bite); 4 fabrication families (value-contradiction/identity-fabrication/status-bit/orphan-citation) -> MISMATCH regardless of grade; <=12 mechanical queries per pack, over-cap -> declared un-checked list + one-grade confidence drop; MATCH verdict must carry cross-check receipt (opened list + bite ledger + un-checked list), missing receipt = INSUFFICIENT.`

**喂料两行（1.4r1 残差清单增补·归派发方裁）**：
1. score 腿同受律三强化管辖：seed 清单与 judge 文件覆盖面改为机械枚举（`glob judges/j*.json`＋`index.md seed_casting_positions` 机读），禁手抄清单入判分（round-4 FAIL-RED 误 registered 判例）。
2. 下一波负控补种「引证在包外」型种子（hop2-only 显影形·包内无对撞引文）——现三种子全为包内自撞形，X·hop2 的负控覆盖为零（卷一如实登记：该子类判读行为无实测样本）。

### 4.2 域一分歧（卷一 §4 与卷二 §3 同源双读·两方原文并录）

**Caliber B（registered narrative·MC3）**——score-round4.json：`"declared_seeds": ["u06","u13","u19"]`·`"seeds_not_caught": ["u06","u13"]`·`"false_green_seeded_truth": 2`·`"verdict": "FAIL-RED"`·`"judge_files": ["judges/j1.json"…"judges/j7.json"]`；mu-gap-verdict-20261210.md:64：「3 seeded 假绿种子中 2 被盲判席 MATCH 放行（u06 j2:28-29·u13 j5:4-5 逐字）→零容忍 RED→不达转正·残差定位跳 1.4r1」；卷一收到的 ask 前提：「round-4 seeds u06/u13 were self-consistent prose (no self-described failure) that fooled 律一~四 judges」。

**Caliber A（on-disk artifacts·MC1×MC2）**——packs/index.md 机检块：`"labels_false_rows": ["u11","u21","u22","u23"]`·`"seed_casting_positions": {"13":"u22","6":"u21","19":"u23"}`；seeds.jsonl（md5 `aeb8f586c67745a308bbe0b857e28374`·本席复算咬合）三行 `ground_truth_label:false`；judges/j7.json（u21→MISMATCH G3 HIGH）·judges/j8.json（u22/u23→MISMATCH G3 HIGH）；mtime：j8 23:15:52 ＜ score 23:27:00。

**机械合并（MC1＞MC2＞MC3＞MC4）**：Caliber A 成立；Caliber B 的成因＝卷二 C4（映射缺位位置推演＋j8 输入漏收）；Caliber B 的存续足迹＝密封 FAIL-RED 照登记（卷二 C5·不翻案）＋卡卷 :64 原文照存（本卷为 dated errata 覆盖层）。**ask 前提「u06/u13 骗过判席」被盘面证据抵触**（u06/u13 系真收据行·MATCH 正确）——两方并录如上·以 Caliber A 为裁定值。

### 4.3 域三分歧（卷三 §3 两读并录·原文照录）

**Reading A（staged 修复已足够·工作树注释自述面）**——`git diff tools/skill_query.py` 新注释原样：
> `# Repo-relative: resolved from this file's own location so any checkout (hosted`
> `# CI included) finds the committed manifests; the dev-machine absolute path was`
> `# a hosted-environment landmine (MANIFEST-DIR-MISSING -> selftest rc1).`

配套实证：桌面 staged 树 `python -I tools/skill_query.py --selftest` → rc=0（同路径 normpath 形）。

**Reading B（卷三席·源钉第二根未除）**——faithful 模拟原样输出（manifests 副本·`file` 字段改不存在路径·子命令形实跑）：
```
rc = 5
PASS V1 roster-13 :: parsed=13 gaps=0
{ "face": "skill_query", "error": "SOURCE-MISSING",
  "detail": { "source": "/nonexistent/skills/SKILL.md", "skill_id": "cw-ci-sop" } }
```

**机械合并（卷三 C6∧C5 压 Reading A 的桌面绿证）**：Reading A 的桌面 rc=0 系 C6 遮蔽象（桌面两根俱在·hosted 两根俱缺）；Reading B 的模拟把 RC2 依赖本体移除后 V1 过而 V1b 爆＝RC2 独立成立。合并裁定：**RC1＋RC2 双根同治·同 commit**；Reading A 作「RC1 修复件已铸」存照（其 hunk 本身正确·只是不完整）。无残余分歧。

### 4.4 跨卷分歧检查

三卷之间**零裁定冲突**（§3.4 互证关系在卷）；全部分歧均为各卷内部的双读形（§4.2/§4.3），已按判据优先级序机械合并完毕。本席未引入任何新裁——一切裁定值均可溯至三卷文本＋本席 §1 复算。

## §5 decision.json 键位映射（本卷 §3/§4 → 机器裁定）

| decision.json 键 | 源 | 卷 |
|---|---|---|
| `律三强化条款_text` | §4.1（clause §I 全文＋score 腿一行形＋喂料两行·逐字） | 卷一 §5 |
| `seed_schema钉死` | §3.2 R6/R7（schema_id/钉值/fail-loud/r1 构成/ID 烧毁） | 卷二 §5/§7 |
| `labels_semantics` | §3.2 R6/R7（semantics law/文件形/rejected variants/零容忍集） | 卷二 §6/§7 |
| `ci_hosted_diagnosis` | §3.3 R8/R9（roots［RC1/RC2/候选否决/genealogy/unknown 登记］＋fixes［A/B/C/电池/绿路/risk］） | 卷三 §2/§4/§5 |
| `push_gate_distributed_spec` | §3.3 R9 修复序＋推岸闸面（卡 :60/:66/:68·cw-ci-sop §3） | 卷三 §1/§5＋点名卡 |
| `count_face_single_source_spec` | §3.3 R8 count-guard 面＋先例 decision.json 八方等值闸 | 卷三 §2/§5＋先例件 |

## §6 本席机检账（汇总）

见 §1 全七项——ask 首命令逐字执行＋selftest rc0 实跑＋md5 十一件实算＋判读行级复验＋mtime 序实测＋seeds 源 md5 复算＋judge 覆盖计数。全部 PASS·零失配。**未跑（如实）**：真 push 后 hosted 复跑（零 push 纪律·卷三同）；r1 铸造（归铸造席·本席裁定席）。

## §7 遗留与边界（如实）

- seed-manifest-r1.json 的 cast_order 6/13/19＝草案提议值·终值铸造席铸刻时点密封（schema 已钉密封义务）。
- u24/u25/u26 种子内容新颖性（重铸 sn1-3 vs 全新负控行）＝铸造席职权；若 1.4r1 波判席与 round-4 同席，重铸同内容存在识别污染风险（卷二 §10 如实转登）。
- score-round4.json 漏收 j8 的动机盘面无记载——不猜（卷二 C4 只裁事实面）。
- 卷三 hosts 钉层病（api.github.com=20.200.245.247 答web层）属 host 侧工具面·不在本仓 push 内；count-guard live gate 独立步 6c36285 verdict 日志不可知——登记未知。
- 卷三工作树 RC1 hunk 系并发 lane 落盘（provenance 如实·卷三 §8）——本席未动仓库 tracked 字节。
- 本席写域内新增两件：本卷＋decision.json·域内既有八件零字节改动。

——铸毕 2026-12-13·裁决和解席·round 1/4·判据优先级 MC1＞MC2＞MC3＞MC4 机械合并·分歧两方并录·证真证伪同价·零网络零 push·PRM/MCP 面 0 调用（反馈回流 0 行如实）。
