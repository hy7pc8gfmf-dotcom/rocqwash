# derivation-ci-hosted — 6c36285 三平台 hosted self-test 红·根因形式化推导（判据表＋逐根评估＋修复序）

- 席位：CI诊断推导席 · 2026-12-13 · max 5 rounds（round 1 收敛，未升级）
- ask：首命令实跑 checks 提取 → 三平台 hosted self-test 败因根因候选（python 版本／coqc 缺席／manifests 路径／cwd）逐根评估（test 从日志验证·fix（exempt/provision/skip-honest）·risk）→ 下次 push 修复序（谁先修·预期绿路）→ Linux hosted 日志取回并解析失败行。产出本卷。
- 写域：`D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-derivations/` 仅此（本卷唯一写入位在此域内；attn/_tmp_* 证据文件系 ask 点名第 (4) 项的取件目标，只取不改仓库内任何 tracked 字节）
- 第零步申报：**已载技能 cw-ci-sop（Skill 工具实载回执在卷）＋已读卡 mu-gap-verdict-20261210（memory 全文实读）**——typed 面见本文档尾 §9。

---

## §0 点名面实读清单（全部第一手·md5 python -I 实算）

| 面 | 路径 | md5 / 字节 | 关键事实 |
|---|---|---|---|
| checks 提取（ask 首命令输入） | `D:/ComplexAnalysis/attn/_tmp_checks_6c.json` | `b8e2d9acf32e8235f1611bfc235cda1b`·30,309 B | 7 check runs @ head `6c362851fd87…18a0`：Self-test suite (Linux)＝failure·(macOS advisory)＝failure·(Windows)＝failure·**(Windows (local self-hosted))＝success**·selfheal＝success·两腿 flaky-watch＝success |
| Linux hosted 日志（旧件） | `D:/ComplexAnalysis/attn/_tmp_linux6c_log.txt` | 9 B＝`Not Found`（取件失败残迹） | 已按 ask 第 (4) 项重取并回写（见下行） |
| Linux hosted 日志（重取） | `D:/ComplexAnalysis/attn/_tmp_linux6c_log.txt` | `61076e419a701953fc45b23395ec7754`·37,406 B | HTTP 200·失败面全文在卷（§0 末） |
| macOS hosted 日志 | `D:/ComplexAnalysis/attn/_tmp_mac6c_log.txt` | `77af16ac20ba0098d923b83d8d6c871b`·35,686 B | 同一失败面·路径 `/Users/runner/work/…` |
| Windows hosted 日志 | `D:/ComplexAnalysis/attn/_tmp_win6c_log.txt` | `6af94f8675d032ef1ffb2fa0f191946e`·37,737 B | 同一失败面·路径 `D:\a\rocqwash\rocqwash\…` |
| 主 CI workflow | `rocqwash@6c36285:.github/workflows/ci.yml` | —（git show 实读） | hosted selftest＝Fingerprint→cache→FULL suite→**count-guard live gate** 步；selftest-local＝**只有** `bash tests/run_tests.sh`（无 count-guard 步·无指纹步）；两腿 flaky-watch＝continue-on-error |
| mac advisory workflow | `rocqwash@6c36285:.github/workflows/mac-verify.yml` | — | macos-15·advisory·同一 FULL/ANCHORS 结构 |
| 工具正本（commit 态） | `rocqwash@6c36285:tools/skill_query.py` | — | :88 `MANIFEST_DIR_DEFAULT = "D:/ComplexAnalysis/rocqwash/docs/skill-manifests"`；:149-154 `TypedFault("MANIFEST-DIR-MISSING", EXIT_MANIFEST_DIR_MISSING=7…)`；:190-192 `TypedFault("SOURCE-MISSING", …)`；:701-702 顶层 `--selftest` flag（store_true）；:705-707 `--manifest-dir` **只挂子命令**；:730-732＝6c36285 的 3 插入 |
| 套件case源 | `rocqwash@6c36285:tests/test_tool_selftests.py` | — | :144 `cmd = [sys.executable, "-B", path, "--selftest"]`（无 `--manifest-dir` → 默认值生效） |
| 入口脚本 | `rocqwash@6c36285:tests/run_tests.sh` | — | `REPO=$(cd "$(dirname "$0")/.." && pwd)`（cwd 无关）；ROCWASH_TESTS_EXCLUDE 剔 12 平台敏感 case（含 t_extract_magic＝唯一 coqc 依赖面） |
| 差分 | `git diff 55dfbee..6c36285` | — | 恰 1 文件 3 插入（tools/skill_query.py 路由前置＋manifest_dir 兜底）——55dfbee 谱系红根的修复尝试 |
| 前代行为（活探针） | `git show 55dfbee:tools/skill_query.py` → `python -I /tmp/sq_55.py --selftest` | rc=**2** | 前代 flag 解析但未路由 → `if not args.cmd: print_help; EXIT_USAGE`＝rc2（55dfbee 时代 hosted 红面） |
| 工作树未提交修复 | `git status`/`git diff tools/skill_query.py` | — | 1 hunk（17 diff 行）：MANIFEST_DIR_DEFAULT 改 repo-relative（`__file__` 推导）·注释自述 hosted landmine——**会话中途由并发 lane 落盘（provenance 如实登记）·未提交**·`source_path_of` 未动 |
| manifests 实物 | `rocqwash@6c36285:docs/skill-manifests/*.json` | —（13 件在树） | 12/13 `file` 字段＝`C:/Users/Live/.zcode/skills/<id>/SKILL.md` **桌面绝对路径**＋md5 钉源（coq-toy-replacement 系 envelope 形·normalize 后 V1 parsed=13 两端一致） |
| 点名卡 | `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md` | —（memory 面） | :68「6c36285＝…＝CI 两根的终极修复」；:70「CI hosted 败因诊断冻结待窗：6c36285 三平台 hosted self-test 红·本地面绿＝环境差异（logs 端点 9B 空体…诊断亦候窗）」 |

