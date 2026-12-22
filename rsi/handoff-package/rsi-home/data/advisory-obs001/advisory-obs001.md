# advisory-obs001（apply1 建议书席·零推送零仓写）· SETCI-RSI-OBS-001 · 2026-12-17

> **定位**：本建议书在判定席 admitted 前提下产出（工单门 `wf-setci-rsi-obs-001.dwf.ts:109` `oj.admitted===true` 已过·判定行见 `findings/_oj-obs001.md:3`）。四节：§1 cand-002 判定读数／§2 对 4297fe2 修复的炉实证背书（供 FIXG5 收口引用·非替代）／§3 cand-003 pending 盘点／§4 下轮候选建议。本席零自设评判：一切判定读数转引在案席面并逐条注明出处；keep/discard 终裁权在波主（依附 PRM·contract.json:74）。

## 判定行

**判定：cand-002 对答案 4/4 命中（3 逐字＋1 语义变体）·label=true·PRM 五点链 admitted（score agreement=1.0·false_green=0 → route spot-check → ledger id=PRM-SETCI-RSI-OBS-001-SETCI-RSI-OBS-00-80afa87b → --state 复读 admitted）→ keep 方向成立（终裁权在波主）；4297fe2 修复经 #76 红→#77 绿同位对照炉证成立（背书 FIXG5 收口·非替代）；cand-003 pending（合格炉未现·expires 2026-12-24 scored-or-expired）；cand-001 deferred 留痕。**

---

## §1 cand-002 判定读数

候选卡 `candidates/cand-002-gate5-selfhit-77.json:9-12`（target=furnace 49815017981·observable=gate5 CONTROL-SELF-HIT-PASS 无 CONTROL-ABSENT＋run success＋gate7 我方 5 件 0/0·expires=2026-12-24 未过期）。

### 1.1 对答案命中表（转引 `findings/watch-obs-77.md:33-40`·watch 席逐行实测）

| # | 预测项 | #77 实测 | 判 |
|---|---|---|---|
| 1 | run conclusion success | completed success（runs API） | ✅逐字 |
| 2 | gate5 步报 CONTROL-SELF-HIT-PASS | 字面 0 命中；语义面三行齐：L4575 `SELF-HIT PASS: …/Stdlib/Reals/ClassicalDedekindReals.vo tokens=['ClassicalDedekindReals','Psatz','Reals']`＋L5005 `GATE5-VERDICT: CLEAN exit 0（扫 1400·硬 token 0·digest 0·SELF-HIT 命中）`＋L5006 `GATE5-GREEN: …control SELF-HIT pass…` | ⚠️语义变体命中 |
| 3 | 无 CONTROL-ABSENT | 全日志逐字 0 命中 | ✅逐字 |
| 4 | gate7 我方 5 件 0/0 | L4508–4512 五行 `rc=0 magic=0/0 missing=0`＋L4513 `GATE7-GREEN … modules=1400` | ✅逐字 |

旁证读数（watch:22）：COQCHK_ALL_PASS（L5176）·COQCHK_EXIT=0（L5175）·COQCHK_PARALLEL_SUMMARY lanes=10 modules=1383 fail=0（L5174）。

### 1.2 判定链（依附 PRM·全部转引在案）

1. **label=true**（判定席三合取·`findings/_oj-obs001.md:21-25`）：命中全签名＋噪声地板出自真实炉史＋映射表在 ledger（1 行 195B 实证）。
2. **E8 盲性过**（_oj-obs001.md:12）：prereg judged_at=2026-12-16T21:20:32Z（05:20:32+08）＜ label 裁定 05:24:27+08。
3. **score** `data/score-obs001.json` summary：agreement=1.0·false_green=0·false_cut=0·refusal_rate=0.0·zero_tolerance_ok=true（R-PRM-1.0）。
4. **route** `data/route-obs001.json`：MATCH+G2+MED → **spot-check**（冻结表·四信封 chain_id=SETCI-RSI-OBS-001/step_no=4）。
5. **ledger admitted**（_oj-obs001.md:35-36）：append id=PRM-SETCI-RSI-OBS-001-SETCI-RSI-OBS-00-80afa87b → --state 复读 `{"admission_state":"admitted","domain":"SETCI-RSI-OBS-001"}`。
6. **pack 绑定三重一致**：prereg pack_md5＝pack1 组包回读＝本席 md5sum 重测（2026-12-17 实跑）＝`14305479da94d0eaf950c79272d795a6`（`data/pack-obs001.json`）。

