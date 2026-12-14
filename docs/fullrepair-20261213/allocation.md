# fullrepair-20261213 · 37 项落座对账表（全波对账基准）

> **席**：E11（low-debt 席·deep-check 职）·**波**：任务协调系统全量修复波 fullrepair-20261213
> **本表职分**：①复核 12 席分片无文件双主（grep 全清单）②37 项（甲8乙15丙7丁7）逐项落座对账（finding→seat→fixed/deferred）③边界明示（明示 defer 项：丁6 insteadOf 候用户裁·丁4 rwf spawn 原语归 E12 设计席·丁1 worktree 隔离归 E12 设计席）。
> **本席禁改代码**（工单明令）——本表为文档对账面·零代码改动·零 commit/push（owner 波尾统一 PR）。
> **版本**：v0.9 落座基线（2026-12-14 01:3x +0800 读数）·**在飞快照律**：本波 receipt 陆续落盘中（撰写时已落 E1/E2/E5/E8/E9 共 5 席）；本表按「已证（receipt/代码锚）必录·未证（在飞/未落）如实标候」维护·禁凑。

---

## §0 正本状况声明（诚实律·先说清数从哪来）

**37 项工单正本（甲8乙15丙7丁7 的逐项题面）未在盘面找到。** 本席在落表前搜查过（均实际执行）：

| 搜查面 | 命令/动作 | 结果 |
|---|---|---|
| 仓内全量 | `grep -rn "fullrepair" --exclude-dir=.git ... .`（rocqwash 根） | 仅：receipts/E9.json、designs/×2、engine/plugins/push_gate.py、push_gate_distributed.py（代码内 item 1/2/3 标记） |
| 仓内 md/json/py | `grep -rn "[甲乙丙丁][0-9]" --include="*.md" ... .` | 仅 designs 两文件内 丁1/丁4 引用 |
| 波目录 | `find docs/fullrepair-20261213 -type f` | 仅 designs×2 + receipts（陆续落盘） |
| 跨线资产镜像 | `attn/跨线资产/分析与工单/docs/fullrepair-20261213/` | designs×2 + receipts 同步镜像·无工单 |
| attn 全区 | `grep -rln "fullrepair" attn --include=*.md/*.txt/*.dwf.ts` | 仅镜像四件（同上） |
| 任务包/工作流 | attn/10-任务包-外发·workorders·OUT·Live_harness·Live_GLM·infra·knowledge | 无 fullrepair 波包（`_fix_skillmerge_20261213`＝昨日 skill_query 红链波·另一波） |
| 工作流宿主 | `C:/Users/Live/.zcode/{workspace,v2,tmp}`·`workflow-artifacts`（14 个 dwfrun） | 无本波工件 |
| 排程卷 | `跨线资产/分析与工单/排程-分工原则与在飞全景-20261213.md` | 数学线（ZT/ZB 包）·非本波 |

**推论与义务**：题面正本在波主（dispatcher）处（各席 ask 为其分片逐字）。故本表 §3 落座池按「已证必录」收全部已证 finding；**37 槽位与池项的对号**（哪条池项＝甲几/乙几）候波主落盘正本后钉定——**在正本落盘前，本表禁并禁凑，任何「37/37 落座」的宣称都不成立**。已请波主将工单正本落盘（§4 BLK-0）。

计数框架 **37＝甲8＋乙15＋丙7＋丁7** 取自本席 ask（派发材料逐字）。

---

## §1 证据源清单（本表每行可回溯）

