# `prm-verify16-defects-20261214`: PRM 16-probe defect cure-queue and clean-bill register.
> Purpose.  Deduplicate all 105 defect reports returned by the 16 read-only PRM verification probes (`v1` through `v16`) against commit `26a0f0e` into 54 root-cause clusters, grade severity by user impact (`high` = wrong verdict or corrupted/lost data, `medium` = crash, uncaught traceback, fail-loud on valid input, or scale degradation, `low` = cosmetic or hygiene), record verbatim reproduction recipes and suspected root faces/functions for the next cure batch, and archive every verified clean bill.
>
> Interface.  Markdown cure-queue register at `docs/prm-verify16-defects-20261214.md`. Cluster IDs run `C01` through `C54` ordered by severity (`C01`..`C36` high, `C37`..`C50` medium, `C51`..`C54` low) and grouped by face within each severity tier. Each cluster records `Severity`, `Seats`, `Suspected root face/function`, root-cause summary, and verbatim reproduction recipe(s).
>
> Dependencies.  Grounded solely in the 16 probe payloads (`v1`..`v16`) supplied to this clustering run and read-only inspection of `/tmp/prm_verify16/tools/{prm_pack.py,prm_route.py,prm_score.py,prm_ledger.py,verify_prm_install.py,mcp_server.py,skill_query.py}` at detached HEAD `26a0f0e`. No source face was edited.
>
> Evidence.  105/105 raw probe defect items mapped to 54 clusters (verified in the Raw-to-Cluster Traceability Matrix below). Every code path, function name, and line range cited in `Suspected root face/function` was directly read in `/tmp/prm_verify16/tools/` during this session; every reproduction recipe is preserved verbatim from the citing probes.
>
> Exit-codes.  Data document (no executable entry point). Underlying tool exit-code contracts referenced verbatim from each face's docstring: `prm_pack.py` (`0`/`1`/`2`, plus `9` unreadable spec); `prm_route.py` (`0`/`9`/`2`); `prm_score.py` (`0`/`9`/`2`); `prm_ledger.py` (`0`/`1`/`2`/`9`); `verify_prm_install.py` (`0`/`1`/`2`); `mcp_server.py` JSON-RPC (`-32700`/`-32601`/`-32602`/`-32603`); `skill_query.py` (`0`/`2`..`8`).

## 1. Executive Summary and Cure-Queue Counts

- **Base commit verified**: `26a0f0e` (`/tmp/prm_verify16`, read-only work tree, all five PRM faces `--selftest` `rc=0` at base).
- **Probes synthesized**: 16 (`v1`..`v16`).
- **Raw defect items reported**: 105 (`v1`: 12, `v2`: 11, `v3`: 2, `v4`: 7, `v5`: 3, `v6`: 6, `v7`: 4, `v8`: 2, `v9`: 7, `v10`: 5, `v11`: 15, `v12`: 3, `v13`: 4, `v14`: 7, `v15`: 9, `v16`: 8).
- **Deduplicated root-cause clusters**: **54** (`36` high, `14` medium, `4` low).

| Face / Surface | High | Medium | Low | Total Clusters | Cluster IDs |
|---|---:|---:|---:|---:|---|
| `tools/prm_pack.py` | 13 | 2 | 0 | 15 | `C01`..`C13`, `C37`, `C38` |
| `tools/prm_route.py` | 5 | 1 | 2 | 8 | `C14`..`C18`, `C41`, `C53`, `C54` |
| `tools/prm_score.py` | 2 | 0 | 1 | 3 | `C19`, `C20`, `C51` |
| `tools/prm_ledger.py` | 7 | 2 | 0 | 9 | `C22`..`C28`, `C42`, `C43` |
| `tools/verify_prm_install.py` | 5 | 3 | 1 | 9 | `C29`..`C33`, `C44`..`C46`, `C52` |
| Cross-face PRM (`pack`/`route`/`score`/`ledger`) | 1 | 2 | 0 | 3 | `C21`, `C39`, `C40` |
| `tools/mcp_server.py` (PRM bridge & `skill_query`) + `tools/skill_query.py` | 3 | 4 | 0 | 7 | `C34`..`C36`, `C47`..`C50` |
| **Total** | **36** | **14** | **4** | **54** | **`C01`..`C54`** |

## 2. Cure-Queue Index

| ID | Severity | Face(s) | Seats | Suspected Root Face / Function | Defect Summary |
|---|---|---|---|---|---|
| `C01` | high | `prm_pack.py` | `v1`, `v2` | `tools/prm_pack.py`: `_is_empty` (:230-231), `_validate_spec_top` (:256-267), `build_pack` (:279, :292) | Falsy/scalar required top-level keys (`evidence: false`, `evidence_md5: false`, `action: false/0/123/"str"`) bypass v1.2 non-empty/required-pin contract at `rc=0` |
| `C02` | high | `prm_pack.py` | `v1`, `v2`, `v10`, `v11` | `tools/prm_pack.py`: `_verify_quote` (:168-181), `build_pack` (:300) | Empty, whitespace-only, or omitted `evidence[].text` auto-verifies `verify="ok"` (`rc=0`) and pulls unquoted lines into judge pack |
| `C03` | high | `prm_pack.py` | `v1`, `v2`, `v10`, `v11`, `v16` | `tools/prm_pack.py`: `_check_post_deltas` (:205-208), `_derive_claims` (:219-227), `build_pack` (:316-328) | Non-dict `post_deltas` bypasses validation, silently degrades claims to `no-advance-claimed`/all-null, and ships raw container in pack (`rc=0`) |
| `C04` | high | `prm_pack.py` | `v1`, `v11`, `v16` | `tools/prm_pack.py`: `_check_post_deltas` (:211), `_derive_claims` (:223), `_write_json` (:346-348), `run` (:357, :365) | Non-finite `NaN`/`Infinity` in `post_deltas` and `pre_state` accepted `rc=0`, writing non-RFC-8259 JSON; `Infinity` flips claim upward |
| `C05` | high | `prm_pack.py` | `v2` | `tools/prm_pack.py`: `_check_post_deltas` (:205-216), `_derive_claims` (:219-227) | Unknown bool/number keys inside `post_deltas` silently ride into judge pack (ground-truth smuggle) while facet typos silently zero claims (`rc=0`) |
| `C06` | high | `prm_pack.py` | `v1` | `tools/prm_pack.py`: `_validate_spec_top` (:251-255), `build_pack` (:324-329) | Misplaced `evidence_md5` inside `action`/`chain`/`pre_state` (and nested `md5`/`evidence_md5`) ignored for verification and leaked verbatim into pack (`rc=0`) |
| `C07` | high | `prm_pack.py` | `v2` | `tools/prm_pack.py`: `_resolve_or_red` (:192-198), `build_pack` (:308) | Absolute path in logical-name slot with a `resolve` hit bypasses T10 path-separator check and leaks local path into blind judge pack (`rc=0`) |
| `C08` | high | `prm_pack.py` | `v1` | `tools/prm_pack.py`: `_resolve_or_red` (:199), `_md5_file` (:155-160) | Integer file descriptor (`0`) accepted as `resolve` target, hashing stdin and passing MD5 pin verification `rc=0` |
| `C09` | high | `prm_pack.py` | `v1`, `v2`, `v16` | `tools/prm_pack.py`: `run_dir` (:401-413 vs :421-424) | `--spec-dir` leaves stale `_packs/<name>.pack.json` on disk when spec becomes unreadable/malformed JSON (`rc=9`), violating T12a stale-removal law |
| `C10` | high | `prm_pack.py` | `v1` | `tools/prm_pack.py`: `_write_json` (:346-348), `run` (:365-366), `run_dir` (:427) | Lone UTF-16 surrogates (`\ud800`) or non-UTF-8 `--rubric-ver` crash `UnicodeEncodeError`; `--spec-dir` leaves 90-byte truncated partial pack and aborts batch |
| `C11` | high | `prm_pack.py` | `v1` | `tools/prm_pack.py`: `_load_lines` (:163-165) | `str.splitlines()` splits on `\v`/`\f`/`\x85`/`\u2028`/`\u2029`/`\r`, shifting line numbers away from `\n`-lines and absorbing 5-line misses as `drift` (`rc=0`) |
| `C12` | high | `prm_pack.py` | `v1` | `tools/prm_pack.py`: `_load_lines` (:163-165) | `errors="replace"` silently rewrites invalid UTF-8 bytes to U+FFFD, emitting non-verbatim text and verifying U+FFFD quotes `ok` (`rc=0`) |
| `C13` | high | `prm_pack.py` | `v2` | `tools/prm_pack.py`: `run` (:357), `run_dir` (:402) | Duplicate top-level JSON keys in spec silently collapse last-wins, dropping earlier `post_deltas` claim without naming (`rc=0`) |
| `C14` | high | `prm_route.py` | `v3`, `v4` | `tools/prm_route.py`: `main` (:1354-1364) | `--rows ""` is falsy, bypassing `--rows` mutual-exclusion with `--verdict`/`--grade`/`--confidence` (emits single-form route `rc=0`) and yielding contradictory `rc=2` with `--arbitrate` |
| `C15` | high | `prm_route.py` | `v4`, `v5`, `v10`, `v12`, `v16` | `tools/prm_route.py`: `main` (:1354-1358, :1365-1373) | Batch mode (`--rows`) silently drops CLI envelope flags (`--chain-id`/`--step-no`/`--pack-md5`/`--pack-ref`) at `rc=0`, bypassing blank-flag `rc=2` |
| `C16` | high | `prm_route.py` | `v10`, `v12`, `v16` | `tools/prm_route.py`: `main` (:1343-1346, :1368), `run` (:353), `build_batch` (:480-481) | Single-form envelope flags default to `""`, accepting explicit `--chain-id ""`/`--pack-ref ""` at `rc=0` instead of `rc=2`; batch emits `"ref": {}` while single omits empty `ref` |
| `C17` | high | `prm_route.py` | `v4`, `v16` | `tools/prm_route.py`: `build_batch` (:442-454) | `SEAT-FAILED` batch rows skip `confidence` provenance-corruption gate, silently overwriting stamped/invalid `confidence` to `null` at `rc=0` |
| `C18` | high | `prm_route.py` | `v16` | `tools/prm_route.py`: `build_batch` (:449, :483) | `SEAT-FAILED` batch output emits `"grade": "none"` (string) instead of `null`, breaking round-trip re-routing (`prm_route --rows`) and `prm_score --rows` join (`rc=9`) |
| `C19` | high | `prm_score.py` | `v6` | `tools/prm_score.py`: `build_score` (:170-177, :247-254), `run` (:279-283), `main` (:557) | Lone surrogates in `route` collapse to duplicate `"?"` keys on stdout (dropping `false_green=1` channel on parse at `rc=0`) and crash `--out` while truncating existing file to 0 bytes |
| `C20` | high | `prm_score.py` | `v16` | `tools/prm_score.py`: `build_score` (:247-254) | `per_route` silently drops untagged rows (`route` omitted/`null`) in mixed batches, hiding `false_green=1` from per-channel view and breaking `sum(per_route) == counts` |
| `C21` | high | `prm_pack.py`, `prm_route.py`, `prm_score.py` | `v6`, `v11` | `prm_pack.py:run` (:355-368), `prm_route.py:run_rows` (:551-573), `prm_score.py:run` (:265-284) | In-place `--spec X --out X` / `--rows X --out X` silently overwrites and destroys the input artifact at `rc=0`, cascading failures to downstream stages/reruns |
| `C22` | high | `prm_ledger.py` | `v7`, `v9` | `tools/prm_ledger.py`: `append_record` (:328-329), `read_ledger` (:252-273) | Missing trailing-newline guard in `append_record` fuses two JSON objects onto line 1 (`rc=0 appended=1`), permanently corrupting the ledger (`rc=9` on all subsequent ops) |
| `C23` | high | `prm_ledger.py` | `v7` | `tools/prm_ledger.py`: `append_record` (:281-336), `state_face` (:371), `stats_face` (:407-436) | Unlocked read-check-append TOCTOU race allows interleaved writers to write duplicate id/fp rows inflating `--stats`, regress domain `admission_state`, invert timestamps, and fuse onto truncated tails at `rc=0` |
| `C24` | high | `prm_ledger.py` | `v8` | `tools/prm_ledger.py`: `round_id` (:241-250), `append_record` (:301-308) | `fp[:8]` (32-bit) id truncation checked before full fingerprint silently drops distinct colliding carriers (`rc=0 duplicate-skip axis=id`), leaving `--state` permanently stale |
| `C25` | high | `prm_ledger.py` | `v9`, `v11`, `v16` | `tools/prm_ledger.py`: `read_ledger` (:252-273), `append_record` (:288-298), `read_face` (:344-347), `state_face` (:366-383), `stats_face` (:407-419) | Cross-face corruption-law divergence: `--append`, `--read`, and `--state` return `rc=0` on ledgers that `--stats` rejects as `CorruptLedger` (`rc=9`), including invalid verdicts and blank `"   "` domains |
| `C26` | high | `prm_ledger.py` | `v9`, `v16` | `tools/prm_ledger.py`: `build_parser` (:986, :999), `main` (:1016-1026), `read_face` (:345), `stats_face` (:408, :437) | Empty-string CLI sentinel collision on `--domain ""`/`--append ""` drops domain filters and bypasses mutual-exclusion at `rc=0`; `--append --domain D` silently ignores `--domain` |
| `C27` | high | `prm_ledger.py` | `v9` | `tools/prm_ledger.py`: `canon` (:137-140), `read_ledger` (:263), `state_face` (:380), `stats_face` (:426, :433) | Non-finite `NaN`/`Infinity` in ledger `round`/`metrics` accepted by `read_ledger` and emitted verbatim by `canon()` as invalid RFC-8259 JSON at `rc=0` |
| `C28` | high | `prm_ledger.py` | `v16` | `tools/prm_ledger.py`: `_check_finite` (:153-164), `validate_record` (:196-199) | `--append` accepts arbitrary strings inside `metrics` (`"agreement": "not-a-number"`) at `rc=0`, violating strict schema (`finite numbers only`) |
| `C29` | high | `verify_prm_install.py` | `v11`, `v15` | `tools/verify_prm_install.py`: `_parse_manifest` (:73, :88-90), `verify` (:107-120) | Empty, malformed-entry, or uppercase `.JSON` manifest yields empty `manifest_table`, silently disabling MD5 checks and returning false `VERIFIED` (`rc=0`) |
| `C30` | high | `verify_prm_install.py` | `v15` | `tools/verify_prm_install.py`: `_find_manifest` (:54-61) | Parent-directory manifest auto-detection fails on trailing slash (`tools/`) or `.`, silently missing parent `MANIFEST.txt` and passing tampered faces `VERIFIED` (`rc=0`) |
| `C31` | high | `verify_prm_install.py` | `v15` | `tools/verify_prm_install.py`: `main` (:260-263), `verify` (:107-111) | Explicit `--manifest ""` silently bypasses both auto-detection and manifest verification, returning false `VERIFIED` (`rc=0`) |
| `C32` | high | `verify_prm_install.py` | `v15`, `v16` | `tools/verify_prm_install.py`: `verify` (:120-126) | Suffix fallback `k.endswith(name)` allows decoy basenames (`fake_prm_pack.py`, `not_prm_pack.py`) to verify missing faces as `VERIFIED` (`rc=0`) or cause spurious `MISMATCH` |
| `C33` | high | `verify_prm_install.py` | `v15` | `tools/verify_prm_install.py`: `_parse_manifest` (:81-85) | `MANIFEST.json` `"rel_path": null` or `""` shadows valid `abs_path`/`path` (and `"md5": null` becomes `"None"`), causing false `DRIFT` or false `VERIFIED` (`rc=0`) |
| `C34` | high | `mcp_server.py`, PRM CLIs | `v14` | `tools/mcp_server.py`: `_validate_arguments` (:5774-5817), `TOOL_SPECS` (:5197, :5252, :5307, :5358); PRM CLI `main()`s | Schema-documented `selftest (takes no other flag)` contract unenforced: `{selftest: true, rows: ...}` silently ignores operational input and returns `isError=false` / `rc=0` |
| `C35` | high | `mcp_server.py` (`skill_query`) | `v13` | `tools/mcp_server.py`: `_skq_source_path` (:930-934), `_skq_read_source` (:941-946), `_skq_source_md5_only` (:966-975) | `skill_query` MCP source resolution is CWD-dependent when `cwd != ROCQWASH_HOME`, failing `query` with `MANIFEST-MISSING` and degrading `list` to `md5_match=None` across all 13 skills |
| `C36` | high | `mcp_server.py`, `skill_query.py` | `v13` | `tools/mcp_server.py`: `_skq_fetch_hit` (:1114), `_skq_run_query` (:1132); `tools/skill_query.py`: `fetch_hit_result` (:373), `run_query` (:391) | Negative `lines` (`--lines -1`) bypasses `<= 8` preview-line cap via Python negative-slice semantics, emitting >8 lines/hit at `rc=0` or empty bodies / spurious `CAP-EXCEEDED` |
| `C37` | medium | `prm_pack.py` | `v1`, `v2`, `v11` | `tools/prm_pack.py`: `_resolve_or_red` (:192, :199), `build_pack` (:279-280, :292-293, :308), `run_dir` (:415) | Type-confused nested spec containers (`evidence`, `evidence_md5`, `resolve`, `emit_paths`, unhashable `file`) crash with uncaught tracebacks and abort `--spec-dir` batches mid-flight |
| `C38` | medium | `prm_pack.py` | `v10` | `tools/prm_pack.py`: `build_pack` (:300-305) | Explicit `"volume_line": null` shadows valid `"line": 1` causing false quote miss (`rc=1`); quote-miss diagnostic prints `"anchor None"` when `"line"` is used |
| `C39` | medium | `prm_pack.py`, `prm_route.py`, `prm_score.py`, `prm_ledger.py` | `v1`, `v2`, `v4`, `v5`, `v6`, `v11`, `v12`, `v13`, `v14` | `prm_pack.py:_write_json` (:346-348) & `run_dir` (:396, :427); `prm_route.py:_emit` (:331-336) & `run_rows` (:567-573); `prm_score.py:run` (:280-283); `prm_ledger.py:append_record` (:328-329) | Unguarded output-path / `_packs` filesystem `OSError` crashes `rc=1` with raw traceback; `prm_route --rows` emits full batch stdout BEFORE failing on `--out` (split-brain) |
| `C40` | medium | `prm_pack.py`, `prm_route.py`, `prm_score.py`, `prm_ledger.py` | `v1`, `v9`, `v11` | `prm_pack.py:run/run_dir` (:357-358, :402-403); `prm_route.py:run_rows` (:551-556); `prm_score.py:run` (:266-271); `prm_ledger.py:load_record/read_ledger` (:207-212, :262-267) | Deeply nested JSON triggers uncaught `RecursionError` (`rc=1`) across all four PRM faces (and aborts `prm_pack --spec-dir` batches mid-flight) |
| `C41` | medium | `prm_route.py` | `v3`, `v5`, `v6` | `tools/prm_route.py`: `_selftest` (:1033-1042, :1079) | Selftest C0 missing-sibling `prm_score.py` guard is dead code; standalone `prm_route.py --selftest` crashes `AttributeError` mid-run |
| `C42` | medium | `prm_ledger.py` | `v9` | `tools/prm_ledger.py`: `read_ledger` (:254-267) | `read_ledger` crashes `rc=1` with uncaught `PermissionError` (`chmod 000`) and uncaught `UnicodeDecodeError` (non-UTF-8 bytes) instead of `rc=9` |
| `C43` | medium | `prm_ledger.py` | `v8` | `tools/prm_ledger.py`: `append_record` (:288-297), `read_ledger` (:252-273) | Every `--append` rescans and parses the whole ledger, causing O(N^2) cumulative build time (~0.50-0.63s/append at depth 6k-10k) |
| `C44` | medium | `verify_prm_install.py` | `v6`, `v11`, `v15` | `tools/verify_prm_install.py`: `_parse_manifest` (:73-86), `verify` (:109) | Malformed, non-UTF-8, or wrong-shape `MANIFEST.json` crashes with uncaught traceback (`JSONDecodeError`/`TypeError`/`UnicodeDecodeError`), emitting 0 bytes stdout |
| `C45` | medium | `verify_prm_install.py` | `v15` | `tools/verify_prm_install.py`: `_md5_file` (:48), `_parse_manifest` (:76, :87) | Unreadable face or manifest (`chmod 000`) crashes with uncaught `PermissionError`, emitting 0 bytes stdout and skipping remaining faces |
| `C46` | medium | `verify_prm_install.py` | `v15` | `tools/verify_prm_install.py`: `verify` (:138-143) | Non-UTF-8 bytes from a face's `--selftest` crash verifier with uncaught `UnicodeDecodeError`, emitting 0 bytes stdout and skipping remaining faces |
| `C47` | medium | `mcp_server.py` | `v14` | `tools/mcp_server.py`: `TOOL_SPECS` (:5186-5198, :5227-5253, :5343-5359) | Three shipped PRM CLI faces (`prm_pack --spec-dir`, `prm_route --attention-queue`, `prm_ledger --stats`) unreachable via MCP (`-32602 unknown argument`), no withholding note |
| `C48` | medium | `mcp_server.py` | `v14` | `tools/mcp_server.py`: `_validate_arguments` (:5774-5817), `_dispatch` (:6197-6202), `_dispatch_message` (:6220-6225) | Embedded NUL byte (`\x00`) in string arguments bypasses guard and surfaces as `-32603 Internal error: embedded null byte` instead of `-32602 Invalid params` |
| `C49` | medium | `mcp_server.py` | `v14` | `tools/mcp_server.py`: `_validate_arguments` (:5792-5795) | Blanket leading-dash guard refuses valid negative-number-like envelope strings (`--step-no -1`, `"-0.5"`, `chain_id "-1"`) that CLI `prm_route` accepts (`rc=0`) |
| `C50` | medium | `mcp_server.py`, `skill_query.py` | `v13` | `tools/skill_query.py`: `ServeCache.source_lines` (:222); `tools/mcp_server.py`: `_skq_read_source` (:960) | Non-UTF-8 bytes in a valid MD5-matched skill source crash both CLI (`UnicodeDecodeError` `rc=1`) and MCP (`-32603 Internal error`) untyped |
| `C51` | low | `prm_score.py` | `v6` | `tools/prm_score.py`: `run` (:280-283) | `stdout` vs `--out` not strictly byte-identical: 1-byte trailing `\n` from `print(line)` on stdout vs no newline in `f.write(line)` |
| `C52` | low | `verify_prm_install.py` | `v15` | `tools/verify_prm_install.py`: `_selftest` (:202, :209, :220, :227, :235) | `--selftest` permanently leaks 5 `vpi_s*` temporary directories into `$TMPDIR` per invocation (plus 4 from S6 child face selftests) |
| `C53` | low | `prm_route.py` | `v4` | `tools/prm_route.py`: `build_batch` (:399-406) | Invisible Unicode `id` (`"\u200b"` ZWSP alone or `"\u200b\u00a0"` ZWSP+NBSP) passes `row_id.strip()` and echoes verbatim as `governing_id` (inconsistent vs NBSP-alone `rc=9`) |
| `C54` | low | `prm_route.py` | `v4` | `tools/prm_route.py`: `_norm_token` (:362-366), `build_batch` (:466-473) | *(Triage note: documented strip+upper)* Whitespace-padded batch `confidence` (`"high "`) strips to `HIGH` (`rc=0`); matches `_norm_token` on all three axes (`v3` clean bill) |

