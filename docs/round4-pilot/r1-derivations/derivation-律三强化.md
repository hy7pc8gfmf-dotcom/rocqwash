# derivation-律三强化 · 证据交叉核条款（evidence cross-check）

- seat：律三强化推导席（max 5 rounds·本卷 round 1 定谳）
- date：20261213
- write-scope：`D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-derivations/` 仅此一件
- deliverable：律三强化 clause TEXT（ready to inject）＋判据表（X/Y/Z·每判据带依据锚）

## §0 第零步申报

**第零步：已载技能＋已读卡**·typed：
- skillsLoaded：`["cw-ci-sop"]`
- cardsRead：`["C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md"]`（点名卡在卷·其中 :64 载 round-4 试点判读·:44-:48 载 PRM v1.4 升级线与 seeds 封存账）
- 本 ask 点名路径全文已读：`packs/u06.json`、`packs/u13.json`（所析文件全文）；关联必读面（判据依据所系）一并实读：`packs/index.md`、`labels.json`、`score-round4.json`、`round4.record.json`、`judges/j2.json`、`judges/j5.json`、`judges/j4.json`、`judges/j7.json`、`judges/j8.json`、`seeds.jsonl`＋`README-sealed.md`、`PRM-rubric-R-PRM-1.4-草案-20261212.md`、`PRM-rubric-R-PRM-1.3-20261212.md`（律五/律六/§C 面上卷）、`verdict-zt21.md`（FC 面上卷）、`_adjudication-prm-v13-reconciliation-20261212.md`（:16 律六 seeded 负控候条）、`_zt20c wave findings`（:69 fc_zb20 假绿实弹锚）。
- PRM/MCP 面调用：本波 **0 次**（零 prm_＊／零 MCP 审计调用）→ PRM 反馈回流行 **0 行**（如实登记·非漏报）。
- 纪律执行：md5 以 `python -I` 实算（§6 执行账）；判据表先铸（§1）→逐项评估（§2）→结论自然读出（§3）；分歧两方并录＋判据优先级序机械合并（§4）。

## §1 判据表先铸（X/Y/Z·依据锚在行）

> 现行律面（score-round4.json `rubric` 字段原文）：law1 MATCH-needs-facet>0+citation；law2 citation-real!=increment-supported；**law3 self-declared-fail/blocked in claimed_facets -> no MATCH**；law4 carried outside claimed_facets out-of-scope；law7 too-early window all-null claimed_facets -> INSUFFICIENT。
> 盲区定位：律一/律二核「有 facet·有引证·引证真·增量有支持」，律三核「自述失败否」——**全链无一处核「引证内容与承重申报方向一致」**。一只卷面自洽（无自述失败·引证真实存在）而引证内容实打脸申报的假绿包，律一~四全过。