| 源 | 形 | 读点 |
|---|---|---|
| S-ASK | 本席 ask（派发材料） | 席位分片（E2/E4/E5/E8/E12 grant）·37 框架计数·丁1/丁4/丁6 边界·工单律 v0.6②③·JSONL 律·零 commit |
| S-R1 | receipts/E1.json（E1-engine-core·落盘 01:30） | files_owned 2·fixed 5·deferred 3·battery 4·blockers 1 |
| S-R2 | receipts/E2.json（E2-gates·落盘 01:24） | files_owned 2·fixed 4（代码内 item 1-4 标记）·deferred 0·battery 4·blockers 1 |
| S-R5 | receipts/E5.json（E5-skill-query·落盘 01:31） | files_owned 2·fixed 11·deferred 1·battery 9·blockers 4 |
| S-R8 | receipts/E8.json（E8-counts-docs·落盘 01:29） | files_owned 5·fixed 10·deferred 2·battery 6·blockers 4 |
| S-R9 | receipts/E9.json（E9-doc-lint·落盘 01:02） | files_owned 7·fixed 12 行态·deferred 1·battery 17·blockers 4 |
| S-D1 | designs/worktree-isolation-v1.md（E12·v1.0） | 丁1 设计正本（「zero engine code (work order 丁1 scope)」:161） |
| S-D2 | designs/rwf-fanout-primitive-v1.md（E12·v1.0） | 丁4 设计正本（「(丁4 scope)」:17·实现诚实 deferred §7） |
| S-CODE | 在盘代码锚 | push_gate.py:6/:29/:52/:104/:156/:189；push_gate_distributed.py:28/:670/:692/:756；task_intake.py:192/:655（本席实读） |
| S-SM | attn/_fix_skillmerge_20261213/SHARED-SKILLMERGE-20261213.md §2 | insteadOf 桥不匹配 cred 前缀·B-5/§五.10 正形（丁6 题面唯一在盘近源） |
| S-GIT | `git log --oneline -12`·`git status --porcelain`·`git diff --stat HEAD` | 在飞面清单·在飞 diff 规模 |

## §2 席位分片全清单与双主核查（grep 全清单）

### §2.1 已证分片表（receipt/ask/design 三源并集·截至 01:31）

| 席 | 已证 files_owned | 源 | 状态 |
|---|---|---|---|
| E1-engine-core | engine/rwf_run.py·engine/rwf_spec.py | receipt:E1 | 已落 |
| E2-gates | engine/plugins/push_gate.py·engine/plugins/push_gate_distributed.py | receipt:E2＋ask grant（push_gate.py 归 E2） | 已落·两源一致 |
| E4（低债散件席） | 未落 receipt·题面＝「zcode_bridge 之外的低债散件」（ask 逐字）·若与 E4 冲突以 E4 为主 | ask | **候 receipt** |
| E5-skill-query | tools/skill_query.py·docs/frozen-head-v2.md | receipt:E5＋ask grant（skill_query.py 归 E5） | 已落·一致 |
| E6（orchestrator 席） | engine/orchestrator/rwf_orchestrator.py（经 E1 receipt blocker 点名移交） | receipt:E1 blockers[0] | **候 receipt** |
| E8-counts-docs | README.md·README-cw.md·docs/CAPABILITY-INDEX.md·docs/skillmcp-derivations/decision.json·docs/task-coordination-ci-embedding.md（ask grant 另点名 docs/ci-gate-crosswalk 锚与 CI 嵌入对账） | receipt:E8＋ask grant | 已落·一致 |
| E9-doc-lint | docs/skill-sources/×3 SKILL.md·docs/skill-manifests/×3.json·cw.sh | receipt:E9 | 已落 |
| E11（本席） | docs/fullrepair-20261213/allocation.md·docs/fullrepair-20261213/receipts/E11.json·禁改代码 | ask | 本表 |
| E12（设计席） | docs/fullrepair-20261213/designs/worktree-isolation-v1.md（丁1）·designs/rwf-fanout-primitive-v1.md（丁4） | design 文件头 self-署名 seat E12 | 设计面已落·receipt 候 |
| E3 / E7 / E10 | 未落 receipt·未获任何已证 grant | — | **候 receipt** |

### §2.2 双主核查（本席职分①·实跑）

命令（python -I·路径全走 argv·脚本在波外 TEMP）：

```
python -I <TEMP>/e11_deepcheck/check_dualown.py \
  <repo>/docs/fullrepair-20261213/receipts <repo>/docs/fullrepair-20261213/designs
```

