# _oj-integ002 · SETCI-RSI-INTEG-002 · 判定席（CP④⑤）终审卷（零 CPU·2026-12-19）

工单＝WAVE-ORDER-INTEG-002·席名 oj1-integ002·盲判来源＝findings/prereg-integ002.json（fcast1 席·judged_at 2026-12-19T17:36:19+08·MATCH/G2/MED·ground_truth=null·pack md5 钉 c55fa76989960d594a062152b6ccf042）。

**判定行：分家回流第二轮整合成立——label=true（六面机械裁定全过，逐面见 §二）→ PRM 五点链 admitted（E8 过：prereg judged_at 17:36:19+08 ＜ 本席 label 裁定 17:37:55+08·ground_truth=null 盲性保留·pack md5 c55fa769 三重互证；prm_score rc0 agreement=1.0 false_green=0 false_cut=0 refusal_rate=0.0 zero_tolerance_ok=true → prm_route spot-check〔MATCH+G2+MED 冻结表·四信封 stamp chain/step4/pack-md5/pack-ref〕→ prm_ledger --append rc0 id=PRM-SETCI-RSI-INTEG-002-SETCI-RSI-INTEG--d3cf2147 → --state 复读自证 {admission_state=admitted, domain=SETCI-RSI-INTEG-002, last_round=SETCI-RSI-INTEG-002-oj1-integ002-cp4cp5}）；anchors 8/8 复测全绿＝registry-int-002 判定行的『波主须刷新 anchors』提醒已由波主 2026-12-19d/e/f 三修正案兑现（registry pin 1d734062→494af4e9 入锚＋CANON.md/prescriptions.md 第 7/8 锚）——本波无新锚漂移 blocker；GAP-[INTEG002]-[1..6] 终审全数（§五）；终判权在波主（依附 PRM·零自设评判）。**

## 〇、第零步申报（存档）

①`LocalToolSearch select:mcp__rocqwash__skills_get` → `mcp__rocqwash__skills_get(rocqwash-mcp-calling)` 全文＋`mcp__rocqwash__capability_index(mode=summary)`（95 器逐器行活名册）；②`mcp__rocqwash__exp_list` 症状串检索三发：tag=回流整合→count=0、tag=cross-home→count=0、tag=分家→count=0（total=26·面 hint「count=0 即缺席终数据·禁 variate 重查」遵行）＝**查无如实登记**（连续第三波同读数）；③`findings/WAVE-ORDER-INTEG-002.md` 全文＋`contract.json` amendments 段（2026-12-17 pins 重面／2026-12-19 cross-home prov 字段＋baseline 1463／2026-12-19b canonical law）已读；④typed standards skillsLoaded/cardsRead/triageNotes 已随回执申报。

## 一、任务① 时戳核（E8 律）

- E8 律（RX-05·GAP-37·prescriptions.md:180-200）：**prereg 先于判定席 label 裁定；绑定对象＝判定席裁定时点，非实测件 mtime**（errors/registry.json:64-67 dated 修正块在册）。
- 本席实测三时点（`date`＋`stat -c '%y %n'`）：
  - pack 落盘 mtime＝2026-12-19 17:30:22（data/pack-integ002.json·pack-spec 17:30:19 先于 pack＝铸造序正）；
  - prereg judged_at＝2026-12-19T17:36:19+08（件 mtime 17:36:23·findings/prereg-integ002.json）；
  - 本席 label 裁定时刻＝NOW-LOCAL 2026-12-19T17:37:55+08（第零步后首次机械裁定前实读）。
- **判：E8 过（prereg_ts_before_label_ruling=1）**——盲判 MATCH/G2/MED 锁定先于本席裁定 96 秒；ground_truth=null＝盲性保留。
- pack md5 三重互证：`md5sum data/pack-integ002.json`＝c55fa76989960d594a062152b6ccf042＝prereg pack_md5 钉值＝pack action 文本自载快照钉值（remint 面引用同值）。pack 证据面本席清点＝**15 件全 "verify":"ok"**（prereg rationale 计「13 证据」＝计数漂移·见 GAP-[INTEG002]-3）。