### 1.3 判读与边界（如实）

- **判读：keep 方向成立**——环真转了（discard 同样计胜条款备知·WAVE-ORDER-OBS-001.md:7）；**终裁权在波主**（本席零自设评判）。
- 边界①：命中 4/4 中一项仅语义变体（预测字面 `CONTROL-SELF-HIT-PASS` 非日志词表字面·GAP-[OBS001]-3）——下轮候选签名律见 §4.0。
- 边界②：gate7 GREEN 系 L4513 总结行背书，附 2 行旧件 rc=-9 driver TIMEOUT 1800s（LW3FamScale/LW3JointFill）＋35 行 magic≠0/0（skip 信息面为主）全在容忍内（watch-obs-77.md:26）——不阻 keep，转办面见 §4.1。
- 边界③：`ledger.jsonl:1` 迭代行九字段 verdict 仍 **pending**——回填属波主；回填素材已备：wall_ms=19,836,000（doc-obs timing 面）·compiled=5（watch 直证 L3068 `CACHE-BUILD-SUMMARY compiled=5 skipped=1395 fail=0`）·judge_pack_md5=14305479da94d0eaf950c79272d795a6（contract.json:59 冻结九字段·新字段需日期化契约修订）。

---

## §2 对 4297fe2 修复的炉实证背书（供 FIXG5 收口引用·非替代）

### 2.0 定位律

- contract.json:25：main workflow yml「RSI daily iteration never touches it; its repair goes through **FIXG5-style repair waves** only」——本席零仓写零推送，本节不触发任何修复动作。
- FIXG5 已**自行收口**：`D:/ComplexAnalysis/attn/_m2s317-fixg5-20261216/findings/_wave-fixg5.md`（本席 md5 实测＝`067081c37550a4a8b7e2c27f1cb26697`·收口卷 §1 判定总表全 PASS·gate5 **闭合**·PRM admitted id=PRM-FIXG5-20261216-1-9efcc152 :34）。
- **本节＝观测映射席的独立炉证旁证素材，供 FIXG5 收口引用；不替代 FIXG5 收口卷本身**（其材料为 API 直读留痕 furnace77-job.log 5305 行·_wave-fixg5.md:3,44）。

### 2.1 修复 diff 三方互证（恰两文件 +1/+4）

| 面 | 出处 | 读数 |
|---|---|---|
| FIXG5 收口卷 §3 | _wave-fixg5.md:21-24 | `scripts/gates/gate5_vodep_quarantine.py` CONTROL_BASES 头部 **+1 行**（9.3 根 `D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/lib/coq`）＋`.github/workflows/set-ci-core.yml` gate5 步 **+4 行**（COQLIB/ROCQLIB env 注入） |
| watch 炉日志面 | watch-obs-77.md:25 | #77 gate5 步头新增 `export COQLIB=<9.3 root>`（L4549-4553「…same root as the head of CONTROL_BASES」）→ SELF-HIT 校准位落 9.3 root `ClassicalDedekindReals.vo` → PASS |
| 本席 commits 面单发重测 | 2026-12-17 匿名 GET 200（CLI-face 登记） | sha7=4297fe2·msg 逐字 `fix(gate5): resolve the control file through the active 9.3 library root`·parents=[e508a6e]·files=[set-ci-core.yml modified **+4**, gate5_vodep_quarantine.py modified **+1**] |

三方独立通道（收口卷直读留痕／NETRC 日志逐行×4／本席 commits 面）同一读数＝互证成立。

### 2.2 炉实证链（前红后绿·同位对照）

| 炉 | head | 终态 | gate5 读数 | 关联 |
|---|---|---|---|---|
| #76（49742630566） | e508a6e | failure·148.0min | `GATE5-VERDICT: CONTROL-ABSENT exit 2`（doc-obs.md:9）→ coqchk skipped → gate2 连带红 | 红·对照位 |
| **4297fe2** | 父=e508a6e | —— | 恰两文件 +1/+4（§2.1 三方互证） | 修复提交 |
| #77（49815017981） | 4297fe2 | **success**·330.6min | SELF-HIT PASS 语义三行＋`GATE5-GREEN`＋CONTROL-ABSENT 全日志 0 命中＋COQCHK_ALL_PASS lanes=10 modules=1383 fail=0 | 绿·同位 |

