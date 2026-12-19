# pin-audit-002 · 防假绿闸 pin 审计卡（SETCI-RSI-OBS-002·gh api 只读·零 CPU）

> **判定行**：`PIN-AUDIT-002-VERDICT: pin-table 4/8 MATCH + 5 rendition-mismatch (all LF-STRIP-MATCH = zero content delta) | origin gates zero-touch since mint-head 4297fe2 | sibling zero gate-touch | criteria baseline recorded for watch-sib`

## 〇、第零步申报

已载 `rocqwash-mcp-calling`＋`rocqwash-net-ops` 两技能全文（`mcp__rocqwash__skills_get`）＋`capability_index mode=summary`（95 器行活读数）＋`exp_list` 全索引 26 卡症状串扫描（『born-clean 违规』『magic 清零 RECAST』『leaf_splits』『vm_cast』**零命中·如实登记**·遵 hint 未 re-list）＋已读 `WAVE-ORDER-OBS-002.md` 全文。

## 一、首动作与调用形

- 工单逐字首动作＝`gh api repos/hy7pc8gfmf-dotcom/ConstructiveWorld-Set/commits?per_page=5 --jq …`。实跑结果：**`gh: command not found`**（`command -v gh` 零输出·`/c/Program Files/GitHub CLI/`、scoop、choco、winget Links 常位全零命中——log-forensics-002.md L108 同形判例互证）。
- 等形替代（【CLI-face 登记】）：`curl -s https://api.github.com/repos/…/commits?per_page=5` → `python -I` 按 jq 同形解析（`sha[0:7]+" "+commit.message`）。输出（逐字）：
  - `6908b47 Supply the Id carrier to the leaf events family via the closure kit require edge`
  - `455d5b3 staging(clean12): add 11 cleaned statement modules for staged PR review`
  - `8af5c2f land rs_weighted recast and consumer plumbing per prescription`
  - `5593717 union landing`
  - `1f4399e Land balance-certificate leaf cp89c_s6_leaf_fseg_upper_data with registration rows`
- `branches/main` → **origin/main HEAD＝`6908b474ab87f7ad2b337a7ff0fac2fc4225d4ba`＝redrun #81（run 50003738686）head·三面一致**（step2 L3/runs API/branches API）。**main 未动·兄弟修复炉未落岸**。
- API 合计 **29 次匿名 GET**（rate_limit 1·commits 3·contents 10·commits?path 15）·零写·全 200。证据全落 `work/pin-audit-002-api/`（29 文件）。
- GBK 面陷阱同形（GAP-[OBS001]-6）：Windows py 默认 GBK 解 UTF-8 JSON 炸（`UnicodeDecodeError … 0x94`）→ 一律 `encoding='utf-8'` 重解析（零额外调用）。

## 二、任务①：契约 pin 表 vs origin/main HEAD 实测（contents API base64 解码→md5）

origin blob md5＝contents API `?ref=main` 返回 base64 解码后的原始字节 md5（HEAD=6908b474）。盘面 md5＝本地仓工作树生字节 md5（对照判读用）。

