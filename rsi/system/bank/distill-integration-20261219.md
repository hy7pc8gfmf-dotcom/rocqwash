# distill-integration-20261219 · 跨家整合蒸馏（SETCI-RSI-INTEG-001 · 2026-12-19）

> 蒸馏纪律（bank/README.md）：只收**改变后续决策的事实**；每条链 exp 卡号与 ledger 行号；卫生动作不入 bank。本篇＝兄弟分家数据回流整合蒸馏：**E8 时戳律随包传播律／MISMATCH→escalate 路由判例／init 面 origin 现势读数律／born-leg 伤情分类律**四条＋回流清单摘要（每条链源家与 ledger 行号）＋漂移登记。
> 席位 bank-int（零 CPU 律：全席只读/解析，零编译零提取零认证；本席亲读亲跑命令在各节注明）。
> **快照时点申报**：四家兄弟沙箱全程只读、快照制——本席读盘时点＝2026-12-19（res87 家 ledger 读到 4 行；活家址 ledger 读到 12 行；活家址回流行 integrated_at 一律 2026-12-19T04:39:39+08:00）。飞行中分家可能续写，后续读数以再读为准。
> 判定行：**跨家蒸馏 4 条入 bank（exp 卡 EXP-20261218-0125）＋回流 10 行 prov 全带核验通过（活家址 ledger 行 3-12，四源家：inv119×4／skirtprep×4／monsterclean×1／res87×1）；漂移 3 项如实登记（波令 9 条 vs 实测 10 行；res87 report 行 cand-res87-301 晚于回流快照未回流；monsterclean origin 读数缺位）；零污染核验＝2 原行未动。**

## 〇、材料面（本席通读清单）

- 波令：`findings/WAVE-ORDER-INTEG-001.md`（全文 11 行）＋`contract.json` amendments 段（:28-31 两修正案：2026-12-17 pin 换 origin-blob 面＋gate7_extract_baseline 纳钉；2026-12-19 ledger schema 加可选 prov 字段〔source_home, integrated_at〕＋baseline_compiled_count 1400→1463 滚动）＋不变量 `ledger_schema_frozen`（:66）。
- 两候选：`candidates/cand-101-inv119-wound-prescriptions.json`（146 行全文）＋`candidates/cand-skirt-201.json`（191 行全文）。
- 四家 distills（每家 WAVE-ORDER 全文＋init/doctor/cand 蒸馏件＋ledger 快照）：
  - **inv119-prep-20261218**：`findings/WAVE-ORDER.md`（17 行）＋`findings/rsi-doctor.md`（E8 判线 :6/:68）＋`findings/WAVE-ORDER-INV120.md`＋`findings/relabel-inv120.md`（判定行）＋`data/prm-route-inv119.json`＋`data/score-rows-inv119.json`＋`rsi-work/ledger.jsonl`（6 行快照）。
  - **skirtprep-20261218**：`findings/WAVE-ORDER.md`（11 行）＋`findings/rsi-doctor.md`（E8 绑定声明 :45/:56）＋`findings/gates-skirt.md`（:19）＋`rsi-work/ledger.jsonl`（6 行快照）。
  - **monsterclean-20261219**：`findings/WAVE-ORDER.md`（10 行）＋`findings/rsi-init.md`（全文）＋`findings/born-mc.md`（判定＋根因节）＋`rsi-work/ledger.jsonl`（3 行快照）。
  - **res87-data-20261219**：`findings/WAVE-ORDER.md`（15 行）＋`findings/rsi-init.md`（全文）＋`findings/rsi-cand.md`（全文）＋`findings/recon-sh2.md`（:27-28）＋`findings/recon-sh6.md`/`recon-sh3.md`/`recon-sh8.md`（51c0fce 读数行）＋`findings/monster-census.md`（:92/:189）＋`findings/devtree-record.md`（:16）＋`rsi-work/ledger.jsonl`（4 行快照）＋`rsi-work/candidates/cand-res87-301.json`（在案确认）。