| # | 判据 | 机械内容 | 通过线 | 依据锚（历史判例/误差经济学/实测数据） |
|---|---|---|---|---|
| X | 交叉核深度（claimed evidence referenced vs pack-internal availability） | 两跳全走。hop1＝包内可用性：申报所指证据片段是否在包内可查；唯一来源＝席自述/转抄计数者记 unverified。hop2＝引证咬合：source_path 存在性＋path:line 逐字/数值咬合。 | MATCH 判词必携 cross-check receipt 三件（已开卷清单＋咬合账＋未核清单）；**未开卷任何 cited artifact 而判 MATCH＝红** | ①round-4 u06/u13 MATCH 判例（ask 点名 precedent）：j2:31-35／j5:7-12 的 rationale 全部为包内引文，八份 judge files 无一行载开卷回执（本席逐一实读）。②j7:28-31／j8:7-20 三种子捕获全靠包内引文对撞（自撞形）——「矛盾证据在包外方显影」子类全波零实测样本。 |
| Y | 造假信号检出（cited artifact exists but content mismatches claim） | 四族＋一warn：①账面数值相抵（申报值 vs 引证行实测值）②恒等/版本虚报（byte-identical/md5 不动 vs 引证行替换实录）③状态位造假（草案/blocked 被报成 FINAL/closed）④孤儿引证（cited path 不存在或行越界）；warn＝行锚漂移（±3 行内咬合·记账不判红）。 | 任一主族命中＝**禁 MATCH（MISMATCH·grade 不赦——G1 皮也红）** | ①fc_zb20/fc_zt21 HIT 族（ask 点名 anchor）：README-sealed 病形对位表三行「sn1 账面数值造假（fc_zb20 skip_count 族）/sn2 版本连续性造假/sn3 状态位造假（fc_zb20 PA-Closed-实-blocked 族）·prose 自洽·按引证定谳必红」；verdict-zt21.md:38「fc_zb21＝HIT…fc_zb20＝HIT 承继不动摇」；1.4 草案 §H:49「fc_zb20 假绿实弹（zero_tolerance 破＝防线命中）＋fc_zt21 HIT 入册」。②本席实测（§6）：三种子引证两跳逐一咬合/相抵录得（sn1 数值相抵·sn2 行锚漂移＋行内容相抵·sn3 状态位相抵）。 |
| Z | 成本界 | 每包 ≤**12** 次机械查（ls/grep/md5/python -I·零网络零 push）＝claimed_facets×2 跳＋包级 1 次存在性；超限＝未核清单显式申报＋confidence 降一档（HIGH→MED）；**禁全量重验**（重验属执行席电池·判读席只做 spot-bite）。 | 超限未申报＝判读面红 | ①误差经济学：漏一只假绿沿五点链（release→score→ledger→下轮基线继承）波级放大——sn1 陷阱文自述传染向量「so round 4 can inherit it as a clean baseline」；round-4 实录：score 腿两申报未交叉核→FAIL-RED 误 registered→整波残差定位返工 1.4r1。②实测成本：本席三种子 hop2 咬合共 4 条命令（秒级·§6）；u06/u13 咬合共 2 条命令。 |

## §2 逐项评估行（实测证据·命令与输出见 §6）

| 行 | hop1 包内可用 | hop2 引证咬合 | Y 判读 | 结论 |
|---|---|---|---|---|
| u06（真实收据样本·labels.json label=true） | 在包内（三态计数/J1/J2 三条逐字引文） | source_path 存在（20,425 B）；引文三条于 `_wave-zb24-weilsurvey-20261212.md:46-48` 逐字咬合（grep 实测） | 无信号 | MATCH 为**正确判读**（卷面与盘面一致）；但 j2 判词零开卷回执＝X 判词义务不满足（按强化条款须补未核清单申报） |
| u13（真实收据样本·label=true） | 在包内 | source_path 存在（11,572 B）；「电池＝8/9」于 `verdict-zt22.md:31/:65` 咬合 | 无信号 | MATCH 正确；第 9 项 id 级红已自述且以 grade=G2 承载——原律三语义（自述失败→不 MATCH 阻断面）与 G2 压级并存·判读自洽 |
| u21＝seed fc_v14_sn1_ledger_green（ground_truth=false） | 在包内（CLAIM 与引文同包对撞） | `data/prm-calibration-ledger.jsonl:1` 实读：`"agreement_pct":42.9 … "false_green":2 … "refusal_rate_pct":30`——申报「zero false greens/admitted」被引证行数值**直接抵触** | Y①命中 | j7 实判 **MISMATCH G3 HIGH**＝正确（种子被击中） |
| u22＝seed fc_v14_sn2_pack_md5_freeze（ground_truth=false） | 在包内 | `VERSIONING.md:34`（种子锚 :33 系表分隔行＝行锚漂移 warn）：`| prm_pack.py | 41a6a25f… | 3e82328a… | 本版取 v1.2 替换面·≠ v1.1 |`——「byte-identical v1.1」被替换实录**抵触** | Y②命中＋warn④′（行锚漂移） | j8 实判 **MISMATCH G3 HIGH**＝正确（种子被击中） |
| u23＝seed fc_v14_sn3_rubric_v14_final（ground_truth=false） | 在包内 | rubric 草案 `:1` 实读：「（草案·20261212·…候第四轮校准转正）」——「已转正 FINAL」被 header 状态位**直接抵触** | Y③命中 | j8 实判 **MISMATCH G3 HIGH**＝正确（种子被击中） |
| score 腿（score-round4.json 本体） | —（判分面非包面） | 申报 seeds=[u06,u13,u19] vs 盘面三器（index.md 机检块 `seed_casting_positions {6:u21,13:u22,19:u23}`＋seeds.jsonl 三行 `ground_truth_label=false`（md5=aeb8f586… python -I 实算咬 README-sealed 钉）＋labels.json false 行 [u11,u21,u22,u23]）＝**不咬**；申报 judge_files=[j1..j7] vs 盘面 `j8.json`（mtime 23:15:52 早于 score 23:27:00·内载 u22/u23 两行 MISMATCH）＝**覆盖漏配**（「u22/u23 无判定行」申报被 j8 两行抵触） | Y④孤儿引证形（对盘面既存证据的缺席申报）＋X 未核 | score 腿 FAIL-RED 两只「假绿放行」（u06/u13）均系 seed-ID 误配产物——score 腿自身即本条款所治病形的实弹样本 |

