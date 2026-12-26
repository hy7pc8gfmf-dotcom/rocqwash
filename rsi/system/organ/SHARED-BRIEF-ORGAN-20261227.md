# SHARED-BRIEF-ORGAN-20261227 · organ v0.1→v0.2 升级波共享正典（唯一内容源·全席同字节引用）

> 波=SETCI-RSI-ORGAN-001·脚本=waves/wf-setci-rsi-organ-20261227.dwf.ts·20 并发帽·高缓存设计=ZERO+RULES 全席同字节前缀+任务尾≤200B+本正典单源在盘（KPI 面向 99.9%）。
> 用户令（20261227）：工作流执行·对全视角系统（RSI 检索器官）迭代升级补强·增加必要的 JSON 数据库+透明定理约束。

## 0 · 任务一句话

repo-pulse 常驻器官（`D:/CI/RSI-SetCI/organ/`）v0.2 升级：**JSON 数据库两件（rx-signature-index / rx-usage-weights）＋透明定理约束层（constraints.json + check_organ.py + proof-receipt）＋act 区 v0.2 集成＋T1 模板 ZERO 四道＋册档同步**。域=SETCI-RSI-ORGAN-001。

## 1 · 现势事实（2026-12-27 03:0x 首卷·v0.1 已验证形）

- 器官五件已落：CHARTER.md（四律）/repo_pulse.py/README.md/flights.json/artifacts.json；vault MANIFEST 56 件（organ 5 行已注册）
- 首卷读数：head=dc90356c·anchor=0f520d37(run 51869279871)·delta=7·order=1932/copj=2026/tree_v=1973(spread=94)·untracked_v=43(GaC2×15/GaC3×7/uncond×4/vacuity×3/qwall×3/A08×3/planb4×2…)·drivers=0/coqc=0/worker=0·thermal=G3 96C
- act 种子：rx_cites=29·top=RX-18×10 / RX-22×9 / RX-26×2 / RX-23×2（`git log --format=%B` 的 `Rx:` 尾注计数）
- 本波修：anchor 解析已修（`**` 包裹兼容+run id 单调 max）；act 区待接 index/weights（v0.2）

## 2 · 四承重律（CHARTER·不可违·约束层即其机器化）

①新鲜度绑定 HEAD ②单源机械禁自报（人工面唯 flights/artifacts 登记册+source+updated）③paths-not-contents ≤16KB ④只呈不判（判词禁入卷）。

## 3 · 交付物 spec（schema 逐字·并行席位按此铸·禁自造）

### 3.1 rx-signature-index.json（正典席·签名索引）

- 路径：`D:/CI/RSI-SetCI/organ/rx-signature-index.json`
- 源：`D:/CI/RSI-SetCI/system-core/prescriptions.md` 现役 RX 全量（RX-01..RX-33±·以文件现势为准·逐条实读禁凭记忆）
- schema（逐字）：
```json
{"schema":"rx-signature-index/1","updated":"<ISO>","source":"system-core/prescriptions.md",
 "rx":{"RX-18":{"title":"<处方名>","signatures":["<适用签名·ASCII 判定行/词面优先·如 GATE7-RED: / rc=124 / ETIMEDOUT / inconsistent assumptions / opt-out>"],"keywords":["<关键词≤6>"],"anchor":"prescriptions.md#rx-18"}},
 "missing":["<无法机械提取的 RX id·如实登记>"]}
```
- 每 RX 必含 signatures≥1+keywords≥1；全部现役 RX 覆盖；提取不了的进 missing 禁硬凑。

### 3.2 rx-usage-weights.json（正典席·权重账）

- 路径：`D:/CI/RSI-SetCI/organ/rx-usage-weights.json`
- 数据源（全只读）：`git -C D:/ComplexAnalysis/ConstructiveWorld-Set log --format=%B` 的 `Rx:` 尾注计数＋`D:/ComplexAnalysis/rocqwash/docs/exp-ledger.jsonl` 全行 text 中 RX id 提及计数＋landing 提交（subject 含 `land:` 且带 Rx 尾注）计数
- **计数 regex（与 §3.3 checker 逐字同源·禁变体）**：`Rx:\s*(RX-\d+|E\d+)`
- schema（逐字）：
```json
{"schema":"rx-usage-weights/1","updated":"<ISO>",
 "method":"weight = citations / max_citations_over_all_rx (round 2); citations = git-log Rx: tail-note count (regex verbatim: Rx:\\s*(RX-\\d+|E\\d+)); exp_mentions = exp-ledger.jsonl text-field RX-id mentions; landings = landing commits carrying the Rx note",
 "weights":{"RX-18":{"citations":10,"exp_mentions":0,"landings":0,"weight":1.0}}}
```
- **透明公式律**：method 字段=公式逐字文档（含 regex 原文）；weight=citations/max_citations 两位小数；禁黑箱系数禁私改公式。