读数（rc=0·full 输出存 TEMP/e11_deepcheck/dualown_run1.txt）：
- 扫描 receipts=5 designs=2·授权文件 16 面。
- **跨席双主：0**（NO-DUAL-OWNERSHIP among attested grants）。
- 同席多源一致钉：3（push_gate.py·push_gate_distributed.py＝E2［ask＋receipt 两源同席］；task-coordination-ci-embedding.md＝E8［ask＋receipt 两源同席］）——一致非冲突。
- E8/E9 交界（README-cw.md）＝**行内分工**非双主：E8 owns count 行（:1/:26-27/:448）·E9 owns flag 行（receipt E8 `e9_interface` 块自证「no conflict observed」）。
- **边界注记**：cw.sh 系 E9 所权·但 E8 battery 窗内观测到该文件 97→101 routes 在飞漂移（E9 自己的路由四插）＋tools/mcp_server.py(-911)/prm_ledger.py(-337)/prm_route.py(-1231)/task_intake.py/task_ledger.py/tools/evolve.py/rwf_run.py(rwf_run 已归 E1)/t_mcp_face.py 等在飞改（E9 blockers[1]·E8 blockers[1] 各自如实上报）——在飞归属候各席 receipt 落齐后并入 §2.1 复核（本表落座时点 5/12·复核义务留 §5）。

## §3 逐项落座对账

### §3.1 丁组边界（ask 明示 defer·三行正本）

| 项 | 题面（ask 逐字） | 落座 | 预期修复形 | 状态 | 在盘证据 |
|---|---|---|---|---|---|
| 丁1 | worktree 隔离 | **E12 设计席** | 设计面（本波零引擎代码·工单 scope 明令） | **fixed-as-design**（实现按工单 deferred） | designs/worktree-isolation-v1.md 全文·:161「Design face only this wave — zero engine code (work order 丁1 scope)」·§7 采纳条款 10 条 |
| 丁4 | rwf spawn 原语 | **E12 设计席** | 设计面（甲·工单 fanout 块声明式／乙·host 协作钉式两形；本波零引擎代码） | **fixed-as-design**（实现诚实 deferred·其 §7） | designs/rwf-fanout-primitive-v1.md :17「Zero engine code in this wave by work order (丁4 scope) — implementation is honestly deferred (§7)」 |
| 丁6 | insteadOf | **候用户裁** | deferred（用户裁前禁动） | **deferred** | ask 逐字；近源 S-SM §2「git 协议面 cred-embedded 绕桥（insteadOf 桥不匹配 cred 前缀·B-5/§五.10 正形）」 |
| 丁2/丁3/丁5/丁7 | 题面在波主正本·未落盘 | 候落座 | — | **候** | §0 搜查记录（禁凑） |

### §3.2 落座池（已证 finding 逐项·receipt 序）

**E1-engine-core（receipt:E1·fixed 5）**

| # | finding | 预期修复形（已落形） | 状态 | 证据 |
|---|---|---|---|---|
| E1-f1 | JSONL 追加写 CRLF 字节面漂移 | 全部 JSONL 追加写补 `newline="\n"`（JSONL 律） | fixed | engine/rwf_run.py:393/:537·engine/rwf_spec.py:606-610/:703/:740；battery rwf_run v02/v07·rwf_spec v13 rc=0 |
| E1-f2 | gate 子进程 cwd 死代码（`_spec_path` 键零写入） | `_run_gate` 显式 `spec_dir` 参·cwd=spec 所在目录 | fixed | engine/rwf_run.py:647-665/:1210-1212；新向量 v13 |
| E1-f3 | spec 严查但 runner 不认的四保留字段空头担保 | receipt 第 8 节 reserved-not-enforced 表＋消费点注释（禁静默） | fixed（标注形） | engine/rwf_run.py:1020-1032/:1146-1147/:1170-1172/:1242-1244 |
| E1-f4 | journal 尾半行截断无恢复 | `_journal_quarantine_tail` 隔离＋recover_tail 双模＋具名红 RW-C7-JOURNAL-TAIL-TRUNCATED＋resume 续 | fixed | engine/rwf_run.py:275-352/:1106-1124/:924-928；v14/v15 |
| E1-f5 | `--journal --step-id` 死参数（run() 零消费） | 修复面在 rwf_orchestrator.py（E6 席所权）·接口约定交 E6 | **blocked→E6** | receipt:E1 blockers[0]（:1019/:1466/settle:1039-1043·单点修法随附） |

