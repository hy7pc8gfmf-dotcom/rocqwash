# distill-obs002 · 观测第二圈蒸馏（SETCI-RSI-OBS-002 · 2026-12-17）

> 蒸馏纪律（bank/README.md）：只收**改变后续决策的事实**；每条链 exp 卡号与 ledger 行号；卫生动作不入 bank。本篇＝观测映射模式第二圈（红炉定谳＋兄弟修复审计）：**born-clean 处方律／rendition-pin 律／enforcement 输入纳 pin 律／carrier 供给边律／判据基准面律**五条＋doctor 预检增量＋欠账转达。

## 〇、本轮 keep/pending 矩阵

| 候选 | tier | 判 | 链 |
|---|---|---|---|
| cand-005-sibling-fix-shape | primary-refine（observation） | **pending**（兄弟修复炉未落岸·HEAD 钉 6908b474·watch-sib 轮询 14 轮 NONE 至 15:40:20Z·expires 2026-12-24 scored-or-expired；三判据基线已备·apply1 §2 判据①未满足/②③PASS） | candidates/cand-005-sibling-fix-shape.json·findings/prm-feedback/watch-sib.json·data/advisory-obs002/advisory-obs002.md §2 |
| （无新候选本波） | —— | 六件 RECAST 处方以建议书形态供转达裁决·非候选（零执行·对答案归 cand-005） | data/advisory-obs002/advisory-obs002.md §1/§4 |

波校准轮＝**admitted**（PRM 五点链：pack a3f92e2a688f28a655d429146d007e09 → prereg MATCH·G2·MED E8 过 → score agreement=1.0·false_green=0·zero_tolerance_ok=true → route spot-check → ledger id=PRM-SETCI-RSI-OBS-002-SETCI-RSI-OBS-00-699af338 → --state 复读 admitted——_oj-obs002.md §一/§四）。

## 一、born-clean 处方律（红炉修复的判例驱动形）

1. **NEW 件 born-clean 违规的修复判据＝判例三段全链**：病灶态字节（case 承载＋exact tt 计数=magic）→ 处方态 diff（承载换 Id/归纳头形＋词项构造子直证）→ 成功态炉读数（0/0）。判例病人 rs_weighted 三段本波字节级闭合（AT5593717 194,379B·7 exact tt ↔ 现行 198,854B·Id 头＋27 id_refl ↔ run#81 L1428-1429 0/0）——后续任何 born-clean 红直接对表此三段，不再从零诊。〔链：mod-forensics-002.md §四·advisory-obs002.md §1.0·setgate-b3.md:256-261（PRB3 正本锚＋closure carriers 已知洞）〕
2. **「改词项不换承载」＝偏航形态**：8af5c2f 对 balanced 只 plumbing 词项面（393 处 id_refl＋discriminate 化）而承载三族 case-Fixpoint 未换→残 22 未清（run#81 L1430）。判读律：**承载本体与词项面必须同波换形**；词项面词汇就位≠承载病根已除。〔链：advisory-obs002.md §2.2/§3·_oj-obs002.md §三预判面〕
3. **承载型语句对账律**：`exact tt` 计数＝提取面 magic 计数在纯 case 承载族成立（splits 2/3/3/6 四件精确）——但混合形（归纳头承载＋lia 词项·如 R1）计数只给下界，行级归因须提取执行（零 CPU 下如实缺·处方按病灶族全覆盖）。〔链：mod-forensics §四 splits 对账行·R1 判语行〕

## 二、rendition-pin 律（契约 pin 对表先勘行尾面）

1. **契约 pin 表 md5 钉在盘面 rendition（CRLF）而 origin/CI 消费 LF blob 面**——同一内容两形 md5 必异，「gate 脚本 md5 对 pin」按契约 pin 执行**永久假红**（本波 4/8 MATCH＋5 rendition-mismatch·LF-STRIP-MATCH 10/10 零内容差）。修法建议两形（以 origin blob md5 重钉／检查执行处加 CRLF 归一条款）交波主；**watch 终态判与 cand-005 判据③一律以 `data/pin-audit-002.json` measurements[].origin_blob_md5 为基准面**。〔链：pin-audit-002.md §二/§三·GAP-[PA002]-1·GAP-[MF002]-1 勘误（rendition 面非钉错源）〕
2. **判据基准面律（通用化）**：凡「md5 对 pin」类检查，先勘 rendition 面（本地盘生字节 vs 提交 blob 面）再判 match/mismatch——分叉即记 rendition，不作内容漂移判。〔链：同上＋_oj-obs002.md §五[1]〕

## 三、enforcement 输入纳 pin 律（零容忍依赖件可被洗绿）

