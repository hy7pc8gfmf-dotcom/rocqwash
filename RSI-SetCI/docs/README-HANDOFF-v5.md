# README-HANDOFF · SETCI-RSI 外发包 v6（2026-12-20·接管席刷·E14/RX-14 入册＋红炉验尸＋三波 yml 落岸全量）

> **版本链**：v1（2026-12-18 首铸）→ v2（INTEG001 四家回流）→ v3/v4（INTEG002 九家指纹回流＋CANON001 正典入包）→ v5（CANON v1.1＋prescriptions dated 修正）→ **v6（现势＝E13/E14 双入册＋RX-11/12/13/14 四新处方＋26 行账＋MACOFF/FIXUPLOAD/SEEDX/QUEUE-001 四波卷全量＋红炉验尸卷；交接正本=`D:/ComplexAnalysis/attn/跨线资产/分析与工单/交接-SETCI-RSI系统与SetCI修复链-20261220.md`）**

## 修订块（v5 2026-12-19b → v6 2026-12-20·接管席）

> 修订席＝接管席（sess fork 自 sess_025ff5b9 主会话·交接正本 §四⑤ 义务·零编译零推送；唯一动作＝文件镜像/解析/md5）。**本块要点**：
> 1. **rsi-home 快照全量重打**（live home 现字节·排除 work/ 沙箱）——新增 FIXUPLOAD/MACOFF/SEEDX/QUEUE-001 四波脚本与全波卷（findings/data 面）。
> 2. **errors/registry.json E1→E14**：E13（artifact-create-endpoint-window·2026-12-20 入册）＋**E14（dispatch-input opt-out 门形族·2026-12-20 接管席 dated append）**。
> 3. **prescriptions.md RX-01→RX-14**：RX-11（net-heal）＋RX-12（yml 上传步 ARTIFACT env 旋钮）＋RX-13（--baseline-out 传参接线）＋**RX-14（workflow_dispatch input 门形 opt-in 律·E14 同案）**——RX-11/12/13 PROVISIONAL 待 R7 验证炉（=tip 炉 50559883057 四证）；RX-14 per-lane 活体实证（mac 面 skipped）待全炉 success 终态升级。
> 4. **红炉验尸卷**：`rsi-home/findings/autopsy-red-50555029818-20261220.md`（基建红·E13 窗复发·同 sha rerun attempt2 判例）。
> 5. **anchors**：v12 锚法＋2026-12-20c 修正案（E14/RX-14 演化面重钉·K4 全 True）。
> 6. **Set main 现势**：0acb5b9（62d29f8 上传硬化＋baseline-out 接线 → 48af0a8 mac 门 opt-in → 0acb5b9 提取面种子/回灌/gitignore）；tip 炉 50559883057 烧中。
> 7. **升版后候办**（接管正本 §四③⑥）：tip 炉终态→四证→Rx-C 晋升波（baseline.next→`scripts/gates/gate7_extract_baseline.json`＋契约 pin 重钉）；QUEUE 25 推送波候审计签发。

---


> **版本链**：v1（2026-12-18 首铸）→ v2（INTEG001 四家回流）→ v3/v4（INTEG002 九家指纹回流＋CANON001 正典入包）→ v5（CANON v1.1＋prescriptions dated 更正＋26 行实战账＋E12 入册）**。本包快照与活家址八锚件字节一致（MANIFEST 可抽验）。

## 修订块（v4 2026-12-19 → v5 2026-12-19b·INTEG-002 补落·波令名 v3）

