# Push Gate, Distributed Form (`rwf-push-claim/<lane>`)

Face: `engine/plugins/push_gate_distributed.py` (this file is its contract)
Gate version: `push-gate-distributed-v1`
Scope: remote-visible push-claim protocol for lanes that push to a shared remote
Relation to `plugins/push_gate.py` (local form, `push-gate-v0.1`): the local
gate serializes lanes on one host through a lock file under `.git/`; it cannot
arbitrate cross-machine races because other hosts never see that file. For any
push window shared across machines the distributed gate is the canonical form;
the local gate stays valid for single-host single-repo serialization only.

## 1. Why the claim must be remote-visible

Precedent 2026-12-12 (recorded in the project memory card `mu-gap-verdict-20261210`):
a four-commit land was pushed to the remote main by one lane while a concurrent
lane pushed past it; the first land was silently left behind and survived only
locally. Both lanes were individually compliant with the local gate; the lock
file they used was invisible to each other. A push window can only be arbitrated
by state that every contender can read and write over git itself - hence a
claim branch per lane on the shared remote, with no other infrastructure.

## 2. Remote state layout

```
refs/heads/rwf-push-claim/<lane>    one claim branch per lane
```

The branch tip is a claim-object commit. Its message carries the claim
metadata, pinned schema, one `key: value` line each after the commit headers:

```
rwf-push-claim/1
lane: <lane>
head: <head>
ts: <epoch seconds, float>
ttl: <seconds>
host: <hostname>
pid: <pid>
```

The tree is empty; all state lives in the message. A renewal appends a child
commit (`parent` = previous tip), so the branch history is an audit trail of
the window: who claimed, for which head, when, and every extension.

`head` is the commit sha the lane intends to land. `ts` is written by the
claimant's clock. `ttl` defaults to 1800 seconds (`--ttl` overrides).

Lane id: lowercase `[a-z0-9][a-z0-9._-]{0,63}`. Head id: `[A-Za-z0-9._/-]{1,80}`.

## 3. API and exit codes

```
push_gate_distributed.py claim   --remote R --lane L --head H [--ttl S] [--repo DIR]
push_gate_distributed.py verify  --remote R --lane L --head H [--repo DIR]
push_gate_distributed.py release --remote R --lane L [--repo DIR]
push_gate_distributed.py selftest
```

`--remote` accepts a URL, a local path, or a remote name resolvable through
`--repo` (default name `origin`). `--repo` (default `.`) locates the local
journal `docs/push-ledger.jsonl`; the claim state itself never touches the
working repo.

| rc | meaning |
|----|---------|
| 0  | operation granted / verified / released |
| 1  | selftest failed |
| 2  | usage error (bad lane, bad head, missing argument) |
| 3  | rejected - the output names the holder or the cause (contract-compatible with the local gate) |
| 4  | claim object unreadable or tampered - fail loud, never a guess |
| 5  | git plumbing or transport failure - fail loud |

Rejections (rc 3) print and return; they are not journaled (same as the local
gate). Grants, releases, and stale reclaims append journal rows.

## 4. Holder order and race resolution

Two lanes can scan an empty namespace at the same moment; ref creation cannot
be made mutually exclusive across lanes because each lane writes only its own
branch. The protocol therefore closes the race with a deterministic holder
order instead of a mutual-exclusion primitive:

1. `claim` scans all `rwf-push-claim/*` refs, reads every claim object, and
   blocks (rc 3, holder named) when a foreign claim is live and its
   `(ts, lane)` sorts before this claim's imminent `(now, lane)`. Expired
   foreign claims are stale-released on the spot (delete + journal note).
2. The lane creates its claim branch with an atomic create-if-absent CAS
   (`git push --force-with-lease=<ref>:` with empty expect).
3. `claim` re-scans all claim refs after its own branch exists and enforces
   the same order with the real timestamps: if a foreign live claim sorts
   earlier, the lane backs off - it deletes its own branch and returns rc 3.
   The loser is decided identically on every host because the comparison
   inputs are the committed timestamps, not local opinion.
4. `verify` re-enforces the same order immediately before a push may proceed.

Residual window: between the last verify and the actual `git push` there is
an unavoidable client-side gap - no server-side hook is required by this
protocol, so nothing enforces order inside that gap. The dance in section 7
keeps the gap short; the TTL bounds the damage; a holder that finds its claim
gone at verify time re-claims and retries.

