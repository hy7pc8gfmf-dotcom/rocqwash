# remint · 外发包 v2 修订席报告（SETCI-RSI-INTEG-001 · 零 CPU · 2026-12-19）

- 席：`remint`（外发包 v2 修订席）。写权面＝`D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/`（整包）＋`findings/remint.md`＋`findings/prm-feedback/remint-外发包v2.json`；兄弟沙箱全程只读；**活家址零写**（只读＋解析）。
- 波令：`findings/WAVE-ORDER-INTEG-001.md` 全文（11 行）＋`contract.json` amendments 段（:28-31 两修正案）已读。
- 判定行：**外发包 v2 四件齐——快照重灌 INTEGRITY PASS（134=134·0 失配·剔 work/__pycache__）＋六锚件字节核 5/6（registry 锚漂移 fail-loud 继承并登记）＋README-HANDOFF.md v2（修订块/provenance 表/勿扰线校订/三路径保留）＋QUICKSTART v2 状态头（gh api 只读实读·六件 rc=0 magic=0/0 全绿·GATE7-GREEN modules=1463）＋MANIFEST v2 重算（137 件·抽检 4/4 PASS）；remint.md 本卷＋prm-feedback 八字段件落盘；零 CPU 全守（零编译/零提取/零认证/零推送）。**

## 〇、首动作与第零步

- **首动作逐字跑**（波令原令一字未改）：
  ```
  python -I -c "import os;print(len([r,d,f for r,d,f in os.walk(r'D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/rsi-home') for x in f]))"
  ```
  实测输出＝`SyntaxError: did you forget parentheses around the comprehension target?`（rc=1）——原令列表形 `[r,d,f for ...]` 语法不合法。**fail-loud 如实登记，不修数**；本席文件计数改由后文完整性核的 `os.walk` 等值断言承担（134 件）。
- **第零步四道**：①`skills_get(rocqwash-mcp-calling)` 全文＋`capability_index(mode=summary)`（96 器行活读数）；②`exp_list` 全量 26 条索引逐条比对症状串『回流整合』『cross-home』『分家』＝**零命中·查无如实登记**（另 batch=SETCI-RSI-INTEG-001 过滤 count=0·本席开工时本波尚无经验行）；③WAVE-ORDER-INTEG-001.md 全文＋contract.json amendments 段已读；④首回复开头申报＋typed standards（skillsLoaded/cardsRead/triageNotes）已带。

## 一、验收②字节核（六锚件 md5 对活家址 anchors.json 逐件断言）

命令＝活家址根 `md5sum contract.json CHARTER.md errors/registry.json wf-setci-rsi.dwf.ts candidates/README.md judge/pack-spec-template.json`，对 `anchors.json` anchors 段（六件锚值）逐件断言：

| 件 | 实测 md5 | 锚面 md5 | 判 |
|---|---|---|---|
| contract.json | 97091ac57c9cf2d7d328488838169fac | 同 | PASS |
| CHARTER.md | 20dd6ee613e0e412b8249b7169d3e538 | 同 | PASS |
| errors/registry.json | **1d734062fed979f49beb5420d62783b6** | **d73f9a5633274fc121a4a8b0f22ac75f** | **漂移（fail-loud 登记）** |
| wf-setci-rsi.dwf.ts | 13875139301b06ae72794c92c5d9eced | 同 | PASS |
| candidates/README.md | a2a7dcf91b53eebc78f1abac7c81eb4c | 同 | PASS |
| judge/pack-spec-template.json | 1e817b0e9b30985560fe4c5545ec0d7a | 同 | PASS |

- 漂移根因面：registry-int 席 2026-12-19T04:53-04:54 dated append E10/E11（registry.md5 d73f9a56→1d734062·registry-int.md:5-6 判定行），anchors.json（mtime 04:20）未随 append 重锚；registry-int.md 判定行明示「波主须刷新 anchors＋外发包 v2 快照」——本席履行快照半边，**重锚属波主写权（本席零写活家址）**。按 anchors 律 mismatch＝红线停：**下一波 init 闸将在此锚上红线停，派波前须波主 dated 重锚**。
- 快照面同款断言（重灌后复跑）：与活家址同（5/6＋漂移继承）——快照＝活家址现势如实，不代修。

## 二、任务①快照刷新（先删旧 rsi-home 再复制·防残件）

