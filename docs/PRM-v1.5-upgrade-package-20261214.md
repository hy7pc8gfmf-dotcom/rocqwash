# PRM v1.5 Upgrade Package — Task-Coordination System Evolution (20261214)

> **Purpose.** This document is the consolidated upgrade package for the PRM task-coordination system, distilled from four evolution waves plus one independent verification wave executed 2026-12-13/14. Everything described here is already merged into main unless explicitly marked deferred; this package exists so the next operator (human or agent) holds the complete picture in one face.
>
> **Interface.** Read-only document. The upgrade is a state description, not a patch: every increment below landed through reviewed PRs (#232, #233, #235, plus directly-pushed registry and defect-register faces), each gated by the five-face selftest battery and count_guard.

## 1. Version boundary: v1.4 -> v1.5

v1.4 (baseline): four deterministic faces (pack/route/score/ledger) + install verifier, 78 MCP capabilities, suite 93 cases.

v1.5 (current main, commit 6210980 and successors): everything below.

## 2. Landed increments (four waves, all merged)

### Wave 1 — routing depth (PR #232, merged 2026-12-13)

1. **Route envelope**: self-addressed route rows — `--chain-id/--step-no/--pack-md5/--pack-ref` stamps plus per-row ref echo in the batch form; every non-release route now names what to read and which bytes it routed.
2. **Batch routing with arbitration**: `--rows` routes N judged candidates in one deterministic call with a `route_counts/highest_scrutiny` summary.
3. **Batch routing + normalization**: per-route tally, batch-side verdict normalization, 27-cell selftest coverage.
4. **Ledger stats**: `prm_ledger.py --stats` — one-call domain-routing-state aggregate.

### Wave 2 — surface consolidation (merged via skill_query RC2 + doc-count re-sync)

1. `skill_query` as MCP capability #79 (single meta-face for 13 skills; paths-not-contents; in-tree sources with `.gitattributes -text` md5 preservation).
2. Count-face re-syncs (tools 91/94, roster 79, routes 97, union 96, targets 95 — clean-HEAD measurement law).
3. `cw.sh` interpreter fallback chain (Windows Store `py` alias rc=49 family cured across ~30 cw-entry reds).

### Wave 3 — review actions (PR #233, merged 2026-12-14)

1. **Engine battery into the main suite**: `t_rwf_battery` lane (rwf-wave/1 fixture-and-matrix battery, standalone 8/8) — the engine runner now gates with the suite.
2. **autonomy.json interpreter fix**: `py` -> `python3` (last rc=49-family residue).
3. **PRM external-anchor face**: `prm_score --anchor-source gh-actions` — objective per-run conclusions/durations from this repository's Actions API; NETRED rules honored; anchor-unavailable reported honestly; additive `anchor` provenance block.

### Wave 4 — derivation + independent verification (PR #235 + direct)

1. **Derivation**: 16 orthogonal facets, 61 improvement proposals, 56 deduplicated clusters (P0 18 / P1 31 / P2 7), evolution queue assembled.
2. **Independent verification**: 16 probes, **105 defects** — every defect with a verbatim reproduction recipe (input + command + expected + actual), zero clean bills. Defect register: `docs/prm-verify16-defects-20261214.md` (1404 lines).

## 3. Defect cure-queue (the next build wave's work order)

Top-severity clusters from the 105-defect register (full recipes in the register face):

1. **Silent-green on empty manifests** (verify_prm_install): `if manifest_table:` skips checking when a manifest parses empty — a blind guard. Cure: gate on `manifest_used`, red on empty/parse-fail.
2. **Silent row loss on fingerprint truncation** (prm_ledger): `fp[:8]` id truncation drops a distinct round with rc=0; the id axis is checked before the full-fingerprint axis. Cure: check full fingerprint first, or widen the id.
3. **CWD-dependent MCP face** (skill_query in-server): source resolution depends on the server's cwd, contradicting the registration claim. Cure: resolve from ROCWASH_HOME exclusively.
4. **Envelope flags silently dropped in --rows** (prm_route): batch form bypasses the blank-flag rc=2 check; single/batch empty-ref divergence. Cure: unify flag validation across forms.
5. **End-to-end adversarial cascade** (15 defects): adversarial payloads at each stage cascade errors instead of stopping clean. Cure: per-stage typed refusals.

Grading: P0 = items 1-3 (silent-green/silent-loss class), P1 = items 4-5, P2 = cosmetic remainder.

## 4. Deferred / external

- PRM v1.4r1 five items: landing on the sibling machine; confluence re-verification pending.
- capability_ratchet CI integration: deferred (admission-time tool, not per-push) — registered in `docs/review-findings-register-20261213.md`.
- F-05 magic migration surface: future-work registered next to the version-specific annotation.

## 5. Process record (how this package was produced)

Four workflow waves, 16-concurrency each, PRM self-hosting throughout: the derivation wave ran the full pack/route/score/ledger loop on its own improvement proposals; the verification wave was read-only (zero work-tree edits, all probes on sandbox copies); every defect carries a reproduction recipe; every unit commit cites its source proposal. Cross-seat conflicts were resolved by file-exclusion law with two desk rulings (unit-gate vs confluence-gate layering; count-line ownership follows the roster-mounter).