> 修订席＝remint-外发包v3（波 SETCI-RSI-INTEG-002·零 CPU：全席禁编译/提取/认证，唯一动作＝读文件/解析/curl 匿名 API 只读＋本包写）。**版本链判定（fail-loud）**：本波波令（铸于 16:02·v4 落盘前）令「README 重写 v3」；实勘包内 README 已 **v4**（CANON-001 波 16:49 落盘·正典化入包·其块明记「v3 包件未落盘·版本越序直上 v4」）——v3 直改即毁 v4 正典块＝违零毁纪律 → **依 v4 越序判例续编 v5**：v3 不虚记、v4 全文逐字保留、本块只加不改。波令实质使命（INTEG-002 回流入包面）全数兑付如下。
>
> **①指纹去重回流对账表**（ledger-int-002 独立复算×survey-integ-002 普查＝双源同数）：原始 N=**92**（九家：inv119 6／monsterclean 3／res87 4／skirtland 17／skirtland-rsi 13／skirtprep 7／uplpatch 13／push-rsi 15／uploadfix 14）→ 闸一（活家址 12 行·九字段规范化 fp9 一查）**−78**（恰聚 12 簇＝活家址 12 行逐行被整窝拷贝·L1/L2 各 9 窝携带·L3-12 各 6 窝·簇内 ts 单一值＝真拷贝零漂移）→ 14 → 闸二（批内跨家互查）**−0**（零互抄·cross_home_count 全=1）→ **M=14 → 回流 M'=14**：ledger **12→26 行**（行 13-26·9 字段 schema 全守·prov={source_home, integrated_at=2026-12-19T16:23:53+08:00} 全带·append-only 字节前缀 6537B 保全 PASS）。**skirtland-rsi 汇总窝实证**（13 行=12 拷贝＋1 自有）＝「跨家互抄」甄别为 handoff 谱系携带非互抄（bank-int-002）。
>
> **②九家 provenance 表**（回流行 → source_home 首见窝）：
>
> | 分家窝（快照制只读） | 原始行 | 回流 | 新账行号 |
> |---|---|---|---|
> | _m2s317-res87-data-20261219 | 4 | 1 | 13（res87-data-report·INTEG-001 漂移 b 闭合） |
> | _m2s317-skirtland-20261219 | 17 | 5 | 14-18（init–init5） |
> | _m2s317-skirtland-rsi-20261219 | 13 | 1 | 19（汇总窝自有行） |
> | _m2s317-skirtprep-20261218 | 7 | 1 | 20（skirtfix2-init） |
> | _m2s317-uplpatch-20261219 | 13 | 1 | 21 |
> | _setci-push-rsi-20261219 | 15 | 3 | 22-24（init/doctor/oj·行 24 自报 prm admitted PRM-SETCI-PUSH-RSI-20261219-…-7653addc·survey 席独立复核成立） |
> | _setci-uploadfix-20261219 | 14 | 2 | 25-26（init/doctor） |
> | _m2s317-inv119-prep-20261218 | 6 | 0 | —（全为活家址拷贝） |
> | _m2s317-monsterclean-20261219 | 3 | 0 | —（同上） |
> | **合计** | **92** | **14** | 行 13-26 ✓ |
>
> **③刷新清单**：
> - **新候选 7→10 件**：cand-prsi-401（finalized·42b8af05…）／cand-prsi-draft（前身存档·be9ce9ea…）／cand-res87-301（report·0767f170…）逐字节落盘（落盘 md5＝源 md5＝inventory 钉值三重一致）；56 份跨窝同名同 md5 拷贝全剔；inv119 cand-101 陈旧变体（eafa25c1≠活面 2f6c8f4c）不回流。**source 家址键缺位＝GAP-[INTEG001]-[2] 由 1 件扩为 4 件待波主二选一**（三源件顶层既有步溯源 `source` 键·禁覆写禁自造键名·家址溯源由 cand-int-002 §二映射＋ledger prov 面承载）。
> - **新类 E1-E11→E1-E12**：E12 `upload-channel-etimedout`（registry-int-002 审判入册·两病案 #84/#85＋channel-probe doctor 签名·registry 1d734062→494af4e9）；prereg-fcast-prsi（非 E 类·CP2 PRM 预注册留置）＋push-rsi E8/E2-pin 两 RED 观察（既有类留置）＝无 E13+。
> - **噪声刷新（INTEG-002 使命④已落——v4 块「doc-int-002 findings 未落盘」句就此兑现）**：noise.json ef0b34e3→**acc1dac5**（46047B·14 键·integ2_wave_20261219 块）：全炉墙钟 **93.5%**（n=10·#85 328.1min 新员）／成功炉 **21.1%**（n=4 不变）／gate7 步 **50.1% CV=16.2%**（n=9·#85 6469s）；6684d20 两败＝启动即死幽灵炉（jobs 空面零步骤·按全烧判据不入池）＋一绿系维护族快过亦不入池；新鲜度三读 2.50/0.28/0.0d 均 <7d fresh（stale-after 2026-12-26）。
> - **蒸馏②入包**：`bank/distill-integration-20261219b.md`（三条新面：skirtland 双窝汇总窝形态／push-rsi＋uploadfix 推送轮 RSI 用法〔轮 admitted≠炉绿·挂 GAP-[PUSHRSI]-7〕／6684d20 幽灵炉教训〔startup-death 签名＋PyYAML dup-path 本地解析盲区＋判读修正〕）。
> - **canon 面随快照入现势**：CANON.md **v1.1**（4d850039→164d48ef·对抗审 31 条勘·§五 v1.2 待修队列 CONF-1/MISS-1-3）／prescriptions.md corrected 重写（3966fce9→e8c4bf69·bash backtick 伤修）／anchors.json **8 锚**（536bf9fa→891bc480·修正案 2026-12-19d/e/f）。
>
> **④快照字节（本席实测·2026-12-19 17:16 时点）**：rsi-home 现 **191 件**（v4 172 件：+19 新件〔canon001 data 面×6＋findings×4＋prm-feedback×6＋bank 蒸馏件×1＋…逐件清单见 findings/remint-002.md〕/0 删/4 改件）——先删旧 rsi-home 再 copytree 活家址整目录（剔 work/__pycache__·防残件），**逐文件 md5 等值核 PASS（0 失配/0 残件/0 缺失）**。**锚件断言＝8 锚 8/8 全 PASS**（anchors.json 三连修正案：2026-12-19d registry 494af4e9 入锚／e CANON v1.1 重钉／f prescriptions.md 第 8 锚入锚＋现势重照）——**v4 块所记「registry 锚漂移待重锚」「prescriptions 未入锚」两项波主动作项均已兑现闭合**（v4 块文字保留为历史登记）。本波波令「六锚件」框面系 v4 前旧数——现势 8 锚以活读数为准（活家址在飞·本席两次读 anchors.json 间隔内即见 7 锚→8 锚变化·如实登记）。
>
> **⑤QUICKSTART 状态头已更新（v5·curl 匿名 API 只读实读·gh 本机缺席＝CLI-face 判例同 doc-int-002）**：6684d20 桥面＝**两败一绿**核实（50459831085 set-ci-core #1＋50459831960 set-ci-main #89 两败＝启动即死幽灵炉·jobs 空面零步骤·归因转引 skirtland-rsi findings/rsi-report-push.md:15-26＝workflow_dispatch POST 422 `'path' is already defined`·PyYAML 静默合并本地全盲；50459945154 self-heal #256 一绿＝维护族）；d9c39f1 绿面核实且现读更宽（#88 真烧炉 success＋维护族三绿）；**主树已前移**＝4e6900c 成对瞬死（新 startup-death 形·观侧登记）→ e7e6c9a 修后炉 #91 已完结 **failure＝step8 Build Live tree＋step17 gate2 双红（真启动真烧 21.6min＝内容面红·归因判权归盯守席/波主·新红走 CANON §二）**→ 25f6d8c #92 cancelled → 现头 **cd47eac #93 in_progress**（skip_mac 默认 true）。在飞右删失·以再读为准。
>
> **v5 使用注意**：USAGE.md 仍 v1 文本（本波波令未授权改版）——以本修订块与 QUICKSTART v5 状态头为准；包清单与 MANIFEST 均按 v5 现势重算。