A claim whose `ts` lies in the future (clock skew or a hostile future-lock)
does not block a fresh claim: future timestamps sort later and lose the
holder order. Squatting is therefore bounded by TTL, not extendable by
backdating or postdating.

## 5. TTL, skew, expiry, crash recovery

- TTL default 1800 s; `--ttl` overrides; the claim stores its own TTL.
- Clock skew tolerance: 60 s on the expiry side (a claim expires at
  `ts + ttl + 60`). Hosts are assumed NTP-synced; a clock-ahead holder loses
  the holder order and is rejected at its own verify.
- Expiry makes the claim stale; any lane may stale-release it (delete + a
  `push-claim-stale-released` journal row) and reclaim. A stale release that
  races a concurrent renewal is detected by a post-delete re-scan and noted;
  the renewed holder must re-claim (its verify will fail, never pass silent).

Recovery matrix:

| crash shape | state left behind | recovery |
|---|---|---|
| holder crashed before release | live claim branch | expires after TTL; any lane stale-reclaims |
| holder crashed mid-claim | claim branch, no local journal | remote ref is the only truth; verify/release work with no local state |
| claim object corrupt, commit date old | unreadable branch | commit-date fallback marks it dead; reclaimed like a stale claim |
| claim object corrupt, commit date recent | unreadable branch | rc 4 fail loud - a possibly live claim is never touched on a guess; a human inspects and deletes by hand |
| branch deleted externally | verify reports rc 3 no-claim | holder re-claims |
| CAS lost twice on the own branch | concurrent same-lane writer | rc 5 fail loud, inspect by hand |

## 6. Git primitives (measured, git 2.54.0.windows.1)

| primitive | command shape | observed |
|---|---|---|
| create-if-absent CAS | `push <new>:<ref> --force-with-lease=<ref>:` | rc 0 when absent; rc 1 "stale info" when the ref exists |
| renewal CAS | `push <new>:<ref> --force-with-lease=<ref>:<sha>` | refuses a wrong expect, passes the correct one (non-ff allowed under a valid lease) |
| delete CAS | `push --delete <ref> --force-with-lease=<ref>:<sha>` | lease NOT honored on deletions: a stale expect still deletes |
| delete idempotency | `push --delete <absent ref>` | rc 0 with a remote warning |

Consequences: creates and renewals get true compare-and-swap; deletion gets
an optimistic form (delete, then re-scan). The selftest pins all four rows,
so a git upgrade that changes any row fails the selftest instead of the
protocol.

## 7. The mandated dance (lane adoption requirements)

A lane adopts the distributed gate by binding its push procedure to this
order. Requirements, numbered for reference in work orders:

1. **Claim before push.** Every push to the shared remote runs
   `claim --lane <id> --head <sha-to-land>` first. rc 3: do not push; record
   the holder; back off and re-claim later (backoff bounded by the existing
   push-retry policy, no more than six attempts).
2. **Verify immediately before push.** After the window's work is done and
   again right before the `git push`, run `verify --lane --head`. rc 3 or
   rc 4: do not push. The verify re-check is what shrinks the residual
   window of section 4 to the push command itself.
3. **Head binding.** If the head changes inside the window (rebase, merge,
   amended commit), release and re-claim with the new head. A verify against
   a stale head fails by design.
4. **Release in a finally block.** `release --lane` runs even when the push
   fails, so a failed push never leaves a live claim to burn TTL. Release is
   idempotent.
5. **Renewal, not stacking.** A long window re-claims the same lane id;
   renewals chain commits on the claim branch (the audit trail). A second
   process of the same lane renews the same branch - distinct lane ids per
   concurrent logical worker.
6. **Fail-loud codes.** rc 4 / rc 5 halt the push and escalate; no retry
   loop, no local workaround, no silent downgrade.
7. **Lane id discipline.** One stable id per logical lane; the id is
   self-declared and only push permissions back it (section 10); do not
   reuse an id for a different worker inside a running window.
8. **Journal continuity.** The gate appends to `docs/push-ledger.jsonl` with
   the same six-key row envelope as the local gate; lanes must not parse or
   rewrite the journal as a source of claim truth - the remote refs are the
   truth, the journal is local audit.

## 8. Remote URL discipline (insteadOf rewrite hazard)