E1-deferred（3·如实）：①validator 面 `_journal_rows` 同型恢复（工单定界 runner 面·不越界）②四保留字段 enforcement 本体（产品决定·标注已落·不凑）③route.log 纯文本非 JSONL 律面外不动（诚实不动）。

**E2-gates（receipt:E2·代码内 item 1-4 标记与 receipt 对应）**

| # | finding | 预期修复形（已落形） | 状态 | 证据 |
|---|---|---|---|---|
| E2-f1（item 1） | 分布式闸 back-off 删除 TypeError 崩＋裸 traceback | `_delete_ref` 补 expect CAS 形参＋post-delete 重扫＋main 包 GateError(5) | fixed | push_gate_distributed.py:302-328/:441/:752-761（:692/:756 代码内标记）；v16 向量＋注入负证 rc=5 |
| E2-f2（item 2） | 本地闸锁可被静默清场／多 clone 不互见／worktree .git 文件裸崩 | remote-URL 键 tempdir 锁＋O_CREAT\|O_EXCL 原子 claim＋坏锁 rc=4 fail-loud＋rev-parse --git-dir 穿透 | fixed | push_gate.py:100-118/:135-138/:153-186/:188-213/:238-283（:29/:52/:104/:156/:189 代码内标记）；v2/v6b/v9/v10/v11 |
| E2-f3（item 3） | PR push 绕闸豁免（silent bypass） | 双闸 ref_kind 协议（--ref-kind 必填·verify mismatch rc=3·schema /1→/2 兼容） | fixed | push_gate.py:6/:238-283/:301-323/:437-455·push_gate_distributed.py:28/:270-276/:358-359/:670/:731-746；v5/v14/v15 |
| E2-f4（item 4） | 账册/锁体写未补 newline="\n" | JSONL 律补齐 | fixed | push_gate.py:149/:199/:213·push_gate_distributed.py:168 |
| E2-b1 | 合同文档与实现面漂移（docs/push-gate-distributed.md 钉 v0.1/schema /1/无 --ref-kind/ver v1） | 文档重钉（v0.2·/2 八行·API 面·ver v2） | **blocked**（非 E2 所权·交波主派） | receipt:E2 blockers[0] |

**E5-skill-query（receipt:E5·fixed 11）**