**网络面登记（取件通路）**：hosts 现钉 `api.github.com = 20.200.245.247`（net_heal 20261213-08:57·存活探针 0.00s）——该 IP 现答 **web 层**（`GET /repos/…/jobs/…` → `301 Location: https://github.com/repos/…`·真 API 层无此行为）；真 DNS `api.github.com = 20.205.243.168`＝真 API 层（`--resolve` 直打 `GET /rate_limit` → 200·core 4982/5000）。本席全部取件走 `curl --resolve api.github.com:443:20.205.243.168` 绕钉，**未改 hosts**（写域外·host 侧债登记见 §8）。旧件 9B「Not Found」病根＝钉死错误层 IP 时点 API 端点 404。

**ask 点名首命令实跑输出（原样）**：
```
$ python -I -c 'import json; d=json.load(open(r"D:/ComplexAnalysis/attn/_tmp_checks_6c.json", encoding="utf-8")); print([(r.get("name"),r.get("status"),r.get("conclusion")) for r in d.get("check_runs",[])])' 2>/dev/null
[('selfheal', 'completed', 'success'), ('Self-test suite (Windows (local self-hosted))', 'completed', 'success'), ('Platform-sensitive roster watch (Windows)', 'completed', 'success'), ('Self-test suite (Linux)', 'completed', 'failure'), ('Platform-sensitive roster watch (Linux)', 'completed', 'success'), ('Self-test suite (macOS advisory)', 'completed', 'failure'), ('Self-test suite (Windows)', 'completed', 'failure')]
```

**三日志失败行解析（grep 原样·ask 第 (4) 项交付）**：
```
Linux   [75/81] t_tool_selftests           FAIL (rc=1)
Linux   [FAIL] tools/skill_query.py red: --selftest exited rc=1
Linux     File "/home/runner/work/rocqwash/rocqwash/tools/skill_query.py", line 732, in main
Linux       return 0 if run_selftest(md) else EXIT_SELFTEST_FAIL
Linux     File "…skill_query.py", line 151, in load_manifests → TypedFault: MANIFEST-DIR-MISSING
Linux   == summary: 75 pass / 1 failing / 5 skipped / 81 cases total ==
Linux   failing cases: t_tool_selftests
macOS   [87/93] t_tool_selftests FAIL (rc=1)   ← 同 traceback 链 :732→:534→:532→:151·同 TypedFault
Windows [75/81] t_tool_selftests FAIL (rc=1)   ← 同 traceback 链·路径 D:\a\…·同 TypedFault
```
三平台**唯一**红 case＝t_tool_selftests·唯一红工具＝tools/skill_query.py·唯一 typed 错＝MANIFEST-DIR-MISSING。macOS 附注（annotations 实取）：`mac advisory suite red … advisory, non-blocking`＋capacity 提示——advisory 性质，非阻塞面。

