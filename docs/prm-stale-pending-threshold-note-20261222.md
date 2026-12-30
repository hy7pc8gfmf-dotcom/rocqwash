# PRM stale-pending threshold note: the 14-day basis and a near-threshold warning design

Item: N-3 of the upgrade advisory (`rocqwash-升级建议清单与参考-20261222.md`, section 4), landing
as U3-10 in the RW-UPG3-20261222 wave file plan (lane B, docs face). This note is documentation
only: no tool face changes in this wave. It records why the stale-pending threshold is 14 days,
and designs the near-threshold early warning that a later implementation wave can land.

## 1. The threshold fact, quoted verbatim

The default lives at `tools/prm_ledger.py:155-156`:

```python
DEFAULT_STALE_THRESHOLD_DAYS = 14   # this face's own registered default
                                    # (U2-4; the proposal pins no number)
```

The basis is recorded in the face's own header comment, `tools/prm_ledger.py:126-128`:

> The default threshold (14 days) is this face's own registered decision - the proposal pins no
> number; a two-week review cadence is the admission round rhythm.

## 2. The basis, unpacked

1. **The advisory pins no number.** The advisory's own N-3 row asks to "record the threshold
   choice basis"; it does not prescribe one. The number is therefore the face's own registered
   decision, made when the face landed (U2-4, the FBUP2 wave).
2. **The cadence argument.** Admission rounds run on a two-week review rhythm. A domain whose
   last pending row is older than one full round has outlived the window its round was supposed
   to resolve it in; that is exactly the population the query face exists to surface (the
   motivating failure was pending rows quietly reading as admitted downstream).
3. **Boundary semantics.** Age is whole days - the integer floor of the second delta over 86400,
   with zero float arithmetic - and stale is `age >= threshold_days`
   (`tools/prm_ledger.py:611`), so a domain sitting exactly at the threshold is stale, not
   one-day short of it.
4. **Determinism law.** The payload never embeds a wall-clock value; ages are whole days and a
   pinned `--now` makes every recomputation byte-identical for the same ledger bytes
   (`tools/prm_ledger.py:128-131`, restated at `:556-559`). Any warning built on this face
   inherits the same law.
5. **Query, not verdict.** The face is read-only and exits 0 even when stale domains exist -
   "the query reports, the caller's gate decides" (`tools/prm_ledger.py:559-560`). A warning
   design must not move that exit-code contract.

## 3. Live readings at this wave's tip (volatile)

Reading date 2026-12-22, wave clone tip `070fc22`, ledger `docs/prm-calibration-ledger.jsonl`.
Live readings move with the ledger and the wall clock; re-read at the landing tip before relying
on them. Command run (rc 0):

```bash
python -I -X utf8 tools/prm_ledger.py --stale-pending --ledger docs/prm-calibration-ledger.jsonl
```

- stderr line: `stale-pending: 0 of 176 pending domain(s) stale at threshold=14d`
- payload: schema `rocqwash-prm-ledger-stale/1`, `threshold_days` 14, `pending_total` 176,
  `stale_count` 0
- age distribution over the 176 pending domains (whole days): 11d x1 (`FC-JUDGE`, the oldest),
  10d x10, 9d x21, 8d x14, 7d x125, 2d x5
- the advisory's evidence row read the same queue as "176 pending / 0 stale (threshold 14d),
  oldest domain 10d"; the difference is the wall clock advancing, which is exactly why these
  readings are marked volatile
- shape of the population: the 7-11d mass is one admission round deep. At the current cadence
  the 10-11d band crosses the 14-day boundary roughly 3-4 days after this reading unless those
  domains are routed (admitted, not-admitted, or refreshed by a newer batch append) - which is
  the operational case the warning below is designed for.

## 4. Near-threshold warning design (for a later implementation wave)

Requirement, from the advisory's N-3 direction: warn when a domain age approaches the threshold,
rather than only marking it stale at expiry.

Proposed shape - extend the existing `--stale-pending` face, do not add a second face:

- **Flag.** An optional `--warn-days N`. Default `threshold_days - 4` (10 when the threshold is
  the registered default 14), caller-overridable. Integer arithmetic only, end to end.
- **Set definition.** The warn set is the domains with `warn_days <= age < threshold_days`; the
  stale set stays `age >= threshold_days`. The two sets partition the queue: no domain is ever
  in both in the same reading, and a stale domain never suppresses its own earlier warning
  history.
- **Payload.** Additive fields only (`warn_domains`, `warn_count`) beside the existing
  `stale_domains` / `stale_count`; consumers keyed on the existing fields keep working. The
  schema stays `rocqwash-prm-ledger-stale/1` unless the face's own contract demands otherwise.
- **stderr.** One parallel line, printed only when the warn set is non-empty, so an all-clear
  reading stays single-line: `stale-pending: N of M pending domain(s) at/near threshold
  (warn=10d)`.
- **Exit contract.** Unchanged: rc 0, warning findings ride the payload, the caller's gate
  decides - the same law the stale face already registers.
- **Determinism.** Warn ages are whole days like stale ages; `--now` pins the reference;
  identical ledger bytes give byte-identical payloads.
- **Vectors.** Any implementation lands with selftest vectors beside the face's existing
  stale-pending vectors (V22-V26), including: the default warn-days derivation, an
  explicitly-set `--warn-days`, the exact-at-warn-boundary domain, the never-in-both-sets
  partition, and the empty-warn-set single-line reading.
- **Why the default is 10 days.** The basis cadence is a 14-day admission round; warning at 10
  days leaves a four-day runway - enough for one short-cycle batch append plus adjudication
  before the stale boundary fires. It also matches the observed queue shape: the 10d band is
  where this reading found the near-threshold population sitting.
- **Rejected alternative.** A fractional ratio (0.7 x 14 = 9.8 days) was rejected on the zero
  float discipline; the integer derivation `threshold - 4` keeps the rule recomputable by hand.
- **Operational use.** With the default, the operator's round should route every warn-set domain
  in the same sitting. A domain still in the warn set across two consecutive readings is a
  queue-health signal for the judge seats, independent of whether it ever goes stale.

## 5. Guards observed by this note

Code lines quoted verbatim and re-grepped at the tip this session (`tools/prm_ledger.py:126-128`,
`:155-156`, `:559-563`, `:611`, `:614-628`). Live readings carry their reading date and are
volatile by construction. No tool face changed in this wave; the file is count-neutral by
construction (the count gate enumerates `tools/*.py` only).
