---
name: rocqwash-mcp-calling
description: >-
  Entry skill for calling any rocqwash repository tool face through MCP (sticky loop, entry attached to the body). Load it before touching any rocqwash face in five scenarios (audit chain, tree and registration, evolution adjudication, landing evidence, environment and thermal): two calls give the whole picture (capability_index mode=summary plus skills_get on this skill); the routing table lists ...
descriptionZh: >-
  rocqwash 仓库 MCP 调用入口技能（黏性①入口附着本体）。凡会话要调 rocqwash 任何工具面——审计链／树面注册／演进判定／落岸证据／环境温控五场景——先加载本技能再动手：①两调知全貌（capability_index mode=summary ＋ skills_get 本技能）；②五场景路由表逐场景给正典面名，含新内建读面（skills_list/skills_get/exp_list/exp_get/memory_list/memory_get）、task 慢车道（tasks_create/tasks_status/tasks_cancel/tasks_result）、七写面 elicitation 确认闸与 HTTP upload 进料口；③三执行律（席内实弹必 MCP／不适用登记／fail-loud）；④黏性环（用→exp_append 记账→gap_cluster 产票→usage_audit 验消费）。触发词：rocqwash／MCP／工具面／审计链／capability_index／不适用登记／fail-loud／经验账。
descriptionEn: >-
  Entry skill for calling any rocqwash repository tool face through MCP (sticky loop, entry attached to the body). Load it before touching any rocqwash face in five scenarios (audit chain, tree and registration, evolution adjudication, landing evidence, environment and thermal): two calls give the whole picture (capability_index mode=summary plus skills_get on this skill); the routing table lists canonical face names per scenario, including the six builtin read faces, the async task slow lane, the elicitation gate on the seven write-bearing faces, and the HTTP upload intake; three execution laws (in-session live calls must ride the MCP face, non-applicable registration, fail loud); the sticky loop (use, record via exp_append, ticket via gap_cluster, verify consumption via usage_audit). Triggers: rocqwash, MCP, tool face, audit chain, capability_index, non-applicable registration, fail loud, experience ledger.
---

# rocqwash MCP 调用入口技能（rocqwash-mcp-calling）

本技能是 rocqwash 工具面的**黏性①入口附着本体**：任何会话要消费本仓任何工具面，先经本技能对表再动手。权威链（契约 Interface 节）：`docs/agent-contract.md` → `docs/mcp.md` → `docs/CAPABILITY-INDEX.md` → 活体 `capability_index` 面。正本在仓 `skills/rocqwash-mcp-calling/SKILL.md`（机检承载面）；`C:/Users/Live/.zcode/skills/` 与 `D:/ComplexAnalysis/knowledge/skills/` 两处为分发镜像，md5 必须与正本一致（双宿主纪律）。零网络、纯 stdlib；本文件不写任何名册计数——面名以活读数为准（见 §五自检句）。

Purpose.  The entry skill for calling any rocqwash repository tool face through MCP:
  the scenario routing table, the two-picture calls, and the three execution laws.
Interface.  Skill-package documentation face; the Skill tool loads it by name
  `rocqwash-mcp-calling` before touching any rocqwash face in the five scenarios.
Dependencies.  The network operations entry skill `rocqwash-net-ops` for the network
  scenario and the experience ledger faces the sticky loop records through.
Evidence.  The sticky loop closes its own cycle (use, record via exp_append, ticket
  via gap_cluster, verify consumption via usage_audit); each law names its face.
Exit-codes.  None of its own; this file is an instruction face and defines no process
  exit code, and every command it cites keeps the codes declared by its owning tool.

## 一、一键知全貌（两调）

1. `capability_index`，`mode=summary`——逐器一行（器名、一句话用途、MCP 面数）；会话连接暴露时经 `mcp__rocqwash__capability_index` 调。
2. `skills_get`，`name=rocqwash-mcp-calling`——本技能正本全文回读（内建读面，正典面名）。