## 二、任务② label 机械裁定（六面全过→label=true）

1. **inventory 齐 ✓**：`data/integ-inventory-002.json`（3458 行·survey 席 16:18:44 落盘）本席全读——对账表 reconciliation_line「92 -> (gate1: -78, 12 clusters) -> 14 -> (gate2: -0) -> M=14 -> backflow M'=14」（inventory:1955）；12 簇逐簇 carriers 表齐（L1/L2 各 9 窝携带·L3-12 各 6 窝·inventory gate1_cluster_table）；rows_to_integrate 14 行逐行 fp9＋schema_9field_ok； excluded_duplicate_rows 78 条逐条在卷。
2. **ledger 行数断言符 ✓**：`python -I` 逐行 json.loads 活家址 ledger.jsonl＝**26 行**；首 12 行 fp9（九字段规范化·剔 prov·键排序紧凑分隔符 md5）与 inventory live_baseline.fp9_index **12/12 逐行相同**＝原 12 行零改；回流 13-26 行 fp9 与 inventory rows_to_integrate **14/14 全符**；**字节前缀断言：首 12 行字节数＝6537＝inventory 快照载值（6537B）精确符**＝append-only 铁证；**回流 prov 14/14 全带**（prov={source_home, integrated_at=2026-12-19T16:23:53+08:00}·integrated_at 单值集合实测）＝波令验收「回流行 prov 全带」成立（pack 文本「9 of 14 carrying prov」系源行面读数·保守向漂移·见 GAP-[INTEG002]-1）。
3. **新候选 source 面齐 ✓（冲突如实）**：本席 `python -I` md5＋键面三件——cand-prsi-401.json 9570B/42b8af05…＋cand-prsi-draft.json 6093B/be9ce9ea…＋cand-res87-301.json 9995B/0767f170…＝inventory 钉值三重一致；三件顶层 `source` 键全在且非空（401＝「SETCI-PUSH-RSI-20261219 packcaster seat (CP1 draft) + oj-prsi judgment seat (CP4/CP5 finalization)…」；draft＝packcaster CP1 面；res87-301＝「RES87-DATA-20261219 report step (rsi-cand-res87)」）；candidates/ 目录 11 面（README＋既有 7＋新 3＝「7→10 件」符）。家址级 source 键插入冲突＝GAP-[INTEG001]-[2] 复发（cand-int-002 §五·扩 4 件·禁覆写禁重复键判例处置·待波主二选一）——INTEG001 判例同形下 label=true 判例沿用。
4. **registry 审判有据 ✓**：本席 `python -I` 全读 errors/registry.json（md5 494af4e9f06acc25f916ebeb4881dd0f·10146B·classes 12＝E1..E12 顺延）——E12（upload-channel-etimedout）全文在卷：case＝#84 50286088272 步16/18 upload 失败 64s/22s 而 gate7/gate5/coqchk/gate2 全绿＋#85 50368629723 步16/18 失败 23s/22s 同形（step12 window-flip 证据）＋三巷探针（api 200×2／github.com:443 split／artifacts getaddrinfo-fail×2）；doctor_signature type=channel-probe 可执行无编译（net_probe≥2 稳定轮＋runs/jobs API 步面复读＋S14 基础设施红/内容红强制分类）；status＝「registered 2026-12-19 (dated append by registry-int seat, batch SETCI-RSI-INTEG-002, adjudicated from E12-c pre-registration at two independent sites: push-rsi rsi-doctor.md:31-37＋uploadfix rsi-doctor.md:74-96, exp card EXP-20261219-0006)」——**dated＋双窝独立预注册转引＋真类标准＋病案＋可执行签名五要件齐＝审判有据**；E1-E11 未动（顺延 ids 实测）。
5. **noise 刷新读数 ✓**：本席 `python -I` 读 noise.json（md5 acc1dac590269d52e1c85b0dd14925dd·46047B·14 键）——integ2_wave_20261219 dict 块在（doc-int 独占写·INTEG-002 dated 块）：verdict_line 全文＝全炉墙钟 r/m 93.5%（n=10·新员 #85 328.1min 上传红）／成功炉 21.1%（n=4）／gate7 步 50.1% CV(pop) 16.2%（n=9）＋「6684d20 两败＝启动即死幽灵炉（零步骤·jobs 空面）＋一绿 50459945154 系维护族快过非炉烧绿——均不入池」＋九家 noise 面读毕＋stale-after 2026-12-26；关键词命中实测 6684d20/93.5/21.1/50.1/16.2/stale-after 全 hit。旧地板（observation_wave 10 行＋integ_wave 13 行）保留＝append-only 块律守。
6. **外发包 v3 三件齐 ✓（以 v5 载 v3 名分·越序 fail-loud）**：本席实勘 `D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/`——①README-HANDOFF.md（25475B·mtime 17:19）顶块头「修订块（v4 2026-12-19 → v5 2026-12-19b·INTEG-002 补落·**波令名 v3**）」在＋v4 块内 v3 线 fail-loud 登记（「v3 包件未落盘·版本越序直上 v4·不虚记 v3 存在」）＋v5 对账表（92→−78→14→−0→M=14→M'=14·prov 全带）；②QUICKSTART-CI推送席.md（8213B·17:20·v5 状态头：6684d20 桥面两败一绿核实＋幽灵炉归因转引＋现势主树 cd47eac #93 在飞）在；③MANIFEST.md（17205B·17:20）头行「194 files (v4: 175; v2: 137; v1: 119)·MANIFEST 自身不列」——**本席独立复跑全表字节核**（`python -I C:/Users/Live/AppData/Local/Temp/oj-manifest-verify-integ002.py`·管道表 194 条逐件 md5）＝**194/194 ok·BAD total 0·missing 0**。版本链判定＝remint-002 判例（波令铸 16:02 早于 CANON-001 v4 落盘 16:49·v3 直改即毁 v4 正典块＝违零毁纪律→越序续编 v5·v3 名分由 v5 块兑现·终审见 GAP-[INTEG002]-2）。

