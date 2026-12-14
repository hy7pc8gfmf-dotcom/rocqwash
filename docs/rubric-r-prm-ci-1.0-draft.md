# RUBRIC 草案 · R-PRM-CI-1.0 —— CI 嵌入质量度量（版面草案）

> **status: DRAFT**（显式草案标记·校准数据未集·本卷不得翻正式·转正条款见 §7）·铸面 20261213·owner 席位 S11（rubric 面·落仓 docs/rubric-r-prm-ci-1.0-draft.md）
> 量测范式依据：判例⑩ PRM 嵌入文档工作流——pack→盲判→route→score→ledger 全链（E-CI-FINALCERT-SEVENFURNACE-20261212 L60·一手锚 run 49064485420）

## 0. 身份·谱系·词汇承袭

- **rubric 名**：`R-PRM-CI-1.0`＝CI 嵌入质量新域旁支名·**additive 谱系**——现役主链 R-PRM-1.0→R-PRM-1.1→R-PRM-1.2（docs/prm-calibration-ledger.jsonl :1-3 rubric_ver 字段先例）零改动。
- **独立性**：新名不触现役口径戳 `METRIC_RUBRIC = "R-PRM-1.0"`（tools/prm_score.py:83 原值不动）；draft 版名不得作 pack rubric_ver 消费——pack 面现役默认 `DEFAULT_RUBRIC_VER = "R-PRM-1.2"`（tools/prm_pack.py:129）·转正前 R-PRM-CI-1.0 不入该位（§7）。
- **判值词汇承袭（承 tools/prm_score.py:82-91 现役冻结词表·零重定义·零写回·不改旧面语义）**：verdict 判值只用 MATCH／MISMATCH／INSUFFICIENT 三值——承 `MATCH = "MATCH"`（:84）·`MISMATCH = "MISMATCH"`（:85）·`REFUSAL = "INSUFFICIENT"`（:86）·冻结元组 `VERDICTS`（:88）；第四成员 SEAT-FAILED（:87）属现役判席面词汇·不在本 rubric 四维判值内使用·在册即按现役语义整包重跑。桶只承 `GRADES = ("G1", "G2", "G3")`（:89）与 `GRADE_BUCKETS = ("G1", "G2", "G3", "none")`（:90）——none 桶＝数据未集不进桶的现役词汇位。
- **家族契约**：零命中也是数据（`0 routed (a route is data, never an error)`·tools/prm_route.py:35）——「未量测」与「量测为零」严格二分：前者判 INSUFFICIENT·后者按值判 MATCH／MISMATCH。

## 1. 度量对象与量测集契约

- 对象：PRM-CI 升级波 24 文件面的 **CI 嵌入质量**——S01 知识卡／S04 锚账／S07 gate-crosswalk／S05 查询面 tools/prm_ci_knowledge.py／S06 验证器／S16 演练集及其派生面。
- S16 演练集契约（本卷消费的最小字段）：每例 `{"symptom": <症候文本>, "expect_id": "CI-K-*"}`——路径以其席落盘在册为准·未落盘则 D1 判 INSUFFICIENT（不虚报路径）。
- S04 锚账契约（现役落盘 docs/ci-knowledge/anchor-ledger.jsonl·28 行 jsonl）：L1 meta＋kind∈{meta,furnace,commit,baseline} 行——furnace 行带 run/fix_commit/sources 卡行出处·baseline 行带 commit/run·id 正形 `^CI-K-[A-Z0-9-]+$`（row_layout 承 ledger L1）；未落盘则 D2 判 INSUFFICIENT。

## 2. 四维量测（D1-D4·各维独立判值）

### D1 症候命中精确率／召回率（对 S16 演练集）

- 执行：逐例 `python -I tools/prm_ci_knowledge.py --symptom "<symptom>"`·取返回 id 集与 expect_id 比对：TP＝命中标注 id／FP＝命中非标注 id／FN＝应中未中。
- precision＝TP÷(TP+FP)·recall＝TP÷(TP+FN)；分母为零→该指标记 UNMEASURABLE（按 INSUFFICIENT 处理·不记 0——零命中也是数据但「无分母」是未量测）。
- 判值：双指标达冻结阈值且 FP＝0→MATCH；任一未达或 FP＞0→MISMATCH；演练集未落盘或样本量＜16（QEQ 十六病型行底稿）→INSUFFICIENT。
- 阈值：**TBD（校准未集·本草案禁填数·§7 转正时冻结）**。初始语料底稿＝QEQ 卡病型→修法对照 14 行（E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211 L16-29）＋wave-2 判例二条（同卡 L42-43）＝16 病型源。

### D2 锚覆盖率（对 S04 锚账·零伪造机械核）

