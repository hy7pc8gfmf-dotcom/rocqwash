# README - engine/selftest (frozen battery, open contract)

This directory is the frozen selftest battery of the `rwf-wave/1` engine
faces.  It is a contract face: the fixture files below are the acceptance
vectors, `battery.py` is the mechanical runner over them, and every run
verdict must be reproducible from this text.  Version ledger:
`engine/VERSIONING.md` (append-only; a battery change appends a row).
Engine discipline: pure stdlib, no network, no build step; ASCII filenames;
fail-loud (a failing vector prints its got-lines; the battery exit code is
0 only when every vector passes).

## Run commands

    python -I engine/selftest/battery.py        # battery only, rc0 = all green
    python -I engine/rwf_run.py --selftest      # built-in vectors + battery
    python -I engine/rwf_run.py selftest        # built-in vectors (runner face)

`--selftest` executes the runner's built-in vectors (`run_selftest()`,
12 vectors) and then this battery; the exit code is 0 only when both are
fully green.  The battery loads the runner and validator faces by explicit
file path (no `sys.path` use), the same way the runner loads its plugins,
so an isolated interpreter (`-I`) is safe on any host.

## Write scope

The battery writes nothing into the engine tree.  Each vector builds a
temp engine tree (only `carriers/dry_run.py` is copied into it), seeds the
temp spool from the frozen fixture, and points `run_wave` at the temp
tree; journals, receipts and spool artifacts land in the temp directory
and are removed afterwards.  The only files this directory ever needs to
change are the frozen fixtures and `battery.py` itself.

## Frozen fixtures (`fixtures/`)

| file | role |
|---|---|
| `mini-wave.json` | valid spec: two seats (`intake-watcher`, `receipt-scribe`), one gate (`stdlib-probe`, argv `python -I -c print('gate-ok')`, expect_rc 0), `prm.enabled=false`, carrier `builtin.std` |
| `mini-wave-gate-mismatch.json` | valid spec whose gate exits 3 with `expect_rc=0`: a run-time red, not a spec red |
| `invalid/ph-e-seat-dup.json` | PH-E-SEAT-DUP @ `phases[1].seats[0].name` |
| `invalid/ph-c9-volatile.json` | PH-C9-VOLATILE @ `phases[0].seats[0].ask_template` (baked literal date) |
| `invalid/ph-c7-gate-cmd-notargv.json` | PH-C7-GATE-CMD-NOTARGV @ `phases[0].gates[0].cmd` (shell-string cmd) |
| `invalid/ph-e-join-enum.json` | PH-E-JOIN-ENUM @ `phases[0].join` |
| `invalid/ph-c7-plugin-entry.json` | PH-C7-PLUGIN-ENTRY @ `plugins.after_route[0]` (path-like entry whose script is absent) |
| `invalid/ph-e-hole-shape.json` | PH-E-HOLE-SHAPE @ `holes[0].type` |
| `invalid/ph-c7-root-unknownkey.json` | PH-C7-ROOT-UNKNOWNKEY @ `<root>.wavelength` |
| `invalid/ph-d-ownerfile-ascii.json` | PH-D-OWNERFILE-ASCII @ `phases[0].seats[0].owner_file` (JSON `\u` escapes keep the bytes ASCII while the decoded basename is not) |
| `spool-selftest-mini-wave/packet-intake-watcher.receipt.json` | mechanical receipt packet, strict carrier shape `{seat, state, evidence}`, state PASS |
| `spool-selftest-mini-wave/packet-receipt-scribe.receipt.json` | mechanical receipt packet, same shape |

Negative-fixture guard: `fixtures/invalid/ghost-hook.py` must NOT exist --
the plugin-entry fixture is a negative fixture (its referenced script is
absent; the validator resolves relative entries against the spec file's
directory).  The battery checks that absence before anything else and
fails loud if someone creates the file.  The receipt packets use the
strict packet shape so they are valid under both readers of a spool (the
runner harvests `*.receipt.json` paths-only; the carrier's packet reader
parses every top-level `*.json`).

