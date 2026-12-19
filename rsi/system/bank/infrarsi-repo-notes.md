# InfraRSI 仓库深读笔记（lit2·bank 席）

- 波＝SETCI-RSI-MINT-20261216·本席＝lit2（InfraRSI 仓库深读席）
- 波令＝WAVE-ORDER.md §2 lit2 行：「InfraRSI 深读（论文 HTML＋仓库 README/关键面→bank/infrarsi-notes.md·NETRED 登记）」；本席产出件＝本文件（repo 面；论文 HTML 面归 lit1）。
- 对表对象＝本仓 RSI 模板 `wf-setci-rsi.dwf.ts`（ask 点名件）。
- 取件通道实况＝WebFetch 对本仓三域全灭（ECONNRESET/Connect Timeout×4·NETRED 失败项），**替代形＝`mcp__web_reader__webReader` 直取 github.com blob/tree 页四连成**（NETRED 成功项）；`ghfast.top` DNS ENOTFOUND、`mirror.ghproxy.com` 连接超时——ghproxy 兜底路两域皆不可达，如实登记。raw.githubusercontent.com 面整窗未活（net0 波前闸 6/6 全 200 后本席复探 ECONNRESET——深窗两变形态，与 rocqwash-net-ops 五族判别表 deep-window 签名一致）。

## 一、仓库身份与取证面

| 项 | 读数（本席实读） |
|---|---|
| 仓址 | github.com/TokenRhythm/InfraRSI（public·默认分支 main·3 commits·128 stars·6 forks） |
| 描述 | InfraRSI: Harnessing Recursive Self-Improvement for Training Infrastructure；「Command Once, and Self-Evolve」 |
| 论文 | arXiv:2611.11558（2026·cs.AI） |
| 一键入口 | `infrarsi optimize ./train.sh`＝五步串联；亦装 Claude Code/Codex 技能（`agent_skill/install_skill.py`） |
| 顶层布局 | `agent_skill/ infrarsi/ skills/ tests/ third_party_src/ tools/ docs/ examples/toy_cpu/`＋`INTERFACES.md EXT_INTERFACES.md PROPOSED_CHANGES_X4.md README.md README_ZH.md pyproject.toml .gitignore` |
| infrarsi/ 包 21 子模块 | actions adapters agent baselines cli contracts discover dispatch experience ext harness monitor planner project redteam reward rsi runtime scoring search verify |
| 基准数字（README 面） | 四负载 H100/H200 geomean 1.83×（峰 2.75×）；MFU 17.4%→30.0%；跨硬件经验迁移 1.70×→1.82×、9 trial 达 90% 峰值对数加速 |

## 二、①五步的工程实现形（脚本/配置/循环）

**五步＝Python CLI 子命令，非脚本堆叠**：`infrarsi init → infrarsi doctor → infrarsi run --strategy bcomp --llm <backend> → infrarsi report → infrarsi apply --write`（README「Inspect or run each stage separately」节逐字）；`apply --write` 产出 `infrarsi_optimized.sh`。驱动器落在 `infrarsi/cli/`，实现分布在（INTERFACES.md §1 所有权表逐行）：

