# log-forensics-002（红炉日志法证席·纯解析）· SETCI-RSI-OBS-002 · #81（run 50003738686）gate7 红块法证回执 · 2026-12-17

> 席：log-forensics（红炉日志法证席·纯解析·零 CPU 律最高律）。波令 `findings/WAVE-ORDER-OBS-002.md` 全文已读。本文件＝ask 命名输出件（⑤）；另落 `findings/prm-feedback/log-forensics.json`（八字段反馈环件）。除此之外零落盘。

## 判定行

**判定：#81（run 50003738686·head 6908b474·run_number 81·event push·conclusion failure）gate7-RED＝真红（内容红·非基建红）——六件 NEW-module born-clean 违规逐行读数齐（rc 全=0·magic 22/0·2/0·3/0·3/0·6/0·4/0·全 1463 行 missing=0·RED 块 L1485-1492·exit 1 L1492）；本批 compiled=63＝4297fe2(#77)→6908b474(#81) 恰 5 提交所落（added .v=63＝compiled=63 精确互证）：5593717「union landing」落 51 added .v（含 cwb_rs_balanced＋leaf_splits_a..d 五件）·455d5b3「staging(clean12)」落 11 added .v（含 R1_ProperWitnessBijection_draft）·8af5c2f＝兄弟 RECAST 处方修复已落岸且 cwb_rs_weighted 现 magic=0/0（L1429）＝处方正转；红因＝同批新增件 born 带魔，非修复偏航、非基建红。**

## 零声明（第零步）

第零步：已载 rocqwash-mcp-calling＋rocqwash-net-ops 两全文＋capability_index mode=summary（逐器行活名册）＋exp_list 全索引 26 卡＋四症状串（born-clean／magic／leaf_splits／vm_cast）tag 精确检索 **全 count=0＝查无**（如实登记·未做 exp_get）＋已读 WAVE-ORDER-OBS-002.md 全文。首动作逐字跑＝`python -I -c "…10_gate7….txt…"` 输出 **1492**。全程零编译·零提取·零认证·零推送零抢跑零 mid-flight 干预（兄弟会话持修复锁·first-lock-wins）·唯一动作＝读本地日志＋curl 匿名只读。

## 一、任务① gate7 红块六件逐行读数（行号＝`10_gate7 extraction execution (post-build, red-on-growth).txt`）

| # | 行号 | gate7 序 | 模块 | names | rc | magic | missing |
|---|---|---|---|---|---|---|---|
| 1 | **L1430** | [1409/1463] | cwb_rs_balanced | 817 | 0 | **22/0** | 0 |
| 2 | **L1460** | [1439/1463] | leaf_splits_a | 6 | 0 | **2/0** | 0 |
| 3 | **L1461** | [1440/1463] | leaf_splits_b | 7 | 0 | **3/0** | 0 |
| 4 | **L1462** | [1441/1463] | leaf_splits_c | 7 | 0 | **3/0** | 0 |
| 5 | **L1463** | [1442/1463] | leaf_splits_d | 13 | 0 | **6/0** | 0 |
| 6 | **L1475** | [1454/1463] | R1_ProperWitnessBijection_draft | 118 | 0 | **4/0** | 0 |

- 六件读数形态一致：**rc=0（提取驱动零失败）＋ magic=N/0（非零 magic·缺右手项 0）＋ missing=0**——纯 born-clean 违规（NEW 件面 magic≠0），非执行崩溃、非缺件。
- RED 块：**L1485** `GATE7-RED: 6 regression(s) vs baseline`；**L1486–1491** 六行逐件 `NEW-module with magic/missing (born-clean violation)`；**L1492** `##[error]Process completed with exit code 1.`。
- 面统计（实测 grep）：模块行 **1463**；**missing≠0＝0 行**（全 1463 行 missing=0）；**magic≠0 共 10 行**＝六 NEW（上表）＋四旧件（baseline 容忍·非本红）：L207 UpReqBanachInstReal 36/0·L227 AlignIdUnclosed 18/0·L413 UpAblD1S2_reqlog_UpReqCauchy 41/0·L614 Arch_PA_01 1/0；模块行 rc 普查＝**1430 rc=0／30 rc=None(skip「no top-level informative statements」)／2 rc=-9（L70 LW3FamScale·L71 LW3JointFill·driver TIMEOUT 1800s 旧件）／1 rc=1（L436 UpReqMixLogA 旧件 driver failed·信息截断「ctive type has logical parameters」）**（文件内另一 rc=1 命中＝L5 脚本头注释「rc=1 x283, magic=None」非模块行）。
- 步头（L5–L19）：Form-A 注入 9.3 toolchain（COQC/COQCHK/COQLIB/ROCQLIB 四 env）＋ `--baseline scripts/gates/gate7_extract_baseline.json --timeout 1800`——闸本体按契约跑，红为内容红（波令画像同判）。

