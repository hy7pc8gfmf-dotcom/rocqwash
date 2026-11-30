---
id: SPEC-repo-sync-apply
titleZh: repo_sync_apply 面契约（七字段）
titleEn: The repo_sync_apply face contract (seven fields)
tags: ["face:repo_sync_apply", "face:repo_sync_status", "spec", "alignment", "contract"]
type: spec-card
related-skill: rocqwash-mcp-calling
provenance: ["card-law-forger-20261130"]
updated: 2026-11-30
status: canon
---

# SPEC：repo_sync_apply 面契约（docs/spec/SPEC-repo-sync-apply.md）

正本声明：本卡是 `repo_sync_apply` 面的**契约正本**（contract of record）。面的实现与注册由面席文件承载（`tools/`、`docs/mcp.md`、`docs/CAPABILITY-INDEX.md`、`docs/census-tools.json`），本卡不重复名册计数、不写注册行，只钉契约。实现落岸时按本卡逐字段验收；实现与本卡冲突时，按本卡＋契约 D5 律裁决。操作面伴卡：`experience/OPS-ALIGN-alignment.md`。
勘形对齐（20261130）：面席实现（`tools/repo_sync_apply.py`＋`tools/mcp_server.py` spec）与本卡同日并进落岸；本卡字段一／二／三／五已随实现逐字对齐并标勘形日期：出口码取「量到即数据」形（无独立红码，红态走定型 reason 字段），check 是网络腿，凭证＝仓信任凭证（套件绿）。原稿与实现的分歧按本节日期戳留痕，禁静默改写。

Purpose.  The contract of record for the `repo_sync_apply` MCP face: the seven pinned
  fields the landed implementation is accepted against, field by field.
Interface.  Documentation face; frontmatter, seven field sections, self-check, EN mirror;
  the Chinese surface stays the machine-check carrier (bilingual canon).
Dependencies.  The pinned face files (`tools/repo_sync_apply.py`, the `tools/mcp_server.py`
  spec row) and the companion card (`experience/OPS-ALIGN-alignment.md`).
Evidence.  Dated reconciliation lines carry divergences in the body; the live readings
  (`tools/list`, `capability_index`) are the registration authorities, never a count here.
Exit-codes.  None of its own; exit-code semantics are pinned in field 3 as the runtime
  contract, and this card measures nothing of its own.

## 字段一：身份与门

- MCP 面名 `repo_sync_apply`；CLI 载体 `tools/repo_sync_apply.py`（kind cli）；报文 schema `rocqwash-repo-sync-apply/1`。
- 门（勘形 20261130）：面整体 default deny（spec `net_gated: true`）。`check` 与 `apply` 的 fetch 腿是网络面，须 `ROCWASH_MCP_ALLOW_NET=1` 放行（github.com 源按 pushci 惯例走 ghproxy 回退传输）；`verify` 与 `--selftest` 是离线腿。闸未开即拒并给开闸指引。

## 字段二：参数 schema

| 参数 | 形 | 语义 |
|---|---|---|
| mode | enum check\|apply\|verify（工具必填） | 缺省不猜，usage rc 2 |
| repo | DIR | 仓库根；CLI 缺省当前目录，MCP 侧缺省 server 的 `ROCWASH_HOME`；无路径猜测 |
| target_sha | SHA（apply 必填） | 调用方确认的落点 sha，取 check 报文原值；即 elicitation 的 identifierParam；落岸 head 与此不符＝定型 TARGET-SHA-MISMATCH 拒＋回滚 |
| confirm_token / confirm_identifier | STR | §5b 控制对；缺任一即收 `elicitationRequired` 挑战，不作报错不作降级 |
| json | OUT | 调用方命名的报告落盘路径；stdout 打同一对象 |
| selftest | flag | 七条冻结向量自检（私有临时 git 夹具，本地文件系统路径取数、零真实网络、夹具外零写） |

## 字段三：出口码（勘形 20261130：照 `repo_sync_status` 先例「量到即数据」定形）