两调既得：面名册（summary 逐器行）＋调用纪律（本文）。凡第 2 调不可用（会话连接未暴露内建读面），按 §三·②律登记不适用；替代形=本地 spawn `python tools/mcp_server.py`（stdio 换行分隔 JSON-RPC 2.0，`docs/mcp.md` §2）：initialize → tools/list → tools/call——这仍是 MCP 面正典调用形，不是绕行 CLI。spawn 前须设 `ROCQWASH_HOME`=<仓根>（`docs/mcp.md` §4 home 闸；本席实测判例：变量名错一个字母即 typed 拒答，禁自行放宽闸）。

## 二、五场景路由表（正典面名·活名册治理）

| 场景 | 何时 | 正典面名（注册名·字面） |
|---|---|---|
| A 审计链 | 任何审计/巡检/验证（最高优先） | `net_probe`（一切网络工作前的可达闸）· `axiom_guard` · `axiom_sweep` · `tree_audit` · `statement_probes` · `vacgen_generate`／`vacgen_coq_generate`（探针铸造正典通道）· `numeric_probe` · `anchor_guard` · `verify_vo`／`attest_join`／`frozen8`／`gate4_comment_guard` · `select_audit`；CLI 伴面：`axiom_audit`（无 MCP 面）。账面证据读（新内建面）：`skills_get`／`exp_get`／`memory_get` |
| B 树面注册 | 改仓/加工具/加技能 | `capability_index`（任何新会话第一调）· `doc_lint` · `registry_audit`／`registry_fix`／`registry_union`／`roster_resync` · `repo_sync_status`；CLI 伴面：`repair_scope`。技能索引读（新内建面）：`skills_list`／`skills_get`。长跑注册扫（新 task 慢车道面）：`tasks_create`／`tasks_status`／`tasks_cancel`／`tasks_result`（lane=`meta_selftests`）。仓外字节进料（新 HTTP 面·非 roster）：`POST /upload` |
| C 演进判定 | 自演进/经验账/缺口 | `exp_append`（记账正典）· `gap_cluster` · `usage_audit`（黏性消费审计面）· `b_gate_audit`／`learning_feedback`／`evolution_dashboard`／`scheduler_lite` · `capability_ratchet`。经验/记忆索引读（新内建面）：`exp_list`／`exp_get`／`memory_list`／`memory_get`。ratchet 测量慢车道（新 task 面）：lane=`ratchet_measure` |
| D 落岸证据 | 发布/reconcile/证据链 | `source_fetch`／`sweep_verdict`／`release_chain` · `baselinediff`／`ledger_sync`／`verdict_diff`／`row_render_check` · `termbase`／`jargon_plan`／`norm_lint`／`ai_flavor_detect`／`ai_flavor_apply_plan` · `netname_normalize`／`uplink_verify`／`symbiosis_status`／`symbiosis_bus_export`。elicitation 确认闸（新协议面）：`registry_fix`／`registry_regen`／`ai_flavor_apply_plan`／`release_chain`／`source_fetch`／`uplink_verify`／`pushci_status`（七写面带闸，`tools/mcp_server.py` 头注 M-U8..U10）；无控制字段首调应答 `{elicitationRequired:true, challenge, identifierParam, message}`，回执带 `confirm_token`=nonce＋`confirm_identifier`=逐字标识放行，bounded TTL 单次用，错配即 typed `ELICITATION-REFUSED`；审计账 `docs/elicitations.jsonl`。进料台账（新 HTTP 面）：upload → `docs/uploads-ledger.jsonl` |
| E 环境温控 | 环境冒烟与一切编译 | `cpu_guard`（CLI 面：一切编译必经温控包裹，禁裸编译调用）。新鲜度闸：`repo_sync_status`。长跑套件慢车道（新 task 面）：lane=`run_tests`／`meta_selftests`。契约 §2 E 词面 `smoke` 无注册面承载（roster 零命中）——按缺失登记产票（§四），环境冒烟以 `run_tests` 慢车道承载，禁猜造面名 |
| G 对齐场景 | 版本落后（check 报 behind>0）或用户显式 | `repo_sync_apply` 对齐链：版本落后→`repo_sync_apply` check→apply（elicitation·identifier=目标 sha）→restartRequired→平台刷新→verify。契约正本 `docs/spec/SPEC-repo-sync-apply.md`（七字段），操作正本 `experience/OPS-ALIGN-alignment.md`；面进活名册前按 §三·2 不适用登记消费，注册后活读数治理 |