- 定义：知识面每知识项必带一手锚（炉号／commit／裁决号三形之一）·锚覆盖率＝带锚项数÷知识项总数。
- 锚正形（正则）：炉号 `^\d{10,}$`（现役谱 11 位·如 49064485420）；commit 短形 `^[0-9a-f]{7}$`（如 0914145）·全形 40 位亦收；裁决号 `^dwfq-` 前缀形；旧役行号锚「run#NN」（CI_Set §四 旧役行·两位数）为账外形态——解析处置见机械核②。
- 机械核（零伪造·对 S04 锚账 28 行·防绕过）：①值解析核——每知识项 anchors 的 furnace_runs／commits／baseline 三字段值逐字对 ledger 同 kind 行值解析（baseline 串「sha/run NNN」sha 与 run 双部分各自命中；ledger 条目自带 sources 卡行出处·本 rubric 不对卡原文直接放行锚值）；②三源查无核——解析查无的值再对三卡＋CI_Set 逐字查：三源全无＝**伪造**·fail-loud 一票 MISMATCH 且整包降 G3；卡源查得而 ledger 查无＝**账外真锚**（旧役锚·校准债）→D2 记 MISMATCH 不降 G3·校准回合扩账或换锚后翻 MATCH。
- 房规注：R 锚号跨代复用＝房规（判例⑦·FINALCERT 卡 L57·176 重号在册）——核对按 id 整行·勿以 R 号重号报错。
- 判值：覆盖 100%（全值解析）＋零伪造→MATCH；有伪造值（三源查无）或账外真锚债或无锚字段项→MISMATCH；锚账未落盘→INSUFFICIENT。
- 阈值：**TBD（覆盖率分档线校准未集·禁填数）**。

### D3 crosswalk 完备性（每 gate ≥1 id 或显式未铸注记）

- 七槽正形：gate1 毒闸／gate2 注释闸／gate3 语句普查／gate4 提取执行／gate5 vo 检疫／gate6 公理哨／gate7 coqchk（关卡行承 D:/CI/CI_Set.md:40）。
- 机械核：遍历 S07 crosswalk 七槽——每槽知识 id≥1 **或**显式「未铸待补」注记在册→齐；两者皆无→缺口。完备率＝齐槽数÷7。
- 未铸槽正形（S07 落盘实况 20261213）：gate3 knowledge_ids 留空＋knowledge_slot_status＝「未铸待补」＋notes 明言不虚构历史锚——注记在册即齐；gate5 实落 2 id（异代 .vo 律归 vo 检疫域）。凡未铸槽必须显式注记·**不许编造**（契约铁律）。
- 判值：7/7 齐（id 或注记）→MATCH；有缺口→MISMATCH；crosswalk 未落盘→INSUFFICIENT。

### D4 绿判三要素承袭（run＋conclusion＋全绿三验）

- 三要素正形：凡知识面「全绿／SUCCESS」断言必须 run 号＋conclusion＋COQCHK_ALL_PASS 三要素齐方判绿（单源承引 cw-ci-sop §6·H 判例 5＝E-CI-FINALCERT-SEVENFURNACE-20261212 L36；run conclusion 不可单凭轻信〔E-CI-RUNCONCLUSION-UNTRUSTED-20261105〕）。正典样板行＝同卡 L48 十二炉「49064485420 SUCCESS·attempt1 连续走完全航道·1396 模块 COQCHK_ALL_PASS」。
- 全绿三验承袭（判例④·同卡 L54）：本 rubric 自身量测产出的 verdict json 必须①全新 json 路径（轮次/时戳命名·禁固定路径复用）②EXIT 真取（无管道）③EXIT 与 verdict 字段双验咬合——缺一禁判绿。
- 机械核：python 断言遍历知识面全绿断言行——每处同行或同段带十位以上 run 号＋COQCHK_ALL_PASS 字样（或逐字承引卡正典行）。
- 判值：抽查断言全部三要素齐→MATCH；任一缺→MISMATCH；知识面无全绿断言→INSUFFICIENT（零断言也是数据·非零分）。

## 3. 桶映射（G1/G2/G3/none·草案·有序规则首中即断）

1. D2 伪造锚在册→**G3**；
2. MISMATCH 维数≥2→**G3**；
3. INSUFFICIENT 维数≥2 或 D1＝INSUFFICIENT→**none**（数据未集不进桶·GRADE_BUCKETS none 位承 tools/prm_score.py:90）；
4. MISMATCH 维数＝1→**G2**；
5. INSUFFICIENT 维数＝1→**G2**（保守降档）；
6. 四维全 MATCH→**G1**。

## 4. 量测执行序（机械步·判例⑩纪律：机械标签用 python 断言非中文 grep）

1. 查询面自验：`python -I tools/prm_ci_knowledge.py --selftest`→单行 PASS 收口；RED 则全量测前置 MISMATCH。
2. D1：S16 演练集逐例 --symptom·python 断言比对 expect_id。
3. D2：python 集差＋锚形正则核（对 S04 锚账）。
4. D3：python 遍历 crosswalk 七槽。
5. D4：python 断言全绿断言行三要素。
6. 产出：量测 json 全新路径（轮次/时戳命名）＋三验纪律（§2 D4）；转正后回灌 prm_ledger（rubric_ver＝R-PRM-CI-1.0 正式名·ledger verdict 词表承 docs/prm-calibration-ledger.jsonl :1-3 的 not-admitted/pending/admitted 口径）。