`gate7_extract_baseline.json` 不在契约钉表（8 钉全为脚本/blacklist）而 born-clean 零容忍 enforcement 全靠它对账——**往 baseline 注六件 stock＝隐形洗绿通道**（把 NEW 红件注册成存量债即翻绿）。判读律：凡闸语义的 enforcement 输入账面件一律纳 pin（或在检查签名中明书其 md5 基准值：bad5d73a75accdab1d0d22adac09660f）；「终态判六件 0/0」与「baseline md5 未变」必须同读。〔链：GAP-[PA002]-2≡GAP-[MF002]-2 双席独立互证·_oj-obs002.md §五[2]〕

## 四、carrier 供给边律（跨件承载供给的正典形）

跨件 Set 载体（Id 等）供给走 **Require Export 边·每文件一行**（6908b47 判例形：leaf_events 七件各 +1 行 `Require Export cwb_rs_weighted.`·#81 炉内编译 EXIT=0 验证）；依赖传递 Export（只上游一行）语义可行但非炉验形。后续 leaf 族 born-clean 修复直接套此形：**一行供给边＋承载一改＋词项 token 换**三步最小 diff（splits 族预估 4 边＋1 定义＋14 token）。〔链：advisory-obs002.md §0（本席 6908b47 patch 实测）/§1.2/§4-D1〕

## 五、doctor 预检增量（下一波取用）

1. **红炉画像入预检**：gate7 RED 的读数锚＝`[n/1463] <module> names=N rc=0 magic=ML/M LI missing=M` 行族＋`GATE7-RED: K regression(s) vs baseline`＋`NEW-module with magic/missing (born-clean violation)`——全 ASCII（GAP-[OBS001]-6 GBK 律照守）；六件读数 L1430/L1460-1463/L1475（log-forensics §一）。
2. **rc 普查背景值**：#81 面＝1430 rc=0／30 rc=None(skip)／2 rc=-9（LW3FamScale/LW3JointFill TIMEOUT 1800s·#77 同两件）／1 rc=1（UpReqMixLogA 旧件）——cand-004 建议（OBS001 advisory §4.1 的 gate7 旧件超时跟踪）仍待铸，#81 复证 rc=-9 稳定样本＋rc=1 新样本（L436）可并入其预测项。〔链：log-forensics-002.md §一/§五〕
3. **stale 风险面**：5593717 修改的 5 .v（certs_data00/19·certs_face00/19·certs_kit）本炉 skip（stale_recompiled=0）＝源新 .vo 旧——下波 doctor 预检可加「modified-but-skipped 清单」项。〔链：log-forensics-002.md §五.1〕
4. **盲判链纪律沿用**：rows 文件由判定席自铸（GAP-[OBS002]-4 复发·下版波令明书）；E8 绑定时点＝判定席 label 裁定前（OBS001 澄清律沿用·prereg_ts_after_measured_red=1 非红线如实登记）。〔链：_oj-obs002.md §一/§二〕

## 六、新错误类与欠账转达（登记非修复·各归其主）

- **无新错误类入册**——本波缺陷面＝3 distinct families 已以 GAP 票在案：①pin 表 rendition 缺陷（PA002-1）②baseline 无 pin（PA002-2）③本地未推双胞胎 data 登记（PA002-3）＋复发性流程票 ④rows 铸造责任漂移（OBS002-4·OBS001-4 同句式复发）⑤watch 终态卷在途（OBS002-5·open）。
- 欠账：①rendition 重钉或检查条款（波主裁定·pin-audit §六不代改）②baseline 纳 pin（同上）③兄弟下一 shot 终态判＋cand-005 scored-or-expired（watch-sib 终态卷＋波主·expires 2026-12-24）④§4 diff 级建议转达与否（波主权·advisory-obs002.md §4）⑤ledger.jsonl 波级回填素材（wall_ms 可自 run.json created/updated 差采样·compiled=63·judge_pack_md5=a3f92e2a…）⑥balanced 残 22 行级归因（须提取执行·零 CPU 禁·待 CPU 窗）。

## 链登记（exp 卡 × ledger 行）

- EXP-20261217-0013（log-forensics·#81 红块法证＋5 提交落岸面）
- EXP-20261217-0017（watch-sib·中场 pending＋三判据基线预校准）
- EXP-20261217-0020（oj-obs002·判定收口＋rendition pin 教训＋rows 责任漂移复发）
- mod-forensics/pin-audit/pack1/fcast1 各席 exp 行（batch=SETCI-RSI-OBS-002·见各反馈件）
- 本席波级行（exp_append batch=SETCI-RSI-OBS-002·actor=apply1·卡号见 apply-obs002.md §七）
- docs/prm-calibration-ledger.jsonl 行 id=PRM-SETCI-RSI-OBS-002-SETCI-RSI-OBS-00-699af338（admitted）

—— distill-obs002 落盘 2026-12-17·apply1 席蒸馏·链全登记 ——