**六面 AND＝label=true。** 盲判 MATCH/G2/MED（rows 单行·取盲判）与本席机械真值 label=true 合。

## 三、任务③ PRM 五点链（全 MCP 面实弹·自证读数）

- rows 铸造＝`data/score-rows-integ002.json`（本席 Write 落盘·单行 `{verdict: MATCH, grade: G2, confidence: MED, label: true, route: seat-path}`·取盲判三值＋本席机械 label）。
- `mcp__rocqwash__prm_score`（rows+out）rc0：counts.rows=1 decided=1 agree=1·**agreement=1.0 false_green=0 false_cut=0 refusal_rate=0.0 zero_tolerance_ok=true**·per_route seat-path agree 1/1（out=data/score-integ002.json）。
- `mcp__rocqwash__prm_route`（verdict/grade/confidence＋四信封 chain_id=SETCI-RSI-INTEG-002·step_no=4·pack_md5=c55fa769…·pack_ref=data/pack-integ002.json）rc0：**route=spot-check**（basis「partial achievement or in-scope carried: one look」·out=data/route-integ002.json）。
- 轮记录＝`data/ledger-round-integ002.json`（八字段·本席 Write 落盘）。`mcp__rocqwash__prm_ledger --append` 首调以**内联 JSON 字符串**入参＝typed rc9「round record not found: …{...}」如实在案（形参＝路径非内联·禁修数）→ 以路径重调 rc0：**appended id=PRM-SETCI-RSI-INTEG-002-SETCI-RSI-INTEG--d3cf2147**（ledger=D:\ComplexAnalysis\rocqwash\docs\prm-calibration-ledger.jsonl·appended=1）。
- `mcp__rocqwash__prm_ledger --state --domain SETCI-RSI-INTEG-002` rc0 复读自证：**{admission_state: admitted, domain: SETCI-RSI-INTEG-002, last_round: SETCI-RSI-INTEG-002-oj1-integ002-cp4cp5}**——admission_loop 全链闭合。

## 四、任务⑤ anchors 重算提醒核

