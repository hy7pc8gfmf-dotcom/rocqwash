# _oj-canon001.md · CANON001 正典化判定卷（SETCI-RSI-CANON-001 · oj1-canon001 · CP④⑤ · 零 CPU · 2026-12-19）

> **席**：oj1-canon001（判定席）。工单＝WAVE-ORDER-CANON-001（findings/WAVE-ORDER-CANON-001.md 全文已读）。正典对象＝CANON.md v1（全文 42 行已读·md5 4d85003901ba4e86a3b2241e5f98c798 与 anchors.json:34 钉值一致）。
> **纪律**：零 CPU 律全程遵守——零编译/零提取/零认证；动作＝读文件/解析（python 只读解析走【CLI-face 登记】§五）＋MCP 实弹面（§六）。本席新建盘面件仅四处（ask 指定产出面）：data/score-rows-canon001.json·data/ledger-round-canon001.json·findings/prm-feedback/oj1-canon001.json·本卷；未改任何既有文件。

## 〇 · 判定行

**判定：label＝TRUE（正典化成立）·盲判 MATCH 无假绿（agreement 1.0·false_green 0·zero_tolerance_ok true）·PRM 链 admitted（--state 复读 admission_state=admitted）·route＝spot-check。三验收面全过：处方库 10 条全带判例三段链（10≥6）＋对抗审 findings 在盘（31 条全锚）＋包 v4 三件齐（README v4／快照含 CANON／MANIFEST 重算 175＝172＋3）。同时两道 fail-loud 红发现如实入账（§四 GAP-1/GAP-2）＝波主义务，不属本判三验收面、不否定 label。**

---

## 一 · 时戳核（E8 律·RX-05 裁定序）

E8 律文（errors/registry.json:63-67·law clarified 2026-12-17）：**prereg 先于判官 label 裁定，不以机器面 mtime 为准**。本席按裁定序形核验（禁 mtime 对表形——那是 E8 病灶本身）：

- prereg judged_at＝`2026-12-19T09:04:28Z`（findings/prereg-canon001.json:17，席自取）；
- 本席 label 裁定时刻＝`2026-12-19T09:07:10Z`（本席实测 NOW_UTC，label 机械裁定§二执行时）；
- **序成立：judged_at ＜ label 裁定**（差 2 分 42 秒）→ 绑定裁定序合法（E8 律合规形）。
- 盲性核：prereg `ground_truth: null`（prereg-canon001.json:18）→ 判官铸 prereg 时盲性在。
- 链核：prereg `pack_md5 a98c0236bbe36aa25b157b3e4f46f301`＝本席重测 data/pack-canon001.json 实际 md5（逐字节同）→ prereg↔包↔判官三面同件。
- 佐证面（仅记录·非绑定形）：pack 铸于 08:50Z 前（MANIFEST.md mtime 16:50+0800）＜prereg 09:04:28Z＜本席裁定——时序三段自洽。

**E8 核＝过。**

## 二 · label 机械裁定（三验收面·逐面机械证据）

claim（WAVE-ORDER-CANON-001.md:6 验收行＋prereg claim 同文）：**处方库≥6 条全带判例三段链＋对抗审 findings 在盘＋包 v4 三件齐**。本席独立实勘（不信转录·全量集合读数〔exp 卡 ENG-acceptance-readings-full-set〕·指纹引用前实测〔exp 卡 ENG-verify-fingerprint-before-citing-canonical〕）：

### 面 1 · 处方库≥6 条全带判例三段链 → **TRUE**

- 机械解析（python 只读·§五【CLI-face 登记】）prescriptions.md：`RX_COUNT 10`；**10/10 全部含 `### 病灶态`＋`### 处方态`＋`### 验证态`**（10≥6·全带成立）。逐条读数：RX-01..RX-10 三段全 True（解析输出逐行在案·本席§五脚注）。
- 波令点名的六必收面（WAVE-ORDER-CANON-001.md:6 括号列·以实勘为准）逐一在库且带链：weighted RECAST＝RX-01（prescriptions.md:31-65）·gate5 control-vo＝RX-02（:69-103）·env 注入＝RX-03（:107-137）·超时 S14＝RX-04（:141-176）·prereg binding＝RX-05（:180-215）·侧车三查＝RX-06（:219-251）。另 RX-07 亡径探测／RX-08 dep-precheck／RX-09 头形 lint／RX-10 rendition-pin。
- 状态面合规：4 条 PROVISIONAL（RX-04/06/08/09）按 CANON.md:34 准入律如实标注·库头明文禁推送面使用（prescriptions.md:4）；6 条炉验／移除即复红形带验证态炉锚。
- 内容附注（不属本 claim·入 GAP-3）：RX-01 无独立 `### 禁手清单` 标题，禁手五红线以处方态第 5 条承载（prescriptions.md:49-50）；9/10 条有独立标题头。

### 面 2 · 对抗审 findings 在盘 → **TRUE**

