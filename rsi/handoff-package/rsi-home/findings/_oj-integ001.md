# _oj-integ001（判定席 CP④⑤）· SETCI-RSI-INTEG-001 · 2026-12-19

**判定行：分家回流整合成立——label=true（六合取全过·本席活家址全量重核：ledger 12=2原+10回流 prov 全带 schema_bad=[]·新候选 2 件 source 面齐（cand-101 md5 2f6c8f4c source=家址首键／cand-skirt-201 md5 0b05ad5e 逐字节原件·冲突 blocker 如实在案）·registry E1-E11 入册 11 类 E10/E11 病案＋签名齐·noise integ_wave_20261219 块旧 74.1 原样保留·外发包 v2 三件齐（README v2 修订块在/MANIFEST 全表 137/137 零坏/快照走查 only_in_snap=0 零意外失配·9 处差异全数=快照后在飞席新写件逐件点名））→ PRM 五点链 admitted（E8 过：prereg judged_at 05:35:34+08 ＜ 本席 label 裁定 05:41:35+08；pack md5 70db234c… 三重互证；prm_score rc 0 agreement=1.0 false_green=0 zero_tolerance_ok=true → prm_route spot-check（MATCH+G2+MED 冻结表·四信封 stamp）→ prm_ledger append id=PRM-SETCI-RSI-INTEG-001-SETCI-RSI-INTEG--08847a5b → --state 复读 admission_state=admitted）；**anchor 漂移实测定谳：errors/registry.json 1d734062fed979f49beb5420d62783b6 ≠ anchors.json 锚面 d73f9a5633274fc121a4a8b0f22ac75f（registry-int dated append E10/E11 所致·本席 md5sum 独立重测）＝**波主须刷新 anchors**（下一波 init 闸将红线停）；GAP-[INTEG001]-[1..5] 终审全数（[1] 锚漂移 blocker/[2] cand-skirt-201 source 键冲突待波主二选一/[3] rows 铸造责任漂移三连复发/[4] res87-301 晚于快照未回流·下波补/[5] 波令首动作命令 SyntaxError 缺陷）；终判权在波主（依附 PRM·零自设评判）。**

## 零、零声明（第零步）

第零步：已载 **rocqwash-mcp-calling** 全文（`mcp__rocqwash__skills_get` 全文回读·黏性入口＋三执行律＋五场景路由表）＋`mcp__rocqwash__capability_index`（mode=summary·活名册逐器行——**活名册无 prm_* 词面**（census 面 census-tools.json 未收 prm_score/prm_route/prm_ledger/prm_pack），四 prm 面以 MCP server 注册面实弹消费·如实登记）；已读卡＝exp_list 全量索引 **26 卡逐卡核读 titles/tags**，症状串『回流整合』『cross-home』『分家』**零命中＝查无如实登记**（无命中卡可读·未产 exp_get·registry-int/bank-int 同判互证）；已读波令 WAVE-ORDER-INTEG-001.md 全文（11 行）＋contract.json amendments 段（:28-31 两修正案＝2026-12-17 pin 重面／2026-12-19 cross-home：ledger 可选 prov 字段＋baseline 1400→1463）＋anchors.json 全文（:15-17 2026-12-19 案同步）。

## 一、任务① 时戳核（E8 律）

- E8 律原文（工单①；OBS001/002 判例 findings/_oj-obs001.md:11·_oj-obs002.md:11）：**prereg 先于判定席 label 裁定**；绑定对象＝判定席 label 裁定时点，非实测件 mtime。
- 本席实测（`date`＋`stat`）：prereg-integ001.json judged_at＝**2026-12-19T05:35:34+08:00**（文件 mtime 05:36:17.12+08 互证）；本席 label 裁定时点＝**05:41:35+08**（NOW-LOCAL 实测·六合取实证落定时刻）。
- **判：E8 过（prereg_ts_before_label_ruling=1）**——盲判 MATCH/G2/MED 锁定先于 label 裁定，ground_truth=null 盲性保留。
- pack 绑定核（本席 md5sum 重测）：`md5sum data/pack-integ001.json` → **70db234c5a577aa462a0c087220339db**＝prereg pack_md5＝pack1 反馈件 remeasured 同值**三重互证**。
- 附如实登记（数据非红线）：prereg metrics `pack_evidence_quotes=13` vs 包内 evidence 实测 **12 条**（本席 json 解析 len(evidence)=12·pack1 反馈件 evidence_entries=12 同值）＝prereg 侧计数漂移 1 条，不触盲性不触 label，登记为数据注记。
- rubric 版本注记（prereg rubric_note 在案）：波令指定 R-PRM-1.4 判读、pack 实铸 R-PRM-1.2、本席 score 面铭牌 R-PRM-1.0——三层版本如实并列，score 按面自身铭牌执行，差异不 gating。