- **0**＝量到即数据，check／apply／verify 的一切结果态都是 0，含 NET-BLOCKED、DIVERGED、DIRTY-TREE、凭证红回滚态（红态不占独立出口码，走报文定型 `reason` 字段：`NET-BLOCKED`／`DIVERGED`／`DIRTY-TREE`／`CREDENTIAL-RED`／`CREDENTIAL-TIMEOUT`／`TARGET-SHA-MISMATCH`，回滚态带 `rolled_back:true`）；apply 的落地成功态必带 `{updated:true, sha, restartRequired:true, selftest:PASS}`。
- **2**＝用法错（未知旗标、缺 mode）。
- **9**＝不可测（非 git 工作树、名册锚文件不可读）；stderr 给原因，禁猜零。

## 字段四：elicitation 纪律（§5b 承载）

- 面级策略 `{identifierParam: target_sha, message}`；apply 是写面故全脸带闸，无控制对的调用收挑战应答；confirm identifier 必须等于调用方确认的落点 sha，逐字（挑战只在逐字 sha 上放行）。
- 审计账：`ROCWASH_ELICITATION_LOG`（默认 `docs/elicitations.jsonl`），一行五事实字段 `{ts, tool, args-digest, challenge, outcome}`。
- 闸独立（M-U9）：elicitation 是外层预闸，与 ALLOW_NET 门、参数校验互不交互。

## 字段五：原子性与回滚（勘形 20261130）

- apply 一步原子，冻结序：三道前置拒（`DIVERGED` 快进不可能／`DIRTY-TREE` 有未交改动，本面永不 stash 永不强拉／`NET-BLOCKED` fetch 腿红，三者各定型、零副作用）→ `git pull --ff-only` → 凭证闸 `bash tests/run_tests.sh`（`ROCWASH_SYNC_TEST_TIMEOUT` 限时，默认 900 秒；凭证＝仓的信任凭证＝套件绿，契约 §1）。
- 闸红或超时：自动 `git reset --hard` 回原 sha，定型 `{updated:false, reason:CREDENTIAL-RED｜CREDENTIAL-TIMEOUT, rolled_back:true}`；落岸 head 与 `--target-sha` 不符：定型 TARGET-SHA-MISMATCH，同回滚。禁半更新，任何出口不留半拉对齐态。
- 每个 apply 结果落一行 append-only JSONL 账（`ROCWASH_APPLY_LOG`，默认 `docs/alignment-log.jsonl`，懒创建；工作数据，禁入提交）。消费侧义务不变：凭证红按 GAP 报入账（`exp_append`→`gap_cluster`）。

## 字段六：restartRequired 两层生效

- 既有面立即：server 重启后 spec 表即载新码，名册已有面立刻用上新实现（契约 §1；落岸报文 note 原文：existing faces serve new code immediately; new faces/schema need server restart）。
- 新面候重启：新面孔等平台客户端刷新／重连才进会话侧 `tools/list`（`tools/listChanged` 为 false，旧连接无变更通知）；check 报文的 `newFaces` 增量（对 `docs/VERSIONS.json`）是候重启清单的机读形。
- 两层都做完，对齐才收口；收口判据＝verify 两件套绿＋契约 §5 三读数一数绿。

## 字段七：兼容承诺（D5 律承载）

- **旧客户端调新面＝向后兼容**：字段只增不改不删；出口码语义稳定；旧调用形在新名册下照常工作。
- **破坏性变更**（改面名、删或改必填参数、改出口码语义）须 **CHANGE 卡标记＋迁移指引**，且先于落岸（契约 §3 D5 律）；未按此标记的破坏性变更按红发现处置，禁静默落岸。

## 自检