---

## §1 判据表（先铸·每判据带依据锚）

| # | 判据 | 依据锚 |
|---|---|---|
| C1 | **日志第一手优先**：hosted 败因判定唯一采信＝本次重取的三份 job 日志原文（traceback 链逐帧）＋commit 态代码行；推演仅作机制解释不作判定 | cw-ci-sop §3 分层判红（判读以域实测为准）＋§1·E 律 4（fail-loud）；mu-gap-verdict-20261210:70 冻结账「诊断亦候窗」＝本席解冻执行 |
| C2 | **单失败面锁定**：红必须归因到「唯一红 case＋唯一红工具＋typed 错」三元组，禁套件级噪声归因 | 三日志 summary 行（75/1/5·failing cases 恰一行）；cw-ci-sop §4 禁忌 10（绿判超配禁·失败要响——同构：红判也要响到点） |
| C3 | **环境差异判据**：一面 qualified 为 hosted 环境依赖，当且仅当 (a) 该依赖存在的面上过 (b) 该依赖缺席的全部面上红 (c) 依赖本体被机械点名（路径/缺席实体） | check 矩阵（local success × hosted 3 failure 同 head 同树）＋三 traceback 路径（/home/runner·/Users/runner·D:\a 皆无桌面路径）；mu-gap-verdict-20261210:70 冻结判读的兑现 |
| C4 | **候选排除须实证锚**：否决一个点名候选（python 版本/coqc 缺席/cwd）须引日志行或代码行，禁以「不像」了结 | cw-ci-sop §4 禁忌 13（未编译域外推判词禁——诊断域同构：未实证候选禁下否决词） |
| C5 | **修复不烧轮次**：下一次 push 必须一次携带 hosted 变绿所需全部修复；只推半截修复＝烧一轮 CI | cw-ci-sop §3 推前闸门四件套（禁把云端 CI 当探针烧轮次·E-STAGING-R67 播种镜像语义）；mu-gap-verdict-20261210:68「再红＝逐行新日志定位」的预算教训 |
| C6 | **桌面遮蔽律**：代码携带桌面绝对路径依赖时，桌面绿证不能背书 hosted 绿——模拟必须**移除依赖本体**再跑，禁默认依赖在场 | 本会话活证：staged 修复前后桌面 `--selftest` 双双 rc=0，而 hosted 三面同树红；faithful 模拟（file 字段改不存在路径）即现形 SOURCE-MISSING |
| C7 | **契约对称**：同一 fault 在一切调用路径（flag 形/子命令形）都须 typed 显形（typed rc＋JSON payload），禁一路 traceback 一路 typed | skill_query.py:765（子命令路 `_emit(fault.payload())` typed）对照 :731-732（flag 路**无包裹**）；实测：子命令缺目录 rc=7 typed JSON·flag 路（hosted）rc=1 traceback·模拟缺源 rc=5 typed |

## §2 逐项评估行（判据自然读出）

