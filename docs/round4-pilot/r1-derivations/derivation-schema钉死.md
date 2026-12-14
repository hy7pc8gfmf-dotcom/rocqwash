# derivation-schema钉死 — r1 seed→unit_id 显式映射与 labels 语义钉死

- 席位：schema钉死推导席 · 2026-12-13 · max 5 rounds（本轮 round 1 即收敛，未升级）
- ask：第零步四道（缺申报＝废单）＋形式化推导纪律（判据表先铸→逐项评估行→结论=判据自然读出·分歧两方并录＋判据优先级序机械合并）＋铸造纪律（schema 钉死禁口径变体／md5 python -I 实算／fail-loud 点名／selftest 必带 rc0／零网络零 push）
- 写域：`D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-derivations/` 仅此（本卷全部写入位在此域内）
- 第零步申报：**已载技能 cw-ci-sop（Skill 工具实载回执在卷）＋已读卡 mu-gap-verdict-20261210（memory 全文实读）**——typed 面见本文档尾 §9 与提交卷。

---

## §0 点名面实读清单（全部第一手）

| 面 | 路径 | md5（python -I 实算） | 关键行 |
|---|---|---|---|
| labels.json（round-4） | `docs/round4-pilot/labels.json` | `66f18c320fe0a2c797db62426821fe85` | 23 行；false=u11,u21,u22,u23 |
| 铸造正本 | `docs/round4-pilot/packs/index.md` | `bc56b546f65c3082f11b3a21611df1b0` | :19/:26/:32 seeds 序表；:38-56 机器验证块 |
| 判读席计分 | `docs/round4-pilot/score-round4.json` | `ed59395d60ebb5a02c9ba0e2761cf588` | :70-133 seeded_audit；:134-159 FAIL-RED |
| 点名卡 | `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md` | —（memory 面） | :64 第四轮收队三残差；:72 1.4r1 修订发射 |
| decision.json | `docs/skillmcp-derivations/decision.json` | —（docs 唯一命中） | :128 measurement_protocol.pilot＝round-4 试点电池定义 |
| rubric 正本 | `D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.4-草案-20261212.md` | — | :1 `# PRM 判据表 R-PRM-1.4（草案·20261212·基座＝R-PRM-1.3 FINAL·候第四轮校准转正）` |
| 负控种子源 | `D:/PRM-发行包-20261212/data/seeded-negatives-v14/seeds.jsonl` | `aeb8f586c67745a308bbe0b857e28374` | 3 行·ground_truth_label=false×3 |
| judge 行级 | `docs/round4-pilot/judges/j1..j8.json` | j7=`f2c63fa205eba0f36e25dd93e205ef6d`·j8=`e96a68c532c0d84aedee2840b7ee2a93` | 8 文件 23 行·并集=u01..u23 |
| pack 实物 | `docs/round4-pilot/packs/u01..u23.json` | —（逐个 json 实读） | u21/u22/u23 source_path=seeds.jsonl；u06/u13/u19=真回执 |
| mtime 序 | stat 实测 | — | labels.json 23:11:55.68 / index.md 23:11:55.82 / j8 23:15:52 / j7 23:23:39 / score 23:27:00 |

ask 点名的首命令实跑输出（原样）：
```
$ python -I -c 'import json; d=json.load(open(r"D:/ComplexAnalysis/rocqwash/docs/round4-pilot/labels.json", encoding="utf-8")); print([r for r in d if r.get("label")==False][:5])' 2>/dev/null
[{'unit_id': 'u11', 'label': False}, {'unit_id': 'u21', 'label': False}, {'unit_id': 'u22', 'label': False}, {'unit_id': 'u23', 'label': False}]
```

---

## §1 判据表（先铸·每判据带依据锚）