### 3.3 constraints.json + check_organ.py（约束席·透明定理）

- 路径：`D:/CI/RSI-SetCI/organ/constraints.json` + `D:/CI/RSI-SetCI/organ/check_organ.py`
- **透明定理约束解读**：约束层＝对 organ 数据面的机器可验证恒命题——OC 条目=定理陈述，check_organ.py=证明验证器，proof-receipt json=证明收据；透明=陈述+检查式+证据全公开可审计。
- constraints.json schema（逐字·七条打底·实现可加 OC-08+ 但禁减）：
```json
{"schema":"organ-constraints/1","updated":"<ISO>","constraints":[
 {"id":"OC-01","name":"freshness-head-bound","kind":"volume","statement":"latest volume stamp.head == git rev-parse HEAD of --repo at check time"},
 {"id":"OC-02","name":"rx-index-integrity","kind":"db","statement":"every RX id in rx-signature-index.json has a '## RX-<id>' heading in prescriptions.md"},
 {"id":"OC-03","name":"weights-bounds","kind":"db","statement":"citations int>=0; exp_mentions int>=0; 0<=weight<=1"},
 {"id":"OC-04","name":"weights-citation-consistency","kind":"db","statement":"weights rx citations == recount from git log at check time with regex Rx:\\s*(RX-\\d+|E\\d+); tolerance <=2 both directions"},
 {"id":"OC-05","name":"registry-source-required","kind":"registry","statement":"flights.json and artifacts.json rows carry non-empty source and updated"},
 {"id":"OC-06","name":"volume-immutable","kind":"volume","statement":"state/*.json filenames all unique (append-only; no overwrite)"},
 {"id":"OC-07","name":"present-not-judge","kind":"volume","statement":"latest volume JSON contains no judgment verbs (min set: 应推/应修/应并/判绿/判红) outside pointer strings"}]}
```
- check_organ.py 合同：argv `--organ <dir> --repo <repo> --run <tag>`；逐条 OC 验证→落 `organ/proof-receipt-<tag>.json`（`{"oc-01":{"verdict":"PASS|FAIL|PENDING","evidence":"<一行证据>"},...}`）＋stdout 终行 `CONSTRAINTS pass=%d fail=%d pend=%d`；**exit 0 当且仅当 fail=0**；PENDING=依赖文件缺席（并行时序容忍）不判 FAIL；依赖缺席时 volume 类 OC-01 在无卷时=PENDING。
- checker 重算 git 计数与 weights 席**同 regex 同法**（§3.2 逐字）。

### 3.4 repo_pulse.py act v0.2（集成席·最小 diff）

- act 区增字段 `rx_index_facts`：`{index:<file_facts>, weights:<file_facts>, top_by_weight:<weights.json top5·仅当两文件都在盘时>, missing:<bool>}`——缺文件优雅降级（missing:true），保证器官在空库态仍可跑。
- 禁改 stamp/probe_anchor/四律相关现役形（本波冻结）；改后实弹一卷自证并报告 PULSE 行。

### 3.5 templates/T1 ZERO 四道＋CHARTER/README 同步（册档席）

- `D:/CI/RSI-SetCI/templates/T1-repair-redfurnace.dwf.ts`：ZERO 末尾加第四道行（逐字）：
  `④读现势卷：D:/CI/RSI-SetCI/organ/state/latest.txt → 卷头 stamp.head 与 git rev-parse HEAD 比对，不等=先重跑 python -I D:/CI/RSI-SetCI/organ/repo_pulse.py 再继续。`
- `organ/CHARTER.md`：dated 追加块（禁改既有行）记 v0.2 三件（JSON DB×2+约束层）+§六 pending 1/3 划完成。
- `organ/README.md`：文件清单补三新件+proof-receipt 数据面注记。

## 4 · 纪律（全席·违者席废）

- 零编译（禁 coqc/rocqworker）；禁 git push；Set 仓只读（git log/status 只读允许）；contract.json frozen_surface/gate 脚本钉表零触碰
- 最小补丁；交付物 Write 落盘；回执禁整文件回显（只 summary+md5+行数）
- MCP 五件套：skills_get(rocqwash-mcp-calling)→exp_list(batch=SETCI-RSI-RED32-001)（用户令点名·命中即 exp_get·查无=如实登记）→exp_list(batch=SETCI-RSI-ORGAN-001) 同法→收尾 exp_append(batch=SETCI-RSI-ORGAN-001)→回执带 prm_feedback={path,count}
- 七字段链回执；遇阻如实 stop 禁硬凑；指令互斥或闸不可过=escalation 直说禁绕

—— SHARED-BRIEF-ORGAN-20261227 落盘 2026-12-27 · 接管席铸 · 全席唯一内容源 ——
