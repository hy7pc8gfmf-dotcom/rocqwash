# 推岸原子序推导卷 · derivation-push-order

> 席位：推岸原子序推导席（derivation-only·write-scope＝engine/orchestrator/cutover/）·2026-12-12
> 输入：本 ask 判据表 P1-P5 骨架＋点名卡 mu-gap-verdict-20261210＋盘面第一手勘验（§一 全账）
> 纪律：判据表先铸（每判据带依据锚）→ 逐项评估行 → 结论=判据自然读出 → 分歧判据优先级序机械合并（两方并录）
> 本席零 git 变更操作（推导席·不 commit 不 push）；本卷=执行席施工图。

---

## 〇 第零步申报

- skillsLoaded：cw-heavy-piece-joint（v1.0 全文装载）＋ cw-ci-sop（v2.17 装载·§N-NET/§R2/§3/§4 适用节在卷）
- cardsRead：`C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`（58 行全读）
- 本 ask 点名路径已勘：`engine/orchestrator/cutover/`（开工时点为空目录·作业中途邻席三件并发写入·见 §一·19）

---

## 一 盘面实测账（全部本席当轮实跑·命令→输出→判读）

| # | 检查 | 命令（摘形） | 输出要点 | 判读 |
|---|---|---|---|---|
| 1 | 工作树+分支 | `git status --porcelain \| head -25 && git branch --show-current` | 8 tracked 改（README×3/cw.sh/docs×3 等）＋未跟踪：INSTALL.md、docs/frozen-head-v2.md、docs/route-table-v2.md、docs/skill-manifests/（13）、docs/skillmcp-derivations/（9）、engine/、install/、4×tools/*.bak-pre-v14、tools/skill_query.py；分支=**main** | 待推面=未跟踪全集+ledger 改动 |
| 2 | 远端配置 | `git remote -v` | origin＝`https://ghproxy.net/https://github.com/hy7pc8gfmf-dotcom/rocqwash.git`（fetch/push 同 URL） | 前端镜像形 URL |
| 3 | 本地链 | `git log --oneline -5` | HEAD=4a9def1（PRM v1.4 verifier）← 463c014（PRM v1.4 faces）← fc28a90（T10-R rebase onto v1.2 strict-key base）← a479def/7be3d88（同题 docs 双提交·存史不议） | rebase 先于 faces 先于 verifier·序合规 |
| 4 | faces 字节等式 | `md5sum tools/{prm_pack,prm_ledger,prm_route,prm_score,numeric_probe,chain_graph,verify_prm_install}.py` 对照 `md5sum /d/PRM-发行包-20261212/faces/*` | **7/7 同值**（355d607f/57dd67e2/b8fc961a/c6143abf/7fb7f35d/3c6ca495/77e73e89）；`faces/prm_pack.py.bak-pre-v14-20261212`=**3e82328a5719a593744bf3264c3d1474**；OUT 副本 prm_pack.py=3e82328a（旧面） | P1 现势等式成立；3e82328a=v1.3 正版存照（卡 :48「repo 41a6a25f 旧／发行 3e82328a 正／OUT 副本」之存照位） |
| 5 | 本地 tracking ref | `git rev-parse origin/main HEAD`＋`git rev-list --count` | tracking origin/main=b35a759（领先 14）·HEAD=4a9def1·merge-base=4a9def1 | 初读「远端领先 14·须 ff」——**后被 #6 推翻·见勘误行** |
| 6 | **真实远端 main（直连）** | `timeout 40 git ls-remote --heads https://github.com/hy7pc8gfmf-dotcom/rocqwash.git` | `refs/heads/main`＝**4a9def1（==本地 HEAD）**；`refs/heads/_bridge-main`＝b35a759；另有 board/tb34·sticktmp·supply/* 既有支线 | **勘误：远端真 main 与本地零差；14 commit（13×i18n＋2e16986 fix(doc-count) v14 landing debt re-sync）住在 _bridge-main 桥线=他席在飞支线·零合并**。本地 tracking ref 陈旧错位（指向桥线 tip）——登记为脚枪·修复见 §四·C0 |
| 7 | origin 前端可达性 | `timeout 40 git ls-remote --heads origin` | `fatal: expected flush after ref listing` | **ghproxy 前端不走 git smart HTTP——fetch/push 经 origin 必红**。推岸一律直连 URL 形（凭据走 GCM·不落卷） |
| 8 | 路径碰撞 | `comm -12`（remote 32 文件 × 本地 8 改 × 未跟踪 178） | tracked 改动 8/8 全落桥线触碰面；未跟踪 ∩ 桥线=∅ | 未跟踪件穿过任何同步零危；8 改动文件=桥线已铸内容搁在 main 工作树 |
| 9 | 8 文件三面 md5 | wt/base(main@4a9def1)/bridge(b35a759) 逐件 md5sum | 7 件 wt==bridge（README-cw ebacd03b·README 5f268e6d·README.zh 25b4a6a6·cw.sh a3a680e1·CAPABILITY-INDEX c24803a3·mcp.md 9c4f9b94·prm-calibration 8f026d38）；**exp-ledger.jsonl 三面全异**（wt 85562f06/bridge 4dc107c9/base f97f017e） | 7 件=桥线内容可按域收编上 main；exp-ledger 真分歧→行级并录（#9b） |
| 9b | exp-ledger 并录形 | `diff` base→wt（13 行）与 base→bridge（7 行）＋`comm -12` 计交 | 交集=7（桥线 7 行 ⊂ 本地 13 行）·本地独有=6 行；`tail -6` md5(62b2ac94)≠local-only-6 md5(c3166091)→独有 6 行**非纯尾段**（与桥线行交错） | 并录=超集形：本地 wt 版内容已含桥线全部 7 行，直接按域提交 wt 版即可两方并录·零丢行（远端真 main 从未有此 7 行·无 ff 冲突面） |
| 10 | 注册态 | `git show {origin/main,main}:{README.md,cw.sh,docs/mcp.md,…} \| grep -c skill_query` | 桥线 tip 六站点=0；main 基线 README/cw.sh/mcp.md=0 | **skill_query MCP 注册全程未落地**（卡 :56 DEFERRED 维持·解锁条件见 §三·丙） |
| 11 | bak 普查 | `find . -name "*.bak*"`（-prune .git）＋`git check-ignore` | 13 件（tools×4 pre-v14＋engine×9 pre-v01/pre-negvec 含 .2 双代）；check-ignore=**未忽略** | P4 处置必要（§四·C1 首行 .gitignore 机械化） |
| 12 | 计数对账 | find/ls 分域计数 | engine 非 bak 非 pycache=**131**＋bak 9=140；install=12；manifests=13；derivations=9；skill_query=1；frozen/route=2；INSTALL.md=1；合计 **178==未跟踪全集** ✓ | 四域文件集穷尽·无遗漏无重叠 |
| 13 | FH2 块复测 | `python -I`（FH2:BEGIN/END 间 strip+len） | block_stripped_chars=**6995**·ascii_only=**True** | 与卡 :56 钉值逐字合（文件全文 14762 chars=席注文档·块才是冻结头） |
| 14 | skill_query face | `wc -l`+`md5sum`+`grep -c U+2014` | 764 行·md5=**0a15cf0b**·em-dash=**0**；`docs/skillmcp-derivations/_spec.json:1` evidence 钉铸件 md5 3eb48b26（修复前） | 磁盘面=em-dash 修复后 CLEAN face（卡 :56 修复令实录）·钉谱两代并录：铸件钉 3eb48b26（史）→现势钉 0a15cf0b（今） |
| 15 | 凭据安全网 | `grep -rn "ghp_\|github_pat_\|x-access-token:"` engine install INSTALL.md | 0 命中；install/hooks/tokens.json=决策表（schema rwf-live-tokens-1·无凭据） | 凭据不落卷红线通过·四域可安全入库 |
| 16 | PRM 三提交文件面 | `git show --stat`（三件） | fc28a90=3 文件±14；463c014=13 文件+1131/−142（faces 落地）；4a9def1=1 文件+268（verifier） | C2 域「faces+registration」已在本地链·且 #6 证已在远端 main |
| 17 | 桥线 14 commit | `git log main..origin/main --format="%h %s"` | b35a759…2e16986＝13× i18n(zgx-out/unit-*)＋**2e16986 fix(doc-count) v14 landing debt re-sync（README/zh/mcp/CAPABILITY-INDEX/README-cw）** | 8 改动文件的内容源主=2e16986·按域收编见 §三·乙 |
| 18 | 未跟踪零碰撞复核 | #6 远端分支清单 × #12 未跟踪集 | 桥线/其他支线触碰面不含 engine/install/docs 新域 | 四域新增件全域处女地·零覆盖险 |
| 19 | cutover 并发 | `ls -la engine/orchestrator/cutover/` | 邻席三件 21:24-21:27 落盘（derivation-cutover.md 28497B·derivation-hook-tier.md 15636B·hooks-patch.json 1574B） | 本席点名件名唯一·零碰撞（卡 :52 邻席并发写同目录前例）·C1 计数以 staging 时点收编为准（禁手抄 #12 静数） |

**勘误行（fail-loud·在席纠正）**：#5 初读「origin/main 领先 14·须 ff 同步」系采信本地陈旧 tracking ref；#6 直连 ls-remote 第一手推翻——真远端 main=本地 HEAD·零前后差·**无需 ff·无需并录到远端**。本卷一切推岸序按 #6 直连真值铸。tracking ref 错位修复=C0 可选项（§四）。

---

## 二 判据表（先铸·每判据带依据锚）

| 判据 | 正典内容 | 依据锚 |
|---|---|---|
| **P1 face-唯一正本律** | repo faces 必须先等于发行正本 face 才可提交——prm_pack rebase 最先落 | 卡 :44「zt22 回传 3e82328a（22126B）已奉为正版」·卡 :48「三源分叉（repo 41a6a25f 旧／发行 3e82328a 正／OUT 副本）——face 唯一正本律再强化」＋「prm_pack 晋升按 T10-R 裁决扣发（b772c7be 缺 v1.2 严格族·Held-pending-rebase）」；本卷 §一·3/4 |
| **P2 零合并只推分支** | 零 merge commit·零新开 PR·只推既有分支；ff-only 不属禁合并 | 本 ask 推岸纪律（法律级）；cw-ci-sop §3「PUSH_CONFIRMED 唯一判据=ls-remote 回读 HEAD==本地 commit」；§一·6/7 |
| **P3 分域提交·禁 add -A** | engine/PRM/corpus/manifests 分域各自提交·白名单逐件 add·禁 `git add -A`/`git add .` | 本 ask P3；cw-ci-sop §3「白名单逐件 add（禁 git add . / -A）：staged 面零白名单外」；本卷 §一·12 |
| **P4 bak 处置** | bak 文件 gitignored 或移出提交集·存照不灭 | 本 ask P4；注册纪律「宿主设置改前必 bak」（bak=存照物·卡 :56 旧版 .bak 存照先例）；本卷 §一·11 |
| **P5 推岸失败≠漂移** | push 失败=fail-loud 登记＋NETRED 退避梯；失败禁改写本地提交集·禁静默降级 | 本 ask P5＋推岸纪律「推岸失败≠漂移（fail-loud 如实登记）」；cw-ci-sop §3「直推 443 死亡窗红→钉活 IP 单发→退避 ≤6」·§N-NET「push NETRED 退避 ≤6 后挂 window-lift watch」·§4 禁忌 10「静默降级/绿判超配禁——fail loud」；本卷 §一·7 |

---

## 三 逐项评估行（判据自然读出）

### P1 评估行
- 历史序：fc28a90（T10-R rebase onto v1.2 strict-key base·3 文件）→ 463c014（PRM v1.4 faces·13 文件+1131/−142）→ 4a9def1（verify_prm_install·+268）——**rebase 先于 faces 先于 verifier**（§一·3/16）·且三者已在远端 main 链内（§一·6）。
- 现势等式：repo `tools/` 7 件 PRM 面 md5 == 发行 `/d/PRM-发行包-20261212/faces/` 7 件逐字节同值（§一·4）。
- 字面分歧合并（两读并录）：ask 字面「must equal release 3e82328a」铸于卡 :48 时点（彼时发行正=3e82328a）；盘面已演进——3e82328a 今为 `faces/prm_pack.py.bak-pre-v14-20261212` 存照（v1.3），发行现势 face=355d607f（v1.4·T10-R 合并形）。**不变式意图（repo==发行正本·rebase 先行）两时点均成立**：字面 md5 读法归于存照位·不变式读法判 PASS——两读并录·以不变式为执法口径。
- 残余三源风险：OUT 副本 prm_pack.py=3e82328a 旧面（§一·4）——repo 外之物·非本推岸提交集·登记不处置（三源分叉风险续挂牌·卡 :48 原判）。
- **判词：PASS（历史序合规＋现势等式 7/7 实测）·C2 域 faces 零新增提交。**

### P2 评估行
- 本地 main==远端真 main（4a9def1·§一·6）→ 推后新提交为自然 fast-forward·**零 merge commit·零 PR**。
- 桥线 `_bridge-main`（b35a759·14 commit）＝他席在飞支线：**零合并·零触碰·零推**——其内容经工作树已铸部分（8 文件）按域收编上 main 后·两线内容预收敛（exp-ledger 超集形·§三·乙）·未来桥线归并时该 8 件已同字节·不生冲突。
- 既有远端支线（board/tb34·sticktmp·supply/*·§一·6）同名零触碰。
- **判词：PASS（只推既有分支 main·其余支线零操作）。**

### P3 评估行
- 四域文件集穷尽对账 178==131+12+13+9+1+2+1＋bak/pycache 除外（§一·12）·域间零重叠零遗漏。
- 提交一律显式路径 `git add <指定文件集>`·禁 `-A`/`.`（cw-ci-sop §3 白名单律）·staged 面提交前 `git diff --cached --name-status` 复核零白名单外。
- **判词：PASS（§四 原子序逐域列明文件集·C1 首行 .gitignore 机械保 bak 排除）。**

### P4 评估行
- 13 bak 实测未被忽略（§一·11）→ 处置=**gitignore 机械形**：C1 提交首行 `.gitignore` 增 `*.bak*` 一行·随后 `git add engine install INSTALL.md` 时 13 bak（tools 4＋engine 9）被规则机械排除·存照留在盘（注册纪律存照不灭）。
- 对照案（移出提交集不加 ignore 行）被否：纯人工名单对 178 件集脆弱·邻席并发（§一·19）下名单即刻过时——机械闸优于名单。
- **判词：PASS（gitignore 形·随 C1 落地·回滚=删该行）。**

### P5 评估行
- 前置实测：origin 前端 git smart 协议死（§一·7 fatal）→ 推岸命令一律**直连 URL 形**·凭据 GCM 静默供给·不落卷（§一·15 安全网过）。
- 失败梯（逐级·禁跳级）：①直连 push 红 → **fail-loud 登记**（失败原文+时点+目标 SHA 入执行账·禁静默重铸提交集）②退避重试 ≤6（NETRED 律）③`git -c http.curloptResolve=github.com:443:<实测活IP> push <直连URL> main` 钉活 IP 单发（cw-ci-sop §3 配方·IP 现场实测）④连败→挂窗醒守望续作（§N-NET）。
- 失败后果界：**失败≠漂移**——本地四提交集冻结不动（禁 amend/禁 reset/禁改写）·仅登记后按梯重试或移交。
- **判词：PASS（梯形在 §四·push 节落地）。**

---

## 四 推岸原子序（C0 → C1 → C2 → C3 → C4 → push → verify）

> 分支名形：**main**（既有分支·本地检出的唯一正线·远端同名同 SHA 基座 4a9def1）。
> 推岸目标：**`https://github.com/hy7pc8gfmf-dotcom/rocqwash.git` 直连 URL·refs/heads/main**（origin 前端死·§一·7）。
> 执行席开工前置四查（cw-ci-sop §1 开工四查形）：①本卷 §一·6 复跑（`ls-remote` 直连·真 main==本地 HEAD 才动）②`git status` 基线对表（新增漂移件先归域再动）③温控/凭据面例行 ④六站点注册态复核（仍 0=deferral 维持·§三·丙）。

### C0 预检与登记步（零树变更·除可选项）
1. `git ls-remote --heads https://github.com/hy7pc8gfmf-dotcom/rocqwash.git` → 断言 `refs/heads/main`==`git rev-parse HEAD`（=4a9def1）。不等即**停推升级**（远端已被他席推进·新勘验重铸序·禁硬推）。
2. 【可选卫生】tracking ref 错位修复：`git remote set-url origin https://github.com/hy7pc8gfmf-dotcom/rocqwash.git`（回滚指令=恢复旧值 `https://ghproxy.net/https://github.com/hy7pc8gfmf-dotcom/rocqwash.git`·旧值即 bak 已录本卷 §一·2）。不修亦可——push/verify 均用直连 URL 显式形。
3. 13 bak 清点存照（`git ls-files --others --exclude-standard | grep bak` 应含 13 件·C1 后应=0）。

### C1 · engine wave（rwf v0.1 引擎＋v0.2 触发层＋推导卷）
- 提交信息形：`engine(rwf v0.1+v0.2): land engine faces, carriers, plugins, orchestrator demo+cutover derivations, hooks install face, bak hygiene`
- 文件集（白名单·路径形收编·禁手抄静数——以 staging 时点实存为准·.gitignore 已保 bak 排除）：
  1. **先改 `.gitignore`：追加一行 `*.bak*`**（P4 机械闸·覆盖 tools×4＋engine×9 全部存照件）
  2. `git add .gitignore engine install INSTALL.md`
     - engine/=131 件实测（rwf_spec/rwf_run/carriers×4/plugins 含 ask_transform.py 与 registry-fragments/docs/REPLICATION-MAP/journal 三件/orchestrator _orch_spec+demo 全套+cutover 推导卷·§一·12）＋cutover/ 邻席三件（§一·19）随路径形自然收编
     - install/=12 件（hooks 触发层·卡 :54「rwf_live_hook.py＋tokens.json＋registry-fragments（不碰在飞 registry.json）」）
     - INSTALL.md=hooks 章节安装面（§一 实测 head：「minted by the install/hooks seat carrying the hooks chapter only」）
  3. 【执行席随卷动作·锚 engine/VERSIONING.md:1 append-only】VERSIONING.md 追加一行：本推导卷 face 行（version 1·selftest 列=「no selftest — derivation face；检查=卷 §一 命令账」）。
- staged 复核：`git diff --cached --name-status | grep -c bak`==0 断言·再 commit。

### C2 · PRM v1.4 faces + registration（faces 已落地·本步=台账残尾）
- 已落地部分（远端 main 链内·零重做）：fc28a90（rebase·P1 序首）＋463c014（faces·13 文件）＋4a9def1（verifier）。
- 本步新提交（台账/注册面残尾·两文件）：
  - 提交信息形：`docs(prm-ledger): sync PRM v1.4 registration ledgers (calibration +3; experience ledger wave tail, superset-union over bridge line)`
  - `git add docs/prm-calibration-ledger.jsonl docs/exp-ledger.jsonl`
  - exp-ledger 并录断言（P3 附属·两方并录零丢行）：提交后 `wc -l docs/exp-ledger.jsonl` == 桥线版行数＋6（§一·9b 超集形·桥线 7 行全含·本地独有 6 行全含）。

### C3 · corpus index + manifests（v14 landing debt re-sync 收编）
- 提交信息形：`docs(corpus): land skill-manifests (13) + manifest-format + roster-78 index/doc faces (v14 landing debt re-sync)`
- 文件集：`git add docs/CAPABILITY-INDEX.md docs/skill-manifests docs/skillmcp-derivations/manifest-format.json README.md README.zh.md README-cw.md docs/mcp.md cw.sh`
  - manifests 13 件（§一·12）＋manifest-format.json（格式正本随 manifests 域）
  - 5 文档面＋CAPABILITY-INDEX=桥线 2e16986 同内容（§一·9 七件字节等式）——上 main 即与桥线预收敛·**非抄袭非代推**·归 payload 域（count_guard 6/6 green@roster 78 的读数面·卡 :56）
- staged 复核零 bak 零白名单外。

### C4 · skill_query + frozen-head + route-table
- 提交信息形：`feat(skill_query): MCP face 764-line (md5 0a15cf0b post-emdash-fix) + frozen-head-v2 (FH2 6995C ascii) + route-table-v2 + skillmcp derivations`
- 文件集：`git add tools/skill_query.py docs/frozen-head-v2.md docs/route-table-v2.md docs/skillmcp-derivations`
  - skillmcp-derivations 9 件中 manifest-format.json 已归 C3·本域余 8 件（ADJUDICATION/decision/_spec/三 derivation md/两 meas txt）
  - **本提交不含注册**：六站点注册仍 DEFERRED（§三·丙）——code-side-only 落地非病态（卡 :56 病态定义=「六站点被他席占用时强行落」·今站点已稳于桥线/main·但注册行内容未铸齐·解锁见 §三·丙）

### push
- 命令形（单飞·直连·凭据 GCM 静默）：
  `git push https://github.com/hy7pc8gfmf-dotcom/rocqwash.git main`
- 失败梯：见 §三·P5 评估行（退避 ≤6 → resolve-pin 单发 → 窗醒守望·全程 fail-loud 登记·本地提交集冻结）。

### post-push verification（PUSH_CONFIRMED 唯一判据·cw-ci-sop §3）
1. `git ls-remote https://github.com/hy7pc8gfmf-dotcom/rocqwash.git refs/heads/main` → 输出 SHA **==** `git rev-parse HEAD`（C4 提交 SHA）——相等方判 PUSH_CONFIRMED。
2. 四域收尾断言：`git status --porcelain | grep -v "\.bak"` 期望仅剩存照 bak（13 件被 ignore 后应零输出·即工作树全清）。
3. `git log --oneline -5` 显示四新提交叠于 4a9def1。

### 回滚指令（随卷·注册纪律）
- **push 前**任意步废：`git reset --soft 4a9def1` ＋ `git reset`（退净 staged）——四提交全部软化回基座·工作树文件原地保留；.gitignore 回滚=删 `*.bak*` 行；VERSIONING 追加行回滚=删该行（软 reset 已含）。
- **push 后**：禁 force-push·禁改写远端——纠错走 revert 新提交（`git revert <sha>`·再推·同梯验证）。
- 凭据面：全程零凭据落卷落盘（§一·15 实测零命中）。

---

## 五 分歧判据机械合并汇总（两方并录）

| 分歧 | 甲方 | 乙方 | 合并判 |
|---|---|---|---|
| P1 字面 md5 vs 盘面演进 | ask 字面：faces==3e82328a | 盘面：3e82328a=v1.3 存照·现势正本=355d607f | 两读并录：不变式（repo==发行正本·rebase 先行）为执法口径·字面值归存照位·§三·P1 |
| exp-ledger 三面异 | 本地 wt 85562f06（13 行） | 桥线 4dc107c9（7 行⊂13） | 超集并录：以 wt 版提交上 main·两方行全存·行数断言=桥线+6·§一·9b |
| 本地 tracking ref vs 真远端 | tracking：origin/main=b35a759（领先 14） | 直连实测：真 main=4a9def1 | 直连第一手胜·tracking 判陈旧错位·勘误行 fail-loud·修复=C0 可选·§一·6 |
| skill-MCP 注册落不落 | 卡 :56 DEFERRED（并发闸正确起爆） | 本波站点已稳（桥线落地） | 维持 DEFERRED（注册行内容未铸齐·count_guard 需现势重跑）·解锁条件记 §三·丙·禁默不作声 |

**丙·注册 deferral 解锁条件（候令票·非本波提交集）**：①六站点（README×3/cw.sh/docs/mcp.md/CAPABILITY-INDEX）现势基座上铸注册行 ②`count_guard` 现势重跑 6/6 green@roster 现值 ③独立注册提交（域=registration）走同 P2-P5 梯。三件齐前 skill_query 面=已落码未注册态·如实登记。

---

## 六 【不适用登记】＋PRM 反馈律

- 本波（推导席）**零 PRM/MCP 工具面调用**（纯 git/read/write 作业）→ PRM 反馈律「每次体验落反馈行」**无行可流**——如实登记不适用·禁默不作声（cw-heavy-piece-joint §六）。
- 本波零 .v 编译·零门闸轮·零网络写操作（ls-remote 两发=只读探针·§一·6/7）。

## 七 诚实边界（未运行/未验事项）

- 四提交与 push **未执行**（本席=推导席·write-scope 限 cutover/·§四 为执行席施工图）。
- `count_guard` 未重跑（候令票·§五·丙）。
- 桥线 14 commit 的 i18n 内容质量未审（他席在飞支线·零合并零审·仅登记其存在与文件面）。
- 远端真 main 与本地 HEAD 同 SHA 系**当轮时点实测**（§一·6·21:2x 时点）——执行席 C0·1 必须复跑·他席并发推入即失效重勘。
- 直连 push 传输未实发（探针止于 ls-remote 只读）——push 传输可行性属 P5 梯管辖·失败面已铸。

——铸毕 2026-12-12·推岸原子序推导席·输入=ask P1-P5 骨架＋mu-gap-verdict-20261210＋§一 19 项第一手勘验——