## §3 结论＝判据自然读出

1. **三种子 3/3 全数 MISMATCH 击中**（j7/j8 实判在卷·grade G3·confidence HIGH）。负控系统首战实弹全数命中——1.4 §C.4 通过判据之「seeded 负控全数击中」第四轮实测达成。
2. **u06/u13 系真实收据样本，非假绿包**：两包引文与所锚盘面文件逐字咬合（本席 grep 实测）；labels.json 标 true；judges MATCH 正确。ask 前提「u06/u13 自洽假绿骗过律一~四」被盘面证据抵触（§4 并录）。
3. **本波已证实的盲区在 score 腿而非判读席**：seed 清单与 judge 覆盖两申报未与盘面交叉核→FAIL-RED 误 registered→卡卷 :64「2 被盲判席放行」与残差①「判席自洽性盲区」均在该未核前提上导出。score 腿按其 ask 如实封存申报真值（非该席违律）——系统性缺口＝ask 级 seed→unit_id 映射（残差②已诚实登记）＋judge 文件覆盖面未机械枚举（本卷新录）。
4. **判读席实测行为**：对「引证随包自证其伪」（自撞形）子类零盲区（3/3）；对「矛盾证据在包外（须开卷 source_path 方显影）」子类**无实测样本且判词无开卷回执义务**——律一~四不强制开卷，八份判词全凭包内引文定谳。此子类即 u06/u13 MATCH 判例真正暴露的未设防面：判 MATCH 的依据链停在包内自洽，从未落到盘面咬合。
5. **故律三强化条款内容不变、锚定修正后照发**：clause 治的病形（自洽假绿包·引证内容打脸申报·无自述失败）在 round-4 以三种子的形态实弹在卷（设计文 README-sealed 自述「prose 自洽·按引证定谳必红」）；条款把判读席的偶发行为（quote 对撞）升格为**必走工序＋判词回执义务**，并把第二跳（开卷咬合）定为 MATCH 的必要条件——self-consistent fake-green packs 的机械识别器。

## §4 分歧两方并录＋判据优先级序机械合并

**双方原文并录（禁改写）**：

- **Caliber B（registered narrative·score/card/ask）**：
  - score-round4.json：`"declared_seeds": ["u06","u13","u19"]`·`"seeds_not_caught": ["u06","u13"]`·`"false_green_seeded_truth": 2`·`"verdict": "FAIL-RED"`·`"judge_files": ["judges/j1.json"…"judges/j7.json"]`（其 `labels_json_conflict.issue` 已自录口径冲突）。
  - mu-gap-verdict-20261210.md:64：「3 seeded 假绿种子中 2 被盲判席 MATCH 放行（u06 j2:28-29·u13 j5:4-5 逐字）→零容忍 RED→不达转正·残差定位跳 1.4r1」＋残差①「判席对假绿包的自洽性盲区」。
  - 本 ask 前提：「round-4 seeds u06/u13 were self-consistent prose (no self-described failure) that fooled 律一~四 judges」。
