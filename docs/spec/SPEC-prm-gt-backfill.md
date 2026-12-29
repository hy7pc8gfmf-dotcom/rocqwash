---
id: SPEC-prm-gt-backfill
title: The prm_gt_backfill face contract (token contract, GT shape, battery-parameter reconstructability)
tags: ["face:prm_gt_backfill", "face:prm_route", "face:prm_pack", "spec", "contract"]
type: spec-card
updated: 2026-12-29
status: canon
---

# SPEC: prm_gt_backfill face contract (docs/spec/SPEC-prm-gt-backfill.md)

Canon statement: this card is the **contract of record** for the `prm_gt_backfill`
face (and the PRM-family contract halves the wave-3 feedback named: the
`prm_route` envelope and the `prm_pack` optional keys). The implementation and
registration live in the face files (`tools/prm_gt_backfill.py`,
`tools/mcp_server.py` spec rows, `docs/mcp.md`); this card pins the contract,
never a roster count. Implementation vs card conflicts are adjudicated by this
card plus contract D5. Source receipts: pi-red32-029:19 (prereg key universes
15/9/5), pi-red32-010-oj:2 (rc1 Invalid escape, then rc0 by file-path GT),
pi-red32-023-pack:1 (optional keys accepted while unstated), K34
(battery-parameter reconstructability).

Purpose.  The token contract, the GT shape rule, the escape hazard, and the
  battery-parameter reconstructability demand for the PRM gt backfill family.
Interface.  Documentation face; frontmatter, field sections, self-check.
Dependencies.  `tools/prm_gt_backfill.py`, the `prm_route`/`prm_pack` spec rows
  in `tools/mcp_server.py`, `tools/prm_pack.py` (spec schema docstring).
Evidence.  The four receipts named above; the live `tools/list` reading is the
  registration authority.
Exit-codes.  None of its own; exit codes are pinned in field 3 as copied from
  the face, and this card measures nothing of its own.

## Field 1: identity and gate

- MCP face `prm_gt_backfill`; CLI carrier `tools/prm_gt_backfill.py` (kind
  cli); zero network, zero subprocess, stdlib only.
- Gate: ungated; the face writes only the caller-named `--out` path and never
  touches the forecast subtree (byte surgery guarantees prefix/suffix
  equality).

## Field 2: the token contract and parameter schema

| Parameter | Shape | Semantics |
|---|---|---|
| prereg | path (tool-required) | prereg json bytes carrying exactly one `"ground_truth": null` token (both the spaced and the compact `"ground_truth":null` spelling match); zero or multiple tokens is the typed rc1 `FAIL: ground_truth null token not found` / token-ambiguity red, never a guess |
| gt | path (tool-required) | GT object as a **file path** - the carrier form of record. A missing file is parsed as an inline json string (the legacy single-call form); see field 4 for the escape hazard of that form |
| out | path | the backfilled prereg; prefix/suffix bytes and the forecast subtree hold verbatim |
| selftest | flag | three frozen vectors (empty GT, multi-key GT, embedded-position GT), offline |

- **Prereg key universes are NOT pinned here.** The prereg key universe drifts
  by design across runs (15/9/5 keys counted in-row, pi-red32-029:19): the
  face is key-agnostic by construction - single-token byte surgery reads no
  key other than the one token - so a key-universe freeze is a packcaster/mint
  decision, registered upstream, not a face contract.
- **GT shape is convention, not schema.** The face validates only that the GT
  value is a JSON round-trippable object; the GT object's internal key set is
  the wave's own judged-candidate convention and belongs to the wave prereg,
  not to this face.

## Field 3: exit codes (copied from the face, not redefined)

- rc 0 surgery done: one OK line carrying old_md5/new_md5.
- rc 1 named FAIL: ground_truth null token not found, GT still null after
  surgery, json round-trip broken, or a GT decode failure (see field 4) - no
  out written.
- rc 2 usage.

## Field 4: escape hazard (the inline-GT form)

An inline json string GT whose content carries Coq notation (`/\`, `\/`,
`<->`) or any backslash-bearing text hits JSON escape decoding and answers rc1
`Invalid escape` - the pi-red32-010-oj:2 first fire. The contract of record:
**pass GT as a file path**; the inline form is the legacy compatibility face,
not the recommended carrier. The face never invents escapes on the caller's
behalf.

## Field 5: battery-parameter reconstructability (K34)

A judge pack and a gt replay must be reconstructable from the pack bytes
alone: the battery parameters (the GT object shape convention, the scoring
thresholds, the rubric generation pin) live in the wave prereg and the pack
spec, and the pack cites them - a pack whose battery parameters cannot be
reconstructed from its own bytes plus the cited prereg blocks blind judging.
Parameter definitions are never embedded ad hoc in judge-facing prose; they
are carried where the token contract can pin them (prereg GT object, pack
spec fields, `--rubric-ver` pin).

## Field 6: envelope and optional keys (the prm_route / prm_pack halves)

- `prm_route` envelope: LANDED (verified at the fbup3 base 3535ebe): the four
  envelope flags `--chain-id/--step-no/--pack-md5/--pack-ref` ride the MCP
  arg_map and stamp the optional ref block into the routed row; caller data
  only, the route decision never reads it, and no-envelope runs stay
  byte-identical to the pre-envelope contract.
- `prm_pack` optional keys (pi-red32-023-pack:1): `chain.step_no` and
  `action.recipe_step_ref` are **optional** - the face accepts a spec omitting
  them, and the schema wording in `tools/prm_pack.py` and the MCP spec row
  marks them so.

## Field 7: compatibility promises

- Byte-surgery guarantees hold for every landed generation: prefix/suffix
  equality and forecast-subtree zero-touch are the face's non-negotiables.
- The three prior verified backfill cases (ZT41 5d20934f, ZT38 ad200b43,
  ZU16-summary 18f6c2ab) remain the acceptance precedent.
- The compact token spelling and the spaced token spelling are both accepted;
  no third spelling is recognized.

## Self-check

`python -I tools/prm_gt_backfill.py --selftest` exits 0 with the three frozen
vectors green; `python -I tools/prm_route.py --selftest` and
`python -I tools/prm_pack.py --selftest` exit 0 on the same wave-out battery
run. A disagreement between this card and the live face is a red: stop, file
the delta as feedback, never a silent card edit.
