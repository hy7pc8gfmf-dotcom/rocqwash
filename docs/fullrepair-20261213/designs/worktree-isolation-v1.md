# worktree-isolation-v1.md: per-lane `git worktree` isolation protocol for shared-tree work streams, v1.0.
>
> **WorktreeIsolationProtocol**: every agent/lane in a multi-agent work stream gets its own `git worktree`
> checkout with its own index, the push-gate claim binds that worktree identity, and wrap-up (`收口`)
> merge order is deterministic — parallel agents stop sharing one working tree, one staging area, and
> one measurement surface.
>
> Purpose. Cure the three `2026-12-13` shared-tree harm cases of §1 mechanically: EOL churn
> (`EOL 翻搅`, commit `91ba993`), staging intermix (`暂存混交`, live shared index), dirty-tree harvest
> (`30eaf61`). Adds the worktree lane as the fourth lane form beside
> `docs/contrib-isolation-protocol-v1.0-20261113.md` §1 and a worktree-bound push-gate claim key (§3).
>
> Interface. Git-native command faces cited verbatim (`git worktree add/list/remove/prune`, `git -C`,
> `rev-parse --git-dir`, `status --porcelain`, `check-ref-format`, `check-attr`); claim-object schema
> of `push-gate-distributed-v1` plus one message key (`worktree:`) — the `push-gate-distributed-v2`
> addendum (spec face; registration deferred §3.5). No new tool, no new exit codes; §6 runs today.
>
> Dependencies. `docs/push-gate-distributed.md` (claim refs, holder order, TTL, journal, §7 dance);
> `docs/contrib-isolation-protocol-v1.0-20261113.md` (lane forms, intake pipeline, etiquette); laws
> `工单律` v0.6 (battery-in-receipt ②, path law ③ — precedent `424b61b`). Git 2.54.0.windows.1 (§6).
>
> Evidence. Harm-case anchors read this session (`2026-12-13/14`, repair agent E12): commits `91ba993`
> and `30eaf61` via `git log`/`git show --stat`; the live shared-tree `git status --short` snapshot
> (§1 case B); `git worktree list` — five mounted worktrees (§2.5). Ledger: `docs/exp-ledger.jsonl:896`
> (skillmerge judged in a `wt`), `:908` (Windows EOL pit, case A family).
>
> Exit-codes. No new exit codes (design-only face; zero engine code in this effort by work order).
> Gate rc table stays `docs/push-gate-distributed.md` §3; §6 checks report pass/fail and own rc.

## 1. The three harm cases (`2026-12-13`, shared working tree)

All three happened on `2026-12-13` in one shared checkout. Each anchor below was read or run in this
session by repair agent E12; nothing is narrated from memory.

### Case A — EOL churn (`EOL 翻搅`)

Anchor: commit `91ba993`, read from `git log` this session:

> fix(ci): normalize EOL CRLF->LF on tools/skill_query.py (API push bypassed autocrlf and stored
> CRLF blob; restore LF canonical form, net diff = the one-line manifest_dir fix)

Mechanism: a blob landed through an autocrlf-bypassing path (an API push) and stored CRLF into the
object store; the canonical-LF normalization then rewrote every line of the file. In a shared working
tree that rewrite is visible to all concurrent agents at once: `git status` flips the file to modified
for every agent, harvest and measurement scopes pick up the churn, and a one-line fix presents as a
whole-file diff. Family precedent on this host: `docs/exp-ledger.jsonl:908` (a placeholder-replace
producing the four literal characters `\r\n` instead of a real CRLF — a batch file that "runs" with
zero actions; the assertion must count `chr(13)+chr(10)` bytes). Windows EOL hazards on this repo
family recur; the cure must be mechanical, not recalled per incident.

Cured by: §2 (isolation bounds the churn to one lane's checkout and index) and §5 (lane-level EOL
discipline; gate head-binding attributes any churn to exactly one claim).

### Case B — staging intermix (`暂存混交`)

Anchor: `git status --short` run by E12 this session on the repo's shared main checkout (`git worktree
list` entry 1). Live snapshot, abbreviated:

```
 M README.md            M docs/mcp.md                M tools/prm_route.py
 M README.zh.md         M docs/prm-calibration-ledger.jsonl
 M cw.sh                M tests/t_mcp_face.py        M tools/mcp_server.py
 M docs/CAPABILITY-INDEX.md                            M tools/prm_ledger.py
 M docs/elicitations.jsonl      M docs/exp-ledger.jsonl