## 二、任务② label 机械裁定（六合取逐项·全部本席活家址实读实跑）

| # | 合取项（工单②原文） | 本席实证锚（本席逐件实跑·非转抄） | 判 |
|---|---|---|---|
| 1 | **inventory 齐** | `data/integ-inventory-001.json`（22,800B·mtime 04:35）`python -I` 解析：rows_to_integrate=**10**·new_candidates=**2**（cand-101/cand-skirt-201）·new_class_preregistrations 在键·homes 四家全录·md5_cross_home_table/mcp_faces/cli_face_registrations/exp_search 全段在；在飞快照纪律（in_flight_note·首扫 9→复检 10·skirtfix-init 04:28:38 在飞追加）如实 | ✅齐 |
| 2 | **ledger 行数断言符** | `python -I` 逐行解析 `ledger.jsonl`：**总行 12**＝行 1-2 furnace-49815017981/furnace-50003738686（无 prov＝原行未动）＋行 3-12 **10 回流行**；schema_bad=[]（9 键 base 全符·行 3-12 prov 两键恰 {source_home,integrated_at}）；integrated_at 统一 2026-12-19T04:39:39+08:00；源家分布 inv119×4／skirtprep×4／monsterclean×1／res87×1＝ledger-int 清单逐行一致；`ends_with_newline=True`＝无拼接残行；快照走查（§二#6）ledger.md5 活↔包同值＝append 后零改动 | ✅符 |
| 3 | **新候选 source 面齐** | candidates/ 实录 **8 件**（README＋cand-001..005＋2 新）；cand-101：md5 **2f6c8f4c267713f35b406bd425245433**（=cand-int 申报值·11083B）·source 键在＝**家址** `D:/ComplexAnalysis/attn/_m2s317-inv119-prep-20261218`·**首键=source**（插入行位次实证）；cand-skirt-201：md5 **0b05ad5e1548c5ab746ca1a37eddfc30**（=分家原件逐字节）·source 键在＝步溯源 `SKIRTPREP-20261218 report step (rsi-cand-skirt)`——冲突 blocker（cand-int.md:45-53）fail-loud 不毁数·家址溯源三面承载（ledger prov＋inventory＋cand-int §二映射）·**待波主二选一（a 现状/b dated 改键）＝GAP-[INTEG001]-[2]** | ✅齐（1 件附在案 blocker） |
| 4 | **registry 审判有据** | `errors/registry.json` `python -I` 解析：classes=**11**·ids E1..E11 顺延零重号；**E10 batch-missing-dependency**（status 210 字符 dated `registered 2026-12-19`·case=skirtprep born shard 12 planb4_u4c3_freezewin_40.v L33 `Unable to locate library` rc=1 病案在卷·doctor_signature={type:dep-precheck…} 可执行）·**E11 v-statement-face-compile-error**（status 215 字符 dated·case=b84-b88 `illegal begin of vernac` 五件病案·doctor_signature={type:statement-scan…} 两腿）；exp_card=pending-link（照册惯例·链归 doctor/main）；md5 实测 **1d734062fed979f49beb5420d62783b6**＝registry-int 申报 post 值逐字一致＝append 有据 | ✅有 |
| 5 | **noise 刷新读数** | `noise.json`（24,435B·mtime 05:00）`python -I` 解析：**integ_wave_20261219 块在**（schema setci-rsi-noise-integ/1·seat=doc-int·wave=SETCI-RSI-INTEG-001·source=observation）；floor_refresh 三层＝全炉墙钟 **95.7% n=9**（新员 #84 403.2min）/成功炉 **21.1% n=4**（无新员·#85 在飞如实）/gate7 步 **49.6% CV=16.7% n=8**（新员 9801s 史最长）；excluded_from_floor 维护快过 5 波＋在飞 2 炉右删失如实；freshness 双读 2.0d/0.12d 均 <7d fresh；**旧 noise_floor_pct=74.1 原样保留**（append-only 实证）＝doc-int 独占写律持守 | ✅刷新 |
| 6 | **外发包 v2 三件齐** | ①**README v2 在**：`README-HANDOFF.md`（10,303B·05:22）修订块头 :3 `## 修订块（v1 2026-12-18 → v2 2026-12-19）`＋ledger 12 行/候选 7 件/E1-E11/floor_refresh/两修正案注记全录；②**字节核过（本席独立全量重核）**：MANIFEST v2 全表 `python -I` 逐行对包实文件 md5＝**137/137 checked·bad=0**；快照走查（活家址↔rsi-home·剔 work/__pycache__）：live 142/snap 134·**only_in_snap=0**·only_in_live=8＋mismatch=1 共 9 处**逐件核对全为快照（~05:09-05:23）后仍在飞席位新写件**（pack 三件/prereg/pack1·fcast1 反馈/remint 卷与反馈——findings/prm-feedback 面·零保护面差·ledger/contract/registry/anchors/candidates 全同）；③**MANIFEST 重算**：137 文件行 v2 重算（rsi-home 134＋README/QUICKSTART·USAGE 沿 v1·自参照不列声明在案）；QUICKSTART v2 状态头（gh api 只读六件 rc=0 magic=0/0·GATE7-GREEN modules=1463·failure=两 artifact 上传步 ETIMEDOUT）remint §四在卷 | ✅三件齐 |