- 本席 `python -I` 对 anchors.json（8 修正案至 2026-12-19f）anchors 段八件逐件 md5 断言：**contract.json 62c4b8d7／CHARTER.md 20dd6ee6／errors/registry.json 494af4e9／wf-setci-rsi.dwf.ts b139c935／candidates/README.md a2a7dcf9／judge/pack-spec-template.json 1e817b0e／CANON.md 164d48ef／prescriptions.md e8c4bf69 —— 8/8 全 OK 零漂移**。
- registry-int-002 判定行载「registry.md5 已变 1d734062…→494af4e9…·波主须刷新 anchors」——**该提醒已被兑现**：anchors.json 修正案 2026-12-19d（「E10/E11 formally registered…registry md5 refreshed」实为 494af4e9 入锚）＋e（CANON v1.1 重钉）＋f（prescriptions 第 8 锚＋anchors 现势重照 891bc480）＝波主已重锚。**本席结论：无『波主须刷新 anchors』blocker**（本波 registry 无人再写：E12 append 在重锚之前已含于 494af4e9 现值·8/8 复测即证）。
- 波令谱系行「anchors 现值 contract 97091ac5…/registry 1d734062…」系 v4 前旧态引述（CANON-001 波 remint 升 8 锚后过时）——按活读数治理如实升级·不擅改波令（GAP-[INTEG002]-5）。

## 五、任务④ GAP-[INTEG002]-[n] 终审（本席铸票并逐条终裁）

- **GAP-[INTEG002]-1（prov 读数漂移·保守向）**：pack action 文本与 prereg rationale 载「9 of 14 carrying prov／prov 9/14 非全带→G2」；本席活账实读＝**14/14 全带**（integrated_at 单值 16:23:53+08）。9/14 系 inventory O4 之**源行面**读数（兄弟家 5 行无 prov），被两席文本带入活账语境＝语境混载。方向＝保守（少记不虚记）·零 false-green·活面治理·**闭（登记不修 pack/prereg 已落盘件）**。验收「prov 全带」成立。
- **GAP-[INTEG002]-2（版本链越序 v3 缺位·实落 v5）**：波令名 v3·包面 v4（CANON-001 波 16:49 先行）→v5（INTEG-002 remint）。终裁＝**越序成立**：v3 直改即毁 v4 正典块违零毁纪律·v4 逐字保留·v3 名分由 README v5 修订块头兑现＋fail-loud 双登记（README v4 块＋MANIFEST 头行）·波令实质使命（快照刷新＋README 修订块＋QUICKSTART 状态面＋MANIFEST 重算）四项全兑付（194/194 本席复跑）＝**闭（成立）**。教训行（归后波波令铸造席）：外发包包面波令宜写「现势版号+1」不写死版名。
- **GAP-[INTEG002]-3（prereg 证据计数漂移）**：prereg rationale「13 证据全 verify=ok」vs 本席清点 pack evidence＝**15 件全 "verify":"ok"**。计数漂移在 prose 面·verdict/grade/confidence 三元组不受影响·方向保守·**闭（登记）**。
- **GAP-[INTEG002]-4（候选 source 家址键冲突＝GAP-[INTEG001]-[2] 复发·扩 4 件）**：三源件顶层均带 seat 级 source 键·家址级键插入须覆写/重复键＝禁；cand-int-002 沿 INTEG001 判例逐字节落盘＋三面承载家址溯源（本报告映射＋prm-feedback＋ledger prov.source_home）。**裁定权归波主（a 维持现状／b dated 授权别名键）——OPEN 携带**·本席维持判例「fail-loud 不毁数」。
- **GAP-[INTEG002]-5（波令 stale 框面）**：波令锚值引述（97091ac5/1d734062）与「六锚件」系 v4 前旧态·现势 8 锚 8/8 绿。按活读数治理·登记不擅改·**闭（登记）**。
- **GAP-[INTEG002]-6（skirtland LEDGER-FACE-NOTE 观察终裁）**：inventory O10 转引 skirtland init4 行自报「rsi 副本 ledger 行数 15 不变而字节面 md5 漂移」。终裁＝**同胞家内观察·无活家影响**（活家址 ledger 26 行本席 fp9 12/12+14/14＋字节前缀 6537B 精确符＝零损）；append-only 律以行序/前缀为断言面非全件 md5 单值·兄弟副本面归各波处置·**闭（观察）**。
- 在案他族 GAP 照录不裁（判权在各自波主）：GAP-[PUSHRSI]-3/-4/-5/-6/-7·GAP-[UPLOADFIX]-3/-4·GAP-[SKIRTLAND]-1/-2/-3·GAP-[INTEG001]-[2]（=本席 -4 承接）·CANON §五 CONF-1（待用户裁）。

