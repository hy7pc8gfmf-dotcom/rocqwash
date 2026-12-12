# ADJUDICATION-poweron —— 上电合并裁决卷（rwf 切换上电·机械合并）

- 席位: 裁决和解席（formal merge seat · max 4 rounds · 机械合并·禁人裁）·实耗 R1-R2 复核＋铸卷·2026-12-12
- 写域: `D:/ComplexAnalysis/rocqwash/engine/orchestrator/cutover/` 仅此（本卷＋decision.json＋hooks-patch.json 同域）
- 输入卷: `derivation-cutover.md`（切换仪式规格卷）＋ `derivation-push-order.md`（推岸原子序推导卷）＋ `derivation-hook-tier.md`（钩子注册档位推导卷）＋ `hooks-patch.json`（注册补丁）＋ 点名卡 `mu-gap-verdict-20261210.md`
- 机器可执行决策卷: 同目录 `decision.json`（键形＝ask 点名 schema 逐键对表·见 §5）
- 本卷性质: 合并裁决——只合并既有推导卷，零新立实体规则；执行＝切换执行席按本卷＋decision.json 逐条跑

---

## §0 第零步申报（typed）

- **skillsLoaded**: `cw-heavy-piece-joint`（v1.0 全文·Skill 工具装载）＋ `cw-ci-sop`（v2.17 现行面·Skill 工具装载）
- **cardsRead**: `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`（58 行全文；承重行 :52 rwf v0.1 / :54 v0.2 触发层 / :56 skill_query DEFERRED / :44 zb22 虚报拒收 / :48 三源分叉 / :22 PRM 首嵌）
- **ask 点名路径已读**: 首命令原样执行 `ls /d/ComplexAnalysis/rocqwash/engine/orchestrator/cutover/` → 四件（derivation-cutover.md / derivation-hook-tier.md / derivation-push-order.md / hooks-patch.json）全部 Read 全文
- 治理/注册/推岸/重基面: 本席零合并·零新开 PR·零引擎代码改动·零宿主设置改动（无 bak 义务触发）·凭据零接触·钩子零网络（未注册任何钩子）

---

## §1 合并判据优先级序（先铸·机械合并禁临场裁）

| 序 | 判据 | 内容 |
|----|------|------|
| M0 | **证真证伪同价** | 任何一方读法被当轮探针证实或证伪，两读逐字并录·禁删任一·禁静默修正 |
| M1 | 第一手探针 > 卷面散文 | 本席当轮实跑（§3 V 系）＞ 推导席当轮实跑（各卷 §一/§2.2/§3 实录）＞ 卷面转述 |
| M2 | 代码面 > 裁决卷散文 > 语料原子 | 权威链照 `derivation-cutover.md` §0（构造性宪法＞引擎代码面＞ADJUDICATION-orchestration＞WFM 行＞席位实跑） |
| M3 | 分歧不消音 | 机械合并取胜方为执法口径；败方逐字存照（verbatim·§4 两方并录列） |
| M4 | fail-loud | 漂移/证伪/时点错位一律响亮登记（§3 F 系新发现），禁静默 |

---

## §2 输入卷判词总表（16 判据逐卷接纳）

| 输入卷 | 判据集 | 判词 | 本席复证位 |
|--------|--------|------|-----------|
| derivation-push-order.md | P1 face-唯一正本 / P2 零合并只推分支 / P3 分域白名单禁 add -A / P4 bak gitignore 机械形 / P5 推岸失败≠漂移 | **5/5 PASS** | P1←V4（faces 7/7 与发行正本逐字节同）；P2←V3（直连 main==HEAD）；P3←V5（四域计数咬合）；P4/P5 梯形承卷 |
| derivation-hook-tier.md | H-rollback / H-blast / H-scope / H-strength / H-restart | **5/5 PASS** | H-blast←V7（selftest 10/10 rc0＋透传 rc0 零字节）；H-rollback←V8（patch JSON 活·enabled=true）；H-scope←V12（settings.json 四候选 not-found·config.json 在·本席第一手） |
| derivation-cutover.md | CUT-C1..C6（演示卡 covered / 零自发射 / 机械验收 / 政策可机核 / 世系溯源 / 可重放） | **6/6 held** | CUT-C1←V10/V11（逐字卡 COVERED=True·14 原子·x3-r05 score=3）；A0←V6（三电池 15/15·12/12·PASS 全 rc0） |

