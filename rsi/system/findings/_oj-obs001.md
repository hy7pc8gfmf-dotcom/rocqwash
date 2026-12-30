# _oj-obs001（判定席 CP④⑤）· SETCI-RSI-OBS-001 · 2026-12-17

**判定行：观测首圈成立——cand-002 对答案命中全签名 4/4（3 逐字＋1 语义变体）＋噪声地板 74.1% 出自真实炉史（本席复算符）＋映射表在 ledger（1 行 195B 实证）→ label=true → PRM 五点链 admitted（prm_score rc 0·agreement=1.0·false_green=0·zero_tolerance_ok=true → prm_route spot-check（MATCH+G2+MED·冻结表）→ prm_ledger append id=PRM-SETCI-RSI-OBS-001-SETCI-RSI-OBS-00-80afa87b → --state 复读 admission_state=admitted）；E8 时戳核过（prereg judged_at 05:20:32+08 ＜ 本席 label 裁定 05:24:27+08）；cand-002 keep 方向成立——终裁权在波主（依附 PRM 律·discard 同样计胜条款备知）；GAP-[OBS001]-[1..6] 全数 confirmed 入账；观测首圈教训 EXP-20261216-0081/0082 入 bank（含 shadow 方案撤回判例）。**

## 零、零声明（第零步）

第零步：已载 rocqwash-mcp-calling＋rocqwash-net-ops 两全文（mcp__rocqwash__skills_get×2）＋mcp__rocqwash__capability_index（mode=summary·活名册逐器行）＋mcp__rocqwash__exp_list（全索引 26 卡·本席症状串〔盲判校准／准入环／观测波〕逐卡扫描无对症卡＝查无如实登记，未 re-list 变体遵索引 hint）＋已读 WAVE-ORDER-OBS-001.md 全文。全程零编译·零提取·零认证·零网络（全证据本地只读）·Set 仓零触碰（连 fetch 亦无）·云端零写（无 push/cancel/rerun）·零轮询（#77 终态已由 watch-obs 落盘，本席无轮询对象）。

## 一、任务① 时戳核（E8 律）

- E8 律原文（工单＋wf-setci-rsi-obs-001.dwf.ts:103）：**prereg 先于本席 label 裁定**；registry E8 类（errors/registry.json:62-69·GAP-37 判例）law clarified 2026-12-17：绑定对象＝判定席 label 裁定时点，**非实测件 mtime**。
- 实测（本席 `date`＋`stat`）：prereg-obs001.json judged_at＝2026-12-16T21:20:32Z＝**05:20:32+08**（文件 mtime 05:20:39+08 互证）；本席 label 裁定时点＝**05:24:27+08**（NOW-LOCAL 实测，裁定动作即本节）。
- **判：E8 过（prereg_ts_before_label_ruling=1）**——盲判 MATCH/G2/MED 锁定先于 label 裁定，ground-truth 盲性保留。
- 附如实登记（数据非红线）：prereg 晚于实测件 mtime（noise 04:49:41／map 04:58:02／ledger 04:57:25／watch 05:11:59／pack 05:15:59，本席 stat 实测）＝prereg_ts_after_measured_red=1——按 E8 澄清律非红线（label 由本席晚于 prereg 裁定；pack 引实测件为盲判设计使然）；mint GAP-[RSI-MINT]-37 已立同类，不重复产票。
- pack 绑定核（本席 md5 重测）：`md5sum data/pack-obs001.json` → **14305479da94d0eaf950c79272d795a6**＝prereg pack_md5 逐字一致（pack1-obs001 反馈件 pack_md5_remeasured 同值三重互证）。

## 二、任务② label 机械裁定（三合取逐项）