## 修订块（v3 2026-12-19 → v4 2026-12-19·正典化）

> 修订席＝remint-外发包v4（波 SETCI-RSI-CANON-001·零 CPU：全席禁编译/提取/认证，唯一动作＝读文件/解析/gh api 只读＋本包写）。本次修订＝**正典化入包**（CANON.md＋prescriptions.md 两新面）＋INTEG-002 回流数据随快照带入（v3 包件未落盘·本席一并兑现·见下）。
>
> **正典律三句**（CANON.md:3·contract.json:52 canonical_law·contract 2026-12-19b 修正案·用户令 20261219 规范化）：
> 1. **推送走 §一**——一切 Set CI 推送走 CANON §一八步（P1 对齐先行→P8 进展申报·固定序·缺步即未推送）。
> 2. **修复走 §二**——一切爆红修复走 CANON §二七步（R1 首红定谳→R7 收口·固定序）。
> 3. **修法必引处方**——修法必须引用 prescriptions.md 现有处方（引用格式＝`RX-<号>`＋所据判例链段＋禁手清单遵守申明·CANON §二 R4）；库无此病→先成新处方（dated 入库）再修。**偏离正典＝违规**（审计席判 偏航/假绿）；正典自身修订只走 dated 修正案＋anchors 重算。
> 裁决序（CANON.md:4）：红线律白皮书 ＞ contract.json ＞ CANON ＞ 单波 WAVE-ORDER ＞ 席位 ask。
>
> **正典化入包清单**：
> - **CANON.md**（v1·2026-12-19 波主铸）＝推送八步（§一 P1-P8）＋修复七步（§二 R1-R7）＋处方库律（§三）＋偏离处置（§四）；anchors 第 7 锚（`4d85003901ba4e86a3b2241e5f98c798`·amendment 2026-12-19c）。
> - **prescriptions.md**（v1·rx-librarian 铸·2026-12-19）＝RX-01..RX-10 十条全链处方（判例三段链〔病灶态→处方态→验证态〕＋适用签名＋禁手清单＋出处锚）＋4 候补类（E3/E4/E7/E9）；验证态分布＝炉验 RX-01/02/03/07＋移除即复红 RX-05/10＋`PROVISIONAL` RX-04/06/08/09（未验证处方禁直接推送面使用）。born-clean 型修复（六件型病）＝引 **RX-01 born-clean RECAST 判例形**（五条处方态·判例病人 cwb_rs_weighted 8af5c2f→run#81 炉证 0/0）。
> - **INTEG-002 回流数据（随快照带入）**：ledger 12→**26 行**（行 13-26＝14 回流行·prov 全带·integrated_at 一律 2026-12-19T16:23:53+08:00）；新候选 7→**10 件**（cand-prsi-401／cand-prsi-draft／cand-res87-301——v2 §六-c res87 回流缺口闭合）；新类 E1-E11→**E1-E12**（E12 `upload-channel-etimedout`·registry-int-002.md 判定行审判入册）；新波模板 wf-setci-rsi-integ-002.dwf.ts＋wf-setci-rsi-canon-001.dwf.ts 入包；INTEG-002 判例卷（ledger-int-002／cand-int-002／registry-int-002／survey-integ-002.md）随包。
>
> **v3 线如实登记（fail-loud）**：INTEG-002 波令使命⑥＝**外发包 v3**（remint-外发包v3 席·快照刷新＋README v3 修订块＋QUICKSTART 状态面＋MANIFEST 重算）——本席开工实勘（2026-12-19 16:4x 时点）：findings/ 无 remint-002.md、包内 README/MANIFEST/QUICKSTART 均仍 v2（mtime 05:22-05:23）＝**v3 包件未落盘**。本 v4 快照刷新自活家址现势整目录重灌，INTEG-002 各数据席已落活家址的回流成果全部随快照带入——v3 使命的包面由本 v4 修订一并兑现，版本号如实越序 v3 直上 v4（不虚记 v3 存在）。
>
> **已知漂移（fail-loud·本席零写活家址只登记）**：errors/registry.json 实测 md5 `494af4e9f06acc25f916ebeb4881dd0f` ≠ anchors.json 锚面 `1d734062fed979f49beb5420d62783b6`——根因＝E12 dated append（16:37·registry-int-002）晚于 anchors 2026-12-19c 重锚（16:20）；registry-int-002.md 判定行明示「波主须刷新 anchors」。按 anchors 律 mismatch＝红线停——**派波前须波主 dated 重锚**。本快照如实继承此漂移（快照＝活家址现势·不代修）。
>
> **快照字节**：rsi-home 现 **172 件**（v2 134 件）·活家址现势逐文件 md5 等值核 **PASS**（0 失配·0 残件·work/__pycache__ 剔净）；**七锚件**断言＝6/7 一致＋registry 锚漂移继承（如上条）。CANON.md／prescriptions.md 两新面实测在包（md5 `4d850039…`／`3966fce938f7624b58e6ece65e16c4eb`）。
>
> **prescriptions.md 钉面注记**：anchors.json amendment 2026-12-19c 载「prescriptions.md pinned post-CANON001 wave by wave owner」——实测 anchors 段现役 7 锚**未含 prescriptions.md**（实测 7 锚＝contract/CHARTER/registry/模板/candidates README/judge 模板/CANON）；入锚归波主 dated 修正案（本席零写·只登记）。
>
> **噪声面如实**：noise.json 仍 INTEG-001 floor_refresh 时点（05:00·全炉 95.7%／成功炉 21.1%／gate7 步 49.6%）——INTEG-002 使命④噪声刷新（6684d20 败炉样本入册）未随快照见新值（doc-int-002 findings 未落盘·如实登记）。
>
> **v4 使用注意**：USAGE.md 保留 v1 文本（本波波令未授权改版）——其 §5「钉六件」＝现役**七锚**、§7 台账速查仍是 v1 快照数字，以本修订块与 QUICKSTART 状态头为准。