对表规则：本表是契约 §2 分组图的正典面名展开；凡本表词面与 `tools/list`／`capability_index` 活读数冲突，**活读数治理**，本表按带日期勘误块修订（禁静默弃用）。增行注记（20261130）：G 对齐场景系契约 §2 五场景分组图之外的增行（A–E 正典不动，仍是五场景）；`repo_sync_apply` 进活名册前，该行面名按 §三·2 不适用登记消费，不实弹、不猜造。

## 三、三执行律（契约 §3 节选·强制）

1. **席内实弹必 MCP 面**——审计、铸造、盯防、记账、巡检场景，活调一律走注册面名：会话连接暴露时 `LocalToolSearch select:mcp__rocqwash__capability_index` → `DeferredToolCall`（示例以 capability_index 为例，其余面同理）；未暴露时 spawn 本仓 server stdio JSON-RPC（仍是 MCP 面）。同工具 CLI 活调=违律。CLI 豁免形：`--selftest` 与元验证面走 CLI 合法（契约 §3·2）。
2. **不适用登记**——MCP server 不可达／响应窗超帽／无注册面覆盖目标，三种形均须在工作记录写明理由与替代形（【不适用登记】节），禁默不作声（契约 §3·3）。本技能自身判例（20261129 实勘）：`usage_audit` 词面全仓零注册（tools/docs/skills/tests 零命中），验消费腿由在册面承载（§四）并已产票。
3. **fail-loud**——盘/状态冲突即停即报；禁编值、禁降级、禁删检查向量、禁 skip 换绿；红发现是数据不是工具故障；尊重各面自身退出码语义（契约 §3·4 与禁行节）。

## 四、黏性环（用→记账→产票→验消费）

- **用**：按 §二路由表取面实弹；每个被消费面留版本迹（`repo_sync_status` 记 HEAD sha，契约 §1 版本记账）。
- **记账**：`exp_append`（记账正典面）一行结构化经验——`tool`／`points`／`evidence`／`batch`／`actor`（幂等 seen 集：重放返回既有 id 零写）。
- **产票**：缺口素材（缺面／缺登记／词面漂移／计数面不一致）经 `exp_append` 入账为经验行，`gap_cluster` 聚合成族形键控缺口账（`--out` 调用方命名；纯函数·等输入等字节）。
- **验消费**：`usage_audit`（黏性消费审计面，20261129 usage-audit registration increment 落岸）——对回执/工作流 md 提取 `mcp__rocqwash__` 词面命中、计 law-2 不适用登记节、逐命中对活名册分类、渲染 A–E 五场景覆盖、查黏性四命题（`exp_append` 行的 actor 与 batch 值）；未知面/陈旧场景表名=响亮 RED 行，禁静默 skip。辅助承载面：`exp_list`／`exp_get` 读回、`learning_feedback`（三账反馈边 closed/partial/open）、`capability_ratchet`（只前滚读数）。勘误注：本席开工实勘时该词面全仓零命中（未注册，当时按 §三·②律登记缺面并产票），**同日随后落岸**——落岸后旧禁令（落岸前禁当在册面调用）自然解除；此即 §二对表规则「活读数治理」的活例，禁回写历史读数。

## 五、自检句

「本文件不写任何名册计数；一切面名以 `tools/list` 与 `capability_index` 活读数为准。调用前后各跑契约 §5 三读数一数：`python -I tools/mcp_server.py --selftest`（词面）、`python -I -B tests/t_mcp_face.py`（套件线）、`python -I tools/capability_index.py --mode summary`（逐器行）——三读不同数即红停消费。本文件自漂卫兵：`grep -nE "[0-9]+ (tools|capabilities|faces|specs)" skills/rocqwash-mcp-calling/SKILL.md` 预期零命中。」

## EN mirror

Pure mirror of the Chinese body above; the Chinese surface stays the machine-check carrier (bilingual canon, `skills/_index.json`).