| # | finding | 预期修复形（已落形） | 状态 | 证据 |
|---|---|---|---|---|
| E5-f1 | selftest V2 半咬（只测 qex[0]／交集即过） | 全 59 条 curated 例全咬闸（want⊆got）＋want-miss fail-loud | fixed | tools/skill_query.py:617-636 |
| E5-f2 | --lines<1 静默零行/削尾 | USAGE-FAULT rc2 | fixed | tools/skill_query.py:413-422 |
| E5-f3a | 不可达死分叉 | 删除（not-cmd 卫哨后必为四子命令） | fixed | tools/skill_query.py:963-967 |
| E5-f3b | V7 只轮 1 家 | 全 13 家 md5 污染副本逐 probe（MANIFEST-STALE-never-served-x13） | fixed | tools/skill_query.py:704-748 |
| E5-f4a | _REPO_ROOT abspath 非 realpath（符号链接别名） | realpath 替换 | fixed | tools/skill_query.py:99-105 |
| E5-f4b | source 解析 cwd 敏感／悬空绝对钉静默 | 仓根先行＋cwd 单回退＋总缺失 typed SOURCE-MISSING（rc5 族） | fixed | tools/skill_query.py:156-182 |
| E5-f4c/d | V9/V10 新向量（双缺失相对钉·悬空/真件绝对钉） | fail-loud 机检面 | fixed | tools/skill_query.py:752-838 |
| E5-f5b | frozen-head S 锚无机检 | V11 13 条 S 行逐行咬合向量 | fixed | tools/skill_query.py:841-901 |
| E5-f6 | `_check` 失败恒印 PASS（账面相抵形） | PASS/FAIL 随判定翻转 | fixed | tools/skill_query.py:555-560 |
| E5-f7 | frozen-head-v2.md Keys 行仍钉机面 C:/Users | 改仓内正典形 docs/skill-sources/＋账目同步 | fixed | docs/frozen-head-v2.md:11/:38/:57-59/:70 |
| E5-f8 | docstring 与新闸不同步 | 模块 doc 四处同步 | fixed | tools/skill_query.py:20-27/:40-43/:46-53/:560-594 |
| E5-d1 | V2 全咬后 6/59 curated 例红 | **deferred**——根因全在 manifest 面（非 E5 写域）·逐例机检证据随 receipt（4 半咬 frac 0.2-0.44·2 全灭其一 expect 漏 s02）·manifest 席重 curate 后 E5 selftest 即自愈 rc0；降杠≤0.2＝凑·禁 | deferred | receipt:E5 deferred[0]·blockers[0] |
| E5-b2/3/4 | 波内三 SKILL md5 同步变更（他席正典化）·工单 54 vs 实测 59·锚行号 :8→:11 勘误 | 如实登记 | blockers | receipt:E5 blockers[1-3] |

**E8-counts-docs（receipt:E8·fixed 10）**

| # | finding | 预期修复形（已落形） | 状态 | 证据 |
|---|---|---|---|---|
| E8-f1 | README.md:320 计数陈旧 90/93 | 94/97（盘面实测 97=94 commits＋3 untracked） | fixed | README.md:320 |
| E8-f2 | CAPABILITY-INDEX.md:34 tree row 93 | 97＋dated 测量链（历史行留锚不静默改写） | fixed | docs/CAPABILITY-INDEX.md:34 |
| E8-f3 | README-cw.md:1 未决 merge markers＋标题计数陈旧 | 解冲突（两侧字节同）＋101 routes over 99 tools | fixed | README-cw.md:1（markers grep rc 验零） |
| E8-f4 | README-cw.md:26-27 targets 面 97/95 | 101 routes onto 99 targets（101=99+2 alias 保形） | fixed | README-cw.md:26-27 |
| E8-f5 | README-cw.md:448 契约回声计数 | 同步 101/99 | fixed | README-cw.md:448 |
| E8-f6 | decision.json:139 count_guard 「6/6 PASS」无运行实录（无运行不判绿律） | 依实测重写账目（修前 rc=1 red=4 一并录） | fixed | docs/skillmcp-derivations/decision.json:139 |
| E8-f7 | decision.json:128 pilot battery 项误作 run record | 标注 precondition spec（非 run） | fixed | decision.json:128 |
| E8-f8 | ci-embedding.md:4 锚 docs/ci-gate-crosswalk-v2.md 不存在 | 改指实存 docs/ci-gate-crosswalk.json（读 JSON 头验身份） | fixed | docs/task-coordination-ci-embedding.md:4 |
| E8-f9 | ci-embedding.md:153 版本兼容条未明示嵌入现势 | 逐字「CI workflow 嵌入不在本轮范围·现为零嵌入」（.github/workflows 四件 grep rc=1 实证） | fixed | ci-embedding.md:153 |
| E8-f10 | ci-embedding.md:155 「就位后」时态错（crosswalk 已在） | 改已就位形 | fixed | ci-embedding.md:155 |
| E8-d1 | doc_lint VERDICT consistent 未达（rc=1） | **deferred**——两漂移文件均在 E8 所权外（见 E9-d1/E12-b1） | deferred | receipt:E8 deferred[0] |
| E8-d2 | t_count_guard 独立用例未跑 | 如实登记（guard 主检＋内嵌 selftest 已全量跑） | deferred（诚实登记） | receipt:E8 deferred[1] |
| E8-b3 | ci-embedding zh 镜像 :11 仍钉 v2 锚 | 镜像所属席同步 | blocked（所有权外交波主） | receipt:E8 blockers[2] |
| E8-b4 | count_faces_gen lane 工具未落（untracked）而其计数面已被 E8 手闭 | 波主裁：落或撤该 lane 工具 | blocked | receipt:E8 blockers[3] |

