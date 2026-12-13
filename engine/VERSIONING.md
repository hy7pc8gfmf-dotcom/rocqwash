# VERSIONING - engine faces ledger (append-only)

Face version rows; new waves append, never rewrite.  Selftest column cites
the exact command and its verdict as run on this machine.

| face | version | date | change | selftest |
|---|---|---|---|---|
| rwf_spec.py | 1.0.0 | 2026-12-12 | prior wave: rwf-wave/1 spec validator; strict six-key spec shape; two-form red lines; optional five-key journal face with replay divergence guard | `python -I engine/rwf_spec.py selftest` -> 14/14 rc0 (re-confirmed 2026-12-12 before the runner wave) |
| rwf_run.py | 1.0.0 | 2026-12-12 | this wave: wave runner; eight fixed stages (intake via rwf_spec, append-only five-key journal, resume=replay of settled steps, argv gates with separate stream capture, seat dispatch to carrier with paths-not-contents slots, PRM close via prm_pack/prm_route/prm_ledger subprocess + nine-field feedback rows, eight-section receipt, five hook slots registry-first/builtin-fallback); CLI run/selftest; dry-run plan mode | `python -I engine/rwf_run.py selftest` -> 12/12 rc0 |
| carriers/dry_run.py | 1.0.0 | 2026-12-12 | this wave: built-in carrier (`builtin.std`, `dry-run`, `dry_run`); model seats settle SKIPPED-honest; no model call, no network, no subprocess | covered by rwf_run selftest v01-v03, v12 |
| README-rwf-run.md | 1.0.0 | 2026-12-12 | this wave: open contract of the runner face; every stage annotated registry-first / built-in-fallback | n/a (contract face) |
v0.1+  engine/selftest battery.py 凭据：python -I engine/rwf_run.py --selftest → 12/12＋8/8 rc0（zb24 判例同形·append-only 补记）
v0.1+  rwf_run CLI 自检旗标：rwf_run selftest（子命令形·(--selftest) 亦受）
| derivation-push-order.md (engine/orchestrator/cutover/) | 1 | 2026-12-12 | push-order derivation face: C0 preconditions + C1-C4 atomic commit whitelists + push ladder (direct-URL single-flight, fail-loud NETRED backoff<=6, resolve-pin, window-lift watch) + post-push ls-remote verify; derivation-only seat, zero git mutations | no selftest — derivation face；检查=卷 §一 命令账 |
