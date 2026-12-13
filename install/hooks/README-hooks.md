# README-hooks — #token live coordination hooks (install/hooks)

Face: token registry + UserPromptSubmit hook for the round3 coordination
system. Merged decision basis: `tokens-hooks-decision.json` (present on disk,
so the degraded discussion-six-candidates path was NOT taken; `degraded_basis`
is recorded `false` in the registry). Date: 2026-12-12.

## Files

| file | role |
|---|---|
| `tokens-hooks-decision.json` | merged decision (8 accepted token units + 5 hook points with strengths) |
| `tokens.json` | runtime registry, joined from the decision + the 8 routing atoms; consumed by the hook |
| `rwf_live_hook.py` | the hook script (pure stdlib, zero network, never blocks) |
| `emit_tokens_registry.py` | regenerates `tokens.json` from decision + atoms, selftest included |
| `derivation-token-tree.md` | token tree derivation volume (P1-P5 criteria, R2 counting, cap 16) |
| `derivation-hook-strength.md` | hook strength derivation volume (C1-C4 criteria, decision rule) |
| `derivation-cost-model.md` | blast-radius cost model (shared C-blast definition, J1-J7) |
| `ADJUDICATION-tokens-hooks.md` | final adjudication volume (mechanical merge, divergence ledger) |

Formal-derivation pointers: the criteria tables live in the three derivation
volumes and are unified in `ADJUDICATION-tokens-hooks.md` section 3; the
machine-readable verdicts live in `tokens-hooks-decision.json`; every strength
line below is carried verbatim in that file's `criteria_lines`.

## Token tree (accepted = 8 units, rejected = 2 candidate forms)

```
root (#token tree, blast cap 16, counting rule R2)
|-- #live         RT-01             steps 12  ACCEPT leaf
|-- #clean        RT-07             steps  6  ACCEPT leaf (free seats 2/2)
|-- #audit        RT-05             steps  5  ACCEPT leaf
|-- #transcribe   RT-08             steps  3  ACCEPT leaf (free seats 1/1)
|-- #dispatch     RT-06             steps  9  ACCEPT leaf
`-- #heavy        RT-02+03+04       steps 41  REJECT as leaf (FAIL C-blast, 41 > 16 -> forced split)
    |-- #heavy-verify   RT-03+RT-04   steps 16  ACCEPT
    |-- #heavy-plan     RT-02(front)  steps  8  ACCEPT
    `-- #heavy-build    RT-02(rear)   steps 16  ACCEPT
```

Rejected forms, recorded at the same price as accept forms (adjudication
ML-3): `#heavy-as-leaf` (FAIL C-blast 41 > 16) and the grandchild split
candidates (parents stop at exactly 16, "exceeds" = strictly greater, so a
further split is not mandatory). `#heavy` itself stays in the registry as a
`route_face` entry: the hook answers with a child-pointer block instead of an
unknown-token warn.

Every unit carries `cascade: ["intake", "zeroth", "channel"]` - the context
block walks the prompt through intake (the `mcp__rocqwash__task_intake` call),
the zeroth-step four gates, then the channel (skills and MCP tools named on
the card).

## Hook strength table (decision rule: block iff C1 and C2 and C3 and C4)

| # | hook point | C1 reversible | C2 zero-tolerance-class | C3 measurable | C4 blast | strength | action |
|---|---|---|---|---|---|---|---|
| a | index-staleness-at-session-start | yes | no | no | no (borderline) | **warn** (1/4) | WARN line + regen suggestion, non-blocking |
| b | task-without-intake | yes | yes | yes | yes | **block** (4/4) | missing typed zeroth declaration -> mechanical reject of the task order (fail-closed on missing declaration, fail-open on hook error) |
| c | token-unknown-or-misspelled | yes | no | no | yes | **warn** (2/4) | WARN + closest tokens; prompt proceeds unchanged, no new interception layer |
| d | escalation-class-channel-without-human-stamp | yes | no (primary family = authorization, not fake-green) | no (hard: the escalation valve is the statutory unstamped path) | no (borderline) | **warn** (1/4) | WARN with channel + payload class echo |
| e | prm-zero-tolerance-seed-hit | yes | yes | yes | yes | **block** (4/4) | seed hit -> mechanical reject of that acceptance/ledger row |

Split: block 2 points (b, e), warn 3 points (a, c, d). Point (d) carries a
co-recorded line (adjudication 4.B): a narrowed "unstamped outbound of
self-closed payloads" reading would hold C2, but C3 still requires ledger
evidence that the narrow-scope false-block rate is below threshold; merged by
precedence C2 > C3. The true block subclass of (d) - irreversible writes
(protected-branch push / runner restart / in-use runtime migration,
cw-ci-sop L11/L12 precedent family) - is registered as a candidate new
hook-point ticket and is NOT merged into this point.

## Human-stamp flags as rendered by the hook

The decision marks no block-class stamp requirement. The two block points
(b, e) reject mechanically and idempotently - re-declare and re-send, or
append a correction line (history is never rewritten) - so no stamp is
involved. The one point named after a stamp (d) is warn: an unstamped
escalation-class launch gets a WARN line only. The hook renders all three as
`[HUMAN-STAMP FLAGS]` lines in the context block, with the rules above.

## Hook behavior contract (rwf_live_hook.py)

| input | output | exit |
|---|---|---|
| no leading `#token` | zero stdout, registry not read (zero mutation) | 0 |
| known token | `{"additionalContext": "<context block>"}` (single key, strict-schema safe) | 0 |
| `#heavy` (route face) | child-pointer block + zeroth gates | 0 |
| unknown / misspelled token | WARN block + closest tokens (warn, never blocks) | 0 |
| hook internal error | WARN block (fail-open downgrade) | 0 |
| any prompt | the hook never exits 2 | - |

Input forms: full UserPromptSubmit JSON (`prompt` key) or plain text (lane-host
degraded form). Full-width `#` is accepted next to ASCII `#`. Registry path:
`tokens.json` next to the script, override with `RWF_TOKENS_JSON`.

## Verification (all run 2026-12-12, rc0 on record)

```
python -I emit_tokens_registry.py --selftest   # join + strengths + coverage asserts
python -I rwf_live_hook.py --selftest          # 10 vectors (parse/known/unknown/none/route face/fullwidth/stdin forms)
printf '{"prompt":"#live CI went red again"}' | python -I rwf_live_hook.py    # context block, rc0
printf '{"prompt":"plain prompt no token"}' | python -I rwf_live_hook.py      # 0 bytes, rc0
```

## Honest notes

- `mcp__rocqwash__task_intake` is the Phase-2 thin engine, pending on the
  dispatcher side (round3 corpus receipt); the context block carries the call
  instruction plus a degrade note - until the face lands, the typed
  declaration goes in the first reply and routing stays with the dispatcher
  seat.
- The `additionalContext` output key follows the ZCode configuration guide
  (hooks section, strict stdout JSON schema). Live-wire check after
  registration: fire one token prompt and read the hook record in the ZCode
  log. No live `config.json` was touched by this seat (write scope).
- bak-first: every file in this chapter was minted new; no prior object
  existed to back up (directory state verified before minting). INSTALL.md
  likewise did not exist and was created carrying the hooks chapter.
- PRM/MCP feedback ledger: this seat made zero PRM/MCP calls during the wave
  (local file and shell tools only) - zero feedback lines, recorded as such.