**Position.** Sticky entry attached to the rocqwash body: any session consuming any rocqwash tool face routes through this skill first. Authority chain: `docs/agent-contract.md` → `docs/mcp.md` → `docs/CAPABILITY-INDEX.md` → the live `capability_index` face. Canon lives in-repo at `skills/rocqwash-mcp-calling/SKILL.md`; the two distribution mirrors (`C:/Users/Live/.zcode/skills/`, `D:/ComplexAnalysis/knowledge/skills/`) must stay md5-identical to the canon. Zero network, stdlib only; no roster count is written in this file.

**1. Two calls know the whole picture.** `capability_index` with `mode=summary` (one line per tool: name, one-phrase purpose, MCP-face count) and `skills_get` with `name=rocqwash-mcp-calling` (this skill's full text read back). If the session connection does not expose the builtin read faces, register non-applicable (law 2 below) and use the substitute form: spawn `python tools/mcp_server.py` locally (stdio newline-delimited JSON-RPC 2.0, `docs/mcp.md` §2) and call initialize → tools/list → tools/call — that is still the canonical MCP calling form, not a CLI bypass. The spawn must set `ROCQWASH_HOME` to the repository root first (`docs/mcp.md` §4 home gate; this seat's measured case: a one-letter variable-name mistake earns the typed refusal — never loosen the gate to work around it).

**2. Five-scenario routing table (canonical face names; the live roster governs).**

- A Audit chain (any audit, survey, verification; highest priority): `net_probe` (the reachability gate before any network work), `axiom_guard`, `axiom_sweep`, `tree_audit`, `statement_probes`, `vacgen_generate`/`vacgen_coq_generate` (the probe-casting canon channel), `numeric_probe`, `anchor_guard`, `verify_vo`/`attest_join`/`frozen8`/`gate4_comment_guard`, `select_audit`; CLI companion: `axiom_audit` (no MCP face). Account evidence reads (new builtin faces): `skills_get`/`exp_get`/`memory_get`.
- B Tree and registration (changing the repo, adding a tool or skill): `capability_index` (the first call of any new session), `doc_lint`, `registry_audit`/`registry_fix`/`registry_union`/`roster_resync`, `repo_sync_status`; CLI companion: `repair_scope`. Skill-index reads (new builtin faces): `skills_list`/`skills_get`. Long-running registration sweeps (new async task faces): `tasks_create`/`tasks_status`/`tasks_cancel`/`tasks_result` (lane `meta_selftests`). Out-of-tree byte intake (new HTTP face, not on the roster): `POST /upload`.
- C Evolution and adjudication (self-evolution, experience ledger, gaps): `exp_append` (the ledger-append canon), `gap_cluster`, `usage_audit` (the sticky-consumption audit face), `b_gate_audit`/`learning_feedback`/`evolution_dashboard`/`scheduler_lite`, `capability_ratchet`. Experience/memory index reads (new builtin faces): `exp_list`/`exp_get`/`memory_list`/`memory_get`. Ratchet measurement slow lane (new task face): lane `ratchet_measure`.
- D Landing and evidence chain (publishing, reconciliation): `source_fetch`/`sweep_verdict`/`release_chain`, `baselinediff`/`ledger_sync`/`verdict_diff`/`row_render_check`, `termbase`/`jargon_plan`/`norm_lint`/`ai_flavor_detect`/`ai_flavor_apply_plan`, `netname_normalize`/`uplink_verify`/`symbiosis_status`/`symbiosis_bus_export`. Elicitation confirmation gate (new protocol face): `registry_fix`/`registry_regen`/`ai_flavor_apply_plan`/`release_chain`/`source_fetch`/`uplink_verify`/`pushci_status` (the seven write-bearing faces, `tools/mcp_server.py` header M-U8..U10); a first call without the control fields answers an object carrying `elicitationRequired:true`, `challenge`, `identifierParam`, `message`; the re-call with `confirm_token`=nonce and `confirm_identifier`=verbatim identifier releases it; the nonce is single-use with a bounded TTL and a mismatch is the typed `ELICITATION-REFUSED`; audit ledger `docs/elicitations.jsonl`. Upload intake ledger (new HTTP face): `docs/uploads-ledger.jsonl`.
- E Environment and thermal (environment smoke and any compile): `cpu_guard` (CLI face: every compile goes through the thermal wrapper, never a bare compiler call). Freshness gate: `repo_sync_status`. Long-running suite slow lane (new task face): lanes `run_tests`/`meta_selftests`. The contract §2 word `smoke` has no registered face behind it (zero roster hits) — registered as missing and cast into a gap ticket (§4); environment smoke rides the `run_tests` slow lane; never invent a face name.
- G Alignment (addendum row): behind by one or more commits (check reports behind>0), or the user asks for alignment explicitly. The `repo_sync_apply` alignment chain: behind detected → `repo_sync_apply` check → apply (elicitation, identifier = the target sha) → restartRequired → platform refresh → verify. Contract of record `docs/spec/SPEC-repo-sync-apply.md` (seven fields), operating canon `experience/OPS-ALIGN-alignment.md`; until the face joins the live roster, consume under §3·2 non-applicable registration; after registration the live reading governs.