## 修订块（v1 2026-12-18 → v2 2026-12-19）〔v2 原块·历史链保留〕

> 修订席＝remint（外发包 v2 修订席·波 SETCI-RSI-INTEG-001·零 CPU：全席禁编译/提取/认证，唯一动作＝读文件/解析/gh api 只读＋本包写）。本次修订＝兄弟分家数据回流活家址完成后，`rsi-home/` 快照按活家址现势**整目录重灌**（先删旧 rsi-home 再 copytree·剔 work/__pycache__·防残件）。
>
> **本次回流整合清单**：
> - **ledger 行数**：2 行（v1）→ **12 行**＝2 原行（furnace-49815017981／furnace-50003738686·零污染逐字节未动）＋**10 回流行**（行 3-12·9 字段 schema 全守＋prov={source_home, integrated_at} 全带·integrated_at 一律 2026-12-19T04:39:39+08:00·ledger-int 席 append-only 落账）。
> - **新候选**：candidates/ 5 件 → **7 件**（新增 `cand-101-inv119-wound-prescriptions.json`＝伤情 3 面 W1 结构 Require 缺口 4 件 11 边／W2 静态量表 128 行／W3 born 在途＋处方 P1-P5；`cand-skirt-201.json`＝born 腿 114/137·伤情 7 行 23 件＋修复处方 P1-P4）。
> - **新类**：errors/registry.json **E1-E9 → E1-E11**：E10 `batch-missing-dependency`＋E11 `v-statement-face-compile-error`（registry-int 席 2026-12-19 dated append·审判卷 `findings/registry-int.md`）。原 findings-only 预注册 E10-c/E11-c 经审判（真类标准＝有病案＋有可执行 doctor 签名）正式入册。
> - **噪声刷新**：doc-int `floor_refresh` 块（noise.json 判定行）＝全炉墙钟 r/m **95.7%**（n=9·#84 403.2min 基础设施红入样）／成功炉 **21.1%**（n=4·本窗无新员）／gate7 步 **49.6% CV=16.7%**（n=8·#84 9801s 史最长步入样）；新鲜度双读 2.0d/0.12d 均 <7d fresh。旧读数 74.1% 原样保留（append-only·刷新读数以 floor_refresh 为准）。
> - **两修正案注记**（contract.json amendments·anchors.json amendments 同步 dated）：①**2026-12-19** ledger schema 增**可选 `prov` 字段**（source_home, integrated_at）；②`baseline_compiled_count` 1400→**1463** 滚动（现势 gate7 roster 面·GATE7 实读 modules=1463 吻合）。
> - **四家分家致谢与 provenance 表**：见下节。
> - **已知漂移（fail-loud·本席零写活家址只登记）**：errors/registry.json 实测 md5 `1d734062fed979f49beb5420d62783b6` ≠ anchors.json 锚面 `d73f9a5633274fc121a4a8b0f22ac75f`（E10/E11 append 后尚未重锚·registry-int.md 判定行明示「波主须刷新 anchors」）。按 anchors 律 mismatch＝红线停——**派波前须波主 dated 重锚**。本快照如实继承此漂移（快照＝活家址现势，不代修）。
> - **快照字节**：rsi-home 现 **134 件**（v1 115 件）·活家址现势逐文件 md5 等值核 **PASS**（0 失配·0 残件·work/__pycache__ 剔净）；快照面六锚件断言＝5/6 一致＋registry 锚漂移继承（如上条）。
> - **主树现势**（gh api 只读·2026-12-19 时点）：main=**51c0fce632d3**；QUICKSTART 六件红**已修讫**——run 50286088272（51c0fce 头）gate7 面六件全数 rc=0 magic=0/0＋判定行 `GATE7-GREEN: no extraction-execution regression (modules=1463)`；同炉 GATE5-GREEN＋COQCHK_ALL_PASS（run conclusion=failure 仅系两 artifact-upload 步 ETIMEDOUT·基础设施面）；在飞 50368629723（dispatch·51c0fce）。QUICKSTART 处方转判例档案。
>
> **v2 使用注意**：USAGE.md 保留 v1 文本（本波波令未授权改版）——其 §7 台账速查仍是 v1 快照数字（红炉 50003738686／滚动基线 1400），以本修订块与 QUICKSTART v2 状态头为准。