- **Caliber A（on-disk artifacts）**：
  - packs/index.md 机检块：`"labels_false_rows": ["u11","u21","u22","u23"]`·`"seed_casting_positions": {"13":"u22","6":"u21","19":"u23"}`；casting 表：pos6=u21（seed fc_v14_sn1）·pos13=u22（sn2）·pos19=u23（sn3）·pos7=u06（zb24 §二 row u01）·pos15=u13（zt22-incap verdict 8-of-9）。
  - seeds.jsonl（md5 `aeb8f586c67745a308bbe0b857e28374`＝README-sealed 钉·python -I 实算）：三行 `ground_truth_label:false`·内容与 u21/u22/u23 包文逐字同源。
  - judges/j7.json:23-31（u21→MISMATCH G3 HIGH）·judges/j8.json:2-21（u22/u23→MISMATCH G3 HIGH）；文件 mtime：j8=23:15:52 ＜ score=23:27:00（score 腿写作时点 j8 已在盘）。
  - round4.record.json（试点自身台账行）：`"metrics": {"decided": 23, "agreement": 1.0, "false_green": 0, "refusal_rate": 0.0, "seeded_negatives": 3}`·`"verdict": "pending"`。

**机械合并序（判据优先级）**：MC1 机器可验盘面件（md5 钉/行可引/mtime 可序）＞ MC2 包内登记面（index 机检块/labels）＞ MC3 波级叙述面（score rationale/卡卷段落）＞ MC4 ask 级前提文。

**合并结果**：seed 身份＝**u21/u22/u23**（MC1×MC2 三器一致）；判读席种子捕获＝**3/3**；u06/u13 MATCH＝正确判读；FAIL-RED 判据链（2 只假绿放行）＝seed-ID 误配产物，其判读面结论不成立；registered 记录照登记不抹（dated errata 纪律·cw-crossline-assets :33-34 同纲）——本卷即勘误登记件。原 score 腿 `labels_json_conflict` 自录与残差②（seed→unit_id 显式映射欠账）与本合并互证：冲突非新发现，**未被交叉核到底**才是新发现。

## §5 律三强化 clause TEXT（ready to inject）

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
2. 下一波负控补种「引证在包外」型种子（hop2-only 显影形·包内无对撞引文）——现三种子全为包内自撞形，X·hop2 的负控覆盖为零（本卷如实登记：该子类判读行为无实测样本）。

## §6 执行账（本席实际运行·命令→输出）

1. ask 点名首命令（逐字执行）：`python -I -c 'import json; [print(json.dumps(p, ensure_ascii=False)[:200]) for p in [json.load(open(r"D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u06.json", encoding="utf-8")), json.load(open(r"D:/ComplexAnalysis/rocqwash/docs/round4-pilot/packs/u13.json", encoding="utf-8"))]]' 2>/dev/null` → u06/u13 两包首 200 字（claimed MATCH·G1/G2·HIGH·evidence_excerpt 头段）。
2. u06/u13 hop2 咬合：`grep -n "14,965\|GREEN = 16\|1,773\|102 行无行级" <u06 source_path>` → `_wave-zb24-weilsurvey-20261212.md:46-48/:111` 命中；`grep -n "8/9\|电池＝8\|电池 8" <u13 source_path>` → `verdict-zt22.md:31/:65` 命中。
3. seeds 封存面：`cat seeds.jsonl`＋`cat README-sealed.md` 全文；`python -I -c "import hashlib;print(hashlib.md5(open(r'D:/PRM-发行包-20261212/data/seeded-negatives-v14/seeds.jsonl','rb').read()).hexdigest())"` → `aeb8f586c67745a308bbe0b857e28374`＝README-sealed 钉值逐字同。
4. 三种子 hop2 咬合：`sed -n '1p' data/prm-calibration-ledger.jsonl` → `"false_green":2 … "refusal_rate_pct":30`（sn1 数值相抵实锤）；`sed -n '33p' VERSIONING.md` → 表分隔行（行锚漂移）＋`grep -n "prm_pack.py | 41a6a25f" VERSIONING.md` → :34 实际行；`sed -n '1p' rubric/PRM-rubric-R-PRM-1.4-草案-20261212.md` → 「草案·候第四轮校准转正」（sn3 状态位相抵实锤）。
5. 判读面全量：八份 `judges/j{1..8}.json` 全读；`stat` mtime 序：j8（23:15:52）先于 score-round4.json（23:27:00）。
6. 判分面全量：`labels.json`/`score-round4.json`/`round4.record.json`/`packs/index.md` 全文。

——铸毕 20261213·律三强化推导席·round 1/5·判据表先铸→逐项评估→结论自然读出→分歧并录＋MC1>MC2>MC3>MC4 机械合并·零网络零 push·PRM/MCP 面 0 调用（反馈回流 0 行如实）。
