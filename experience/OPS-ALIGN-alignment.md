---
id: OPS-ALIGN
titleZh: 仓库对齐操作卡：何时对齐、三模式怎么用、失败树与生效两层
titleEn: Repository alignment ops card - when to align, how to run the three modes, the failure tree, and the two effect layers
tags: ["face:repo_sync_apply", "face:repo_sync_status", "ops", "alignment", "git", "elicitation"]
type: ops-card
related-skill: rocqwash-mcp-calling
provenance: ["card-law-forger-20261130"]
updated: 2026-11-30
status: canon
---

# OPS-ALIGN 仓库对齐操作卡（中文正本）

登记状态先说清（20261130 verify，面席同日并进落岸）：server spec 表已注册 `repo_sync_apply`（`tools/mcp_server.py`，kind cli，net_gated，elicitation identifierParam=target_sha）。工作树实勘 spawn `tools/list` 74 面含此名；CLI 载体 `tools/repo_sync_apply.py` 已落岸；但 `docs/mcp.md`／`docs/CAPABILITY-INDEX.md` 注册行未落（`capability_index` 活读仅 `repo_sync_status`），本会话平台连接亦未暴露该面（既有连接无变更通知），这正是 restartRequired 第二层的活体。会话内消费规则：平台刷新前按契约 §三·2 不适用登记（工作记录写明理由与替代形），刷新后实弹；禁默不作声，禁猜造面名硬调。契约正本 `docs/spec/SPEC-repo-sync-apply.md`（七字段）。

Purpose.  The alignment ops card for the `repo_sync_apply` face: when to align, how the
  three modes (check, apply, verify) are consumed, the failure tree with typed refusal
  states, and the two effect layers of restartRequired.
Interface.  Documentation face; five numbered sections plus the EN mirror; the Chinese
  surface stays the machine-check carrier (bilingual canon).
Dependencies.  The contract of record `docs/spec/SPEC-repo-sync-apply.md` (seven
  fields); the face implementation `tools/repo_sync_apply.py` and its
  `tools/mcp_server.py` spec row; the platform skill `rocqwash-mcp-calling`.
Evidence.  The registration-status block cites the first-hand survey readings (a
  spawned `tools/list`, the `capability_index` live read) with their date stamps; every
  consumption rule names the gate or the ledger that carries it.
Exit-codes.  None of its own; the tool's exit-code semantics are the contract's field 3,
  measured at run time, never by this card.

## 一、何时对齐

- 触发只认两个，禁凭感觉拉：①`repo_sync_apply` check 报 behind>0；②用户显式要求对齐。
- 对齐动作本身只发生在会话边界（契约 §三·5）：开工时一次、收工集成前一次；席内禁热升级。
- 对齐差随时可测：零网络只读量法走 `repo_sync_status`（量本地 HEAD 对最后取回的 `refs/remotes/origin/main`）；`repo_sync_apply` check 模式带 fetch，是网络腿、走 ALLOW_NET check（勘形 20261130：随落岸实现修正：check 的 origin 侧是 fetch 后的远端 tip，非纯本地读数）。每次消费面留 HEAD sha 版本迹（契约 §1）。

## 二、三模式怎么用（含 elicitation 纪律）

- **check**：闸后测差（网络腿）：fetch 远端（github.com 源按 pushci 惯例走 ghproxy 回退传输），报 `{current, latest, behind, newFaces}`；newFaces 是最新树名册对 `docs/VERSIONS.json` 的增量，即「新面孔」清单。任何网络红答定型 `{updated:false, reason:NET-BLOCKED}`，零副作用（勘形 20261130：check 带 fetch，非纯本地读）。apply 的 identifier＝check 报文里的目标 sha（`--target-sha` 原值），禁自己拼 sha。
- **apply**：唯一写面，快进拉取。elicitation 纪律四条：
  1. 先 check 定目标，再调 apply；
  2. 裸调（无确认对）必收 `elicitationRequired` 挑战，这是闸，不是故障，禁当红处理；
  3. confirm identifier＝目标 sha（`target_sha`）逐字（错配即拒，禁改写禁近似；照 repin 的 target_ip 逐字先例）；落岸后 head 与 `--target-sha` 不符＝定型 TARGET-SHA-MISMATCH，同回滚；
  4. 平台自动提权应答；审计账走 `ROCWASH_ELICITATION_LOG`（默认 `docs/elicitations.jsonl`，一行五事实字段）。
  三道前置拒（各自定型、零副作用）：DIVERGED（快进不可能）、DIRTY-TREE（本面永不 stash、永不强拉）、NET-BLOCKED。过闸后 `git pull --ff-only`，再过**凭证闸**＝`bash tests/run_tests.sh`（`ROCWASH_SYNC_TEST_TIMEOUT` 限时，默认 900 秒）。凭证＝仓的信任凭证（套件绿，契约 §1），不是网络账号密码（勘形 20261130 随实现钉死）。每个 apply 结果落一行 append-only JSONL 账（`ROCWASH_APPLY_LOG`，默认 `docs/alignment-log.jsonl`，工作数据、禁入提交）。
