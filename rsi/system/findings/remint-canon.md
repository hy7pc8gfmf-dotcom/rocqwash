# remint-canon · 外发包 v4 修订席报告（SETCI-RSI-CANON-001 · 零 CPU · 2026-12-19）

- 席：`remint-外发包v4`（外发包 v4 修订席·wf-setci-rsi-canon-001.dwf.ts:54）。写权面＝`D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/`（整包）＋本卷 `findings/remint-canon.md`＋`findings/prm-feedback/remint-外发包v4.json`；兄弟沙箱全程只读；**活家址系统面零写**（只读＋解析）。
- 波令：`findings/WAVE-ORDER-CANON-001.md` 全文（9 行）＋正典 `CANON.md` 全文（41 行）＋处方库 `prescriptions.md` 全文（405 行）＋`contract.json` 2026-12-19b 正典化修正案（:31）与 :52 canonical_law 已读。
- 判定行：**外发包 v4 四件齐——快照重灌 INTEGRITY PASS（172=172·0 失配·0 残件·剔 work/__pycache__·CANON.md＋prescriptions.md 两新面在包）＋七锚件字节核 6/7（registry 锚漂移 fail-loud 继承登记）＋README-HANDOFF.md v4（v3→v4 正典化修订块·正典律三句·v2 历史链保留）＋QUICKSTART v4 正典行（R1-R7＋RX-01 born-clean RECAST）＋MANIFEST v4 重算（175 件·抽检 6/6 PASS）；remint-canon.md 本卷＋prm-feedback 八字段件落盘；零 CPU 全守（零编译/零提取/零认证/零推送）。**

## 〇、首动作与第零步

- **首动作逐字跑**（波令原令一字未改）：
  ```
  python -I -c "import os;print(len([f for r,d,fs in os.walk(r'D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/rsi-home') for f in fs]))"
  ```
  实测输出＝`134`（v2 快照现势·重灌前基线）。重灌后同命令读数＝172（见 §一）。
- **第零步四道**：①`LocalToolSearch select:mcp__rocqwash__skills_get` → `skills_get(rocqwash-mcp-calling)` 全文＋`capability_index(mode=summary)`（92 器行活读数·每器一行用途＋MCP 面数）；②`exp_list` 症状串检索：batch=SETCI-RSI-CANON-001 → count=0；tag=handoff／外发包／快照 → 均 count=0（absence_confirmed）；全量 26 条索引逐条比对症状串＝**零命中·查无如实登记**（rocqwash 经验库 26 卡全为 ENG-* 堆外卡·无 SETCI-RSI 席位卡）；③`findings/WAVE-ORDER-CANON-001.md` 全文＋`CANON.md` 全文已读；④首回复开头申报＋typed standards（skillsLoaded/cardsRead/triageNotes）已带。

## 一、任务①快照刷新（先删旧 rsi-home 再复制·防残件）

- 执行序：`rm rsi-home（shutil.rmtree）` → `shutil.copytree(活家址, rsi-home, ignore={work,__pycache__})`（python -I·【CLI-face 登记】＝文件操作与解析·非 rocqwash 词面·零 CPU 律内合法）。
- 完整性核（独立第二遍 os.walk 逐文件 md5 等值断言）：**src 172 ＝ dst 172·only-in-src 0／only-in-dst 0／md5-mismatch 0·work/__pycache__ in dst 无 → INTEGRITY PASS**。
- 两新面在包实测：`CANON.md` md5 `4d85003901ba4e86a3b2241e5f98c798`（＝anchors 第 7 锚钉值逐字节一致）／`prescriptions.md` md5 `3966fce938f7624b58e6ece65e16c4eb`。
- 快照时点（如实登记）：2026-12-19 16:4x（copytree 执行时点）·活家址现势含 INTEG-002 全部落盘席成果（ledger 26 行／registry E1-E12／candidates 10 件＋README／CANON＋prescriptions＋INTEG-002 判例卷）。**本席 remint-canon.md／prm-feedback 件落盘晚于快照——不在快照与 MANIFEST 内**（沿 v2 席同款登记）。
- 剔除面：活家址 `work/`（根目录·apply1/log-forensics 等工作区）整目录＋任何 `__pycache__`（实测活家址现势无 __pycache__ 命中·剔除律照走）；快照内无残件（核 PASS）。