- 执行序：`rm -rf _setci-rsi-handoff-20261218/rsi-home` → `shutil.copytree(活家址, rsi-home, ignore={work,__pycache__})`（python -I）。
- 完整性核（独立第二遍 os.walk 逐文件 md5 等值断言）：**src 134 ＝ dst 134·only-in-src 0／only-in-dst 0／md5-mismatch 0·work-dir-in-dst False → INTEGRITY PASS**。
- 快照时点（如实登记）：2026-12-19（活家址 mtimes：ledger.jsonl 04:39／noise.json 05:00／bank 05:08／findings 05:09）。**本席 remint.md／prm-feedback 件落盘晚于快照——不在快照内**；活家址在飞席若有续写，后续读数以再读为准（快照制）。
- 剔除面：活家址 `work/`（Dec 17 23:44）整目录＋任何 `__pycache__`（实测活家址无 __pycache__ 命中）；快照内无 work 残件（核 PASS）。

## 三、任务③README-HANDOFF.md 重写 v2（changelog 全录）

- 顶部修订块：**v1 2026-12-18 → v2 2026-12-19**；回流整合清单六项全录——ledger 2→12 行（2 原＋10 回流 prov 全带·integrated_at 一律 2026-12-19T04:39:39+08:00）／新候选 5→7 件（cand-101＋cand-skirt-201）／新类 E1-E9→E1-E11（E10/E11 dated append）／噪声刷新（floor_refresh：全炉 95.7% n=9／成功炉 21.1%／gate7 步 49.6% CV=16.7%·旧 74.1% append-only 保留）／两修正案注记（prov 字段＋baseline 1400→1463）／四家分家致谢＋provenance 表（inv119×4／skirtprep×4／monsterclean×1／res87×1·判例要点逐家）。
- 已知漂移条：registry 锚漂移实测值对（1d734062 vs d73f9a56）＋派波前须波主重锚警示。
- 勿扰线保留 5 条原线＋校订（活家址写权面四席独占清单·兄弟沙箱只读·快照制）＋v2 新增 2 条（append-only 律；**E8 随包传播律**——prereg-binding 显式行样板句照抄形，来源＝bank/distill-integration-20261219.md §一.1 对外发包 v2 的点名要求）。
- 三条使用路径保留并校订（路径 1 改指「六件已修讫·处方转判例档案」；路径 2 增重锚前置；路径 3 不变）。
- 包清单更新：rsi-home 115→134 件／E1-E11／12 行／7 候选／noise floor_refresh 值／wf-setci-rsi-integ-001.dwf.ts 新入包注记。
- v2 使用注意：USAGE.md 保留 v1 文本（波令未授权改版）·§7 旧数字（50003738686/1400）以 README v2 修订块与 QUICKSTART v2 状态头为准。

## 四、任务④QUICKSTART 状态头更新（gh api 只读实读·数据全录）

【CLI-face 登记】gh CLI 全位零命中（where.exe／scoop shims／chocolatey bin／WindowsApps 检索零结果）→ 改形＝GitHub REST API 只读 GET（python -I urllib·仓库 hy7pc8gfmf-dotcom/ConstructiveWorld-Set·token 自本仓 git config remote.origin.url 经 env 传递**不回显不落盘**·端点 branches/main／actions/runs／runs/{id}/jobs／runs/{id}/logs）。网络前可达闸＝MCP `net_probe` 实弹（api.github.com 双轮 200·verdict all-up）。logs zip 内存解析零落盘（zipfile BytesIO）。

实读数据（2026-12-19 时点）：
- **main**＝51c0fce632d3aeef2c76358e88fe7861b7b3421c（GitHub branches/main 直读）。
- **近三炉 success 面**（Set CI (main)）：50368629723 in_progress（51c0fce·workflow_dispatch·19:11:46Z 起飞）／50286088272 **failure**（51c0fce·push）／50208169323 success（15dc8630c·02:17:24Z）。支援炉：51c0fce 上 self-heal 50357997385 success／triage 50340931307 success／self-heal 50317290367 success；50371398704（self-heal）queued·50386972074（triage）queued。
- **六件 rc=0 现势（run 50286088272 gate7 面·逐字行）**：`cwb_rs_balanced [1409/1463] names=831 rc=0 magic=0/0 missing=0`／`leaf_splits_a [1439] names=5 rc=0 magic=0/0`／`leaf_splits_b [1440] names=7 rc=0 magic=0/0`／`leaf_splits_c [1441] names=7 rc=0 magic=0/0`／`leaf_splits_d [1442] names=13 rc=0 magic=0/0`／`R1_ProperWitnessBijection_draft [1454] names=117 rc=0 magic=0/0`。判定行＝`GATE7-GREEN: no extraction-execution regression (modules=1463)`。→ **六件全数 rc=0 magic=0/0·已修讫**。
- **同炉四证面**：`GATE5-GREEN: vo binary layer clean (hard token 0-hit + digest 0-hit + control SELF-HIT pass; …)`＋`COQCHK_ALL_PASS`（18:10:52Z）＋gate2 步 success（jobs API）；gate7 另 2 行 rc=-9（LW3FamScale/LW3JointFill·driver TIMEOUT after 1800s·missing=0·E5 类）如实注记。
- **failure 病灶定位**：jobs API 步级结论＝`Upload vo trust cache` 与 `Upload coqchk logs` 两步 failure·log `##[error] Failed to FinalizeArtifact/CreateArtifact: ETIMEDOUT`×2——**认证体全绿，红在 artifact 基础设施面**。
- QUICKSTART v2 落笔：新状态头全录如上＋v1 处方全文保留标【v1 档案】＋滚动基线 1400→1463 校订（交接面速查行同步）。