1. **init**：`infrarsi/project/`（项目 introspect·产出 `infrarsi.yaml` manifest：framework、knobs、constraints）＋`infrarsi/contracts/`（TaskSpec/RunRequest/receipt shape/digests/RemotePaths——INTERFACES.md 明言 contracts「already written」）。
2. **doctor**：`infrarsi/discover/hardware.py` 发 `SCHEMA_HARDWARE`（§6 约定行）；planner 只读 `HARDWARE_SUMMARY_KEYS` 白名单 summary。与 wf 模板 doctor 席同构：环境在场→噪声/容量→发 nStar。
3. **run（循环核）**：`infrarsi/search/ planner/ dispatch/ monitor/` 三件套——策略 `--strategy bcomp`（B-Comp：launch flags＋env vars＋config keys＋允许的 code patches 联合搜索）；多臂＝agent arms 注册 `DISPATCH_HANDLERS`（§6：`infrarsi.agent|rsi|redteam|baselines` 各臂一个 handler）；搜索输出落 `execution/searches/<run_id>/`，monitor 累加 `llm_usd` **WARN $1,200 / CRIT $1,500 两级断路**（§6 末行）。预算：新项目默认 **16 full runs**，token/dollar/GPU-hour/time 四帽可叠；baseline checks、诊断、终验**不计入**搜索预算（README Budget 节）。
4. **report**：receipt（§4 `infrarsi-receipt-v1`）＋信号重推导。**防自报的机械形**：driver「re-derives the window statistics from signals/*.jsonl (**never trusts the receipt's own summary**)」（§3 第 5 步逐字）。
5. **apply**：winner fresh re-runs 复测过闸才写 `infrarsi_optimized.sh`；`infrarsi finish RUN_DIR` 与 `run --resume latest` 承接断连（README Stop/Resume 节）。

**运行协议（§3）**：driver 写 `runs/<run_id>/<attempt_id>/request.json`＋overlay→代码 content-addressed 上传（`code/<code_digest>-ov<16hex>`，code_digest＝`infrarsi/infrarsi/` 下所有 py/json/yaml 的 (path,sha256) 规范列表 sha256，**排除 runtime/overlays/**——冻结区/可变区分开摘要）→每节点写 lease `leases/WINH<k>.json`（schema `infrarsi-lease-v1`）→torchrun 启动→训练进程写 heartbeat.json（rank0 每 update＋load/compile 期每 60s）＋`signals/rank<r>.jsonl`（每 update 每秩一行）＋receipt.json（**失败也写 valid=false**）→driver 收集、重推导、对 numerics、撤 lease、存验证副本。

## 三、②防劫持的代码级护栏

对照 wf 模板「防劫持四不变量」逐条对齐，InfraRSI 的同族护栏**全部落在代码与 schema 契约**：

| # | 护栏 | 代码级形（出处） |
|---|---|---|
| 1 | **receipt 形状机械闸** | `contracts.check_receipt_shape` 校验必带键（§4 清单逐键）：identity 块（schema/run_id/attempt_id/task_digest/config_digest/code_digest/overlay_digest…）＋invariants＋memory＋events＋phases＋env＋valid/invalid_reasons/signals_digest（sha256 over signals 按秩序拼接） |
| 2 | **HMAC 签名（信任边界 §7 全节）** | 验证过的 receipt 带 `harness_signature`＝**HMAC-SHA256 over receipt 规范 JSON（去该字段）**；密钥 `%USERPROFILE%/.infrarsi/receipt_hmac.key`（32B·owner-only ACL·永不上传不落日志；receipt 只带 key id）；`harness.signing.sign/verify`；**验签失败＝不再读**（"A receipt that fails verification is not read further"） |
| 3 | **读回即不可信** | §7 总则逐字：「Anything read back from /data is therefore untrusted until verified locally」——LLM 写的 overlay 在 WINH 以 root 跑、可写全盘；一切消费方（reward/dispatch/arms/scoring）只在编排 PC 侧信本地验证过的字节 |
| 4 | **自报禁止** | 窗口统计从 signals/*.jsonl **重推导，永不信 receipt 自带 summary**（§3.5）；「The trainer's own `resume_scalars_match` is report-only; the harness re-derives continuity」（§6） |
| 5 | **时钟一致性闸** | 冻结区模块在 import 时绑定 `perf_counter`/`time`；两种失配即拒：per-step UTC 与 perf_counter 时长不合＝`clock_mismatch`；UTC train span 或节点 wrapper 外部墙钟与 phases 不合＝`external_clock_mismatch`（§6 Clocks） |
| 6 | **launch ledger 前置记账** | `execution/ledger/launches.jsonl` 在 request 上传**前**记 `{attempt_id, request_digest, utc}`；`observe()` 拒绝未知 request 或 digest 不符的远端件（§7） |
| 7 | **代码缓存逐字节复hash** | (code_digest, overlay_defaults_digest) 双标识缓存目录；**每个缓存文件复用前 re-hash，任何差异即拒**（§7 Code cache）；训练进程启动时重算 code_digest，不符写 `valid=false`（`code_digest_mismatch`）（§6） |
| 8 | **不变量 digest 族** | `model_config_digest/trainable_param_digest/loss_definition_digest/lr_schedule_digest/backends_flags` 必须与 FR 参照 receipt 全等；dtype_census 逐 dtype 比对（fp32 仅 `model_defined_fp32_params` 豁免）；per-update supervised tokens 必须等于 manifest 逐值（§6 Data invariants/Layout-invariant digests） |
| 9 | **失败也留痕** | receipt「also on failure with valid=false」（§3.4）；「failed and audit-excluded attempts still count toward token consumption」（README Benchmark 节）——失败/剔除尝试不可隐匿 |
| 10 | **双模型复核（可选·默认关）** | `--second-llm claude-cli` 第二模型审（README）；对本仓对应面＝PRM 盲判链 |
| 11 | **冻结/可变双区** | `infrarsi/runtime/`＝frozen zone（timers/signals/receipt_writer/invariants/gates…）；`runtime/overlays/`＝**唯一 L1 可变区**，文件全是 documented no-op hook points；code_digest 排除 overlays、overlays 单独 digest 入 request——可变面收敛到一处、摘要分离、闸面冻结 |
| 12 | **lease 占用闸** | 写 GPU 前 `nvidia-smi --query-compute-apps`＋lease file 双查，「never touch processes you did not start」（§2 逐字）——与温控占用帽/让路同族 |

## 四、③经验库 schema（exp 库）

**文件面**（`infrarsi/experience/` 子树：`data/ seed/ __init__.py accounting.py learned.py pack.py registry.py runs.py store.py transfer.py`）：

1. **pack 行形 `infrarsi-exp/1`（jsonl）**——learned.py `backfill()` 里 pack 头行逐字段：`{kind:'pack', id:'pack', schema, pack_id, title, contributors, license, created, tier:'verified', summary}`。**tier='verified' 是唯一入账门**（只有验证过的结果才成经验——README「Verified results become reusable experience」）。
2. **constraint 行形**（learned.py `constraints()` 逐字段）：`{kind:'constraint', id:'learned-<n>', when:{mechanism:state}, symptom:'crash', message(≤300字), scope:{framework, versions.*:==v}, source:'learned', learned:<failed_together|pairs|alone>, evidence:[run-<run_id>/<candidate>]}`——**经验行自带 when 条件＋scope 作用域＋evidence 指针**。
3. **机制注册表**（registry.py）：`data/mechanisms.yaml`——一个 mechanism＝「存在于多个 codebase 的一个想法」，带 **transfer class**：`kernel`（符号跨 GPU 类转移）/`balance`（需同 GPU 类同布局）；states＋default＋aliases（按框架 flag/env/config 路径别名）；`data/gpus.yaml`——GPU 类把 nvidia-smi 名映射到转移判断可比的数（别名＋词边界正则匹配，'h200' 不落 'h20'）；`data/phases.yaml`——步计时器→phase 类→每机制可缩短的 phase 类。**knob→mechanism 标定三级**：显式 `mechanism` 声明→注册表 alias 匹配（flag/env/config 三 kind）→命名同构；`Label.implies` 记录值级耦合（一值同时设定其他机制状态）。
4. **教训回写（learned.py·F9b）**：策略 describe() 的 `learned` 节（failed_together/pairs/alone 三类启动失败集）→ `runs.write_back` 写入 run 的经验 pack 成 constraint 行（source=learned, symptom=crash, scope=framework+versions）→ 后续臂 `store.plan.start_failures` 读回；**knob 值以 mechanism states 形态旅行**（无机制的 knob 自成 x- id），另一项目同 knob 即可读回。regression 案例 F1-S1 在案：未映射的 `bf16` 开关浪费精度证据（x1.52），声明为 precision 后 x3.52——**注册表缺口有量化代价**。
5. **跨项目转移**：scope 键＝framework＋`versions.<k>:==v`（指纹级作用域）；transfer.py 承担转移判断。

## 五、④与本仓 RSI 模板逐面对表（可吸收改进 5 条）

对表面＝`wf-setci-rsi.dwf.ts`（175 行·init→doctor→run→report→apply 五 phase·候选席 Promise.all 并发·PRM 盲判链·apply S3 四证）。逐面差异与可吸收项：

**改进 1｜ledger 迭代行加机械 schema 校验＋digest 自证（对应 receipt-shape 闸）**
- 差异面：模板 ledger.jsonl 由候选席手工 append「带 run.id 的迭代行」（`wf-setci-rsi.dwf.ts:115`），无形状闸；InfraRSI receipt 必过 `check_receipt_shape`（§4）且 launch 前置记账（§7·6）。
- 吸收形：init phase 的机械闸（`wf-setci-rsi.dwf.ts:65-76` 已有 md5 pin 闸）扩一段：定义 ledger 行必带键集（run_id/candId/one_change 断言/wallMs/compiled/skip 侧车 md5），append 前校验；行内带 `signals_digest` 式的自证字段（如 staged diff 的 sha256），report 席重推导而非读席自报。

**改进 2｜经验行带 when/scope/evidence 三键（对应 constraint 行形）**
- 差异面：模板 exp_append 只有 tool/points/evidence/batch/actor 五参（rocqwash exp 形），作用域与条件不在行内；InfraRSI 经验行 `{when, scope:{framework,versions}, evidence:[run/candidate], tier:'verified'}`（learned.py constraints()）。
- 吸收形：bank/distill 蒸馏件（apply 席 §跨波蒸馏·`wf-setci-rsi.dwf.ts:153`）里给每条蒸馏行补三键——when（何温度/何并发/何仓状态下成立）、scope（commit sha＋工具链版本 pin）、evidence（ledger 行 id）；下波 doctor 预检增量按 scope 先过滤再采纳。InfraRSI 的「mechanism states 旅行」＝蒸馏行用机制名而非项目专名书写，跨波跨仓可读回。

**改进 3｜启动失败教训回写（对应 learned.py 三类失败集）**
- 差异面：模板 run 步只回传 keep/discard（`wf-setci-rsi.dwf.ts:119-123`），discard 原因不结构化； InfraRSI 把 failed_together/pairs/alone 三类启动失败做成一等经验行，下臂 start_failures 直读预警。
- 吸收形：候选席 typed 回执增 `failNote?` 字段（discard 时必填≤120字：哪一变、何症状、单独测过什么）；errors/registry.json 登记类已存在（E1-E7），把 failNote 按症状串聚到类；下波候选席 ask 注入本族 start_failures 作「先探后施」清单。

**改进 4｜机制注册表 + transfer class 分级（对应 mechanisms.yaml/kernel|balance）**
- 差异面：模板候选=文件级 cand-*.json（`wf-setci-rsi.dwf.ts:104`），无「同一优化思想跨目标仓」的抽象；InfraRSI 把机制按 kernel/balance 分转移级，GPU 类映射表做可比性判断。
- 吸收形：给本系统铸 `mechanisms` 面（如「gate5 隔离」「vo 缓存继承」「段级并行编译」各带 states 与适用面 class：仓内可转移/需同 Set 版本同布局）；候选 one_change 声明 mechanism id 而非仅文件路径——跨波迁移（如 m2s317→set 仓）时按 class 判可转移性。F1-S1 判例（未映射开关浪费 x1.52→x3.52 证据）提示：**未入册的机制有量化代价，注册表缺口按 gap_cluster 产票**。

**改进 5｜预算双级断路＋失败计入（对应 llm_usd WARN/CRIT＋failed counts）**
- 差异面：模板波预算只有 RUN_ROUNDS=2（`wf-setci-rsi.dwf.ts:11`）与温控让路档位，无中间断路面；失败候选消耗（墙钟/温度）不进账面。InfraRSI monitor 累加 llm_usd WARN $1,200/CRIT $1,500 两级断路，failed/audit-excluded 仍计 token（README）。
- 吸收形：模板 run phase 增两线——候选消耗累计（实测墙钟和/温度炮数）达 WARN 上报看板降档、达 CRIT 停波（Typed stop 而非静默）；doctor 噪声基线把「失败炮」也计入样本（噪声地板更真）。

（另记两条不对齐项·如实：InfraRSI fresh re-run winner 复测与模板 apply S3 四证同构已吸收不重列；其 lease 占用闸与温控占用帽同族已具。InfraRSI 秒级信任边界为多机 root 面，本系统单机本地无此威胁面，HMAC 签名层**不吸收**——本席判读为非本仓威胁模型，非缺位。）

## 六、⑤NETRED 登记（逐次取件·25s×N·含失败项）

| # | 通道 | 目标 | 结果 |
|---|---|---|---|
| 1 | WebFetch | raw.githubusercontent.com/…/main/README.md | **败**：read ECONNRESET |
| 2 | WebFetch | github.com/TokenRhythm/InfraRSI（页面） | **成**：README 摘要＋布局＋128 stars/3 commits |
| 3 | WebFetch | mirror.ghproxy.com/…/README.md | **败**：Connect Timeout（DNS 解析含 face:b00c 段＝错解证据） |
| 4 | WebFetch | github.com/…/tree/main/infrarsi | **败**：Connect Timeout 10s |
| 5 | mcp net_probe | raw.githubusercontent.com,github.com ×2 轮 | **败**：stable_window 参形两误（CLI bare flag vs MCP 数值参·typed usage error），去参重试工具窗 30s 超时 |
| 6 | mcp web_reader | github.com blob README.md | **成**：README 全文（标题/特性/五步/预算/resume/citation 逐节） |
| 7 | mcp web_reader | github.com tree/main/infrarsi | **成**：21 子模块清单 |
| 8 | mcp web_reader | github.com blob INTERFACES.md | **成**：七节全文（138 行·含 §4 receipt/§7 信任边界） |
| 9 | mcp web_reader | github.com tree/main/infrarsi/experience | **成**：10 文件清单 |
| 10 | mcp web_reader | github.com blob experience/registry.py | **成**：164 行全文 |
| 11 | mcp web_reader | github.com blob experience/learned.py | **成**：157 行全文 |
| 12 | WebFetch | ghfast.top/…/README.md | **败**：DNS ENOTFOUND |
| 13 | WebSearch | InfraRSI TokenRhythm | **成**：arXiv 2611.11558＋两级 RSI 环表述 |
| 14 | WebSearch | verification guide checks（补漏·失败项后） | **成**：五检查四步 winner 流程逐字＋candidate/critic 二模型角色 |
| 15 | WebSearch | "infrarsi-exp/1" | **成**：exp pack jsonl schema＋selection loop 六句 |

**MCP 消费登记**：`mcp__rocqwash__skills_get`×2、`capability_index(mode=summary)`、`exp_list`（26 条全量）、`exp_get`×1、`net_probe`×3（两参形误＋一超时——见 NETRED #5）、`exp_append`×1（EXP-20261216-0036）。CLI 面（gh/git/curl）：本席零使用（全部取件走 harness WebFetch/web_reader/WebSearch 面）。**不适用登记**：`tree_audit`（对象为远端 GitHub 仓非本地 .v/.lean 树·不适用）；`prm_pack/prm_score/prm_route/prm_ledger`（CP 链属 pack1/fcast1/oj1 席职能·本席无判定包·不适用）；ghproxy 兜底两域皆不可达（#3/#5/#12），兜底义务已尽。

## 七、取证边界（如实）

- 本席实读：README 全文、INTERFACES.md 全文、`experience/registry.py` 全文、`experience/learned.py` 全文、`infrarsi/` 与 `infrarsi/experience/` 两树清单、搜索三条（arXiv 面/verification guide/exp pack schema 摘要）。
- **未逐行读**：`pack.py/store.py/runs.py/transfer.py/accounting.py`、`verify/`、`harness/`、`runtime/` 源码——三/四两节的对应条目以 INTERFACES.md 契约文与 learned.py 内 `SCHEMA, validate` 引用为据（`from .pack import SCHEMA, validate, write_lines`），未下探到实现行；如需行号级引文须后续取件。
- 行号引用说明：blob 页渲染行号与正文分离，本文引「§节号＋逐字句」为准；registry.py/learned.py 总行数（164/157）与页显一致。
- paper HTML 面（五步细节、两级 RSI 环）归 lit1 席，本席只引搜索摘要级。

—— lit2 落盘 20261216·NETRED 15 次（败 6 成 9）·MCP 面 11 调 ——