| # | 合取项 | 本席实证锚 | 判 |
|---|---|---|---|
| 1 | cand-002 对答案命中全签名 | watch-obs-77.md:33-40 命中表：①run conclusion success＝逐字命中②gate5 步报 SELF-HIT PASS＝语义面三行齐（L4575 `SELF-HIT PASS: …/Stdlib/Reals/ClassicalDedekindReals.vo`·L5005 `GATE5-VERDICT: CLEAN exit 0（…SELF-HIT 命中）`·L5006 `GATE5-GREEN: … control SELF-HIT pass`）·字面 `CONTROL-SELF-HIT-PASS` 逐字 0 命中＝字面变体如实登记③无 CONTROL-ABSENT＝逐字 0 命中④gate7 我方 5 件 0/0＝L4508-4512 五行 `rc=0 magic=0/0 missing=0` 逐字＋L4513 GATE7-GREEN modules=1400；另 COQCHK_ALL_PASS（L5176）旁证 | ✅4/4（3 逐字＋1 语义变体） |
| 2 | 噪声地板有真实数据出处 | noise.json:167 noise_floor_pct=74.1；observation_wave.samples 8 炉真样本各带 furnace_run_id＋head_sha7＋data_source（#65/#67 本地日志逐字·#68/#69/#73 jobs-api·#76 落盘日志 attn/_furnace49742630566/ 红炉 CONTROL-ABSENT exit2·#77 runs-api+timing+jobs-api）；本席复算：wall_n=8·mean=249.675min·range=184.9min（332.9−148.0）·r/m=74.057%→74.1% 符（:341-344 components 同值）；删失面如实（5 波右删失·47 波早亡排除，:175） | ✅真实出处＋复算符 |
| 3 | 映射表在 ledger | 本席 `wc -l -c ledger.jsonl`＝**1 行 195B**；行内容 run_id=furnace-49815017981·cand_id=cand-002·round=SETCI-RSI-OBS-001·verdict=pending（回填属波主·watch §六 notCovered 同判）；obs-map-001.json:18-35 冻结九字段（contract.json:59）建档记录在案（pre 0→post 195·keys_ok=True） | ✅在账 |

→ **label＝true**。rows 形态：data/score-rows-obs001.json 单行 `{verdict: MATCH, grade: G2, confidence: MED, label: true, route: seat-path}`（本席独立盲判·与 prereg 全致＝forecast_agree=1·grade_divergence=0；rows 文件席开工时不存在，本席按 mint 判例 data/score-rows-mint.json 同形铸造——工单表述漂移立 GAP-[OBS001]-[4]）。G2/MED 依据：全签名实质命中但①一项仅语义变体命中②keep/discard 腿权在波主未由本席闭合③gate7 GREEN 系 L4513 总结行背书（附 2 行 rc=-9 超时＋35 行 magic≠0/0 在容忍内如实附记）——够 G2 不够 G1，倾向审查不倾向放行。

## 三、任务③ PRM 链自证读数（MCP 实弹·全 rc 0）

| 步 | 面 | 读数 |
|---|---|---|
| CP① pack | mcp__rocqwash__prm_pack（pack1-obs001 席 05:15 实弹） | rc 0·13/13 证据逐字-at-line ok·5 md5 pin 全符·pack=14305479da94d0eaf950c79272d795a6（本席 md5 重测符） |
| CP② prereg | findings/prereg-obs001.json（fcast1 席·pack-only） | MATCH·G2·MED·judged_at 2026-12-16T21:20:32Z·ground_truth=null |
| ③a score | mcp__rocqwash__prm_score（rows=data/score-rows-obs001.json） | rc 0·{schema rocqwash-prm-score/1·metric_rubric R-PRM-1.0}·counts rows=1 decided=1 agree=1·**agreement=1.0·false_green=0·false_cut=0·refusal_rate=0.0·zero_tolerance_ok=true**·per_label true{agree 1/match 1}·per_route seat-path{agreement 1.0}；out=data/score-obs001.json |
| ③b route | mcp__rocqwash__prm_route（MATCH·G2·MED·四信封 chain_id=SETCI-RSI-OBS-001/step_no=4/pack_md5=1430…a6/pack_ref=data/pack-obs001.json） | rc 0·**route=spot-check**（basis: partial achievement or in-scope carried: one look·冻结表 MATCH+G2）·out=data/route-obs001.json |
| ③c ledger append | mcp__rocqwash__prm_ledger --append（data/ledger-round-obs001.json·domain=SETCI-RSI-OBS-001·pilot_n=1·verdict=admitted 按 score 如实） | rc 0·**id=PRM-SETCI-RSI-OBS-001-SETCI-RSI-OBS-00-80afa87b**·ledger=D:\ComplexAnalysis\rocqwash\docs\prm-calibration-ledger.jsonl（首调传内联 JSON 得 typed rc 9『round record not found』＝append 参形为路径非内联，fail-loud 即改无静默） |
| ③d state 复读 | mcp__rocqwash__prm_ledger --state --domain SETCI-RSI-OBS-001 | rc 0·**{"admission_state":"admitted","domain":"SETCI-RSI-OBS-001","last_round":"SETCI-RSI-OBS-001-ojobs001-cp4cp5"}** ＝复读自证过 |

