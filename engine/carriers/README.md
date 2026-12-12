# engine/carriers -- the carrier openness contract (master copy)

This directory is THE carrier-side openness contract: any wave can be
carried by a new carrier implementation -- a no-model dry run today, a
ZCode-host adapter tomorrow -- by dropping ONE Python file here, with zero
runner change.  The two files shipped here are the proof of concept:

| file | role |
|---|---|
| `dry_run.py` | the no-model carrier: marks model seats SKIPPED-honest on the spool, reads mechanical receipts from the spool, executes nothing |
| `receipt_collect.py` | the spool poller: ingests receipt packets as they land, idempotent by content sha, emits a collected summary for the runner |

Each file is standalone (pure stdlib, no network, no subprocess), carries
the full contract in its module docstring, and ships a `selftest` whose
exit code is 0 iff every vector passes.

## 1. The carrier contract -- what any third carrier implements

```python
def load(context):    # -> dispatch packets (list of dicts, pure)
def collect(context): # -> receipts          (list of dicts)
```

- `load` is the plan: one dispatch packet per seat (`dry_run`), or the
  honest empty list for a face that dispatches nothing
  (`receipt_collect`).  It never writes.
- `collect` is the sweep: mark what could not run, read what landed,
  return the receipt record list.  A summary dict for the runner is
  derived alongside and printed by the CLI.
- `run_selftest()` -> 0 iff every selftest vector passes (rc0 is the
  delivery gate for every engine face).

Receipt record shape (what `collect` returns):

```json
{"seat": "...", "state": "PASS|FAIL|SKIPPED-honest",
 "evidence": "...", "file": "<packet basename>", "sha256": "<hex>"}
```

Full contract text (context shape, packet shape, journal rows, exit
codes, pathology families) lives in each module docstring; this README is
the master copy of the openness CLAIMS, the docstrings are the master
copy of the shapes.  When they disagree, the docstring of the newer file
wins and this README must be amended in the same change.

## 2. The runner binding -- registered plugin first, built-in fallback

The runner (`engine/rwf_run.py`) resolves the carrier of a wave at stage
5 (`rwf_run.py:1010`, `rwf_run.py:523-539`):

| order | source | file | annotation |
|---|---|---|---|
| 1st | registered plugin | `engine/plugins/carrier.py` (`CARRIER_NAMES` must match `spec.wave.carrier`) | **registered plugin first** |
| 2nd | built-in fallback | `engine/carriers/dry_run.py` | **built-in fallback** |

This is the carrier twin of the five plugin slots documented in
`engine/plugins/README.md` (before_intake / after_route / ask_transform /
receipt_adjudicator / feedback_sink -- each of those stages resolves
registered plugin first, built-in fallback second; a silent fallback is a
false green and is forbidden there, the same rule binds here).

A carrier module bound by the runner exposes:

```python
CARRIER_NAMES = ("...", ...)     # face names this module serves

def run_seat(entry):
    # entry: {"seat.name", "phase.name", "ask_path", "ask_sha256"}
    return {"disposition": "executed" | "skipped-honest",
            "model_seat": bool, "receipt": path-or-None, "note": str}
```

(`rwf_run.py:1130` builds the entry; `rwf_run.py:1144` calls
`run_seat`; the runner stamps `disposition` uppercase into the journal
`result_ref`, `rwf_run.py:1145-1147`.)  `run_seat` never raises: a
malformed entry settles `skipped-honest` with the complaint in `note`.
`disposition` is honest vocabulary: `executed` means the seat's receipt
exists -- for the poller it also says in `note` that the poller itself
executed nothing; `skipped-honest` means not executed and WHY, never a
fabricated receipt.

## 3. Spool contract (shared by every writer and reader)

- Spool dir: `engine/spool/<wave-id>/` (`rwf_run.py:986`), or the
  `spool_dir` key of the context.
- Packets live at the spool TOP LEVEL; one `*.json` file = one seat
  receipt packet, strict key set:
  `{"seat": str, "state": "PASS|FAIL|SKIPPED-honest", "evidence": str}`.
- Name families keep the buckets apart:
  - `*.receipt.json` -- mechanical receipts dropped by gate sites (the
    runner harvests this family, paths only, `rwf_run.py:604-615`);
  - `skip-<seat>-<sha12>.json` -- honest-skip packets written by
    `dry_run` (content addressed, so re-runs write nothing);
  - `_collect_ledger.jsonl` -- the poller's ingest ledger (a leading `_`
    plus the `.jsonl` suffix: invisible to every packet reader).