- 活家址 ledger：`D:/ComplexAnalysis/attn/_setci-rsi-20261216/ledger.jsonl` 12 行全文逐行读（本席 `python -I` 逐行 json.loads＋`cat` 全文，只读）。

## 一、跨家教训四条

### 1. E8 时戳律在分家 WAVE-ORDER 缺席复发 → 签名律须随包传播

- **律文**：E8＝prereg-binding-law-misread（`rsi-work/errors/registry.json:66`，经 inv119 席转引）：**every wave order states the prereg binding moment explicitly（prereg 先于判官 label 裁定，不以机器面 mtime 为准）**。
- **首发**：inv119 doctor 判 **E8 RED-observation（WAVE-ORDER lacks prereg-binding line）**〔`_m2s317-inv119-prep-20261218/findings/rsi-doctor.md:6,68`；leg-4 只写「PRM round」：WAVE-ORDER.md:9〕；applygate 复核确认 → **GAP-[INV119]-4**〔活家址 ledger 行 6 verdict 内文〕。
- **复发实勘（本席亲读四家波令全文）**：四家 WAVE-ORDER.md 尾注均为「—— WAVE-ORDER 落盘 <日期>·主会话铸·单源只读 ——」形，**无一家带 prereg-binding 显式行**（inv119 17 行／skirtprep 11 行／monsterclean 10 行／res87 15 行）；**本波 `WAVE-ORDER-INTEG-001.md` 自身同形缺席**；后继波 `WAVE-ORDER-INV120.md` 尾注亦同形。即：家长家 doctor 抓到并登记 GAP 后，**后续新铸波令照样重丢该行**。
- **正确补偿形（skirtprep 判例）**：doctor 席在自家文档**内容**里立绑定声明：「the binding moment is this document's content, never a file mtime」（`_m2s317-skirtprep-20261218/findings/rsi-doctor.md:45,56`，E 行：绑定声明先于任何 shard verdict 存在）。
- **蒸馏（改变决策的事实）**：签名律不能住在家长记忆或 GAP 账里——**每分家铸新包，律文必须随包传播**：外发包 v2（`_setci-rsi-handoff-20261218/` README-HANDOFF/QUICKSTART/模板面）须内嵌「WAVE-ORDER 必带 prereg-binding 显式行」样板句，init 席六锚核之外加查该行在位；缺席即 doctor E8 RED（已有律面，勿再新立类）。〔链：exp 卡 EXP-20261218-0125·活家址 ledger 行 4/6·GAP-[INV119]-4〕
- **漂移附记（fail-loud）**：inv119 doctor 建议的「main session 在 leg-4 前 append 补行」截至本席快照**未落进文件**（本席亲读该 WAVE-ORDER.md 现文仍无此行）——GAP-[INV119]-4 按文件面仍 open。

### 2. cand-101 MISMATCH→escalate 路由判例（prep 波禁隐含绿主张）