?? docs/push-ledger.jsonl   ?? engine/plugins/push_gate.py
?? engine/plugins/push_gate_distributed.py             ... (20 untracked entries total)
```

Twelve modified plus roughly twenty untracked faces of at least four distinct owners (count faces,
push-gate agents, prm agents, doc agents) simultaneously pend in ONE working tree with ONE index.
Corroboration from a sibling agent's receipt of this same effort,
`docs/fullrepair-20261213/receipts/E9.json` blockers[1]:
`tools/mcp_server.py(-911)/prm_ledger.py(-337)/prm_route.py(-1231) 大幅在飞改动系他席面（E9 未触碰）`
— concurrent in-flight edits, logged because no mechanical boundary exists.

Mechanism: one shared index means any `git add` (especially `-A`/`.`) by one agent stages neighbors'
faces into its own commit scope. The only protection today is per-agent pathspec-limited commit
discipline — real and practiced (commit `1daf6ee`: "pathspec-limited to this one file, zero face
edits"), but it is human discipline per commit, not a mechanical boundary; one un-disciplined add
sweeps the tree.

Cured by: §2.3 — `git worktree` gives each checkout its own index by construction.

### Case C — dirty-tree harvest (`30eaf61 脏树 harvest`)

Anchor: commit `30eaf61`, read via `git show 30eaf61 --stat` this session (dated `2026-12-13`
08:46:18 +0800), message self-disclosure:

> `evolve(cycle9): re-harvest after normfast64 with --gate; harvest ran over the working tree including`
> `10 parallel-seat uncommitted faces (disclosed count from git status --porcelain: 11 entries = 10`
> `parallel-seat faces + this draft); fitness delta error -855 warn +367 vs baseline`

The commit's own stat is exactly one prose file (`docs/evolve-draft-cycle9-20261212.md | 90 +`), yet
the recorded fitness delta is error −855 / warn +367 against baseline: the measurement pass swept the
shared tree and aggregated ten concurrent agents' uncommitted state into the number. The disclosure
is honest, but the measurement face is polluted, and the pollution was preventable by no discipline
the harvesting agent could have applied alone — the dirt belongs to neighbors.

Cured by: §2.4 (harvest and measurement commands run `git -C <own-worktree>` and can only see the
lane's own faces) and §4 step 2 (harvest-set audit at wrap-up).

## 2. Per-lane worktree discipline

### 2.1 Layout and naming

- One worktree per lane: `<stream-root>/wt/<lane>`, branch `stream/<stream-id>/<lane>`.
- `<stream-id>` is the work stream's identifier (this effort: `fullrepair-20261213`); `<lane>` is the
  agent/lane id already used by the push gate (`[a-z0-9][a-z0-9._-]{0,63}`,
  `docs/push-gate-distributed.md:48`).
- `<stream-root>` is passed in by the dispatcher as an argument or environment value at stream open —
  never a machine-pinned absolute path in a committed face (path law `工单律` v0.6③; same incident
  family as commit `424b61b`: "resolve skill_query manifest_dir from script location, not dev-machine
  absolute path"). Derived, literal-constant-plus-position shapes only.

### 2.2 Creation

```
git worktree add -b stream/<stream-id>/<lane> <stream-root>/wt/<lane> <start-point>   # lane with a branch
git worktree add --detach <stream-root>/wt/<lane> <start-point>                       # read-only/measure lane
```

`<start-point>` is the work stream's base tip (last-green). The lane records the created worktree path
in its receipt. A lane that must move to a different base releases its claim (gate §7.3 head binding)
and re-creates the worktree; no in-place rebase of a shared-tree face, ever.

### 2.3 Isolation facts this protocol relies on

Each worktree carries its own HEAD and its own index (staging area); the object store is shared with
the main `.git`. Three consequences, one per harm case:

| isolation fact | harm case cured |
|---|---|
| staging (index) is per-lane by construction | B: no `git add` can reach a neighbor's faces |
| checkout bytes are per-lane; normalization churn stops at the lane boundary | A: one agent's EOL rewrite never flips another lane's `status` |
| a command scoped `git -C <wt>` observes only that tree | C: harvest sweeps exactly the lane's faces |

### 2.4 Boundaries (lane obligations)

1. An agent runs `git add`/`git commit`/`checkout`/harvest/measurement only inside its own worktree.
2. The main checkout belongs to the work-stream owner (`波主`); agents treat it as read-only citation
   surface.
3. Cross-lane reads go through committed objects (`git show <ref>:<path>`), never through a neighbor's
   working tree — a neighbor's uncommitted state is theirs; reading it is harvesting dirt (case C).
4. Long-lived one-off verification lanes use `--detach` and are removed after the check (see the two
   detached entries already mounted in §2.5 — legitimate shapes, but they must be registered and torn
   down, §4 step 7).

### 2.5 Practice being generalized

`git worktree list` run this session on this repo returns five entries: the shared main checkout, two
detached verify worktrees under the host temp directory, and two worktrees created `2026-12-13` for
the skillmerge fix (`_fix_skillmerge_20261213/wt`, `wt-986b2de`). The skillmerge judgment ran its
count_guard inside a worktree (`docs/exp-ledger.jsonl:896`:
`本地 suite 88/0/5＋wt count_guard 6/6`). The practice exists and works ad-hoc; this protocol makes
it uniform, named, and auditable.

## 3. Push-gate claim key with worktree identity (spec addendum `push-gate-distributed-v2`)

Design face only in this effort — zero engine code (work order `丁1` scope). The addendum is one key
and one ref-name discipline on top of `docs/push-gate-distributed.md`; everything else (holder order,
TTL, CAS shapes, journal, §7 dance) is inherited unchanged.

### 3.1 Claim ref name

```
refs/heads/rwf-push-claim/<lane>.wt<id>
```

The `.wt<id>` suffix stays inside the pinned lane charset (dots legal,
`docs/push-gate-distributed.md:48`), so the holder-order scan over `rwf-push-claim/*`
(`docs/push-gate-distributed.md:83`) matches unchanged. `<id>` is the lane's worktree short name
(the `<lane>` component of §2.1); one worktree never shares a ref with another.

### 3.2 Claim-object message

The claim metadata gains exactly one key after `pid:` (`docs/push-gate-distributed.md:32-38`):

```
rwf-push-claim/<lane>.wt<id>
lane: <lane>
head: <head>
ts: <epoch seconds, float>
ttl: <seconds>
host: <hostname>
pid: <pid>
worktree: <wt-id>
```

### 3.3 Semantics: identity, not exclusivity

The lock ref is still one per lane claim; the `worktree:` key binds claim → checkout → head so the
wrap-up audit (§4) can verify the pushed head was produced in the claimed worktree. It does not
create a second exclusivity dimension — two worktrees of one logical lane are two logical workers and
use distinct derived lane ids, per the existing rule `distinct lane ids per concurrent logical worker`
(`docs/push-gate-distributed.md:164-165`).

### 3.4 Back-compat

A claim object without `worktree:` is a v1 row; `verify` accepts it as lane-scope. v2 lanes always
carry the key; a v2 claim missing the key fails loud at `verify` (rc 4 family: unreadable/tampered —
never a silent downgrade, `docs/push-gate-distributed.md:69-70`). rc table unchanged.

### 3.5 Registration (deferred)

Fragment for the dispatcher to apply when the gate face is implemented (mirroring
`docs/push-gate-distributed.md:230-234`); one line, inline so the cast-date path stays a citation:

`{"name": "push_gate_distributed", "module": "engine/plugins/push_gate_distributed.py", "gate_ver": "push-gate-distributed-v2", "addendum": "docs/fullrepair-20261213/designs/worktree-isolation-v1.md"}`

The untracked face `engine/plugins/push_gate_distributed.py` already sits in the shared tree (§1
case B snapshot); its v2 key belongs to whichever agent owns that file — not this design agent.

## 4. Wrap-up merge order (`收口合并序`)

Deterministic order, executed by the work-stream owner after agents report; steps 1-4 are lane-side,
5-7 owner-side. Every step fails loud — no partial integration, no silent downgrade (pipeline shape
of `docs/contrib-isolation-protocol-v1.0-20261113.md` §3).

1. **Battery green in the lane worktree.** The lane's own selftest/battery runs inside its worktree
   and the rc lands in the agent's receipt (`工单律` v0.6②). A battery run against a neighbor's tree
   is not evidence (case C).
2. **Harvest-set inspection.** `git -C <stream-root>/wt/<lane> status --porcelain` must enumerate only faces
   the work order grants this lane; any foreign face halts the lane with a blocker. This is case C's
   rule turned into a check the producer runs before the work-stream owner can.
3. **Pathspec-limited commit(s)** on the lane branch, inside the worktree (precedent `1daf6ee`).
4. **Claim, verify, push, release** through the v2 gate claim with `head` = lane branch tip; release
   in a finally shape (`docs/push-gate-distributed.md` §7.1/7.2/7.4). Push URL discipline per gate
   §8.
5. **Merge in deterministic order.** The work-stream owner merges lane branches ascending by the
   claim's `(ts, lane)` as stamped at claim time — the same deterministic holder order the gate uses
   (`docs/push-gate-distributed.md:81-93`) — unless the work order pins an explicit `收口序`.
   Fetch-first before each merge (`docs/contrib-isolation-protocol-v1.0-20261113.md:218-219`).
6. **Shared append-only books merge by append-union only.** Ledger faces (`docs/*.jsonl`) and other
   append-only books are never line-merged from two independently regenerated sides — the
   regenerate-on-current-line rule of `docs/contrib-isolation-protocol-v1.0-20261113.md:187-190`
   generalized to work-stream ledgers. JSONL appends are written with `newline="\n"` (the `JSONL 律`).
7. **Teardown.** `git worktree remove <stream-root>/wt/<lane>` then `git worktree prune`; the
   work-stream record notes the removal. An unmerged lane keeps its worktree and files a blocker — a
   worktree is never deleted with unpushed committed work in it.

## 5. Lane-level EOL discipline

1. Canonical form is LF in the object store — the `91ba993` normalization is the canonical ruling.
   Before commit a lane checks the attribute state (`git check-attr text eol -- <path>`) for faces it
   is about to land.
2. A whole-file EOL-only diff on a file the lane did not touch is a stop-and-file-blocker event: it is
   either a neighbor's churn (case A shape) or a local config fault. The lane never "quietly includes"
   it in a harvest set.
3. All pushes go through the gate. Case A's CRLF blob arrived through an autocrlf-bypassing API push;
   the v2 claim's `worktree:` + `head:` binding means any later EOL churn is attributable to exactly
   one claim, one lane, one tree.

## 6. Mechanical self-checks (git-native, runnable today)

| id | command shape | pass criterion |
|---|---|---|
| c1 | `git -C <stream-root>/wt/<lane> rev-parse --git-dir` | resolves into the per-worktree gitdir (`.git/worktrees/...`), different per lane |
| c2 | `git -C <stream-root>/wt/<lane> status --porcelain` | enumerates only the lane's owned faces (§4 step 2) |
| c3 | `git check-ref-format --branch <lane>.wt<id>` | rc 0 (charset fits the claim ref grammar) |
| c4 | `git worktree list --porcelain` | every entry maps to a live lane receipt; stale entries pruned |
| c5 | `git -C <stream-root>/wt/<lane> diff --stat` | no EOL-only whole-file churn on untouched faces (§5.2) |

## 7. Adoption requirements (numbered for work orders)

1. Every work stream whose work order grants two or more agents write access to the repo adopts this
   protocol; single-lane efforts may keep the main checkout.
2. The dispatcher provisions `<stream-root>/wt/<lane>` at stream open; the lane verifies c1 at start.
3. Lane id = the push-gate lane id; worktree id is derived from it; one lane, one worktree, one claim.
4. No agent writes outside its own worktree (§2.4); violation = blocker, not a style note.
5. Pushes carry the v2 `worktree:` claim key once the gate face implements §3; until then v1 claims
   are acceptable with the worktree path recorded in the agent's receipt.
6. Wrap-up runs §4 in order; the work-stream owner may not merge a lane that skipped step 1 or 2.
7. Append-only books land only through step 6's append-union rule.
8. Worktrees are torn down in step 7; `git worktree list` must be clean at stream close (c4).
9. Harm-case anchors (`91ba993`, `30eaf61`, live status snapshots) are citable precedents for gate and
   work-stream records; new incidents of the same family cite this protocol's clauses.
10. This protocol composes with `rwf-fanout-primitive-v1` (§6 there): a fanout agent that writes code
    takes a worktree lane; a read-only judge agent is bounded by its read/forbidden set instead.

## 8. Relation to existing protocols, and non-goals

- Extends `docs/contrib-isolation-protocol-v1.0-20261113.md`: the worktree lane is the fourth lane
  form (after subdirectory, namespaced, topic-branch); its intake still runs that protocol's §3
  pipeline at merge time.
- Extends `docs/push-gate-distributed.md` by the v2 addendum of §3; inherits its trust model
  (advisory-with-teeth; git push permissions remain the real boundary).
- Non-goals this effort: implementing the v2 gate key (engine face, another agent's file), server-side
  enforcement, cross-machine worktree synchronization, and automatic conflict resolution — step 5
  stops at the deterministic order; content conflicts follow the regenerate rule, by tools, not by
  hand (`docs/contrib-isolation-protocol-v1.0-20261113.md:190`).