## 二、任务② build 面 vs #77 对照＝谁落了这批件

**build 面（`8_Build Live tree (order topology, cold, thermal-guarded).txt`）**
- 清单体：compiling 行 L1440–L1564 恰 **63 行**，逐件跟 `EXIT=0` 行（+1）恰 63 行——`grep -c "EXIT=0"`＝63。
- 总结行：**L1567** `CACHE-BUILD-DEPCHECK legacy_validated=0 stale_recompiled=0`；**L1568** `CACHE-BUILD-SUMMARY compiled=63 skipped=1400 fail=0`；L1566 `CACHE-WRITEBACK: 1463 .vo (+digest sidecars)`。
- **63 件清单尾部 20 行**（#44–#63·compiling 行号/EXIT 行号）：

| # | 件 | 行号 |
|---|---|---|
| 44 | leaf_events_b | L1526/L1527 |
| 45 | leaf_events_c | L1528/L1529 |
| 46 | leaf_events_d | L1530/L1531 |
| 47 | leaf_events_e | L1532/L1533 |
| 48 | leaf_replay | L1534/L1535 |
| 49 | leaf_wall | L1536/L1537 |
| 50 | leaf_wb_a | L1538/L1539 |
| 51 | leaf_wb_b | L1540/L1541 |
| 52 | certs_gen | L1542/L1543 |
| 53 | E3_window_transport_draft | L1544/L1545 |
| 54 | **R1_ProperWitnessBijection_draft** | L1546/L1547 |
| 55 | SKFullJudgmentStmtDraft | L1548/L1549 |
| 56 | killwz_law_draft | L1550/L1551 |
| 57 | matrix_union_stmt | L1552/L1553 |
| 58 | s07_diagnose_red_gen3_s03 | L1554/L1555 |
| 59 | s07_diagnose_red_gen3_s12 | L1556/L1557 |
| 60 | s07_diagnose_red_gen4_killwz | L1558/L1559 |
| 61 | supp35_stmt | L1560/L1561 |
| 62 | v4_c1c2_certified_subset | L1562/L1563 |
| 63 | zt49_s04_delta_stmt | L1564/L1565 |

（六件在清单全列：cwb_rs_balanced L1456-1457·leaf_splits_a L1516-1517·leaf_splits_b L1518-1519·leaf_splits_c L1520-1521·leaf_splits_d L1522-1523·R1_ProperWitnessBijection_draft L1546-1547——**六件全 EXIT=0 编过，红在面不在编**。）

**#77 读数（对照基线）**：`CACHE-BUILD-SUMMARY compiled=5 skipped=1395 fail=0`（L3068——转引 `findings/watch-obs-77.md` §六 verified 面；#77 炉日志不在本地树·未复跑·如实登记）＝e508a6e 铭文 `Land five certified wall strip and lcm kit modules` 五件。

**对照定谳（谁落了这批件）**：compare API `4297fe2...6908b474`（#77 head→本炉 head·curl 匿名 GET·cmp.json 1,003,039B 解析过）＝**total_commits=5·files=70·added .v=63**——added .v=63 与 compiled=63 **精确互证（零差额）**。五提交（files 面实测）：

| 提交 | 时间(UTC) | 铭文 | added .v | modified .v | 非 .v |
|---|---|---|---|---|---|
| 1f4399e | 12-16 06:05 | Land balance-certificate leaf cp89c_s6_leaf_fseg_upper_data with registration rows | 1（cp89c_s6_leaf_fseg_upper_data） | 0 | _CoqProject·order.txt |
| **5593717** | 12-16 04:11 | **union landing** | **51** | 5（certs_data00/19·certs_face00/19·certs_kit） | _CoqProject·order.txt |
| 455d5b3 | 12-16 18:38 | staging(clean12): add 11 cleaned statement modules for staged PR review | **11** | 0 | _CoqProject·order.txt |
| **8af5c2f** | 12-17 02:12 | **land rs_weighted recast and consumer plumbing per prescription** | 0 | 6（cwb_rs_weighted·cwb_rs_balanced·cwb_rs_balanced_leaf_period·cwb_rs_bridge_leaf_transfer·cwb_rs_bridge_leaf_witness·cwb_rs_rec60） | — |
| 6908b47 | 12-17 07:44 | Supply the Id carrier to the leaf events family via the closure kit require edge | 0 | 7（leaf_events 族 require 边） | — |