- **判例面**：`_m2s317-inv119-prep-20261218/data/prm-route-inv119.json` 全文：`{verdict: MISMATCH, grade: G2, confidence: HIGH, route: escalate, basis: "claimed advance contradicted by evidence (red face)", ref: {chain_id: INV119-PREP-20261218, step_no: 5, pack_md5: 7b1cd4e8b427832f3096286bf4e42ba9, pack_ref: data/pack-cand101.json}}`。
- **判例实质**（`data/score-rows-inv119.json` 单行全文）：pack 自身 **claimed_outcome=no-advance-claimed**（机械 L0 路由·cand-101 prm_pack 节自报），判官行测的是**波的隐含绿主张**——label=false 依据五腿机械裁定：三禁在令（WAVE-ORDER.md:11-13 no-extract/no-certify/no-push）＋contract green_claim_law（run 段永不认证绿）＋W2 128 行静态伤 open＋W1 结构缺口 open＋W3 born 终数 open ⇒ **PREP 波按波令法不是绿波 → MISMATCH G2 HIGH**。行形状先例＝CLEAN4-20261217 wave-verdict 行（该行 evidence.precedent 自引）。
- **路由与准入后续**（活家址 ledger 行 6）：CP4 agreement=1.0·false_green=0·zero_tolerance_ok=true（MISMATCH 打在 label=false 真值上·无假绿）；CP5 `prm_ledger` appended **id=PRM-INV119-PREP-20261218-INV119-PREP-2026-b2a21e6b verdict=not-admitted**＋`--state` 复读自检 {admission_state=not-admitted}；**处方 P1-P5 仍为未执行提案路由 apply 波**（INV120-LAND 后续实证了 P1 处方被执行：`findings/relabel-inv120.md` 判定行 128/128 重标·复跑 mismatch=0）。
- **蒸馏**：①MISMATCH＝**红脸是数据不是事故**——prep/report 波候选 mint 即 MISMATCH→escalate 是冻结表确定性预期形，不当失败喧哗；②**pack 不自称 advance ≠ 波可隐含 claim 绿**——判官行永远测全链隐含主张，prep 波收口卷须显式写「本波不判绿」防误读；③**not-admitted ≠ 处方死刑**——准入只锁执行，处方路由下一波照走（P1 已被 INV120 执行兑现）。〔链：exp 卡 EXP-20261218-0125·活家址 ledger 行 5/6〕

### 3. init 面 origin 现势读数律（res87 有·monsterclean 缺·如实登记）

- **res87 正形**（`_m2s317-res87-data-20261219/findings/rsi-init.md:50-54`）：init 行 verdict 内嵌 **origin-main-51c0fce632d3**；读数链：`git rev-parse origin/main`＝51c0fce632d3aeef2c76358e88fe7861b7b3421c（**本地远踪 ref·no fetch·honesty note 在案**）＝badge commit「record settled green run #83 (finalcert-20261218)」；并显式对表三 sha：**15dc863（绿盘/f83 认证树）→51c0fce6（badge·树同）**。sh2 席 fetch 再锚定＋`git diff --stat 15dc8630..51c0fce -- ConstructiveWorld_Live/`＝空 ⇒ **badge commit 不改 Live 面，origin/main 树==f83 认证树**〔`findings/recon-sh2.md:27-28`〕；census 席 `repo_sync_status` ahead 0/behind 0/up_to_date true〔`findings/monster-census.md:92,189`〕。
- **根因判例随链**（`findings/devtree-record.md:16`）：#84 炉（run 50286088272）harvest **rejected=70** 根因＝INTO 树停分叉支线 3126162 而 CI 建在 51c0fce（blob 考古逐字节证实）→修复核验 HEAD==main==origin/main＋prov==cur 4/4 →**DEV-TREE-ADVANCE 条款铸入（#86 起推送席职责）**。
- **缺位实勘（本席亲跑）**：`grep -rn "51c0" monsterclean 全 home（md/json/jsonl）＝零命中`——monsterclean init 面（`findings/rsi-init.md` §2 六锚表＋`rsi-work/ledger.jsonl` 行 3 verdict `init-pass-anchors-6of6`）**只记锚核不记 origin sha**。波令 INTEG-001:5 主树现势「main=51c0fce」有主会话面，但 monsterclean 家内无读数。skirtprep 侧佐证在案：`findings/gates-skirt.md:19`「HEAD at measure time 51c0fce6…canon mint 记 3126162 已过时·15dc863 在库」。
- **蒸馏**：①**init 面应记 origin 现势 sha**（res87 形为准：sha＋no-fetch honesty note＋与绿盘 sha 对表三谱系），只记 anchors 6/6 不够；②**三 sha 谱系（15dc863 绿盘→51c0fce6 badge 同树→3126162 分叉已弃）须随包显式携带**——分家各引旧锚（canon mint 的 3126162、绿盘 15dc863、现势 51c0fce）是跨家读数漂移源。〔链：exp 卡 EXP-20261218-0125·活家址 ledger 行 11/12·漂移登记 §三-c〕