## 四家分家 provenance（致谢与链账·v2 原表保留）

| 分家沙箱（全程只读·快照制） | 回流行 | 贡献 | 判例/要点 |
|---|---|---|---|
| `_m2s317-inv119-prep-20261218` | 行 3-6 | cand-101＋E10-c/E11-c 预注册＋E8 RED-observation | cand-101 MISMATCH G2 escalate→not-admitted 判例（id …b2a21e6b·红脸是数据不是事故）；处方 P1 后由 INV120 执行兑现（relabel 128/128） |
| `_m2s317-skirtprep-20261218` | 行 7-10 | cand-skirt-201（born 114/137·伤情 7 行 23 件）＋E8 内容绑定补偿形 | E10/E11 实证病案源（b84-b88 重复头尾 5 件／planb4_u4c3_freezewin_40 缺 s2）；gate4ext PASS≠编译过 判例 |
| `_m2s317-monsterclean-20261219` | 行 11 | 巨件清洗 born RED 判例 | kit 区 L112 `exact tt` 洗伤（GAP-[MCLEAN]-6/-7·wrapper done≠死亡证书）；init 面 origin sha 读数缺位（如实登记·bank 蒸馏 §一.3） |
| `_m2s317-res87-data-20261219` | 行 12 | origin-main-51c0fce 读数正形（no-fetch honesty note＋三 sha 对表）＋DEV-TREE-ADVANCE＋317 终账 | cand-res87-301 晚于回流快照**未回流**（bank/distill-integration-20261219.md §三-b 漂移登记·需 ledger-int/cand-int 下波补回流）——**v4 注记：已于 INTEG-002 闭合（cand-res87-301 在包 candidates/）** |

跨家蒸馏四条（E8 随包传播律／MISMATCH→escalate 判例／init 面 origin 现势读数律／born-leg 伤情分类律）见 `rsi-home/bank/distill-integration-20261219.md`（exp 卡 EXP-20261218-0125）。