- 本卡不写名册计数；面名以 `tools/list`／`capability_index` 活读数为准。
- 注册态（20261130 verify）：server spec 已注册、spawn `tools/list` 已暴露（74 面含此名）；`docs/mcp.md`／`docs/CAPABILITY-INDEX.md` 注册行未落（`capability_index` 活读仅 `repo_sync_status`）；会话平台连接未暴露。平台刷新前按契约 §三·2 不适用登记，刷新后 check／apply 实弹走 ALLOW_NET check＋§5b 挑战应答，verify 离线复核。
- 勘形更新（20261201）：注册行已落岸——`docs/mcp.md` 注册注与计数链行、`docs/CAPABILITY-INDEX.md` §1 两行（树面 88／名册 74）均现役在岸；本席会话平台连接已实载本面（会话 `tools/list` 含此名），字段六的第二层在本席会话已闭；重启前旧连接无变更通知（`tools/listChanged` false），各自刷新后方见。

## EN mirror

Pure mirror of the Chinese master above; the Chinese surface stays the machine-check carrier (bilingual canon).

**Statement of record.** This card is the contract of record for the `repo_sync_apply` face. The face's implementation and registration ride the face-agent files (`tools/`, `docs/mcp.md`, `docs/CAPABILITY-INDEX.md`, `docs/census-tools.json`); this card repeats no roster count and writes no registration row - it pins the contract only. The implementation is accepted field by field against this card on integration; where an implementation conflicts with this card, this card plus the contract D5 law adjudicate. Companion ops card: `experience/OPS-ALIGN-alignment.md`. Dated reconciliation (2026-11-30): the face-agent implementation (`tools/repo_sync_apply.py` plus the `tools/mcp_server.py` spec) landed the same day as this card; fields 1/2/3/5 below are aligned to it verbatim and carry the correction date - the exit codes take the measured-state-is-data shape (no separate red code; red states ride typed reason fields), check is a network leg, and the credential is the repository's trust credential (a green suite). The divergences between the draft and the implementation are kept on record under this date stamp; never a silent rewrite.

**Field 1 - identity and gating.** MCP face `repo_sync_apply`; CLI carrier `tools/repo_sync_apply.py` (kind cli); report schema `rocqwash-repo-sync-apply/1`. Gating (dated correction 2026-11-30): the whole face is default deny (spec `net_gated: true`) - the fetch legs of `check` and `apply` are the network faces and require `ROCWASH_MCP_ALLOW_NET=1` (github.com sources take the ghproxy fallback transport per the pushci convention); `verify` and `--selftest` are the offline legs. A closed gate refuses with the unlock pointer.