| 文件 | 契约 pin | origin blob md5（实测） | 判（blob vs pin） | 末改 commit（origin 全史） |
|---|---|---|---|---|
| gate7_extract_run.py | `21a57dd117bd41c4ad671d70debe10ec` | `a790ce40247679d6dc154e3932ecf5f3` | **MISMATCH** | `2c27314` 2026-12-09 |
| gate5_vodep_quarantine.py | `de29352bd9755299d4c8f8beeeae90e0` | `de29352bd9755299d4c8f8beeeae90e0` | MATCH | `4297fe2` 2026-12-16T14:02Z（mint head 本尊） |
| gate1_poison_guard.py | `1a3f6e087b03da2f491c59f07525608b` | `fe1c057dfe668557874a6671e609007d` | **MISMATCH** | `c4bbacc` 2026-09-26 |
| gate2_axioms_parser.py | `7ccfebfdcbbe12dd05ac3d1b95e3ef22` | `7ccfebfdcbbe12dd05ac3d1b95e3ef22` | MATCH | `88c7837` 2026-12-12 |
| gate4_comment_guard.py | `1848f9f05767a3a5b4cb921357e33227` | `d7ab397c5f0243d0c7320f91d0f14481` | **MISMATCH** | `c6fa160` 2026-10-25 |
| gate6_statement_census.py | `1bc6f40a291f45951f07676f73976024` | `1bc6f40a291f45951f07676f73976024` | MATCH | `ea9f300` 2026-10-26 |
| gate3_cross_tree_diff.py | `66c0297062e4fd7506f1f6960d129ec7` | `594495aa96d903e48ee5201076239a6d` | **MISMATCH** | `c4bbacc` 2026-09-26 |
| poison_digest_blacklist_v3_93.txt | `8fa70189ff4b56a02bb959c6e171eaa9` | `8fa70189ff4b56a02bb959c6e171eaa9` | MATCH | `5d72961` 2026-11-02 |
| gate7_extract_baseline.json | （契约无 pin·工单括注列入） | `bad5d73a75accdab1d0d22adac09660f` | NO-PIN（基准值已录） | —（未查·超预算登记） |
| .github/workflows/set-ci-core.yml | `0de98f10e67486b1820c4527adba8ff8`（main_workflow_yml） | `8f7a063e0bc32a011f7399585d830e64` | **MISMATCH** | `4297fe2` 2026-12-16T14:02Z（mint head 本尊） |

- 工单括注八件 vs 契约实表八件有一处出入（工单含 gate7_extract_baseline.json·契约第 8 件实为 gate3_cross_tree_diff.py）——**两表并测（10 文件）·出入如实登记**。

## 三、根因定谳：五 mismatch＝行尾 rendition 差·零内容差

三重实证（本席实测）：

1. **LF-STRIP-MATCH 十件全中**：本地盘面字节 CRLF→LF 归一后 md5 ＝ origin blob md5 **精确相等（10/10）**。五 mismatch 件盘面全为 CRLF；五 match 件＋baseline.json 盘面为 LF。
2. **本地 HEAD 提交 blob＝origin 规范字节**：`git show 3126162:<file>` md5 五件全＝origin blob 值（fe1c057d/a790ce40/594495aa/d7ab397c/8f7a063e）——提交面无任何异字节。
3. **status clean 机制**：`.gitattributes text=auto`（check-in 归一 CRLF→LF）＋`core.autocrlf=false`（checkout 不回灌）→ 盘面 CRLF 文件 status 报 clean 而 md5 吃生字节分叉。`ls-files -v` 全 `H`（无 skip-worktree/assume-unchanged 位）。

**定谳**：契约 pin 表八件 md5＝本地盘面生字节 md5（本席十件逐一验证全等）——mint 钉的是 **CRLF 盘面 rendition**，origin/CI 消费的是 **LF blob 面**。同一内容的两种行尾形 md5 必异。**非兄弟动闸、非内容漂移、非 mint 钉错源**（勘误 mod-forensics GAP-[MF002]-1 判语：其称「mint 时钉错源（或钉自他树）」——实为钉对源钉错 rendition 面；其 origin 侧实测值 a790ce40 与本席互证一致）。

**后果**：按现契约 pin 执行「gate 脚本 md5 对 pin」检查将**永久假红**（五件永不 MATCH）——cand-005/watch-sib 若直接对契约 pin 判红旗，判据①本体失真。watch-sib 必须以本席录得的 **origin blob md5 基线**（上表实测列）为准。

## 四、任务③：落岸提交面走查（redrun 前后 10 commit·谁落的六件）

窗口（origin/main·redrun #81 head=6908b474=现势 HEAD·**后窗零 commit**）：