- findings/canon-critique.md 在盘（22,922 B·mtime 2026-12-19 16:39）：判定行 ：8——「CANON v1 骨架成立…31 处对抗审发现——可绕 6 · 歧义 9 · 冲突 9 · 缺失 7，全带 file:line/条款锚」。本席读其 §〇判定行＋§一实勘基座＋§二可绕面 BYP-1..6 全文。
- 独立指纹实测（critique 自报 vs 本席读数互证）：critique:14 报 CANON.md＝4d850039…与 anchors 钉值一致——与 anchors.json:34 及本席§五重测三方一致。

### 面 3 · 包 v4 三件齐 → **TRUE**

- **README v4**：D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/README-HANDOFF.md 标题行 `外发包 v4`（:1）＋修订块 `## 修订块（v3 2026-12-19 → v4 2026-12-19·正典化）`（:3 起·正典律三句入块·v3 线 fail-loud 登记）＋包清单 v4 现势。
- **快照含 CANON**：PKG/rsi-home/CANON.md 实测 md5＝`4d85003901ba4e86a3b2241e5f98c798`＝活家 CANON.md 同值（逐字节同）；rsi-home/prescriptions.md 实测 `3966fce938f7624b58e6ece65e16c4eb`＝活家同值。两正典面均入快照（remint 令「必含新面」达成）。
- **MANIFEST 重算**：MANIFEST.md:3 申报 175 files＝rsi-home 快照 172（本席 os.walk 实测 172·同值）＋README-HANDOFF＋QUICKSTART＋USAGE；MANIFEST 自身不列（v1 惯例·:3 明书）。表行 177＝2 表头行＋175 件行，自洽。
- **QUICKSTART 正典行**（波令件④·旁证）：QUICKSTART-CI推送席.md:3 `【v4 正典行·CANON-001 2026-12-19】修六件＝走修复正典 R1-R7…修讫推送走 CANON §一 P1-P8`。

**三面全 TRUE → label＝true。**

## 三 · PRM 收口链（五点链·四点本席实弹＋包为 pack1 产）

1. **rows 自铸**（RX-05 处方态「rows 文件由判定席自铸」·bank/distill-obs002.md:38）：data/score-rows-canon001.json 单行——verdict=MATCH／grade=G2／confidence=HIGH（取盲判 prereg-canon001.json:10-12 三值原样）＋label=true（§二本席机械裁定）＋route=seat-path（来源面标记）。
2. **prm_score**（MCP 实弹·rc 0）：`agreement 1.0 · false_green 0 · false_cut 0 · refusal_rate 0.0 · zero_tolerance_ok true`；per_label true 面 1/1 agree；per_route seat-path 1/1。产出回写 data/score-canon001.json（字节同 stdout）。**无假绿。**
3. **prm_route**（MCP 实弹·rc 0·batch 形＋信封 chain_id=SETCI-RSI-CANON-001·step_no=1·pack_md5/pack_ref 回填 prereg 绑定值）：`MATCH×G2×HIGH → route=spot-check`（basis: partial achievement or in-scope carried）＝prereg 预测路由同值（prereg-canon001.json:13）。产出 data/route-canon001.json。
4. **prm_ledger --append**（MCP 实弹·rc 0）：round=SETCI-RSI-CANON-001-oj1-canon001-cp4cp5·domain=SETCI-RSI-CANON-001·pilot_n=1·verdict=**admitted**·actor=oj1-canon001·batch=SETCI-RSI-CANON-001；appended id=`PRM-SETCI-RSI-CANON-001-SETCI-RSI-CANON--df673175`（ledger=D:\ComplexAnalysis\rocqwash\docs\prm-calibration-ledger.jsonl）。轮记录盘面副本＝data/ledger-round-canon001.json。
   - 首调教训（如实登记）：append 参数经 MCP 面取**路径**非内联 JSON（首调 typed rc=9 "round record not found"·未写任何行·fail-loud 生效；改写盘面件重调即成）。
5. **--state 复读自证**（MCP 实弹·rc 0）：`{"admission_state":"admitted","domain":"SETCI-RSI-CANON-001","last_round":"SETCI-RSI-CANON-001-oj1-canon001-cp4cp5"}`——与 append 回读同轮同判，链闭合。

**admitted 判据如实**：分数全绿（agreement 1.0·零容忍面 false_green=0）＋路由 spot-check 非升格面＋E8 序核过＋包 md5 重测同——判 admitted；两道锚红发现（§四）如实入 metrics（anchors_recheck_bad=1）随行上账，不藏不改。判例先例＝oj1-integ001（同形 anchors_recheck_bad=1·admitted·data/ledger-round-integ001.json:23）。

## 四 · GAP-[CANON001]-[n] 终审＋anchors 提醒核