（added 合计 1＋51＋11＝**63** ✓。）

- **六件归属（commits?path 逐件 API·attr_*.json）**：cwb_rs_balanced＋leaf_splits_a..d 五件＝**5593717「union landing」所落**（cwb_rs_balanced 后被兄弟 8af5c2f 复改·path 面两命中 8af5c2f(改)/5593717(落)）；R1_ProperWitnessBijection_draft＝**455d5b3「staging(clean12)」所落**。
- **修复面读数**：cwb_rs_weighted（PRB3 处方病人）gate7 **L1429** `[1408/1463] names=305 rc=0 magic=0/0 missing=0`＝**RECAST 清零正转**；cwb_rs_rec60 L1454 0/0。8af5c2f 铭文自证「per prescription」＝兄弟会话处方修复已落岸；其对 cwb_rs_balanced 的复改未清掉该件 22 魔格。
- 作者面：五提交同 login `hy7pc8gfmf-dotcom`（runner 托管账号·身份面不可分——判据只能取铭文＋files 面·如实登记）。
- **结论**：本批 63 件＝#77 终态后 5 提交所落；六红件 born 于 5593717（五件）与 455d5b3（一件）；兄弟修复（8af5c2f）落在同批且 rs_weighted 已清零——**红非修复偏航·非基建红·系新增件 born 带魔**。

## 三、任务③ step2/3 面：head sha 与 quiescence 判定

- **step2**（`2_Wait for ref quiescence (supersede gate, push lanes only, git-face first).txt`）：L3 `SHA="6908b474ab87f7ad2b337a7ff0fac2fc4225d4ba"`；**L39 `REF-QUIESCENCE: main settled at this run's sha (try 1)`**——第 1 试即 settled（60 轮帽／20s sleep／superseded≥3 中断路全未触发·判 **quiescence PASS**）。
- **step3**（`3_Fetch source tree (git-face primary, gzip-validated tarball fallbacks).txt`）：**L40 `source fetched via git face at 6908b474ab87f7ad2b337a7ff0fac2fc4225d4ba`**（git 面 primary 即成·tarball 三兜底未用）；**L41 `source tree ready (1463 modules)`**。
- **head sha＝6908b474ab87f7ad2b337a7ff0fac2fc4225d4ba**（step2 L3＝step3 L40＝runs API run.head_sha 三面一致）。
- run 元数据（runs API `run.json`）：run_number=**81**·event=push·conclusion=**failure**·created 2026-12-17T07:46:37Z·updated 11:47:46Z·name「Set CI (main)」。system.txt：Reusable workflow chain set-ci-main.yml@6908b474→set-ci-core.yml@6908b474·runner LIVE·labels self-hosted,Windows。

## 四、任务④ gate1/4/6 前闸读数

| 闸 | 文件·行号 | 读数 |
|---|---|---|
| gate1 | `4_gate1 poison-token guard (pre-build fail-fast).txt` **L13** | GBK 乱码骨架·ASCII 数字可读：`ConstructiveWorld_Live .v数=1463 毒=0 …PASS(纯) 扫描时间=2026-12-17T15:45:40`（GBK 面禁解析·锚 ASCII 碎片·毒=0 PASS） |
| gate4 | `5_gate4 comment guard….txt` **L22** | 乱码骨架数字可读：`[gate4ext] v2.1 …=1446 PASS=1423 FAIL=0 REVIEW(人工)=23 UNREADABLE=0 length_cap=30(review) principle=on deep_files=0`；**L1503** `GATE4-YELLOW: review-only findings — artifact-collected, not red`（ASCII 判定行） |
| gate6 | `6_gate6 statement+field Prop census….txt` **L14** | `GATE6-GREEN: no Prop-face regression vs baseline (files=1463)`（ASCII 判定行） |

前闸谱系＝gate1 PASS（毒 0）→gate4 FAIL=0（YELLOW 仅 review 面非红）→gate6 GREEN（files=1463）→build 63/1400/0→gate7 **RED**——红点唯 gate7，与前闸无涉（波令画像逐项对上）。