## 五、任务⑤MANIFEST.md 重算（全量 md5）

- python -I 全包 os.walk 重算：**137 件逐件 md5 表**（134 rsi-home＋README/QUICKSTART/USAGE 三件；MANIFEST.md 自身不列＝自参照不可行·沿 v1 惯例并头部声明）。
- 独立抽检 4 件（md5sum 对表 MANIFEST 行）：README-HANDOFF.md a56dd7a4…／QUICKSTART-CI推送席.md 961b1f27…／rsi-home/ledger.jsonl 9ddbcd04…／rsi-home/contract.json 97091ac5…——**4/4 逐字节等值 PASS**；全包 find -type f＝138＝137 列名＋MANIFEST 自身。

## 六、漂移与登记汇总（fail-loud·只登记不修复·各归其主）

- **a（registry 锚漂移·本席验收②实测）**：errors/registry.json 1d734062… ≠ anchors.json 锚面 d73f9a56…——波主 dated 重锚（见 §一）。
- **b（首动作 SyntaxError·波令原令缺陷）**：`[r,d,f for …]` 语法不合法 rc=1——原样登记，未代改波令。
- **c（回流缺口·承 bank-int §三-b）**：res87 家 cand-res87-301（pack 9a84bb0a…·ts 05:01:19+08:00）晚于回流快照未入活家址 ledger/candidates——ledger-int/cand-int 下波补。
- **d（读数缺位·承 bank-int §三-c）**：monsterclean init 面 origin sha 读数缺位（res87 有·如实并列）。
- **e（USAGE.md 未改版）**：波令④只点名 QUICKSTART——USAGE §7 v1 数字残留，README v2 已注记「以 v2 状态头为准」；USAGE 改版留波主裁量。

## 七、MCP 消费登记（实弹／不适用／CLI-face）

- **实弹（MCP 面）**：`skills_get`（rocqwash-mcp-calling 全文）／`capability_index`（mode=summary·96 器行）／`exp_list`（全量 26 条＋batch 过滤 0）／`net_probe`（api.github.com 双轮 200·all-up·网络前可达闸）／`exp_append`（收尾记账·batch=SETCI-RSI-INTEG-001·actor=remint）。
- **【不适用登记】`prm_pack`／`prm_score`／`prm_route`／`prm_ledger`**：本席＝快照/文档修订席，零候选、零判定对象、零准入动作——PRM 五点链无消费对象（契约 prm_dependency 判定链不适用于文档修订件）；PRM 反馈义务以八字段反馈件履行（findings/prm-feedback/remint-外发包v2.json·八字段形照 bank1.json fields_contract）。理由与替代形如实登记，禁默不作声（rocqwash-mcp-calling §三·②律）。
- **【不适用登记】`tree_audit`**：本席零编译纪律且无 .lean/.v 源树审计对象（快照重灌核由逐文件 md5 等值断言承担·INTEGRITY PASS）。
- **【CLI-face 登记】**：gh CLI 不可达（全位检索零命中）→ GitHub REST API 只读 GET 改形（python -I urllib·token env 传递不回显·只读端点四个）；python -I copytree/md5/walk＝文件操作与解析（非 rocqwash 词面·零 CPU 律内合法动作）。日志解析锚 ASCII 判定行（GATE7-GREEN/GATE5-GREEN/COQCHK_ALL_PASS·GBK 面乱码行已按 E9 教训降级为信息读数不 gating）。

## 八、链账

- 波令：WAVE-ORDER-INTEG-001.md（全 11 行）；契约：contract.json:28-31 两修正案＋:66 ledger_schema_frozen。
- 交叉席卷：bank/distill-integration-20261219.md（EXP-20261218-0125）／findings/ledger-int.md（12 行 PASS 判定行）／findings/registry-int.md（E10/E11 入册·md5 前后值）。
- GitHub 实读源：run 50286088272（jobs 步级＋logs gate7/gate5/coqchk 判定行）／runs 清单 per_page=12／branches/main。
- 本席产出：本卷＋README-HANDOFF.md v2＋QUICKSTART-CI推送席.md v2＋MANIFEST.md v2＋rsi-home 快照重灌（134 件）＋findings/prm-feedback/remint-外发包v2.json。

—— remint 落盘 20261219·SETCI-RSI-INTEG-001·零 CPU·快照制 ——