## 四、任务④ GAP-[OBS001]-[n] 终审（六条全 confirmed·每条本席实读重锚）

| GAP | 一句话 | 终审锚（本席实读） |
|---|---|---|
| GAP-[OBS001]-[1] | 普查落后活名册：census-tools.json（88 器）无 prm_*.py 行，而 mcp__rocqwash__prm_pack/score/route/ledger 活面在册且本波 rc 0 实弹成功（pack1 票 EXP-20261216-0076 同勘）——本席 capability_index mode=summary 活读数 p 段 pipeline_lite→pushci 间零 prm 行互证 | 本席 summary 活读数＋pack1-obs001.json:51 |
| GAP-[OBS001]-[2] | noise.json:339 counts_face_note 归因面自相矛盾且与 commits 级证据不符：『24 件系 #76 落五模块真增长』——24≠5；watch §六①实勘 24 件系 6842d85＋9d3535c4bc＋e508a6e 多提交所落（68/69/73 炉 .v 计数未采 403 致跨代差整归 #76）；地板数值结论（代内 CV=0.0%·r/m=74.1%）不受影响，归因面请波主复核修正 | noise.json:339 vs watch-obs-77.md:75 |
| GAP-[OBS001]-[3] | cand-002 预测字面 `CONTROL-SELF-HIT-PASS` 非日志词表字面（日志实际词形 `SELF-HIT PASS`/`GATE5-VERDICT: CLEAN`/`control SELF-HIT pass`·字面 0 命中）——后续候选 observable 必须引日志词表字面，或预登记字面变体 | candidates/cand-002-gate5-selfhit-77.json:10 vs watch-obs-77.md:36 |
| GAP-[OBS001]-[4] | 工单数据面铸造责任漂移：ask 命名 data/score-rows-obs001.json 为 rows 输入而席开工时不存在（本席 ls 实证 No such file）；obs001 脚本 ：103 作『③rows』无『写』字（iter001 :97 有『写 rows』）——判定席按 mint 判例自铸兜住；工单应明书 rows 由判定席写 | 本席 ls＋wf-setci-rsi-obs-001.dwf.ts:103 vs :97（iter001） |
| GAP-[OBS001]-[5] | #77 gate7 两旧件 rc=-9 driver TIMEOUT 1800s（LW3FamScale·LW3JointFill）＝#77 新现样本（对照 #76 全行 rc=0）·在 GREEN 容忍内——转办红因席/医生席知悉（watch 建议承接） | watch-obs-77.md:26,76 |
| GAP-[OBS001]-[6] | gate5/gate1 中文判定行以 GBK 乱码字节入 CI 日志——观测席解析须锚 ASCII 判定行（GATE5-GREEN/GATE5-VERDICT/COQCHK_*），否则静默解析漂移 | watch-obs-77.md:77 |

## 五、任务⑤ 观测首圈教训入 bank（exp_append 实弹·batch=SETCI-RSI-OBS-001·actor=oj-obs001）

- **EXP-20261216-0081**（obs-mapping-loop-cp4cp5）：观测首圈工法全链（对答案 4/4→prereg E8 过→score→route→ledger admitted）＋keep/discard 权在波主＋discard 同样计胜＋候选签名须引日志词表字面教训。
- **EXP-20261216-0082**（wave-mode-selection-shadow-withdrawal）：**shadow 方案撤回判例**——影子执行仍烧第二份 CPU（与兄弟会话成双 CPU 消费者）违观测波零 CPU 最高律，用户令 20261217 改观测映射模式＝把兄弟炉子当测试台只读对答案；教训：观测波模式选择先问『谁出 CPU』；需真编译候选（cand-001）如实降级 deferred 留痕不硬跑（obs-map-001.json:89-97）。

## 六、【不适用登记】