---

## §3 当轮复核账（本席实跑·命令→输出→判词）

| # | 命令（摘形） | 输出 | 判词 |
|---|---|---|---|
| V1 | `ls /d/ComplexAnalysis/rocqwash/engine/orchestrator/cutover/`（ask 点名首命令·原样） | 4 件 | in |
| V2 | `git branch --show-current && git rev-parse HEAD && git rev-parse origin/main && status --porcelain \| wc -l` | main·HEAD=**4a9def1**·tracking ref=**b35a759**·status 20 行 | 推导卷 §一·5/6 咬合：tracking 陈旧错位维持判定（D3） |
| V3 | `timeout 40 git ls-remote https://github.com/hy7pc8gfmf-dotcom/rocqwash.git refs/heads/main` | `4a9def1…  refs/heads/main`·rc=0 | **真远端 main == 本地 HEAD（当轮时点）**——C0·1 前置本席复证成立；执行席开工仍须自跑（时点敏感） |
| V4 | `md5sum tools/{prm_pack,prm_ledger,prm_route,prm_score,numeric_probe,chain_graph,verify_prm_install}.py` vs `/d/PRM-发行包-20261212/faces/*.py` | **7/7 同值**（355d607f/57dd67e2/b8fc961a/c6143abf/7fb7f35d/3c6ca495/77e73e89） | P1 不变式（repo==发行正本）当轮成立·字面 3e82328a 归存照位（D1） |
| V5 | 四域计数（find/ls） | engine 非 bak=**132**·bak=9·install=12·manifests=13·derivations=9·INSTALL.md/frozen-head-v2/route-table-v2/skill_query.py 俱在 | 推导卷 178 静数→今 179（+1=cutover 第 4 件 hooks-patch.json·邻席并发增量·正是「禁手抄静数以 staging 实存为准」条款预见）；C1 文件集以路径形收编不受影响 |
| V6 | A0 三电池（cwd=engine·`python -I rwf_spec.py selftest` / `carriers/zcode_bridge.py selftest` / `orchestrator/planner.py selftest`） | **15/15 rc0 ／ 12/12 rc0 ／ PASS rc0** | A0 基线当轮复证 |
| V7 | `python -I rwf_live_hook.py --selftest` ＋ `printf '{"prompt":"...no token"}' \| python -I rwf_live_hook.py` | `HOOK-SELFTEST-OK` rc=0；透传 rc=0·stdout 0B·stderr 0B | H-blast 当轮复证（无词元=零扰动透传） |
| V8 | `python -I -c json.load(hooks-patch.json)` | JSON OK·顶层键=[_comment, hooks]·`enabled=true`·command=`C:\Program Files\Python313\python.exe` | patch 活性＋enabled 前置（坑 1 防）复证 |
| V9 | `wc -l docs/exp-ledger.jsonl` ＋ `git show b35a759:docs/exp-ledger.jsonl \| wc -l` ＋ `comm -12` 交集 | wt=**855** 行·桥线=**848** 行·交集=**848** | **超集形当轮机械证实**（桥线 848 行全 ⊂ wt 855 行·零丢行）→ C2 按 wt 版提交·断言=不变式形（见 F2） |
| V10 | `planner.match_atoms`（英文转译卡） | atoms=14·`[]`·**COVERED=False** | **证伪腿（同价入卷 F1）**：转译卡面不命中 |
| V11 | `planner.match_atoms`（§2.1 逐字原卡·中文词面） | atoms=14·`[{"id":"x3-r05","origin":"index","score":3,"symptom_hits":["修复稿要不要重跑机械电池"],"keyword_hits":[]}]`·**COVERED=True**·rule=planner-coverage/1 | CUT-C1 当轮复证·与规格卷 §2.2 实录逐字节咬合 |
| V12 | settings.json 四候选 `ls` ＋ config.json | `settings.json`/`settings.local.json`/`.claude/settings.json`/`cli/settings.json` **四发 not-found**；`cli/config.json` **EXISTS** | D5 本席第一手复证（ask 点名路径如实 not-found·正典=config.json） |
| V13 | 六站点 `grep -c skill_query`（README×3/cw.sh/docs/mcp.md/CAPABILITY-INDEX） | **六站全 0**（文件俱在·零注册行） | skill-MCP 注册 DEFERRED 态当轮复证（D4） |
| V14 | `ls -la engine/VERSIONING.md` | 在盘（1686B） | C1 步 3 append 目标实在 |