INTEG-002 第二轮九家回流 provenance（行 13-26 共 14 行＝res87-data-report＋skirtland×5＋skirtland-rsi×1＋skirtfix2×1＋uplpatch×1＋push-rsi×3＋uploadfix×2·指纹去重对账）见 `rsi-home/findings/ledger-int-002.md` 与 `rsi-home/data/integ-inventory-002.json`。

## 包清单（v5 现势）

```
_setci-rsi-handoff-20261218/
├── README-HANDOFF.md          ← 本件 v5（先读）
├── USAGE.md                   ← 全量调用方式＋纪律全表（第二读·v1 文本·§5「钉六件」＝现役八锚·§7 数字以 v5 修订块为准）
├── QUICKSTART-CI推送席.md     ← v5 状态头（6684d20 桥面两败一绿＋现势 cd47eac）＋【v4 正典行】＋v2 状态头判例档案＋v1 处方档案（第三读）
├── MANIFEST.md                ← 全量 md5（v5 重算·交接完整性凭据）
└── rsi-home/                  ← RSI 系统全量数据快照（191 件·2026-12-19 17:16 活家址现势·八锚件 8/8 断言一致）
    ├── contract.json          ← 契约正本（:52 canonical_law＋2026-12-19b 正典化修正案）
    ├── anchors.json           ← 锚值（八件 md5·修正案至 2026-12-19f·registry/prescriptions/CANON 三面均已现值重锚）
    ├── CANON.md               ← 正典 v1.1（推送八步／修复七步／处方库律／偏离处置／§五 v1.2 待修队列·第 7 锚 164d48ef）【v5 随快照升版】
    ├── prescriptions.md       ← 处方库 v1 corrected（RX-01..RX-10＋4 候补·第 8 锚 e8c4bf69）【v5 随快照升版】
    ├── CHARTER.md             ← 宪章（五步环/四裁决/防 reward hacking 四反制）
    ├── errors/registry.json   ← 错误登记册 E1-E12（E12 upload-channel-etimedout·2026-12-19 INTEG-002 dated append·494af4e9 现值入锚）
    ├── noise.json             ← 噪声基线（integ2_wave_20261219 刷新面 acc1dac5：全炉 93.5%/成功炉 21.1%/gate7 步 50.1%·stale-after 2026-12-26）【v5 随快照刷新】
    ├── ledger.jsonl           ← 迭代账（append-only·26 行＝2 原＋10 INTEG-001 回流＋14 INTEG-002 回流·prov 全带）
    ├── candidates/            ← 候选格式正本＋10 件实录（cand-001..005＋cand-101＋cand-skirt-201＋cand-prsi-401＋cand-prsi-draft＋cand-res87-301）
    ├── judge/                 ← PRM 组包 spec 模板
    ├── wf-setci-rsi.dwf.ts    ← 五步迭代波模板（init→doctor→run→report→apply）
    ├── wf-setci-rsi-obs-001/002.dwf.ts ← 观测波范例（零 CPU·炉子当试跑台）
    ├── wf-setci-rsi-integ-001/002.dwf.ts ← 回流波模板（001 v2 入包·002 本波入包）
    ├── wf-setci-rsi-canon-001.dwf.ts   ← 正典化波模板
    ├── bank/                  ← 经验蒸馏（含 distill-integration-20261219b.md＝INTEG-002 蒸馏②【v5 新入包】）
    ├── findings/ data/        ← 波令范例／判例卷／全部实测读数（INTEG-002 五席卷＋canon001 卷全带·remint-002 本席报告在活家址·下波快照携带）
```

## 三条使用路径（按需选·v5 校订）

1. **只修当前红**：51c0fce 六件已修讫（v2 实读·QUICKSTART 处方＝判例档案）；**现势红面见 QUICKSTART v5 状态头**（e7e6c9a #91 build/gate2 内容面红＋4e6900c 成对瞬死幽灵炉＋cd47eac #93 在飞）。**新红炉出现＝走修复正典 CANON §二 R1-R7**（R1 三值定谳→R2 S14 分类入册→R3 根因→**R4 处方引用**→R5 沙箱修复→R6 复验推送〔走 §一 全八步〕→R7 PRM 收口），**修法必引 prescriptions.md `RX-<号>`**（v1.1 形·引用号机检载体＝P3 commit 尾注 `Rx: RX-xx`）；born-clean 型病＝引 RX-01。
2. **跑你自己的修复推送迭代**：复制 `rsi-home/` 到你沙箱 → 读 `USAGE.md` §2 → 改模板定装行 → **重锚（anchors 现 8 锚 8/8 全绿·你改件后 dated amendment 重算）** → `CreateWorkflow {path}`。波令必须内嵌 prereg-binding 显式行（勿扰线 E8 传播律）；**一切推送走 CANON §一 P1-P8（无捷径）**；一切修法引用 RX-<号>。
3. **接观测环（零编译成本自检你的炉子）**：读 `USAGE.md` §3——你的炉子就是试跑台，预测→对答案→盲判。