**Field 2 - parameter schema.** `mode` (enum check|apply|verify, tool-required; a missing value is never guessed - usage rc 2); `repo` (DIR; the CLI defaults to the current directory, the MCP side defaults to the server's `ROCWASH_HOME`; no path guessing); `target_sha` (SHA, required for apply: the caller-confirmed landing sha taken verbatim from the check report; it is the elicitation identifierParam; a post-pull head disagreeing with it is the typed TARGET-SHA-MISMATCH refusal with rollback); `confirm_token`/`confirm_identifier` (the §5b control pair; either one missing is answered with the `elicitationRequired` challenge - not an error, not a downgrade); `json` (caller-named report path; stdout prints the same object); `selftest` (the seven frozen fixture vectors on private temporary git fixtures, fetched over local filesystem paths, zero real network, zero writes outside the fixtures).

**Field 3 - exit codes (dated correction 2026-11-30, shaped after the `repo_sync_status` precedent that a measured state is data).** 0 = measured, data in every outcome state - every check/apply/verify result exits 0, including NET-BLOCKED, DIVERGED, DIRTY-TREE, and the rolled-back credential states; red states take no separate exit code, they ride the report's typed `reason` field (`NET-BLOCKED`/`DIVERGED`/`DIRTY-TREE`/`CREDENTIAL-RED`/`CREDENTIAL-TIMEOUT`/`TARGET-SHA-MISMATCH`, with `rolled_back:true` on the rolled-back states); the apply landing success state must carry `{updated:true, sha, restartRequired:true, selftest:PASS}`. 2 = usage error (unknown flag, missing mode). 9 = not measurable (not a git work tree, the roster anchor file unreadable); the stderr reason is named, never a guessed zero.

**Field 4 - elicitation discipline (carried by §5b).** Whole-face strategy `{identifierParam: target_sha, message}`; apply is the write-bearing face, hence the gate covers it - a call without the control pair gets the challenge-response, and the challenge releases only on the caller-confirmed landing sha verbatim. Audit ledger: `ROCWASH_ELICITATION_LOG` (default `docs/elicitations.jsonl`), one line per outcome with the five fact fields `{ts, tool, args-digest, challenge, outcome}`. Gate independence (M-U9): elicitation is the outer pre-gate and does not interact with the ALLOW_NET gate or argument validation.

**Field 5 - atomicity and rollback (dated correction 2026-11-30).** apply is one atomic step over a frozen order: three typed pre-refusals (`DIVERGED` fast-forward impossible / `DIRTY-TREE` uncommitted changes - this face never stashes and never force-pulls / `NET-BLOCKED` fetch leg red, each typed with zero side effects) → `git pull --ff-only` → the credential gate `bash tests/run_tests.sh` under `ROCWASH_SYNC_TEST_TIMEOUT` (default 900 s; the credential is the repository's trust credential, a green suite, contract §1). Gate red or timeout: an automatic `git reset --hard` back to the original sha, typed `{updated:false, reason:CREDENTIAL-RED|CREDENTIAL-TIMEOUT, rolled_back:true}`; a post-pull head disagreeing with `--target-sha`: the typed TARGET-SHA-MISMATCH with the same rollback. No half-update - no exit path leaves a half-applied alignment. Every apply outcome lands one append-only JSONL fact line (`ROCWASH_APPLY_LOG`, default `docs/alignment-log.jsonl`, lazily created; working data, never a commit artifact). The consumer-side duty stands: a credential red is filed as a GAP report (`exp_append` then `gap_cluster`).

**Field 6 - the two effect layers of restartRequired.** Faces already in the roster take effect immediately: a server restart loads the new spec table (contract §1; the integration report note verbatim: existing faces serve new code immediately; new faces/schema need server restart). Faces new to the roster wait for the platform refresh: they enter the session-side `tools/list` only after the platform client refreshes or reconnects (`tools/listChanged` is false; an existing connection gets no change notification); the check report's `newFaces` delta (against `docs/VERSIONS.json`) is the machine-readable waiting-for-restart list. The alignment closes only when both layers are done; the closing criteria are a green verify two-piece re-check plus a green contract §5 three-readings one-number check.

**Field 7 - compatibility promise (carried by the D5 law).** Old clients calling the new face equals backward compatibility: fields are additive only (no rename, no removal); exit-code semantics stay stable; old call shapes keep working against the new roster. A breaking change (renamed face, removed or changed required parameter, changed exit-code semantics) must carry a CHANGE card and a migration guide ahead of integration (contract §3 D5 law); an unmarked breaking change is handled as a red finding, never a silent integration.

**Self-check.** This card writes no roster count; every face name defers to the live `tools/list`/`capability_index` reading. Registration state (surveyed first-hand 2026-11-30): the server spec registers the face and a spawned `tools/list` exposes it (74 faces including this name); the `docs/mcp.md` and `docs/CAPABILITY-INDEX.md` registration rows are not landed yet (the live `capability_index` read carries only `repo_sync_status`); the session platform connection does not expose it yet. Until the platform refresh, consume under the non-applicable-registration law (contract §3·2); after the refresh, check/apply fire live behind the ALLOW_NET gate plus the §5b challenge-response, and verify re-checks offline.

Re-surveyed (2026-12-01): the registration rows are landed - the `docs/mcp.md` registration note and count-chain line, and the two `docs/CAPABILITY-INDEX.md` section-1 rows (tree files 88, MCP roster 74) - and this session's own platform connection exposes the face in its `tools/list`: field 6's second effect layer is closed on this session; connections opened before the server restart keep the stale roster until each refreshes (`tools/listChanged` stays false).
