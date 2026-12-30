# registry-int · 新类审判卷（SETCI-RSI-INTEG-001 · 零 CPU · 2026-12-19）

- 席：`registry-int`（登记册新类审判席·写权面唯一＝`errors/registry.json` dated append·本波点名活家址写席）
- 波令：`findings/WAVE-ORDER-INTEG-001.md`（全文已读）＋ `contract.json` 全文（amendments 两修正案段：2026-12-17 pin 重面／2026-12-19 prov 字段＋baseline 1463）
- 快照时点（如实登记）：预 append md5 重测 **2026-12-19T04:53:42+08:00**＝`d73f9a5633274fc121a4a8b0f22ac75f`（与五家分册同值）；post append 读数 **2026-12-19T04:54:02+08:00**。兄弟沙箱全程只读，可能在飞·一切读数系本时点快照。
- 判定行：**E10（batch-missing-dependency）真类·正式入册；E11（v-statement-face-compile-error）真类·正式入册；两案均「有病案（born-leg 实编红·逐字错误面在卷）＋有可执行 doctor 签名（本波实跑过）」。留置不入册 4 形：shard5 七红零 excerpt（UNCLASSIFIED·GAP-[SKIRTPREP]-17）／incomplete legs 5 件（无 compile 行非伤情）／W2 静态量表 128 行（注解面·relabel 128/128 已闭合）／无第三新类候选（四家实扫唯一预注册落点＝inv119）。registry.md5 已变 d73f9a56…→1d734062…·波主须刷新 anchors＋外发包 v2 快照。**

## 〇、第零步申报（首回复开头已申报·此处存档）

- 已载技能：`rocqwash-mcp-calling` 全文（`skills_get`）＋ `capability_index mode=summary`（95 器活读数）。
- 已读卡：exp_list 全量索引 26 卡；症状串检索『回流整合』『cross-home』『分家』三查 **count=0 查无**（total=26·如实登记·未产 exp_get——无命中卡可读）。
- 已读波令：`WAVE-ORDER-INTEG-001.md` 全文＋ `contract.json` 全文（amendments 段含 2026-12-19 修正案原文）。

## 一、任务①预注册段读取＋其他新类候选实扫

- E10-c/E11-c 唯一预注册落点＝inv119 家根层 `findings/rsi-doctor.md` §1.1 表（E10-c＝:20·E11-c＝:21）＋§6 交接（:96/:97「become registry rows only via the growth law after leg-3 S14 classification; until then they live in this file only」）。五家 rsi-work/findings 下 grep `E10|E11` 零命中（首动作 glob `D:/ComplexAnalysis/attn/*rsi-work/findings/*.md` 空匹配——分家系 `_m2s317-*/rsi-work` 两层嵌套·glob 少一层·如实登记后改用深层实扫）；四家**家根层** findings grep `E1[0-9]-c` 唯 inv119 家命中 4 文件（_wave-inv119.md／rsi-doctor.md／rsi-cand.md／prm-feedback/rsi-doctor.json）；skirtprep doctor ledger 行自绑面＝E1-E9（`eprereg9bound`）；monsterclean/res87 各仅 init 行。**→ 无 E10-c/E11-c 之外的第三新类预注册。**
- 实扫其他候选（cand-skirt-201.json 七行伤单逐行＋cand-101 三面 W1/W2/W3＋五家 ledger 全行）：分类归属见 §三。

## 二、任务②逐类审判（真类标准＝有病案＋有可执行 doctor 签名）

### E10 `batch-missing-dependency` — 判：真类·入册