→ **label＝true**。rows 形态：data/score-rows-integ001.json 单行 `{verdict: MATCH, grade: G2, confidence: MED, label: true, route: seat-path}`（本席独立机械盲判·与 prereg 全致＝forecast_agree=1·grade_divergence=0；rows 文件席开工时不存在（本席 `ls` 实证）·按 mint/OBS001/OBS002 判例由判定席铸造——工单表述漂移三连复发立 **GAP-[INTEG001]-[3]**）。G2/MED 依据：整合环六件全部活家址实证＋但 ①registry 锚漂移未重锚（波主动作项）②cand-skirt-201 source 键冲突待波主二选一③res87-301 晚于快照未回流④USAGE v1 数字残留——倾向审查不倾向放行（spot-check 恰当）。

## 三、anchors 重算提醒核（工单⑤·必报项）

- **本席独立重测六锚**（`md5sum` 活家址）：contract.json **97091ac5…✓**·CHARTER.md **20dd6ee6…✓**·wf-setci-rsi.dwf.ts **13875139…✓**·candidates/README.md **a2a7dcf9…✓**·judge/pack-spec-template.json **1e817b0e…✓**；**errors/registry.json 实测 1d734062fed979f49beb5420d62783b6 ≠ anchors.json:22 锚面 d73f9a5633274fc121a4a8b0f22ac75f ✗**。
- 根因链（三席互证＋本席重测）：registry-int 席 04:53-04:54 dated append E10/E11（d73f9a56→1d734062·registry-int.md:40）→ anchors.json（mtime 04:20）未随重锚；remint 验收②同票（remint.md:24）；**本席独立 md5sum 定谳＝漂移实存**。
- **判：anchors_recheck_bad=1 → blockers 必报『波主须刷新 anchors』**——anchors 律 mismatch=红线停（contract self_anchor·anchors.json law 行），下一波 init 闸将在该锚红线停；**派波前须波主 dated 重锚**（anchors.json 属波主写权·本席零写）。连带如实：快照内 registry.json 仍为 1d734062 现势（快照=活家如实·不代修）；四分家 registry 旧值属分家快照制预期。

## 四、任务③ PRM 链自证读数（MCP 实弹·全 rc 0）