**新发现（F 系·证真证伪同价·fail-loud 登记）**：
- **F1（V10 证伪腿）**: 演示卡词面**语形敏感**——symptoms/keywords 经英译后 COVERED=False，逐字中文原卡 COVERED=True。非规则缺陷（精确词面机械性＝设计本身），是仪式运营约束：**卡面 symptoms/keywords 必须从语料原子逐字搬运·禁转译**。已并入 decision.json demo_card 注记。
- **F2（V9 时点漂移）**: 推导卷 §一·9b 记 exp-ledger 增量「+6」系其 staging 时点静数；本席当轮实测 **+7**（855−848）。C2 断言改**不变式形**：提交后 `wc -l` == 桥线行数 ＋ wt 独有行数（ staging 时点实算），且超集性质（桥线行全含）在提交前复验——禁把 +6/+7 任何常数当断言。
- **F3（V3 时点敏感）**: 真远端 main==本地 HEAD 系**本席时点实测**；执行席 C0·1 必须自跑复验，他席并发推入即失效重勘。

---

## §4 分歧判据机械合并总表（两方逐字并录·M3 形）

| # | 分歧 | 甲方（逐字） | 乙方（逐字） | 机械合并判（执法口径） |
|---|---|---|---|---|
| D1 | faces 正本 md5 | ask 字面：「must equal release **3e82328a**」 | 盘面：「3e82328a=v1.3 存照（faces/prm_pack.py.bak-pre-v14-20261212）·现势正本=**355d607f**（v1.4·T10-R 合并形）」 | 两读并录；执法＝不变式（repo faces==发行正本·rebase 先行）——V4 实测 7/7 等式成立；字面 md5 归存照位 |
| D2 | exp-ledger 三面异 | 本地 wt（当轮 855 行） | 桥线 b35a759（当轮 848 行） | 超集并录（交集 848·零丢行）：按 wt 版提交上 main；断言用不变式形（F2） |
| D3 | 本地 tracking vs 真远端 | tracking ref：origin/main=b35a759（「领先 14」） | 直连第一手：真 main=4a9def1（V2/V3 两轮同值） | 直连第一手胜；tracking 判陈旧错位；修复=C0 可选项（`remote set-url` 直连·旧值 ghproxy 形即回滚存照）；push/verify 一律直连 URL 显式形 |
| D4 | skill-MCP 注册落不落 | 卡 :56「mcp 注册 DEFERRED（并发闸起爆正确）」 | 本波「六站点已稳（桥线落地）」 | **维持 DEFERRED**（V13 六站注册行现势全 0·注册行内容未铸齐·count_guard 未重跑）；解锁三条件照推岸卷 §五·丙（铸行/现势重跑 6/6 green/独立 registration 域提交走同梯）·禁默不作声 |
| D5 | 钩子注册目标文件 | ask 字面：`C:/Users/Live/.zcode/settings.json` | 本机正典：`~/.zcode/cli/config.json`（法条 zcode-configuration-guide＋rocqwash MCP 同域先例） | 注册目标取 config.json（V12：settings 四候选 not-found·config EXISTS）；settings.json 行如实记 not-found 不虚转 |
| D6 | bak 文件名 | ask 宪法块字面：`settings.json.bak-pre-hook-20261212` | hook-tier §5：`config.json.bak-pre-hook-20261212` | bak 跟随实际目标文件＝**config.json.bak-pre-hook-20261212**（时间戳 `pre-hook-20261212` 逐字保留）；ask 字面归并录存照 |
| D7 | 钩子强度 | 「入口 exit-2 硬阻断」读法 | adjudicated 谱系：「block 两点由注册表＋上下文块 **in-band** 承载·入口永不 exit 2」（derivation-hook-strength C2>C3>C4>C1） | 取 in-band（谱系正本＋V7 透传实测）；apply 席**禁加任何 exit-2 包装层** |
| D8 | spool 根 context 文件红（OR-C7-RECEIPT-SHAPE） | 屏判红＝fail-loud 正确行为（禁吞证） | context 落 spool 根＝引擎面布局债（宜落 packets/·修法属引擎席） | 两方并录（规格卷 §6 行 8 原判维持）：执行席遇此红**如实记账不静默·不得改引擎代码消红**；missing-feature 反馈候选随飞行回流 |