**E9-doc-lint（receipt:E9·摘要形）**

| # | finding | 预期修复形（已落形） | 状态 | 证据 |
|---|---|---|---|---|
| E9-f1 | 幻影旗标 ×9（--file×4·--resolve×5·net-ops/ci-sop/dispatch 三 SKILL） | 引注改指真实面（curl 层 resolve／自指改写）·词面级 drift=0 | fixed | docs/skill-sources/rocqwash-net-ops/SKILL.md:30/:80/:82/:84/:86·cw-ci-sop/SKILL.md:23·cw-dispatch-protocol/SKILL.md:125；CN 正本 :41-:62 同义词面未动＝ownerless 诚实 unresolved（如实注记） |
| E9-f2 | cw.sh 四工具无路由＋title 计数陈旧 (32 tools) | 四路由插入（usage 旗标逐字取 --help）＋(99 tools) | fixed | cw.sh:166-173/:426-433/:583-586/:721-724/:272；四路由 --selftest rc=0 ×4 |
| E9-f3 | 三 manifest md5 重钉（源变更后） | hashlib 重算外科式两行 | fixed | docs/skill-manifests/×3.json；skill_query --selftest rc=0 |
| E9-d1 | docs/evolve-draft-cycle9-20261212.md:50/:54 幻影 --gate-ledger-dir | **deferred**（非 E9 所权）——真实面＝tools/evolve.py·turnkey 替换文案已附 | deferred→波主派 | receipt:E9 deferred[0]＋blockers[0]（与 E8-b1 同指·跨席互证） |
| E9-b2/3/4 | cw.sh 他席并发写（已退回素版·咬合未破）·README-cw 计数交 E8（E8 已闭=f3/f4）·README/CAPABILITY 计数漂移（E8 已闭=f1/f2） | 已由界面/handoff 收口 | 已闭/移交完毕 | receipt:E9 blockers[1-3]＋receipt:E8 对应行 |

**E12-设计席（design faces·receipt 候）**

| # | finding | 预期修复形（已落形） | 状态 | 证据 |
|---|---|---|---|---|
| E12-丁1 | worktree 隔离（共享树三害：EOL 翻搅 91ba993／暂存混交／脏树 harvest 30eaf61） | per-lane `git worktree` 协议＋push-gate v2 `worktree:` 键（spec addendum）＋收口合并序 7 步＋c1-c5 机械自检 | fixed-as-design（实现 deferred·工单 scope） | designs/worktree-isolation-v1.md §1-§8 |
| E12-丁4 | rwf 无 fanout 原语（1.4r1 判席群全 host 侧手作） | 甲·工单 fanout 块声明式／乙·host 协作钉式·cast-manifest schema·join/coverage 断言 | fixed-as-design（实现 deferred §7·工单 scope） | designs/rwf-fanout-primitive-v1.md §1-§8 |
| E12-b1 | worktree-isolation-v1.md:227 幻影 `--porcelain`（vs tools/registry_audit.py 实发旗标） | E12 本席自修其设计文件（doc_lint 漂移源之一） | **blocked**（E8 doc_lint 实证·所有权即 E12） | receipt:E8 blockers[0] 后半＋本席实读 :227 |

**代码在证（receipt 未落·在飞席）**