因果隔离说明（如实）：4297fe2 是 e508a6e 之后唯一提交，#76→#77 之间树面差异＝该修复两文件（watch §二五互证 e508a6e 五件 .v 系 e508a6e 自身所落）；gate5 判据面（CONTROL_BASES＋env 注入）恰为该两文件所改——前红后绿同位对照落在单变量修复上，炉证成立。

### 2.3 错误类闭合对照

`errors/registry.json`：**E1** dead-path-legacy-91（:7-11·gate5 CONTROL-ABSENT 经 9.1 亡径）与 **E2** yml-env-injection-missing（:15-19·gate5 步无 COQLIB/ROCQLIB 注入）两行 status 均＝`fixed 20261216 commit 4297fe2`——#77 炉证（§2.2）即这两类闭合的实证面；E6 dual-layout-control-vo（:49-52）仍 open-class，#77 未涉双布局分歧样本。

### 2.4 背书边界（如实·不夸大）

- FIXG5 收口 pilot_n=1，校准力弱，不作泛化声明（_wave-fixg5.md:43）——本背书同界：单炉同位对照成立，不外推「gate5 永绿」。
- #77 gate7 两旧件 rc=-9 driver TIMEOUT 1800s 系 #77 新现样本（对照 #76 全行 rc=0·watch:26,76）——不在 gate5 红判据面内，不阻本背书，转办见 §4.1。
- gate5/gate1 中文判定行以 GBK 乱码字节入 CI 日志，解析须锚 ASCII 判定行（`GATE5-GREEN`/`GATE5-VERDICT`/`COQCHK_*`·watch:77·GAP-[OBS001]-6）——FIXG5 后续引用炉日志时注意。

---

## §3 cand-003 pending 盘点

### 3.1 卡面

`candidates/cand-003-cache-skip-78.json`：schema setci-rsi-candidate/1·**seed-explore**·S1-cache-face·one_change=§20 cache writeback trust（提议·未落岸）·observable＝「skip count grows vs 1397 baseline **AND** sampled `_X.vobuild.md5` sidecars match on-disk .vo digests」·check=gh api artifact＋run log 只读解析·expires **2026-12-24**·note=scored-or-expired 律。

### 3.2 现势

- **qualified_furnace=null**（`data/obs-map-001.json:84`）：#77 head 4297fe2 系 gate5 CONTROL_BASES 修复提交（cand-002 载体），**非 cache-writeback push 之后的首炉**——签名触发件截至映射建档（2026-12-16T20:57Z）未现（:86）。
- 看板挂 **pending**（wf 脚本 :87 report 面）·映射表挂 pending（:85）。
- 触发件定义＝下一次 cache-writeback push 后首个 Set CI main 炉（卡 L9 target）——**云端零写纪律下本波不触发、不催、不等窗内操作；只等兄弟会话自然推送后由下轮盯守席只读对答案**。

### 3.3 基线漂移发现（本席盘点实质读数·如实）

- 卡 L10 基线「skip count grows vs **1397** baseline」取自 #76 读数（`CACHE-BUILD-SUMMARY compiled=3 skipped=1397 fail=0`·doc-obs.md:9）。
- #77 实测已滚动为 **compiled=5 skipped=1395**（watch-obs-77.md:72·L3068 直证）——我方 5 件真编落岸使 skip 面基线 1397→1395。
- **建议**：触发件出现时，skip 增长判读以触发时刻最近一炉的 skipped 数为基（并核其 skip 是否已过 TRIPLE CHECK），不按固定 1397——否则会把我方 5 件真编（3→5）误读为「skip 增长」反向假信号。

### 3.4 合同钩子与时限律

- **TRIPLE CHECK**（contract.json:52）：skip 增长必须 (a) sidecar md5＝盘上 .vo digest (b) .vo 早于候选炉 (c) skip-delta 行 append 进 ledger.jsonl——「presence alone proves nothing」。
- **scored-or-expired**（卡 note＋obs-map-001.json:87）：expires 2026-12-24 前无合格炉即如实 expired——过期同样计胜（判读纪律与 discard 同条款精神·WAVE-ORDER-OBS-001.md:7）。