**rejected 行（字面读法被当轮探针证伪·败方存照·共 3 条）**：R1＝D5 甲方（settings.json 路径 not-found）；R2＝D1 甲方字面 md5 执法（3e82328a 归存照）；R3＝F2 常数断言（+6 静数）。

---

## §5 decision.json 铸形说明（键形＝ask schema 逐键对表）

| 键 | 铸形 | 源 |
|----|------|---|
| `push_order` | C1→C2→C3→C4 四原子（commit/files/message 逐字承推岸卷 §四）＋C0 前置/push/verify/回滚在 §6 梯形（非 commit 不入数组） | 推岸卷 §四 |
| `branch` | `main`（既有分支·本地检出正线·远端同名同 SHA 基座·零合并零新 PR 零触碰他支线） | 推岸卷 §四·P2 |
| `push_target` | `https://github.com/hy7pc8gfmf-dotcom/rocqwash.git`（直连 URL·origin ghproxy 前端不走 git smart HTTP；凭据 GCM 静默·不落卷） | 推岸卷 §一·7/§四 |
| `hooks_patch_ref` | `D:/ComplexAnalysis/rocqwash/engine/orchestrator/cutover/hooks-patch.json`（V8 活性复证；目标文件·bak·回滚在 §7） | hook-tier §5 |
| `cutover.demo_card` | §2.1 逐字 CARD_KEYS 形（symptoms/keywords 逐字语料词面·F1 注记随附） | 规格卷 §2·V11 |
| `cutover.flight_chain` | L1→L6 六腿（动作/锚/宿主参与逐腿） | 规格卷 §3 |
| `cutover.acceptance` | A0→A7 八验收（机械判读形·A0 本席已代验） | 规格卷 §4·V6 |

---

## §6 推岸纪律落点（法律级·逐条）