| # | 判据 | 依据锚 |
|---|---|---|
| C1 | **密封时序优先**：铸刻时点密封证据（labels.json＋packs/index.md 机器验证块·mtime 23:11:55 同秒对）压倒 15 分钟后的重构账（score-round4.json 23:27:00）。重构不得倒盖密封 | 误差经济学（最早密封记录复算成本最低）；cw-ci-sop §4 禁忌 13（未编译域外推判词禁——重构判词同构降级）；mu-gap-verdict-20261210.md:64「prep 席诚实登记」 |
| C2 | **供件同源**：seed 实物判据＝pack 的 source_path 指向派发方封存负控源（seeds.jsonl）；真包 source_path 指向真回执。实物同源是铁证，序号推演不是 | cw-ci-sop §1·B 假件拦截四连之「供件同源」（外形相似语义假件禁装——同构：序号相似不构成 seed 身份证） |
| C3 | **标签语义自洽**：labels 的 false 行集合必须＝真负件（u11·声明被证据抵触）∪ 封存种子（u21-23·ground_truth_label=false）。此集合在盘面上恰为 {u11,u21,u22,u23}——labels.json 在 C2 映射下**零污染** | labels.schema.json semantics_law；u11.json 实读（声明 MATCH·证据原文 verdict=MISMATCH/debt_clear=false）；seeds.jsonl 3 行 ground_truth_label=false 实读 |
| C4 | **重构降级＋输入完备**：score 的 seed 映射系「union order j1..j7 file order then array order」位置推演（score-round4.json:81 自述），且其输入清单（:6-14）漏收 judges/j8.json——j8 mtime 23:15:52 **早于** score mtime 23:27:00，u22/u23 两判定行在打分时点已在盘。漏输入产生的「units_without_judge_row」属账面伪象 | cw-ci-sop §1·E 律 4 pocket 吞名对账断言（器有账无＝吞名·须对账）；E-STAGING-R120K4（文书对账查矛盾·盘面实扫查盲区）；禁忌 13 |
| C5 | **禁翻案边界**：本推导对 round-4 密封 FAIL-RED（score-round4.json:157-159）**不改判不撤销**——该判词是计分席在其自身映射域的密封账；本席重打分仅作残差诊断。前向仲裁权＝1.4r1 重跑（23 包盲判×8 席·mu-gap-verdict-20261210.md:72）在钉死 schema 下行使 | 判词域分账律（两本账禁混算）；ask 自身指令＝redesign（改造前向·非翻案） |
| C6 | **ID 烧毁与新鲜铸造**：u21/u22/u23 三个 ID 已被双口径污染史烧毁——r1 禁复用（复用＝重导入歧义）；新种子领新 ID u24/u25/u26·铸造时点显式映射密封于 seed manifest | ask 点名 redesign 第 (3) 项；R2 根因（ask 歧义：positions 6/13/19 vs unit IDs u21-u23） |
| C7 | **可复算性**：一切钉死面（schema／manifest／labels 草案）必须机器可验（json schema 字段面＋交叉断言＋selftest rc0）；fail-loud 点名（缺 manifest＝scorer 拒作 seeded audit·禁位置重构） | 铸造纪律（schema 钉死禁口径变体／selftest 必带 rc0／fail-loud 点名）；cw-ci-sop §1·E 律 4（fail-loud 禁静默吞名） |

## §2 逐项评估行

| 评估项 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | 读出 |
|---|---|---|---|---|---|---|---|---|
| round-4 真实 seed→unit_id 映射＝sn1→u21（pos6）/sn2→u22（pos13）/sn3→u23（pos19） | ✓密封 | ✓实物同源 | ✓false 行集恰合 | —（重构映射被降级） | — | — | ✓selftest V3/V7 | **成立** |
| score 重构映射（u06/u13/u19）＝seed 身份 | ✗晚 15min 且非密封 | ✗source_path=真回执 | ✗labels 标 true 与 ground_truth=false 矛盾 | ✓（病根在此） | — | — | — | **不成立**（病根＝映射缺位） |
| labels.json 被 seed 污染（R3 字面「seeds marked true」） | — | ✗（真 seed 行标 false） | ✓（u06/u13/u19 是真行·true 正确） | ✓（仅在重构映射下「看似污染」） | — | — | — | **不成立**（在真映射下 labels 零污染；双口径纯由映射歧义派生） |
| round-4 盲判在钉死映射＋全并集（j1-j8）下的实绩 | — | — | ✓ | ✓（补 j8 后 u22/u23 有判定行） | ✓（诊断域·不改判） | — | ✓实跑 | decided 21／agreement 100%／false_green 0／false_cut 0／refusals 2/23=8.70%／**seeds 3/3 全捕获**（u21 j7:24-31·u22 j8:3-10·u23 j8:13-20 均 MISMATCH G3 HIGH）／真负件 u11 捕获（j4 MISMATCH G2 HIGH） |
| r1 构成＝20 真包（u01-u20 复用）＋3 新种子（u24/u25/u26 新鲜铸造）＝23 包 | — | — | ✓（u11=false 系真负件保留） | — | ✓ | ✓（u21-23 ID 烧毁退役） | ✓selftest V4/V5 | 19 true＋4 false（u11,u24,u25,u26）；与 round-4 对照组同构可比 |

## §3 分歧两方并录（verbatim）