## 勿扰线（硬红线·v4 校订·v5 照会）

- **本包是快照副本**：活系统家址在 `attn/_setci-rsi-20261216/`——**勿写回**。活家址写权面**分席独占**：ledger-int 只许 append `ledger.jsonl`／cand-int 只许新增 `candidates/` 件／registry-int 只许 append `errors/registry.json`（dated）／doc-int 独占写 `noise.json`／rx-librarian 只许新建 `prescriptions.md`；**其余席零写活家址**。
- **兄弟沙箱全程只读**（可能在飞·快照制如实登记时点）；你的一切产出写你自己的副本目录。
- **两会话勿共用一个 ledger.jsonl**：双进程追加同文件＝竞态。你副本里的 ledger 归你。
- **PRM 域名**：调 prm_score/route/ledger 时 domain 一律带你会话前缀（如 `SETCI-PUSH-<你的批次>`），防记账互染。
- **RSI 零推送律语义**：该律约束 RSI 自身（建议书不推送）。你作为持锁方正常推送——两者不冲突。
- **模板改动**：改定装行/任何文件后必须重算 anchors.json（dated amendment·见 USAGE §5），否则 init 闸红线停。**append-only 律**：ledger/registry 已存在行禁改，corrections 走 dated 块。
- **（v2 新增·E8 随包传播律）**：凡铸新波令必须内嵌 **prereg-binding 显式行**——样板句（照抄）：`本波 prereg 绑定时刻＝判官 label 裁定时刻之前（prereg precedes the judge's label ruling; never a file mtime）`。init 席六锚核之外加查该行在位；缺席＝doctor E8 RED（律面已有·勿新立类）。
- **（v4 新增·正典律）**：推送走 CANON §一／修复走 CANON §二／修法必引 prescriptions.md 处方（`RX-<号>`）；偏离正典＝违规（审计判 偏航/假绿）；正典修订只走 dated 修正案＋anchors 重算。**禁止自由发挥修法**（R4·库无此病先立处方再修）。

## 铸席声明与未跑面（如实·v5 刷新）

- 铸席＝RSI 主会话（SETCI-RSI 战役·2026-12-16 铸·OBS001/002 两轮实战收口·PRM 双 admitted）。v2 修订席＝remint（SETCI-RSI-INTEG-001）；v4 修订席＝remint-外发包v4（SETCI-RSI-CANON-001）；**v5 修订席＝remint-外发包v3（SETCI-RSI-INTEG-002·零 CPU·只读活家址＋curl 匿名 API＋仅写本包＋`findings/remint-002.md`＋`findings/prm-feedback/remint-外发包v3.json`·波令名 v3 实落 v5·版本链判定见顶块）**。
- **已实证面**：模板静态五查全绿＋观测环两圈全转＋六件根因定谳＋pin 审计＋INTEG-001/002 两轮回流整合环（ledger 26 行 prov 全带·指纹去重对账 92→14 全录·E10/E11/E12 审判入册·噪声 INTEG-002 刷新面 acc1dac5 在包·bank 蒸馏①②双件在包）＋正典两新面在包现势（CANON v1.1 164d48ef／prescriptions corrected e8c4bf69·RX-01..RX-10）＋本包快照字节核 PASS（191 件逐文件 md5 等值·0 残件）＋**八锚件断言 8/8 全 PASS**（2026-12-19d/e/f 重锚现势）。
- **未跑面**：五步迭代波模板**仍无端到端实跑记录**；apply 推送腿未实弹（本会话零推送纪律·零认证）；正典 §一/§二 实弹判读归波主——e7e6c9a dupfix 修复推送链在案（6684d20 幽灵炉已修·其修后炉 #91 现为 build/gate2 内容面红）但**是否全步走 §一 八步本席未核·如实登记**；正典 §五 CONF-1（直推 vs PR 主道）待用户裁。你首跑即首验——跑完把回执/errors 反馈给用户即可沉淀。
- 快照时点：**2026-12-19 17:16**·活家址现势（ledger 26 行／registry E1-E12／CANON v1.1／prescriptions corrected／anchors 8 锚全绿／noise INTEG-002 刷新面）·在飞面以再读为准（快照制·活家址主会话可能在飞——本席开工 17:1x 两次读 anchors 即见 7 锚→8 锚重锚落盘）。

—— 外发包 v5 落盘 20261219b·修订席＝remint-外发包v3（SETCI-RSI-INTEG-002·波令名 v3·越序续编判例遵 v4）——

—— 外发包 v4 落盘 20261219·修订席＝remint-外发包v4（SETCI-RSI-CANON-001）——

## 20261221-22 三波战役续段