| 步 | 面 | 读数 |
|---|---|---|
| CP① pack | pack1 席 05:31 实弹（findings/prm-feedback/pack1-integ001.json） | rc 0·12/12 证据逐字-at-line ok·pack=70db234c5a577aa462a0c087220339db（本席 md5 重测符·三重互证）·首铸 6fd393da 盲性泄漏 fail-loud 重铸如实 |
| CP② prereg | findings/prereg-integ001.json（fcast1 席·pack-only） | MATCH·G2·MED·judged_at 2026-12-19T05:35:34+08·ground_truth=null·E8 过（§一） |
| ④a rows | data/score-rows-integ001.json（**本席自铸**·席开工时不存在 ls 实证） | 单行 `{verdict: MATCH, grade: G2, confidence: MED, label: true, route: seat-path}`（取盲判·mint/OBS001/OBS002 判例同形） |
| ④b score | mcp__rocqwash__prm_score（rows=…score-rows-integ001.json·out=data/score-integ001.json） | rc 0·{schema rocqwash-prm-score/1·metric_rubric R-PRM-1.0}·counts rows=1 decided=1 agree=1·**agreement=1.0·false_green=0·false_cut=0·refusal_rate=0.0·zero_tolerance_ok=true**·per_label true{agree 1/match 1}·per_route seat-path{agreement 1.0} |
| ④c route | mcp__rocqwash__prm_route（MATCH·G2·MED·四信封 chain_id=SETCI-RSI-INTEG-001/step_no=4/pack_md5=70db234c…/pack_ref=data/pack-integ001.json·out=data/route-integ001.json） | rc 0·**route=spot-check**（basis: partial achievement or in-scope carried: one look·冻结表 MATCH+G2） |
| ④d ledger append | mcp__rocqwash__prm_ledger --append（data/ledger-round-integ001.json·domain=SETCI-RSI-INTEG-001·pilot_n=1·verdict=admitted 按 score 如实） | rc 0·**v1 id=PRM-SETCI-RSI-INTEG-001-SETCI-RSI-INTEG--08847a5b**；本席自查发现 v1 metrics `gaps_registered_total=4` 系误计（§五实铸 GAP-[INTEG001]-[1..5]＝5 条）→ 依账面自身 same-round later-recording 语义 append 修正行 rc 0·**v2 id=PRM-SETCI-RSI-INTEG-001-SETCI-RSI-INTEG--3468643e**（gaps_registered_total=5·verdict 仍 admitted）＝账 append-only 禁改·修正以新行承载（fail-loud 双行如实） |
| ④e state 复读 | mcp__rocqwash__prm_ledger --state --domain SETCI-RSI-INTEG-001（v1 后＋v2 修正行后各一读） | 两读均 rc 0·**{"admission_state":"admitted","domain":"SETCI-RSI-INTEG-001","last_round":"SETCI-RSI-INTEG-001-oj1-integ001-cp4cp5"}**＝复读自证过（later-recording 解析至 v2 修正行） |
| CP2 前轮 | fcast1 席 prereg 轮（fcast1-round-record.json·round=SETCI-RSI-INTEG-001-CP2-blind-prereg·domain=setci-rsi-integration·verdict=pending·rubric_ver=R-PRM-1.4） | 已在账（前轮如实·与本席 admission 轮异 domain 异 round·无覆盖） |

（④d 首调以 JSON 串传 append 形参＝typed exit 9 `round record not found`——MCP 面实参契约为**轮记录文件路径**·改传 data/ledger-round-integ001.json 后 rc 0·fail-loud 如实登记。）

## 五、任务④ GAP-[INTEG001]-[n] 终审（本席铸号定谳·波内零预投票·逐条本席实读重锚）