| 评估项 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | 读出 |
|---|---|---|---|---|---|---|---|---|
| **候选·python 版本差异**（ask 点名） | ✗ | — | ✗ | ✓否决有锚 | — | — | — | **否决**——套件在四面上都跑起来了（Linux/Windows 81 case·macOS 93 case·75+ pass），红点是 typed fault 不是版本错；traceback caret 标记（`~~~~^^`）本席桌面 Python 3.13 与 hosted 同形；日志零 SyntaxError/AttributeError/版本类错行 |
| **候选·coqc 缺席**（ask 点名） | ✗ | — | ✗ | ✓否决有锚 | — | — | — | **否决**——coqc 依赖面（t_extract_magic 唯一真依赖）在全部四面被 `ROCWASH_TESTS_EXCLUDE` 剔除（ci.yml matrix env＋selftest-local env 同表）；日志 5 个 SKIP＝canonical 环境件按契约 SKIP（log :427 列名 t_gate7_wrapper/t_quad8_check/t_gate6_born_wrapper/t_verify_gate6/t_lean_parity·rc=111）；t_tool_selftests 无 coqc 依赖 |
| **候选·manifests 路径**（ask 点名） | ✓ | ✓ | ✓三面齐 | — | — | ✓ | ✓ | **成立（双根）**——RC1 目录默认值：skill_query.py:88@6c36285 桌面绝对路径 `D:/ComplexAnalysis/rocqwash/docs/skill-manifests` → hosted 无 D:/ → `MANIFEST-DIR-MISSING`（三日志 typed 错逐字）＝**观测红根**；RC2 源钉：12/13 manifest `file` 字段钉 `C:/Users/Live/.zcode/skills/…` 绝对路径 → hosted 无 C:/Users → V1b-V4 经 `source_lines`(:190) 必爆 `SOURCE-MISSING`＝**潜伏红根**（faithful 模拟实测：manifests 在场＋源路径不存在 → V1 PASS parsed=13 后 typed SOURCE-MISSING rc=5） |
| **候选·cwd**（ask 点名） | ✗ | — | ✗ | ✓否决有锚 | — | — | — | **否决**——run_tests.sh 以 `dirname $0` 定位仓库根（cwd 无关）；hosted 日志 81 case 全数被发现并执行到 [81/81]（cwd 错件连 case 都枚举不出）；红点发生在 case 内部路径**绝对**读，与 cwd 正交 |
| **环境差异确认**（ask 前提复核） | ✓ | — | ✓ | — | — | ✓ | — | **成立**——三 hosted 工作区（`/home/runner/work/…`·`/Users/runner/work/…`·`D:\a\rocqwash\rocqwash`）皆缺两个桌面路径；桌面树两者俱在；local self-hosted 同树 success＝C3 (a)(b) 全合 |
| **谱系定位**（为何以前没红/换面） | ✓ | — | — | ✓ | — | — | — | **成立**——55dfbee/fd085d6 时代：flag 解析但未路由 → `print_help` rc=**2**（活探针实测）；6c36285 路由了 flag（红面 rc2→rc1 换脸）但路由后路径踩桌面绝对路径——红未除·换了脸。桌面侧（含 f53077d 提交文「五 routes smoke --selftest rc=0 x5」与本席 rc=0 探针）被 C6 遮蔽，误读为「已修毕」 |
| **staged 修复单独 sufficiency**（§3 Reading A vs B） | ✓ | — | — | — | ✓ | ✓ | — | **不成立**——工作树未提交 hunk 只修 RC1（`MANIFEST_DIR_DEFAULT` repo-relative·`source_path_of` 未动）；单独推它 → hosted manifests 在场后立即踩 RC2 的 SOURCE-MISSING（模拟实测 rc=5·flag 形即 rc=1 traceback）＝**烧一轮**（违 C5）。本席判读：RC1+RC2 必须同 commit |
| **count-guard live gate 嫌疑**（hosted 独有步） | ✓ | ✓ | — | ✓ | — | — | — | **否决为本轮红根·登记一项未知**——本轮三 job 的 count-guard 步因前步红**从未执行**（日志 步序：suite 步 exit 1 后续步跳过）；但同树同 commit 的 in-suite case `t_count_guard PASS`（Linux log [78/81]）→ 计数面在 6c36285 同步成功（mu-gap-verdict-20261210:68 根②已愈）→ 独立步红风险低。其独立步 verdict 在 6c36285 **日志不可知**（如实登记非填值） |

## §3 分歧两方并录（verbatim）＋机械合并

**Reading A（staged 修复已足够·工作树注释自述面）**——`git diff tools/skill_query.py` 新注释原样：
> `# Repo-relative: resolved from this file's own location so any checkout (hosted`
> `# CI included) finds the committed manifests; the dev-machine absolute path was`
> `# a hosted-environment landmine (MANIFEST-DIR-MISSING -> selftest rc1).`