## 二、任务②字节核（七锚件 md5 对活家址 anchors.json 逐件断言）

命令＝`python -I` 逐件 hashlib.md5 实测，对活家址 `anchors.json` anchors 段（**七件**锚值·amendment 2026-12-19c）断言；快照面与活家址面双跑（结果逐字节相同·快照＝活家址现势）：

| 件 | 实测 md5 | 锚面 md5 | 判 |
|---|---|---|---|
| contract.json | 62c4b8d754fff0927cee7acabdd9d444 | 同 | PASS |
| CHARTER.md | 20dd6ee613e0e412b8249b7169d3e538 | 同 | PASS |
| errors/registry.json | **494af4e9f06acc25f916ebeb4881dd0f** | **1d734062fed979f49beb5420d62783b6** | **漂移（fail-loud 登记）** |
| wf-setci-rsi.dwf.ts | b139c9352bfc625911e580e36a6dbf24 | 同 | PASS |
| candidates/README.md | a2a7dcf91b53eebc78f1abac7c81eb4c | 同 | PASS |
| judge/pack-spec-template.json | 1e817b0e9b30985560fe4c5545ec0d7a | 同 | PASS |
| CANON.md | 4d85003901ba4e86a3b2241e5f98c798 | 同 | PASS |

- 漂移根因面：registry-int-002 席 2026-12-19T16:37 dated append E12 `upload-channel-etimedout`（registry.md5 1d734062→494af4e9·registry-int-002.md:6 判定行实测值互证），晚于 anchors.json 2026-12-19c 重锚（mtime 16:20·CANON 第 7 锚入锚案）——anchors 未随 E12 append 重锚；registry-int-002.md 判定行明示「波主须刷新 anchors」。按 anchors 律 mismatch＝红线停：**下一波 init 闸将在此锚上红线停，派波前须波主 dated 重锚**。本快照如实继承此漂移（快照＝活家址现势，不代修）。
- 与 v2 席判例同形但**非同一漂移**：v2 漂移＝E10/E11 append vs 旧锚 d73f9a56（已由 2026-12-19 案重锚闭合）；本漂移＝E12 append vs 1d734062（2026-12-19c 重锚之后的**新**漂移·同款处置）。

## 三、任务③README-HANDOFF.md 重写 v4（changelog 全录）