1. **零合并·零新开 PR·只推既有分支**: 只推 `main`（既有·远端同名同 SHA 基座）；`_bridge-main`（他席在飞）及 board/tb34/sticktmp/supply/* 全部零触碰零合并零推。
2. **commit 禁 add -A**: C1-C4 全部显式白名单路径形；staged 复核 `git diff --cached --name-status` 零白名单外＋`grep -c bak`==0 后才 commit。
3. **C0 前置（执行席自跑·时点敏感）**: 直连 ls-remote 断言 `refs/heads/main`==本地 HEAD；不等即**停推升级重勘**（禁硬推）。
4. **push 单飞直连**: `git push https://github.com/hy7pc8gfmf-dotcom/rocqwash.git main`；失败梯＝fail-loud 登记（原文+时点+目标 SHA）→ 退避 ≤6 → `http.curloptResolve` 钉实测活 IP 单发 → 窗醒守望；**失败≠漂移**——本地四提交集冻结（禁 amend/reset/改写）。
5. **PUSH_CONFIRMED 唯一判据**: ls-remote 回读 HEAD==本地 C4 commit SHA；推后四域收尾断言工作树仅剩存照 bak。
6. **凭据不落卷**: 全程 GCM 静默供给；提交集零凭据（推岸卷 §一·15 安全网 0 命中承继）。
7. **回滚指令**: push 前=`git reset --soft 4a9def1`＋`git reset`（四提交软化·工作树原地）＋删 `.gitignore` 的 `*.bak*` 行；push 后=禁 force-push·纠错走 `git revert` 新提交再推同梯验证。

---

## §7 注册纪律落点（钩子·逐条）

1. **bak 先行（apply 席硬义务）**: `cp "C:/Users/Live/.zcode/cli/config.json" "C:/Users/Live/.zcode/cli/config.json.bak-pre-hook-20261212"` 先于一切写入（D6 时间戳逐字）。
2. **合并形**: `hooks-patch.json` 顶层 `hooks` 键纯合并入 config.json——`plugins`/`mcp` 零触碰；合并后 `json.load` 活性断言（V8 形）。
3. **回滚指令随卷**: `cp config.json.bak-pre-hook-20261212 config.json` 整文件一步恢复；或等价删顶层 `hooks` 键。
4. **钩子零网络**: stdlib-only import 面（hook-tier §0 实证）＋V7 本席透传探针复证（无词元 rc0·零字节·零注册表变异由 hook-tier §0 夹 md5 承继）。
5. **生效与验证**: 新会话生效（配置会话起点读入）；验证＝新会话发一条 `#` 词元提示词→ZCode 日志读钩子记录（outcome 非 timeout 非 failure＝真注册）→再发无词元提示词→零扰动。
6. **强度禁改**: 禁加 exit-2 包装层（D7）；block 两点由注册表＋上下文块 in-band 承载。

---

## §8 诚实边界（未运行/未验·零代清）

1. **完整切换飞行（L1-L6 对 cutover-posvec-1 两遍真跑）未执行**——执行席职责（A1-A7 是它当轮判读；A0 三电池本席已代验 V6）。
2. **四提交与 push 未执行**——执行席按 decision.json 梯形落地；C0·1/F3 时点敏感必须执行席自跑。
3. **count_guard 未重跑**（候令票·D4 解锁三条件之一）。
4. **桥线 14 commit i18n 内容质量未审**（他席在飞支线·零合并零审）。
5. **push 传输未实发**（探针止于 ls-remote 只读两发）。
6. demo 负形孪生判例（demo-spec-negvec）源包（spool-spec-negvec 三件）本席未复读——引规格卷 §2.2/§8 实录，标注「承卷未复验」。
7. `task_intake.py` / `rwf_run.py` selftest 未跑（不在本席判定面·承规格卷同记）。
8. 16 判据中 12 项为承卷判词＋承卷实跑（P2/P3/P4/P5·H-rollback/H-scope/H-strength/H-restart·CUT-C2..C6），本席只复证承重面（V3/V4/V6/V7/V10-13）；未复证项以各卷 path:line 实录为凭·如实分账。

---

## §9 【不适用登记】＋PRM 反馈律

- 本波（裁决和解席）**零 PRM/MCP face 调用**（全部 Bash/Read/Skill/Write＋本地 `python -I` 机勘）→ 反馈行 **0 条**·如实登记禁虚铸（ADJ-C22「零调用＝零行如实」）。
- 零 .v 编译·零门闸轮·零宿主设置改动·零网络写操作（ls-remote 一发只读探针）。

---

## §10 结论（判据自然读出·零跳步）

1. 由 §2（16/16 判据 PASS/held·承重面 V 系当轮复证）：三推导卷**合并成立**，无任何判据被推翻。
2. 由 §4（8 分歧机械合并·3 字面读法证伪存照·两方逐字并录）：**机械合并完成·零消音·零人裁**。
3. 由 §3 F 系（3 新发现 fail-loud 登记）：卡面逐字律（F1）＋exp-ledger 不变式断言（F2）＋远端时点敏感（F3）并入 decision.json 与 §6 梯形。
4. ∴ **上电裁定（poweron）**: 按 `decision.json` 执行——push_order C1→C4 白名单原子落地→直连 URL 推 `main`→ls-remote 回读确证→`hooks-patch.json` 按 §7 梯注册→切换飞行按 `cutover.flight_chain` 六腿跑、`cutover.acceptance` A0-A7 机械验收、demo_card＝cutover-posvec-1 逐字卡。任一 A 红＝仪式红·fail-loud 登记·**禁降级换绿**（cw-ci-sop 禁忌 12）。

——铸毕 2026-12-12·裁决和解席·R1-R2 复核 14 项（V1-V14）＋三新发现（F1-F3）＋八分歧并录（D1-D8）＋16/16 判据接纳——
