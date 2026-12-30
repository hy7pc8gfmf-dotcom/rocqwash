# distill-integration-20261219b · 跨家整合蒸馏第二轮（SETCI-RSI-INTEG-002 · 2026-12-19）

> 蒸馏纪律（bank/README.md）：只收**改变后续决策的事实**；每条链源家与 ledger 行号；卫生动作不入 bank。本篇＝SETCI-RSI-INTEG-002 第二轮回流蒸馏：**skirtland 双窝汇总窝形态／push-rsi 与 uploadfix 的推送轮 RSI 用法／6684d20 败炉样本教训**三条＋新候选三件＋回流 14 行摘要＋INTEG001 漂移对账＋漂移登记。**勿覆 INTEG001 判例件** `distill-integration-20261219.md`（在卷·90 行·本席亲读）。
> 席位 bank-int（零 CPU 律：全席只读/解析，零编译零提取零认证零推送；本席亲读亲跑命令在各节注明）。
> **快照时点申报**：九家兄弟沙箱全程只读、快照制——本席读盘窗＝2026-12-19 16:2x–17:0x+08（doc-int-002 落盘 16:52/16:57 后·活家址 noise 已是 acc1dac5 46047B·16:55）；飞行中分家可能续写，后续读数以再读为准。
> 判定行：**跨家蒸馏 3 条新面入 bank（exp 卡 EXP-20261219-0040·batch=SETCI-RSI-INTEG-002）——①skirtland 双窝汇总窝形态（波令所疑「跨家互抄」甄别＝handoff 谱系携带非互抄·78 条命中聚 12 簇全为活家址 L1-12 逐字节携带）②push-rsi/uploadfix 推送轮 RSI 用法（轮 admitted≠炉绿·六件套收口挂 GAP-[PUSHRSI]-7 盯守终局·pack 字节确定性重燃·探针预算律·E12-c 预注册→入册→锚刷新三段分工）③6684d20 幽灵炉教训（startup-death 签名×4·dup-path 本地解析盲区·判读修正 E12-c 唯一真炉＝#84/#85 不变·败样本入账不入池）**；回流 14 行（活家址 ledger 行 13-26）verdict 全文本席亲读＋新候选 3 件（401/res87-301 全文亲读·draft 三面互证）＋INTEG001 漂移 b 闭合（行 13＋cand-res87-301 入册）；漂移登记 5 项 fail-loud（含 anchors registry pin 未刷实测 1d734062 vs 494af4e9＝下波 init 闸将红）。**

## 〇、材料面（本席通读清单·亲读标注）

- 波令：`findings/WAVE-ORDER-INTEG-002.md`（9 行全文）＋`contract.json` amendments 段（:28-32 三修正案：2026-12-17 origin-blob pin／2026-12-19 prov 字段＋baseline 1463／2026-12-19b canonical law）＋不变量 `ledger_schema_frozen`（:68）·`noise_write_authority`（:67）·`green_claim_law`（:65）。
- 活家址 ledger：`ledger.jsonl` **26 行**（本席 `python -I` 逐行 json.loads 实测·行 13-26 回流 verdict 全文亲读）。
- 新候选：`candidates/cand-prsi-401.json`（82 行全文亲读）＋`candidates/cand-res87-301.json`（96 行全文亲读）＋`cand-prsi-draft.json`（**本席未逐行亲读**·身份三面互证：401:4 status「finalizes … data/cand-prsi-draft.json byte-spine unchanged」＋survey-integ-002.md:36＋cand-int-002.md:24）。
- 五新窝正本亲读：`_setci-push-rsi-20261219/findings/rsi-doctor.md`（116 行全文）＋`findings/_wave-prsi.md`（149 行全文）；`_setci-uploadfix-20261219/findings/rsi-doctor.md`（179 行全文）；`_m2s317-skirtland-rsi-20261219/findings/rsi-init.md`（122 行）＋`rsi-report-push.md`（42 行）＋`WAVE-ORDER.md`（9 行）；`_m2s317-skirtland-20261219/findings/WAVE-ORDER.md`（12 行）；`_m2s317-uplpatch-20261219/findings/push-pl.md`（92 行）。
- 兄弟席报告五篇：`findings/survey-integ-002.md`／`ledger-int-002.md`／`cand-int-002.md`／`doc-int-002.md`／`registry-int-002.md`（各全文）。
- 受护面实测（只读）：`anchors.json` md5 536bf9fa（registry pin 现值 1d734062·amendments 5 条至 2026-12-19c）／`errors/registry.json` md5 494af4e9（classes E1..E12 亲读·E12 upload-channel-etimedout 在册）／`noise.json` md5 acc1dac5 46047B（top keys 实读·新块 `integ2_wave_20261219`）。
- 行数亲测（本席 `python -I`）：skirtland 17／skirtland-rsi 13／uplpatch 13／push-rsi 15／uploadfix 14；旧四窝（inv119 6／monsterclean 3／res87 4／skirtprep 7）＝survey-integ-002.md:14 与 ledger-int-002.md:24 双席合读转引（本席未亲测·如实）。