配套实证：桌面 staged 树 `python -I tools/skill_query.py --selftest` → rc=0 `SELFTEST PASS (manifest_dir=D:\ComplexAnalysis\rocqwash\docs\skill-manifests)`（同路径·normpath 形）。

**Reading B（本席·源钉第二根未除）**——faithful 模拟原样输出（manifests 复制至临时目录·`file` 字段改写为不存在路径·子命令形实跑）：
```
rc = 5
PASS V1 roster-13 :: parsed=13 gaps=0
{
 "face": "skill_query",
 "error": "SOURCE-MISSING",
 "detail": { "source": "/nonexistent/skills/SKILL.md", "skill_id": "cw-ci-sop" }
}
```
代码锚：`source_path_of`(:142-143) 原样返回 `file` 字段；`ServeCache.source_lines`(:190-192) `os.path.isfile` 不成立即 `TypedFault("SOURCE-MISSING", …)`；run_selftest V1b(:547) `src = cache.source_lines(by_id[sid])` **无 try 包裹** → flag 形（t_tool_selftests 调用形）必为 traceback rc=1。

**机械合并（判据优先级序 C6∧C5 压 Reading A 的桌面绿证）**：Reading A 的桌面 rc=0 系 C6 遮蔽象（桌面两根俱在· hosted 两根俱缺）；Reading B 的模拟把 RC2 依赖本体移除后 V1 过而 V1b 爆＝RC2 独立成立。合并裁定：**RC1（观测根）＋RC2（潜伏根）双根同治·同 commit**；Reading A 作「RC1 修复件已铸」存照（其 hunk 本身正确·只是不完整）。无残余分歧。

## §4 结论（判据自然读出）

1. **观测根因（三平台 hosted 红·6c36285）**：6c36285 把顶层 `--selftest` flag 路由进 `run_selftest`（skill_query.py:730-732·3 插入），该路径 `args.manifest_dir` 不存在（`--manifest-dir` 只挂子命令 :705-707）→ getattr 落到 `MANIFEST_DIR_DEFAULT`＝**桌面绝对路径**（:88@6c36285）→ hosted 三工作区无 `D:/` → `load_manifests` raise `MANIFEST-DIR-MISSING`（:149-154·设计性 fail-loud 本身无过）→ flag 路无 TypedFault 包裹 → traceback rc=1 → t_tool_selftests 红（case 源 :144 以 flag 形调用）→ 套件 75/1/5 → job exit 1。**本地 self-hosted 同树绿＝桌面路径在桌面上存在（C3 环境差异确认·ask 前提成立）**。
2. **潜伏根因（同 push 必治）**：12/13 manifest `file` 字段钉桌面绝对路径 `C:/Users/Live/.zcode/skills/<id>/SKILL.md`——RC1 治后 hosted 立即在 V1b 踩 `SOURCE-MISSING`（模拟实测）。**只推 RC1 hunk＝烧一轮**。
3. **谱系**：55dfbee 红面＝同 case rc=2（flag 未路由→EXIT_USAGE·活探针实测）；6c36285 换脸未除红（rc1）。卡片 :68「CI 两根的终极修复」中根②（计数面 96 同步）确已愈（in-suite t_count_guard PASS@hosted 日志），根①（flag 路由）只完成了「路由」半件。
4. **候选裁决总表**：manifests 路径＝**成立（双根 RC1+RC2）**；python 版本／coqc 缺席／cwd＝**全数否决**（各带日志/代码/roster 实证锚·见 §2）；count-guard live gate＝非本轮红根（独立步 verdict 日志不可知·如实登记）。
5. **网络面旁案**：旧 9B「Not Found」与卡 :70 冻结账的 API 面堵塞，本轮定谳＝hosts 钉 `api.github.com=20.200.245.247` 错层（答 web 层 301）——存活探针（TCP/TLS 通）不验身份所致；真 API 层 `20.205.243.168` 可用。修复属 host 侧（见 §8），不属本仓 push。

## §5 下一次 push 修复序（谁先修·预期绿路·预推机械电池）

**修复包序（一 commit 三件·缺一烧轮次）**：