| GAP | 一句话 | 终审锚（本席实读/实跑） | 终判 |
|---|---|---|---|
| GAP-[INTEG001]-[1] | registry 锚漂移：errors/registry.json 1d734062 ≠ anchors.json 锚面 d73f9a56 | **本席 md5sum 六锚独立重测**（§三）＋registry-int.md:40 前后值＋remint.md:24 同票——三重实证；根因=registry-int dated append 后 anchors 未随重锚（波主写权面） | **confirmed（blocker·波主须刷新 anchors）**——下一波 init 闸红线停·派波前 dated 重锚 |
| GAP-[INTEG001]-[2] | cand-skirt-201 source 键冲突：波令『加 source 字段』遇原件既有步溯源 source 键 | cand-int.md:45-53 冲突实测＋本席实读件内 source 值（步溯源字面）＋md5 0b05ad5e 逐字节原件＝不毁数处置正确；家址溯源三面承载在案 | **confirmed（待波主二选一：(a) 维持现状/b) dated 令改键重插）**——数据面完整·仅家址标注键缺位 |
| GAP-[INTEG001]-[3] | rows 铸造责任漂移三连复发：工单④命名 score-rows-integ001.json 为输入而席开工时不存在 | 本席 `ls data/` 实证（score-rows-integ001.json 缺席·mint/obs001/obs002 三波同形有前例 data/score-rows-obs002.json）＝**OBS001-[4]/OBS002-[4] 第三连发**；本席按判例铸造 | **confirmed（recurrence×3·建议波令明书 rows 由判定席写）** |
| GAP-[INTEG001]-[4] | res87 cand-res87-301（pack 9a84bb0a…·ts 05:01:19+08）晚于回流快照未入活家址 | remint.md:69（漂移 c）＋bank-int.md:40（漂移登记）双席同票；本席未实读 res87 家原件（快照制如实·catalogued 值两席一致） | **confirmed（open·下波快照回流补）**——ledger-int/cand-int 下一快照收编 |
| GAP-[INTEG001]-[5] | 波令首动作命令语法缺陷：`[r,d,f for …]` 列表推导 SyntaxError rc=1 | remint.md:11-13 fail-loud 原样登记未代改；与 ENG-interpolate-pinned-paths-into-asks 同族（内插常量/命令未验证） | **confirmed（波令铸造面缺陷·fail-loud 处置正确）** |

数据注记（非 GAP 票·如实转达）：prereg evidence 计数 13 vs 包内实测 12（§一）；monsterclean init 行 origin 读数缺位（remint 漂移 d·res87 有）；USAGE.md §7 v1 数字残留（remint 漂移 e·波令只授权 QUICKSTART）；doc-int 漂移登记 live 工作流面 set-ci-main.yml vs 契约钉面 set-ci-core.yml（doc-int.md:63·观侧不诊断）；survey O1-O4（skirtfix 在飞／inv120 落行缺位／分家 contract 旧版／E 类 findings-only）。

## 六、【不适用登记】

- **prm_pack（本席）**：不适用——CP① 组包已由 pack1 席本波实弹收件（rc 0·12/12·md5 70db234c…）；本席工单无组包步，重复组包零信息增量；替代形＝本席 md5 重测完成 prereg↔pack 绑定核（§一）。
- **tree_audit**：本波零编译·零 .v 树面动作→不适用（波令原文预登记「tree_audit 不适用」）。
- **net_diag／net_probe／gh api**：本席零网络动作（全证据本地盘只读·零 gh/curl）→不适用；GitHub 现势读数承 remint/doc-int 在卷（本席不重复外呼）。
- **usage_audit**：本席回执自检面——本卷 `mcp__rocqwash__` 词面命中见 §八（skills_get×1／capability_index×1／exp_list×1／prm_score×1／prm_route×1／prm_ledger×2／exp_append×1）。
- **技能自检句三读数**（mcp_server selftest／套件线／capability_index CLI 三读一数）：未跑——零 CPU 律禁编译类 CPU 功·如实登记不跑（registry-int 同形判例）。

## 七、【CLI-face 登记】

本席 Bash 全部只读/纯文本/校验和动作（零编译·零提取·零网络·gh api 零调用）：`date`×3（NOW-LOCAL/NOW-UTC/E8 裁定时点）·`stat -c '%y %n'`×2（prereg/pack/pack-spec/反馈件 mtime）·`md5sum`×2（pack＋六锚重测）·`ls`（rows 缺席实证）·`grep`（GAP-[INTEG001] 全波零预投票实证×2／漂移句清点）·`python -I`×8（ledger 逐行 schema＋prov 校验／candidates md5＋source 键／registry 类表／noise 块读数／inventory 完整性／pack evidence 计数／MANIFEST 全表 137/137／快照走查 live↔rsi-home 142/134 逐件 md5 等值）——`python -I` 隔离模式纯 JSON/校验解析·零子进程编译。写盘仅 Write 工具落 ask 命名件三件：rows（data/score-rows-integ001.json）／轮记录（data/ledger-round-integ001.json）／本卷＋反馈件（findings/·ask 命名）；score/route 两件由 MCP 面 --out 写。