| 面 | 证据（本席实读/实跑） |
|---|---|
| 病案（已发生） | skirtprep born shard 12：`work/shots-sk12/log_12_11_planb4_u4c3_freezewin_40.txt`（449B 全文读）逐字＝`File ".\ConstructiveWorld_Live\planb4_u4c3_freezewin_40.v", line 33, characters 15-39:`＋`Error: Unable to locate library`＋`planb4_u4c3_freezewin_s2 (while searching for a .vos file).`·`done exit=1`·.vo absent（cand-skirt-201.json row 2·GAP-[SKIRTPREP]-4）。inv119 W1 确定性缺口 4 件 11 边（cwb_wall_rs12×7／cwb_rs_induct_leaf_certs×2／cwb_skirt_b128×1／cwb_skirt_b38×1）→12 个 staged 消费件首编结构性必毙（stage-dep.md:34-43·:83·GAP-[INV119]-1 CONFIRMED `_wave-inv119.md:62`）。同源先例＝炉 49014783946 DEP-PRECHECK 毙（stage-dep.md:34 引） |
| 分类面（S14 型在卷） | row2 class＝`missing module`（cand-skirt-201.json:43）＋stage-dep 裁定「s2 非 s2b 点边界后缀不可解析」（cand-skirt-201.json:162）＝内容红定谳在卷 |
| doctor 签名（可执行·本波实跑） | dep-precheck 形：Require tokenizer 对照 staged∪main 名集闭包——`work/dep_precheck_round2.py`（python -I·py_compile PASS＝stage-dep.md:31,63）实跑产出 4 件 11 边 fail-loud 列表；无需编译＝零 CPU 兼容。签名 check 逐字见 registry.json E10 行 |

### E11 `v-statement-face-compile-error` — 判：真类·入册

| 面 | 证据（本席实读/实跑） |
|---|---|
| 病案（已发生） | skirtprep born shard 8 五件 cwb_skirt_b84..b88：`data/born-sk8.json` grep `illegal begin of vernac` **10 处命中**·五件 log_tail 逐字（b84 line 25／b85-b88 line 24·`Error: Syntax error: illegal begin of vernac.`·done exit=1·red .vo confirmed absent）；born-sk8.md:3 verdict 行＝`Compiled 6/11 green · 5 injuries · E-class hits 0 (all five injuries are compile-content syntax failures with no E1-E9 doctor signature)`——正因 E1-E9 无类可容才预注册 E11-c |
| 分类面（S14 型在卷） | row1 class＝`content injury, duplicated header tail (naked vernac before the first Require)`（cand-skirt-201.json:29）；content-red 对 cap 冻结律＝contract.json:60 timeout_change_law |
| doctor 签名（可执行·本波实跑） | statement-scan 形两腿：①静态 duplicate-header-closer 签名扫描——`data/report-cand201-pool-verify.json:duplicated_header_signature_hits` 实读＝五件各 **2**／池内其余 0-1（137 件池·本席 python -I 实读该 JSON 键值）；②compile-red stderr excerpt 强制捕携＋content-red vs ambient-red S14 分类律。闸盲区实证＝gate4ext 同 11 件 PASS 11/11（born-sk8.md:40·born-sk8-gate4ext.json）——闸扫头注面非编译器读面＝签名防复发价值 |

### 入册记录（append-only·dated）

- 文件＝`errors/registry.json`（活家址·唯一写权面）。方式＝Edit 工具在 classes 数组尾 append 两对象（E10/E11·格式照册六字段 id/name/case/doctor_signature/status/exp_card·status 带 dated·exp_card 照册 `pending-link`）。
- pre md5＝`d73f9a5633274fc121a4a8b0f22ac75f`（4713B·04:53:42+08:00 重测）→ post md5＝**`1d734062fed979f49beb5420d62783b6`**（7373B·04:54:02+08:00）。
- 机械验证（本席实跑·python -I）：①parse-back OK·schema `setci-rsi-error-registry/1`·classes=11·ids `E1..E11` 顺延零重号；②append-only 字节前缀证明＝以 E9 唯一 status 行为锚切点（anchor 4592·cut 4706）重构旧字节 4713B·md5 **逐字复原＝d73f9a5633274fc121a4a8b0f22ac75f·True**（E1-E9 本体 4706B 零字节改动）；③JSON 语义零破坏（growth_law/minted 原样）。
- growth law 链条如实：new furnace red（born-leg 实编红·rc=1/exit=1 日志在卷）→ 分类在卷（row1 content-syntax／row2 missing-module）→ 本席依波令授权（WAVE-ORDER-INTEG-001 使命①「E10-c/E11-c 审判后正式入册」）正式注册。exp_card 链接照册留 `pending-link`（链条归 doctor/main per contract memory_loop·非本席职权）。