| 序 | 修复 | 内容 | 状态 |
|---|---|---|---|
| Fix A（先修·深根） | **RC2 源钉在树化** | ①13 份 skill 源 byte-identical 拷贝入树（建议 `docs/skill-sources/<skill_id>/SKILL.md`·md5 逐件核＝manifest 钉值）②12 份 manifest `file` 字段改 repo-relative 形 ③`source_path_of` 加 repo-root 解析（非绝对且 isfile 不成立时 join 仓库根·仓库根由 `__file__` 推导·与 staged hunk 同法） | 未铸（本席只裁定·不代铸） |
| Fix B（随行·已铸） | **RC1 目录默认 repo-relative** | 工作树在卷 hunk 原样带走（`MANIFEST_DIR_DEFAULT`＝`__file__` 推导） | 已由并发 lane 落盘·**未提交** |
| Fix C（随行·契约） | **flag 路 typed 包裹** | :731-732 的 `run_selftest(md)` 调用包 TypedFault handler（`_emit(fault.payload()); return fault.exit_code`）＝与子命令路 :765 同契——今后任何 manifest/source fault 显 typed rc（7/5）非 traceback rc=1 | 未铸（三行级） |

**序 rationale**：B 单独 → hosted 仍红于 SOURCE-MISSING（§3 模拟实测·违 C5）；A+B 无 C → 套件可绿但契约不对称（C7）留 traceback 尾巴；A+B+C 一轮绿。

**预期绿路（逐锚预测·非实测——实测须真 push·本席零 push）**：push → 新指纹（tools/skill_query.py＋manifests＋新增 docs/skill-sources/ 全在 blob 列表 → FP 变 → 四面强制 FULL）→ run_tests.sh 全谱 → t_tool_selftests → skill_query `--selftest` → `load_manifests`（在树 13 manifest）parsed=13 gaps=0 → V1 PASS → 源经 repo-relative 解析读在树拷贝 → read-time md5 ＝ manifest 钉值（byte-identical 前提）→ V2-V8 PASS → `SELFTEST PASS` → case PASS → Linux/Windows 81·macOS 93 全绿 → **count-guard live gate 步首次可达**（in-suite case 已 PASS@同树 → 预期 rc0）→ 指纹缓存落 → 后续 push 走 ANCHORS 档。

**预推机械电池（全本地·零 CI 烧·铸造席执行清单）**：
1. md5 13/13：`python -I` hashlib 逐件核「在树源拷贝 ＝ manifest 钉值」（不齐禁推）。
2. flag 路 rc0：`python -I tools/skill_query.py --selftest`（桌面）。
3. hosted-faithful sim（正形·本席模拟的 post-fix 版）：manifest 副本 `file` 字段填 repo-relative 形、自**外部 cwd**实跑 → `SELFTEST PASS`（证 `__file__` 推导零 D:/·C:/ 依赖）。
4. 缺源 typed 面：`file` → 不存在路径 → 子命令形 typed `SOURCE-MISSING` rc=5·零 traceback；flag 形经 Fix C 后同 typed。
5. case 级：`ROCWASH_TESTS_ONLY=t_tool_selftests bash tests/run_tests.sh` rc0。
6. 双闸：`python -I tools/count_guard.py --repo .` rc0＋doc_lint VERDICT consistent（f53077d 教训：路由计数面联动·本轮不动 route/tool 数·预期零联动）。

**逐修复的 test/fix/risk 三栏（ask 第 (2) 项归位）**：
- RC1：test＝三日志 traceback（:732→:151→MANIFEST-DIR-MISSING）＋代码 :88；fix＝provision（repo-relative 默认·B hunk 现成）；risk＝桌面零行为变（同目录 normpath 形·实测 rc0）。
- RC2：test＝faithful 模拟 rc=5 SOURCE-MISSING＋:190-192/:142-143 代码锚；fix＝provision（源在树＋repo-relative 钉·单形正本·禁双路径 fallback 并存漂移）；risk＝源拷贝漂移债（桌面 skill 演进须重钉——再生管线属主登记 §8）。
- flag typed 契约：test＝hosted 日志 rc=1 traceback vs 子命令模拟 rc=7/5 typed 的不对称实测；fix＝skip-honest 类（C7 契约对称·非绿路必需·契约必需）；risk＝三行级·零消费面变。