## 八、MCP 消费登记

- mcp__rocqwash__skills_get ×1（rocqwash-mcp-calling 全文）
- mcp__rocqwash__capability_index ×1（mode=summary·活名册·prm_* 词面缺位如实登记）
- mcp__rocqwash__exp_list ×1（全索引 26 卡·三症状串查无如实登记）
- mcp__rocqwash__exp_get ×0（无命中卡可读·查无如实登记）
- mcp__rocqwash__prm_score ×1（rc 0·§四④b）
- mcp__rocqwash__prm_route ×1（rc 0·spot-check·§四④c）
- mcp__rocqwash__prm_ledger ×3（--append×2＝v1 id=…08847a5b＋v2 修正行 id=…3468643e·--state×2 两读均 admitted·§四④d/④e；首调实参形 typed exit 9 如实登记；v1 计数误 4→v2 修正 5 双行如实）
- mcp__rocqwash__exp_append ×1（**EXP-20261218-0136**·batch=SETCI-RSI-INTEG-001·actor=oj1-integ001·dedup_tag miss 正常 append）
- prm_pack／tree_audit／net_*：不适用（§六·理由与替代形在案）

## 九、verified / notCovered / findings / conclusion

- **verified**（本席实跑）：E8 时戳核（date＋stat 双面）；pack md5 重测符（三重互证）；**六锚独立重测（5/6 符·registry 漂移定谳）**；ledger 12 行逐行 schema＋prov＋源家分布全检；candidates 8 件实录＋两新件 md5/source 键；registry 11 类 E10/E11 病案＋签名＋dated 实读；noise 块三层读数＋旧值保留实证；MANIFEST 全表 137/137 零坏＋快照走查逐件对账（9 处差异逐件点名）；exp_list 三症状串检索；rows 铸造＋prm_score/prm_route/prm_ledger --append/--state 四调全 rc 0；exp_append rc 0；GAP-[INTEG001]-[1..5] 逐条锚点重读。
- **notCovered**：波主重锚动作（anchors.json 波主写权·本席零写）；cand-skirt-201 source 键二选一裁决（归波主）；res87-301 回流补收（归下波快照·catalogued 值未实读原件）；兄弟在飞炉终态（50368629723 in_progress／50371398704 queued·doc-int/remint 读数在卷·本席不重复外呼）；GitHub 现势独立复读（承 remint gh api 面读数·本席零网络）；E8 随包传播律的包外落地核查（distill §一.1 点名已录·使用面归推送席）。
- **findings**（外围转达不判）：①prereg 侧 evidence 计数漂移 13 vs 12——pack1/本席两读数一致 12·不触盲性②MCP prm_ledger append 形参实为**轮记录文件路径**（CLI --append 语义为 JSON 串）——两形差异如实登记供后续席③活名册（capability_index census 面）无 prm_* 词面而 server 注册面有—— census 滞后现象·照「活读数治理」以 server 注册面为准·如实登记④skill 自检句三读数零 CPU 未跑（registry-int 同形判例）。
- **conclusion**：INTEG-001 整合真转——分家四家数据全量回流活家址（12=2+10·prov 全带·append-only·零污染）＋新候选 2 件入册＋E10/E11 审判入册＋noise 分层地板刷新＋bank 蒸馏落盘＋外发包 v2 三件齐；校准环 admitted（盲判与 prereg 全致·零假绿）；**唯二波主动作项：①registry 锚漂移须 dated 重锚（blocker·下一波 init 闸红线停）②cand-skirt-201 source 键二选一**；res87-301 与分家后续在飞面归下波快照。PRM 反馈八字段落 findings/prm-feedback/oj1-integ001.json。

—— _oj-integ001 落盘 2026-12-19T05:46+08:00·判定席 CP④⑤·零 CPU 律全程持守·零编译零提取零认证零推送·兄弟沙箱全程只读 ——