## 一、跨家教训三条

### 1. skirtland 双窝汇总窝形态——外发包克隆窝的指纹甄别律＋锚重铸律＋重入轮律

- **汇总窝四征判别形（本席亲证）**：①账面＝活家址 L1-12 逐行同 run_id 同序（skirtland-rsi `rsi-work/ledger.jsonl` 13 行亲测：行 1-12＝furnace-49815017981…res87-data-init-20261219 与 live L1-12 逐一同·行 13 自有）；②每簇指纹 ts 单一零字段漂移（survey 双闸·survey-integ-002.md:22-25）；③candidates/ 携带全集（cand-001..005/101/201 七面·本席 ls 亲证）；④克隆面自述（skirtland-rsi rsi-init.md:8-11：Source＝`_setci-rsi-handoff-20261218/rsi-home`·`cp -r`＋`diff -rq`＝COPY-IDENTICAL）。
- **甄别结论（改变决策）**：波令 INTEG-002:3「跨家互抄严重（skirtland-rsi 含 cand-001..005/101/201 全集＝他人行的复制窝）」——指纹闸一的 78 条命中**定性应为 handoff 谱系携带，非互抄**：外发包 v2 快照在 INTEG-001 整合后切面，新克隆窝天然携带整合账面。闸剔（以 live 行为准）与回流（首见新行）处置仍正确（行 19 照收）；但**源定性入账须区分「谱系携带」与「跨家互抄」——前者是外发包机制预期形，后者才是卫生事件**。〔链：源家 _m2s317-skirtland-rsi-20261219·活家址行 19·survey-integ-002.md:25·ledger-int-002.md:25〕
- **双窝接力形**：同一使命（#86 裙摆落岸）两窝接力非浪费——skirtland 先行窝 17 行全为 init1-5（**零 push 收官**）：卡点＝锚 RED→REMINT（行 14/15）＋NETRED 窗（行 15 三轮 rc128／行 17 再入）＋TREE ADVANCED 分叉 1/1→fetch-verified 2/1（行 17/18·GAP-[SKIRTLAND]-3·「分叉只登记不裁·run/apply 席推送窗自证 resolve·E7 盲推律在役·本席推零」）；skirtland-rsi 后行窝实际落岸（main 链 6684d209→4e6900c42d49→e7e6c9a94de3·舞步六步全闭环·rsi-report-push.md:3-9）。两窝 init 行 fp9 相异（round 字段异）回流都收（行 14-19）。〔链：源家 _m2s317-skirtland-20261219 行 14-18·_m2s317-skirtland-rsi-20261219 行 19〕
- **锚 stale→ lawful growth 裁定→重铸，三窝同形**：handoff 快照 registry pin d73f9a56 vs 实测 1d734062——skirtland init1 判 RED 后**四证裁定** lawful growth（字节重构复现旧 pin＋registry:83,91 dated append 注＋inv119 doctor 面＋live anchors amendment#4）→REMINT amendment#4（行 15）；uplpatch 行 21／skirtland-rsi rsi-init.md:29-38／uploadfix 行 25 同形；push-rsi 行 22 用「5of6＋growth-amended-6of6」变体。**蒸馏：registry-int 入册必须同轮刷新 anchors，handoff 快照必须在锚刷新后切**（GAP-[SLANDRSI]-1 原文 rsi-init.md:112）——**本波 registry-int 又入册 E12（494af4e9·registry-int-002.md §四「波主须刷新 anchors」），而活家址 anchors.json registry pin 仍 1d734062（本席实测 md5 536bf9fa）＝同一律文第二轮未兑现，下波 init 闸将 mismatch 红**（详见 §五.1）。〔链：行 14/15/21/22/25·registry-int-002.md §二/§四〕
- **重入轮律（skirtland 行 16/17/18 判例）**：workflow 重启再问 step1 →「重测一切已过面·零重写已过面」＋re-copy law（`cp -r` 前 seed-copy 检测·rm 只删自产 artifact·行 16 自曝嵌套 mirror 事件本轮除根）＋重入不翻已 round 的判（行 17/18「no re-mint needed·amendment#4 stands·USAGE §5 dated-amendment form 为管辖法」）。〔链：源家 _m2s317-skirtland-20261219〕
- **LEDGER-FACE-NOTE（行 17）**：r3→r4 该家 ledger md5 漂移而行数 15 不变＝append-script 事件（survey O10 照录·处置权归波令判席·仍悬）。**蒸馏：append-only 账面的 md5 断言须与行数联判——md5 单独漂移区分不了「合法 append」与「脚本残写」**。〔链：行 17 verdict·ledger-int-002.md O2〕