## Run matrices (one battery vector each)

| vector | asserts |
|---|---|
| b01 | mini wave spec green under the validator face (rc 0, zero reds) |
| b02 | all 8 invalid fixtures: rc 1 and the red line carries the two-form signature `RED <code> field=<dotted-path> :: ` naming the expected code and field |
| b03 | dry-run wave: rc 0, verdict PLAN, no journal file, eight section headings in order, the two spool packets listed under section 6 |
| b04 | fresh real run: rc 0 GREEN, exactly 5 well-formed journal rows (intake + gate + two seats + receipt; five keys, constant `ts_kind`), gate stdout/stderr in two separate spool files, PRM close skipped honestly (`prm.enabled=false`: no face invoked, no feedback file), both packets listed with sha256 |
| b05 | resume (second run): 4 skipped-settled, 1 fresh (this run's receipt), rows 5->6; the gate subprocess is not re-paid (`stdout_path` None, settled ref reused), seats not re-consulted (spool file set unchanged) |
| b06 | full settlement on run 3: 5 skipped-settled, 0 fresh, 0 appended, rows stay 6; gate capture bytes constant across all runs; step-id set stable |
| b07 | gate rc mismatch fails loud: rc 1, `RED RW-E-GATE-RCMISMATCH`, clean stream and fault stream in separate files, settled gate row carries the MISMATCH tag |
| b08 | spec rejected at intake through the runner face: `SpecRejected` carries the validator red lines verbatim (the wave cannot start) |
| b09 | interpreter seam (battery 1.1.0): passthrough argv heads untouched; the literal `python` head substituted by `sys.executable` exactly when a `python -I` probe does not actually run (a PATH-resolvable name can still be a broken stub: macOS CLT rc 72, Windows Store alias rc 49); the adapted temp spec validates green; the frozen fixture bytes still carry the pinned head.  On a host where the head actually runs, the vectors use the frozen fixture paths exactly as before |

Resume semantics (observed engine behavior, pinned by b05/b06): the
per-run receipt row differs between run 1 and run 2 (the honest counts
change), so run 2 appends exactly one row; from run 3 on the receipt
bytes equal the settled row (the settled count is a per-step-id map and a
receipt never lists its own skip), so nothing at all is appended.  A
settled step is never re-paid: gates do not re-run their subprocess,
seats do not re-consult the carrier.

Interpreter seam (battery 1.1.0, pinned by b09): the frozen fixtures pin
the gate argv head `python`; a host where that name is absent or merely
stubbed (macOS CLT rc 72, Windows Store alias rc 49 - both resolve on
PATH yet exit non-zero) would fail every gate-spawning vector.  The
battery therefore probes the head by execution once (cached) and
materializes the temp run spec with the head substituted by
`sys.executable` - the engine's own convention (`rwf_run.py` spawns its
PRM faces and its built-in selftest gate through `sys.executable`) -
exactly when the probe does not run green.  The frozen fixture bytes are
never rewritten; on a host where the head actually runs, the vectors use
the frozen fixture paths exactly as before.

## PRM feedback law note

Every battery wave runs with `prm.enabled=false`, so no PRM/MCP face is
invoked and the feedback volume is honestly empty (the receipt says so
under section 7).  A wave that enables PRM exercises the three-face close
through `--prm-faces` (registered plugin first, built-in fallback for the
hook slots; the PRM faces themselves have no built-in fallback -- an
enabled PRM without resolvable faces fails loud `RW-C7-PRM-FACE-UNRESOLVED`,
covered by the runner's built-in vectors).

## Adding a vector

Freeze the fixture first (this directory only), then append the vector to
`battery.py` with a `bNN` tag, its wanted-form line, and its got-lines;
then append one row to `engine/VERSIONING.md` citing the exact command
and its verdict as run on this machine.  Never rewrite a fixture in
place: a changed fixture is a new fixture (the battery is frozen, not
edit-in-place).