### 4. skirtprep born-leg 114/137 伤情面（gate4ext 过≠编译过）

- **读数面**（`candidates/cand-skirt-201.json` ground_truth）：137 池＝**vo_ok 114／vo_missing 23**（report 席自测 .vo presence＋magic8，不复用 born 席数）；活家址 ledger 行 9 compiled=114·pack md5 b286ad997aefa65e5e4ddf17712437c9。
- **伤情 7 行 23 件**（cand-skirt-201 injury_list）：b84-b88 重复头尾 5 件（内容伤·静态签名 regex `'leaf order. *)'` 计 2 全池仅此五件）；planb4_u4c3_freezewin_40 缺模块 s2 1 件（GAP-[SKIRTPREP]-4 预注册）；b49-b55 零错误文本 7 件（**未分类·GAP-17 证据缺口**）；b56-b60 断腿无行 5 件；b48 外杀中断 1 件（**GAP-19：final.txt 称 RUN_DONE 12 rows vs rows 面 11 行账实不符**）；b81-b82、b125-b126 会话终断腿 4 件。
- **判例**：**gate4ext 对五件 b84-b88 全 PASS（born-sk8 11/11）而编译全红——gates 扫的头面不是编译器读的头面**（cand-skirt-201 P1 grounds）；零 stderr 捕获的伤不得入 E 类（P2 grounds·fail-loud）；断腿是最大可回收 compiled 缺口（P3：skip-if-green 可重入驱动，会话损失以分钟计不以 shard 计）。
- **蒸馏**：①born 腿静态闸过≠编译过，**header-shape lint（重复头闭合扫描）应入 born 前静态面**（处方 P1：5 件一族机械伤·114→136 预测·expires 2026-12-26）；②分类证据律：无 stderr 的 red 只能登记「未分类」，禁猜想归类；③断腿兜底律：跨会话长腿必须可重入。〔链：exp 卡 EXP-20261218-0125·活家址 ledger 行 7-10〕

## 二、回流清单摘要（每条链源家与 ledger 行号）

活家址 `ledger.jsonl` 12 行＝**2 原行（行 1-2 未动＝零污染核验）＋10 回流行（行 3-12，prov 全带：source_home＋integrated_at=2026-12-19T04:39:39+08:00）**。每行 9 字段 schema 全守＋prov（contract 2026-12-19 修正案形）：

| 活家址行 | run_id | 源家 | 源家 ledger 行 | 要点 |
|---|---|---|---|---|
| 3 | rsi-init-local-20261218 | _m2s317-inv119-prep-20261218 | 行 3 | init anchors 6/6·frozen main head 15dc863（origin/main 当时） |
| 4 | rsi-doctor-local-20261218 | 同上 | 行 4 | noise 地板 74.1%·**E8 RED-observation**·E10-c/E11-c findings-only 预注册 |
| 5 | rsi-cand-local-20261218（cand-101） | 同上 | 行 5 | cand-101 mint（W1/W2/W3＋P1-P5）·pack md5 7b1cd4e8·L0 路由 |
| 6 | rsi-applygate-local-20261218（cand-101） | 同上 | 行 6 | CP4 MISMATCH G2 escalate·CP5 not-admitted（id …b2a21e6b）·GAP-[INV119]-4 |
| 7 | skirtprep-init-20261218 | _m2s317-skirtprep-20261218 | 行 3 | init-pass-anchors-6of6 |
| 8 | skirtprep-doctor-20261218 | 同上 | 行 4 | doctor-preflight·noise 74.1·**eprereg9bound**（E8 内容绑定补偿形） |
| 9 | skirtprep-report-20261219（cand-skirt-201） | 同上 | 行 5 | **report-bornleg-114of137**-injuries7rows-repairprescriptions4·pack b286ad99 |
| 10 | skirtfix-init-20261218 | 同上 | 行 6 | init-pass-anchors-6of6-**rs-copy-reuse**（SKIRTFIX 波复用同家） |
| 11 | mclean-init-20261219 | _m2s317-monsterclean-20261219 | 行 3 | init-pass-anchors-6of6（无 origin sha·见 §一.3） |
| 12 | res87-data-init-20261219 | _m2s317-res87-data-20261219 | 行 3 | init-pass-anchors-6of6-**origin-main-51c0fce632d3** |