- **verify**：重启后复核（离线腿）：跑 `python -I tools/mcp_server.py --selftest` ＋ `tools/count_guard.py --repo .`，答 `{selftest, count_guard, healthy}`；绿了才算收口（勘形 20261130：verify＝重启后复核两件套，非 sha 断言；sha 断言在 apply 的 TARGET-SHA-MISMATCH 检查里）。

## 三、失败树

- **NET-BLOCKED**（闸未开或 fetch failing）＝可重试态：稍后再试；不影响已做调用，不影响其他面消费；网络 lane 治好再回来 apply。定型 `{updated:false, reason:NET-BLOCKED}`，零副作用。
- **ff-only 拒**＝先清本地改动：DIRTY-TREE（有未交改动，commit 或按仓规处置后重跑 check→apply）与 DIVERGED（分叉，快进不可能）两形各自定型拒；禁绕闸硬拉，本面不 stash（禁半更新）。
- **凭证红**＝已自动回滚：落岸后凭证闸（套件）红或超时，面自动 `git reset --hard` 回 pre-apply sha，定型 `{updated:false, reason:CREDENTIAL-RED｜CREDENTIAL-TIMEOUT, rolled_back:true}`；按 GAP 报入账（`exp_append`→`gap_cluster`），禁当工具故障吞掉，禁瞒报。

## 四、restartRequired 两层生效

apply 成功报文带 `restartRequired:true`。生效分两层，两层都做完对齐才收口（check 报文的 `newFaces` 增量即「候重启」清单的机读形）：

- **既有面立即**：server 重启后 spec 表即载新码，名册里已有的面立刻用上新实现；
- **新面候重启**：新面孔（如 `repo_sync_apply` 首次落岸）要等平台客户端刷新／重连才进 `tools/list`（`tools/listChanged` 为 false，旧连接无变更通知）。

## 五、自检句

「check 先行定目标，apply 带证过闸，verify 断言收口；红了走树不猜：BLOCKED 稍后再试、ff-only 先清树、凭证红看回滚按 GAP 报。」

勘形更新（20261201）：注册行已落岸（`docs/mcp.md` 注册注与计数链行·`docs/CAPABILITY-INDEX.md` §1 两行 88/74）；本席会话平台连接已实载本面（会话 `tools/list` 含此名），生效两层中的第二层在本席会话已闭；重启前旧连接无变更通知，各自刷新后方见。

## EN mirror

Pure mirror of the Chinese master above; the Chinese surface stays the machine-check carrier (bilingual canon, `experience/_index.json`).

**Registration status.** Surveyed first-hand 2026-11-30, the face agent landed the same day: the server spec table registers `repo_sync_apply` (`tools/mcp_server.py`, kind cli, net-gated, elicitation identifierParam target_sha) - a fresh stdio spawn answers `tools/list` with 74 faces including this name; the CLI carrier `tools/repo_sync_apply.py` is on disk; but the `docs/mcp.md` and `docs/CAPABILITY-INDEX.md` registration rows are not landed yet (the live `capability_index` read carries only `repo_sync_status`), and this session's platform connection does not expose the face either (an existing connection gets no change notification) - which is the restartRequired second layer seen alive. In-session consumption rule: until the platform refresh exposes it, consume under the non-applicable-registration law (contract §3·2, the work record states the reason and the substitute form); after the refresh it fires live; never silence, never an invented face name. Contract of record: `docs/spec/SPEC-repo-sync-apply.md` (seven fields).

Re-surveyed (2026-12-01): the registration rows are landed (the `docs/mcp.md` registration note and count-chain line; the two `docs/CAPABILITY-INDEX.md` section-1 rows, tree files 88 and MCP roster 74), and this session's platform connection exposes the face in its own `tools/list` - the second of the two effect layers is closed on this session; connections opened before the server restart keep the stale roster until each refreshes.