## 五、外周发现（如实转达·不判·属医生席/红因席/波主裁量）

1. **5 modified .v 被 skip 的 stale 风险面**：certs_data00/19·certs_face00/19·certs_kit 五件被 5593717 修改，本炉 build 却 skip（skipped=1400 含之·**L1567 stale_recompiled=0**）＝源新 .vo 旧；gate7 对该五件读缓存旧 .vo。是否构成证词陈旧属医生席/红因席裁量，本席只呈数。
2. **rc=1 L436 UpReqMixLogA**（旧件·driver failed·报错文本截断「ctive type has logical parameters」）＋rc=-9 两行（L70/L71 TIMEOUT·#77 同两件同象）：#77 炉 rc=1 是否已存在未证（#77 日志不在本地·watch-obs-77 §二 35 行清单未含 rc=1 行·如实登记未证）。
3. gate7 L20 `gate7_extract_run.py:3: SyntaxWarning: invalid escape sequence '\W'`——噪音级。
4. gate7 全程墙钟 09:28:50→11:42:52（≈2h14m）·timeout=1800s 帽内；runs API 单对象无 attempt 字段（未复采 watch-obs-77 的 attempt 面·如实登记）。

## 六、合规登记

### 【CLI-face 登记】

- gh 缺失：`command -v gh` 零输出（watch-obs-77 §五五路实测判例同形）→ gh api 只读以 **curl 匿名 GET** 承载，合计 **14 次**（rate_limit 1·compare 1·runs 1·commits?path 6·commits/&lt;sha&gt; 5）·全 GET 零写·API 匿名 200 零网络红。
- 本地解析＝`python -I` 纯文本（cmp.json/run.json/attr_*/cf_*/日志 grep）；首动作逐字跑（ask 原文）输出 1492。下载数据落独立新目录 `work/log-forensics-002-api/`。

### 【不适用登记】

- **tree_audit**：本席零编译零树动作——不适用（波令原文同判）。
- **prm_pack／prm_score／prm_route／prm_ledger**：纯解析席——无 blind-judge pack 可铸、无 calibration rows 可评、无 judge triple 可路由、无校准轮可记账（watch-obs-77 §五判例同形）；PRM 反馈按八字段契约落 `findings/prm-feedback/log-forensics.json`（反馈环落盘件·非 ledger append）。
- **net_diag／net_probe**：全程零网络红（API 匿名 200）——不适用。
- **轮询腿**：本席任务面无盯守轮询（终态已至·日志在盘）——90s/120s 参数未触发。

### MCP 消费登记

- `mcp__rocqwash__skills_get` ×2（rocqwash-mcp-calling 全文＋rocqwash-net-ops 全文）
- `mcp__rocqwash__capability_index` ×1（mode=summary）
- `mcp__rocqwash__exp_list` ×5（全索引 26 卡＋四症状串 tag 检索 born-clean/magic/leaf_splits/vm_cast 全 count=0＝查无·未 exp_get·如实登记）
- `mcp__rocqwash__exp_append` ×1（**EXP-20261217-0013**·batch=SETCI-RSI-OBS-002·actor=log-forensics·dedup_tag 命中即幂等）

## 七、verified / notCovered

- **verified**（本席实跑）：首动作逐字跑（1492）；gate7 六件逐行读数＋RED 块＋面统计（1463 行·magic≠0=10·missing≠0=0·rc 普查）；build 63 件清单全列＋尾部 20 行＋L1567/L1568 总结；step2 L39·step3 L40-41；gate1/4/6 三闸读数；compare 4297fe2…6908b474（5 提交·added .v=63）＋五提交 files 面＋六件 commits?path 归属＋作者 login；runs API run_number=81/conclusion=failure；exp_append EXP-20261217-0013。
- **notCovered**：#77 `compiled=5`（L3068）系转引 watch-obs-77（该炉日志不在本地·未复跑）；六件 .v 源面泄露三通道分类＝根因席职分（波令使命①·本席 ask 面无此项·未做）；兄弟修法「正解/偏航」终判与 keep/discard 属波主（依附 PRM·零自设评判——本席呈数：rs_weighted 已 0/0·六 NEW 件 born 带魔）；gate7_report.json/gate4_report.json 工件未拉（读数已由步日志直证不缺）；attempt 采样面未复采。

—— log-forensics-002 落盘 2026-12-17·单源只读·零干预·零推送 ——
