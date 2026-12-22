# Suite resume usage note: resuming the self-test suite by case name, and the completed-cases log

Item: N-5 of the upgrade advisory (`rocqwash-升级建议清单与参考-20261222.md`, section 4), landing
in the RW-UPG3-20261222 wave. Per the wave's shared ruling, `tests/run_tests.sh` is a lane A
file: this note is the docs-face usage record, and the one additive rider the suite needs is
listed here as candidate changed lines for the lane A owner to apply (see section 4) - lane B
does not edit that file in this wave.

## 1. The resume interface that exists today

`tests/run_tests.sh` already carries a stable by-case-name selection interface:

```bash
ROCWASH_TESTS_ONLY="t_mcp_face t_doc_lint" bash tests/run_tests.sh
```

Semantics, from the header comment and the selection block (`tests/run_tests.sh:10-16`,
`:274-286`, `:287-330`):

- `ROCWASH_TESTS_ONLY` takes space-separated case names and runs only those.
- An unknown `ONLY` name is loud and fatal: `SELECTION-ERROR: ROCWASH_TESTS_ONLY name is not in
  the roster: <name>`, exit 2 (`:295-298`).
- A selection that matches nothing usable is fatal: `SELECTION-ERROR: case selection is empty`,
  exit 2 (`:327-330`). Selection never turns a red into a pass, and the exit contract
  (0 all green / 1 any red / 2 selection error; case rc 111 = SKIP) is unchanged.
- `ROCWASH_TESTS_ONLY` wins over the flaky-quarantine roster: when it is set, the exclude and
  advisory branches are skipped entirely (`:252`, `:304-309`), so a resumed case runs even if
  the quarantine roster would have filtered it.
- `ROCWASH_TESTS_EXCLUDE` is the complement shape (default roster minus the named cases, one
  loud `SELECTED-OUT` line each) and is what the CI matrix uses for the platform-sensitive
  split.
- `ROCWASH_PY` overrides the interpreter; when unset a fallback chain probes the candidates
  (`:36-48`), so a resume on a different desk does not inherit the previous run's interpreter
  choice.

## 2. Worked example: resuming an interrupted run

The advisory's motivating case: a full suite run interrupted at case 86 of 95, needing the tail
9 cases re-run alone. The same recipe applies at the current roster size (99 cases after the
wave's phase A roster bump):

1. From the interrupted run's log, collect the completed case names - the per-case lines
   `[i/n] <name> PASS|SKIP|FAIL` name every case that reached a verdict.
2. Take the complement against the roster: the contract tables in `tests/README.md` list all
   rostered cases; the roster itself is the `CASES` list in `tests/run_tests.sh`.
3. Re-run the remainder by name:
   `ROCWASH_TESTS_ONLY="t_a t_b ..." bash tests/run_tests.sh` - the `[i/n]` numbering in the
   resumed run counts only the selected cases, which is expected.
4. A typo'd name does not half-run: the suite exits 2 with the offending name before any case
   executes, so a bad remainder list costs nothing.

The full suite takes on the order of 41 minutes (advisory evidence row); the resumed tail of 9
cases is a fraction of that, which is the whole point of the interface.

## 3. The completed-cases log: today's shape and the gap

What the run log carries today:

- one verdict line per case (`[i/n] name PASS|SKIP|FAIL`, `:1452-1474`),
- a `failing cases:` list when any case is red (`:1481-1483`),
- a `skipped cases:` list when anything skipped (`:1477-1479`),
- an env-gated gate-ledger row (`ROCWASH_GATE_LEDGER_DIR`) carrying the run's rc, mode and
  summary counts (`:1487-1534`).

The gap: no single line names every case that completed. After an interruption, the reader must
re-derive the completed set from scattered per-case lines. The advisory's N-5 direction asks for
exactly that: the completed-cases list in the log, alongside the resume interface.

## 4. Candidate changed lines for the lane A owner (not applied by lane B)

Additive-only, zero judgment-logic change - three insertions plus one comment paragraph, matching
the wave file plan's U3-12 rider shape. Line numbers below were measured on the working tree at
wave tip `070fc22` with the phase A roster bump already applied (99-case roster); re-grep before
applying, they are coordinates, not anchors. The file's incumbent EOL family is LF (byte-checked
this session); the rider preserves it byte-level.

1. Counters line `tests/run_tests.sh:135` - append one accumulator:

   ```bash
   PASS=0; FAIL=0; SKIP=0; TOTAL=0; REDS=""; SKIPS=""; DONE=""
   ```

2. Loop tail - one line inside the `for c in $CASES; do ... done` loop (`:1452-1474`), after the
   inner `fi` at `:1473`, before `done` at `:1474`:

   ```bash
     DONE="$DONE $c"
   ```

3. Completed-cases echo - after the skipped-cases block, before `SUITE_RC=0` at `:1480`:

   ```bash
   echo "completed cases (completion order; the roster minus this list is the resume remainder):$DONE"
   ```

4. Resume-usage comment - one paragraph inside the header comment block, after the Interface
   paragraph (which ends at `:17`) and its blank separator line (`:18`), i.e. inserted between
   `:18` and `:19` before `# Dependencies.`:

   ```bash
   #   Resume usage (N-5): an interrupted run resumes by case name - collect the completed
   #   names from the "completed cases" line (or the per-case [i/n] lines), take the roster
   #   complement, and pass it as ROCWASH_TESTS_ONLY="name1 name2 ..."; unknown names exit 2
   #   (SELECTION-ERROR) before any case runs, and ONLY wins over the advisory quarantine.
   ```

With the echo in place, section 2 step 1 collapses to reading one line from the log, and the
remainder is the roster minus that list.

## 5. Guards observed by this note

`tests/run_tests.sh` was read, not edited, by this seat (lane A file; the candidate lines above
ride the receipts for coordination). Line citations re-grepped at the tip this session
(`:10-18`, `:135`, `:252`, `:274-330`, `:36-48`, `:1452-1483`, `:1487-1534`). The note file is
count-neutral by construction (the count gate enumerates `tools/*.py` only).