## §6 机检账（全部本席实跑·命令与输出原样）

1. ask 首命令：见 §0（7 元组输出）。
2. 日志重取：`curl -sL --resolve api.github.com:443:20.205.243.168 -H "Authorization: token $PAT" …/actions/jobs/150730361447/logs` → HTTP=200 SIZE=37406（另两 job 同法·200/35686·200/37737·Windows 件第一次 curl 000 瞬断·重试一次 200·退避 3s）；命名路径 `_tmp_linux6c_log.txt` 已回写 9B→37,406 B。
3. 失败行解析：三日志 grep（输出见 §0 末·逐字）＋annotations 三面实取（Linux 2·macOS 3·Windows 2·词面见 §2/§0）。
4. 代码/roster 实读：`git show 6c36285:{ci.yml,mac-verify.yml,tools/skill_query.py,tests/run_tests.sh,tests/test_tool_selftests.py}`＋`git diff 55dfbee 6c36285`（恰 3 插入）＋`git ls-tree 6c36285 docs/skill-manifests/`（13 件）。
5. 活探针三发：55dfbee flag 形 rc=**2**（print_help）；现树 flag 形 rc=**0**（SELFTEST PASS）；子命令缺目录 rc=**7** typed JSON。
6. faithful 模拟一发（RC2 定谳）：临时目录 manifest 副本＋`file` 改不存在路径 → `rc=5·PASS V1 roster-13 parsed=13 后 TypedFault: SOURCE-MISSING (cw-ci-sop)`。
7. md5 实算：§0 表五值（python -I hashlib）。
8. **未跑（如实）**：真 push 后的 hosted 复跑（零 push 纪律）；§5 绿路为锚定预测非实测。

## §7 PRM 反馈律登记

本席本波**零 PRM/MCP 面调用**（未触发任何 `mcp__rocqwash__*` 工具；cw-ci-sop 系 Skill 装载非 PRM 面）→ 零反馈行随卷回流（如实登记·非跳过）。

## §8 遗留与边界（如实）

- **hosts 钉层病未修**：`api.github.com=20.200.245.247`（web 层 301）仍在 hosts（本席写域外·未动）；net_heal/hosts-watch 的钉探针只验存活不验身份——建议钉前加身份探针（`GET /rate_limit` 须返 JSON）。修法属 host 侧工具面。
- **count-guard live gate 独立步**在 6c36285 三 hosted job 的 verdict：日志不可知（前步红致跳过）——本席不填值；绿路预测已含其预期 rc0 与依据。
- **并发 lane provenance**：工作树 RC1 hunk 系本会话进行中由他 lane 落盘（`git status` 先后两读异动实证）——本席未 attribution 到具体席位·只登记异动事实与 hunk 内容。
- **coq-toy-replacement.json** 顶层无 `skill_id` 键（envelope 形·normalize_manifest 消解·两端 V1 parsed=13 一致）——按设计读·非缺陷面；本席未穷尽其 envelope 语义（如实）。
- **源拷贝漂移再生管线属主**（桌面 skill 演进 → manifest＋拷贝重钉）未定名——Fix A 落地时须随 commit 文登记再生命令口径，否则漂移债即生。
- **本席不做的事**：不改仓库任何 tracked 字节（分析只读·工作树 hunk 系他 lane 所留）；不 push·不 rerun CI；不代铸 Fix A/C 代码（裁定席职守·配方已给足）。

## §9 第零步 typed 面

- skillsLoaded＝["cw-ci-sop"]（Skill 工具实载·§R 生命周期/§3 推前闸门/§4 禁忌 10·13 在判据引用）
- cardsRead＝["mu-gap-verdict-20261210"]（:68/:70 两段直接裁定本席任务面）
- standards＝"cw-ci-sop：日志第一手＋单失败面锁定＋候选排除实证锚＋修复不烧轮次＋桌面遮蔽律＋契约对称；mu-gap-verdict-20261210:70 hosted 诊断冻结账本席解冻"