**1. When to align.** Two triggers only, never a pull on a hunch: (1) `repo_sync_apply` check reports behind>0; (2) the user asks for alignment explicitly. Alignment happens only at a session boundary (contract §3·5): once at session start, once before integration work; no hot upgrade inside a session. The offset is measurable at any time: the zero-network read-only form is `repo_sync_status` (local HEAD against the last fetched `refs/remotes/origin/main`); the `repo_sync_apply` check mode carries a fetch and is a network leg behind the ALLOW_NET gate (dated correction 2026-11-30, aligned with the landed implementation - check's origin side is the fetched remote tip, not a pure local reading). Every consumed face leaves a HEAD-sha version trace (contract §1).

**2. The three modes (elicitation discipline).**

- **check** - the gated offset measurement (network leg): fetches the remote (github.com sources take the ghproxy fallback transport per the pushci convention) and answers `{current, latest, behind, newFaces}`; newFaces is the latest tree's roster delta against `docs/VERSIONS.json`, the machine-readable list of the "faces new to the roster". Any network failure answers the typed `{updated:false, reason:NET-BLOCKED}` with zero side effects (dated correction 2026-11-30: check carries a fetch, it is not a pure local read). apply's identifier is the target sha from the check report (the `--target-sha` value verbatim), never assembled by hand.
- **apply** - the only write face, a fast-forward integration. Four rules of elicitation discipline: (1) run check first to fix the target; (2) a bare call (without the confirmation pair) is answered with the `elicitationRequired` challenge - that is the gate working, not a fault, and it is not handled as a red; (3) the confirm identifier equals the target sha (`target_sha`) verbatim (a mismatch refuses; same shape as repin's verbatim target_ip precedent); a post-pull head disagreeing with `--target-sha` is the typed TARGET-SHA-MISMATCH refusal with the same rollback; (4) the platform answers with auto-elevation, and the audit line goes to `ROCWASH_ELICITATION_LOG` (default `docs/elicitations.jsonl`, one line, five fact fields). Three typed pre-refusals, each with zero side effects: DIVERGED (fast-forward impossible), DIRTY-TREE (this face never stashes and never force-pulls), NET-BLOCKED. Past the gate: `git pull --ff-only`, then the credential gate - `bash tests/run_tests.sh` under `ROCWASH_SYNC_TEST_TIMEOUT` (default 900 s). The credential here is the repository's trust credential (a green suite, contract §1), not a network account password (dated correction 2026-11-30, pinned to the implementation). Every apply outcome lands one append-only JSONL fact line (`ROCWASH_APPLY_LOG`, default `docs/alignment-log.jsonl` - working data, never a commit artifact).
- **verify** - the post-restart re-verification (offline leg): runs `python -I tools/mcp_server.py --selftest` plus `tools/count_guard.py --repo .`, answering `{selftest, count_guard, healthy}`; green closes the alignment (dated correction 2026-11-30: verify is the two-piece post-restart re-check, not a sha assertion; the sha assertion lives in apply's TARGET-SHA-MISMATCH check).

**3. Failure tree.**

- **NET-BLOCKED** (gate closed or fetch red) - a retryable state: try again later; calls already made and every other face stay valid; return to apply once the network lane is cured. Typed `{updated:false, reason:NET-BLOCKED}`, zero side effects.
- **ff-only refusal** - clear local changes first: DIRTY-TREE (uncommitted changes - commit or dispose of them per repository rules, then rerun check then apply) and DIVERGED (diverged, fast-forward impossible) are two typed refusal shapes; never force a pull around the gate, and the face never stashes (no half-update).
- **Credential red** - already auto-rolled-back: a red or timed-out credential gate (the suite) after integration makes the face run `git reset --hard` back to the pre-apply sha automatically, typed `{updated:false, reason:CREDENTIAL-RED|CREDENTIAL-TIMEOUT, rolled_back:true}`; file it as a GAP report (`exp_append` then `gap_cluster`), never swallow it as a tool failure, never hide it.

**4. The two effect layers of restartRequired.** A successful apply reports `restartRequired:true`. Effect lands in two layers, and the alignment closes only when both are done (the check report's `newFaces` delta is the machine-readable form of the "waiting for restart" list): (1) faces already in the roster take effect immediately - a server restart loads the new spec table and existing faces serve the new code; (2) faces new to the roster wait for the platform refresh - a brand-new face (such as `repo_sync_apply` on first integration) appears in `tools/list` only after the platform client refreshes or reconnects (`tools/listChanged` is false; an existing connection gets no change notification).

**5. Self-check sentence.** "check fixes the target first, apply passes the gate with the confirmation, verify asserts the integration; on a red, walk the tree instead of guessing - BLOCKED retries later, ff-only clears the tree first, credential red looks at the rollback and files a GAP report."