| # | finding | 预期修复形 | 状态 | 证据 |
|---|---|---|---|---|
| C-f1 | task_intake 机钉默认 index 路径（路径律 v0.6③·90fac64 事故族） | 默认路径移除·`--index > env ROCWASH_TASK_INTAKE_INDEX > usage fault`；:655 具名注记 | fixed（代码在证）·**落座候 receipt** | engine/plugins/task_intake.py:192/:195-199/:649-657（本席实读） |
| C-p1 | task_ledger.py(+222)/tools/evolve.py(+256)/tools/mcp_server.py(-911)/prm_ledger.py(-337)/prm_route.py(-1231)/tests/t_mcp_face.py(-364)/docs/mcp.md/README.zh.md 等在飞面 | — | **候 receipt**（E9 blockers[1]/E8 blockers[1] 各自上报在飞·归属禁本席代猜） | `git diff --stat HEAD`（本席实跑·27 files ±1246/3061） |

### §3.3 37 槽框架对账（禁凑声明·数字＝check_alloc.py 机械读数）

- 框架：**37＝甲8＋乙15＋丙7＋丁7**（ask 逐字·check A1 验 8+15+7+7==37 rc=0）。
- 丁组 7 槽：**3 槽已钉**（丁1/丁4/丁6）＋4 槽候正本。
- 甲/乙/丙 30 槽：**槽位对号 0/30**——正本未落盘（§0）·落座池条目**禁代钉槽号**。池项与槽位的映射唯待：①波主落盘工单正本，或②各席 receipt 齐后由波主/后继对账席钉定。
- **池机械读数（check_alloc.py A4·口径：§3.2 表行按行首 `| En-f/-b/-d` 计·E1 deferred 三条为散文条目另计）**：census 命中 38 行（fixed 形 34·非 fixed 形 4＝E1-f5 blocked／E12-b1 blocked／C-p1 候／E2-f2 乃检查器 `｜` 转义切分伪读·grep :109-:112 实证四行全 fixed，故 fixed 形实 35）＋表尾 deferred/blocked/已闭行 9（E2-b1·E5-d1·E5-b·E8-d1·E8-d2·E8-b3·E8-b4·E9-d1·E9-b）＋E1 deferred 散文 3 条＝**池共 50 条目（fixed 形 35·deferred/blocked/已闭/候 15）**。
- **本表不宣称 37/37 落座**；当前可证收口度＝receipt 5/12 席＋设计面 2/2＋明示 defer 边界 3/3。

## §4 blockers 汇总（交波主裁决·本席无权面）

| # | 事项 | 派向 |
|---|---|---|
| BLK-0 | 37 项工单正本（甲8乙15丙7丁7 题面）落盘 docs/fullrepair-20261213/（本表 §0 搜查全空）——落盘后本表 v1.0 即钉槽号 | 波主 |
| BLK-1 | E1-f5 `--journal --step-id` 死参数（rwf_orchestrator.py:1019/:1466·修法单点随附） | E6（其 receipt 候落） |
| BLK-2 | E2-b1 docs/push-gate-distributed.md 合同重钉（v0.2/schema /2/--ref-kind/ver v2） | 文档面所属席（波主派·现无席自认） |
| BLK-3 | E9-d1/E8-b1 docs/evolve-draft-cycle9-20261212.md:50/:54（两席同指·turnkey 文案在 E9 receipt） | 波主派（该文件所属席） |
| BLK-4 | E12-b1 worktree-isolation-v1.md:227 幻影 --porcelain（E12 自面） | E12 |
| BLK-5 | E8-b3 ci-embedding zh 镜像 :11 同步 | 镜像所属席 |
| BLK-6 | E8-b4 tools/count_faces_gen.py untracked lane 工具：落或撤 | 波主 |
| BLK-7 | E5-d1 6 条 curated 例 manifest 面（cw-deep-mining [0][3]·cw-paper-sop [0][1][2]·cw-wf-dispatch [2]·逐例机检证据在 receipt） | manifest 席 |
| BLK-8 | 丁6 insteadOf（候用户裁·波主勿代裁） | **用户** |

## §5 电池与核查记录（本席面内·实跑）

见 receipts/E11.json battery 块（cmd＋rc 全录）：双主核查（rc=0）·对账表结构核查（rc）·三丁锚 grep（rc）·本 receipt JSON 有效性（rc）。复核义务：receipts 落齐（12/12）后重跑 §2.2 并出 v1.0（槽号钉定版）。