## 5. 证据纪律

- 判例必须带一手锚（炉号/commit/裁决号·判例⑩纪律·FINALCERT 卡 L60）·禁伪造·禁「已落盘」虚报（FINALCERT 卡 L4 铸卡教训在案）。
- 知识源只读引用·不入典拷贝正文（契约③）·贡献域记 §6 SOURCES。
- 本卷自身证据窗＝prm_pack DRIFT_WINDOW=3（tools/prm_pack.py:130）——伪引文 pack 必拒；spec 落 D:/ComplexAnalysis/attn/_prm/upg_14_spec.json。

## 6. SOURCES（源路径＋贡献域·只读引用·不入典拷贝正文）

| 源 | 贡献域 | 引用位 |
|---|---|---|
| D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md | D1 初始语料（16 病型源 L16-29＋L42-43） | 只读 |
| D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md | D4 三要素（L36）＋三验（L54）＋R 锚房规（L57）＋判例⑩（L60）＋铸卡教训（L4）＋十二炉谱（L19-29/L40-48） | 只读 |
| D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md | D1 语料扩充（闭包断裂族）＋落岸五律锚正形（L42-47） | 只读 |
| C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md（v2.18） | §6·H 单源承引（L436-455）＋§4 禁忌 23/24（L289-290） | 只读 |
| D:/CI/CI_Set.md | L1 现役基线锚（head 0914145·run 49064485420·1396 模块 COQCHK_ALL_PASS）＋L40 关卡行 | 只读 |
| tools/prm_score.py | L82-91 词表承袭＋L83 METRIC_RUBRIC 原值不动 | 只读 |
| tools/prm_pack.py | L129 DEFAULT_RUBRIC_VER（draft 名不占用）＋L130 证据窗 | 只读 |
| tools/prm_route.py | L35 零命中也是数据家族契约 | 只读 |
| docs/prm-calibration-ledger.jsonl | :1-3 rubric_ver 主链 R-PRM-1.0→1.1→1.2 回合制先例 | 只读 |

## 7. 转正条款（DRAFT→正式·三条件全过才翻）

1. S16 演练集落盘·样本量≥16（QEQ 十六病型行底稿）；
2. 首轮 D1-D4 四维机械量测值在册（全新 json＋三验纪律）；
3. 阈值经至少一轮校准回合冻结·回合账落 docs/prm-calibration-ledger.jsonl（rubric_ver＝R-PRM-CI-1.0·verdict＝admitted——round/rubric_ver/verdict 字段口径承 :1-3 先例）。

翻正动作：S15 变更账记一条→本卷 status 行 DRAFT 改 OFFICIAL＋冻结阈值入档；旧 draft 内容退役不回流。**三条件未齐前本卷永远 DRAFT·禁作 pack rubric_ver 消费。**

## 8. 版面自验记录（S11 席一手执行·20261213）

- 结构自验：python 断言七项全过——①status: DRAFT 在册②verdict/桶词表与 prm_score.py:84-90 逐值一致且零写回③gate1-7 七槽全在 D3④阈值行全带 TBD（禁填数校验）⑤R-PRM-CI-1.0 与 R-PRM-1.0 独立性同卷在册⑥SOURCES 九行全只读⑦UTF-8 可读非空。
- pack 面：spec＝D:/ComplexAnalysis/attn/_prm/upg_14_spec.json（evidence 逐字引文＋真实行号·±3 窗）→prm_pack --spec --out D:/ComplexAnalysis/attn/_prm/upg_14_pack.json 0 reds 收口。
- 首轮量测快照（20261213·对已落盘 S04/S07 面·python 断言一手执行）：**D2**＝42 知识项 39 项全解析·覆盖 92.86%·账外真锚债 5 值（T20 run#38/run#39·T21 run#40·T22 run#41＋417b97f——CI_Set :91-92 旧役锚·ledger 28 行 wave-1/2 元组外·判 MISMATCH 不判伪造）→**MISMATCH**；**D3**＝7/7 齐（gate3 knowledge_slot_status「未铸待补」注记在册·余六槽带 id）→**MATCH**；**D1**＝INSUFFICIENT（S16 演练集未落盘·docs/ci-knowledge/ 无 drill 面）；**D4**＝未跑（知识面全绿断言遍历留校准轮）——桶映射（§3 有序规则）：规则 1 伪造无·规则 2 MISMATCH=1·规则 3 D1＝INSUFFICIENT 命中→**none**（不进桶）。
- 未跑／未集（如实）：D1 精确率/召回率未量测（S16 演练集未落盘）·D4 全绿断言遍历未执行·阈值未冻结——本卷为此保持 DRAFT。