Measured host-level fact (same memory card, 2026-12-12): the global
`.gitconfig` carries an `insteadOf` rule that silently rewrites
`github.com/hy7pc8gfmf-dotcom/rocqwash` to a local mirror path. Any
literal-URL `ls-remote`/`push` through the rewritten name returns
false-green against the local mirror instead of the true remote. Gates that
must see the true remote resolve the remote through the uppercase-host bypass
form (`https://GitHub.com/...`), and a claim/verify result is only trusted
when the URL it reached was resolved through that bypass. The `PUSH_CONFIRMED`
discipline (ls-remote readback equals the local commit) applies unchanged on
top of this gate.

## 9. Journal

Rows append to `docs/push-ledger.jsonl`, one JSON object per line, keys
exactly `{"gate_ver","head","kind","lane","note","ts"}` (sorted on write).
Kind vocabulary is pinned to the local gate's three kinds:
`push-claim`, `push-release`, `push-claim-stale-released`; notes carry
`renewed`, `renewed-after-race`, `idempotent`, `stale`, and recovery remarks.
`gate_ver` is `push-gate-distributed-v1`, so rows of the two gate forms are
attributable in one shared ledger.

## 10. Trust model

Claims are advisory-with-teeth: the gate refuses a push without a valid
claim, but git push permissions remain the real boundary. The lane id is
self-declared - anyone with push access can create, renew, or delete any
claim branch. The protocol's guarantees are ordering (deterministic holder
order), visibility (all contenders read the same refs), and boundedness
(TTL); it does not authenticate identities. Claim objects carry lane, head,
host, pid only - no secrets.

## 11. Selftest contract

```
python -I engine/plugins/push_gate_distributed.py selftest    # rc 0 = pass
```

Runs against a local bare remote - zero network. Vectors v1-v13: lifecycle
(claim/verify/release/verify-after-release), concurrent-claim rejection
naming the holder, renewal and head rebinding, TTL expiry with stale-release
journaling, crash recovery (old garbage reclaimed, recent garbage rc 4,
mid-claim remote-authoritative verify), holder-order tie-breaks at claim and
verify (earlier `(ts, lane)` wins regardless of lane name order), release
idempotency, ledger envelope assertions, and renewal CAS refusal/passage.
rc 0 is the pass criterion; any FAIL line or a nonzero rc means the gate
must not be used.

## 12. Registration

The engine registry slot registration is deferred (outside this file's write
scope). Fragment for the dispatcher to apply:

```
{"name": "push_gate_distributed", "module": "engine/plugins/push_gate_distributed.py",
 "face": "claim|verify|release|selftest", "gate_ver": "push-gate-distributed-v1",
 "spec": "docs/push-gate-distributed.md"}
```

## 13. Honest drift (registered, not hidden; fullrepair-20261213)

Two gaps between this contract and the paths that actually push today.
Both are recorded here so the doc never overclaims the gate's reach.

**13.1 The API push-shore path is currently exempt from the gate.** The
gate is adopt-in: it binds exactly the lanes that run the section 7 dance
through `push_gate_distributed.py claim/verify/release`. A push performed
through an API or harness shore - the host-side/MCP-layer push, a tool
calling `git push` directly, any lane that never invokes this face - is
not intercepted by anything: the protocol requires no server-side hook
(section 4), so there is no enforcement point that could catch a push
that skips the gate. Adoption is procedural discipline, not a technical
interception. Any claim that "the gate serialized all pushes" is false
until an enforcement point exists; lanes that must see true
mutual exclusion keep adopting section 7 by hand, and reviewers treat an
ungated `PUSH_CONFIRMED` as unserialized.

**13.2 `claim(new_sha)` - the mid-window head rebind - is a v0.6.1
contract candidate, not a v1 feature.** Today the head is fixed at
claim time and section 7.3 mandates release + re-claim when it changes.
Measured code fact: `cmd_claim` on a live own claim takes the renewal
path (parent = current tip, note `renewed`) and builds the renewal
commit with whatever `head` argument is passed - so `claim --head NEW`
on a live claim does rebind silently, an accident of implementation
that this doc never promised. What saves the invariant is `verify`: it
compares the claim head to the push head and fails on mismatch
(`verify failed - claim head ... != push head ...`), so a caller
holding the old head cannot push through a rebound claim; but the
renewal chain now carries two heads under one note. v0.6.1 candidate:
a first-class `claim(new_sha)` rebind - the renewal commit names the
new head, the journal note says `rebound` (not `renewed`), and section
7.3 is amended to prefer rebind over release + re-claim. Until that
lands, the documented procedure stays release + re-claim (7.3), and the
silent-renewal rebind above must be treated as an undocumented shape,
not relied upon.