### 3.5 盘点结论

**cand-003 pending 挂账成立**：卡/映射表/看板三处一致；触发件未现；基线建议按 §3.3 滚动；到期 2026-12-24 未触发即 expired 如实收卷。

---

## §4 下轮候选建议

### 4.0 候选签名律（先于一切候选·GAP-[OBS001]-3 教训固化）

> 凡预测型候选：`observable` 必须引**日志词表字面**（以既有炉日志实际词形为准），或预登记字面变体表（字面→语义等价三行式）。禁凭记忆铸字面——cand-002 的 `CONTROL-SELF-HIT-PASS` 即字面 0 命中靠语义面兜住的先例（watch-obs-77.md:36）。

### 4.1 cand-004（建议新铸·观测对答案形·seed-explore）

- **主题**：gate7 旧件超时跟踪。#77 新现两行 `rc=-9`＋`driver TIMEOUT 1800s`（[49] LW3FamScale·[50] LW3JointFill·旧件·watch:26）＝对照 #76 全行 rc=0 的新样本。
- **预测项（两枝·引词表字面）**：下一 main 炉 gate7 日志逐行读该两件——(a) 仍 `rc=-9` 且 `GATE7-GREEN` 总结行在＝超时稳定化样本，维持 GREEN 容忍判断并转办医生席 E5 timeout-audit（registry.json:40-43·S14 分类律 contract.json:54）；(b) 回 `rc=0`＝超时自愈样本（环境窗恢复）。
- **形态**：零执行·纯对答案·expires 建议与 cand-003 同款 scored-or-expired。

### 4.2 存量候选处置

- **cand-003**：保持 pending（§3）。
- **cand-001**：deferred 不动——复访条件＝低热窗（`_THERMAL_LEVEL` 稳定·噪声 7 天新鲜律内）或搭兄弟会话 runner 参数决策便车（卡 note·candidates/cand-001-s1-parallel-3.json:14）；属 mutable_surface local_runner_params（contract.json:49），观测波不可评分。

### 4.3 波面修正转办（非候选·登记非修复）

1. **noise.json:339 归因面**：「65/67→76 的 24 件系 #76 落五模块真增长」与 commits 级证据不符（24 件系 6842d85＋9d3535c4bc＋e508a6e 多提交所落·e508a6e 仅 5 件·watch-obs-77.md:75）——doctor 唯一写手（contract.json:58）按日期化勘误块修正；地板数值结论（代内 CV=0.0%·r/m=74.1%）不受影响。
2. **census 漂移**（GAP-[OBS001]-1）：census-tools.json（88 器）缺 prm_*.py 行而活名册在册——rocqwash 仓面产票（exp_append 入账已由 pack1 票 EXP-20261216-0076 勘）。
3. **工单 rows 铸造责任**（GAP-[OBS001]-4）：wf 脚本应明书 `data/score-rows-*.json` 由判定席写（mint 判例同形）——下版波脚本修订。

### 4.4 doctor 预检增量（下一波取用）

- **噪声分层取用**（noise.json:341-344 本席直证＋noise_floor_definition 行）：预测 success 炉用 21.1% 子地板；未定出口炉用 74.1% 全地板；gate7 步专项 32.8%；build 步 109.6%（#73 冷缓存离群在案）仅作上限参考。
- **噪声新鲜律**：noise >7 天陈旧不可支撑 timeout 提高（contract.json:58 noise_write_authority·GAP-2 fix）；noise.json doctor 独占写。
- **解析锚**：GAP-[OBS001]-6 GBK 乱码面——日志解析一律锚 ASCII 判定行。

### 4.5 波主待办清单（回执转达·非本席职权）

1. ledger.jsonl:1 迭代行九字段回填（素材：wall_ms=19,836,000·compiled=5·keep·judge_pack_md5=14305479da94d0eaf950c79272d795a6·verdict）。
2. cand-002 keep/discard 终裁（判读素材＝§1；keep 方向成立·discard 亦计胜）。
3. FIXG5 收口引用取舍（素材＝§2；引用·非替代）。

—— advisory-obs001 落盘 2026-12-17·apply1 席·零推送零仓写·零 CPU 律全程持守 ——