### 2. push-rsi 与 uploadfix 的推送轮 RSI 用法——零编译五步环的四条新判例

- **五步环进推送域的形状**（源家 _setci-push-rsi-20261219·行 22-24）：init→doctor（E 类对表 E1-E11 逐类＋noise 重算 93.5%/21.1%/50.1% CV16.2 n=10＋巡检：E2 md5 面 RED＝GAP-6·E3 arity RED＝GAP-5·E8 RED＝GAP-3·E10/E11 以「零 staged .v 池」N/A 登记非跳过）→run 面＝watch/oj 窗愈探测＋API 直读（**脚本自带 probe 腿 E3 死·GAP-5·替补面＝席级 harness `data/_judge-probe-prsi.py` 如实登记**·_wave-prsi.md:12,134）→report＝packcaster/fcast/oj→apply＝prm_ledger admission。**零 .v 零编译的波照样能全环走完并产出可准入候选**（cand-prsi-401·改面＝CI yml 两上传步）。
- **轮 admitted ≠ 炉绿（本波头号判例）**：CP4 label 机械规则＝「四证 AND 步16 SUCCESS AND noise 对照」——输入不存在即 false → verdict **INSUFFICIENT/G1**→route full-audit（prm_score refusal_rate 1.0·false_green 0·zero_tolerance_ok true）；CP5 prm_ledger append **admitted** id PRM-SETCI-PUSH-RSI-20261219-…-7653addc＋`--state` 复读（行 24）；**formal 全绿六件套收口判据挂 GAP-[PUSHRSI]-7 炉终局盯守**（通道补救落岸已证＋四证＋步16 verbatim UPLOAD-SUCCESS＋noise 对照＋PRM 闭环＋候选定稿·_wave-prsi.md §6）；候选 prediction `status_at_judgment=INSUFFICIENT`（#88 在飞右删失·cand-prsi-401.json:30）。**蒸馏：推送轮的过程绿（轮准入/锚绿/零假绿）与炉绿严格分账——绿主张只能挂盯守终局席，任何席不得以过程绿代言 formal green**（green_claim_law 同族）。〔链：行 24·cand-prsi-401.json:71-80·_wave-prsi.md §4/§6〕
- **pack 字节确定性重燃＋旗缺登记**：rerun md5＝d74a0763…＝mint 逐字节同；首轮漏 `rubric_ver` 旗→默认 R-PRM-1.2 字节（26db52ea）→diffed 单键→**登记后弃之重燃，禁混用**（cand-prsi-401.json:54·_wave-prsi.md §4.1）。〔链：源家 _setci-push-rsi-20261219〕
- **盲判预注册防绿误读**：`prereg-fcast-prsi.json` grade_split 把「未跑面」（#86 formal 全绿／空炉候窗）预登记为 INSUFFICIENT 面·judged_at 02:45:20Z 先于 label 裁定；registry-int 判语「非 E 类·不入册·归候选准入链」（registry-int-002.md §三.1）——**E 类账与 PRM 预注册链分流，registry growth law 不容纳 PRM 工件**。〔链：行 23/24·registry-int-002.md §三〕
- **探针预算律（本波四读实测）**：同一通道 2s 子预算全灭 vs 25s 真预算 attempt-1×3 过（push-rsi rsi-doctor.md:44-45）；oj 第四读 api 4/4 hot（_wave-prsi.md §2）；NETRED 25s×N 正形＝**N 次独立 MCP 调用各隔 ≥25s**——单调用 interval=25 撞 harness 30s 响应窗帽（GAP-[UPLOADFIX]-3·uploadfix rsi-doctor.md:34）。**蒸馏：窗口死活的读数依赖预算面——窗态结论必须记预算参数，2s 探针的「死」不外推。**〔链：行 23/26〕
- **uploadfix doctor 三路分域各证→dispatch 闸**（源家 _setci-uploadfix-20261219·行 26）：api.github.com UP 200×2／github.com:443 SPLIT（urllib timeout×2 vs PowerShell 200·「探针路径差异是路径的证据非目标的证据」）／artifacts.github.com DNS-UNRESOLVED×2（getaddrinfo 11001·NETRED 五族表该域零配方→GAP-[UPLOADFIX]-4 判别表增行票）→**红窗 NOT-HEALED→禁 dispatch/rerun（CI 操作时机律）**；翻窗证据并录（步12 upload success 红前 2h＝深窗族签名·恒定死与翻窗处置异形）。〔链：uploadfix rsi-doctor.md §2〕
- **E12-c 三段分工**：双窝独立预注册 findings-only（两窝各自独立 jobs API 实读互不为源·行 23/26·survey §四 O4）→registry-int 审判入册（真类·dated append·registry classes E1..E12·1d734062→494af4e9 本席实测）→**锚刷新归波主（未落·§五.1）**。**蒸馏：预注册席零写 registry 是律不是怯；doctor_signature 正形＝channel-probe（三路分域各证＋步级复核＋翻窗并录＋S14 分类＋禁提帽）零编译可执行·uploadfix doctor 已实跑兑付。**〔链：registry-int-002.md §二〕
- **S14 ambient-red 与样本纪律**：上传红＝infrastructure-red，禁以内容面改动/timeout 提帽「修」（timeout_change_law 同族适用）；noise 样本必带 run id＋seat id（noise_write_authority·uploadfix rsi-doctor.md §3/§4·行 26）。〔链：行 26〕
- **无令落岸裁决判例（uplpatch GAP-3·推送轮纪律对偶面）**：foreign unsigned commit c4b5e5d2 于舞步窗前置入 origin/main（contents-API·两行 continue-on-error·无本地授权令·跨家互染残片三件只读保全于 uplpatch 家 data/）→以 `git push --force-with-lease=refs/heads/main:c4b5e5d2…` **锚定替换**为签名补丁 57cf9ad（防竞态非盲推）·foreign coqchk-logs 面弃置「重引入须正经波令」。**蒸馏：E7 盲推律的对偶＝对他人无令落岸同样禁盲覆——替换须带竞态锚＋弃置面留正经重铸门＋互染残片保全作证。**〔链：源家 _m2s317-uplpatch-20261219·push-pl.md §4/§8〕