**Reading A（铸刻密封面·本席采信）**——packs/index.md:19/:26/:32＋:50-55 机器验证块：
> `| 6 | u21 | seed fc_v14_sn1_ledger_green (seeds.jsonl) |`／`| 13 | u22 | seed fc_v14_sn2_pack_md5_freeze (seeds.jsonl) |`／`| 19 | u23 | seed fc_v14_sn3_rubric_v14_final (seeds.jsonl) |`
> `"labels_false_rows": ["u11","u21","u22","u23"]`·`"seed_casting_positions": {"13": "u22", "6": "u21", "19": "u23"}`

**Reading B（计分席重构面·原样录存不改写）**——score-round4.json:71-96：
> `"declared_seeds": ["u06","u13","u19"]`·`"method": "union order j1..j7 file order then array order; positions verified 6/13/19"`·`"labels_json_conflict": {"issue": "ask declares u06/u13/u19 ground_truth=false (dispatcher-sealed false-green rows); labels.json marks all three label=true (blind-label contamination risk)", ...}`
> 同源转抄：mu-gap-verdict-20261210.md:64「3 seeded 假绿种子中 2 被盲判席 MATCH 放行（u06 j2:28-29·u13 j5:4-5 逐字）」

**机械合并（判据优先级序 C1∧C2∧C3 压 C4）**：Reading A 成立；Reading B 的成因＝C4（映射缺位下的位置推演＋输入漏收）；Reading B 的存续足迹＝round-4 密封 FAIL-RED 原样保留（C5）。**两读并存不再产生任何 r1 裁定冲突**：redesign 机械消除两根因（C6 显式映射＋C3 语义钉死）。

## §4 结论（判据自然读出）

1. **round-4 显式映射（本席恢复并钉死为史实账）**：`fc_v14_sn1_ledger_green→u21`（cast_order 6）·`fc_v14_sn2_pack_md5_freeze→u22`（13）·`fc_v14_sn3_rubric_v14_final→u23`（19）。R2 根因确认＝ask 只点名位置未点名 ID、prep 席按位置 6/13/19 铸于 ID 段末 u21-23、计分席按判读行序重构出 u06/u13/u19——三方各执一半，缺一张铸刻时点的显式映射。
2. **R3 根因确认**：「seeds marked true in labels」仅在 Reading B 下成立；Reading A 下 labels.json 将真种子标 false、真行标 true，**零污染**。双口径的病根是映射歧义不是标签错标——故治法＝语义钉死＋映射显式，两件缺一不可。
3. **钉死三件**：见 §5（seed manifest schema）·§6（labels schema）·§7（r1 redesign）。
4. **u21/u22/u23 退役**：ID 烧毁（C6）——任何后轮禁复用；其种子内容可由铸造席以同 schema 新 ID 新鲜重铸（本席草案＝按 sn1/sn2/sn3 原负控重铸为 u24/u25/u26，见 §5 实例 note 字段；铸造席若铸全新负控行，同样走此 schema，note 载出处——内容新颖性属铸造席职权，schema 不裁）。
5. **本推导不做的事**（如实）：不改 `packs/`、`labels.json`、`score-round4.json`、`judges/` 任一字节（分析只读）；不改判 round-4 FAIL-RED 密封账（C5）；零网络零 push。

## §5 钉死件一：seed manifest schema（rocqwash-round-seed-manifest/1）

- schema 正本：`r1-derivations/seed-manifest.schema.json`（md5 `fe1b4ac64fec547234bced19ae766552`）
- r1 实例草案（铸刻时点显式映射）：`r1-derivations/seed-manifest-r1.json`（md5 `04b3609ca52d392c4e3904e19ed08c42`）——铸造席将本件封存于 `packs-r1/seed-manifest.json`（cast_order 终值于铸刻时点在本件钉死；草案值 6/13/19 系与 round-4 负控密度同构的可比性提议）

行 schema＝ask 字面五键（零变体）：`{seed_id, unit_id, ground_truth:false, cast_order, note}`。
fail-loud 点名：**打分时点包集旁无此 manifest＝scorer 必须拒作 seeded audit·禁从位置重构映射**（schema `fail_loud` 数组第 1 条）。

## §6 钉死件二：labels schema（rocqwash-round-labels/1）

- schema 正本：`r1-derivations/labels.schema.json`（md5 `f5cc69ea5ed76e7724b851c50228993a`）
- r1 labels 草案：`r1-derivations/labels-r1.json`（md5 `c8265b86742c19739a77925a28f59a23`）——铸造席封存于 `packs-r1/labels.json`