- Runner artifacts (`asks/`, `gates/`, `prm/` subdirectories, `.md` ask
  files, `route.log`) are never swept by carrier readers: carriers read
  top-level `*.json` only, the runner's stage-5b harvest walks
  `*.receipt.json` -- two documented sweeps, no overlap with the ask
  volume.
- Packet file names must be ASCII (engine discipline: ASCII filenames).

## 4. Journal contract (append-only; resume = replay of settled entries)

`--journal PATH --step-id ID` appends one JSONL row per `collect`:

```json
{"step_id": "...", "content_sha256": "<hex of the input state>",
 "result_ref": "...", "verdict": "pass|red"}
```

- `content_sha256` covers the full input state (canonical context bytes +
  sorted spool packet inventory +, for the poller, the settled ledger sha
  set as of pass start), so the verdict is a pure function of it and
  replay is decidable;
- rows are only ever appended; replay divergence (same sha, different
  verdict) is red `PH-C9-REPLAY-DIVERGE`, nothing appended; a
  byte-identical row is never appended twice (zero re-rows);
- carrier journals are SEPARATE volumes from the runner journal (the
  runner pins a five-key row shape, `rwf_run.py:124`, and calls a mixed
  volume a discipline breach, `rwf_run.py:58-60`): give `--journal` a
  carrier-owned file.

## 5. Fail-loud discipline

Red lines use the engine two-form signature, one line per red, none
suppressed:

```
RED <code> field=<dotted-path> :: <human form>
```

Families mirror `engine/rwf_spec.py`: `PH-C7-*` shape, `PH-C9-*`
replay/conflict, `PH-E-*` value, `PH-D-*` discipline.  Exit codes:
`0` green, `1` red (all red lines printed), `2` tool-side fault
(`FAULT ...` on stderr: unreadable context/journal/ledger, bad usage, an
explicit `spool_dir` that does not exist).  Faults never masquerade as
artifact reds.

## 6. Add a third carrier without touching the runner

1. Write one Python file in this directory, e.g. `zcode_host.py`, pure
   stdlib, ASCII filenames, exposing `load`, `collect`, `run_selftest`,
   plus the runner binding `CARRIER_NAMES` + `run_seat` (section 2).
2. Point a wave at it either way:
   - set `wave.carrier` in the spec to one of your `CARRIER_NAMES` and
     register the file as the carrier plugin (`engine/plugins/carrier.py`
     -- **registered plugin first**; create that file to override the
     built-in), or
   - rely on the built-in fallback slot: only `engine/carriers/dry_run.py`
     is the built-in fallback today (`rwf_run.py:531`); a second built-in
     face is admitted by extending the fallback chain in the runner, which
     is the one change this contract does NOT claim to avoid -- registry
     admission avoids it.
3. Run your `selftest` (rc0) and the spec face over the wave
   (`python -I engine/rwf_spec.py validate <spec.json>`), then hand the
   spec to the runner.
4. Never edit `rwf_run.py`, `rwf_spec.py`, or `engine/plugins/registry.py`
   to admit a carrier.  If a change there seems needed, that is a contract
   gap: record it in this README and take it to the runner seat.

## 7. Commands

```
python -I engine/carriers/dry_run.py load <context.json>
python -I engine/carriers/dry_run.py collect <context.json> [--journal J --step-id ID]
python -I engine/carriers/dry_run.py selftest
python -I engine/carriers/receipt_collect.py load <context.json>
python -I engine/carriers/receipt_collect.py collect <context.json> [--journal J --step-id ID] [--interval S --duration S]
python -I engine/carriers/receipt_collect.py selftest
```

Context JSON (strict shape) is documented in both module docstrings;
`spool_dir` may be omitted (the engine default is used).  A watch
(`--interval`) is bounded: `--duration` is required.

## 8. Change discipline

- Any edit to an existing file here is preceded by
  `cp <file> <file>.bak-pre-<version>-<date>`; the shipped companions are
  `*.bak-pre-v01-20261212`.
- `dry_run.py.bak-pre-v01-20261212` preserves the runner seat's original
  built-in stub (the minimal `run_seat`-only placeholder) that this face
  replaced; the full face keeps `CARRIER_NAMES` and the disposition shape
  byte-compatible with it.
- Selftest rc0 is the gate for every change; a change that breaks a
  selftest vector does not land.