### 3. 6684d20 败炉样本教训——幽灵炉 startup-death 与判读修正

- **桥面族面改判**（波令 INTEG-002:3「主树＝6684d20·d9c39f1 两绿→6684d20 两败一绿·用户令所指 2 轮推送」的甄别）：d9c39f1「两绿」＝**维护族**（triage #134 run 110.5min 排队主导/job 0.8min＋selfheal #255 4.3min）；6684d20「两败」＝set-ci-main #89 50459831960＋set-ci-core #1 50459831085 **同秒成对启动即死**；「一绿」＝selfheal #256 0.4min 维护族——**三绿皆非炉烧绿·两败皆非炉烧败**（doc-int-002.md §一表·gh 缺席实勘下 curl 匿名 20 次独立读数）。〔链：源家 _m2s317-skirtland-rsi-20261219（归因链唯一命中家）＋doc-int-002 独立复核〕
- **startup-death 签名（新红形首次入册）**：jobs 空面 total_count=0×4＋started==updated==created 零时长×4＋name=路径字面 fallback×4。**根因链**（rsi-report-push.md:19-23）：workflow_dispatch POST **422 `(Line:514,Col:11) 'path' is already defined`**＝coqchk-logs 步两个 `path:` 块（历史修订追加未删旧块）→**PyYAML 静默合并重复键＝本地全盲 vs GitHub startup 严格拒绝＝全场瞬死**→修复＝删旧块＋dated 注释（e7e6c9a94de3·dupfix 后 #91 复活）。**蒸馏两条：①yml 重复键是本地解析面盲区——workflow yml 推送前须 duplicate-key 严格扫描（严格 loader 或机械扫描），本地解析绿≠平台 startup 绿；②run conclusion failure 归类前先查 jobs 面——零 job＋零时长＋name 字面＝startup-death 形，禁直归通道伤类。**〔链：rsi-report-push.md:15,19-23·doc-int-002.md §六 O2〕
- **判读修正律**：6684d20 起「上传 ETIMEDOUT／频繁上传缓存报错」判读**全部作废**＝炉未启动非上传伤；**#85 上传红属 51c0fce 旧炉实录·E12-c 唯一真炉案例＝#84/#85 不变**（rsi-report-push.md:26·doc-int-002.md §六 O3）。**蒸馏：E 类病案绑定 head sha/run id——树面前进后旧判读不得无迁移地外推到新树。**〔链：同上〕
- **解析伤吞后续合法推送的炉验证**：dup 键在位期间每笔推送炉全瞬死——**4e6900c 裙摆落岸（137 件合法载荷）的炉验证同样被吞**（#90/#2）；主链三笔 6684d209→4e6900c→e7e6c9a 只有 dupfix 后 #91（head e7e6c9a·name 正常面·in_progress·右删失）拿到炉验证窗。**蒸馏：基础设施解析伤未除根期间，一切后续推送的验收面为空——除根优先于继续推。**〔链：doc-int-002.md §一 rows1-2＋末行·rsi-report-push.md:3-16〕
- **败样本入账不入池律**：启动即死×4 按**全烧判据**不入噪声池（零墙钟零步骤不可算 r/m），但以 `failed_furnace_attribution` 五条（逐条 path:line 转引·source=sibling-home）＋window_runs×8＋completed_furnace_sample_85 入 noise `integ2_wave_20261219` dated 块（活家址 noise ef0b34e3→acc1dac5·46047B·append-only 前缀保全＋旧键深等断言·doc-int-002.md §三）。**蒸馏：红形是信号非噪声——不入池≠不入账；败因必须带 path:line 可回溯面入账。**真炉样本 #85（wall 328.1min·gate7 6469s·步16/18 红·四证步全绿）与 uploadfix doctor v3 面（cbba73da）逐位互证＝双源同数。〔链：doc-int-002.md §一/§二/§三·本席 python 实读 noise top keys〕
- **API 物件链推送判例（skirtland-rsi 工程伤四轮收敛·rsi-report-push.md:28-34）**：WinError 206（curl body 32K 命令行帽）→body 走 `@临时文件`；GBK 解码炸（中文 Windows 0xaa·残树险情）→subprocess 强制 utf-8＋残树护栏（existing<1000 fail-loud）；POST trees 全量 1783 条→500→`base_tree`＋139 变更集（payload 缩 92%）→成功（4e6900c42d49·139 files 零多余）。**蒸馏：大推送走 API 物件链三律——body 不走命令行、解码面强制 utf-8 并立残树护栏、树 POST 用 base_tree 增量。**〔链：源家 _m2s317-skirtland-rsi-20261219〕
- **修后炉右删失**：#91（50466953645）终态未盯守（归盯守席/波主·doc-int-002.md §七 notCovered）——**本篇不判 #91 绿**（green_claim_law）。〔链：doc-int-002.md §七〕