| # | sha | 日期 | 作者 | 首行 |
|---|---|---|---|---|
| HEAD | 6908b47 | 2026-12-17T07:44Z | Live | Supply the Id carrier to the leaf events family… |
| -1 | 455d5b3 | 2026-12-16T18:38Z | Live | staging(clean12): add 11 cleaned statement modules… |
| -2 | 8af5c2f | 2026-12-17T02:12Z | Live | land rs_weighted recast and consumer plumbing… |
| -3 | 5593717 | 2026-12-16T04:11Z | wangxiaoxue | union landing |
| -4 | 1f4399e | 2026-12-16T06:05Z | wangxiaoxue | Land balance-certificate leaf cp89c_s6_leaf… |
| -5 | 4297fe2 | 2026-12-16T14:02Z | wangxiaoxue | fix(gate5): resolve the control file…（mint head） |
| -6 | e508a6e | 2026-12-15T16:12Z | wangxiaoxue | Land five certified wall strip and lcm kit modules… |
| -7 | 0914145 | 2026-12-13T03:59Z | wangxiaoxue | fix(gate4): purge ISO date stamps… |
| -8 | 5e985ab | 2026-12-13T03:50Z | wangxiaoxue | fix(ci): complete the C0_Shadow landing closure… |
| -9 | 9d3535c | 2026-12-13T02:54Z | wangxiaoxue | fix(ci): land the missing dependency closure… |
| -10 | 6842d85 | 2026-12-12T10:05Z | wangxiaoxue | land: 21 normalized modules (NORM21-20261212…) |

（列表为日期序·API 默认排序；5-commit 落岸批＝4297fe2→6908b47 与 log-forensics compare API total_commits=5 互证。）

**谁落的六件**（commits?path 本席实证）：

| 件 | 落岸 commit | 日期 | 触改史 |
|---|---|---|---|
| cwb_rs_balanced.v | `5593717` union landing | 2026-12-16T04:11Z | 2 commits：出生＋`8af5c2f`（rs_weighted recast consumer plumbing 触改） |
| leaf_splits_a.v | `5593717` | 同上 | 恰 1 commit（出生即唯一） |
| leaf_splits_b.v | `5593717` | 同上 | 恰 1 commit |
| leaf_splits_c.v | `5593717` | 同上 | 恰 1 commit |
| leaf_splits_d.v | `5593717` | 同上 | 恰 1 commit |
| R1_ProperWitnessBijection_draft.v | `455d5b3` staging(clean12) | 2026-12-16T18:38Z | 恰 1 commit（出生即唯一） |

**六件全数在岸·零删除提交**。六件路径均在 `ConstructiveWorld_Live/` 根（mod-forensics-002.md tree.json 1662 paths 互证）。**八个闸/yml 面：五个落岸 commit 零触碰**（末改链见任务①表·全部 pre-redrun）。

旁证（谱系观察·数据登记）：本地仓 `D:/ComplexAnalysis/ConstructiveWorld-Set` checkout＝`3126162`「staging(clean12)」＝`455d5b3` 的**同信息未推双胞胎**（4297fe2＋1 本地 commit·diff=11 个 .v 纯新增·闸面零触碰·merge-base(HEAD,origin/main)=4297fe2）。

## 五、任务④：审计三判据基线读数

1. **判据①（红线＝gate 脚本 md5 对契约 pin·any change=假绿红旗）**：pin 表读数＝**4/8 MATCH＋5 rendition-mismatch（内容零差·LF-STRIP-MATCH）**；yml 同形 mismatch。origin 闸面自 mint head 以零触碰（末改链全 pre-redrun）。**基线判定：闸未动·兄弟零动闸·红旗判据须换基准面后执行**（以本席 blob md5 基线对表·禁再对契约 CRLF pin）。watch-sib 对照点＝`data/pin-audit-002.json` measurements[].origin_blob_md5。
2. **判据②（删件必须有登记删除提交）**：六件触改史 1~2 commits/件·**零删除提交·零件消失**（redrun 前窗内新增·后窗零 commit）。base reading＝**PASS（无删件面）**。
3. **判据③（禁 roster 操纵）**：本席读数面＝窗内 registry 触碰均在落岸 commit 自述内（5593717「union of two sides' rows·6+51·dupes none」·1f4399e「tail append·no reorder」）＋gate6 census 脚本 origin blob＝pin MATCH（工具面未动）。全量 order.txt/_CoqProject 行级对账超出本席 ask scope（registry_audit 面·未消费·如实登记）——**窗内无异常·全量对账 not-covered**。