- 标题与修订块：**v3 2026-12-19 → v4 2026-12-19·正典化**。正典律三句入块（逐句＝CANON.md:3 原文语序＋contract.json:52 canonical_law 互证）：①推送走 §一（CANON §一八步 P1-P8）；②修复走 §二（CANON §二七步 R1-R7）；③修法必引处方（prescriptions.md `RX-<号>`＋判例链段＋禁手清单遵守申明·R4·库无此病先立处方再修·偏离＝违规 偏航/假绿·正典修订只走 dated 修正案＋anchors 重算）。裁决序（CANON.md:4）随块。
- 正典化入包清单：CANON.md（第 7 锚 4d850039…）＋prescriptions.md（RX-01..RX-10 十条全链＋4 候补类·炉验 01/02/03/07＋移除即复红 05/10＋PROVISIONAL 04/06/08/09）＋INTEG-002 回流数据随快照带入（ledger 12→26 行＝行 13-26 十四回流行 prov 全带 integrated_at 一律 2026-12-19T16:23:53+08:00；candidates 7→10 件＝cand-prsi-401/cand-prsi-draft/cand-res87-301·v2 §六-c res87 缺口闭合；E1-E11→E1-E12；wf-setci-rsi-integ-002.dwf.ts＋wf-setci-rsi-canon-001.dwf.ts 入包）。
- **v3 线如实登记（fail-loud·本席新发现）**：INTEG-002 波令（findings/WAVE-ORDER-INTEG-002.md:4）使命⑥＝外发包 v3（remint-外发包v3 席·wf-setci-rsi-integ-002.dwf.ts:98-104 定义）——开工实勘（16:4x 时点）：findings/ 无 remint-002.md、包内 README/MANIFEST/QUICKSTART 均仍 v2（mtime 05:22-05:23）＝**v3 包件未落盘**。本 v4 快照自活家址现势重灌已带入 INTEG-002 各数据席全部落盘成果，v3 使命的包面由本 v4 一并兑现；版本号如实越序 v3 直上 v4（README 修订块明书·不虚记 v3 存在）。
- 历史链保留：v2 修订块（v1→v2·12 行全文）逐字保留标〔v2 原块·历史链保留〕；四家分家 provenance 表逐字保留＋v4 注记行（res87 缺口已闭合）＋INTEG-002 九家回流 provenance 指行（ledger-int-002.md＋data/integ-inventory-002.json）。
- 包清单更新：172 件／E1-E12／26 行／10 候选／CANON＋prescriptions 两新面行／integ-002＋canon-001 两新模板行／USAGE §5 七锚注记。
- 三条使用路径 v4 校订：路径 1 增「新红炉＝走 CANON §二 R1-R7＋修法引 RX-<号>」；路径 2 增「推送走 CANON §一 P1-P8」；路径 3 不变。
- 勿扰线：v2 原 7 条保留＋**v4 新增正典律条**（推送走 §一/修复走 §二/修法必引处方/偏离＝违规）；活家址写权面清单补 rx-librarian（只许新建 prescriptions.md）。
- 铸席声明 v4 刷新：已实证面/未跑面重写——新增「正典 §一/§二 尚无实弹推送/修复实例（正典 v1 首战未开）」如实条。
- v4 使用注意：USAGE.md 保留 v1 文本（本波波令未授权改版）——§5「钉六件」＝现役七锚、§7 v1 数字，以 v4 修订块与 QUICKSTART 为准。

## 四、任务④QUICKSTART 状态头正典行

- 标题下插入**【v4 正典行·CANON-001 2026-12-19】**一行（quote 块首）：「修六件（及一切新红修复）＝走修复正典 R1-R7（CANON.md §二·R4 修法必引处方）＋处方库 born-clean RECAST 引用（prescriptions.md `RX-01`·判例病人 cwb_rs_weighted 8af5c2f→run#81 炉证 0/0）；修讫推送走 CANON §一 P1-P8。偏离正典＝违规（偏航/假绿）。」
- v2 状态头与其余全文（六件已修讫实读＋【v1 档案】处方）**未动**——本波波令只令加正典行，历史链保留。

## 五、任务⑤MANIFEST.md 重算（全量 md5）

- python -I 全包 os.walk 重算：**175 件逐件 md5 表**（172 rsi-home＋README/QUICKSTART/USAGE 三件；MANIFEST.md 自身不列＝自参照不可行·沿 v1/v2 惯例并头部声明）。头部注记 v2→v4 差量（172 件快照含 CANON/prescriptions 两新面＋INTEG-002 回流数据）＋已知继承漂移（registry 494af4e9 vs 1d734062）。
- 独立抽检 6 件（**md5sum CLI 第二通道**对表 MANIFEST 行）：README-HANDOFF.md `819a470f…`／QUICKSTART-CI推送席.md `09a134ca…`／rsi-home/ledger.jsonl `da3c1a1d…`／rsi-home/CANON.md `4d850039…`／rsi-home/prescriptions.md `3966fce9…`／rsi-home/errors/registry.json `494af4e9…`——**6/6 逐字节等值 PASS**。

## 六、漂移与登记汇总（fail-loud·只登记不修复·各归其主）