Table rule: this table expands the contract §2 group map with canonical face names; wherever its wording conflicts with the live `tools/list`/`capability_index` reading, the live reading governs and this table is revised through dated errata blocks (never silent retirement). Addendum note (2026-11-30): the G alignment row is an addendum outside the contract §2 five-scenario group map (the A–E canon is untouched and still five scenarios); until `repo_sync_apply` joins the live roster, its name in this row is consumed under §3·2 non-applicable registration - no live fire, no invented face.

**3. Three execution laws (contract §3, binding).**

1. In-session live calls must ride the MCP face — audit, casting, watch, ledger, and survey scenarios go through the registered face name (`LocalToolSearch select:mcp__rocqwash__capability_index` → `DeferredToolCall`, given here with capability_index as the worked example, every other face likewise; spawn the in-repo server over stdio JSON-RPC when the connection does not expose the face). Calling the same tool's CLI for a live call violates the law. CLI exemption form: `--selftest` runs and meta-verification faces are legal CLI-side (contract §3·2).
2. Non-applicable registration — server unreachable, response window exceeded, or no registered face covers the target: the work record states the reason and the substitute form (a 【不适用登记】 section); silence is a violation (contract §3·3). This skill's own case (measured 2026-11-29): the word `usage_audit` is unregistered repo-wide (zero hits in tools/docs/skills/tests); the consumption-verification leg rides registered faces (§4) and the gap is ticketed.
3. Fail loud — disk or state conflicts stop the work and report; no fabricated values, no downgrades, no deleting check vectors, no skip traded for green; a red finding is data, not a tool failure; respect each face's own exit-code semantics (contract §3·4 and the forbidden-actions section).

**4. Sticky loop (use → record → ticket → verify consumption).**

- Use: pick the face from the §2 routing table; every consumed face leaves a version trace (`repo_sync_status`, HEAD sha, contract §1).
- Record: `exp_append` (the ledger-append canon) — one structured row with `tool`/`points`/`evidence`/`batch`/`actor` (idempotent seen set: a replay returns the existing id and writes nothing).
- Ticket: gap material (missing faces, missing registrations, word drift, count-face disagreement) enters the ledger as an `exp_append` row and `gap_cluster` aggregates it into the family-shape-keyed gap ledger (`--out` caller-named; pure function, equal inputs give byte-identical output).
- Verify consumption: `usage_audit` (the sticky-consumption audit face, landed 2026-11-29 by the usage-audit registration increment) — one read-only pass over a receipt or workflow markdown extracting every `mcp__rocqwash__` word-face hit, counting the law-2 not-applicable registration sections, classifying every hit against the live roster, rendering the five-scenario coverage report (frozen groups A-E), and checking the stickiness four propositions (the `exp_append` ledger line with its actor and batch values); unknown faces and stale scenario-table names are loud RED rows, never a silent skip. Auxiliary carriers: `exp_list`/`exp_get` read-back, `learning_feedback` (the feedback edge closed/partial/open), `capability_ratchet` (append-only readings that only roll forward). Errata note: at this seat's start-of-ask sweep the word was unregistered repo-wide (zero hits; registered then as a missing face under law 2 with a gap ticket), and it landed the same day — the pre-landing prohibition (never call it as a registered face before its ticket lands) is thereby released; this is the live case of the §2 table rule "the live reading governs", and historical readings are never rewritten.