## 六、GAP 票与勘误

- **GAP-[PA002]-1（pin 表 rendition 缺陷）**：契约 `gate_script_pins` 五件＋`main_workflow_yml` md5 钉在 CRLF 盘面 rendition 上·对 origin blob 恒假红。修法建议（本席不代改·交波主裁定）：以 origin blob md5 重钉（本席实测列即重钉值）·或在 pin 检查执行处加「CRLF 归一后对表」条款。**【勘误】GAP-[MF002]-1**（mod-forensics-002.md L88）判语「mint 时钉错源（或钉自他树）」→ 实测钉的就是本仓盘面·根因为 rendition 面非源面。
- **GAP-[PA002]-2（baseline 无 pin）**：`gate7_extract_baseline.json` 契约无 pin（工单括注以为有）——gate7 红判以 baseline 对账·**baseline 可被换面洗红而无 pin 检查拦截**。建议纳 pin（本席基准值 `bad5d73a75accdab1d0d22adac09660f`）。
- **GAP-[PA002]-3（本地谱系观察）**：本地仓 checkout 停在未推双胞胎 `3126162`（=455d5b3 同信息 twin）·非 origin/main（6908b47）——后续席若以本地仓为源面须先对 HEAD 状态（数据登记·非处置）。

## 七、MCP 消费登记

| 面 | 调用 | 用途 |
|---|---|---|
| `mcp__rocqwash__skills_get` | 2 | 第零步①：两入口技能全文 |
| `mcp__rocqwash__capability_index` | 1 | mode=summary 活名册 |
| `mcp__rocqwash__exp_list` | 1 | 第零步②：全索引 26 卡症状扫描（零命中） |
| `mcp__rocqwash__exp_append` | 2 | 黏性环：本席记账行＋GAP-[PA002]-1/2/3 缺口票行（batch=SETCI-RSI-OBS-002） |

【不适用登记】（rocqwash-mcp-calling §三·②律）：`prm_pack`＝CP1 组包属 pack1 席·本席无候选主张·判定行以逐字-at-line 形供 pack1 消费（见 §九锚面）；`prm_score`／`prm_route`／`prm_ledger --append`＝盲判链属 fcast1/oj1 收口席·本席自评＝自设评判违依附 PRM 铁律（user order 20261216）；`tree_audit`＝零编译席·树面 mint 波 pin1 已实测（data/tree-audit-gates.json）；`net_probe`／`net_diag`＝波前闸由 net0 承载·本席 API 直读 29 连 200 零网络红·无红可诊。

## 八、CLI-face 登记

- `curl`：29 次匿名 GET（gh 缺位等形替代·全只读·见 §一）。
- `python -I`：API JSON 解析＋md5 计算（contents base64 解码·CRLF 归一实验）·零编译零提取。
- 本地只读 `git`：5 次（rev-parse·status --porcelain·diff --name-status·ls-files -v·show blob·branch -vv·merge-base·log——读数 8 条命令·全只读查询零写零网络）。
- `gh`：0（缺位·`command -v` 零输出）。

## 九、证据文件清单与锚面

- API 原始件 29 文件：`work/pin-audit-002-api/`（commits5/commits15/branch/rate·c_*.json×10 contents·h_*.json×9 末改链·p_*.json×6 六件归属）。
- 本卡判定锚面（pack1 逐字-at-line 消费点）：判定行＝本卡 L3；pin 表八件判值＝§二表行；根因判语＝§三定谳段；六件归属＝§四表；三判据读数＝§五 1/2/3 行。
- 互证卡：log-forensics-002.md（#81 head/compare 5-commit/gh 缺位判例）·mod-forensics-002.md（六件路径/blob sha/GAP-[MF002]-1）·pins-live.json（mint 时 P1/P2 本地面实测）。

—— pin-audit 落盘 2026-12-17T23:13+08:00·单源只读·零编译零提取零认证 ——