> R5-usage-handover 席 dated 追加（2026-12-22·SETCI-RSI-RSIREV-001·append-only·既有行零字节改动）——承接 `HANDOVER-SETCI-RSI-CHAIN-20261220.md` §「20261221 接管席夜班续段」（派发席已落·三波在册账）。一手锚统一口径=SHARED-BRIEF-RSIREV-20261222 D-v/D-ab。

- **push61 四证收官**（推岸链波 `wf-setci-rsi-push61-20261221`）：炉四 run **50745713072 @a609d6f7** completed success（07:05→12:18Z·5h13m）——CACHE-BUILD-SUMMARY compiled=3 skipped=1612 fail=0·GATE4-GREEN·GATE6-GREEN files=1615·GATE7-GREEN modules=1615＋**GATE7-BASELINE-WRITTEN skip_hits=1558/1615**·GATE5-VERDICT CLEAN（token 0 digest 0 SELF-HIT pass）·COQCHK_ALL_PASS·gate7 全程 1h48m **零 1800s 帽烧**（A 规则+B 手术实证闭环——对照 pre-A 炉三 b34→b40→b42 精确 30min/件帽烧 240min/炉）。
- **A+B 政策落岸 main**：A 规则＝Separate Extraction 提取名单只收**程序常量**（Definition/Fixpoint/Function/Instance/Record）·证明常量（Theorem/Lemma/Corollary/Proposition/Example）出范围——提取＝代码生成·证书非代码·证书证据＝内核 Qed 本身；B＝透明 Defined vm_compute 证明体 **Qed 封印**（透明证明体＝全归一化计算项·提取遍历即爆炸·lw381_rev_* 八条实证 rc0）。tip=`a609d6f7`（A+B 本波 tip）·处方 **RX-19**（PROVISIONAL 2026-12-22·vault＋attn 双侧在册）·EXP-20261221-0088。
- **16 件落岸认证完毕 R475..R490**（order 1616/coprj 1710·含 zt21 九件 wave 清洗代）；**双册 R491 起**（口径登记：CHAIN 续段=「绿子集+双册 R491 起」系 REPAIR43-002 修复波落岸协议**候执行**段·content-hash8 md5-8 约定；D-v 证据锚=「16 件+双册 R475..R491」——两口径并存如实登记·不溯改）。提交链=c99f789（16 件+双册）→46f3d1f（gate4 正典 fixup）→0088e381（拓扑序）→17f2cdb（zt95 摘除）；main 链=0088e381→f6a784fc→c27eeb25→c58a10a9（PR #105 tick-dedup 并·他席）→a609d6f7。
- **repair43 修复账**（`wf-setci-rsi-repair43-20261221`·43 件清洗 Prop）：现役 dwfrun-748484a0 门控已解→dep-map→14 修复席→全闸→落岸批；成本面负分实证 **REPAIR43-002 1.47B tokens**（热 bounce 重试循环放大＋rate_limit 暂减缓放重复上下文·复盘成本层负分源）。修复波落岸协议（候执行·派发席）＝对齐核→绿子集+双册 R491 起→Rx-C 新基线晋升随批→保护舞步直推→炉五→P7。
- **pr105wash 判定波**（`wf-setci-rsi-pr105wash-20261221`·PR #105·**182 件资格判定**·dwfrun-0ec86a7e）：16 炮 LoadLimit 闸前互等死锁→派发席裁决 **LoadLimit 60→92＋bank 序串行**（升级裁决链一 w-dep-19）＋Prop 盲区 GAP-2 披露令；成本面负分实证 **PR105WASH 930M tokens**。四升级裁决链（w-dep-19/20/35/24·不可 reswe dwfq-0ec86a7e-1/2/3/4）共同形态＝「调闸令＋串行单槽＋单发持续炮＋DEFER 兜底＋判例入典」五件套——编制细则已入 `USAGE.md`「dep 闭包链主协议（20261222·RSIREV）」段（RX-20）。
- **基线 1558/1615 Rx-C 候晋升**：GATE7-BASELINE-WRITTEN 新基线铸出（skip_hits=1558/1615·含 16 落岸件 closure_fps）——按 **Rx-C 五步**随下批推岸＝下炉 57 冷提转 SKIP：①下载 gate7-extraction-windows 件→②验 GATE7-BASELINE-WRITTEN 行→③sha256→④字节同一晋升 `scripts/gates/gate7_extract_baseline.json`→⑤契约 pin 重钉。
- **经验卡**：EXP-20261221-0088（提取范围政策+数字面量术语图爆炸+帽烧尸检）／EXP-20261221-0089（born-compile 前置腿三闸+guard 并发死锁+哨文件绑 run 律）＋PR105WASH 席群 20261221-0060..0071 族（GAP-1..5）＋20261222-0008（D-v 口径全带）。