---

## 3. Defect Clusters (High Severity: `C01`..`C36`)

### C01 [HIGH] `prm_pack`: Falsy/scalar required top-level keys bypass v1.2 non-empty and required-pin validation (`rc=0`)
- **Severity**: `high` (ships unverifiable empty-evidence or zero-md5-pin judge packs at `rc=0`, violating the v1.2 strict-key contract)
- **Seats**: `v1` (D1), `v2` (D2)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_is_empty` (`tools/prm_pack.py:230-231`), `_validate_spec_top` (`tools/prm_pack.py:256-267`), `build_pack` (`tools/prm_pack.py:279, 292`)
- **Summary**: `_is_empty(value)` treats only `None` and zero-length containers as empty; non-container scalars (`false`, `0`, `0.0`, `123`, `"just-a-string"`) pass `_validate_spec_top`. Then `spec.get("evidence_md5", []) or []` (`:279`) and `spec.get("evidence", []) or []` (`:292`) coerce falsy scalars to `[]`, emitting green `rc=0` packs with zero verified evidence or zero MD5 pins; scalar `action` passes verbatim into the blind judge pack.
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 1]
Common helper used by recipes: mkbase creates vol.md='# header\nstep closed the wound with proof\ntrailing line\n' and probe.v='From Stdlib Require Import Extraction.\n' (md5 68b376b9379822a41a49145b71fb68a1). PACK=/tmp/prm_verify16_sandbox/v1/prm_pack.py.

Recipe 1a: spec d1a/spec.json (verbatim): {"action":{"r":1},"post_deltas":{"wound_closed":true,"gates_delta":3,"ledger_delta":null,"artifact_delta":null},"evidence":false,"evidence_md5":[{"file":"probe","md5":"68b376b9379822a41a49145b71fb68a1"}],"resolve":{"probe":"<dir>/probe.v"}}. Command: python3 -I $PACK --spec d1a/spec.json --out d1a/pack.json. Expected: rc1 'PACK-RED: empty evidence pack / no pack written'. Actual: rc=0, stdout {"pack_md5":"588ccc0ed450dec1139d4f9273c5431c",...,"evidence_verified":0,...}; pack.json contains "evidence": [] while claimed_outcome is 'advance-claimed' — the exact W0 empty-evidence disease ships green.

Recipe 1b: spec d1b/spec.json (verbatim): {"action":{"r":1},"evidence":[{"file":"probe","volume_line":"L1","text":"From Stdlib"}],"evidence_md5":false,"resolve":{"probe":"<dir>/probe.v"}}. Same command form. Expected: rc1 'empty required spec top-level key: evidence_md5'. Actual: rc=0, stdout {"pack_md5":"04a0e6d6f6a0c36c540c4add991e4989",...,"evidence_verified":1,"evidence_drift":0,"md5_pins":0} — required-since-v1.2 md5 pins silently dropped to zero. Variant: "action":false also passes (rc0, pack carries "action": false, fixture e29).

[From v2 — DEFECT 2]
SETUP: mkdir -p /tmp/prm_v2_repro && printf 'From Stdlib Require Import Extraction.\n' > /tmp/prm_v2_repro/probe.v && printf '# header\nstep closed the wound with proof\nthird marker line\ntrailing line\n' > /tmp/prm_v2_repro/volume.md  (probe.v md5=68b376b9379822a41a49145b71fb68a1). BASE_SPEC = {"chain":{"chain_id":"c1","chain_type":"repair","step_no":1,"round":0},"post_deltas":{"wound_closed":true,"gates_delta":3,"ledger_delta":null,"artifact_delta":null},"action":{"recipe_step_ref":"r","auth_span":{"span":"s","ok":true}},"pre_state":{},"evidence":[{"file":"vol","volume_line":"L2","text":"step closed the wound"},{"file":"probe","volume_line":"L1","text":"From Stdlib Require Import Extraction."}],"evidence_md5":[{"file":"probe","md5":"68b376b9379822a41a49145b71fb68a1"}],"resolve":{"vol":"/tmp/prm_v2_repro/volume.md","probe":"/tmp/prm_v2_repro/probe.v"},"emit_paths":{"vol":"volumes/volume.md","probe":"probes/probe.v"}}
CMD: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16/tools/prm_pack.py --spec SPEC --out OUT.
INPUT: BASE_SPEC with "action": false (also verified: 0, 123, "just-a-string").
EXPECTED: red naming the action shape (contrast: action="" reds 'empty required spec top-level key: action'; {}/[]/None red per docstring prm_pack.py:77-78).
ACTUAL: rc0, pack bytes carry "action": false / 0 / 123 / "just-a-string" into the blind judge's sole permitted input (pack_md5 562212b2a5325cc08a6150faf8f1e2f2 for false).
```

### C02 [HIGH] `prm_pack`: Empty, whitespace-only, or omitted `evidence[].text` auto-verifies `ok` (`rc=0`)
- **Severity**: `high` (unverified quotes pass `verify="ok"` at `rc=0` and pull arbitrary unquoted source lines into the judge pack; `L0` + `""` fabricates `drift` at line 1)
- **Seats**: `v1` (D2), `v2` (D4), `v10` (D1), `v11` (D4)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_verify_quote` (`tools/prm_pack.py:168-181`, lines `174-175`), `build_pack` (`tools/prm_pack.py:300`)
- **Summary**: `_verify_quote` computes `want = str(text).strip()` and tests `want in lines[n - 1]`. Because `"" in any_line` is always `True` and `build_pack` defaults missing `text` to `""` (`ev.get("text", "")`), empty, whitespace-only, or omitted quote text verifies `ok` and copies the full line from disk into the judge pack.
- **Reproduction recipe (verbatim)**:

```text
[From v10 — D1]
- Verbatim input:
  src.txt: "secret line 1\n" (md5=199b03639aa21c970f9c73957f82c12f)
  d1_spec.json: {"action": {"k": 1}, "evidence": [{"file": "s", "line": 1, "text": ""}], "evidence_md5": [{"file": "s", "md5": "199b03639aa21c970f9c73957f82c12f"}], "resolve": {"s": "/tmp/prm_verify16_sandbox/v10/work/repro/src.txt"}}
  (Same result for "text": "   " or omitting the "text" key altogether.)
- Exact command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v10/prm_pack.py --spec /tmp/prm_verify16_sandbox/v10/work/repro/d1_spec.json --out /tmp/prm_verify16_sandbox/v10/work/repro/d1_pack.json
- Expected: rc=1 fail-loud PACK-RED rejecting empty/missing quote text and writing no pack (contract tools/prm_pack.py:7-11: "verify every quote verbatim-at-line against its source ... nothing unverifiable ever reaches one").
- Actual: rc=0, stdout={"pack_md5": "04f895a5981f5ff1d80841e785488944", "pack": "/tmp/prm_verify16_sandbox/v10/work/repro/d1_pack.json", "claimed_outcome": "no-advance-claimed", "evidence_verified": 1, "evidence_drift": 0, "md5_pins": 1}, stderr="", and d1_pack.json contains evidence=[{"file": "s", "line": 1, "text": "secret line 1", "verify": "ok"}].

[From v1 — DEFECT 2 (omitted text + L0 drift variant)]
Recipe: spec d2/spec.json (verbatim): {"action":{"r":1},"evidence":[{"file":"probe","volume_line":"L1"}],"evidence_md5":[{"file":"probe","md5":"68b376b9379822a41a49145b71fb68a1"}],"resolve":{"probe":"<dir>/probe.v"}} (text key omitted; same result with "text":"" or "text":"   "). Command: python3 -I $PACK --spec d2/spec.json --out d2/pack.json. Expected: rc1 red naming the unverifiable quote. Actual: rc=0, pack evidence = [{"file":"probe","line":1,"text":"From Stdlib Require Import Extraction.","verify":"ok"}], evidence_verified:1. Variant e25: {"file":"vol","volume_line":"L0","text":""} -> rc0, "line":1,"text":"# header","verify":"drift" (fabricated from nonexistent anchor 0).
```

### C03 [HIGH] `prm_pack`: Non-dict `post_deltas` silently degrades claims to `no-advance-claimed` and rides pack raw (`rc=0`)
- **Severity**: `high` (violates T10 anti-silent-degradation contract; silently flips advance claims to `no-advance-claimed` / all-null facets and ships malformed non-object `post_deltas` into the judge pack at `rc=0`)
- **Seats**: `v1` (D8), `v2` (D5), `v10` (D4), `v11` (D3), `v16` (D6, part 1)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_check_post_deltas` (`tools/prm_pack.py:205-208`), `_derive_claims` (`tools/prm_pack.py:219-227`), `build_pack` (`tools/prm_pack.py:316-328`)
- **Summary**: `_check_post_deltas` returns early without error when `not isinstance(post_deltas, dict)`. `_derive_claims` silently substitutes `{}` (all facets `null`, `claimed_outcome="no-advance-claimed"`), while `build_pack` writes the non-dict `post_deltas` verbatim into `pack["post_deltas"]` (and falsy `[]`/`false` collapse to `{}` via `or {}` at `:316`).
- **Reproduction recipe (verbatim)**:

```text
[From v10 — D4]
- Verbatim input:
  src.txt: "secret line 1\n" (md5=199b03639aa21c970f9c73957f82c12f)
  d3_spec.json: {"action": {"k": 1}, "post_deltas": ["bad"], "evidence": [{"file": "s", "line": 1, "text": "secret"}], "evidence_md5": [{"file": "s", "md5": "199b03639aa21c970f9c73957f82c12f"}], "resolve": {"s": "/tmp/prm_verify16_sandbox/v10/work/repro/src.txt"}}
- Exact command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v10/prm_pack.py --spec /tmp/prm_verify16_sandbox/v10/work/repro/d3_spec.json --out /tmp/prm_verify16_sandbox/v10/work/repro/d3_pack.json
- Expected: rc=1 fail-loud PACK-RED rejecting non-object post_deltas with no pack written (per tools/prm_pack.py:19,33-35: post_deltas is an object of bool/number/null values, never silently degraded to null).
- Actual: rc=0, stdout={"pack_md5": "097fa529ccea93a393e3716718d3ec01", "pack": "/tmp/prm_verify16_sandbox/v10/work/repro/d3_pack.json", "claimed_outcome": "no-advance-claimed", "evidence_verified": 1, "evidence_drift": 0, "md5_pins": 1}, stderr="", and d3_pack.json has "post_deltas": ["bad"] with "claimed_outcome": "no-advance-claimed".

[From v1 — DEFECT 8 / v2 — DEFECT 5 / v11 — D3 / v16 — Defect 6]
Also reproduced at rc=0 for "post_deltas": "bad" (v1 d8 md5 828d85bc..., v2 md5 5f005703...), "post_deltas": [1, 2] (v2 md5 d3717724...), "post_deltas": [1, 2, 3] / "corrupt" (v11), "post_deltas": ["wound_closed", true] (v16), "post_deltas": 123 / 42 / true, and "post_deltas": [] / false (coerced to {}).
```

### C04 [HIGH] `prm_pack`: Non-finite `NaN`/`Infinity` literals emit non-RFC-8259 pack JSON (`rc=0`) and flip `claimed_outcome`
- **Severity**: `high` (emits invalid RFC-8259 JSON with `rc=0`, computes `pack_md5` over non-standard tokens, breaks strict JSON consumers, and lets `Infinity` flip `claimed_outcome` to `advance-claimed`)
- **Seats**: `v1` (D9), `v11` (D2), `v16` (D6, part 2) *(also observed in `v10` notes)*
- **Suspected root face/function**: `tools/prm_pack.py` -- `_check_post_deltas` (`tools/prm_pack.py:211`), `_derive_claims` (`tools/prm_pack.py:223`), `_write_json` (`tools/prm_pack.py:346-348`), `_pack_digest` (`tools/prm_pack.py:352`), `run` (`tools/prm_pack.py:357, 365`), `run_dir` (`tools/prm_pack.py:402`)
- **Summary**: `json.load` accepts Python non-standard `NaN`/`Infinity`, `_check_post_deltas` accepts any `float` without `math.isfinite`, passthrough `pre_state` is unchecked, and `json.dump`/`json.dumps` omits `allow_nan=False`. `Infinity > 0` evaluates `True` in `_derive_claims`, flipping `claimed_outcome` to `"advance-claimed"`.
- **Reproduction recipe (verbatim)**:

```text
[From v11 — D2]
INPUT: {"chain":{"chain_id":"c1"},"post_deltas":{"wound_closed":NaN,"gates_delta":Infinity,"ledger_delta":null,"artifact_delta":null},"action":{"a":1},"evidence":[{"file":"vol","volume_line":"L2","text":"step closed the wound"}],"evidence_md5":[{"file":"probe","md5":"<PROBE_MD5>"}],"resolve":<RESOLVE>} (literal NaN/Infinity tokens in the spec file).
CMD: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I $F/prm_pack.py --spec spec_nan.json --out pack_nan.json.
EXPECTED: named red rc1 - the kit's own law reds non-finite numbers ('NaN is not data', prm_ledger.py:153-158 _check_finite), and the pack is the judge's sole permitted input ('nothing unverifiable ever reaches one', prm_pack.py:10-11).
ACTUAL: rc=0; pack file contains '"wound_closed": NaN,' and '"gates_delta": Infinity,' and '"claimed_outcome": "advance-claimed"' (Infinity>0); pack_md5 f8b9ed2151df72876c3b5779bd3da1fd computed over invalid JSON; a strict RFC-8259 consumer (json.load with parse_constant raising) fails: ValueError: non-finite token NaN. Second vector: NaN in passthrough pre_state ({"pre_state":{"score":NaN}}) -> rc0, NaN in pack, no validation anywhere on the passthrough path.

[From v1 — DEFECT 9]
Recipe d9: spec d9/spec.json = green spec with "post_deltas":{"wound_closed":NaN,"gates_delta":null,"ledger_delta":null,"artifact_delta":null} (raw NaN literal); python3 -I $PACK --spec d9/spec.json --out d9/pack.json. Expected: rc1 red (NaN is not bool/number/null JSON) or rc9 unreadable. Actual: rc=0, stdout {"pack_md5":"59f25768751bb82425a3d233cfa98ec5",...}; pack.json contains bare `"wound_closed": NaN,` (grep lines 7 and 14 — also mirrored into claimed_facets); strict parse of the pack: ValueError 'non-standard constant NaN'.
```

### C05 [HIGH] `prm_pack`: Unknown bool/number keys inside `post_deltas` smuggled into judge pack; facet typos silently zero claims (`rc=0`)
- **Severity**: `high` (violates blindness contract by smuggling arbitrary boolean/numeric keys such as `ground_truth: true` into the judge pack, and silently drops advance claims when a canonical facet key is typoed)
- **Seats**: `v2` (D6)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_check_post_deltas` (`tools/prm_pack.py:205-216`), `_derive_claims` (`tools/prm_pack.py:219-227`)
- **Summary**: Unlike top-level keys (checked against `SPEC_TOP_KEYS`), `post_deltas` has no key whitelist against `FACET_FIELDS`. Unknown keys carrying bool/int/float pass `_check_post_deltas` and enter `pack["post_deltas"]` verbatim, while `_derive_claims` reads only `FACET_FIELDS` and silently zeroes typoed claims.
- **Reproduction recipe (verbatim)**:

```text
[From v2 — DEFECT 6]
CMD: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16/tools/prm_pack.py --spec SPEC --out OUT.
INPUT A (typo claim loss): BASE_SPEC with "post_deltas":{"wound_close":true,"gate_delta":3} -> EXPECTED: named unknown-key red (top-level precedent) or claim preserved. ACTUAL: rc0, claimed_outcome='no-advance-claimed', claimed_facets all null, pack carries the typo keys verbatim (md5 43491e7a101ee56ba69769888ad1c912) — the caller's real advance claim silently lost.
INPUT B (ground-truth smuggle): "post_deltas":{"wound_closed":null,...,"ground_truth":true,"judge_bonus":999} -> ACTUAL rc0, pack bytes carry ground_truth:true and judge_bonus:999 into the blind judge's sole permitted input (md5 5cdca026090702cf0cde5da2a92898ed), while the identical smuggle with a string value reds 'post_deltas.ground_truth must be bool/number/null, got str'. The same smuggle at top level reds 'unknown spec top-level key(s)'.
```

### C06 [HIGH] `prm_pack`: Misplaced `evidence_md5` inside `action`/`chain`/`pre_state` unverified and leaked into judge pack (`rc=0`)
- **Severity**: `high` (unverified pins with nonexistent targets reach the blind judge pack at `rc=0`)
- **Seats**: `v1` (D10)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_validate_spec_top` (`tools/prm_pack.py:251-255`), `build_pack` (`tools/prm_pack.py:324-329`)
- **Summary**: `_validate_spec_top` checks only `post_deltas` for misplaced `evidence`/`evidence_md5` keys (`:253`). Identical misplaced `evidence_md5` nested under `action`, `chain`, or `pre_state` (and `md5` inside an `evidence` item or `evidence_md5` inside a pin object) is never verified and is copied verbatim into the emitted pack.
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 10]
Recipe d10: spec d10/spec.json (verbatim action key): "action":{"r":1,"evidence_md5":[{"file":"ghost","md5":"00000000000000000000000000000000"}]} plus valid top-level evidence/evidence_md5/resolve; python3 -I $PACK --spec d10/spec.json --out d10/pack.json.
Expected: red naming the misplaced pin (ghost does not exist; the pin is never verified).
Actual: rc=0, stdout {"pack_md5":"a7e3f94b73ffea43251a395cb31527ac",...}; pack.json action = {"r": 1, "evidence_md5": [{"file": "ghost", "md5": "00000000000000000000000000000000"}]} — an unverified, nonexistent-target pin shipped to the judge inside the pack. Contrast N24: the identical nesting inside post_deltas correctly reds 'misplaced evidence ...'. Also silently ignored: 'md5' key inside an evidence item (N23) and 'evidence_md5' inside a pin object (R3 nested_md5_inside_pin) — both rc0.
```

### C07 [HIGH] `prm_pack`: Absolute path in logical-name slot with a `resolve` hit leaks local path into blind judge pack (`rc=0`)
- **Severity**: `high` (violates blindness contract "emitted pack carries no local paths")
- **Seats**: `v2` (D7)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_resolve_or_red` (`tools/prm_pack.py:192-198`), `build_pack` (`tools/prm_pack.py:308`)
- **Summary**: The T10 path-separator check (`"/" in logical or "\\" in logical`, `:194`) runs only inside `if path is None:` (resolve miss). When `resolve` maps the absolute path to itself and `emit_paths` does not rename it, `emit.get(logical, logical)` writes the local filesystem path verbatim into `pack["evidence"]`.
- **Reproduction recipe (verbatim)**:

```text
[From v2 — DEFECT 7]
INPUT: BASE_SPEC with emit_paths deleted, "evidence":[{"file":"/tmp/prm_v2_repro/volume.md","volume_line":"L2","text":"step closed the wound"}], "resolve" added key "/tmp/prm_v2_repro/volume.md"->same path.
CMD: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16/tools/prm_pack.py --spec SPEC --out OUT.
EXPECTED: the resolve-map red by name regardless of hit.
ACTUAL: rc0, pack evidence [{"file":"/tmp/prm_v2_repro/volume.md","line":2,...,"verify":"ok"}] — local filesystem path shipped to the blind judge (md5 9acd049dff40d8bb8d91d0e7f9def6e1).
```

### C08 [HIGH] `prm_pack`: Integer file descriptor accepted as `resolve` target (hashes stdin fd `0` and passes pin `rc=0`)
- **Severity**: `high` (MD5 pin passes against arbitrary open file descriptor/stdin rather than an absolute file path, violating `resolve{logical: absolute_path}`)
- **Seats**: `v1` (D7)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_resolve_or_red` (`tools/prm_pack.py:199`), `_md5_file` (`tools/prm_pack.py:155-160`)
- **Summary**: Neither `_resolve_or_red` nor `_md5_file` enforces `isinstance(path, str)`. In Python, `os.path.isfile(0)` returns `True` when stdin is a regular file, and `open(0, "rb")` hashes stdin (and closes fd `0` on exit, causing subsequent reads of fd `0` to fail inconsistently).
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 7]
Recipe d7fix: mkbase; spec d7fix/spec.json (verbatim): {"action":{"r":1},"evidence":[{"file":"vol","volume_line":"L2","text":"step closed the wound"}],"evidence_md5":[{"file":"probe","md5":"68b376b9379822a41a49145b71fb68a1"}],"resolve":{"probe":0,"vol":"<dir>/vol.md"}}.
Command: python3 -I $PACK --spec d7fix/spec.json --out d7fix/pack.json < d7fix/probe.v.
Expected: red naming the non-string path (integer is not an absolute_path).
Actual: rc=0, stdout {"pack_md5":"a90aa082a6c3ebc8b7fa989ae9fca95a",...,"evidence_verified":1,"evidence_drift":0,"md5_pins":1} — md5 pin 'verified' against stdin fd 0 content. Corollary (observed, recipes/d7 first attempt): resolve {"vol":0,"probe":0} -> pin loop open(0) closes fd 0, evidence then reds 'evidence 0 target missing: vol' — same root, inconsistent outcome.
```

