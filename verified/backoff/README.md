# verified/backoff — P0 backoff specimen (wave coq-p0-backoff-20261215)

CI-only Rocq 9.3 verification lane for the HTTP retry backoff layer
(`tools/_http_backoff.py`): a Q-domain Coq model, a structural theorem
battery, and a frozen-vector differential bridge. Charter of record:
`跨线资产/分析与工单/SHARED-coq-p0-backoff-20261215.md` (section 2 is the
acceptance battery; section 0 is the F-1 ruling). Local Rocq 9.1 legs are
unconstitutional for this wave — every compile/audit/extract evidence
line below is carried by the CI ubuntu runner (`opam` Rocq 9.3).

## Files

| File | Role | Writer |
|---|---|---|
| `backoff_model.v` | three pure Set-carried functions: `is_retry_status` (403/429/5xx), `backoff_delays` (length n, Q values 2/4/8/...), `parse_retry_after` (delay-seconds -> Q, explicit None class); `Defined` transparent, zero Prop on statement faces, zero axiom/Admitted | p0-b model seat |
| `backoff_theorems.v` | theorem battery: `delays_length` / `delays_positive` (T6 non-negativity, Q-domain form) / `delays_zero_empty` / `negative_invalid` (error shape) / parse shape classification / `is_retry` classification completeness; `Print Assumptions` after every named constant | p0-c theorem seat |
| `diff_bridge.py` | frozen-vector differential bridge: Python capture of `tools/_http_backoff.py` vectors x Coq `Compute` capture, exact-decimal byte comparison (zero float comparison) | p0-d bridge seat |
| `../.github/workflows/coq-verify.yml` | ubuntu + opam Rocq 9.3 recipe (ported from the live ConstructiveWorld Main 9.3 lane), runs the whole battery, emits one JSON verdict artifact | p0-e CI seat |

## The four-proof battery (SHARED section 2, all legs on CI Rocq 9.3)

A landing is green only when all four proofs are green on the same run:

1. **Proof 1 — clean compile.** `coqc` compiles `backoff_model.v` then
   `backoff_theorems.v` with `rc=0` under Rocq 9.3 (single root
   `-Q verified/backoff ""`). Syntax correctness is carried by CI
   iteration; the first CI round doubles as the interface-evidence round.
2. **Proof 2 — Print Assumptions Closed.** Every theorem-like
   declaration discovered in the two `.v` files answers `Closed under
   the global context` (PA driver over discovered names), and the
   vernacular forbidden-word scan (Axiom / Admitted / Parameter /
   Conjecture / Abort / Unset Checking at declaration positions) is
   zero.
3. **Proof 3 — coqchk.** Independent kernel re-verification
   `coqchk -o -Q verified/backoff "" backoff_theorems` returns `rc=0`
   with the axioms report all `<none>`.
4. **Proof 4 — differential bridge.** `python3 verified/backoff/diff_bridge.py`
   compares the 39 frozen vectors (36 canonical + 3 F-1 whitelist rows)
   and exits 0 with `mismatches: []`. Every comparison is
   canonical-exact-decimal string equality (`Decimal(repr(f))` ->
   `Fraction`); float equality is never used. The Coq-side capture file
   is `verified/backoff/coq_compute_output.txt`, line grammar
   `<vector_id> = <face>` — format authority:
   `findings/diff-bridge-conventions-20261215.md` in the wave volume.

Toolchain gates riding the same run (constitution BLOCK-93): the `coqc
--version` parse must be 9.3.x, and every produced `.vo` must carry the
90300 magic anchor `436f7121 000160bc`. The single JSON verdict
(`coq-verify-verdict.json`) uploads as the CI artifact.

## F-1 ruling ledger (SHARED section 0, pinned 2026-12-15)

- **Model domain = Q (exact rationals).** Delay values (2/4/8 seconds)
  are exactly representable in Q. No IEEE 754 float enters the Coq
  model, the kernel, or the extracted face.
- **T6 reading = digits invariant.** `parse_retry_after` accepts exactly
  the RFC 7231 `1*DIGIT` language. The `float()` full-grammar mirror is
  banned from the model: under the mirror reading T6 is false (the
  `nan` counterexample). Statement face of record:
  `Theorem parse_nonneg : forall v q, parse_retry_after v = Some q -> (0 <= q)%Q`.
- **Python-side cross-check rule.** Every Python float output is compared
  through its exact decimal interpretation (`2.0`/`4.0`/`8.0` — no
  rounding step); the bridge compares exact decimal text byte-for-byte.
- **Registered divergence whitelist.** `"nan" -> nan`, `"inf" -> inf`,
  `"-0"/-0.0 -> -0.0` (model side `None`; `-0` agrees at `0` on the
  exact-decimal face), plus the `float()` superset grammar rows
  (`1e2`, `1_0`, `+15`, `15.`, `15.9`, whitespace, unicode digits —
  Python accepts, model returns `None`). Full account:
  `findings/p0a-f1-registration.md` in the wave volume.

## Re-verify command lines

CI lane (the standard of record for this wave — pushes to a PR run the
whole battery automatically, verdict artifact `coq-verify-verdict`):

```
# the workflow does, in order: version gate -> forbidden-word scan ->
# clean compile -> capture + PA driver -> .vo magic anchor -> coqchk ->
# diff bridge -> single JSON verdict
.github/workflows/coq-verify.yml   # on: pull_request
```

Local re-checks (Python legs only; the Coq legs stay CI-only this wave —
any local `.v` compile needs the chartered 9.3 binary in its explicit
path form, never the bare retired `coqc` name):

```
python -I tools/_http_backoff.py --selftest          # sibling tool green
python -I verified/backoff/diff_bridge.py --selftest # 7 offline legs green
python -I verified/backoff/diff_bridge.py --coq-file <capture.txt>
```

Expected bridge stdout: the `bridge-mode: ...` label line, then exactly
one JSON line `{"vectors":39,"matched":M,"mismatches":[...]}`;
exit 0 = zero mismatches, 1 = mismatches present (red is data),
2 = fail-loud structural stop. With no capture file the honest verdict
is 39 x `coq_file_absent`, exit 1 — a missing artifact is never a skip.

—— p0-f landing seat 2026-12-15 · wave coq-p0-backoff-20261215 ——