## 六、纪律·消费登记·写权申报

- **零 CPU 律**：本席 Bash 全只读/纯文本/校验和（`date`×2·`stat`×1·`md5sum`×3·`ls/find/grep/head/sed/wc` 清点检索·`python -I`×9 纯 JSON/校验解析含全表 MANIFEST 复核——零编译/零提取/零认证/零网络·gh api 零调用·curl 零调用）；兄弟沙箱全程只读（快照制·读数时点如实随卷）。
- **写权面（本席命名授权）**：`data/score-rows-integ002.json`＋`data/ledger-round-integ002.json`＋`findings/_oj-integ002.md`＋`findings/prm-feedback/oj1-integ002.json`（ask 命名五件内）；scratch 解析脚本落系统临时目录（`C:/Users/Live/AppData/Local/Temp/oj-manifest-verify-integ002.py`·非活家址）；**活家址受护面（ledger/candidates/errors/noise/anchors/既有件）全零写**·score/route 两件由 MCP 面 --out 落盘。
- **MCP 实弹七面**：skills_get／capability_index(summary)／exp_list×3（症状串零命中）／prm_score／prm_route／prm_ledger×3（--append 首调 rc9 typed 如实＋路径重调 rc0＋--state 复读 rc0）／exp_append（rc0 id=EXP-20261219-0050·batch=SETCI-RSI-INTEG-002·actor=oj1-integ002）。
- **【不适用登记】**：`prm_pack`（本席为判定席非铸造席·pack 已由 pack1-integ002 席铸成 c55fa769·本席消费）；`tree_audit`（判定对象＝ledger/candidates/registry/noise/MANIFEST 数据与文档面·零 .v/.lean 树面消费·零 CPU 律；各家收据在卷如 uploadfix data/tree_audit-rsiwork-uploadfix-doctor.json exit 0）；技能自检句三读数（mcp_server --selftest／套件线）＝零 CPU 律禁 CPU 功·如实登记不跑。
- **【CLI-face 登记】**：`python -I`（隔离模式纯解析·非 rocqwash 工具 CLI 活调）／`md5sum`/`stat`/`date`（校验与时戳面）／`ls`/`find`/`grep`/`head`/`sed`/`wc`（清点检索面）。

## 七、verified / notCovered

- **verified**（本席实跑）：E8 三时点核（date＋stat）；pack md5 三重互证＋证据 15 件全 verify 清点；anchors 8/8 逐件复测；ledger 26 行 fp9 12/12＋14/14＋字节前缀 6537B 精确断言＋prov 14/14；candidates 3 新件 md5＋source 键＋目录 11 面；registry E12 全文五要件＋classes 12；noise integ2 块六关键词＋verdict_line 全文；外发包三件在勘＋MANIFEST 全表 194/194 独立复跑；PRM 四调（score/route/append/state）全 rc0＋exp_append rc0；GAP-[INTEG002]-[1..6] 逐条锚点重读终裁。
- **notCovered**：波主对 GAP-[INTEG002]-4 的二选一终裁（归波主）；#93 cd47eac 在飞炉终态与 #91 内容面红根因（盯守席/波主·remint/doc-int 呈数·本席零网络不外呼）；GitHub 现势独立复读（零网络）；兄弟家终态在飞演进（快照制·inventory 16:18 与 remint 17:16 两时点在卷）；usage_audit 验消费腿（本席未调·判读归后续审计席）；exp 账索引 desync 族复读（多席同族在途如实登记）。

—— _oj-integ002 落盘 2026-12-19T17:4x+08·零 CPU·盲判 MATCH/G2/MED·label=true·PRM admitted·终判权在波主 ——
