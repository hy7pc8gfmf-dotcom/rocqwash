# ADJUDICATION-five-pattern-stations-20261224

The five-pattern adjudication record for the two standing stations of the R4
extraction audit, plus the landing record of the extraction products this
directory carries. Wave RW-UPG6-20261224, item V-1, seat impl6-v1, lane A,
date 2026-12-24, baseline e039b294. Item chain: INPUT
`INPUT-升级建议清单与参考-20261224.md:35-43`; shared brief `SHARED-UPG6-20261224.md`
§0.3/§2/§3 (the verified/*.v read-only row carries this two-station correction
exception verbatim); gap register `gaps.md` GAP-[RWUPG6]-[1..4].

## 1. The two stations, both false_positive

The gate's fifth pattern (`P5_bare_order_value`, regex `^Fixpoint +.*: *[Tt]ype`,
`verify/r4_conjunction.py:66-68`) hunts type-level recursive Fixpoints - the
family that erases to `type X = __` in extraction products (cw-ci-sop clause R4
pre-scan mode 5). Both stations below carry the token `: Type` inside an
implicit-binder annotation `{A : Type}`, not as a conclusion sort. The
conclusion sorts are `bool` and `nat` - Set-carried data vocabulary. Neither
definition is a bare ordering value and neither produces an erasure position.
Verdict for both: false_positive (P5 implicit-binder shape).

### Station 1 - verified/cure/cure_invariants.v:91

- Line before correction: `Fixpoint isnilb {A : Type} (l : list A) : bool :=`
- Pattern hit: exactly `P5_bare_order_value`, one hit (the regex matches across
  the binder annotation `{A : Type}`, not the conclusion `bool`)
- Correction applied: `Fixpoint isnilb {A} (l : list A) : bool :=` (the sort of
  the implicit binder is inferred as `Type` from `list A`; the elaborated term
  is unchanged)
- Regex record after correction: zero hits across all five patterns

### Station 2 - verified/protocol/RoundSupport.v:33

- Line before correction: `Fixpoint count_with {A : Type} (eqb : A -> A -> bool)
  (x : A) (l : list A) : nat :=`
- Pattern hit: exactly `P5_bare_order_value`, one hit (same implicit-binder
  shape; the conclusion sort is `nat`)
- Correction applied: `Fixpoint count_with {A} (eqb : A -> A -> bool) (x : A)
  (l : list A) : nat :=`
- Regex record after correction: zero hits across all five patterns

Both regex records were verified first-hand this seat against the gate's own
compiled pattern table (`COMPILED_PATTERNS` loaded from
`verify/r4_conjunction.py`): each pre-correction line hits exactly
`P5_bare_order_value`; each corrected line hits nothing. This mirrors and
confirms the recon seat's one-hand verification (recon/rec6-v1.json).

### No-masking note

The correction deletes the annotation from the source line itself: the
`: Type` token is gone from the tree, so the shape no longer exists rather
than being hidden. No line wrapping, no comment movement, no scanner
exemption, no criterion change - `verify/r4_conjunction.py` is untouched
(read-only hard boundary of this item). The five-pattern net over the
`verified/` tree reads count=0 stations=0 files=35 after the correction
(command in section 4). The corrected `.v` lines carry no adjudication
comment at all; this record lives outside the scanned tree extension.

## 2. Semantic preservation

Mechanical form: the extraction outputs are byte-identical before and after
the correction. The emission lane (`verify/_r4_extract_emit.py`) ran once on
the pre-correction tree (baseline pre-registration, ordered step 1 of the
ledger spec) and once on the post-correction tree (the canonical landing):
all 68 bare products and all 40 probe products carry identical md5s across
the two runs. A redundant binder-sort annotation does not reach the
elaborated term, and the extractor output proves it byte for byte.

Compile form, per module:

- `verified/protocol/RoundSupport.v`: recompiled under the pinned coqc
  (`D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe`,
  "The Rocq Prover, version 9.3.0", command shape
  `coqc -native-compiler no -q -Q <dir> "" RoundSupport.v`) - rc=0, and its
  per-leg ocaml compile answers COMPILED-ALL (rc=0).
- `verified/cure/cure_invariants.v`: **compile blocked by a pre-existing
  baseline red, not by this correction** - see section 3. The correction at
  line 91 neither introduces nor touches the failing proof at line 1001;
  the module read the same rc=1 with the same error before and after the
  correction. Until that standing red is cured by its own future work item,
  the compile-preservation leg for this module is unprovable, and this
  record says so instead of claiming it.

## 3. Standing compile red: cure_invariants.v:1001 (pre-existing, registered)

`verified/cure/cure_invariants.v` fails to compile at baseline e039b294 under
the pinned Rocq 9.3.0 coqc, at line 1001
(`rewrite (IH b' eq_refl)` inside `c22_lines_go_app_single_nl`):
"Found no subterm matching `lines_go ?M1144 ?M1145 ((b' :: f'') ++ [bNL])` in
the current goal." Reproduced first-hand twice this seat: once through the
emission lane's world compile, once through the bare command
`coqc -native-compiler no -q -Q cure "" cure/cure_invariants.v` (rc=1 both,
identical error). The module sits outside every compile lane
(`coq-verify.yml` compiles the backoff and route_score lanes plus their
external dependencies; cure/ is in none) and the repository carries no
committed `.vo` for it (the 25 committed `.vo` files cover route/,
route_score/, score/ only) - the word-face net has always covered this
module, the compile face never has. The other four unproven-at-baseline
modules (ledger_model, ledger_theorems, and the five protocol files) compile
rc=0 under the same recipe. Registration: GAP-[RWUPG6]-[16] in the wave gap
register; the proof repair belongs to a future item (it exceeds this item's
two-line correction exception), and until then the extraction products cover
exactly the 34 modules that compile - stated here and in every doc face this
item synced, never silently.

## 4. The products this directory carries

`bare_products/` - 68 files (34 modules, `.ml`+`.mli` each), emitted by one
Separate Extraction command per module carrying every top-level statement
name of that module (single-command multi-name rule, cw-ci-sop gate7).
`probe_products/` - 40 files (20 modules, `probe_<module>.ml`+`.mli`), one
Extraction command per module over the cross-module referenced subset (15
modules with no cross-module references recorded skipped in the emission
evidence, never silently). Accounting: Obj.magic lines 0/0 on both faces of
both product sets; type-erasure positions 0/0. Ocaml compile leg: 34/34
legs green (each leg's own closure compiled mli-first through
`tools/_abl1_4b_compile.py` with the pinned opam bin - per leg because
Separate Extraction trims the stdlib closure per extraction event, so
leg directories are the self-consistent compile units; a mixed union across
events is not).

Regeneration command (from the repository root; zero network; every compile
wrapped by `tools/cpu_guard.sh`):

```bash
python -I verify/_r4_extract_emit.py --repo . \
  --bare-dir verified/extraction-products/bare_products \
  --probe-dir verified/extraction-products/probe_products \
  --evidence <caller-named temp path>/emit-evidence.json
```

The lane is an emitter, not a judge - the verdict belongs to
`verify/r4_conjunction.py` alone. Per-module evidence (statement lists,
dependency order, per-file md5s, magic/erasure positions, ocaml leg results,
the compile-red record) rides the lane's `--evidence` document, schema
`rocqwash-r4-extract-emit/1`; this wave's copy sits outside the repository
at `work-impl6-v1/r4-canonical/emit-evidence.json` (evidence documents carry
timestamps and belong in caller-named temporary locations, never committed).

Gate readings this landing produced (first-hand, 2026-12-24):

```bash
python -I verify/r4_conjunction.py --scope verified \
  --bare-dir verified/extraction-products/bare_products \
  --probe-dir verified/extraction-products/probe_products \
  --out-dir <caller-named temp path>
# bare MEASURED ml=0 mli=0 products=68; probe MEASURED ml=0 mli=0 products=40;
# five_pattern MEASURED count=0 stations=0 files=35; VERDICT: PASS, exit 0
```

The fixture pair keeps its readings (`verify/fixtures/r4_live_pass` PASS rc 0,
`verify/fixtures/r4_live_red` RED rc 1; suite case `t_r4_conjunction_live`).
Coverage boundary, stated plainly: the products cover the 34 modules that
compile under the pinned toolchain; `cure_invariants` carries no extraction
products because it carries a standing compile red (section 3) - a module
that cannot compile cannot extract, and no product here may be read as its
extraction evidence. The repo-scoped PASS above is the three-source
conjunction over this product set plus the word-face net; it is not a claim
that every file under `verified/` has been extracted.

## 5. W-1 redemption addendum (RW-UPG7-20261224, first-hand 2026-12-25)

This section is the redemption record promised by section 3 ("the proof
repair belongs to a future item"); the section 2-4 sentences above are the
UPg6 adjudication of record and stay verbatim. The standing compile red of
`verified/cure/cure_invariants.v` is cured this wave (GAP-[RWUPG6]-[16],
redeemed as wave item W-1): ten proof-body sites repaired, every Lemma and
Theorem statement byte-identical, zero axioms, zero admits, zero skips. The
module compiles rc=0 under the pinned Rocq 9.3.0 coqc and its 59
`Print Assumptions` commands answer 59 times "Closed under the global
context" with zero `Axioms:`/`Assumptions:` lines. No compile-duration
claim is recorded here (durations are machine-relative); the certain facts
are the exit code and the Closed count.

Coverage boundary narrowed 34 -> 35: the products now cover the 35 modules
that compile. Bare face: 70 files, 35 modules. Probe face: 42 files, 21
modules - and this number needs its honest record. The recon round
predicted the probe face would stay at 20 modules / 40 files (the
no-cross-reference skip bucket growing 15 -> 16), measuring by Require
edges; the landed rule itself decides differently. The probe leg of
`verify/_r4_extract_emit.py` (unchanged this wave) fires for any compiled
module when any other tree module's text mentions one of its statement
names, and skips only then. At the UPg6 baseline `cure_invariants` was
compile-red, so its probe leg never ran at all - that, not an absence of
cross-references, is why the face sat at 40 files. With the compile red
cured the rule applies: other modules' text names seven of its statement
identifiers (`slot`, `canon`, `decode`, `face`, `digest`, `manifest`,
`verdict` - the generic type names it shares with the model modules), its
probe products are emitted, and the skip bucket reads 14 of 35. The
prediction is falsified by the rule's own text; this section is that
record, and nothing was trimmed to keep the old count.

Emission determinism carries over: the 68 carried bare products and the 40
carried probe products are byte-identical to the UPg6 landing (working
copies normalized to LF per `.gitattributes`; the tree diff of the
re-emission is exactly the four new cure products). Gate readings this
redemption produced (first-hand, from the repository root):

```bash
python -I verify/r4_conjunction.py --scope verified \
  --bare-dir verified/extraction-products/bare_products \
  --probe-dir verified/extraction-products/probe_products \
  --out-dir <caller-named temp path>
# bare MEASURED ml=0 mli=0 products=70; probe MEASURED ml=0 mli=0 products=42;
# five_pattern MEASURED count=0 stations=0 files=35; VERDICT: PASS, exit 0
```

The README boundary sentences that carry the 34-module wording
(`README.md`, `tests/README.md`, `README_EN.md`, `docs/en/architecture.md`)
sit outside this wave's lane; their 34 -> 35 sync is registered as
GAP-[RWUPG7]-[1] and awaits the dispatcher disposition. Until then this
section is the coverage statement of record for the 35-module state.