- **a（registry 锚漂移·本席验收②实测）**：errors/registry.json `494af4e9f06acc25f916ebeb4881dd0f` ≠ anchors.json 锚面 `1d734062fed979f49beb5420d62783b6`（E12 append 16:37 晚于 2026-12-19c 重锚 16:20）——**波主 dated 重锚**（同 registry-int-002.md:6 之令）。
- **b（v3 包件未落盘）**：INTEG-002 使命⑥外发包 v3 无 remint-002.md、无 v3 包件——本 v4 越序兑现其包面使命；INTEG-002 波内后续席（packer/fcast/oj-integ002·doc-int-002·bank-int-002）落盘面同缺——归 integ-002 波主对账。
- **c（prescriptions.md 未入锚）**：anchors.json amendment 2026-12-19c 载「prescriptions.md pinned post-CANON001 wave by wave owner」——实测 anchors 段现役 7 锚未含 prescriptions.md；第 8 锚入锚归波主 dated 修正案。
- **d（噪声 INTEG-002 刷新未落盘）**：noise.json 仍 05:00（INTEG-001 floor_refresh·6684d20 败炉样本未入册）——doc-int-002 席成果缺位如实登记。
- **e（USAGE.md 未改版）**：v1 文本原样（§5 六锚措辞过时·§7 v1 数字）——README v4 已注记以 v4 修订块为准；改版留波主裁量。
- **f（首动作读数）**：首动作原令语法合法·输出 134（重灌前基线）——与前任 v2 席记录的 SyntaxError 缺陷令（`[r,d,f for …]`）非同一令，本波原令逐字可跑。

## 七、MCP 消费登记（实弹／不适用／CLI-face）

- **实弹（MCP 面）**：`skills_get`（rocqwash-mcp-calling 全文）／`capability_index`（mode=summary·92 器行）／`exp_list`（batch 过滤 0＋症状串 tag 三查 0＋全量 26 条终检 0）／`exp_append`（收尾记账·实返 id=**EXP-20261219-0037**·ledger=rocqwash docs/exp-ledger.jsonl·batch=SETCI-RSI-CANON-001·actor=remint-外发包v4·dedup_tag 无命中正常 append）。
- **【不适用登记】`prm_pack`／`prm_score`／`prm_route`／`prm_ledger`**：本席＝快照/文档修订席，零候选、零判定对象、零准入动作——PRM 五点链无消费对象（contract.json prm_dependency 判定链不适用于文档修订件）；PRM 反馈义务以八字段反馈件履行（findings/prm-feedback/remint-外发包v4.json·八字段形照 bank1.json fields_contract 与前任 remint-外发包v2.json 同构）。理由与替代形如实登记，禁默不作声（rocqwash-mcp-calling §三·②律）。
- **【不适用登记】`tree_audit`**：本席零编译纪律且无 .lean/.v 源树审计对象（快照重灌核由逐文件 md5 等值断言承担·INTEGRITY PASS）。
- **【CLI-face 登记】**：python -I copytree/md5/os.walk＝文件操作与解析（非 rocqwash 词面·零 CPU 律内合法动作）；md5sum CLI＝MANIFEST 抽检独立第二通道（非 rocqwash 词面）。gh api 只读：本席未动用（QUICKSTART 状态头沿用 v2 实读·本波波令未令刷新状态面；在飞炉读数以再读为准——快照制如实）。

## 八、链账

- 本席落盘件：`_setci-rsi-handoff-20261218/README-HANDOFF.md`（v4）／`QUICKSTART-CI推送席.md`（v4 正典行）／`MANIFEST.md`（v4）／`rsi-home/`（172 件重灌）＋`_setci-rsi-20261216/findings/remint-canon.md`（本卷）＋`_setci-rsi-20261216/findings/prm-feedback/remint-外发包v4.json`。
- 经验账：EXP-20261219-0037（batch=SETCI-RSI-CANON-001·actor=remint-外发包v4）。
- 回执：typed {ok, summary 判定行, blockers, prm_feedback={path,count}}＋standards（skillsLoaded/cardsRead/triageNotes）＋report 四字段——经 submit_result 提交。

—— remint-canon.md 落盘 2026-12-19T16:51+08:00·修订席＝remint-外发包v4（SETCI-RSI-CANON-001）——