### C09 [HIGH] `prm_pack`: `--spec-dir` leaves stale `_packs/<name>.pack.json` on disk when spec becomes unreadable JSON (`rc=9`)
- **Severity**: `high` (downstream blind judge reading `_packs/*.pack.json` consumes a stale pack from a prior green run after its spec becomes broken/empty/non-UTF-8, violating the T12a stale-removal law)
- **Seats**: `v1` (D5), `v2` (D11), `v16` (D5)
- **Suspected root face/function**: `tools/prm_pack.py` -- `run_dir` (`tools/prm_pack.py:401-413` vs `421-424`)
- **Summary**: `run_dir` removes a pre-existing `out_path` and records `"stale_pack_removed": true` in the `except PackRed:` handler (`:421-424`), but omits the same removal in the `except (OSError, ValueError):` spec-unreadable handler (`:403-413`), even though that handler emits `PACK-RED: spec unreadable`.
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 5]
Recipe d5 (3 commands, dir d5 with s.json = valid green spec):
(1) python3 -I $PACK --spec-dir d5 -> rc0, _packs/s.pack.json written (pack_md5 04a0e6d6...).
(2) : > d5/s.json (0-byte empty payload); rerun -> rc=1, stdout {"spec":"s.json","rc":9,...,"reds":["spec unreadable: Expecting value: line 1 column 1 (char 0)"]}, stderr 'PACK-RED: spec unreadable ... (s.json)', and _packs/s.pack.json STILL ON DISK (test -f: YES); no stale_pack_removed in summary.
(3) printf '\xff\xfe\x80' > d5/s.json (invalid UTF-8); rerun -> rc=1 'spec unreadable: ''utf-8'' codec can''t decode byte 0xff...'', stale pack STILL on disk: YES.
Expected: removal + stale_pack_removed:true like the PackRed path (verified working in the same sequence when s.json is made a quote-miss red: stale_pack_removed:true).

[From v2 — DEFECT 11 / v16 — Defect 5]
(1) write valid BASE_SPEC to batch/s1.json, run:
    bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/prm_pack.py --spec-dir batch
(2) overwrite batch/s1.json with: {broken json
(3) rerun --spec-dir batch.
Expected: batch/_packs/s1.pack.json removed and summary records "stale_pack_removed": true.
Actual: rc=1 printing {"spec": "s1.json", "rc": 9, "pack": "", "pack_md5": "", "reds": ["spec unreadable: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)"]} while batch/_packs/s1.pack.json remains on disk (stale_pack_still_exists=True).
```

### C10 [HIGH] `prm_pack`: Lone UTF-16 surrogates or non-UTF-8 `--rubric-ver` crash `UnicodeEncodeError`, leaving a truncated partial pack in `--spec-dir`
- **Severity**: `high` (in `--spec-dir` mode writes a 90-byte truncated, invalid-JSON partial `.pack.json` to disk before crashing and aborts remaining specs in the batch, violating both "never a partial pack" and batch isolation)
- **Seats**: `v1` (D4: 4a, 4b, 4c)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_write_json` (`tools/prm_pack.py:346-348`), `run` (`tools/prm_pack.py:365-366`), `run_dir` (`tools/prm_pack.py:427`)
- **Summary**: Valid ASCII JSON `\ud800` escapes decode into Python lone surrogates, and non-UTF-8 `--rubric-ver` bytes arrive via `surrogateescape`. In `run()` line 366 `payload.encode("utf-8")` raises uncaught `UnicodeEncodeError`; in `run_dir()` line 427 `_write_json` streams directly to the open file before `_pack_digest`, leaving a 90-byte truncated pack on disk and killing the batch.
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 4 (4a, 4b, 4c)]
4a d4a: spec with "chain":{"chain_id":"\ud800"} (raw file bytes contain backslash-u-d-8-0-0; valid ASCII JSON): python3 -I $PACK --spec d4a/spec.json --out d4a/pack.json -> rc=1 Traceback 'line 366 ... UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800' in position 91: surrogates not allowed'; no pack, no summary. Expected: named PACK-RED rc1.

4b d4b (batch, worst form): dir with a_surr.json (same \ud800 in chain_id) + b_green.json (valid); python3 -I $PACK --spec-dir <dir> -> rc=1 Traceback (line 427 _write_json -> line 348 UnicodeEncodeError); _packs/a_surr.pack.json LEFT ON DISK with 90 bytes ending `"chain_id": ` (od-verified tail), python json.load of it -> 'JSONDecodeError: Expecting value: line 5 column 15 (char 90)'; b_green.pack.json never created. Expected: 'never a partial pack' + red-fails-alone.

4c d4c: python3 -I $PACK --spec good/spec.json --out o.json --rubric-ver $'R-\xff\xfe' (raw 0xff 0xfe bytes in argv, decoded by surrogateescape) -> rc=1 Traceback 'line 366 ... UnicodeEncodeError: ... surrogates not allowed'.
```

### C11 [HIGH] `prm_pack`: `str.splitlines()` splits on non-`\n` Unicode/control line separators, shifting pack line numbers (`rc=0`)
- **Severity**: `high` (pack asserts wrong line number and falsely verifies a 5-line-off anchor as `drift` at `rc=0`)
- **Seats**: `v1` (D11)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_load_lines` (`tools/prm_pack.py:163-165`)
- **Summary**: `f.read().splitlines()` splits on `\v`, `\f`, `\x85` (NEL), `\u2028`, `\u2029`, `\x1c`..`\x1e`, and lone `\r` in addition to `\n`, causing emitted pack line numbers to diverge from standard `\n`-line numbering (`wc`/`grep`/editors) and allowing the +-3 drift window to absorb larger shifts.
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 11]
Recipe d11: printf 'L1\vL2\fL3\xc2\x85L4\xe2\x80\xa8L5\nreal-7\n' > d11/sep.md (python byte-count: 2 '\n' newlines, so 'real-7' is \n-line 2); pin its md5; spec evidence [{"file":"vol","volume_line":"L7","text":"real-7"}]; python3 -I $PACK --spec d11/spec.json --out d11/pack.json.
Expected: anchor L7 is 5 lines off the true \n-line 2 -> quote miss red (drift window is 3).
Actual: rc=0, pack evidence [{"file":"vol","line":6,"text":"real-7","verify":"drift"}] — the pack asserts the quote sits at line 6 of a 2-\n-line file; drift window silently absorbs the 4-line phantom shift. Lone-\r files behave the same (fixture u21).
```

### C12 [HIGH] `prm_pack`: `errors="replace"` in `_load_lines` emits fabricated U+FFFD text and falsely verifies U+FFFD quotes (`rc=0`)
- **Severity**: `high` (pack text is not verbatim source content, distinct invalid-byte sequences collapse, and a U+FFFD quote that appears nowhere in the source verifies `verify="ok"` at `rc=0`)
- **Seats**: `v1` (D12)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_load_lines` (`tools/prm_pack.py:163-165`)
- **Summary**: Opening source volumes with `encoding="utf-8", errors="replace"` silently substitutes U+FFFD for invalid UTF-8 byte sequences rather than rejecting non-UTF-8 sources or preserving exact content.
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 12]
Recipe d12: printf '# header\nstep closed \xff\xfe the wound\ntrailing line\n' > d12/raw.md; pin its raw-byte md5; spec evidence [{"file":"vol","volume_line":"L2","text":"\ufffd\ufffd the wound"}] (text contains two U+FFFD chars); python3 -I $PACK --spec d12/spec.json --out d12/pack.json.
Expected: red — no line of the file contains U+FFFD, and pack text must be verbatim (prm_pack.py:7-8).
Actual: rc=0, stdout {"pack_md5":"07db47b2b5f4f51ae5c49b3574241766",...}; file bytes at match site are b'step closed \xff\xfe the wound' while pack evidence = [{"file":"vol","line":2,"text":"step closed \ufffd\ufffd the wound","verify":"ok"}] — 'ok' verdict on text that exists nowhere in the source, and \x80\x81 would match identically (all invalid bytes collapse to U+FFFD).
```

### C13 [HIGH] `prm_pack`: Duplicate top-level JSON keys in spec silently collapse last-wins (`rc=0`)
- **Severity**: `high` (silently drops an earlier `post_deltas` advance claim without naming the duplicate key, flipping `claimed_outcome` at `rc=0`; note triage context from `v2` that standard `json.load` is last-wins unless guarded with `object_pairs_hook`)
- **Seats**: `v2` (D10)
- **Suspected root face/function**: `tools/prm_pack.py` -- `run` (`tools/prm_pack.py:357`), `run_dir` (`tools/prm_pack.py:402`)
- **Summary**: `json.load` without a duplicate-key `object_pairs_hook` silently overwrites duplicate keys in the spec JSON, allowing a second `post_deltas` (or `evidence`) block to discard the first without raising a strict-key red.
- **Reproduction recipe (verbatim)**:

```text
[From v2 — DEFECT 10]
INPUT (exact bytes): {"chain":{"chain_id":"c1","chain_type":"repair","step_no":1,"round":0},"post_deltas":{"wound_closed":true,"gates_delta":3,"ledger_delta":null,"artifact_delta":null},"post_deltas":{"wound_closed":false,"gates_delta":0,"ledger_delta":null,"artifact_delta":null},"action":{"recipe_step_ref":"r"},"evidence":[{"file":"vol","volume_line":"L2","text":"step closed the wound"}],"evidence_md5":[{"file":"probe","md5":"68b376b9379822a41a49145b71fb68a1"}],"resolve":{"vol":"/tmp/prm_v2_repro/volume.md","probe":"/tmp/prm_v2_repro/probe.v"}}.
CMD: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16/tools/prm_pack.py --spec SPEC --out OUT.
EXPECTED: named red on the duplicated key (strict-key discipline reds every other spec anomaly by name).
ACTUAL: rc0, pack claims wound_closed:false/gates_delta:0/no-advance-claimed — the first post_deltas silently discarded (md5 a3f3dd4935520aa63d338fbc0cd091a6).
```

### C14 [HIGH] `prm_route`: `--rows ""` is falsy, bypassing `--rows` mutual-exclusion (`rc=0`) and causing contradictory `rc=2` with `--arbitrate`
- **Severity**: `high` (`--rows "" --verdict MATCH --grade G1` silently ignores `--rows` and emits a single-form route at `rc=0` instead of `rc=2`, violating the mutual-exclusion gate)
- **Seats**: `v3` (D2), `v4` (D2)
- **Suspected root face/function**: `tools/prm_route.py` -- `main` (`tools/prm_route.py:1354-1364`)
- **Summary**: `if args.rows:` tests truthiness rather than `args.rows is not None`. Passing `--rows ""` skips the batch branch altogether: with single-form axes it routes single-form at `rc=0`; with `--arbitrate`/`--attention-queue` it emits the self-contradictory error `--arbitrate requires --rows (batch form)`.
- **Reproduction recipe (verbatim)**:

```text
[From v3 — DEFEKT 2]
python3 -I /tmp/prm_verify16_sandbox/v3/prm_route.py --rows "" --verdict MATCH --grade G1
Expected: rc2 (mutual-exclusion error; control with a real rows path: --rows /tmp/prm_verify16_sandbox/v3/data/batch/grid27.json --verdict MATCH -> rc2 'error: --rows is mutually exclusive with --verdict/--grade/--confidence').
Actual: rc=0 with route line {"schema": "rocqwash-prm-route/1", "verdict": "MATCH", "grade": "G1", "confidence": "MED", "route": "spot-check", "basis": "G1 at MED confidence: grade boundary is the known high-variance face, one look"} — the single-form route is emitted with no rows file ever opened; envelope flags given in this state are silently dropped.

[From v4 — DEFECT 2]
Command A: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows '' --arbitrate
Expected A: rc2 '--arbitrate requires --rows (batch form)' is impossible here because --rows WAS provided; correct behavior is the rc9 rows-unreadable path (the empty string is not a readable file) or an argparse file check.
Actual A: rc2 with stderr 'prm_route.py: error: --arbitrate requires --rows (batch form)' — the face demands a flag it was just given. Same for --rows '' --attention-queue -> rc2 '--attention-queue requires --rows'.
Command B: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows '' --verdict MATCH --grade G1
Actual B: rc0, stdout = {"schema": "rocqwash-prm-route/1", "verdict": "MATCH", "grade": "G1", "confidence": "MED", "route": "spot-check", "basis": "G1 at MED confidence: ..."} — --rows is silently ignored, single form runs.
```

### C15 [HIGH] `prm_route`: Batch mode (`--rows`) silently drops CLI envelope flags (`--chain-id`/`--step-no`/`--pack-md5`/`--pack-ref`) at `rc=0` and bypasses blank-flag `rc=2`
- **Severity**: `high` (valid caller provenance flags are silently discarded with `rc=0`, and blank envelope flags like `--chain-id "   "` bypass the documented `rc=2` usage gate)
- **Seats**: `v4` (D3), `v5` (D3), `v10` (D2), `v12` (D2), `v16` (D1, batch part)
- **Suspected root face/function**: `tools/prm_route.py` -- `main` (`tools/prm_route.py:1354-1358, 1365-1373`)
- **Summary**: `main()` returns `run_rows(...)` at lines `1354-1358` before checking or rejecting `args.chain_id`, `args.step_no`, `args.pack_md5`, or `args.pack_ref` (which are validated only in the single-form branch at `:1365-1373`).
- **Reproduction recipe (verbatim)**:

```text
[From v10 — D2]
- Verbatim input:
  d2_rows.json: [{"verdict": "MATCH", "grade": "G1", "confidence": "HIGH"}]
- Exact commands:
  (a) bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v10/prm_route.py --rows /tmp/prm_verify16_sandbox/v10/work/repro/d2_rows.json --chain-id c1 --pack-md5 aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
  (b) bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v10/prm_route.py --rows /tmp/prm_verify16_sandbox/v10/work/repro/d2_rows.json --chain-id "   "
- Expected: rc=2 usage error (single-form envelope flags are mutually exclusive with --rows, and tools/prm_route.py:51 mandates "a provided-but-blank envelope flag is rc2 too"); or if supported, stamped into output — never silently dropped.
- Actual: Both commands return rc=0, stderr="", and omit "ref" completely:
  {"schema": "rocqwash-prm-route/1", "row": 0, "verdict": "MATCH", "grade": "G1", "confidence": "HIGH", "route": "release", "basis": "clean MATCH at HIGH confidence"}
  {"schema": "rocqwash-prm-route-batch/1", "rows": 1, "route_counts": {"release": 1, "spot-check": 0, "full-audit": 0, "escalate": 0}, "highest_scrutiny": "release"}