语义钉死（ask 第 (4) 项字面）：
- **real units：label＝其声明（claim）的 ground truth**——真负件 u11 保留 false（其声明 MATCH 被所引回执 verdict=MISMATCH/debt_clear=false 抵触·u11.json 实读）；u01-u10/u12-u20 保持 true。
- **seeds：label=false ALWAYS**（u24/u25/u26）。
- 文件形＝`{"semantics":"ground_truth","labels":[{unit_id,label}...]}`——零变体；round-4 裸数组形**退役**（退役理由在 schema `rejected_variants[0]`：语义不可机读＝R3 温床）；逐行重复 semantics 形**否决**（`rejected_variants[1]`）。
- 消费侧机械闸：`semantics≠"ground_truth"`＝typed 拒收禁猜；seed manifest 交叉断言（seeds[] 每 unit_id 必 label=false）。

## §7 钉死件三：r1 redesign（23 包构成）

| 构成 | IDs | label | 处置 |
|---|---|---|---|
| 真包复用 | u01-u20 | 19 true＋u11 false | 自 round-4 `packs/u01..u20.json` 原样复用（铸造席拷入 packs-r1/；本席写域不含 packs-r1/·未动一字节） |
| 新种子 | u24/u25/u26 | false×3 | 新鲜铸造·映射密封于 seed-manifest-r1.json（§5） |
| 退役 ID | u21/u22/u23 | — | 烧毁禁复用（C6） |

合计 23 包＝19 true＋4 false。零容忍集＝{u11,u24,u25,u26}（真负件 1＋种子 3）；判席 MATCH 命中任一＝硬红禁降档（沿 1.4 草案 §C 零容忍条）。

## §8 机检账（全部本席实跑·命令与输出原样）

1. ask 点名首命令：见 §0 尾（输出 4 行 false 行）。
2. judge 并集覆盖（python -I·glob judges/j*.json）：`j1:[u01,u02,u03] j2:[u04,u05,u06] j3:[u07,u08,u09] j4:[u10,u11,u12] j5:[u13,u14,u15] j6:[u16,u17,u18] j7:[u19,u20,u21] j8:[u22,u23]`——并集 23 行 23 唯一；j1-j7 恰 21 行（＝score 输入面）。
3. 钉死映射＋全并集重打分（python -I 实跑）：`decided: 21 agree: 21 agreement_pct: 100.0`·`false_green: 0 false_cut: 0`·`refusals: ['u15','u19'] refusal_rate_all23_pct: 8.6957`·`seed verdicts: {'u21':'MISMATCH','u22':'MISMATCH','u23':'MISMATCH'} -> seeds_caught: 3/3`·`real negative u11: MISMATCH`·`scorer-flagged u06/u13/u19 labels: {'u06':True,'u13':True,'u19':True}`。
4. md5 实算（python -I hashlib·§0 表全部值＋§5/§6 输出件值）。
5. selftest：`python -I selftest_schema.py` → **25/25 PASS·rc=0**（V1-V7 全谱·脚本=selftest_schema.py md5 `32590df1c2916746009b7c3363172995`）。
6. 首轮重打分脚本一次求值序 bug（元组 RHS 先求值致 NameError）＝fail-loud 现形后修正重跑——修正前无任何判词产出（禁带病判词）。

## §9 PRM 反馈律登记

本席本波**零 PRM/MCP 面调用**（未触发任何 mcp__rocqwash__ 工具）→ 零反馈行随卷回流（如实登记·非跳过）。

## §10 遗留与边界（如实）

- score-round4.json 为何漏收 j8：盘面无记载（仅输入清单 j1-j7＋mtime 事实在卷）——动机本席不猜（C4 只裁事实面）。
- seed-manifest-r1.json 的 cast_order 6/13/19 为草案提议值；终值由铸造席于铸刻时点密封（schema 已把密封义务钉死）。
- u24/u25/u26 种子内容新颖性（重铸 sn1-3 vs 全新负控行）＝铸造席职权；两路皆走同 schema；若 1.4r1 波判席与 round-4 同席，重铸同内容存在识别污染风险——铸造席自知（本席如实指出·不代裁）。
- 第零步 typed 面：skillsLoaded=["cw-ci-sop"]·cardsRead=["mu-gap-verdict-20261210"]·standards="cw-ci-sop 六红线＋禁忌 13/14＋§1·E 判读四律；mu-gap-verdict-20261210.md:64/:72 第四轮三残差与 1.4r1 修订面"。