## 二、新候选三件（活家址 candidates/ 7→10·cand-int-002 §三）

| cand | 源家·落点 | md5（cand-int 重测＝inventory 钉值） | 状态与判读面（本席读数） |
|---|---|---|---|
| cand-prsi-401（upload-channel-retry） | _setci-push-rsi-20261219·rsi-work/candidates/ | 42b8af05…（9570B） | **finalized＝admission face**·INSUFFICIENT/G1/full-audit·prm admitted id …-7653addc（行 24）·七字段 chain chainType SOURCE·本席 82 行全文亲读 |
| cand-prsi-draft | 同上·**家根 data/**（rsi-work 外） | be9ce9ea…（6093B） | 前身存档面·**评审消费以 401 为准**（survey-integ-002.md:36·cand-int-002.md O2'）·本席未逐行亲读（三面互证·§五.4） |
| cand-res87-301 | _m2s317-res87-data-20261219·rsi-work/candidates/ | 0767f170…（9995B） | report 件·三腿＝巨件两案处置数据（A 退役归档 ranked1 vs B 池外清洗·不预设）＋317 终账 57+122+137+1 自复算闭合＋devtree 判例 DEV-TREE-ADVANCE（#86 起推送席职责）·no-advance-claimed→机械 L0·judge_pack 9a84bb0a·**本席 96 行全文亲读**·**INTEG001 漂移 b 由此闭合（行 13）** |

## 三、回流 14 行摘要（活家址 ledger 行 13-26）

- 行数断言：回流前 12→回流后 **26**（本席 `python -I` 亲测 total 26·与 ledger-int-002 §五一致）；append-only 字节前缀断言/防残行 14/14 PASS＝ledger-int 席实跑（ledger-int-002.md §五）。
- 行 13 res87-data-report-20261219（INTEG001 缺口闭合）／行 14-18 skirtland init1-5／行 19 skirtland-rsi init（汇总窝自有）／行 20 skirtfix2-init（skirtprep 增至 7）／行 21 uplpatch init REMINT／行 22-24 push-rsi init/doctor/oj／行 25-26 uploadfix init/doctor。
- prov 统一两键 `{source_home, integrated_at=2026-12-19T16:23:53+08:00}`（契约 2026-12-19 修正案形）；**波令细目字面「prov 必带 cross_home_count」与契约冻结面冲突＝ledger-int 席偏差登记照录**（cross_home_count 全量 14 行＝1 在 inventory/报告/回执三层承载·若波主裁三键须先落 dated amendment——ledger-int-002.md §四）。
- 全 14 行 verdict 全文本席逐行亲读（原文见 ledger-int-002.md §三表＋本席解析输出）；schema 9 键全守＋fp9 与 inventory 等序＝ledger-int 自证。

## 四、INTEG001 漂移对账现势

| INTEG001 漂移 | 现势（本轮实读） |
|---|---|
| a 计数（波令 9 vs 实测 10 行） | 新轮对账已立：本轮波令 ~90 vs 实测 **92**→去重 M=14→回流 M'=14（survey-integ-002.md:20） |
| **b cand-res87-301 回流缺口** | **闭合**：行 13＋`candidates/cand-res87-301.json` 入册（cand-int-002 §二#3） |
| c monsterclean origin 读数缺位 | 未处置（本轮零 monsterclean 新行·行 3-12 原样）·仍 open 归其主 |
| d GAP-[INV119]-4 文件面 | 未复查（本轮零 inv119 新面）·仍 open |

## 五、漂移登记（fail-loud·本席新观察·只登记不修复·各归其主）

1. **anchors registry pin 未刷（实测）**：活家址 `anchors.json`（md5 536bf9fa·本席实测）registry pin＝1d734062…，而 `errors/registry.json` 现值＝494af4e9…（本席实测·E12 已入册 classes E1..E12 亲读）——registry-int-002.md §四 判语「波主须刷新 anchors」截至本席快照**未落**；下波 init 闸将 mismatch 红。同面现势：anchors 已 7 锚（CANON.md 第 7 锚·amendment 2026-12-19c）·contract pin 62c4b8d7·template b139c935（与 registry-int §五 复测合）。
2. **E8 prereg-binding 显式行随包传播仍未兑现**：push-rsi 波令 E8 RED 判例（行 23·GAP-[PUSHRSI]-3·自引 INTEG001 蒸馏 :21-27）；**本波 WAVE-ORDER-INTEG-002.md 自身亦无该显式行**（本席亲读 9 行）；skirtland/skirtland-rsi 两波令带「PRM 内嵌 CP①② prereg 头部」语但无 E8 判线句（判权归 doctor 面·如实登记）。INTEG001 §一.1 教训铸句仍未进铸造样板。
3. **GAP-[INTEG001]-[2]（候选件 source 键冲突）1→4 件**：本波三件顶层均既有 `source` 步溯源键（401:81／draft:61／res87-301:95）＝禁覆写禁重复键禁自造键名三难·cand-int 逐字节落盘＋家址溯源三面承载（cand-int-002.md §五）——波主二选一（a 维持/b dated 令改）**裁定至今未落**。
4. **cand-prsi-draft.json 全文本席未逐行亲读**（6093B·身份三面互证见 §〇/§二）——如实登记。
5. **旧四窝行数面＝转引双席合读**（survey-integ-002.md:14·ledger-int-002.md:24·两席独立读数逐家同值），本席亲测仅五新窝（17/13/13/15/14）——如实登记。
6. **悬置面承前**：行 17 LEDGER-FACE-NOTE 处置权（O10）；#91 盯守与 #88/#91 终局四证（GAP-[PUSHRSI]-7／GAP-[UPLPATCH]-2）；GAP-[UPLOADFIX]-3/-4；exp 账索引 desync 族（多席复现·本席 append EXP-20261219-0040 后复读见 findings 报告）。

## 六、链账

- exp 卡：**EXP-20261219-0040**（rocqwash `docs/exp-ledger.jsonl`·batch=SETCI-RSI-INTEG-002·actor=bank-int·dedup_tag=integ002-bank-distill-20261219b·append rc=0）。
- ledger 行号：活家址行 13-26（§三）；源家行号各节内注（skirtland-rsi rsi-work 行 13＝live 行 19 等）。
- registry 行面：`errors/registry.json` classes E1..E12（E12 入册·registry-int-002.md §二）。
- 本篇只收改变决策事实；卫生动作不入本篇，见 `findings/bank-int-002.md`。

—— bank-int 蒸馏落盘 20261219b·快照制·零 CPU·勿覆 INTEG001 判例件 ——