[From v4 — DEFECT 3 / v5 — DEFECT 3 / v12 — DEFECT 2 / v16 — Defect 1]
Also reproduced with --arbitrate:
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows d3a.json --arbitrate --chain-id '   ' -> rc0 (expected rc2).
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows d3a.json --arbitrate --chain-id cw-16 --pack-ref p.json -> rc0, output byte-identical to run without envelope flags (no "ref" key anywhere).
```

### C16 [HIGH] `prm_route`: Explicit empty-string envelope flags (`--chain-id ""`) pass at `rc=0` instead of `rc=2`; empty `ref: {}` diverges single vs batch
- **Severity**: `high` (explicit blank envelope flag such as forwarded `prm_pack` `"pack": ""` silently passes at `rc=0` instead of `rc=2`, and batch `ref: {}` emits `"ref": {}` while single-form omits empty `ref`)
- **Seats**: `v10` (D3), `v12` (D1), `v16` (D1, single/empty-ref part)
- **Suspected root face/function**: `tools/prm_route.py` -- `main` (`tools/prm_route.py:1343-1346, 1368`), `run` (`tools/prm_route.py:353`), `build_batch` (`tools/prm_route.py:480-481`)
- **Summary**: `argparse` sets `default=""` for all four envelope flags, and line 1368 skips `if value == "": continue`, making an explicitly supplied empty string indistinguishable from an omitted flag. Meanwhile `run()` uses `if ref:` (`:353`, omitting `{}`), whereas `build_batch()` uses `if row_ref is not None:` (`:480`, emitting `"ref": {}`).
- **Reproduction recipe (verbatim)**:

```text
[From v10 — D3]
- Verbatim input: CLI argv with explicit empty string "" for --chain-id (or --pack-ref "", e.g. forwarding prm_pack's "pack": "" when --out is omitted).
- Exact command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v10/prm_route.py --verdict MATCH --grade G1 --chain-id ""
- Expected: rc=2 with "prm_route.py: error: --chain-id must be a non-empty string when provided" (per tools/prm_route.py:51 "a provided-but-blank envelope flag is rc2 too", matching --chain-id " " which exits rc=2).
- Actual: rc=0, stderr="", stdout={"schema": "rocqwash-prm-route/1", "verdict": "MATCH", "grade": "G1", "confidence": "MED", "route": "spot-check", "basis": "G1 at MED confidence: grade boundary is the known high-variance face, one look"} (field silently dropped because value == "" triggers continue at line 1368).

[From v12 — DEFECT 1 / v16 — Defect 1 (empty ref divergence)]
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v12/prm_route.py --verdict MATCH --grade G1 --confidence HIGH --chain-id "" -> rc=0 (same for --step-no "", --pack-md5 "", --pack-ref "").
Additionally (v16): [{"verdict":"MATCH","grade":"G1","confidence":"HIGH","ref":{}}] emits "ref": {} in batch form, whereas single form omits ref when empty.
```

### C17 [HIGH] `prm_route`: `SEAT-FAILED` batch rows skip `confidence` provenance-corruption check and silently overwrite to `null` (`rc=0`)
- **Severity**: `high` (provenance-corruption gate fires for stamped `grade` on `SEAT-FAILED`, but silently accepts and erases stamped or type-invalid `confidence` at `rc=0`)
- **Seats**: `v4` (D1), `v16` (D2, confidence part) *(also observed in `v3` notes, `v12` notes)*
- **Suspected root face/function**: `tools/prm_route.py` -- `build_batch` (`tools/prm_route.py:442-454`)
- **Summary**: The `if verdict == SEAT_FAILED:` branch checks `row.get("grade") is not None` (`:443`) but never inspects `row.get("confidence")`, unconditionally setting `confidence = None` (`:450`).
- **Reproduction recipe (verbatim)**:

```text
[From v4 — DEFECT 1]
Input file d1a.json, bytes: [{"id": "sf1", "verdict": "SEAT-FAILED", "grade": null, "confidence": "HIGH"}]
Command: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows d1a.json --arbitrate
Expected: rc9 ROUTE-RED 'row 0: confidence HIGH stamped on SEAT-FAILED row (provenance corruption)' — the face already reds the sibling corruption 'grade G1 stamped on SEAT-FAILED row' (prm_route.py:442-448) and the module docstring line 25-28 says SEAT-FAILED rows carry no grade because a stamped field is provenance corruption; confidence is the other routing axis.
Actual: rc0; stdout = {"schema": "rocqwash-prm-route/1", "row": 0, "id": "sf1", "verdict": "SEAT-FAILED", "grade": "none", "confidence": null, "route": "full-audit", ...} then a summary line with "governing_row": 0, "governing_id": "sf1". Also accepts type-invalid values: [{"id": "sf2", "verdict": "SEAT-FAILED", "grade": null, "confidence": 12345}] -> rc0 same shape. Control proving the expected shape: [{"id": "sf3", "verdict": "SEAT-FAILED", "grade": "G1"}] -> rc9 ROUTE-RED "grade 'G1' stamped on SEAT-FAILED row (provenance corruption)".

[From v16 — Defect 2 (confidence part)]
sf_conf.json: [{"verdict": "SEAT-FAILED", "grade": null, "confidence": "GARBAGE"}]
Command: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/prm_route.py --rows sf_conf.json
Actual: rc=0, silently overwrites "confidence": "GARBAGE" to "confidence": null.
```

### C18 [HIGH] `prm_route`: `SEAT-FAILED` batch output emits `"grade": "none"` (string), breaking round-trip re-routing and `prm_score` join
- **Severity**: `high` (emitted `SEAT-FAILED` route rows are rejected `rc=9` by both `prm_route --rows` and `prm_score --rows`, breaking cross-face schema round-trip)
- **Seats**: `v16` (D2, grade part) *(also observed in `v10` notes)*
- **Suspected root face/function**: `tools/prm_route.py` -- `build_batch` (`tools/prm_route.py:449, 483`), cross-checked against `tools/prm_score.py:148-169`
- **Summary**: `build_batch` sets `grade_key = "none"` (`:449`) while setting `confidence = None` (`:450`), emitting `"grade": "none"` at `:483`. Both `prm_route` (`:443`) and `prm_score` (`:157-168`) reject `"grade": "none"` on `SEAT-FAILED` rows with `rc=9`. Direct code inspection confirms `prm_route.py`'s selftest asserts `confidence is None` at `:751-754` and does not assert `grade == "none"`.
- **Reproduction recipe (verbatim)**:

```text
[From v16 — Defect 2]
- Input (verbatim) — file in.json:
  [{"id": "c1", "verdict": "SEAT-FAILED", "grade": null, "label": false}]
- Commands:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/prm_route.py --rows in.json --out routed.json
  # extract doc["routes"] -> reroute.json, and add "label": false -> to_score.json, then:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/prm_route.py --rows reroute.json
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/prm_score.py --rows to_score.json
- Expected: Emitted SEAT-FAILED row carries "grade": null (consistent with confidence: null and with the shared-rows schema required by both prm_route and prm_score), so re-routing or scoring with label succeeds rc=0.
- Actual:
  - routed.json row 0: {"schema": "rocqwash-prm-route/1", "row": 0, "id": "c1", "verdict": "SEAT-FAILED", "grade": "none", "confidence": null, "route": "full-audit", "basis": "seat failed before a judge outcome existed: human reads"}
  - Re-routing reroute.json: rc=9, stderr: ROUTE-RED: row 0: grade 'none' stamped on SEAT-FAILED row (provenance corruption)
  - Scoring to_score.json: rc=9, stderr: SCORE-RED: row 0: grade not in G1|G2|G3: 'none'
```

### C19 [HIGH] `prm_score`: Lone surrogates in `route` collapse to duplicate `"?"` keys on stdout (dropping `false_green=1` channel) and truncate `--out` to 0 bytes on crash
- **Severity**: `high` (corrupts `per_route` channel accounting on stdout at `rc=0` so downstream `json.loads` loses a `false_green=1` channel, and crashes `--out` with `UnicodeEncodeError` `rc=1` after truncating any pre-existing `--out` file to 0 bytes)
- **Seats**: `v6` (D2)
- **Suspected root face/function**: `tools/prm_score.py` -- `build_score` (`tools/prm_score.py:170-177, 247-254`), `run` (`tools/prm_score.py:279-283`), `main` (`tools/prm_score.py:557`)
- **Summary**: `build_score` does not reject lone UTF-16 surrogates in `route`. On stdout, `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` silently converts both `\ud800` and `\ud801` to `"?"`, emitting duplicate `"?"` keys in `per_route` where standard JSON parsers keep only the last key. With `--out`, `open(..., "w", encoding="utf-8")` truncates any existing file before `f.write(line)` raises `UnicodeEncodeError`.
- **Reproduction recipe (verbatim)**:

```text
[From v6 — DEFECT 2]
INPUT: printf '[{"verdict": "MATCH", "grade": "G1", "label": true, "route": "\\ud800"}]' > surrogate_rows.json
CMD(a): bash cpu_guard.sh -Reg /tmp/cpu_guard.reg.v6 -- python3 -I /tmp/prm_verify16_sandbox/v6/prm_score.py --rows surrogate_rows.json
EXPECTED(a): rc0 with true channel tag byte-identical (docstring line 28 'printed to stdout and written byte-identical to --out'; MCP schema mcp_server.py:5306 'byte-identical to stdout'), or named red rc9.
ACTUAL(a): rc=0, stdout per_route channel is '"?"' — the lone surrogate U+D800 silently replaced by '?' (stdout utf-8 errors=replace from main() line 557); the emitted calibration data no longer names its channel.
CMD(b): same + --out score_surr.out
EXPECTED(b): documented rc 0/9/2.
ACTUAL(b): rc=1 traceback 'File ".../prm_score.py", line 282, in run\n    f.write(line)\nUnicodeEncodeError: 'utf-8' codec can't encode character '\ud800' in position 950: surrogates not allowed'. WORSE: if score_surr.out pre-exists, it is truncated to 0 bytes before the crash (extra run: existing_size=0, rc=1, stdout_len=0 — validated rows + no stdout + destroyed out = total data loss; violates docstring line 50 'no out is written ... never a partial score').
AMPLIFICATION (extra_v6.py run 3, rc=0): rows '[{"verdict": "MATCH", "grade": "G1", "label": false, "route": "\\ud800"}, {"verdict": "MATCH", "grade": "G1", "label": true, "route": "\\ud801"}]' -> stdout contains '"per_route": {"?": {... "false_green": 1, ...}, "?": {... "false_green": 0, ...}}' — TWO channels both rendered '?'; every json.loads consumer (jq, python, prm_ledger ingestion) silently keeps only the LAST duplicate key, so the false_green=1 channel vanishes: parsed per_route={"?": {false_green 0}} while summary.false_green=1.
```

### C20 [HIGH] `prm_score`: `per_route` silently drops untagged rows in mixed batches, hiding `false_green=1`
- **Severity**: `high` (in mixed tagged/untagged batches, untagged rows carrying `false_green=1` disappear from `per_route`, breaking `sum(per_route[*].rows) == counts.rows` and `sum(per_route[*].false_green) == summary.false_green`)
- **Seats**: `v16` (D3) *(also noted in `v6` notes)*
- **Suspected root face/function**: `tools/prm_score.py` -- `build_score` (`tools/prm_score.py:247-254`) *(note: coordinate any change with `tools/prm_route.py:1091-1094` selftest C2, which currently asserts `list(per_route) == ["mcp", "seat"]` on a mixed 5-row fixture)*
- **Summary**: `if r["route"] is not None:` skips all untagged rows whenever any other row carries a `route` tag, so channel-level consumers miss failures on untagged rows.
- **Reproduction recipe (verbatim)**:

```text
[From v16 — Defect 3]
- Input (verbatim) — file mixed.json:
  [{"verdict":"MATCH","grade":"G1","label":true,"route":"seat"},{"verdict":"MATCH","grade":"G1","label":false}]
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/prm_score.py --rows mixed.json
- Expected: per_route accounts for all 2 rows (e.g. via an "untagged"/"none" channel bucket, or rejecting partial channel tagging as rc=9), so sum(per_route[*].rows) == counts.rows (2) and sum(per_route[*].false_green) == summary.false_green (1).
- Actual: rc=0, counts reports rows=2, false_green=1, agreement=0.5, summary.zero_tolerance_ok=false, while per_route reports ONLY:
  {"seat": {"rows": 1, "decided": 1, "agree": 1, "match": 1, "mismatch": 0, "insufficient": 0, "seat_failed": 0, "false_green": 0, "false_cut": 0, "agreement": 1.0, "refusal_rate": 0.0}}
  — the untagged row carrying false_green=1 vanishes completely from per_route. (The same drop affects 3 of 5 rows in prm_route.py:1044-1055's shared-rows fixture rows_c.)
```

### C21 [HIGH] Cross-face (`prm_pack`, `prm_route`, `prm_score`): In-place `--spec X --out X` / `--rows X --out X` silently destroys input artifact (`rc=0`)
- **Severity**: `high` (silently overwrites the caller's spec or shared calibration rows file with the output document at `rc=0`, causing subsequent stages or reruns to fail)
- **Seats**: `v6` (D4), `v11` (D5, D6, D7)
- **Suspected root face/function**: `tools/prm_pack.py` -- `run` (`tools/prm_pack.py:355-368`); `tools/prm_route.py` -- `run_rows` (`tools/prm_route.py:551-573`); `tools/prm_score.py` -- `run` (`tools/prm_score.py:265-284`)
- **Summary**: None of the three `--out`-bearing faces checks `os.path.samefile` / resolved path equality between its input file (`--spec` or `--rows`) and `--out`, so pointing `--out` at the input path destroys the input at `rc=0`.
- **Reproduction recipe (verbatim)**:

```text
[From v11 — D5 (prm_pack)]
INPUT: GREEN written to spec_inplace.json (417 bytes).
CMD: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I $F/prm_pack.py --spec spec_inplace.json --out spec_inplace.json.
EXPECTED: same-path write refused (rc2) or the spec left intact; a green rc must not consume the loop's input artifact.
ACTUAL: rc=0 and the spec file is overwritten with the pack (417->548 bytes); rerunning --spec spec_inplace.json then reds 'PACK-RED: unknown spec top-level key(s): claimed_facets, claimed_outcome, rubric_ver, schema'.

[From v11 — D6 (prm_route)]
INPUT: rows.json = [{"id":"s1","verdict":"MATCH","grade":"G1","confidence":"HIGH"}] (71 bytes).
CMD: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I $F/prm_route.py --rows rows.json --out rows.json.
EXPECTED: rows intact after rc0 (or same-path refused rc2).
ACTUAL: rc=0, rows file replaced by the route batch doc (71->406 bytes); the shared-rows artifact the score face also reads is destroyed with a green exit.

[From v6 — DEFECT 4 & v11 — D7 (prm_score)]
INPUT: printf '[{"verdict": "MATCH", "grade": "G1", "label": true}]' > anchor.json
CMD: bash cpu_guard.sh -Reg /tmp/cpu_guard.reg.v6 -- python3 -I /tmp/prm_verify16_sandbox/v6/prm_score.py --rows anchor.json --out anchor.json
EXPECTED: caller's input rows preserved (or same-path refused rc2).
ACTUAL: rc=0, and anchor.json now holds the score JSON ('{"schema": "rocqwash-prm-score/1", ...') — the ground-truth rows bytes are destroyed with no warning, no backup, rc0; feeding the destroyed file onward: prm_route --rows on it reds rc9 'rows unreadable: top level must be a json array'.
```

### C22 [HIGH] `prm_ledger`: Missing trailing-newline guard in `append_record` corrupts valid ledger (`rc=0 appended=1`)
- **Severity**: `high` (unconditional sequential bug: appending to a valid non-newline-terminated ledger returns `rc=0 appended=1` while fusing two JSON objects onto line 1, breaking all subsequent `--read`/`--state`/`--stats`/`--append` with `rc=9`)
- **Seats**: `v7` (D1), `v9` (D6)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `append_record` (`tools/prm_ledger.py:328-329`), `read_ledger` (`tools/prm_ledger.py:252-273`)
- **Summary**: `read_ledger` accepts a JSONL file whose final line omits a trailing `\n` (`rc=0` across `--read`/`--state`/`--stats`), yet `append_record` opens the file in `"a"` mode and writes `canon(entry) + "\n"` without checking whether an existing non-empty file ends in `\n` or `\r`.
- **Reproduction recipe (verbatim)**:

```text
[From v7 — DEFECT 1]
Input (verbatim):
- r0.json: {"round":"R0","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.7},"verdict":"pending","actor":"seat-0","batch":"wave-1"}
- r1.json: {"round":"R1","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.85},"verdict":"admitted","actor":"seat-a","batch":"wave-1"}
- ledger.jsonl seeded by appending r0.json then stripping only its trailing '\n' byte.
Command:
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- bash -c '
set -u
D=/tmp/prm_verify16_sandbox/v7/repro_verify/d1
mkdir -p "$D"
cat > "$D/r0.json" <<'\''JSON'\''
{"round":"R0","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.7},"verdict":"pending","actor":"seat-0","batch":"wave-1"}
JSON
cat > "$D/r1.json" <<'\''JSON'\''
{"round":"R1","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.85},"verdict":"admitted","actor":"seat-a","batch":"wave-1"}
JSON
python3 -I /tmp/prm_verify16_sandbox/v7/prm_ledger.py --append "$D/r0.json" --ledger "$D/ledger.jsonl" >/dev/null
python3 -I -c "p='\''$D/ledger.jsonl'\''; b=open(p,'\''rb'\'').read(); open(p,'\''wb'\'').write(b[:-1])"
echo "BEFORE_READ_RC=$(python3 -I /tmp/prm_verify16_sandbox/v7/prm_ledger.py --read --ledger "$D/ledger.jsonl" >/dev/null 2>&1; echo $?)"
echo "BEFORE_STATE=$(python3 -I /tmp/prm_verify16_sandbox/v7/prm_ledger.py --state --domain repair --ledger "$D/ledger.jsonl" 2>&1)"
python3 -I /tmp/prm_verify16_sandbox/v7/prm_ledger.py --append "$D/r1.json" --ledger "$D/ledger.jsonl"
echo "APPEND_R1_RC=$?"
python3 -I /tmp/prm_verify16_sandbox/v7/prm_ledger.py --read --ledger "$D/ledger.jsonl"
echo "AFTER_READ_RC=$?"
python3 -I /tmp/prm_verify16_sandbox/v7/prm_ledger.py --state --domain repair --ledger "$D/ledger.jsonl"
echo "AFTER_STATE_RC=$?"
python3 -I /tmp/prm_verify16_sandbox/v7/prm_ledger.py --stats --ledger "$D/ledger.jsonl"
echo "AFTER_STATS_RC=$?"
'
Expected: Either --append ensures a separating '\n' before appending canon(entry) + "\n" (so AFTER_READ_RC=0, 2 valid rows, AFTER_STATE_RC=0, AFTER_STATS_RC=0), OR read_ledger rejects a non-newline-terminated ledger consistently before writing (rc=9, zero bytes written).
Actual:
BEFORE_READ_RC=0
BEFORE_STATE={"admission_state":"pending","domain":"repair","last_round":"R0"}
appended id=PRM-repair-R1-2f131adf ledger=/tmp/prm_verify16_sandbox/v7/repro_verify/d1/ledger.jsonl
[PRM-LEDGER] domain=repair round=R1 verdict=admitted actor=seat-a appended=1 ledger=/tmp/prm_verify16_sandbox/v7/repro_verify/d1/ledger.jsonl
APPEND_R1_RC=0
AFTER_READ_RC=9
AFTER_STATE_RC=9
AFTER_STATS_RC=9
STDERR (x3): prm_ledger: ledger line 1 is not valid JSON (Extra data: line 1 column 345 (char 344)): /tmp/prm_verify16_sandbox/v7/repro_verify/d1/ledger.jsonl

[From v9 — DEFECT 6 (minimal 64-byte form)]
d6_nonl.jsonl (exact 64 bytes, no trailing newline): {"domain":"alpha","id":"NL-1","round":"R1","verdict":"admitted"}
d6_rec.json: {"round":"R2","rubric_ver":"R-PRM-1.2","domain":"alpha","pilot_n":1,"metrics":{"a":1.0},"verdict":"pending","actor":"seat-v9","batch":"b1"}
--stats before -> RC=0 (rows=1); --append -> RC=0 appended=1; --stats after -> RC=9 (Extra data: line 1 column 65 (char 64)).
```

### C23 [HIGH] `prm_ledger`: Unlocked TOCTOU read-check-append race corrupts idempotence, `--stats`, domain `admission_state`, timestamps, and partial-tail handling
- **Severity**: `high` (under interleaved writes: bypasses seen-set dedup to write duplicate id/fingerprint rows permanently inflating `--stats`; allows a stale retry to regress domain `admission_state`; inverts `ts` vs recording order; and glues a valid row onto an interleaved truncated tail while reporting `rc=0 appended=1`. Note contract context: `tools/prm_ledger.py:24` documents one-process-at-a-time discipline, but no lock enforces it and readers never reject duplicate ids/fingerprints.)
- **Seats**: `v7` (D2, D3, D4)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `append_record` (`tools/prm_ledger.py:281-336`, lines `288-331`), `state_face` (`tools/prm_ledger.py:371`), `stats_face` (`tools/prm_ledger.py:407-436`)
- **Summary**: `append_record` holds no file lock (`fcntl.flock`) across `read_ledger` (`:288`), seen-set check (`:303-308`), `utcnow()` (`:313`), and `open(..., "a")` (`:328`). Once duplicate rows land, neither `state_face` nor `stats_face` detects them.
- **Reproduction recipe (verbatim)**:

```text
[From v7 — DEFECT 2 (Duplicate id & fingerprint bypass + stats inflation)]
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I - <<'PY'
import importlib.util, io, json, os, subprocess, sys
D = "/tmp/prm_verify16_sandbox/v7/repro_verify/d2"
os.makedirs(D, exist_ok=True)
LP = "/tmp/prm_verify16_sandbox/v7/prm_ledger.py"
L = os.path.join(D, "ledger.jsonl")
rec = {"round":"R1","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.85},"verdict":"admitted","actor":"seat-alpha","batch":"wave-1"}
rp = os.path.join(D, "rec.json")
open(rp, "w", encoding="utf-8").write(json.dumps(rec))
spec = importlib.util.spec_from_file_location("prm_ledger", LP)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
orig = mod.read_ledger; done = [False]
def hook(p):
    snap = orig(p)
    if not done[0] and p == L:
        done[0] = True
        b = subprocess.run([sys.executable, "-I", LP, "--append", rp, "--ledger", L], capture_output=True, text=True)
        print("B_RC=%d B_OUT=%r" % (b.returncode, b.stdout.strip()))
    return snap
mod.read_ledger = hook
ao = io.StringIO()
rc_a = mod.append_record(L, rec, mod.Streams(ao, io.StringIO()))
mod.read_ledger = orig
print("A_RC=%d A_OUT=%r" % (rc_a, ao.getvalue().strip()))
rows = orig(L)
print("ROWS=%d UNIQUE_IDS=%d UNIQUE_FPS=%d" % (len(rows), len({r["id"] for r in rows}), len({r["fingerprint"] for r in rows})))
s = subprocess.run([sys.executable, "-I", LP, "--stats", "--ledger", L], capture_output=True, text=True)
print("STATS_RC=%d STATS_OUT=%s" % (s.returncode, s.stdout.strip()))
PY
Actual: ROWS=2 UNIQUE_IDS=1 UNIQUE_FPS=1; STATS_RC=0 STATS_OUT={"domains":{"repair":{"admission_state":"admitted","first_row":1,"last_round":"R1","last_row":2,"rounds":2,"tallies":{"admitted":2,"not-admitted":0,"pending":0}}},"rows":2,"total_domains":1}

[From v7 — DEFECT 3 (Stale retry regresses admission_state + utcnow inversion)]
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I - <<'PY'
import datetime, importlib.util, io, json, os, subprocess, sys
D = "/tmp/prm_verify16_sandbox/v7/repro_verify/d3"
os.makedirs(D, exist_ok=True)
LP = "/tmp/prm_verify16_sandbox/v7/prm_ledger.py"
spec = importlib.util.spec_from_file_location("prm_ledger", LP)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
r1 = {"round":"R1","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.85},"verdict":"admitted","actor":"seat-a","batch":"wave-1"}
r2 = {"round":"R2","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.40},"verdict":"not-admitted","actor":"seat-b","batch":"wave-1"}
p1, p2 = os.path.join(D, "r1.json"), os.path.join(D, "r2.json")
open(p1, "w", encoding="utf-8").write(json.dumps(r1))
open(p2, "w", encoding="utf-8").write(json.dumps(r2))

LA = os.path.join(D, "stale_retry.jsonl")
orig = mod.read_ledger; done = [False]
def hook_retry(p):
    snap = orig(p)
    if not done[0] and p == LA:
        done[0] = True
        subprocess.run([sys.executable, "-I", LP, "--append", p1, "--ledger", LA], check=True, capture_output=True)
        subprocess.run([sys.executable, "-I", LP, "--append", p2, "--ledger", LA], check=True, capture_output=True)
    return snap
mod.read_ledger = hook_retry
mod.append_record(LA, r1, mod.Streams(io.StringIO(), io.StringIO()))
mod.read_ledger = orig
rows_a = orig(LA)
print("PART_A_ROWS=%r" % [(r["id"], r["round"], r["verdict"]) for r in rows_a])
st_a = subprocess.run([sys.executable, "-I", LP, "--state", "--domain", "repair", "--ledger", LA], capture_output=True, text=True)
sp_a = subprocess.run([sys.executable, "-I", LP, "--stats", "--ledger", LA], capture_output=True, text=True)
print("PART_A_STATE=%s" % st_a.stdout.strip())
print("PART_A_STATS=%s" % sp_a.stdout.strip())

LB = os.path.join(D, "ts_invert.jsonl")
orig_now = mod.utcnow; done2 = [False]
def hook_now():
    t = datetime.datetime(2026, 12, 14, 10, 0, 0, tzinfo=datetime.timezone.utc)
    if not done2[0]:
        done2[0] = True
        subprocess.run([sys.executable, "-I", LP, "--append", p2, "--ledger", LB], check=True, capture_output=True)
    return t
mod.utcnow = hook_now
mod.append_record(LB, r1, mod.Streams(io.StringIO(), io.StringIO()))
mod.utcnow = orig_now
rows_b = orig(LB)
print("PART_B_ROWS=%r" % [(r["round"], r["verdict"], r["ts"]) for r in rows_b])
print("PART_B_TS_MONOTONIC=%s" % (rows_b[0]["ts"] <= rows_b[1]["ts"]))
st_b = subprocess.run([sys.executable, "-I", LP, "--state", "--domain", "repair", "--ledger", LB], capture_output=True, text=True)
print("PART_B_STATE=%s" % st_b.stdout.strip())
PY
Actual:
PART_A_ROWS=[('PRM-repair-R1-2f131adf', 'R1', 'admitted'), ('PRM-repair-R2-b831aeab', 'R2', 'not-admitted'), ('PRM-repair-R1-2f131adf', 'R1', 'admitted')]
PART_A_STATE={"admission_state":"admitted","domain":"repair","last_round":"R1"}
PART_A_STATS={"domains":{"repair":{"admission_state":"admitted","first_row":1,"last_round":"R1","last_row":3,"rounds":3,"tallies":{"admitted":2,"not-admitted":1,"pending":0}}},"rows":3,"total_domains":1}
PART_B_ROWS=[('R2', 'not-admitted', '2026-12-14T12:12:25Z'), ('R1', 'admitted', '2026-12-14T10:00:00Z')]
PART_B_TS_MONOTONIC=False
PART_B_STATE={"admission_state":"admitted","domain":"repair","last_round":"R1"}

[From v7 — DEFECT 4 (Interleaved partial-write tail fusion)]
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I - <<'PY'
import importlib.util, io, json, os, subprocess, sys
D = "/tmp/prm_verify16_sandbox/v7/repro_verify/d4"
os.makedirs(D, exist_ok=True)
LP = "/tmp/prm_verify16_sandbox/v7/prm_ledger.py"
L = os.path.join(D, "ledger.jsonl")
spec = importlib.util.spec_from_file_location("prm_ledger", LP)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
r0 = {"round":"R0","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.70},"verdict":"pending","actor":"seat-0","batch":"wave-1"}
r1 = {"round":"R1","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":12,"metrics":{"agreement":0.85},"verdict":"admitted","actor":"seat-a","batch":"wave-1"}
mod.append_record(L, r0, mod.Streams(io.StringIO(), io.StringIO()))
orig = mod.read_ledger; done = [False]
def hook(p):
    snap = orig(p)
    if not done[0] and p == L:
        done[0] = True
        open(L, "a", encoding="utf-8").write('{"schema":"rocqwash-prm-ledger/1","id":"CRASHED-B","round":')
    return snap
mod.read_ledger = hook
ao = io.StringIO()
rc_a = mod.append_record(L, r1, mod.Streams(ao, io.StringIO()))
mod.read_ledger = orig
print("A_RC=%d A_OUT=%r" % (rc_a, ao.getvalue().strip()))
rd = subprocess.run([sys.executable, "-I", LP, "--read", "--ledger", L], capture_output=True, text=True)
print("AFTER_READ_RC=%d AFTER_READ_ERR=%r" % (rd.returncode, rd.stderr.strip()))
PY
Actual:
A_RC=0 A_OUT='appended id=PRM-repair-R1-2f131adf ledger=/tmp/prm_verify16_sandbox/v7/repro_verify/d4/ledger.jsonl\n[PRM-LEDGER] domain=repair round=R1 verdict=admitted actor=seat-a appended=1 ledger=/tmp/prm_verify16_sandbox/v7/repro_verify/d4/ledger.jsonl'
AFTER_READ_RC=9 AFTER_READ_ERR="prm_ledger: ledger line 2 is not valid JSON (Expecting ',' delimiter: line 1 column 406 (char 405)): /tmp/prm_verify16_sandbox/v7/repro_verify/d4/ledger.jsonl"
```

### C24 [HIGH] `prm_ledger`: `round_id()` truncates SHA-256 to 32 bits (`fp[:8]`) and checks `id` before `fingerprint`, silently dropping distinct colliding records (`rc=0`)
- **Severity**: `high` (distinct carrier with changed verdict silently dropped as `duplicate-skip axis=id` at `rc=0`, leaving `--state` permanently stale; ~1.2% birthday collision rate at 10,000 rows per `(domain, round)` and adversarially forceable)
- **Seats**: `v8` (D1)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `round_id` (`tools/prm_ledger.py:241-250`), `append_record` (`tools/prm_ledger.py:301-308`)
- **Summary**: `round_id()` encodes only `fp[:8]` (32 bits of 256) into `PRM-<domain>-<round>-<fp[:8]>`, and `append_record` skips on `eid in seen_ids` (`:303`) without comparing the full 256-bit `fingerprint`.
- **Reproduction recipe (verbatim)**:

```text
[From v8 — DEFECT 1]
Exact inputs (verbatim):
/tmp/prm_verify16_sandbox/v8/data/collide_a.json:
{"round": "R1", "rubric_ver": "RUB-1", "domain": "collide", "pilot_n": 1, "metrics": {"a": 0.1}, "verdict": "pending", "actor": "hunt-103346", "batch": "b"}
/tmp/prm_verify16_sandbox/v8/data/collide_b.json:
{"round": "R1", "rubric_ver": "RUB-1", "domain": "collide", "pilot_n": 1, "metrics": {"a": 0.1}, "verdict": "admitted", "actor": "hunt-147981", "batch": "b"}
(Full fingerprints differ — A: 13699f1aca923806f09ad6ebe44590f10ee6cc0278d3b88b947d68537e6e2708, B: 13699f1a50f1bce0efe0e3d1897c04c5f5a29e31ebef05c71885ec6443d030ab — but share the first 8 hex chars.)

Exact commands:
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -Direct -- python3 -I /tmp/prm_verify16_sandbox/v8/faces/prm_ledger.py --append /tmp/prm_verify16_sandbox/v8/data/collide_a.json --ledger /tmp/prm_verify16_sandbox/v8/data/collide_ledger.jsonl
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -Direct -- python3 -I /tmp/prm_verify16_sandbox/v8/faces/prm_ledger.py --append /tmp/prm_verify16_sandbox/v8/data/collide_b.json --ledger /tmp/prm_verify16_sandbox/v8/data/collide_ledger.jsonl
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -Direct -- python3 -I /tmp/prm_verify16_sandbox/v8/faces/prm_ledger.py --state --domain collide --ledger /tmp/prm_verify16_sandbox/v8/data/collide_ledger.jsonl

Expected: B (changed carrier) lands as its own append-only row; final ledger holds 2 rows; state reports admission_state=admitted.
Actual: append A -> "appended id=PRM-collide-R1-13699f1a", rc=0; append B -> "duplicate-skip id=PRM-collide-R1-13699f1a axis=id", rc=0, ledger still 1 row (only actor=hunt-103346 verdict=pending present); state -> {"admission_state":"pending","domain":"collide","last_round":"R1"} rc=0 — the submitted "admitted" verdict is invisible to every face with a green exit.
```

### C25 [HIGH] `prm_ledger`: Cross-face corruption-law divergence (`--append`/`--read`/`--state` exit `rc=0` on ledgers `--stats` rejects `rc=9`)
- **Severity**: `high` (`--append` keeps writing `rc=0` onto a `CorruptLedger` containing invalid verdicts that `--stats` aborts on, cascading corruption downstream; `--state` accepts blank `"   "` domains and earlier invalid verdicts while `--stats` rejects `rc=9`, breaking the cross-face `--state == --stats` pin)
- **Seats**: `v9` (D4), `v11` (D9), `v16` (D4, corruption/blank-domain parts)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `read_ledger` (`tools/prm_ledger.py:252-273`), `append_record` (`tools/prm_ledger.py:288-298`), `read_face` (`tools/prm_ledger.py:344-347`), `state_face` (`tools/prm_ledger.py:366-383`), `stats_face` (`tools/prm_ledger.py:407-419`)
- **Summary**: `read_ledger` checks only JSON-object syntax, never verdict vocabulary or domain non-blankness. Consequently `append_record` appends onto ledgers whose verdicts are outside `admitted|not-admitted|pending`, and `state_face` validates only the last matching row's verdict and never calls `.strip()` on `domain`, whereas `stats_face` raises `CorruptLedger` (`rc=9`) on any counted row with an invalid verdict or blank domain. *(Note: `tools/prm_ledger.py:905-906` selftest W6 explicitly pins `--stats` checking every counted row, not just the last row.)*
- **Reproduction recipe (verbatim)**:

```text
[From v11 — D9 (append proceeds rc=0 on CorruptLedger)]
RECIPE (work2/cascade.jsonl):
(1) write rec_a.json = {"round":"R1","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":2,"metrics":{"agreement":0.5},"verdict":"admitted","actor":"a1","batch":"b"}; CMD: python3 -I $F/prm_ledger.py --append rec_a.json --ledger L -> rc0 'appended id=PRM-repair-R1-...'.
(2) append this verbatim line to L (valid JSON, out-of-vocabulary verdict): {"id": "poison", "domain": "repair", "round": "RX", "verdict": "MATCH"}.
(3) CMD: --state --domain repair --ledger L -> rc9 'ledger entry 2 carries verdict 'MATCH' outside admitted|not-admitted|pending'; --stats --ledger L -> same rc9.
(4) write rec_b.json = {"round":"R2","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":2,"metrics":{"agreement":0.6},"verdict":"pending","actor":"a2","batch":"b2"}; CMD: --append rec_b.json --ledger L.
EXPECTED: rc9 with nothing appended - append_record's own docstring (prm_ledger.py:283-287): 'The whole ledger is parsed before any write, so a damaged line exits 9 with nothing appended (fail loud, never a partial append)'.
ACTUAL: rc=0 'appended id=PRM-repair-R2-be4eeef3' - the ledger grows to 3 rows while every reader face rejects it.

[From v9 — DEFECT 4 (blank domain "   " divergence)]
Input file /tmp/prm_verify16_sandbox/v9/repro/d4_ws.jsonl:
{"domain":"   ","id":"WS-1","round":"R1","verdict":"admitted"}
Commands:
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --stats --ledger /tmp/prm_verify16_sandbox/v9/repro/d4_ws.jsonl -> RC=9, stderr: prm_ledger: ledger entry 1 carries domain '   ' outside the record shape
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --stats --domain "   " --ledger /tmp/prm_verify16_sandbox/v9/repro/d4_ws.jsonl -> RC=9
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --state --domain "   " --ledger /tmp/prm_verify16_sandbox/v9/repro/d4_ws.jsonl -> RC=0, stdout: {"admission_state":"admitted","domain":"   ","last_round":"R1"}

[From v16 — Defect 4 (early corrupt row across all four subcommands)]
corrupt_early.jsonl:
{"id":"R1","domain":"repair","round":"R1","verdict":"BOGUS"}
{"id":"R2","domain":"repair","round":"R2","verdict":"admitted"}
rec.json: {"round":"R3","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":1,"metrics":{"agreement":1.0},"verdict":"admitted","actor":"seat-1","batch":"b1"}
Actual on domain repair: --read exits rc=0 (prints both rows including "BOGUS"), --state exits rc=0 (admitted/R2), --append exits rc=0 (appends R3), while --stats --domain repair exits rc=9 (entry 1 carries verdict 'BOGUS').
```

### C26 [HIGH] `prm_ledger`: CLI sentinel collision (`--domain ""`, `--append ""`) drops filters/mutual-exclusion; `--append --domain D` silently ignored (`rc=0`)
- **Severity**: `high` (explicit `--domain ""` silently returns the full unfiltered ledger instead of zero-match `rc=9` or `rc=2`; `--stats --append ""` bypasses mutual-exclusion at `rc=0`; `--append --domain probe` silently ignores `--domain` and writes under the record's domain at `rc=0`)
- **Seats**: `v9` (D5), `v16` (D4, `--append --domain` part)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `build_parser` (`tools/prm_ledger.py:986, 999`), `main` (`tools/prm_ledger.py:1016-1026`), `read_face` (`tools/prm_ledger.py:345`), `stats_face` (`tools/prm_ledger.py:408, 437`)
- **Summary**: `--append` and `--domain` use `default=""` instead of `default=None`, and dispatch/filtering tests truthiness (`bool(args.append)`, `if not domain`, `if domain`). Additionally, `main()` never rejects `--domain` when `--append` is active.
- **Reproduction recipe (verbatim)**:

```text
[From v9 — DEFECT 5]
Inputs:
- /tmp/prm_verify16_sandbox/v9/repro/d5_mix.jsonl:
  {"domain":"alpha","id":"1","round":"R1","verdict":"admitted"}
  {"domain":"beta","id":"2","round":"R1","verdict":"pending"}
- /tmp/prm_verify16_sandbox/v9/repro/d5_empty.jsonl: 0-byte empty file.
Commands:
1. python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --stats --domain "" --ledger /tmp/prm_verify16_sandbox/v9/repro/d5_mix.jsonl
2. python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --stats --domain "" --ledger /tmp/prm_verify16_sandbox/v9/repro/d5_empty.jsonl
3. python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --read --domain "" --ledger /tmp/prm_verify16_sandbox/v9/repro/d5_mix.jsonl
4. python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --stats --append "" --ledger /tmp/prm_verify16_sandbox/v9/repro/d5_mix.jsonl
Expected: (1)-(2) zero-match rc=9 or invalid empty --domain rc=2; (3) 0/2 matched or rc=2; (4) rc=2 conflicting action flags.
Actual:
- (1) RC=0, stdout returns full 2-domain aggregate (alpha + beta), stderr: stats: 2/2 rows counted over 2 domain(s)
- (2) RC=0, stdout: {"domains":{},"rows":0,"total_domains":0}
- (3) RC=0, stdout prints both alpha and beta rows, stderr: read: 2/2 entries matched
- (4) RC=0, executes --stats and prints full 2-domain aggregate, silently ignoring --append "".

[From v16 — Defect 4 (--append --domain part)]
bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/prm_ledger.py --append rec.json --domain probe --ledger append_dom.jsonl
Expected: rc=2 usage error.
Actual: exits rc=0 and appends under domain=repair (subsequent --read --domain probe returns 0 rows), silently ignoring --domain.
```

### C27 [HIGH] `prm_ledger`: Non-finite `NaN`/`Infinity` in ledger rows accepted by `read_ledger` and emitted verbatim as invalid RFC-8259 JSON (`rc=0`)
- **Severity**: `high` (`--stats`, `--state`, and `--read` exit `rc=0` emitting non-RFC-8259 JSON `NaN`/`Infinity`, contradicting "NaN is not data")
- **Seats**: `v9` (D7)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `canon` (`tools/prm_ledger.py:137-140`), `read_ledger` (`tools/prm_ledger.py:263`), `state_face` (`tools/prm_ledger.py:380`), `stats_face` (`tools/prm_ledger.py:426, 433`)
- **Summary**: `read_ledger` calls `json.loads(line)` without rejecting `NaN`/`Infinity` (`parse_constant`), `canon()` omits `allow_nan=False`, and `state_face`/`stats_face` copy `entry.get("round")` unvalidated.
- **Reproduction recipe (verbatim)**:

```text
[From v9 — DEFECT 7]
Input (verbatim file /tmp/prm_verify16_sandbox/v9/repro/d7_nan.jsonl):
{"domain":"dnan","id":"3","round":NaN,"verdict":"admitted"}
{"domain":"dinf","id":"4","round":Infinity,"verdict":"not-admitted"}
Commands:
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --stats --ledger /tmp/prm_verify16_sandbox/v9/repro/d7_nan.jsonl
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --state --domain dnan --ledger /tmp/prm_verify16_sandbox/v9/repro/d7_nan.jsonl
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --read --ledger /tmp/prm_verify16_sandbox/v9/repro/d7_nan.jsonl
Expected: CorruptLedger exit code 9 rejecting non-RFC-8259 NaN/Infinity tokens (never emit unparseable JSON NaN/Infinity with rc=0).
Actual:
- --stats: RC=0, stdout: {"domains":{"dinf":{"admission_state":"not-admitted","first_row":2,"last_round":Infinity,"last_row":2,"rounds":1,"tallies":{"admitted":0,"not-admitted":1,"pending":0}},"dnan":{"admission_state":"admitted","first_row":1,"last_round":NaN,"last_row":1,"rounds":1,"tallies":{"admitted":1,"not-admitted":0,"pending":0}}},"rows":2,"total_domains":2}
- --state: RC=0, stdout: {"admission_state":"admitted","domain":"dnan","last_round":NaN}
- --read: RC=0, stdout emits "round":NaN and "round":Infinity.
```

### C28 [HIGH] `prm_ledger`: `--append` accepts arbitrary strings inside `metrics` (`rc=0`), violating strict schema
- **Severity**: `high` (persists unvalidated arbitrary strings such as `"not-a-number"` into the append-only calibration ledger at `rc=0`, contradicting `metrics a JSON object with finite numbers only`)
- **Seats**: `v16` (D8)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `_check_finite` (`tools/prm_ledger.py:153-164`), `validate_record` (`tools/prm_ledger.py:196-199`)
- **Summary**: `_check_finite` checks only non-finite `float` values and recurses into `dict`/`list`, silently passing arbitrary `str` leaves (note `bool` and `None` are needed for `prm_score.summary` fields `zero_tolerance_ok` and null denominators, whereas arbitrary strings are not).
- **Reproduction recipe (verbatim)**:

```text
[From v16 — Defect 8]
- Input (verbatim) — file rec_str.json:
  {"round":"R1","rubric_ver":"R-PRM-1.2","domain":"repair","pilot_n":1,"metrics":{"agreement":"not-a-number"},"verdict":"pending","actor":"seat-1","batch":"b2"}
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/prm_ledger.py --append rec_str.json --ledger led.jsonl
- Expected: rc=9 (InputError) with nothing appended.
- Actual: rc=0, stdout: appended id=PRM-repair-R1-4ed2e773 ledger=.../led.jsonl, persisting "agreement":"not-a-number" into the ledger.
```

### C29 [HIGH] `verify_prm_install`: Empty, malformed-entry, or uppercase `.JSON` manifest silently disables MD5 checks and returns `VERIFIED` (`rc=0`)
- **Severity**: `high` (false `VERIFIED` `rc=0` when an explicit manifest was supplied and parsed to `{}` -- including uppercase `MANIFEST.JSON` containing all-zero mismatched MD5s or mangled digest lengths)
- **Seats**: `v11` (D15), `v15` (D1)
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `_parse_manifest` (`tools/verify_prm_install.py:73, 88-90`), `verify` (`tools/verify_prm_install.py:107-120`)
- **Summary**: Line 120 gates hash comparison on `if manifest_table:` instead of `if manifest_used:`. Line 73 checks case-sensitive `path.endswith(".json")`, so `MANIFEST.JSON` falls through to the text parser, produces `{}`, and skips every MD5 comparison while still reporting `"manifest": "<path>"` and `"verdict": "VERIFIED"`.
- **Reproduction recipe (verbatim)**:

```text
[From v15 — DEFECT 1]
- Input (verbatim):
  Four stub faces in $D (prm_pack.py, prm_route.py, prm_score.py, prm_ledger.py):
    import sys
    sys.exit(0 if '--selftest' in sys.argv else 2)
  $D/MANIFEST.txt: empty 0-byte file.
  (Also $D2/MANIFEST.JSON with all-wrong MD5s: {"documents":[{"md5":"00000000000000000000000000000000","rel_path":"prm_pack.py"},{"md5":"00000000000000000000000000000000","rel_path":"prm_route.py"},{"md5":"00000000000000000000000000000000","rel_path":"prm_score.py"},{"md5":"00000000000000000000000000000000","rel_path":"prm_ledger.py"}]})
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v15/verify_prm_install.py --faces-dir /tmp/prm_verify16_sandbox/v15/_repro/d1 --manifest /tmp/prm_verify16_sandbox/v15/_repro/d1/MANIFEST.txt
  (and for .JSON: python3 -I /tmp/prm_verify16_sandbox/v15/verify_prm_install.py --faces-dir /tmp/prm_verify16_sandbox/v15/_kits/battery/p28b_upper_json_bad --manifest /tmp/prm_verify16_sandbox/v15/_kits/battery/p28b_upper_json_bad/MANIFEST.JSON)
- Expected: rc=1, verdict=DRIFT, all 4 faces manifest: "absent" (for empty manifest) or manifest: "MISMATCH" (for wrong MD5s in MANIFEST.JSON), with VERIFY-RED: lines on stderr.
- Actual: rc=0, stdout JSON "verdict": "VERIFIED", "manifest": "/tmp/prm_verify16_sandbox/v15/_repro/d1/MANIFEST.txt", "problems": [], no "manifest" field on any face. Same false VERIFIED rc=0 for MANIFEST.JSON with all-zero wrong MD5s, comment-only MANIFEST.txt (P06), {}, [], {"documents": []} (P07_*), and {"documents": {"a": 1}} (R6).

[From v11 — D15 (short-digest bypass on real four faces)]
INPUT: MANIFEST_lazy.txt containing exactly one line: zz  faces/prm_pack.py
CMD: python3 -I $F/verify_prm_install.py --faces-dir <kit> --manifest MANIFEST_lazy.txt.
ACTUAL: rc=0, verdict VERIFIED, problems=[], missing=[] (control with 32-char wrong digest '000...  faces/prm_pack.py' correctly DRIFTs rc=1).
```

### C30 [HIGH] `verify_prm_install`: Parent-directory manifest auto-detection fails on trailing slash or `.` (tampered faces pass `VERIFIED` `rc=0`)
- **Severity**: `high` (false `VERIFIED` `rc=0` on tampered real PRM faces in standard release layout whenever `--faces-dir` ends with `/` or is `.`)
- **Seats**: `v15` (D2)
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `_find_manifest` (`tools/verify_prm_install.py:54-61`)
- **Summary**: `_find_manifest` checks `(faces_dir, os.path.dirname(faces_dir))` without `os.path.abspath(faces_dir)`. `os.path.dirname("/.../release/tools/")` returns `"/.../release/tools"` (same dir) and `os.path.dirname(".")` returns `""`, so `<release>/MANIFEST.txt` is never discovered.
- **Reproduction recipe (verbatim)**:

```text
[From v15 — DEFECT 2]
- Input (verbatim):
  Release layout /tmp/prm_verify16_sandbox/v15/_kits/real_battery/release_tree/ with MANIFEST.txt containing the real MD5s of all 4 PRM faces (355d607fa2102f0ebaea71df20d93980  release/tools/prm_pack.py, etc.), and release_tree/tools/prm_pack.py tampered by appending \n# tampered comment\n (so its --selftest still exits 0, MD5 changes to 04e3d8c1e27238dd7fbcdb4ff824ddcf).
- Command:
  Control (no trailing slash): python3 -I .../verify_prm_install.py --faces-dir .../release_tree/tools -> rc=1, verdict=DRIFT, manifest=.../release_tree/MANIFEST.txt, problems=['manifest md5 mismatch: prm_pack.py manifest=355d607fa2102f0ebaea71df20d93980 actual=04e3d8c1e27238dd7fbcdb4ff824ddcf'].
  Bug 1 (trailing slash): python3 -I .../verify_prm_install.py --faces-dir .../release_tree/tools/
  Bug 2 (relative dot): (cd .../release_tree/tools && python3 -I .../verify_prm_install.py --faces-dir .)
- Expected: Both trailing-slash and . resolve parent .../release_tree/MANIFEST.txt, detect tampered prm_pack.py, return rc=1 verdict="DRIFT".
- Actual: Both return rc=0, "verdict": "VERIFIED", "manifest": "none", "problems": [] — silently missing tampering of a real PRM face.
```

### C31 [HIGH] `verify_prm_install`: Explicit `--manifest ""` silently bypasses auto-detection and manifest verification (`VERIFIED` `rc=0`)
- **Severity**: `high` (false `VERIFIED` `rc=0` bypassing both an auto-detectable mismatched manifest and error reporting)
- **Seats**: `v15` (D7)
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `main` (`tools/verify_prm_install.py:260-263`), `verify` (`tools/verify_prm_install.py:107-111`)
- **Summary**: `main()` checks `if manifest is None:` so `--manifest ""` skips `_find_manifest()`; then `verify()` tests `if manifest_path and os.path.isfile(manifest_path): ... elif manifest_path:`, where `""` is falsy, silently disabling verification.
- **Reproduction recipe (verbatim)**:

```text
[From v15 — DEFECT 7]
- Input (verbatim):
  Four stub faces in $D + $D/MANIFEST.txt containing all-zero mismatched MD5s for all 4 faces (also verified on real tampered prm_pack.py in release_tree/tools with parent MANIFEST.txt, case R2d).
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- bash -c 'python3 -I /tmp/prm_verify16_sandbox/v15/verify_prm_install.py --faces-dir /tmp/prm_verify16_sandbox/v15/_repro_bare/d7 --manifest ""'
- Expected: rc=1 (DRIFT, manifest not found: ) or rc=2 (usage error) — never silent verification bypass when an explicit --manifest flag is given.
- Actual: rc=0, stdout JSON "verdict": "VERIFIED", "manifest": "none", "problems": [] (bypassing both the mismatched MANIFEST.txt in $D and the error path).
```

### C32 [HIGH] `verify_prm_install`: Suffix fallback `k.endswith(name)` allows decoy basenames to verify absent faces (`VERIFIED` `rc=0`)
- **Severity**: `high` (decoy entries such as `fake_prm_pack.py` or `not_prm_pack.py` satisfy missing real face entries as `VERIFIED` `rc=0`, or trigger spurious `MISMATCH` instead of `absent`)
- **Seats**: `v15` (D3), `v16` (D7)
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `verify` (`tools/verify_prm_install.py:120-126`)
- **Summary**: `_parse_manifest` already strips directory prefixes and indexes `manifest_table` by `os.path.basename(rp)`. `verify()` then falls back to `next((v for k, v in manifest_table.items() if k.endswith(name)), None)` on basename keys with no boundary check.
- **Reproduction recipe (verbatim)**:

```text
[From v16 — Defect 7]
- Input (verbatim):
  - Directory kit/ with four valid stub faces (import sys\nsys.exit(0 if '--selftest' in sys.argv else 2)\n, md5 <stub_md5>).
  - MANIFEST.txt containing ZERO actual face basenames:
    <stub_md5>  decoy/not_prm_pack.py
    <stub_md5>  decoy/not_prm_route.py
    <stub_md5>  decoy/not_prm_score.py
    <stub_md5>  decoy/not_prm_ledger.py
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v16/verify_prm_install.py --faces-dir kit --manifest MANIFEST.txt
- Expected: rc=1, verdict: "DRIFT", problems listing "manifest has no entry for face: ..." for all four faces (manifest: "absent").
- Actual: rc=0, verdict: "VERIFIED", problems: [], and faces[*].manifest == "match" for all four faces.

[From v15 — DEFECT 3]
MANIFEST.txt:
  ad89cacfe927fd45a4aaa67e6d666fd0  tools/fake_prm_pack.py
  ad89cacfe927fd45a4aaa67e6d666fd0  tools/prm_route.py
  ad89cacfe927fd45a4aaa67e6d666fd0  tools/prm_score.py
  ad89cacfe927fd45a4aaa67e6d666fd0  tools/prm_ledger.py
Actual: rc=0, verdict="VERIFIED", faces["prm_pack.py"]["manifest"] == "match", problems=[]. (In P13b, backup_prm_pack.py with a different MD5 caused prm_pack.py to report MISMATCH instead of absent.)
```

### C33 [HIGH] `verify_prm_install`: `MANIFEST.json` `"rel_path": null` or `""` shadows valid `abs_path`/`path` (false `DRIFT` or false `VERIFIED` `rc=0`)
- **Severity**: `high` (valid JSON manifest with `"rel_path": null` + valid `abs_path` falsely reports `DRIFT`/`absent`; `"rel_path": ""` + all-wrong MD5 drops all entries and triggers `C29`, returning false `VERIFIED` `rc=0`; `"md5": null` stringifies to `"None"`)
- **Seats**: `v15` (D8)
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `_parse_manifest` (`tools/verify_prm_install.py:81-85`)
- **Summary**: `rec.get("rel_path", rec.get("abs_path", rec.get("path", "")))` returns `None` or `""` whenever `"rel_path"` exists as a key, never falling back to `abs_path`/`path`. `str(rec.get("md5", ""))` converts `None` into the truthy string `"None"`.
- **Reproduction recipe (verbatim)**:

```text
[From v15 — DEFECT 8]
- Input (verbatim):
  Four stub faces (md5 ad89cacfe927fd45a4aaa67e6d666fd0) in $D, plus:
  (a) $D/MANIFEST.json: {"documents":[{"md5":"ad89cacfe927fd45a4aaa67e6d666fd0","rel_path":null,"abs_path":"/opt/prm_pack.py"},{"md5":"ad89cacfe927fd45a4aaa67e6d666fd0","rel_path":null,"abs_path":"/opt/prm_route.py"},{"md5":"ad89cacfe927fd45a4aaa67e6d666fd0","rel_path":null,"abs_path":"/opt/prm_score.py"},{"md5":"ad89cacfe927fd45a4aaa67e6d666fd0","rel_path":null,"abs_path":"/opt/prm_ledger.py"}]}
  (b) $D/MANIFEST_empty_rp.json: same schema with "rel_path": "" and WRONG "md5": "00000000000000000000000000000000".
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- bash -c 'python3 -I /tmp/prm_verify16_sandbox/v15/verify_prm_install.py --faces-dir /tmp/prm_verify16_sandbox/v15/_repro_bare/d8 --manifest /tmp/prm_verify16_sandbox/v15/_repro_bare/d8/MANIFEST.json' (and --manifest .../MANIFEST_empty_rp.json).
- Expected: (a) Fallback to abs_path -> VERIFIED rc=0, match x4; (b) Fallback to abs_path -> DRIFT rc=1, MISMATCH x4.
- Actual: (a) rc=1, verdict="DRIFT", all 4 faces manifest="absent" (base became "None"); (b) rc=0, verdict="VERIFIED", problems=[] (all entries dropped -> empty manifest_table -> triggers Defect 1 despite all-wrong MD5s!). Also in P12 ("md5": null), manifest=None is stored and reported as manifest=None actual=....
```

### C34 [HIGH] `mcp_server` + PRM CLIs: Schema-documented `selftest (takes no other flag)` contract unenforced (silently ignores operational input at `rc=0`)
- **Severity**: `high` (passing `{selftest: true, rows: "..."}` returns `isError=false` / `rc=0` running selftest while silently discarding the caller's batch, so callers can believe their data was processed)
- **Seats**: `v14` (D6) *(also noted on CLI in `v6` notes and `v9` notes)*
- **Suspected root face/function**: `tools/mcp_server.py` -- `_validate_arguments` (`tools/mcp_server.py:5774-5817`) and `TOOL_SPECS` (`tools/mcp_server.py:5197, 5252, 5307, 5358`); `tools/prm_pack.py:774`; `tools/prm_route.py:1352`; `tools/prm_score.py:564`; `tools/prm_ledger.py:1016-1019`
- **Summary**: All four PRM MCP schemas state `selftest` `(takes no other flag)`, yet `_validate_arguments` never enforces exclusivity, and `prm_pack`/`prm_route`/`prm_score` CLIs immediately execute `_selftest()` ignoring all other flags (`prm_ledger` checks other flags at `:1017-1019` but omits `args.ledger` and checks truthiness so `--append ""` / `--domain ""` bypass).
- **Reproduction recipe (verbatim)**:

```text
[From v14 — D6]
Input: printf '[{"verdict":"MATCH","grade":"G1","label":true}]' > /tmp/v14_repro_score_rows.json
Command MCP (using stdio JSON-RPC client P0 against tools/mcp_server.py --stdio with ROCQWASH_HOME=/tmp/prm_verify16):
  r = call(2, "prm_score", {"selftest": True, "rows": "/tmp/v14_repro_score_rows.json"}); t = r["result"]["content"][0]["text"]; print(r["result"]["isError"], t.splitlines()[-1])
Expected (per the schema text): refusal of the combination (-32602).
Actual MCP: False 'prm_score selftest: PASS' — rc 0, the selftest ran, the rows file was silently ignored (a caller can believe their batch was scored).
CLI behaves identically: python3 -I /tmp/prm_verify16/tools/prm_score.py --selftest --rows /tmp/v14_repro_score_rows.json -> rc 0, ends 'prm_score selftest: PASS'.
```

### C35 [HIGH] `mcp_server` (`skill_query`): Source resolution is CWD-dependent when `cwd != ROCQWASH_HOME`, failing `query` and degrading `list`
- **Severity**: `high` (under the documented `ROCQWASH_HOME`-only server launch config, `op="list"` silently degrades all 13 skills to `md5_match=None` and `op="query"` fails with `MANIFEST-MISSING`, breaking live deployment and CLI parity)
- **Seats**: `v13` (D1)
- **Suspected root face/function**: `tools/mcp_server.py` -- `_skq_source_path` (`tools/mcp_server.py:930-934`), `_skq_read_source` (`tools/mcp_server.py:941-946`), `_skq_source_md5_only` (`tools/mcp_server.py:966-975`) *(contrast CLI cwd-independent resolution in `tools/skill_query.py:145-158`)*
- **Summary**: `_skq_source_path` returns the repo-relative manifest `file` field verbatim, and `os.path.isfile(path)` resolves it against the server's process CWD instead of retrying against `ROCQWASH_HOME` / repo root. `tests/t_mcp_face.py:838` launches the server with `cwd=REPO`, masking the bug.
- **Reproduction recipe (verbatim)**:

```text
[From v13 — DEFECT 1]
REPRO (in-process against the real tree module, read-only run): python3 -I with os.environ['ROCQWASH_HOME']='/tmp/prm_verify16', os.chdir('/tmp/v13_away_cwd'), importlib-load /tmp/prm_verify16/tools/mcp_server.py, call _handle_tools_call(2, {'name':'skill_query','arguments':{'op':'query','q':'coq-toy-replacement::s04','skill_id':'coq-toy-replacement'}}).
EXPECTED: success result, mode 'section-fetch' with the verbatim body (what the CLI serves at the same env+cwd).
ACTUAL: isError=true, text='skill_query: MANIFEST-MISSING {"skill_id": "coq-toy-replacement", "source": "docs/skill-sources/coq-toy-replacement/SKILL.md"}'. Same call at os.chdir('/tmp/prm_verify16'): serves section-fetch (body head '## 第三步：落刀').
Roster side: op list at the away cwd answers found=13, top-level gaps=0, but ALL 13 md5_match=None (every row degraded to 'source file not found on disk').
CLI parity at the identical env+cwd: cd /tmp/v13_away_cwd; ROCQWASH_HOME=/tmp/prm_verify16 python3 -I /tmp/prm_verify16/tools/skill_query.py query --skill coq-toy-replacement --q coq-toy-replacement::s04 -> rc 0 section-fetch (probe B4 PASS). Wire form over stdio: tools/call with op query answers isError MANIFEST-MISSING (probe C2 PASS).
```

### C36 [HIGH] `skill_query` (MCP + CLI): Negative `lines` bypasses the `<= 8` preview-line cap via Python negative slicing (`rc=0`)
- **Severity**: `high` (silently violates the max-8 preview-lines-per-hit contract at `rc=0`, returning 9-11 lines per hit for `--lines -1`, empty bodies for `--lines -1000000`, or spurious `CAP-EXCEEDED` on family-wide queries)
- **Seats**: `v13` (D2)
- **Suspected root face/function**: `tools/mcp_server.py` -- `_skq_fetch_hit` (`tools/mcp_server.py:1114`), `_skq_run_query` (`tools/mcp_server.py:1132`); `tools/skill_query.py` -- `fetch_hit_result` (`tools/skill_query.py:373`), `run_query` (`tools/skill_query.py:391`)
- **Summary**: Both faces guard only `lines > MAX_LINES_PER_HIT` (`8`) and omit a lower-bound check (`lines < 1`), allowing `body[:lines_cap]` to apply Python negative-slice semantics. The MCP schema declares `lines` as bare `integer` with no `minimum`.
- **Reproduction recipe (verbatim)**:

```text
[From v13 — DEFECT 2]
REPRO: cd /tmp/prm_verify16 && python3 -I tools/skill_query.py query --skill rocqwash-net-ops --q "git ls-remote failing" --lines -1
EXPECTED: at most 8 preview lines per hit, or a typed fault.
ACTUAL: rc 0, 2 hits with bodies of 11 and 9 lines (returned_lines [25,35] and [37,45]), body_lines_total 20 — cap silently violated; cross-check --lines 1 gives bodies [1,1].
Other manifestations (same root): q='编译' family-wide with lines=-1 -> spurious CAP-EXCEEDED with body_lines_total 69 (CLI rc 6; server 108 for a different query) because per-hit bodies inflate to span-1 lines; lines=-1000000 -> rc 0 with hits present, all bodies empty, not_found null.
```

---

## 4. Defect Clusters (Medium Severity: `C37`..`C50`)

### C37 [MEDIUM] `prm_pack`: Type-confused nested spec containers crash with uncaught tracebacks and abort `--spec-dir` batches mid-flight
- **Severity**: `medium` (violates D1.4 typed fail-loud / no-traceback law and breaks `--spec-dir` batch isolation by stranding all subsequent valid specs with zero summary lines)
- **Seats**: `v1` (D3), `v2` (D1, D3), `v11` (D1)
- **Suspected root face/function**: `tools/prm_pack.py` -- `_resolve_or_red` (`tools/prm_pack.py:192, 199`), `build_pack` (`tools/prm_pack.py:279-280, 292-293, 308`), `run_dir` (`tools/prm_pack.py:415`)
- **Summary**: `build_pack` assumes `evidence` and `evidence_md5` are lists of dicts, `resolve` and `emit_paths` are dicts, `logical` is hashable, and `resolve` values are path strings. Wrong container/element types raise uncaught `AttributeError`/`TypeError`, which `run_dir` does not catch, aborting the entire batch.
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 3]
Recipes (each: mkbase; write spec; python3 -I $PACK --spec <spec>):
3a d3a: "evidence_md5":[[{"file":"probe","md5":"68b3..."}]] -> rc=1 stderr 'Traceback ... line 280, in build_pack / logical = pin.get("file") / AttributeError: 'list' object has no attribute 'get''. Expected: single-line PACK-RED rc1.
3b d3b: "evidence_md5":{"file":"probe","md5":"68b3..."} -> AttributeError: 'str' object has no attribute 'get' (line 280).
3c d3c: "evidence_md5":[{"file":{"nested":"probe"},"md5":"68b3..."}] -> TypeError: unhashable type: 'dict' (line 192).
3d d3d: "resolve":{"probe":{"deep":"<dir>/probe.v"}} -> TypeError: stat: path should be string, bytes, os.PathLike or integer, not dict (line 199).
3e d3e: "resolve":["<dir>/probe.v"] -> AttributeError: 'list' object has no attribute 'get' (line 192). Also: evidence:123/true -> TypeError 'int'/'bool' object is not iterable; evidence:'abc'/[null]/[123] -> AttributeError; emit_paths list/str/int -> AttributeError (line 308).
3f d3f (batch amplification): dir with a_badpin.json (evidence_md5 as dict, same as 3b) + b_green.json (valid). Command: python3 -I $PACK --spec-dir <dir>. Expected per prm_pack.py:59-60: red pack fails alone, others continue. Actual: rc=1 raw Traceback (line 415 -> 280 AttributeError), stdout EMPTY, and b_green.pack.json NOT created (exists: NO) — one malformed spec kills the whole batch.

[From v2 — DEFECT 1 & 3 / v11 — D1]
Batch cascade (v11): batch dir with a_green.json=GREEN, b_crash.json=GREEN with "evidence":[123], c_green.json=GREEN; python3 -I $F/prm_pack.py --spec-dir <batch> -> a_green packed, then traceback at prm_pack.py:293 AttributeError: 'int' object has no attribute 'get', rc=1; c_green never attempted (no _packs/c_green.pack.json, no summary line for c).
```

### C38 [MEDIUM] `prm_pack`: `"volume_line": null` shadows valid `"line": 1` causing false quote miss (`rc=1`), and diagnostics print `"anchor None"`
- **Severity**: `medium` (fail-loud false quote miss `rc=1` on a valid quote when `"volume_line": null` accompanies `"line": 1`, plus misleading `"anchor None"` diagnostic on quote misses using the documented `"line"` key)
- **Seats**: `v10` (D5)
- **Suspected root face/function**: `tools/prm_pack.py` -- `build_pack` (`tools/prm_pack.py:300-305`)
- **Summary**: Line 300 calls `ev.get("volume_line", ev.get("line", 0))`, so an explicit `"volume_line": null` returns `None` instead of falling back to `"line"`, failing `re.match(r"^L?(\d+)", str(None))`. Line 304 prints `ev.get("volume_line")` instead of the resolved anchor, always printing `anchor None` when `"line"` is used.
- **Reproduction recipe (verbatim)**:

```text
[From v10 — D5]
- Verbatim inputs:
  src.txt: "secret line 1\n" (md5=199b03639aa21c970f9c73957f82c12f)
  d4a_spec.json: {"action": {"k": 1}, "evidence": [{"file": "s", "line": 1, "text": "nope"}], "evidence_md5": [{"file": "s", "md5": "199b03639aa21c970f9c73957f82c12f"}], "resolve": {"s": "/tmp/prm_verify16_sandbox/v10/work/repro/src.txt"}}
  d4b_spec.json: {"action": {"k": 1}, "evidence": [{"file": "s", "volume_line": null, "line": 1, "text": "secret"}], "evidence_md5": [{"file": "s", "md5": "199b03639aa21c970f9c73957f82c12f"}], "resolve": {"s": "/tmp/prm_verify16_sandbox/v10/work/repro/src.txt"}}
- Exact commands:
  (a) bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v10/prm_pack.py --spec /tmp/prm_verify16_sandbox/v10/work/repro/d4a_spec.json --out /tmp/prm_verify16_sandbox/v10/work/repro/d4a_pack.json
  (b) bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v10/prm_pack.py --spec /tmp/prm_verify16_sandbox/v10/work/repro/d4b_spec.json --out /tmp/prm_verify16_sandbox/v10/work/repro/d4b_pack.json
- Expected: (a) rc=1 naming "anchor 1"; (b) rc=0 verifying "secret" at line 1 (falling back to "line" when "volume_line" is null).
- Actual: (a) rc=1 stderr="PACK-RED: evidence 0 quote miss at s anchor None: nope\nno pack written (fail loud)"; (b) rc=1 stderr="PACK-RED: evidence 0 quote miss at s anchor None: secret\nno pack written (fail loud)".
```

### C39 [MEDIUM] Cross-face (`prm_pack`, `prm_route`, `prm_score`, `prm_ledger`): Unguarded output-path / `_packs` filesystem `OSError` crashes `rc=1` (and `prm_route --rows` emits full stdout before failing)
- **Severity**: `medium` (uncaught `OSError` tracebacks at `rc=1` outside every face's documented exit-code contract; amplified in `prm_route --rows` where stdout already delivers the entire batch + summary BEFORE `--out` fails causing consumer split-brain, and in `prm_pack --spec-dir` where `_packs` file/dir collision aborts the batch with zero summary lines)
- **Seats**: `v1` (D4d), `v2` (D8, D9), `v4` (D4), `v5` (D2), `v6` (D1), `v11` (D8), `v12` (D3), `v13` (D4), `v14` (D7) *(also noted in `v3` notes, `v9` notes)*
- **Suspected root face/function**: `tools/prm_pack.py` -- `_write_json` (`tools/prm_pack.py:346-348`), `run_dir` (`tools/prm_pack.py:396, 427`); `tools/prm_route.py` -- `_emit` (`tools/prm_route.py:331-336`), `run_rows` (`tools/prm_route.py:567-573`); `tools/prm_score.py` -- `run` (`tools/prm_score.py:280-283`); `tools/prm_ledger.py` -- `append_record` (`tools/prm_ledger.py:328-329`)
- **Summary**: None of the four faces catches `OSError` on output writes (`FileNotFoundError`, `IsADirectoryError`, `PermissionError`, `NotADirectoryError`, `FileExistsError`, `EILSEQ`), and `prm_route.run_rows` prints routes + summary (`:567-569`) before opening `out_path` (`:571`), reversing its own single-form write-before-print order (`_emit` `:333-336`).
- **Reproduction recipe (verbatim)**:

```text
[From v4 — DEFECT 4 / v5 — DEFECT 2 / v12 — DEFECT 3 / v13 — DEFECT 4 (prm_route batch split-brain)]
Input file d4a.json: [{"id": "c1", "verdict": "MISMATCH", "grade": "G1"}]
Command: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows d4a.json --arbitrate --out /tmp/prm_verify16_sandbox/v4/probe/repro_verify/missing_dir_xyz/out.json
Expected: exit code in {0,9,2} (docstring lines 128-130) with clean error before any stdout emission.
Actual: rc=1 with raw Python traceback 'FileNotFoundError: [Errno 2] No such file or directory' at prm_route.py:571, AND stdout already contains the full route line plus the arbitrated summary line ('governing_row': 0, 'governing_id': 'c1'). (Single-form --verdict MATCH --grade G1 --out <missing_dir>/x.json also crashes rc=1 FileNotFoundError at prm_route.py:334, stdout empty; surfaced verbatim via MCP as isError=True "exit code: 1\n[stderr] Traceback ...", v14 D7.)

[From v6 — DEFECT 1 (prm_score)]
INPUT: printf '[{"verdict": "MATCH", "grade": "G1", "label": true}]' > good.json
CMD: bash cpu_guard.sh -Reg /tmp/cpu_guard.reg.v6 -- python3 -I /tmp/prm_verify16_sandbox/v6/prm_score.py --rows good.json --out nosuchdir/score.json
ACTUAL: rc=1, no stdout, raw traceback FileNotFoundError at prm_score.py:281. Same rc=1 crash for --out adir (IsADirectoryError), --out readonly_out.json chmod 000 (PermissionError), --out good.json/sub.json (NotADirectoryError).

[From v1 — D4d / v2 — DEFECT 8 & 9 (prm_pack)]
- Nonexistent --out parent: bash cpu_guard.sh -- python3 -I /tmp/prm_verify16/tools/prm_pack.py --spec SPEC --out /tmp/prm_v2_repro/no_such_dir/p.json -> rc=1 FileNotFoundError traceback at prm_pack.py:347.
- Illegal-byte --out (v1 d4dfix): python3 -I $PACK --spec spec.json --out $'o_\xff\xfe.json' -> rc=1 OSError [Errno 92] Illegal byte sequence at prm_pack.py:347.
- Batch _packs collision (v2 D8): (a) DIR/_packs pre-exists as a FILE -> FileExistsError traceback at prm_pack.py:396; (b) mkdir -p DIR/_packs/r8.pack.json; write BASE_SPEC to DIR/r8.json; python3 -I prm_pack.py --spec-dir DIR -> rc=1 IsADirectoryError traceback at prm_pack.py:427->347, stdout ZERO summary lines.

[From v11 — D8(d) (prm_ledger)]
python3 -I $F/prm_ledger.py --append <valid record> --ledger <dir> -> rc=1 traceback 'IsADirectoryError' at prm_ledger.py:328 (control: --read/--stats on the same directory path are clean rc=9 'ledger not found').
```

### C40 [MEDIUM] Cross-face (`prm_pack`, `prm_route`, `prm_score`, `prm_ledger`): Deeply nested JSON triggers uncaught `RecursionError` (`rc=1`)
- **Severity**: `medium` (uncaught `RecursionError` traceback at `rc=1` across all four JSON-reading faces instead of documented `rc=9`, and aborts `prm_pack --spec-dir` batches mid-flight)
- **Seats**: `v1` (D6), `v9` (D3), `v11` (D10, D11, D12, D13)
- **Suspected root face/function**: `tools/prm_pack.py` -- `run` (`:357-358`), `run_dir` (`:402-403`); `tools/prm_route.py` -- `run_rows` (`:551-556`); `tools/prm_score.py` -- `run` (`:266-271`); `tools/prm_ledger.py` -- `load_record` (`:207-212`), `read_ledger` (`:262-267`)
- **Summary**: Every `json.load`/`json.loads` guard catches only `(OSError, ValueError)` or `ValueError`; `RecursionError` inherits from `RuntimeError`, bypassing all six handlers.
- **Reproduction recipe (verbatim)**:

```text
[From v1 — DEFECT 6 (prm_pack single + batch)]
Recipe d6a: python3 -I -c "open('d6/deep.json','w').write('{\"a\":'*2000 + '1' + '}'*2000)"
python3 -I $PACK --spec d6/deep.json -> rc=1 Traceback 'line 357, in run / spec = json.load(...) ... RecursionError: maximum recursion depth exceeded while decoding a JSON object'. Expected: rc9 'spec unreadable' or named rc1 red.
Recipe d6b (batch): same deep file as a_deep.json plus valid b_green.json; --spec-dir -> rc=1 Traceback at line 402, b_green.pack.json NOT created — batch aborted.

[From v11 — D11 & D12 (prm_route & prm_score)]
INPUT: rows file = '['*3000 + ']'*3000.
CMD route: python3 -I $F/prm_route.py --rows deep_rows.json -> rc=1 RecursionError traceback (prm_route.py:551-556). Expected: rc9 'rows unreadable'.
CMD score: python3 -I $F/prm_score.py --rows deep_rows.json -> rc=1 RecursionError traceback (prm_score.py:265-271). Expected: rc9 'rows unreadable'.

[From v9 — DEFECT 3 & v11 — D13 (prm_ledger read_ledger + load_record)]
Ledger read_ledger (v9 D3):
python3 -I -c 'open("/tmp/prm_verify16_sandbox/v9/repro/d3_deep.jsonl","w").write("{\"domain\":\"alpha\",\"round\":\"R1\",\"verdict\":\"admitted\",\"metrics\":" + "{\"a\":"*2000 + "1" + "}"*2000 + "}\n")'
python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --stats --ledger /tmp/prm_verify16_sandbox/v9/repro/d3_deep.jsonl -> RC=1, uncaught RecursionError traceback at prm_ledger.py:263 (same on --read and --state). Expected: CorruptLedger rc=9.
Record load_record (v11 D13):
INPUT: '{"round":"R1","rubric_ver":"v","domain":"d","pilot_n":1,"metrics":' + '{"a":'*3000 + '1' + '}'*3000 + ',"verdict":"admitted","actor":"a","batch":"b"}'
python3 -I $F/prm_ledger.py --append deep_rec.json --ledger new.jsonl -> rc=1 RecursionError traceback at prm_ledger.py:209. Expected: rc=9 named ('round record unreadable or not JSON').
```

### C41 [MEDIUM] `prm_route`: Selftest C0 missing-sibling `prm_score.py` guard is dead code, crashing with `AttributeError`
- **Severity**: `medium` (standalone `prm_route.py --selftest` crashes with an uncaught `AttributeError` mid-run and skips all subsequent selftest groups instead of tripping its designed `C0` check)
- **Seats**: `v3` (D1), `v5` (D1), `v6` (D6)
- **Suspected root face/function**: `tools/prm_route.py` -- `_selftest` (`tools/prm_route.py:1033-1042, 1079`)
- **Summary**: `score_mod = importlib.util.module_from_spec(spec_c)` (`:1038`) binds a non-`None` empty module object BEFORE `spec_c.loader.exec_module(score_mod)` (`:1039`) raises `FileNotFoundError`/`OSError`. `except OSError: pass` (`:1040-1041`) leaves `score_mod` truthy, so `check("C0 score face importable", score_mod is not None, ...)` passes falsely and line 1079 `score_mod.build_score(rows_c)` crashes.
- **Reproduction recipe (verbatim)**:

```text
[From v3 — DEFEKT 1 / v5 — DEFECT 1 / v6 — DEFECT 6]
(1) mkdir /tmp/prm_verify16_sandbox/v3/c0_repro
(2) cp /tmp/prm_verify16/tools/prm_route.py /tmp/prm_verify16_sandbox/v3/c0_repro/   [NO prm_score.py sibling]
(3) bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v3/c0_repro/prm_route.py --selftest
Expected: 'SELFTEST RED: C0 score face importable' + 'prm_route selftest: RED' rc=1 graceful (or C1-C6 skipped honestly while remaining groups still run).
Actual: rc=1, stdout ends with 'File ".../c0_repro/prm_route.py", line 1079, in _selftest / payload_c = score_mod.build_score(rows_c) / AttributeError: module '\''prm_score'\'' has no attribute '\''build_score'\''', zero occurrences of 'C0 score face importable', zero of the 'prm_route selftest:' summary; every selftest group after C1 silently skipped.
```

### C42 [MEDIUM] `prm_ledger`: `read_ledger` leaks uncaught `PermissionError` and `UnicodeDecodeError` (`rc=1`) instead of `rc=9`
- **Severity**: `medium` (exits `rc=1` -- reserved for selftest red -- with raw tracebacks across `--stats`, `--read`, and `--state` instead of documented `rc=9`)
- **Seats**: `v9` (D1, D2)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `read_ledger` (`tools/prm_ledger.py:254-267`)
- **Summary**: `open(path, "r", encoding="utf-8")` (`:257`) and `for lineno, raw in enumerate(handle, 1):` (`:258`) sit outside any `try/except`, unlike `load_record` (`:207-212`). Unreadable files (`chmod 000`) raise uncaught `PermissionError`, and invalid UTF-8 bytes raise uncaught `UnicodeDecodeError`.
- **Reproduction recipe (verbatim)**:

```text
[From v9 — DEFECT 1 (chmod 000 PermissionError)]
Input (/tmp/prm_verify16_sandbox/v9/repro/d1_perm000.jsonl, mode 000):
{"domain":"alpha","id":"P-1","round":"R1","verdict":"admitted"}
Commands:
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --stats --ledger /tmp/prm_verify16_sandbox/v9/repro/d1_perm000.jsonl
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --read --ledger /tmp/prm_verify16_sandbox/v9/repro/d1_perm000.jsonl
- python3 -I /tmp/prm_verify16_sandbox/v9/prm_ledger.py --state --domain alpha --ledger /tmp/prm_verify16_sandbox/v9/repro/d1_perm000.jsonl
Expected: Exit code 9 with a clean 'prm_ledger: ...' error on stderr and no traceback.
Actual: All three exit RC=1, stdout empty, uncaught PermissionError traceback at prm_ledger.py:257.

[From v9 — DEFECT 2 (non-UTF-8 bytes UnicodeDecodeError)]
Input (/tmp/prm_verify16_sandbox/v9/repro/d2_bad_utf8.jsonl via printf '{"domain":"alpha","id":"U-1","round":"R1","verdict":"admitted"}\n\377\376\200\n'):
Commands: same three (--stats, --read, --state) on d2_bad_utf8.jsonl.
Expected: CorruptLedger exit code 9 with 'prm_ledger: ...' on stderr and no traceback.
Actual: All three exit RC=1, stdout empty, uncaught UnicodeDecodeError traceback at prm_ledger.py:258: "'utf-8' codec can't decode byte 0xff in position 64: invalid start byte".
```

### C43 [MEDIUM] `prm_ledger`: O(N^2) cumulative sequential `--append` time due to full-ledger rescan on every write
- **Severity**: `medium` (large-account performance degradation on valid input: per-append cost scales linearly with depth, projecting ~24 min to build 10,000 rows sequentially; query faces remain linear at ~0.43-0.75s at 10k rows)
- **Seats**: `v8` (D2)
- **Suspected root face/function**: `tools/prm_ledger.py` -- `append_record` (`tools/prm_ledger.py:288-297`), `read_ledger` (`tools/prm_ledger.py:252-273`)
- **Summary**: `append_record` calls `read_ledger(ledger_path)` to JSON-parse every historical row and rebuild `seen_ids`/`seen_fps` on every append with no incremental index or batch append option.
- **Reproduction recipe (verbatim)**:

```text
[From v8 — DEFECT 2]
Exact commands (run under bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh --):
python3 -I /tmp/prm_verify16_sandbox/v8/probe_scripts/bench_seq_append.py 10000 m   (appends 10000 distinct records, one main() call each, into data/seq_ledgerm.jsonl)
python3 -I /tmp/prm_verify16_sandbox/v8/probe_scripts/bench_cli.py                  (CLI battery on a pre-built 10000-row fixture)

Measured (FRONT/MID/BACK guard tiers mixed; wall):
- 300 sequential appends: 3.520s total; first 100: 0.685s (6.9ms/append at depth ~50, ~14ms/append at depth ~250)
- depth 5776->6000: 224 appends / 111.9s = 0.50s per append
- depth 6000->7000: 1000 appends / 487.6s; depth 7000->8000: 1000 appends / 288.1s
- CLI --append of one fresh record against a 10000-row ledger: 0.633s median of 3 (interpreter startup baseline alone: 0.338s; ~0.29s is tool-side rescan at depth 10000)

Expected for an append-only single-line port: per-append cost ~independent of ledger depth.
Actual: per-append cost grows linearly with depth (quadratic fit b≈2.9e-5 s/row^2); building 10000 rows one call at a time projects to ~1450s (~24 min) of CPU aggregate. (Note from v8: sequential run reached ~8800/10000 at submission; depth-10000 CLI per-append 0.633s is a completed measurement.)
```

### C44 [MEDIUM] `verify_prm_install`: Malformed, non-UTF-8, or wrong-shape `MANIFEST.json` crashes with uncaught traceback and 0-byte stdout
- **Severity**: `medium` (emits no JSON verdict and no `VERIFY-RED:` line, crashing with raw `JSONDecodeError`, `TypeError`, or `UnicodeDecodeError`)
- **Seats**: `v6` (D5), `v11` (D14), `v15` (D4)
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `_parse_manifest` (`tools/verify_prm_install.py:73-86`), `verify` (`tools/verify_prm_install.py:109`)
- **Summary**: `_parse_manifest` calls `_json.load(open(path, encoding="utf-8"))` unguarded (`:76`) and iterates `records` (`:78`) without checking that `records` is a list/iterable.
- **Reproduction recipe (verbatim)**:

```text
[From v15 — DEFECT 4 / v6 — DEFECT 5 / v11 — D14]
- Input (verbatim):
  Four stub faces in $D plus $D/MANIFEST.json containing any of:
  (a) {not valid json
  (b) {"documents": null}
  (c) null or 42 or {"documents": 42}
  (d) raw bytes \xff\xfe\x00invalid
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v15/verify_prm_install.py --faces-dir /tmp/prm_verify16_sandbox/v15/_kits/battery/p08_malformed_json_bad_json --manifest /tmp/prm_verify16_sandbox/v15/_kits/battery/p08_malformed_json_bad_json/MANIFEST.json
- Expected: Clean rc=1 with one JSON verdict (DRIFT or FAIL) on stdout and VERIFY-RED: problem line on stderr, per module docstring.
- Actual: rc=1, 0 bytes on stdout (no JSON verdict), raw Python traceback on stderr:
  (a) json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
  (b) TypeError: 'NoneType' object is not iterable at verify_prm_install.py:78
  (c) TypeError: 'NoneType'/'int' object is not iterable at verify_prm_install.py:78
  (d) UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte
```

### C45 [MEDIUM] `verify_prm_install`: Unreadable face or manifest (`chmod 000`) crashes with uncaught `PermissionError` and skips remaining faces
- **Severity**: `medium` (0 bytes stdout, no JSON verdict, aborts immediately without verifying the other three faces)
- **Seats**: `v15` (D5)
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `_md5_file` (`tools/verify_prm_install.py:48`), `_parse_manifest` (`tools/verify_prm_install.py:76, 87`)
- **Summary**: `os.path.isfile` returns `True` for `chmod 000` files, and neither `_md5_file` nor `_parse_manifest` catches `OSError`/`PermissionError`.
- **Reproduction recipe (verbatim)**:

```text
[From v15 — DEFECT 5]
- Input (verbatim):
  (a) Four stub faces in $D with chmod 000 $D/prm_pack.py.
  (b) Four stub faces + $D/MANIFEST.txt (ad89cacfe927fd45a4aaa67e6d666fd0  prm_pack.py\n) with chmod 000 $D/MANIFEST.txt.
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- bash -c 'python3 -I /tmp/prm_verify16_sandbox/v15/verify_prm_install.py --faces-dir /tmp/prm_verify16_sandbox/v15/_repro_bare/d5' (and with --manifest .../d5/MANIFEST.txt).
- Expected: rc=1, one JSON verdict on stdout (FAIL for unreadable face, DRIFT/FAIL for unreadable manifest) naming the permission error in problems and still verifying the other 3 faces.
- Actual: rc=1, 0 bytes on stdout, aborts immediately with unhandled traceback:
  (a) PermissionError: [Errno 13] Permission denied: '/tmp/prm_verify16_sandbox/v15/_repro_bare/d5/prm_pack.py' at verify_prm_install.py:48
  (b) PermissionError: [Errno 13] Permission denied: '/tmp/prm_verify16_sandbox/v15/_repro_bare/d5/MANIFEST.txt' at verify_prm_install.py:87
```

### C46 [MEDIUM] `verify_prm_install`: Non-UTF-8 bytes emitted by a face's `--selftest` crash verifier with `UnicodeDecodeError`
- **Severity**: `medium` (0 bytes stdout, raw traceback, remaining faces unverified)
- **Seats**: `v15` (D6)
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `verify` (`tools/verify_prm_install.py:138-143`)
- **Summary**: `subprocess.run([sys.executable, "-I", path, "--selftest"], capture_output=True, text=True, timeout=600)` omits `errors="replace"` (unlike lines `87`, `250`, `251`), crashing on non-UTF-8 stdout or stderr from a child selftest.
- **Reproduction recipe (verbatim)**:

```text
[From v15 — DEFECT 6]
- Input (verbatim):
  Three normal stub faces + prm_pack.py containing:
    import sys
    sys.stderr.buffer.write(b'\xff\xfe\x80err\n')
    sys.exit(1)
  (Also tested with rc=0 writing b'\xff\xfe\x80bad\n' to sys.stdout.buffer in P21a and D6c.)
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v15/_probes/probe_all.py (cases P21a, P21b) and standalone PYTHONIOENCODING=utf-8 python3 -I /tmp/prm_verify16_sandbox/v15/verify_prm_install.py --faces-dir /tmp/prm_verify16_sandbox/v15/_repro_bare/d6c
- Expected: For rc=0 face, decode with replacement and complete verification; for rc=1 face, emit JSON verdict="FAIL" naming prm_pack.py and continue verifying remaining faces.
- Actual: rc=1, 0 bytes on stdout, unhandled traceback in subprocess.py:1011: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte, aborting verification of remaining faces.
```

### C47 [MEDIUM] `mcp_server` (PRM bridge): Three shipped PRM CLI faces unreachable over MCP (`prm_pack --spec-dir`, `prm_route --attention-queue`, `prm_ledger --stats`)
- **Severity**: `medium` (valid CLI-supported PRM operations rejected `-32602 Invalid params: unknown argument` via MCP with no documented withholding note; commits `463c014`, `b214cd6`, and `986b2de` touched `mcp_server.py` without registering these sibling flags)
- **Seats**: `v14` (D1, D2, D3) *(also noted statically by `v4`, `v13`)*
- **Suspected root face/function**: `tools/mcp_server.py` -- `TOOL_SPECS` `arg_map`/`schema`/`description` for `prm_pack` (`:5186-5219`), `prm_route` (`:5227-5290`), `prm_ledger` (`:5343-5387`)
- **Summary**: `prm_pack` omits `("spec_dir", "--spec-dir")`, `prm_route` registers `arbitrate` from commit `b214cd6` while omitting sibling `("attention_queue", "--attention-queue")` from the same commit, and `prm_ledger` omits `("stats", "--stats")` from commit `986b2de`.
- **Reproduction recipe (verbatim)**:

```text
[From v14 — D1, D2, D3 (using stdio JSON-RPC client P0 against tools/mcp_server.py --stdio with ROCQWASH_HOME=/tmp/prm_verify16)]

D1 (prm_pack --spec-dir):
  Input: mkdir -p /tmp/v14_repro_specs && printf '{"chain":1}' > /tmp/v14_repro_specs/z.json
  Command CLI: python3 -I /tmp/prm_verify16/tools/prm_pack.py --spec-dir /tmp/v14_repro_specs -> rc=1, summary line emitted (flag accepted).
  Command MCP: P0 with r = call(2, "prm_pack", {"spec_dir": "/tmp/v14_repro_specs"}); print(json.dumps(r))
  Actual MCP: {"jsonrpc":"2.0","id":2,"error":{"code":-32602,"message":"Invalid params: unknown argument 'spec_dir'"}}

D2 (prm_route --attention-queue):
  Input: printf '[{"verdict":"MATCH","grade":"G1","confidence":"HIGH","id":"a"},{"verdict":"MISMATCH","grade":"G1","id":"b"}]' > /tmp/v14_repro_rows.json
  Command CLI: python3 -I /tmp/prm_verify16/tools/prm_route.py --rows /tmp/v14_repro_rows.json --attention-queue -> rc=0 with attention_queue in summary.
  Command MCP: P0 with r = call(2, "prm_route", {"rows": "/tmp/v14_repro_rows.json", "attention_queue": True}); print(json.dumps(r))
  Actual MCP: {"jsonrpc":"2.0","id":2,"error":{"code":-32602,"message":"Invalid params: unknown argument 'attention_queue'"}}

D3 (prm_ledger --stats):
  Command CLI: python3 -I /tmp/prm_verify16/tools/prm_ledger.py --stats -> rc=0, {"domains":{...},"rows":...,"total_domains":...}
  Command MCP: P0 with r = call(2, "prm_ledger", {"stats": True}); print(json.dumps(r))
  Actual MCP: {"jsonrpc":"2.0","id":2,"error":{"code":-32602,"message":"Invalid params: unknown argument 'stats'"}}
```

### C48 [MEDIUM] `mcp_server`: Embedded NUL byte (`\x00`) in string arguments escapes guard and returns `-32603 Internal error`
- **Severity**: `medium` (caller-input fault misclassified as `-32603 Internal error` with `ValueError('embedded null byte')` logged to server stderr instead of typed `-32602 Invalid params`)
- **Seats**: `v14` (D4)
- **Suspected root face/function**: `tools/mcp_server.py` -- `_validate_arguments` (`tools/mcp_server.py:5774-5817`), `_dispatch` (`tools/mcp_server.py:6197-6202`), `_dispatch_message` (`tools/mcp_server.py:6220-6225`)
- **Summary**: `_validate_arguments` checks type, leading dash, and enum, but not `"\x00" in value`. `_build_argv` passes the NUL-containing string to `subprocess`, raising `ValueError('embedded null byte')`, which falls through to `_dispatch_message`'s catch-all `-32603`. Reproduced across all four PRM faces (`prm_pack.spec`, `prm_route.chain_id`, `prm_score.rows`, `prm_ledger.domain`).
- **Reproduction recipe (verbatim)**:

```text
[From v14 — D4]
Command MCP: P0 with print(json.dumps(call(2, "prm_route", {"verdict": "MATCH", "grade": "G1", "chain_id": "a\u0000b"})))
Expected: a typed Invalid params refusal (-32602) naming the argument, matching the guard's treatment of every other caller-input fault.
Actual MCP: {"jsonrpc":"2.0","id":2,"error":{"code":-32603,"message":"Internal error: embedded null byte"}}; server stderr gains internal error: ValueError('embedded null byte'). (Server survives subsequent normal calls.)
```

### C49 [MEDIUM] `mcp_server`: Blanket leading-dash guard refuses valid negative-number-like envelope strings accepted by CLI `prm_route`
- **Severity**: `medium` (fail-loud `-32602` refusal on valid CLI inputs such as `--step-no -1`, `"-0.5"`, `chain_id "-1"`, breaking MCP-vs-CLI parity)
- **Seats**: `v14` (D5)
- **Suspected root face/function**: `tools/mcp_server.py` -- `_validate_arguments` (`tools/mcp_server.py:5792-5795`)
- **Summary**: `if expected == "string" and value.startswith("-"):` rejects negative-number-like values that `argparse` accepts as valid non-option values on `prm_route`.
- **Reproduction recipe (verbatim)**:

```text
[From v14 — D5]
Command CLI: python3 -I /tmp/prm_verify16/tools/prm_route.py --verdict MATCH --grade G1 --step-no -1
Actual CLI: rc=0, {"schema": "rocqwash-prm-route/1", "verdict": "MATCH", "grade": "G1", "confidence": "MED", "ref": {"step_no": "-1"}, "route": "spot-check", ...} (same for "-0.5" and chain_id "-1").
Command MCP: P0 with print(json.dumps(call(2, "prm_route", {"verdict": "MATCH", "grade": "G1", "step_no": "-1"})))
Expected: parity — the same envelope the CLI stamps should be routable through the bridge.
Actual MCP: {"jsonrpc":"2.0","id":2,"error":{"code":-32602,"message":"Invalid params: argument 'step_no' must not start with '-'"}}
```

### C50 [MEDIUM] `skill_query` (MCP + CLI): Non-UTF-8 bytes in a valid MD5-matched source file crash both faces untyped
- **Severity**: `medium` (CLI emits raw `UnicodeDecodeError` traceback at `rc=1` and MCP returns `-32603 Internal error`, violating the typed JSON-fault contract)
- **Seats**: `v13` (D3)
- **Suspected root face/function**: `tools/skill_query.py` -- `ServeCache.source_lines` (`tools/skill_query.py:222`); `tools/mcp_server.py` -- `_skq_read_source` (`tools/mcp_server.py:960`)
- **Summary**: Both faces decode `raw.decode("utf-8").splitlines()` after MD5 verification without catching `UnicodeDecodeError`, so a valid MD5-pinned non-UTF-8 file escapes typed fault handling on both CLI and MCP.
- **Reproduction recipe (verbatim)**:

```text
[From v13 — DEFECT 3]
REPRO fixture:
  <bad_home>/docs/skill-sources/enc/SKILL.md = b'caf\xe9 line one\nline two\n' (latin-1 é)
  <bad_home>/docs/skill-manifests/enc.json = {"skill": {"skill_id": "enc", "file": "docs/skill-sources/enc/SKILL.md", "md5": "<md5 of those raw bytes>", "casting": "probe", "sections": [{"section_id": "enc::s01", "title": "t", "lines": [1, 2], "symptoms": ["encphrase"], "keywords": ["enckw"], "summary": "t"}]}}
CLI: cd <bad_home> && python3 -I /tmp/prm_verify16/tools/skill_query.py query --manifest-dir <bad_home>/docs/skill-manifests --q encphrase
EXPECTED: typed JSON fault payload (rc 4-7 family), never a traceback.
ACTUAL CLI: UnicodeDecodeError traceback ending "File \".../skill_query.py\", line 222, in source_lines — UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 3: invalid continuation byte", rc 1.
ACTUAL Server: tools/call skill_query {'op':'query','q':'encphrase'} under ROCQWASH_HOME=<bad_home> -> wire response {"jsonrpc":"2.0","id":9,"error":{"code":-32603,"message":"Internal error: 'utf-8' codec can't decode byte 0xe9 in position 3: invalid continuation byte"}}.
```

---

## 5. Defect Clusters (Low Severity: `C51`..`C54`)

### C51 [LOW] `prm_score`: `stdout` vs `--out` differ by 1 trailing newline byte
- **Severity**: `low` (cosmetic 1-byte formatting divergence; JSON payloads are identical, but breaks literal byte-for-byte comparison promised by docstring `:28` and MCP schema `:5306`)
- **Seats**: `v6` (D3)
- **Suspected root face/function**: `tools/prm_score.py` -- `run` (`tools/prm_score.py:280-283`)
- **Summary**: `f.write(line)` (`:282`) omits a trailing `\n` while `print(line)` (`:283`) appends `\n`.
- **Reproduction recipe (verbatim)**:

```text
[From v6 — DEFECT 3]
INPUT: printf '[{"verdict": "MATCH", "grade": "G1", "label": true}]' > rows_c1.json
CMD: python3 -I /tmp/prm_verify16_sandbox/v6/prm_score.py --rows rows_c1.json --out score_c1.out (cpu_guard-wrapped)
EXPECTED: byte-identical (docstring prm_score.py:28; mcp_server.py:5306 'byte-identical to stdout').
ACTUAL: stdout_bytes=935 out_bytes=934; the 934-byte payloads are identical, stdout carries exactly one extra byte '\n' (print(line) line 283 vs f.write(line) line 282).
```

### C52 [LOW] `verify_prm_install`: `--selftest` permanently leaks 5 temporary directories per run into `$TMPDIR`
- **Severity**: `low` (cosmetic/hygiene resource leak; does not affect verdicts or data)
- **Seats**: `v15` (D9) *(similar uncleaned `mkdtemp` pattern also noted for `prm_score.py:301` in `v6` notes and `prm_route.py:661, 675`)*
- **Suspected root face/function**: `tools/verify_prm_install.py` -- `_selftest` (`tools/verify_prm_install.py:202, 209, 220, 227, 235`)
- **Summary**: `_selftest()` allocates `vpi_s1_*`..`vpi_s5_*` via `tempfile.mkdtemp` without `TemporaryDirectory` or `shutil.rmtree` cleanup.
- **Reproduction recipe (verbatim)**:

```text
[From v15 — DEFECT 9]
- Input (verbatim): Empty isolated TMPDIR=/tmp/prm_verify16_sandbox/v15/_kits/battery/p26_tmpdir.
- Command:
  bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v15/_probes/probe_all.py (case P26 running TMPDIR=<tmp_probe> python3 -I /tmp/prm_verify16_sandbox/v15/verify_prm_install.py --selftest).
- Expected: --selftest cleans up its own vpi_s* fixture directories before exiting rc=0 (0 vpi_s* directories left in TMPDIR).
- Actual: rc=0, 5 vpi_s* directories permanently leaked in TMPDIR (vpi_s1_spuacjs6, vpi_s2_px28v1sc, vpi_s3_trxpwvog, vpi_s4_ondeb4kw, vpi_s5_3t9yc5b_), plus 4 more from S6 invoking the 4 real faces' selftests (9 total leaked dirs per --selftest run).
```

### C53 [LOW] `prm_route`: Invisible Unicode `id` (`"\u200b"` or `"\u200b\u00a0"`) passes `row_id.strip()` and echoes as `governing_id`
- **Severity**: `low` (Unicode visibility hygiene edge: `str.strip()` rejects NBSP `"\u00a0"` alone as `rc=9`, but accepts zero-width space `"\u200b"` alone or paired with NBSP at `rc=0`, yielding an invisible `governing_id`)
- **Seats**: `v4` (D6, D7)
- **Suspected root face/function**: `tools/prm_route.py` -- `build_batch` (`tools/prm_route.py:399-406`)
- **Summary**: `not row_id.strip()` checks only Python Unicode whitespace membership, not invisible format (`Cf`) characters like U+200B.
- **Reproduction recipe (verbatim)**:

```text
[From v4 — DEFECT 6 & 7]
Input file z1.json (UTF-8, id is single char U+200B): [{"id": "\u200b", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH"}]
Command: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows z1.json --arbitrate --out z1.out
Expected: rc9 'row 0: id must be a non-empty string'.
Actual: rc0; governing_id echoed as the invisible character (repr '\u200b', chars ['0x200b'], len 1). Confirmed boundary: id '\u00a0' (NBSP) -> rc9 (str.strip() removes it), id '\u200b\u00a0' -> rc0 accepted.

Vector 2 (v4 D7):
Input file bytes: [{"id": "\u200b\u00a0", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH"}]
Command: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows <file> --arbitrate
Actual: rc0, accepted with governing_id = the two invisible characters.
```

### C54 [LOW] `prm_route` *(triage note: documented strip+upper behavior)*: Whitespace-padded batch `confidence` (`"high "`) normalized to `HIGH` (`rc=0`)
- **Severity**: `low` *(triage-disputed design item: `v4` D5 reported this as a missing raw-token fence on `confidence` relative to `verdict`/`grade`; direct read of `tools/prm_route.py:362-374, 435, 459, 467` shows `_norm_verdict` and `_norm_token` apply `.strip().upper()` uniformly across all three axes, and `v3` verified whitespace-padded tokens as documented behavior. Retained so the next cure batch can consciously choose keep-as-designed vs tighten all three axes.)*
- **Seats**: `v4` (D5) *(cross-reference `v3` clean bill)*
- **Suspected root face/function**: `tools/prm_route.py` -- `_norm_token` (`tools/prm_route.py:362-366`), `build_batch` (`tools/prm_route.py:466-473`)
- **Summary**: `_norm_token` strips surrounding whitespace and uppercases tokens for both `grade` and `confidence` (and `_norm_verdict` does the same for `verdict`).
- **Reproduction recipe (verbatim)**:

```text
[From v4 — DEFECT 5]
Input file d1.json, bytes: [{"id": "c1", "verdict": "MATCH", "grade": "G1", "confidence": "high "}]
Command: bash /Users/apple/Desktop/ConstructiveWorld/cpu_guard.sh -- python3 -I /tmp/prm_verify16_sandbox/v4/prm_route.py --rows d1.json --arbitrate
Expected (per v4): rc9 'ROUTE-RED: row 0: confidence not in HIGH|MED|LOW: ' + repr('high ').
Actual: rc0; stdout = {"schema": "rocqwash-prm-route/1", "row": 0, "id": "c1", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH", "route": "release", "basis": "clean MATCH at HIGH confidence"} + summary with "governing_row": 0, "governing_id": "c1".
```

---

## 6. Raw-to-Cluster Traceability Matrix (105 / 105 Accounted)

| Seat | Angle | Raw Count | Raw-to-Cluster Mapping |
|---|---|---:|---|
| `v1` | `prm_pack` adversarial inputs (empty/1MB/nested md5/non-UTF8) | 12 | D1->`C01`, D2->`C02`, D3->`C37`, D4a-c->`C10`, D4d->`C39`, D5->`C09`, D6->`C40`, D7->`C08`, D8->`C03`, D9->`C04`, D10->`C06`, D11->`C11`, D12->`C12` |
| `v2` | `prm_pack` boundary (missing/unknown keys, duplicate pack ids) | 11 | D1->`C37`, D2->`C01`, D3->`C37`, D4->`C02`, D5->`C03`, D6->`C05`, D7->`C07`, D8->`C39`, D9->`C39`, D10->`C13`, D11->`C09` |
| `v3` | `prm_route` 27-cell verdict matrix + invalid enums | 2 | D1->`C41`, D2->`C14` |
| `v4` | `prm_route` arbitration (1..27 panels, ties, all-scrutiny, empty) | 7 | D1->`C17`, D2->`C14`, D3->`C15`, D4->`C39`, D5->`C54`, D6->`C53`, D7->`C53` |
| `v5` | `prm_route --rows` scale (1/1000 rows, mid-batch partial-batch) | 3 | D1->`C41`, D2->`C39`, D3->`C15` |
| `v6` | `prm_score` dimension probes (anchor-unavailable, canned vs live) | 6 | D1->`C39`, D2->`C19`, D3->`C51`, D4->`C21`, D5->`C44`, D6->`C41` |
| `v7` | `prm_ledger` append race shape (serialized interleaving) | 4 | D1->`C22`, D2->`C23`, D3->`C23`, D4->`C23` |
| `v8` | `prm_ledger` scale (10,000-row timing and integrity) | 2 | D1->`C24`, D2->`C43` |
| `v9` | `prm_ledger` query/stats (mixed verdicts, empty, single-row) | 7 | D1->`C42`, D2->`C42`, D3->`C40`, D4->`C25`, D5->`C26`, D6->`C22`, D7->`C27` |
| `v10` | End-to-end Loop A (minimal valid payload, asserting every row) | 5 | D1->`C02`, D2->`C15`, D3->`C16`, D4->`C03`, D5->`C38` |
| `v11` | End-to-end Loop B (adversarial payload at each stage) | 15 | D1->`C37`, D2->`C04`, D3->`C03`, D4->`C02`, D5->`C21`, D6->`C21`, D7->`C21`, D8->`C39`, D9->`C25`, D10->`C40`, D11->`C40`, D12->`C40`, D13->`C40`, D14->`C44`, D15->`C29` |
| `v12` | Independent review of `986b2de` four features (envelope/batch/arbitration/stats) | 3 | D1->`C16`, D2->`C15`, D3->`C39` |
| `v13` | Independent review of `skill_query` MCP #79 & `--rows` shared-calibration delta | 4 | D1->`C35`, D2->`C36`, D3->`C50`, D4->`C39` |
| `v14` | Live MCP bridge (`tools/mcp_server.py --stdio`) vs CLI parity | 7 | D1->`C47`, D2->`C47`, D3->`C47`, D4->`C48`, D5->`C49`, D6->`C34`, D7->`C39` |
| `v15` | `verify_prm_install` synthetic install battery and failure modes | 9 | D1->`C29`, D2->`C30`, D3->`C32`, D4->`C44`, D5->`C45`, D6->`C46`, D7->`C31`, D8->`C33`, D9->`C52` |
| `v16` | Cross-face consistency (pack/route/score/ledger query/view parity) | 8 | D1->`C15`/`C16`, D2->`C18`/`C17`, D3->`C20`, D4->`C25`/`C26`, D5->`C09`, D6->`C03`/`C04`, D7->`C32`, D8->`C28` |

---

## 7. Clean Bills (Verified Passing Surfaces)

Every item below was reported as executed and passing by the cited probes against throwaway copies of commit `26a0f0e` wrapped in `cpu_guard.sh` (`python3 -I`):

### 7.1 Baseline Selftests
- All five PRM faces (`prm_pack.py`, `prm_route.py`, `prm_score.py`, `prm_ledger.py` 19 vectors, `verify_prm_install.py`) plus `skill_query.py` and `mcp_server.py` (79 specs) passed `--selftest` with `rc=0` across probing seats (`v1`..`v16`).

### 7.2 `tools/prm_pack.py` Clean Bills (`v1`, `v2`, `v10`, `v11`, `v16`)
- **Documented empty/missing/unknown top-level key discipline** (`v1`, `v2`): 0-byte and 1MB-whitespace specs exit `rc=9` named `spec unreadable`; `{}` reds `rc=1` naming `action, evidence, evidence_md5` in deterministic order; non-object top levels (`null`/`[]`/`"abc"`/`int`/`bool`) red `rc=1` named; proper empty required keys (`null`/`{}`/`""`/`[]`) red named; unknown top-level keys (single, multi sorted, empty-string key, Unicode key) red `rc=1` named; misplaced `evidence` inside `post_deltas` reds even alongside valid top-level `evidence`; T10 non-scalar type check works on the four canonical facet fields; quote/pin mismatches fail loud with no `--out` written.
- **1MB scale and determinism** (`v1`, `v2`, `v16`): 1MB single-line volume pack (1,049,218 bytes, 0.27s), 2,000-entry spec (0.35s), 1MB `pre_state` blob, MD5 chunk boundaries (`1048575`/`1048576`/`1048577`/`2097165`), and ~750KB CJK/emoji multi-byte sources all pack deterministically with on-disk MD5 matching reported `pack_md5` across single (`--spec`) and batch (`--spec-dir`) modes; 1MB quote-miss error truncates to 80 chars; V1 frozen MD5 pin `64020ba2e1ae33a93a9b02feec07cb2e` holds; non-UTF-8/UTF-16/BOM specs exit `rc=9` named; batch `PackRed` stale-pack removal works (`stale_pack_removed: true`).

### 7.3 `tools/prm_route.py` Clean Bills (`v3`, `v4`, `v5`, `v11`, `v12`, `v13`, `v16`)
- **Full 27-cell verdict x grade x confidence matrix** (`v3`, 857 checks / 0 fails): independent oracle transcribed from docstring table (`prm_route.py:71-78`) matches all 27 cells across `route_of()`, single CLI, and batch CLI; omitted confidence matches explicit `MED` byte-for-byte; 27-row batch tallies `{release: 1, spot-check: 5, full-audit: 12, escalate: 9}` across all 4 flag combinations; invalid enums rejected cleanly (`rc=9` batch / `rc=2` single); 27,000-row rerun deterministic.
- **Core arbitration law (`--arbitrate`)** (`v4`, 10,768 panels / 357,908 checks / 0 fails; `v12`; `v16` 2,000 random batches + 10k-row CLI): exact across panel sizes `n=1..27`, exhaustive `CANON28` pairs (`n=1,2`), exhaustive `n=3..6` origin combinations, all tie shapes (earliest row wins, never lexicographic id), cross-origin `full-audit`/`spot-check` ties, `SEAT-FAILED` governing at `full-audit`, empty batch returning `(null, null)`, `governing_row == attention_queue[0]` seam, flag-off omission byte compatibility, score-key blindness, and `n=100,000` scale.
- **Scale and partial-batch semantics (`--rows`)** (`v5`, 21/21 probes; `v11` 50k rows; `v13` 100k rows): 1, 1,000, 10,000, 50,000, and 100,000-row batches exact and byte-deterministic; malformed rows at head/mid/tail/multi/all positions exit `rc=9` naming every offending row in order, emitting 0 bytes stdout, writing no `--out`, and preserving pre-existing `--out` sentinels byte-for-byte.

### 7.4 `tools/prm_score.py` Clean Bills (`v6`, `v11`, `v13`, `v16`)
- **Rows-anchor unavailability & validation** (`v6`, `v11`, `v13`): missing file, 0-byte, syntax error, invalid UTF-8, BOM, symlink loop (`ELOOP`), directory, `/dev/null`, non-array top levels, missing/invalid verdict/grade/label, `NaN` label, int label `1`, whitespace-only `route`, and multi-bad-row batches all exit `rc=9` naming every bad row with no `--out` written.
- **Metrics, scale, rounding, and concurrency** (`v6`, `v11`, `v16`): `agreement == round(1 - (FG + FC) / decided, 6)` holds with 0 rounding divergences across decided `1..199`, 2,000 random fully-tagged batches, 10k/50k/100k-row runs, 20k distinct routes (3.7MB sorted output), all-refusal / all-`SEAT-FAILED` null denominators (`rc=0`), byte determinism across reruns, and 8 concurrent writers / 4 distinct-out writers with no torn writes.

### 7.5 `tools/prm_ledger.py` Clean Bills (`v7`, `v8`, `v9`, `v11`, `v12`, `v16`)
- **Sequential append-only integrity & shipped ledger audit** (`v7`, `v16`): non-overlapping serialized interleaving (10 appends + 6 idempotent reruns; 120 two-channel appends over 8 domains) preserves append-only byte prefix, duplicate-skip idempotence, and cross-face `--read`/`--state`/`--stats` parity; CRLF/CR ledgers append cleanly; large rows up to 512KB issue single raw `write()` calls; shipped `docs/prm-calibration-ledger.jsonl` verified clean (48 rows, 48 unique ids/fingerprints, 36 domains, 0 mismatches between `--state` and `--stats`, 0 non-monotonic timestamps).
- **10,000-row and 100,000-row integrity & query timing** (`v8` 15/15 PASS at 10k rows; `v9` 58/61 PASS + 100k-row 500-domain fold): `--stats` matches independent fold, `--state == --stats` holds across all 101 / 500 domains, fingerprint-axis dedupe works at 10k depth, empty/single-row/mixed-verdict/Unicode/symlink/default-ledger reads exact; 10k-row query medians linear (`stats_all` 0.560s, `state` 0.432s, `read_all` 0.752s vs 0.338s startup).

### 7.6 `tools/verify_prm_install.py` Clean Bills (`v11`, `v15`)
- Real 4-face synthetic kit (with/without `MANIFEST.txt`, parent release-layout auto-detect without trailing slash, valid `MANIFEST.json` object/list forms, `*` binary prefix, Windows backslashes, spaces/tabs, uppercase MD5, valid symlink face) returns `VERIFIED` `rc=0` with `manifest=match` x4; partial manifest (`3/4`) returns `DRIFT` `rc=1`; nonexistent `--manifest` or directory returns `DRIFT` `rc=1`; missing/directory/broken-symlink/syntax-error/SIGKILL faces return `FAIL` `rc=1`; 50,000-line `MANIFEST.txt` (3.92s) and 50,000-record `MANIFEST.json` (2.84s) pass `VERIFIED` `rc=0`.

### 7.7 End-to-End Loops, Shared-Rows Delta, `skill_query` #79, and MCP Bridge Parity (`v10`, `v11`, `v13`, `v14`)
- **End-to-end Loop A** (`v10`, 214/214 assertions): minimal 1-row pack -> single/batch route -> shared-rows score -> ledger append/idempotent re-append/read/state/stats, 5-row `--spec-dir` batch, 0-row empty batch, and Unicode/CJK loop all pass end-to-end.
- **End-to-end Loop B validator boundaries** (`v11`): cross-stage artifact mismatches (pack doc -> route `rc=9`, route/score doc -> score `rc=9`, score payload -> ledger `rc=9`), judge verdicts fed to ledger (`MATCH` `rc=9`), and non-JSON corrupt ledger lines stop clean with zero silent corruption.
- **`--rows` shared-calibration delta** (`v13`, 77/77 probes / 0 fails): shared rows file feeds both `prm_route --rows` and `prm_score --rows` with bidirectional blindness, row-count join parity, `grade: null` seam on `SEAT-FAILED`, `attention_queue` + `arbitrate` invariants, and 100k-row parity.
- **`skill_query` MCP registration #79** (`v13`, 41/42 dedicated MCP probes + full `t_mcp_face.py` suite): `TOOL_SPECS == 79` with `skill_query` as tail `#79` (`66 cli + 1 file + 7 builtin + 5 task`), `mcp_server.py --selftest` PASS `rc=0`, `t_mcp_face.py` PASS (19 groups, 79 capabilities, 49 live checks), usage faults, caps (8-hit/64-line/batch-8), `MANIFEST-STALE` refusal, honest gap rows, credential-scan refusal, and zero-write invariant all verified.
- **MCP bridge (`--stdio`) vs CLI parity** (`v14`, 81 automated checks): happy-path and error-path byte parity verified across all four PRM faces (`prm_pack`, `prm_route` 27-cell + batch + `--arbitrate` + 1k scale, `prm_score` + 1k scale, `prm_ledger` append/dup-skip/read/state), JSON-RPC protocol robustness (`-32700`, `-32601`, `-32602`, `ping`, notifications, post-error survival, clean EOF exit), `ROCQWASH_HOME` unset error, and `ROCQWASH_MCP_TIMEOUT`.

### 7.8 Non-Counted Observations and Scope Limits (Not Run)
- **Documented / selftest-pinned frictions (not counted as defects)**: `prm_pack` emits integer `chain.step_no` while `prm_route` pins numeric `ref.step_no` as red (`prm_route.py:921` S6d, noted by `v16`); `prm_route` tolerates omitted `grade` on `SEAT-FAILED` while `prm_score` requires explicit `"grade": null` (documented and pinned in `prm_route.py:1133-1154` C6, noted by `v13`, `v16`); `prm_pack` defaults `rubric_ver="R-PRM-1.2"` while `prm_score` hardcodes `metric_rubric="R-PRM-1.0"` (`v6`, `v16`); `prm_ledger` treats `round: 1` vs `"1"` and `0` vs `0.0` as distinct fingerprints (`v10`, `v16`); `prm_pack --spec-dir --out FILE` silently ignores `--out` (`v10`); `prm_pack` `5000`-digit `volume_line` passes named red on Python 3.9.6 but is an environment hazard on Python 3.11+ (`v1`); `verify_prm_install` emits `ResourceWarning` under `-W default` at `:76,:87` and keeps first duplicate basename entry via `setdefault` (`v15`); `docs/CAPABILITY-INDEX.md` lacks entries for PRM tools and `skill_query` (`v13`).
- **Not run (stated explicitly, not assumed passing)**: true parallel multi-process contention against shared files/ledgers (probes ran serialized interleavings per charter: `v1`, `v3`, `v4`, `v7`, `v11`); `verify_prm_install`'s hardcoded `timeout=600` hang path (`subprocess.TimeoutExpired` uncaught by static inspection, `v11`, `v15`); `mcp_server.py` HTTP transport (`v14` probed `--stdio` only); `v8`'s `probe_depth_sweep.py` / `probe_large_rows.py` and completion of the final `8800->10000` sequential appends; disk-full (`ENOSPC`) / `BrokenPipeError` fault injection (`v5`).