| GAP | 内容 | 锚 | 义务方 |
|---|---|---|---|
| **GAP-[CANON001]-1** | **anchors 锚钉漂移**：errors/registry.json 活盘 md5＝`494af4e9f06acc25f916ebeb4881dd0f`≠anchors.json:30 钉值 `1d734062fed979f49beb5420d62783b6`。成因＝E12 dated append（registry.json mtime 16:37:13+0800·E12 在文实测）后于末次锚修正案 2026-12-19c（anchors.json mtime 16:20:46+0800）——E12 落岸未随锚 refresh。本席独立重测实红；remint 已先期 fail-loud 申报（PKG/MANIFEST.md:3「wave-owner dated re-anchor required」）。同族先例＝2026-12-19 E10/E11 refresh 修正案（anchors.json:19-21） | anchors.json:30/:23-25·PKG/MANIFEST.md:3·errors/registry.json:94-100 | **波主**（dated 修正案 refresh E12 后钉值） |
| **GAP-[CANON001]-2** | **prescriptions.md 尚未入锚**（本席机械核：`'prescriptions.md' in anchors → False`）。anchors.json:24 修正案 2026-12-19c 自书「prescriptions.md pinned post-CANON001 wave by wave owner」＝**波主 post-wave 义务**。critique 独立同判（canon-critique.md:14 CONF-9/MISS-4）。**＝本席 typed blockers 必报项** | anchors.json:24/:27-35·canon-critique.md:14 | **波主**（post-wave 钉 3966fce938f7624b58e6ece65e16c4eb） |
| **GAP-[CANON001]-3** | RX-01 无独立 `### 禁手清单` 标题头（禁手五红线在处方态第 5 条＋偏航形态禁手·prescriptions.md:49-50）；9/10 有标题。格式齐整性项，不触本判 claim（判例三段链 10/10 在） | prescriptions.md:43-50 | rx-librarian/波主（下版 dated 修订可齐） |
| **GAP-[CANON001]-4** | USAGE.md 仍 v1 文本：§5「钉六件」vs 现役七锚（README v4 修订块已 fail-loud 申报使用注意；本波波令未授权改 USAGE） | PKG/README-HANDOFF.md 修订块「v4 使用注意」 | 下版包修订席 |

## 五 · 【CLI-face 登记】（python 只读解析·零 CPU 律内「读文件/解析」面）

本席共跑 4 次 `python -I -c`（全部只读·零写）：
1. **机械裁定总查**：RX 链完整性（re 切块逐条验三段标题）＋anchors 七钉重测（md5 对表·输出 `ANCHORS_N 7 BAD ['errors/registry.json']`·`RX_IN_ANCHORS False`）＋快照 CANON/prescriptions md5 对活家＋MANIFEST 计数（declared ['175','172'] vs walk 172）＋README v4 行抽取＋prereg judged_at 对 NOW（`PREREG_PRECEDES_LABEL_RULING True`）＋pack md5 重测。
2. **registry 时序核**：stat 三件 mtime（registry 16:37:13 / anchors 16:20:46 / contract 16:20:30）＋registry 活 md5（494af4e9…）＋E12 在文核（True）。
3. 读盘辅助（ls/stat/cat 面）。

## 六 · MCP 消费登记（rocqwash-mcp-calling §三律）

**实弹面**（全会话走 `mcp__rocqwash__*`·DeferredToolCall）：
- `skills_get(rocqwash-mcp-calling)` 全文＋`capability_index(mode=summary)`（第零步①·两调知全貌）。
- `exp_list(batch=SETCI-RSI)` → count=0（查无·如实登记）；`exp_list()`（全量 26 条索引）→ 命中症状卡 2 张 exp_get：ENG-verify-fingerprint-before-citing-canonical（引用单源正本前实测指纹·本席锚核执行律）＋ENG-acceptance-readings-full-set（验收读数取全量集合·本席 10/10 全量核执行律）。
- `prm_score`（rows→score·rc 0）·`prm_route`（batch＋信封·rc 0）·`prm_ledger --append`（rc 0·appended=1）·`prm_ledger --state`（rc 0·admitted 自证）。

**【不适用登记】**：
- `prm_pack`：不适用——包由 pack1-canon001 铸（pack-canon001.json 在盘·md5 本席重测同 prereg 绑定值）；判定席职责＝消费包非铸包。
- `tree_audit`：不适用（波令 RULES 明令登记）——本席无 .lean/.v 树审计对象。
- 其余面（net_probe 等）：本席零网络需求·未调。

## 七 · typed 回执要点

- ok=true·admitted=true·ledgerState=`admitted（last_round=SETCI-RSI-CANON-001-oj1-canon001-cp4cp5）`。
- blockers：GAP-[CANON001]-2（prescriptions.md 未入锚·波主 post-wave 必报项）＋GAP-[CANON001]-1（registry 锚钉漂移待波主 dated re-anchor）。
- prm_feedback：findings/prm-feedback/oj1-canon001.json（八字段 rows 形·count=1）。
- exp_append：batch=SETCI-RSI-CANON-001（本卷 §三链教训＋§五机械裁定法一行）。

—— 判定卷落盘 2026-12-19 · oj1-canon001 · 零 CPU · 单源只读 ——
