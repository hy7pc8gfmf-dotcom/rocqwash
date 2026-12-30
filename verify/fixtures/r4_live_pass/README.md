# r4_live_pass - bundled clean-extraction fixture for `verify/r4_conjunction.py`

## What this fixture is

A minimal three-source artifact set shaped after the gate's embedded selftest
class 1 (`verify/r4_conjunction.py` selftest, `selftest()` clean-fixture block):

- `scope/leaf.v` - one `.v` file free of all five R4 patterns (no `Let ... Mod.`,
  no `Class`, no `Section ... Setoid`, no `Context {`, no `Fixpoint ... : Type`).
- `bare_products/` - one `.ml`/`.mli` pair with zero `Obj.magic` lines.
- `probe_products/` - one `.ml`/`.mli` pair with zero `Obj.magic` lines and zero
  `type X = __` erasure lines.

The paired directory `verify/fixtures/r4_live_red/` carries the identical shape
with exactly one `Obj.magic` on the bare `.ml` face, so the gate's RED path is
exercised next to its PASS path.

## Acceptance commands (from the repository root)

```bash
python3 -I verify/r4_conjunction.py --selftest
# rc 0; prints the R4-CONJUNCTION-SELFTEST PASS summary (three vector classes)

python3 -I verify/r4_conjunction.py \
  --scope verify/fixtures/r4_live_pass/scope \
  --bare-dir verify/fixtures/r4_live_pass/bare_products \
  --probe-dir verify/fixtures/r4_live_pass/probe_products
# rc 0; prints VERDICT: PASS

python3 -I verify/r4_conjunction.py \
  --scope verify/fixtures/r4_live_red/scope \
  --bare-dir verify/fixtures/r4_live_red/bare_products \
  --probe-dir verify/fixtures/r4_live_red/probe_products
# rc 1; prints VERDICT: RED with dirty_sources=[bare]
```

(`--out-dir` is never pointed into the repository; evidence files belong in a
caller-named temporary directory.)

## Honest boundary

This fixture demonstrates the gate's verdict paths on bundled artifacts. It
changes no standing verdict by itself. The standing verdict it once pointed at
has moved: since 2026-12-24 (wave RW-UPG6 V-1) the repo-scoped run over the
`verified/` tree reads VERDICT: PASS (rc 0) over the canonical products in
`verified/extraction-products/` (bare 68 + probe 40 files, magic 0/0 both
faces, five-pattern net clean across 35 files; the two former stations were
adjudicated false_positive - P5 implicit-binder shape - and corrected). The
coverage boundary is recorded beside those products
(`verified/extraction-products/ADJUDICATION-five-pattern-stations-20261224.md`):
the products cover the 34 modules that compile under the pinned toolchain;
`cure_invariants` carries a standing baseline compile red (its own gap
registration) and therefore no extraction product. Without `--bare-dir` /
`--probe-dir` the gate still reads PARTIAL for any missing source - never
PASS (`verify/r4_conjunction.py`, `conjoin()`).

## Negative-sample note (P5 station shape)

An implicit-binder type annotation `{A : Type}` on a `Fixpoint` satisfies the
P5 regex (`^Fixpoint +.*: *[Tt]ype`) even when the declared return type is
`nat`. The standing live station at `verified/protocol/RoundSupport.v:33`
(`Fixpoint count_with {A : Type} ...`) is exactly that shape. Per the gate's
own law, pattern hits are stations for per-cluster adjudication, never
verdicts by themselves.