四家兄弟 ledger 快照（只读·本席 `python -I` 逐行解析）：inv119 6 行（2 原＋4 新）／skirtprep 6 行（2＋4）／monsterclean 3 行（2＋1）／res87 **4 行（2＋2）**。

## 三、漂移登记（fail-loud·只登记不修复·各归其主）

- **a（计数漂移）**：波令 INTEG-001:3 写「新行 9 条」，本席实测活家址回流 **10 行**（行 3-12）——skirtprep 家第 4 新行（skirtfix-init）落进回流。计数以实测为准登记，不作裁决。
- **b（回流缺口）**：res87 家行 4 **res87-data-report-20261219（cand-res87-301·pack md5 9a84bb0a6054d669b454f33446c3f356·ts 2026-12-19T05:01:19+08:00）晚于回流快照（integrated_at 04:39:39）**，活家址 ledger 12 行中无此行；活家址 `candidates/` 亦无 cand-res87-301 件（源家在 `rsi-work/candidates/cand-res87-301.json`）。需 ledger-int/cand-int 补回流或下波补——cand-res87-301 三腿（巨件两案处置数据＋317 终账 57+122+137+1 自复算闭合＋devtree 判例 DEV-TREE-ADVANCE）是判断输入，漏回流会饿下游审判。
- **c（读数缺位）**：波令 INTEG-001 点名「monsterclean/res87 init 面 origin 51c0fce 读数」——实测**仅 res87 在案**；monsterclean 全 home `grep 51c0` 零命中（§一.3）。如实登记，不补造读数。
- **d（GAP 仍 open 的文件面证据）**：GAP-[INV119]-4（E8 补行）按 inv119 WAVE-ORDER.md 现文仍未落——§一.1 漂移附记。

## 四、四家 distill 一行摘要（跨家势态）

- **inv119-prep-20261218**：池A 119 件预备（W1 结构 4 件 11 边／W2 量表 128 行／W3 born 在途）→cand-101 MISMATCH 判例→后继 INV120-LAND 实证 120＝119＋3−2 落岸形状且 P1 重标 128/128 兑现〔`findings/relabel-inv120.md` 判定行〕。
- **skirtprep-20261218**：裙摆 137 件 born 12 分片＋公共正本 SKIRT-PREP-CANON 制（命中率设计 ~98%）→born-leg 114/137·伤情 7 行→修复处方 P1-P4 候修复轮。
- **monsterclean-20261219**：巨件 50,166→50,171 行四区清洗（洗 hunks 排除证明·11 非等 opcode 全 GRADE 注入）→**born RED rc=1**：kit 区 L112 `exact tt` vs 目标 `rsiId true true`（字节承自未编过的 wallclean 源·洗伤排除·GAP-[MCLEAN]-6）；**wrapper done≠死亡证书**，判活只认进程对 delta-CPU 普查（GAP-[MCLEAN]-7）〔`findings/born-mc.md`〕。
- **res87-data-20261219**：317 终账 57+122+137+1 自复算闭合＋巨件两案（A 退役归档 vs B 池外清洗认证）并陈不预设＋devtree 判例 DEV-TREE-ADVANCE 铸入〔`findings/rsi-cand.md` §3〕。

## 五、链账

- exp 卡：**EXP-20261218-0125**（rocqwash `docs/exp-ledger.jsonl`·batch=SETCI-RSI-INTEG-001·actor=bank-int·append 幂等 rc=0）。
- ledger 行号：活家址行 1-12（§二表）；四家快照行号各节内注。
- 本篇只收改变决策事实；卫生动作（目录/计数巡检）不入本篇，见 `findings/bank-int.md`。

—— bank-int 蒸馏落盘 20261219·快照制·零 CPU ——