**5. Self-check sentence.** "This file carries no roster count; every face name defers to the live `tools/list` and `capability_index` readings. Run the contract §5 three-reading one-number check before and after consuming: `python -I tools/mcp_server.py --selftest` (word face), `python -I -B tests/t_mcp_face.py` (suite line), `python -I tools/capability_index.py --mode summary` (per-tool lines) — any disagreement on the number is red: stop consumption. This file's self-drift guard: `grep -nE "[0-9]+ (tools|capabilities|faces|specs)" skills/rocqwash-mcp-calling/SKILL.md` expects no hits."


## 关联索引（xlink·文档交联）

> pilot 账号级修订段（20261228·用户令·SHARED-BRIEF-XLINK-20261228 §5+§8 授权·追加式落形·既有 95 行零字节改动）。坐标一律 roots.json 别名形（§8·2·解析唯一入口=xlink_query 读 roots.json·人读行禁绝对路径）。

①`pkg:白皮书-PRM调用与理解-20261212.md`（entry-point·seed）——PRM 白皮书正本（包根实勘在册）。
②`pkg:faces/prm_pack.py`·`pkg:faces/prm_route.py`·`pkg:faces/prm_score.py`·`pkg:faces/verify_prm_install.py`（depends·seed）——PRM faces 实现件（faces/ 实勘在册）。
③`vlt:organ/CHARTER.md`·`vlt:docs/CANON.md`·`vlt:docs/USAGE.md`（canon-chain·seed）——RSI-SetCI 正典三件。
④`vlt:organ/census_build.py`·`vlt:organ/census_query.py`（depends·seed）——organ census 构建/查询双面（向量配方与 census 同源·SHARED-BRIEF §4）。
⑤`repo:docs/mcp.md`（canon-chain·seed·repo 相对径+origin/main 版注）——MCP 契约正典（repo 面）。
⑥查询命令形：`python -I vlt:xlink/xlink_query.py --search "<词>"`｜`--related skl:SKILL.md`｜`--backlinks skl:SKILL.md`｜`--hotspots skl:SKILL.md`——xlink 查询 CLI（机械面落岸 vlt:xlink/）。
⑦经验域热点（index-only 零触·§8·3）：`knowledge:cards/E-STAGING-1578-CISOPV2-SKILLSEDIMENT-20261016.md`——技能沉积经验卡（cards 2,617 无直引本技能者·取技能域最近邻）。

候选对齐注：其余技能夹候本账号级修订后对齐（§5·本波只做一只 pilot=rocqwash-mcp-calling）。
canon lag 注：repo 正本 `repo:skills/rocqwash-mcp-calling/SKILL.md` 动前与四镜像同 md5，本修订后 lag=候 repo PR 波（§5·不越权写 repo）。

<!-- xlink:auto-v1 begin · builder=xlink_build/1 · 机械生成·rebuild 置换本块·既有字节零改动 -->
**关联索引（xlink）** ①`pkg:白皮书-PRM调用与理解-20261212.md`（entry-point·seed）②`repo:docs/exp-ledger.jsonl`（entry-point·seed）③`knowledge:skills/rocqwash-net-ops/SKILL.md`（depends·seed）④`vlt:organ/SHARED-BRIEF-CENSUS-20261227.md`（depends·seed）⑤`vlt:organ/census_query.py`（depends·seed）（top≤5·种子边优先按 kind 序 entry-point>depends>lineage>canon-chain>source-system>inferred）
检索：`python -I D:/CI/RSI-SetCI/xlink/xlink_query.py --search "<本文档标题词>"` ｜ 总索引：`knowledge:xlink/INDEX.md` ｜ 排查树：`python -I D:/CI/RSI-SetCI/xlink/xlink_query.py --tree "<症状>"`
<!-- xlink:auto-v1 end -->