## 三、留置判语（不入册·留卷）

1. **shard5 七红（b49-b55）**：`data/born-sk5.rows.tsv` 本席全文读＝7 行全 rc=1·列 idx/name/rc/wall_s/pre_vo/vo/vo_bytes/magic8/magic_ok/ts——**无 excerpt 列·零错误文本**。判：UNCLASSIFIED（GAP-[SKIRTPREP]-17）·按 fail-loud 律分类无证据即不得入册（cand-skirt-201 P2 grounds：「classification without evidence violates the fail-loud law」）。处置：重射携 stderr tee 后再归类。
2. **incomplete legs 5 件（b56-b60／b48／b81-b82／b125-b126）**：无 compile 行（cand-skirt-201 rows 4-7·legs 中断）＝非伤情，无类可立。
3. **W2 静态量表 mismatch 128 行**：非 born-compile 伤（GRADE 注解面）且已闭合——relabel-inv120.md 判定行＝128/128 恰形重标·mismatch=0·gate4ext 122 PASS 零回退。判：不立新类（无开放伤可防·checker 正本已在 `_m2s317-clean4-20261217/scripts/oj_c4_grade_audit.py`）。
4. **无第三新类**：§一实扫完成。

## 四、anchor 意识（任务③·波主动作项）

- 本席只写文件；anchors 重算归波主。**registry.md5 已变 `d73f9a5633274fc121a4a8b0f22ac75f` → `1d734062fed979f49beb5420d62783b6`·波主须刷新 anchors**（live `anchors.json` 自锚面含 registry md5 pin·下次 wave init 闸将 mismatch 红）。
- 连带 stale 面（本席未触碰·如实登记 04:54:02 时点）：四家分册＋handoff `rsi-home/errors/registry.json` 五处 md5 仍＝d73f9a56…（旧值）——分家系快照制属预期；handoff 快照刷新归波主使命②（外发包 v2）。

## 五、零 CPU 自查＋MCP 消费登记

- 零编译/零提取/零认证/零推送：本席全部动作＝读文件／grep／python -I 只读解析／MCP 读面＋exp_append 记账。gh api：零调用。
- MCP 实弹（batch=SETCI-RSI-INTEG-001·actor=registry-int）：`mcp__rocqwash__skills_get`（rocqwash-mcp-calling 全文）／`mcp__rocqwash__capability_index mode=summary`（95 器）／`mcp__rocqwash__exp_list`×3（三症状串查无）／`mcp__rocqwash__exp_append`（本席记账行 id=EXP-20261218-0119）／`mcp__rocqwash__usage_audit`（本卷扫描·回执见 prm-feedback）。
- 【不适用登记】（契约 §3·3）：`mcp__rocqwash__prm_pack`（本席非候选席·无自建 claim 可封膛；PRM 五点链属候选/盲判/apply 席）／`mcp__rocqwash__prm_score`（无盲判 rows 可打分）／`mcp__rocqwash__prm_route`（无本席 verdict×grade×confidence 三元组）／`mcp__rocqwash__prm_ledger`（本席写权面＝errors/registry.json 非 calibration ledger·无本席 admission 轮；applygate 行已载 not-admitted）／`mcp__rocqwash__tree_audit`（零 .v 树面消费·对象系 registry JSON 与 findings md；替代形＝各家已落盘 receipts，如 inv119 findings/treeaudit-stage119-r2.json）。技能自检句三读数（mcp_server selftest/套件线）未跑＝零 CPU 律禁 CPU 功·如实登记不跑。
- CLI-face 登记：python -I 只读解析（md5/JSON parse/字节前缀证明/ledger 紧凑提取）＝解析动作非 rocqwash CLI 活调；grep/ls/cat/find＝目录与文本普查；首动作 glob 空匹配已登记（§一）。

—— registry-int 落盘 2026-12-19 · 入册 2 类（E10/E11）· 留置 4 形 · registry d73f9a56…→1d734062…·anchors 刷新归波主 ——