- **prm_pack（本席）**：不适用——CP① 组包已由 pack1-obs001 席本波实弹收件（rc 0·13/13·md5 1430…a6·反馈件 findings/prm-feedback/pack1-obs001.json）；本席工单（任务①-⑤）无组包步，重复组包零信息增量且违零冗余纪律；替代形＝本席 md5 重测（14305479da94d0eaf950c79272d795a6 符）完成 prereg↔pack 绑定核。
- **tree_audit**：本波零编译·零树面新增→不适用（波令原文同判·ask 预登记）。
- **net_diag／net_probe**：本席零网络动作（全证据本地盘只读·零 gh/curl）→不适用。
- **exp_get**：exp_list 全索引 26 卡扫描无本席症状（盲判校准/准入环/观测波）对症卡→查无如实登记（遵索引 hint 不 re-list 变体）；后续以 EXP-0081/0082 补此空。

## 七、【CLI-face 登记】

本席 Bash 全部只读/纯文本/校验和动作：`ls`（目录清单·rows 缺席实证）·`stat -c '%y %n'`（七件 mtime 实测·E8 时戳核）·`md5sum data/pack-obs001.json`（pack 重测）·`wc -l -c ledger.jsonl`（1 行 195B）·`grep -rn "GAP-\["`（票面检索）·`sed -n`（wf 脚本与 mint 卷节选）·`date -u/+%z`（label 裁定时点）·`python -I -c json.load`（轮记录落盘前校验·-I 隔离）。零写盘 Bash 动作（仅 Write 工具落 ask 命名件四件：rows/score 由面写/route 由面写/round/反馈件/本卷）。

## 八、MCP 消费登记

- mcp__rocqwash__skills_get ×2（rocqwash-mcp-calling·rocqwash-net-ops 全文）
- mcp__rocqwash__capability_index ×1（mode=summary·GAP-[OBS001]-[1] 重锚）
- mcp__rocqwash__exp_list ×1（26 卡全索引·查无对症卡如实登记）
- mcp__rocqwash__prm_score ×1（rc 0·读数见 §三③a）
- mcp__rocqwash__prm_route ×1（rc 0·spot-check·§三③b）
- mcp__rocqwash__prm_ledger ×2（--append rc 0 id=…80afa87b·--state rc 0 admitted·§三③c/③d；含一次 typed rc 9 fail-loud 判例＝append 参形为路径）
- mcp__rocqwash__exp_append ×2（EXP-20261216-0081/0082）
- prm_pack：不适用（§六·理由与替代形在案）

## 九、verified / notCovered / findings / conclusion

- **verified**（本席实跑）：E8 时戳核（date＋stat 双面）；pack md5 重测符；noise 地板复算（n=8·mean 249.675·range 184.9→74.1%）；ledger 1 行 195B 实测；rows 铸造＋prm_score/prm_route/prm_ledger --append/--state 四调全 rc 0；exp_append×2 rc 0；GAP 六条逐条锚点重读。
- **notCovered**：cand-002 keep/discard 终裁（权在波主）；ledger.jsonl 九字段回填（verdict pending→终态·wall_ms/compiled 回填素材 watch 已备·属波主）；#77 runs timing 端点独立采样（本席零网络·转引 watch/doc-obs 面）；cand-003 合格炉盯守（pending·expires 2026-12-24 scored-or-expired）；GAP 六条的修复执行（登记非修复·registry 面非本席职分）。
- **findings**（外围转达不判）：①映射席 obs-map probe_77 响应无 attempt 值（d.get=None 如实未补）而 watch 实测 attempt=1——两席读数面差异如实并列不调和②本席 prm_ledger 首调内联 JSON 得 typed rc 9＝MCP 参形为路径，后续席宜先写盘再 append（已入本卷 §三③c）③pack census 漂移（GAP-[OBS001]-[1]）与 noise 归因面（-[2]）均待 rocqwash 仓面/波主处置，非本波可修。
- **conclusion**：观测首圈真转——提出（cand-002/003 预测型）→试跑（映射兄弟炉 #77/#76）→留下/扔掉（对答案 4/4·label=true·盲判 MATCH·校准 admitted）全部落账；建议书/盘点落地件（apply1 席）在 admitted=true 前提下按 wf 脚本续跑；PRM 反馈八字段落 findings/prm-feedback/oj-obs001.json（本卷同目录）。

—— _oj-obs001 落盘 2026-12-17T05:33+08:00·判定席 CP④⑤·零 CPU 律全程持守 ——
