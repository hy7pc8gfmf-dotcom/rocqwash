#!/usr/bin/env bash
# cw.sh — unified entry for the rocqwash tool suite
#         (repository root; bash 3.2 compatible).
#
# Purpose.  Routes the suite's tools by explicit tool name: one usage line and one target script per tool.
#   Arguments and exit codes pass through unchanged (direct exec, fail-loud, never rewritten).
#   The pre-v29 modules keep their dedicated cli/rocqwash router; this entry covers the newer tools/ faces.
#
# Interface.  bash cw.sh <tool> [args...]; bash cw.sh help [tool].
#   A bare cw.sh call prints the full help; cw.sh help <tool> prints the tool's one-line usage hint.
#
# Dependencies.  bash 3.2 (no associative arrays, no bash-4+ features); python3 runs every routed target.
#   ROOT derives from this script's own directory, so all paths stay repository-relative and the repository can be relocated freely.
#
# Evidence.  tests/test_cw_entry.sh exercises this entry end to end: help table, hints, passthrough, the zero-hardcoding proof, the bash 3.2 syntax check.
#   tools/doc_lint.py cross-checks the four tool-table places against the case routes on every suite run.
#
# Exit-codes.  0 pass; 2 unknown tool; 9 target script missing.
#   Any other code is the routed tool's own convention, passed through.
#
# Tool table (one usage line + target script per tool; args and exit codes pass through 1:1):
#   scan4       token-level qualified-identifier census -> scan/scan_v4_token.py
#               cw.sh scan4 --file <f.v> [--json out.json] [--ids S] [--text]
#   cure        consumer-cure canonical pack (dry-run by default) -> wash/cure_applier.py
#               cw.sh cure --file <f.v> [--pack P] [--only IDS] [--json out] [--apply]
#   probe       batch closure-compatibility probe engine -> wash/probe_engine.py
#               cw.sh probe --candidates <tsv> --src DIR --world DIR --out ledger.json [--fresh]
#   chain       multi-ledger merge chain-root graph -> tools/chain_graph.py
#               cw.sh chain <ledger.json...> [--json out] [--md out] [--top N]
#   sync-ledger probe-ledger x status-ledger merge sync -> tools/ledger_sync.py
#               cw.sh sync-ledger --probe <json> --ledger <tsv> --out <tsv> [--report r.json]
#   erasure     extraction erasure-position classification advisor -> verify/erasure_classifier.py
#               cw.sh erasure --mli <f.mli> [--json scan.json] [--resolve N1,N2] [--md-out f.md]
#   dual-scan   dual-scanner cross-check driver -> scan/dual_scan.py
#               cw.sh dual-scan --dir DIR | --file <f.v> [--out report.json]
#   doctor      dyld toolchain-breakage diagnostics (diagnose only + restore advice; never executes)
#                                                    -> tools/toolchain_dyld_doctor.py
#               cw.sh doctor [--worker PATH] [--donor DIR] [--json out.json] [--smoke --coqc PATH]
#   net-probe   network-window probe (double-probe stable window; a single probe never authorizes emission) -> tools/net_probe.py
#               cw.sh net-probe [--endpoints URL,..] [--rounds N] [--interval S] [--stable-window] [--json out]
#   triage      CI red-run triage (five families + green-run classification spectrum) -> tools/ci_triage.py
#               cw.sh triage --repo ORG/REPO --run ID [--logs] | --offline JOBS.json [--json out]
#   union       registry union surgery (dry-run by default) -> tools/registry_union.py
#               cw.sh union --base B --main M --branch X --kind order [--out o --apply] | --git REPO --ref-*
#   pushci      push-CI one-shot pipeline (emission gate -> push -> watch -> heal -> verdict +- merge)
#                                                    -> tools/pushci.py
#               cw.sh pushci --repo-path DIR --branch B [--pre-scan-gate4] [--merge] [--max-heal N] [--json out] [--dry-run]
#   sentinel    real-time watch sentinel (three signal sources -> JSONL event stream; once/loop dual mode)
#                                                    -> tools/cw_sentinel.py
#               cw.sh sentinel --once | --loop [--interval S] [--watch-repo ORG/REPO [--branch B]...] [--watch-ledgers DIR] [--watch-buildlog FILE] [--state-file F] [--emit F] [--on-red 'CMD'] [--on-red-preset NAME]... [--on-red-arg K=V] [--injector F] [--json out]
#   wash-shape  canonical five-pass shaping pipeline (lexical/token/header/EOL/anchor; plan writes nothing by default)
#                                                    -> tools/wash_shape.py
#               cw.sh wash-shape --file A.v [--file B.v...] | --dir TREE [--only KINDS] [--apply] [--header-map M] [--header-map-preset NAME] [--anchor-src DIR] [--json OUT] [--loop --interval S --events F] [--injector SCEN.json]
#   unclog      blockage-unclogging closed loop (probe collection -> chain-root pick -> cure application -> re-check -> verdict; dry-run by default)
#                                                    -> tools/unclog.py
#               cw.sh unclog --src DIR --world DIR [--candidates TSV | --chain-ledgers JSON...] [--apply] [--audit] [--probe-parallel K] [--rounds N] [--json out] [--events F] [--loop --interval S] [--injector DIR]
#   cw-doctor   aggregate health check, four domains (environment/network/registry/clogs -> health score + advice; diagnosis only)
#                                                    -> tools/cw_doctor.py
#               cw.sh cw-doctor [--json out.json] [--registry PATH] [--src DIR --sample N] [--injector DIR]
#   doc-lint    docs-to-implementation consistency linter, three checks (tool table / counts / flags; verdict consistent|drift)
#                                                    -> tools/doc_lint.py
#               cw.sh doc-lint [--repo DIR] [--json OUT] [--help-cap N]
#   netname-normalize  .v.v double-suffix clean-name normalization (mapping table + --apply rename with md5 verification)
#                                                    -> tools/netname_normalize.py
#               cw.sh netname-normalize [--dir DIR] [--apply] [--map out.tsv] [--json out]
#   select-audit batch-selection auditor (selection list vs order.txt full-table grep dedup + Require-surface audit v6)
#                                                    -> tools/select_audit.py
#               cw.sh select-audit [--order ORDER] [--select LIST] [--grep RX] [--requires F.v] [--json out]
#   baseline-diff clog-baseline differ (two unclog --audit baselines -> added/removed/persistent three lists + four-state verdict; argv order old then new)
#                                                    -> tools/baseline_diff.py
#               cw.sh baseline-diff OLD.json NEW.json [--json out.json] [--md out.md]
#   render-events  sentinel-event JSONL to markdown ledger (three-dimension distribution + per-event table; malformed-line tolerant)
#                                                    -> tools/render_events.py
#               cw.sh render-events --events F.jsonl [--dir DIR] [--md out.md] [--json out] [--top N]
#   dispatch    red-event router (sentinel red events -> action presets; three tiers report-only/suggest/auto)
#                                                    -> tools/red_dispatch.py
#               cw.sh `dispatch` --event-file <json> [--preset report-only|suggest|auto] [--json OUT] [--state-file F] [--cooldown S] [--repo-path DIR] [--param K=V] [--dry-run]
#   audit       registry hygiene auditor (dual-book read-only four-account output + deterministic prescription; --apply does not exist)
#                                                    -> tools/registry_audit.py
#               cw.sh audit --order ORDER --project _CoqProject | --git REPO --ref REF [--live-src DIR] [--anchor-src DIR] [--fix-plan] [--json out] [--md out]
#   registry-fix registry prescription applier (applies audit fix-plan items one by one; dry-run by default)
#                                                    -> tools/registry_fix.py
#               cw.sh registry-fix --audit-json AUDIT.json --order ORDER.txt --project _CoqProject [--anchor-src DIR] [--json REPORT.json] [--apply] [--work-dir DIR]
#   norm-lint   annotation-face normalization linter, report-only first form (header banner + five-field block / jargon mapping-table faces / CJK residue / forbidden classes / header budget; findings are data, the exit code never escalates on them)
#                                                    -> tools/norm_lint.py
#               cw.sh norm-lint --tree DIR | --file PATH [--jargon-map P] [--cjk-threshold F] [--cjk-whitelist P] [--json P] [--md P]
#   registry-regen contribution registration-row regenerator (merge-target books verbatim + canonical #R<seq>-<md5-8> rows tail-appended in dependency order; dry-run by default)
#                                                    -> tools/registry_regen.py
#               cw.sh registry-regen --base-repo REPO --base-ref REF --contrib-repo REPO --contrib-ref REF --pieces M1,M2,... --anchor-src DIR [--dep-source require|coqdep|registry|auto] [--seq N] [--out DIR] [--apply] [--json P]
#   contrib-intake contribution intake inspector (read-only four-gate verdicts over a contribution face vs a base face: registry union dry run / norm lint / gate expectation / lane isolation; gates never short-circuit, BLOCK verdicts are data and the exit code stays 0)
#                                                    -> tools/contrib_intake.py
#               cw.sh contrib-intake --contrib-repo PATH --contrib-ref REF --base-repo PATH [--base-ref REF] [--paths P1,P2] [--order-path PATH] [--project-path PATH] [--lane-prefix PREFIX] [--jargon-map PATH] [--rocq-cmd CMD] [--json P]
#   evolve      autonomous evolution engine v1 (harvest five signal classes from the existing engines -> derive scored candidates -> draft the human-gated next-round task brief; draft-only: never executes a candidate, never writes the repository)
#                                                    -> tools/evolve.py
#               cw.sh evolve --draft-out PATH [--json P] [--top N] [--baseline P] [--watch-repo ORG/REPO]... [--sentinel-state F] [--suite-ledger F | --suite-now] [--registry-git REPO --registry-ref REF] [--selftest]
#   vacgen      Lean vacuity probe skeleton generator (four-account casting, zero compile, pure stdlib; v1 CLI face preserved, v2 flags additive) -> tools/vacgen.py
#               cw.sh vacgen --in F [--out DIR] [--toolchain T] [--snapshot S] [--preflight-all] [--taxonomy P] [--force]
#   ci-triage   CI red-run triage, alias of triage (same target script) -> tools/ci_triage.py
#               cw.sh ci-triage --repo ORG/REPO --run ID [--logs] | --offline JOBS.json [--json out]
#   exp-append  experience-ledger appender (schema rocqwash-exp/1, idempotent seen set; the MCP exp_append face) -> tools/exp_port.py
#               cw.sh exp-append --tool T --points P [--evidence E] [--batch B] [--id ID]
#   baseline-diff-facade  clog-baseline differ, alias of baseline-diff (same target script) -> tools/baseline_diff.py
#               cw.sh baseline-diff-facade OLD.json NEW.json [--json out.json] [--md out.md]
#   mcp-server  rocqwash MCP stdio server (JSON-RPC 2.0 over stdio; capability true names follow docs/CAPABILITY-INDEX.md) -> tools/mcp_server.py
#               cw.sh mcp-server   (stdio transport; drive from an MCP client, not interactively)
#   periscope   six-source peripheral-intelligence sweep (sentinel companion window log + judgment draft skeleton; read-only GET) -> tools/periscope.py
#               cw.sh periscope --config F [--out DIR] [--rounds N] [--dry-run]
#   ai-flavor   AI-wording word-face detection body (36-face battery + separate em-dash battery; hits are data, not errors; word map read-only) -> tools/ai_flavor.py
#               cw.sh ai-flavor --file <p> [--json out] | --tree DIR | --selftest
#   ai-flavor-apply AI-wording advisory apply face (writes only through the rewrite provider; handoff leg default zero-network; http leg default-deny; zh ban faces never machine-written) -> tools/ai_flavor_apply.py
#               cw.sh ai-flavor-apply --file <p> [--json out] [--emit-handoff out.jsonl | --apply-handoff in.jsonl --state p] [--provider handoff|http]
#   auto-round  round-ledger admission/rollback/salvage body (auto/gated gear per autonomy.json; append-only ledger; rollback = drift archive then one revert; no reset no force no push; commit --scheduler-plan P records the plan face's schedulingInput influence as the row's scheduling_input trace) -> tools/auto_round.py
#               cw.sh auto-round <command> [--repo-root P] [--autonomy P] [--state P] [--ledger P] [--continue] [--scheduler-plan P] [--selftest]
#   i18n-pipeline zh-en four-linkage i18n pipeline orchestration (P0 policy pre-check / P1 segmenter / P3 four-linkage apply / P6 ledger closure; refusal is a legal exit-0 ledgered outcome) -> tools/i18n_pipeline.py
#               cw.sh i18n-pipeline --manifest run.json --stage p0|p1|p3|p6 [--json out] [--selftest]
#   i18n-translate model-site layer P2 of the i18n pipeline (handoff emit/ingest default zero-network; http leg optional default-deny; NETRED ledger line per call) -> tools/i18n_translate.py
#               cw.sh i18n-translate --segments <p> --emit out.jsonl [--prompts DIR] | --ingest in.jsonl [--provider handoff|http]
#   i18n-verify P4 mechanical verify orchestration + P5 human ten-point form face (the engine emits the form and ingests verdicts, never judges) -> tools/i18n_verify.py
#               cw.sh i18n-verify --verify-target <p> [--json out] | --emit-tenpoint <target> | --ingest-tenpoint verdicts.json | --selftest
#   jargon-apply jargon-to-standard apply face over the 62-entry map (replace entries only; human rows never machine-written; plan zero-write default; apply rescans to residue zero; idempotent) -> tools/jargon_apply.py
#               cw.sh jargon-apply --file <p> | --tree DIR [--plan | --apply] [--json out] [--guarded-interactive] [--selftest]
#   termbase    read-only terminology thin layer over seeds/termbase/termbase.json (exact-face lookup; schema validation fail-loud; a miss is data, exit 0) -> tools/termbase.py
#               cw.sh termbase --lookup <term> [--db <p>] [--json out] | --schema-check | --selftest
#   gap-cluster aggregate TODO-SEAT and gap ledger entries into a family-shape-keyed gap ledger (deterministic; byte-identical reruns; zero gaps is data) -> tools/gap_cluster.py
#               cw.sh gap-cluster [--ledger P]... [--reports P]... [--out FILE] [--json] | --selftest
#   row-render  gap ledger to candidate taxonomy rows through the E4 P2 handoff form (vacgen admission gate; ten-point human gate; a draft is written only on full admission) -> tools/row_render.py
#               cw.sh row-render --gaps P --emit OUT.jsonl | --ingest ROWS.jsonl | --check-draft DRAFT.json | --emit-tenpoint | --ingest-tenpoint V.json [--draft-out P] [--vacgen P] [--json]
#   calibration-ledger  pair vacgen v2 predicted confidence with the measured compile-leg rc into per-row calibration entries (correlationId; idempotent seen set; row-rot signal face; signals are data) -> tools/calibration_ledger.py
#               cw.sh calibration-ledger --report R.json --rc-file RC.json [--leg-map LM.json] [--default-leg NAME] [--ledger P] [--signal-threshold F] [--strict] [--dry-run] | --selftest
#   lean-sweep  vacuity probe batch sweep orchestrator (bins, dedups, casts with a zero-compile precheck; the compile leg is a designed SKIP unless --fire and the toolchain probe passes) -> tools/lean_sweep.py
#               cw.sh lean-sweep --batches B.json --out DIR [--json F] [--fire] [--lanes N] [--skip-ledgers F]... [--taxonomy FILE] [--bisect-max N] | --selftest
#   verdict-diff mechanical judge for sweep ledgers (GREEN/ALERT/BLOCKED/MISSING/SKIPPED-TIERT plus an exception list; ALERT exits 2 stop-work; baseline convergence caliber) -> tools/verdict_diff.py
#               cw.sh verdict-diff --results-lane "DIR/results-lane*.tsv" [--expected F | --batches F] [--json F] [--md F] [--baseline OLD.json] | --selftest
#   symbiosis-bus  cross-repository experience bus over docs/exp-ledger.jsonl (swap schema rocqwash-symbio/1; import walks the exp_port append face one call per entry; export/status/diff read-only; zero network by design) -> tools/symbiosis_bus.py
#               cw.sh symbiosis-bus export --out SWAP.jsonl [--ledger P] [--source-repo NAME] [--anchor HEX] [--dry-run] | import --swap SWAP.jsonl [--ledger P] [--dry-run] | status [--ledger P] [--swap F] | diff --a A --b B
#   uplink      external return-package intake gate (verify / intake / pr-prep; md5 mismatch and missing declared members are fail-loud; the intake register row and the caller-named draft are the only writes; zero network by design) -> tools/uplink.py
#               cw.sh uplink verify --package P.zip [--digest HEX|SIDECAR] [--manifest M.md5] | intake --package P.zip --source-seat SEAT --landed-ref REF [--digest HEX|SIDECAR] [--manifest M.md5] [--register F] [--dry-run] | pr-prep --package NAME --out DRAFT.md [--register F] [--signature LINE]
#   evolution-dashboard  self-evolution dashboard over the three standing accounts (experience ledger + round ledger + vacgen v2 TODO-SEAT reports -> coverageLowerPct curve + rounds conversion + per-run gap thermometer; JSON + markdown faces; absent standing paths are data) -> tools/evolution_dashboard.py
#               cw.sh evolution-dashboard [--repo ROOT] [--exp-ledger P] [--rounds P] [--reports P]... [--json-out P] [--md-out P] [--stdout markdown|json] [--selftest]
#   bus-feeder  gap-ledger feeder for symbiosis swap packages (rocqwash-symbio/1 in, TODO-SEAT gap rows out; family-shape keyed, idempotent on id and fingerprint; the gap feed ledger is the only write face; zero network by design) -> tools/bus_feeder.py
#               cw.sh bus-feeder feed --swap SWAP.jsonl [--ledger P] [--dry-run] | status [--ledger P] [--swap F] | --selftest
#   axiom-guard repo-wide axiom guard (every .v compiled and tri-classified: compile-ok / compile-broken debt register / skip-no-toolchain; two-level detection on compile-ok files: per-theorem Print Assumptions census plus the authoritative coqchk -o kernel recheck; Closed zero axioms, empty default whitelist; --strict strict mode: compile-broken and trust-surface alarm files red (default debt, verdict-neutral); --strict-exclude strict-gate scope entry (repeatable): under --strict a file under it contributes no red of any kind and is named in the report's strict_excluded face, trust-surface alarms never excludable, inert without --strict; env-gated, rc 111 honest skip; zero repository writes) -> tools/axiom_guard.py
#               cw.sh axiom-guard --repo DIR [--out DIR] [--rocq BIN] [--coqchk BIN] [--allow-axiom NAME]... [--timeout SEC] [--keep] [--strict] [--strict-exclude PATH]... | --selftest
#   source-fetch audit fetch face (dual-source cross-pin, sha256 pin from caller or CI-source file, HTML-trap sniff, NETRED backoff; honest-unverified and net-gated states are data) -> tools/source_fetch.py
#               cw.sh source-fetch --url URL [--sha256 HEX] [--sha256-source URL] [--mirror URL] [--trap-sniff] [--out DIR] [--timeout SEC] [--retries N] | --selftest
#   sweep-verdict batch sweep judge (per-lane result ledgers union-deduped into a GREEN/EXCEPTION/MISSING verdict table; expected-red interlock with baselinediff semantics; shared-append ledgers are the anti-pattern it exists to prevent) -> tools/sweep_verdict.py
#               cw.sh sweep-verdict --lanes DIR [--expected-red FILE] [--out FILE] | --selftest
#   release-chain release chain planner (issue body -> GitHub Release per-asset -> Zenodo deposit, three gated layers; dry-run by default, publish needs --confirm-publish; URLs and DOIs are taken verbatim from service responses) -> tools/release_chain.py
#               cw.sh release-chain --issue N --release-title T --assets DIR [--zenodo-meta FILE] [--repo OWNER/NAME] [--stage 1|2|3|4] [--dry-run] [--confirm-publish] | --selftest
#   claim-watch conclusion-level claim watch (the eight RH signals + three NS/Euler triggers from the seed config; machine-readable status endpoints; heartbeat silent-death and unverifiable registration; append-only actor-namespaced round ledger; live face) -> tools/claim_watch.py
#               cw.sh claim-watch --config FILE [--round-label L] [--ledger FILE] [--actor A] | --offline-selftest
#   axiom-sweep per-theorem Lean axiom-closure classifier (#print axioms via the target's own lake env; CLEAN / BENIGN-STANDARD trio / SORRY-ALARM / CUSTOM-AXIOM-ALARM / PRIVATE-COVERED / UNPARSED; closure snapshot plus baseline diff_alarm) -> tools/lean_axiom_sweep.py
#               cw.sh axiom-sweep --root FILE|DIR [--json OUT] [--snapshot OUT] [--baseline SNAP] [--allow-axiom NAME]... | --selftest
#   numeric-probe numerical claim verifier (stdlib exact arithmetic executes rational-bound and interval-containment claims; transcendental plans stay honestly PLANNED) -> tools/numeric_probe.py
#               cw.sh numeric-probe --claim FILE [--out FILE] | --selftest
#   prm-ledger  PRM calibration ledger face (append/read/state over docs/prm-calibration-ledger.jsonl; schema rocqwash-prm-ledger/1, idempotent seen set, append-only) -> tools/prm_ledger.py
#               cw.sh prm-ledger [--append ROW.json] [--read] [--state] [--domain NAME] [--ledger FILE] | --selftest
#   prm-pack  PRM evidence-pack packer face (pack-spec json to schema pack; --spec-dir batch face) -> tools/prm_pack.py
#               cw.sh prm-pack --spec FILE [--spec-dir DIR] [--out FILE] [--rubric-ver VER] | --selftest
#   prm-route  PRM routing face (deterministic verdict/grade/confidence to route row) -> tools/prm_route.py
#               cw.sh prm-route [--verdict {MATCH,MISMATCH,INSUFFICIENT}] [--grade {G1,G2,G3}] [--confidence {HIGH,MED,LOW}] [--out FILE] | --selftest
#   prm-score  PRM calibration scorer face (rows json array to calibration score json) -> tools/prm_score.py
#               cw.sh prm-score --rows FILE [--out FILE] | --selftest
#   verify-prm-install  one-shot install verifier for the PRM faces (four-face selftest battery plus MANIFEST md5 comparison) -> tools/verify_prm_install.py
#               cw.sh verify-prm-install [--faces-dir DIR] [--manifest FILE] | --selftest
#   prm-gt-backfill  PRM ground-truth backfill face (byte-surgical single-token replacement of the ground_truth null token with the typed GT object; JSON round-trip verified, forecast subtree zero-touch, md5 re-pin; the standardized GT backfill the R-PRM-1.5 rubric mandates) -> tools/prm_gt_backfill.py
#               cw.sh prm-gt-backfill --prereg FILE --gt FILE --out FILE | --selftest
#   prm-vocab-bridge  PRM route-to-ledger vocabulary bridge (MATCH/MISMATCH/INSUFFICIENT auto-translated to admitted/not-admitted/pending with the mapping logged, zero silent rewording; the ZT22/ZT38 first-shot refusal cure) -> tools/prm_vocab_bridge.py
#               cw.sh prm-vocab-bridge --route {MATCH,MISMATCH,INSUFFICIENT} [--grade {G1,G2,G3}] | --selftest
#   prm-mirror-census  PRM mirror-face census pre-flight (eight expected faces present/absent tri-state report with per-face md5; absence known at wave start, not discovered mid-wave) -> tools/prm_mirror_census.py
#               cw.sh prm-mirror-census --dir DIR [--verbose] | --selftest
#   statement-coq-gate  Coq/Rocq statement-face grammar gate (Theorem/Lemma/Corollary/Proposition/Definition statement extraction from .v files plus the toy-proof scan; the ZB31 statement-probes 12/12 UNPARSEABLE cure) -> tools/statement_coq_gate.py
#               cw.sh statement-coq-gate --file FILE [--verbose] | --selftest
#   ci-knowledge-validate knowledge-intake gate: validate a ci-knowledge.json update against the schema, the anchor forms, the S07 crosswalk references, the phase vocabulary, and the anchor ledger (schema rocqwash-ci-knowledge-validate/1; findings are data, pass/fail travels in the report's ok field) -> tools/ci_knowledge_validate.py
#               cw.sh ci-knowledge-validate [--knowledge FILE] [--crosswalk FILE] [--phases FILE] [--anchor-ledger FILE] [--out FILE] | --selftest
#   count-faces-gen count-face derivation source (generate / verify / apply; count_guard is the check-only gate) -> tools/count_faces_gen.py
#               cw.sh count-faces-gen [--repo DIR] [--print] [--apply] [--json OUT] | --selftest
#   prm-ci-knowledge CI knowledge query face (symptom/phase -> constraints, gates, techniques, fixes) -> tools/prm_ci_knowledge.py
#               cw.sh prm-ci-knowledge --symptom TEXT [--phase PH00-PH05] [--gate NAME] [--id ID] [--limit N] [--out FILE] [--knowledge FILE] | --selftest
#   skill-query query skill manifests (paths-not-contents, verbatim slices, read-time md5) -> tools/skill_query.py
#               cw.sh skill-query [--selftest] {list,query,batch,selftest} ...
#   statement-identity two-face statement identity prober (claimed vs proven normalization, three-seam classification, uncast-region matrix) -> tools/statement_identity.py
#               cw.sh statement-identity --claimed FILE --proven FILE [--out FILE] | --selftest
#   capability-index capability index reader (full and summary modes plus single-tool query over the census masters; summary exists because the full index overran harness response caps) -> tools/capability_index.py
#               cw.sh capability-index [--mode full|summary] [--tool NAME] | --selftest
#   axiom-audit Coq-side axiom audit (fixture-corpus census per coqc engine; declared axioms with file/line/form, reverse map to introducing files, platform grades classical/funext/stdlib; live engine required, unconfigured skips honestly) -> tools/axiom_audit.py

#               cw.sh axiom-audit census --repo DIR [--json OUT] | --selftest

#   vacgen-coq Coq-side statement ingestion and probe-cast planner (Rocq vernacular extraction, premise/conclusion split, data-driven taxonomy rows, Coq-L3 coverage metric; ticket 14 work stream 1; zero network zero compile) -> tools/vacgen_coq.py

#               cw.sh vacgen-coq --from-v FILE|DIR [--taxonomy FILE] [--out DIR] [--limit N] | --selftest

#   flaky-guard flaky quarantine guard, repair class E2-3 (detect classifies each red case by an isolation probe: suite-red + alone-green = order-dependent, red in both contexts = content red that stays visible; --move quarantines into tests/advisory_roster.txt so the default suite drops it with a loud ADVISORY-OUT and the CI flaky-watch lane keeps observing it; scope-checked against tools/repair_scope.py, budget-capped at 2 per class per branch, ledgered in docs/repair-ledger.jsonl; dry-run by default; --restore needs green-round evidence) -> tools/flaky_guard.py
#               cw.sh flaky-guard --detect --log LOG [--json OUT] [--no-probe] | --probe CASE | --move CASE [--apply] | --restore CASE [--apply] [--green-rounds N] | --status | --selftest
#   repair-scope shared repair-scope exclusion table for the E2 guard family (frozen LEDGER8/CHECKERS rows read at runtime from certify/frozen8.py, the append-only ledger document, the frozen directory families; per-class writable faces + budget registry; the single source every repair guard imports) -> tools/repair_scope.py
#               cw.sh repair-scope --check PATH... | --classes | --selftest
#   roster-resync  roster count drift guard, repair class E2-2 (the run_tests.sh CASES roster is the only count authority; the doc_lint count lines of tests/README.md + README.md are re-derived one-way from it and the drifted digits are synced in place; the roster file is never written; scope-checked against tools/repair_scope.py, budget-capped at 2 per class per branch, every repaired line ledgered in docs/repair-ledger.jsonl; dry-run by default) -> tools/roster_resync.py
#               cw.sh roster-resync [--repo DIR] [--apply] [--ledger P] [--json OUT] | --selftest
#   scheduler-lite  TODO-SEAT threshold trigger planner for the jargon tier-B auto gear (gap feed ledger + vacgen reports through tools/gap_cluster.py plus the round cadence of docs/round-ledger.jsonl; verdict quiet | due | blocked; ignition gated on the EF all-green marker; dry-run by design: zero apply, zero commit, zero network) -> tools/scheduler_lite.py
#               cw.sh scheduler-lite [--gap-ledger P]... [--reports P]... [--rounds P] [--autonomy P] [--state P] [--ef-marker P] [--threshold N] [--interval-seconds N] [--now-utc ISO8601Z] [--out F] [--json] | --selftest
#   auto-merge  X5 auto-merge gate judge plus safety rail (six-verdict mergeability enum merge-ok / hold-red / hold-conflict / already-landed / superseded-landed-elsewhere / escalate-unknown over caller-gathered facts; the five-sample calibration set S-1..S-5 pinned; rail = supply/* head-branch whitelist + daily budget cap 3 + append-only merge ledger + the post-merge red revert arc; zero network, dry run by default) -> tools/auto_merge.py
#               cw.sh auto-merge --facts F [--head-branch BR] [--allow-prefix P] [--daily-cap N] [--ledger P] [--merge-sha SHA] [--post-merge {green,transient,content,unrecognized}] [--apply] [--json OUT] | --selftest
#   jargon-map-sync  jargon map sync, md table to seed JSON (the detector map curated superset absorbed into the apply map; single-form admission: parenthetical annotations stripped, em-dash cells land as rewrite_or_delete, slash alternations and the six note-guard markers rejected; existing entries preserved with their id/exempts/cross_track_note; exact count label; plan zero-write default, --apply writes the map) -> tools/jargon_map_sync.py
#               cw.sh jargon-map-sync [--md P] [--map P] [--json P] | --apply | --selftest
#   repair-weekly  repair-outcome ledger weekly distribution face, repair class E6 (aggregates docs/repair-ledger.jsonl into the ISO-week per-red outcome census plus the class/ticket distributions; read-only over the ledger, --out/--json are the only write faces; --record appends one per-red rocqwash-repair-ledger/2 row under the enforced vocabulary, --apply required) -> tools/repair_weekly.py
#               cw.sh repair-weekly [--ledger P] [--date YYYY-MM-DD] [--out FILE] [--json P] | --record --class CLASS --target T --repair-outcome VALUE [--ticket K] [--evidence-file J] [--reason S] [--apply] | --selftest
#   selfevolve-round  one deterministic mechanical round, cron face (scheduler_lite plan face verdict gate: quiet/blocked = loud data skip, due = the round fires, failure = loud fail-open with no trace; census jargon_apply --plan, then apply, then verify py_compile/bash -n hard gates plus norm_lint/doc_lint advisory, then auto_round commit carrying the plan's scheduling_input trace, then push, then route the CI judge; frozen faces excluded by jargon_apply; zero qualifying fixes = clean no-op pass; apply residue nonzero = fail-loud, no commit) -> tools/selfevolve_round.py
#               cw.sh selfevolve-round [--dry-run]
#   pin-repair  provenance-pin drift repair for the jargon seed map, triage row R15 auto-repair executor (re-signs drifted provenance.sources md5 pins behind the sync tool's zero-write plan IN-SYNC verdict; --plan writes nothing, --apply touches only md5 values and re-runs the seeds suite, red verify rolls back to the pre-apply bytes; not-IN-SYNC exits without touching the seed) -> tools/pin_repair.py
#               cw.sh pin-repair --selftest | --plan | --apply [--seed P]
#   learning-feedback  scheduling feedback face over the three standing ledgers (round ledger, round state, experience ledger read-only; casts schema rocqwash.scheduling-feedback/1 into docs/scheduling-feedback.json: the auto versus human-approved round split, the approval rate, the per-class breakdown, and the four-state repair outcome tally; missing or corrupt inputs land in the errors field, never guessed) -> tools/learning_feedback.py
#               cw.sh learning-feedback [--selftest]
#   b-gate  B-level generalization threshold audit over the round records (3 instances, each grounded in at least 1 executed round; per-class instance and round counts, a per-class readiness verdict, and an explicit gap list into docs/b-gate-audit.json, schema rocqwash.b-gate-audit/1; counts are measured from the records, never inflated) -> tools/b_gate_audit.py
#               cw.sh b-gate [--selftest]
#   tree-audit  read-only tree health audit over .lean/.v source trees (one JSON-line census: totals, declarations, the unsound-feature sweep, comment faces, per-directory and largest-file tables, import roots; byte-literal counting calibrated to the census oracle; zero subprocess, zero network, zero tree writes) -> tools/tree_audit.py
#               cw.sh tree-audit --root DIR [--json OUT] | --selftest
#   pipeline-lite  gap-to-admission pipeline executor, D2-2 data layer (scheduler_lite plan verdict imported, never re-derived; gap_cluster clusters transformed to row_render gap rows with the layer-law policyPrecheckRef stamped; emit packet then ingest a backfill into a draft whose rows enter at tenpointVerdict PENDING; quiet and blocked write nothing; pending-backfill and pending-human stops are data; code-layer faces (ten-point verdicts, taxonomy row integration, apply pass, auto_round commit and approve) stay human-gated and are never composed; b-gate audit counter carried read-only; zero network) -> tools/pipeline_lite.py
#               cw.sh pipeline-lite [--plan F] [--gap-ledger P]... [--reports P]... [--rounds P] [--autonomy P] [--state P] [--ef-marker P] [--threshold N] [--interval-seconds N] [--now-utc ISO8601Z] [--gap-out F] [--render-gaps F] [--packet-out F] [--backfill F] [--draft-out F] [--b-gate-audit P] [--policy-ref S] [--stop-at {data,human}] [--json] | --selftest
#   anchor-guard  anchor and certificate guard for one module directory (manifest validation V1-V10, module compile tri-classification in a private temp workdir, coqchk -o kernel recheck baseline, per-anchor probe face over vm_compute checks plus Print Assumptions, mutation kill matrix over the manifest's copied defect rows: a certificate that kills zero mutants is VACUOUS and red, a non-hold baseline is an unanchored anchor, module compile-broken is red; manifest copies its mutant rows from tools/mutants-v1.json, the guard never loads the library; env-gated, rc 111 honest skip; zero repository writes) -> tools/anchor_guard.py
#               cw.sh anchor-guard --repo DIR --manifest FILE [--out DIR] [--rocq BIN] [--coqchk BIN] [--timeout SEC] [--keep] | --selftest
#   attest-join   side-by-side join of the cw.attest/v1 module archive and the rocqwash.b-axiom-audit/1 axiom-audit report (juxtaposition on the exact module key, never an equality check: the two hash faces are different objects - compiled .vo bytes vs source bytes - so rows record both verbatim; keys land in matched / matched_local / unmatched sides, a missing side is a loud absent-side face, --basename-fallback relaxes the exact-key join; zero network, read-only) -> tools/attest_join.py
#                 cw.sh attest-join [--attest F] [--report F] [--out F] [--basename-fallback] | --selftest
#   count-guard   six-face roster count reconciler (check-only: R1 tools count / R2 tree face / R3 MCP roster pair and docs/mcp.md tokens / R4 cw.sh route face / R5 routed-target face / R6 census declared-lag, rc-neutral by design; re-derives every standing tool-count face from its sources and fails loudly on cross-face inequality with both file:line faces and both values named - repair by token-swap; rc 0 all green, 1 drift, 2 missing-face) -> tools/count_guard.py
#                 cw.sh count-guard [--repo DIR] [--json F] | --selftest
#   lean-parity-crosswalk  the Lean/Rocq axiom parity crosswalk engine (both parent tools' frozen vectors crosswalked row by row on the five mirror proposition keys clean / classical / funext / custom / sorry; the mapping is axiom_audit.LEAN_PARITY_ROWS verbatim, the Admitted <-> sorryAx mirror rule design-frozen; compile/Lean-engine gated legs honestly SKIP; schema rocqwash.parity.lean-census/1) -> tools/lean_parity_crosswalk.py
#                 cw.sh lean-parity-crosswalk [--fixtures DIR] [--rocq-face] [--lean-face] [--rocq BIN] [--lean-sweep-json F] [--census-json F] [--snapshot F] [--baseline F] [--json F] | --selftest
#   mutant-manifest  anchor_guard manifest skeleton generator (the deterministic bridge from the frozen mutation library tools/mutants-v1.json, schema rocqwash.mutants/1, to a rocqwash.anchor/1 draft: selected mutant rows copied verbatim - never re-derived, never mechanically narrowed - the anchors array deliberately empty because anchor_guard rejects an empty anchors array by rule, so the skeleton is judgeable-by-design only after authoring; the authoring checklist prints loudly on stdout; --families selects rows by exact id, unknown id = fail-loud rc 2; sorted keys, double-run byte-identical; zero network, zero toolchain) -> tools/mutant_manifest.py
#                 cw.sh mutant-manifest --library F --module NAME.v [--families ID,ID] [--out F] | --selftest
#   coqtop-batch  batch statement feed through coqtop with per-statement error classification (one stdin-fed session chunks on the toplevel prompt markers Rocq < / legacy Coq < ; nested proof prompts never split a chunk; every error lands at once with statement attribution - the interactive-batch face beside probe_engine's single-error compile face; binary resolves flag > ROCWASH_COQTOP > honest skip rc 111; zero network) -> tools/coqtop_batch.py
#                 cw.sh coqtop-batch --input FILE [--coqtop BIN] [--timeout SEC] [--json F] | --selftest
#   qed-cost-lint  candidate Qed-cost lint over Proof..Qed blocks (the source face of the three-source design volume docs/qed-cost-lint-design-20261126.md: long non-fast blocks surface as candidates, fast-closure blocks demote, report-only by default with --gate adding rc semantics; the kernel slow-path grind is a recorded blind spot - the coqc -time log face is the follow-up ticket; zero toolchain, zero network) -> tools/qed_cost_lint.py
#                 cw.sh qed-cost-lint --file F.v | --tree DIR [--threshold N] [--gate] [--json F] | --selftest
#   require-rewire  module-retirement rewiring orchestrator (given a retirement plan - module M retires onto successor S - scans a .v tree for every Require face referencing M via the three wash_shape-anchored line shapes (From Stdlib / From <dir> / bare, each with optional Import/Export), classifies Import vs Export per consumer, and emits a wash_engine-compatible patch ledger (tag/old/new/expect, the exact-string count-asserted form) so the standing engine applies the rewiring itself - the orchestrator plans, wash/wash_engine.py executes; the standalone --verify closure face fails loud on any surviving M reference, rc 0 clean / 1 survivors, and never requires the successor; the successor's drop-in compatibility is a plan authoring obligation (the anchor_guard independence-note precedent); deterministic: sorted consumers, double-run byte-identical; zero network, zero toolchain) -> tools/require_rewire.py
#                 cw.sh require-rewire --tree DIR --retire M --successor S [--out F] | --plan FILE [same flags] | --tree DIR --retire M --verify [--out F] | --selftest
#   independence-screener  name-level independence screening over an anchor manifest against the mutant defect library (the mechanical first-pass face of the authoring obligation mutants-v1.json records and anchor_guard honestly leaves as future work beyond V7's non-emptiness: extracts each mutant's site identifiers from its regex-source pattern/replacement fields - a composed site name appears there as regex fragments, rsT_ / recipQ - and each anchor's independent_derivation tokens, and flags every underscore-part intersection (parts >= 3) as a collision, the VACUOUS-certificate risk shape; prose can never false-positive because a part counts only when it equals a real library fragment part, generic-name hits are listed as data for review; no-name rows (the CONST-001 numeric shape) are recorded, never judged; screening is not proof - the report records the library independence_note verbatim and states the obligation stays with review; zero network, zero toolchain) -> tools/independence_screener.py
#                 cw.sh independence-screener --manifest FILE --library FILE [--out F] | --selftest
#   census-rescan  AST word-face census re-scan generator (the in-repo reproduction face of the census lane: the standing docs/census-tools.json was produced by a lane-side one-off absent from the repository, so this tool re-produces records under its own documented v1 rules - file facts, main guard, docstring head truncation at 600, argparse capture, import buckets incl. guarded conditionals, network classification with the git-bridge subset, skip-face token vocabulary, selftest flag vs token face, invocation reconstruction - and --merge appends the missing tools to the standing census with the old rows preserved verbatim and meta.rescan_generation recording the split: mixed-generation lineage is data, never passed off as one method; deterministic sorted rows, double-run byte-identical; zero network, zero subprocess on the scan face) -> tools/census_rescan.py
#                 cw.sh census-rescan --repo DIR [--tools DIR] [--only NAME,NAME] [--stand FILE] [--merge] [--out F] | --selftest
#   manifest-repin  skill-manifest md5 repin (after docs/skill-sources/<id>/SKILL.md is edited, the pinned md5 in docs/skill-manifests/<id>.json goes stale and skill_query serves MANIFEST-STALE rc 4 fail-loud at every read - this tool recomputes the source md5 (and the byte size when the manifest carries the field) and writes the pin back in one step, then verifies the coupling by spawning tools/skill_query.py selftest against the manifest root; a pin writer ONLY - section/behavioral-line/header-line anchors are curation data it never re-derives, and when an edit moved lines the verify leg surfaces the anchor drift loudly (rc 7, the repinned pin STANDS on disk) so a human curation pass is required; defaults derive from this script's own location (repo root = the parent of tools/), never a machine-pinned absolute path; exit 0 repinned or already pinned, 2 usage, 3 manifest missing, 4 source missing or unreadable, 5 manifest unparsable / no skill_id / id mismatch, 6 manifest write failed, 7 verify red - skill_query selftest nonzero; zero network) -> tools/manifest_repin.py
#                 cw.sh manifest-repin repin <id> [--repo-root DIR] [--manifest-dir DIR] [--sources-dir DIR] [--no-verify] [--dry-run] [--verify-tool PATH] | status [--manifest-dir DIR] | selftest | --selftest
#   capability-ratchet  the nine-metric capability ratchet (append-only capability readings that only roll forward: four capability-carrier metrics (triage classes, regression vectors, taxonomy rows, cure patterns) plus five mechanism metrics (MCP roster, selftest vectors, repair action rate, B-gate ready classes, calibration agreement rate) are re-derived from their source accounts at every run, never hand-filled; unmeasured is null, never 0; --measure derives fresh readings, --gate judges against a --baseline (below rc 1), --compare validates the whole ledger chain against fresh readings, --append lands exactly one chain-linked snapshot line and is the only write face; --selftest is an offline vector group, repository-write-free; zero network) -> tools/capability_ratchet.py
#                 cw.sh capability-ratchet [--repo DIR] [--measure [--json [PATH]]] [--gate --baseline FILE] [--compare FILE] [--append FILE [--allow-dirty-anchor]] [--from-sha SHA] | --selftest
#   repo-sync-status  local repository sync offset reader (the staleness face a remote consumer checks before trusting this checkout: how far HEAD is ahead of and behind the last fetched origin/main, with head_sha, tag, origin_sha, and the up_to_date verdict, every field a {value, basis} pair; zero network - the origin side is the last fetched ref, never a live remote query; an unmeasurable offset is exit 9 with the reason, never a guessed zero) -> tools/repo_sync_status.py
#                 cw.sh repo-sync-status [--repo DIR] [--json OUT] | --selftest
#   usage-audit  sticky-consumption auditor (the receipt/workflow markdown consumption audit under the dispatch protocol's three execution laws: every mcp__rocqwash__<face> word-face hit extracted with file:line evidence, the law-2 registration sections counted, every hit classified against the live roster (the mcp_server.py TOOL_SPECS AST joined with docs/census-tools.json), the frozen five-scenario coverage table, and the stickiness four propositions; unknown faces, stale scenario names, and unreadable files are loud RED rows; zero network) -> tools/usage_audit.py
#                 cw.sh usage-audit --scan PATH [--repo DIR] [--json OUT] | --selftest
#   net-diag  network self-diagnosis with controlled repair (three probe lanes - git direct with the real insteadOf table read first, api candidate pool, browser via the host stack - resolved to one typed verdict family from the rocqwash-net-ops discriminant table: healthy / dead-pin / bridge-hijacked / probe-masked / deep-window; prescribe is the offline decision tree from a symptom family to a prescription (self-healing families carry net_repin steps); pool probes the candidate table hot/cold; repin performs the controlled repair (hosts pin, git http.curloptResolve set/unset, dns flush) with one audit JSONL line per action under env ROCWASH_NET_LOG; the MCP face is net-gated server-side per the ROCQWASH_MCP_ALLOW_NET convention; --selftest and prescribe are zero network and zero real-file) -> tools/net_diag.py
#                 cw.sh net-diag --action diagnose|prescribe|pool|repin [--symptom FAMILY] [--host HOSTNAME] [--target-ip IP] [--confirm-ip IP] [--pool IP,IP,..] [--unset-pin] [--skip-flush] [--json OUT] | --selftest
#   solve-check  SOLVE entry-gate checker and draft-card minter (one mechanical pre-triage pass over a SOLVE report (the solution-first board comment exported as markdown, format draft v1 20261130) before the coordinator spends a human triage minute on it; five checks in the draft's order: C1 seven-field completeness (every missing field listed item by item), C2 evidence-section command word-faces, C3 distillation face names against the live roster (an unknown face is a red row naming it; the declared cap is 0-3 faces), C4 fix-section physical evidence, any one leg suffices (a commit sha verified by local git cat-file, or a file-list token existing on disk, or the only network leg - a GitHub PR URL reachability probe riding --pr-net AND the standing ROCQWASH_MCP_ALLOW_NET gate, default deny), C5 fuzzy duplicate title against the ENG cards and the promote-inbox candidates (a hit is a reminder row, never a rejection); --emit-card drafts an ENG-<slug>.md skeleton into the caller-named directory and never writes into the canon experience/ set; zero network by default) -> tools/solve_check.py
#                 cw.sh solve-check --report PATH [--repo DIR] [--emit-card DIR] [--json OUT] [--pr-net] | --selftest
#   change-card-gen  CHANGE card generator and VERSIONS.json refresher (one mechanical change-record generation over the working repository: the commit range from the previous docs/VERSIONS.json anchor sha to HEAD plus the word-face roster and census deltas between the anchor tree and the working tree, rendered as one bilingual CHANGE card (CHANGE-<sha12>.md, a Chinese canon section and an English mirror section, face additions/removals, BREAKING markers on removed faces, and the migration guidance) and one refreshed docs/VERSIONS.json (the new anchor sha, the roster count and list, the breaking list, the change-card link); every field is measured from git and the word faces, nothing is invented - an unmeasurable input exits 9 with the reason; zero network) -> tools/change_card_gen.py
#                 cw.sh change-card-gen [--repo DIR] [--anchor-sha SHA] [--out-dir DIR] [--json OUT] | --selftest
#   repo-sync-apply  repository alignment executor: check / apply / verify (check is the net-gated measurement: git fetch with the ghproxy fallback transport per the pushci convention, then the offset object {current, latest, behind, newFaces} - any network failure answers the typed NET-BLOCKED object with zero side effects; apply is the controlled fast-forward pull behind the server-side elicitation gate (identifier target_sha verbatim) with the three typed pre-refusals DIVERGED / DIRTY-TREE / NET-BLOCKED, then the credential gate bash tests/run_tests.sh under ROCWASH_SYNC_TEST_TIMEOUT (default 900 s) with the automatic reset --hard rollback on any gate red or timeout; verify is the post-restart re-check: the server selftest plus count_guard; every outcome one append-only JSONL audit line at ROCWASH_APPLY_LOG; zero network without the ROCWASH_MCP_ALLOW_NET opt-in) -> tools/repo_sync_apply.py
#                 cw.sh repo-sync-apply --mode check|apply|verify [--repo DIR] [--target-sha SHA] [--json OUT] | --selftest
#   skill-mirror-sync  skill-canon to distribution-mirror sync (copies the in-repo skill canon (skills/) onto the distribution mirrors so every canon skill lands registry-eligible in the ZCode skill loader, which registers a skill only when SKILL.md frontmatter carries the standard description key (the measured silent-drop case: the two sticky entries shipped only descriptionZh/descriptionEn); when the key is absent it is synthesized deterministically on the MIRROR side from the descriptionEn block (descriptionZh fallback), folded to one line and truncated at a word boundary near 400 characters; the canon tree stays read-only, writes land under the mirror roots only; --verify is the read-only three-way md5 assertion form; idempotent; zero network) -> tools/skill_mirror_sync.py
#                 cw.sh skill-mirror-sync [--verify] [--canon DIR] [--mirror DIR]... [--json OUT] | --selftest
#   mcp-shadow-client  shadow-server MCP client, fresh spawn per call (makes the repository tool faces callable immediately after an alignment lands, without reconnecting the platform-hosted MCP session: copies tools/mcp_server.py as it sits on disk right now into a patched shadow copy, spawns it as a fresh stdio JSON-RPC 2.0 server (a fresh process loads the fresh roster), walks initialize -> tools/call, auto-releases the elicitation gate (confirm_token plus confirm_identifier set to the identifierParam value verbatim), prints one JSON result line; --selftest runs the frozen vector group in-process; exit 0 call answered (isError carried as data), 9 spawn/protocol failure; zero writes outside the shadow-copy directory; zero network faces) -> tools/mcp_shadow_client.py
#                 cw.sh mcp-shadow-client <tool> [--args JSON] [--json-out P] [--allow-net] | --selftest
#   help        this help (help <tool> = the tool's one-line usage hint)
#
# Routing contract:
#   1. All paths resolve relative to the repository root (ROOT derives from this script's own directory); zero hardcoded absolute paths, so the repository can be relocated freely.
#   2. Arguments and exit codes pass through 1:1 (direct exec, fail-loud, never rewritten); same contract as cli/rocqwash.
#   3. Exit codes: 0=pass; 2=unknown tool; 9=target script missing; anything else follows each tool's own convention and passes through (per-tool conventions: --help/--selftest=0; argparse usage errors / FAIL-LOUD assertion failures=2; missing target files=9).
#      (pushci) verdict seal: success/dry-run=0; heal-exhausted/unstable/toolchain=1; fix-content/gate4-block=2; 9=target missing.
#      (v37 trio) same shape: 0=green / inspection complete / unclogged; 1=data-side incomplete (shaping partial / plan-miss; wall / rounds-exhausted — a failing result is data, not a tool failure, reported loudly on stdout); 2=usage error; 9=missing / fail-loud.
#      (cw-doctor) same shape: 0=healthy (aggregate score >= 90); 1=degraded (a failing result is data, not a tool failure, reported loudly on stdout); 2=usage error; 9=missing / fail-loud.
#      (doc-lint) same shape: 0=consistent (all three checks drift-free); 1=drift (a check drifted; a failing result is data, not a tool failure, reported loudly on stdout); 2=usage error (--help-cap<1); 9=missing (required input absent / a failing or timed-out tool --help run, fail-loud).
#      (baseline-diff) same shape: 0=improved/stable (failing blocks fewer or equal); 1=degraded/incomparable (failing blocks increased, or an honest refusal on a changed candidate set; a failing result is data, not a tool failure, reported loudly on stdout); 2=usage error / malformed input (schema mismatch / ledger self-consistency broken); 9=path missing.
#      (route) same shape: 0=processing complete (a failing result is data, not a tool failure; a dispatched rc!=0 / timeout / dedup skip is recorded without touching the exit code); 2=usage error (--param guard / --dry-run tier mismatch / negative --cooldown); 9=missing input (event file absent / missing fields listed item by item / unresolvable parameter / metacharacter refused at construction / malformed state refused).
#      (audit) same shape: 0=report emitted (findings are data; count>0 still exits 0, reported loudly on stdout); 2=usage error (parameter mismatch / no input surface / only one of the two books given); 9=missing input (book files / git show / live-src / anchor-src absent).
#      (registry-fix) same shape: 0=dry-run report emitted, or --apply written plus all three assertions passed; 2=usage error (schema mismatch / missing fix_plan / same-parameter breach / entry key missing / AssertBlast assertion failure — the report carries evidence after a rollback); 9=missing input (audit JSON / the two books / the audit tool / anchor-src directory absent).
#      (norm-lint) same shape: 0=accounted (report-only: findings are data, the exit code never escalates on them); 1=selftest red (an assertion in the five selftest vectors failed); 2=usage error (no scan face / both --tree and --file / --gate or --strict reserved / negative --cjk-threshold); 9=missing input (tree or file absent / jargon map unreadable / CJK whitelist unreadable).
#      (registry-regen) same shape: 0=draft produced (BLOCK pieces are data, reported loudly); 1=selftest red; 2=usage error (apply without out / empty pieces / negative seq) or assertion failure (key collision / new anchor-text collision / dependency cycle / entity ambiguity / entity-blob divergence / write integrity - failure means zero writes); 9=missing input (repo / ref / book / anchor-src directory absent, coqdep absent when selected).
#      (contrib-intake) same shape: 0=verdict issued (a BLOCK verdict is data, reported loudly; gates never short-circuit); 1=instrument failure (no verdict can be issued); 2=usage error; 9=missing input (face path absent / ref unresolvable / instrument missing).
#   4. bash 3.2 compatible (no associative arrays, no bash-4+ features); the routing layer is read-only and itself writes nothing.
# Coverage note: cli/rocqwash routes the pre-v29 modules (scan/names/ wash/verify/seam/certify/watch); the v29-v32 tools, the v35-v39 five tools (doctor/net-probe/triage/union/pushci), the v37 trio (cw_sentinel/wash_shape/unclog) and the v38 aggregate doctor (cw_doctor) live in module directories holding several generic entries each, where the auto-router's ambiguity guard (exit 4) deliberately declines to guess; this entry fills the gap by explicit tool name, so the two entries are complementary.
#

set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() { cat <<'EOF'
cw.sh — unified entry for the rocqwash tool suite (102 tools · bash 3.2 compatible)
(zh transition note: this help is English-first; the full original Chinese quick reference is archived in README-cw.zh.md)

Usage: bash cw.sh <tool> [args...]

Tools:
  scan4       token-level qualified-identifier census -> scan/scan_v4_token.py
              cw.sh scan4 --file <f.v> [--json out.json] [--ids S] [--text]
  cure        consumer-cure canonical pack (dry-run by default) -> wash/cure_applier.py
              cw.sh cure --file <f.v> [--pack P] [--only IDS] [--json out] [--apply]
  probe       batch closure-compatibility probe engine -> wash/probe_engine.py
              cw.sh probe --candidates <tsv> --src DIR --world DIR --out ledger.json [--fresh]
  chain       multi-ledger merge chain-root graph -> tools/chain_graph.py
              cw.sh chain <ledger.json...> [--json out] [--md out] [--top N]
  sync-ledger probe-ledger x status-ledger merge sync -> tools/ledger_sync.py
              cw.sh sync-ledger --probe <json> --ledger <tsv> --out <tsv> [--report r.json]
  erasure     extraction erasure-position classification advisor -> verify/erasure_classifier.py
              cw.sh erasure --mli <f.mli> [--json scan.json] [--resolve N1,N2] [--md-out f.md]
  dual-scan   dual-scanner cross-check driver -> scan/dual_scan.py
              cw.sh dual-scan --dir DIR | --file <f.v> [--out report.json]
  doctor      dyld toolchain-breakage diagnostics (diagnose only + restore advice; never executes)
                                                   -> tools/toolchain_dyld_doctor.py
              cw.sh doctor [--worker PATH] [--donor DIR] [--json out.json] [--smoke --coqc PATH]
  net-probe   network-window probe (double-probe stable window; a single probe never authorizes emission) -> tools/net_probe.py
              cw.sh net-probe [--endpoints URL,..] [--rounds N] [--interval S] [--stable-window] [--json out]
  triage      CI red-run triage (five families + green-run classification spectrum) -> tools/ci_triage.py
              cw.sh triage --repo ORG/REPO --run ID [--logs] | --offline JOBS.json [--json out]
  union       registry union surgery (dry-run by default) -> tools/registry_union.py
              cw.sh union --base B --main M --branch X --kind order [--out o --apply] | --git REPO --ref-*
  pushci      push-CI one-shot pipeline (emission gate -> push -> watch -> heal -> verdict +- merge)
                                                   -> tools/pushci.py
              cw.sh pushci --repo-path DIR --branch B [--pre-scan-gate4] [--merge] [--max-heal N] [--json out] [--dry-run]
  sentinel    real-time watch sentinel (three signal sources -> JSONL event stream; once/loop dual mode)
                                                   -> tools/cw_sentinel.py
              cw.sh sentinel --once | --loop [--interval S] [--watch-repo ORG/REPO [--branch B]...] [--watch-ledgers DIR] [--watch-buildlog FILE] [--state-file F] [--emit F] [--on-red 'CMD'] [--on-red-preset NAME]... [--on-red-arg K=V] [--injector F] [--json out]
  wash-shape  canonical five-pass shaping pipeline (lexical/token/header/EOL/anchor; plan writes nothing by default)
                                                   -> tools/wash_shape.py
              cw.sh wash-shape --file A.v [--file B.v...] | --dir TREE [--only KINDS] [--apply] [--header-map M] [--header-map-preset NAME] [--anchor-src DIR] [--json OUT] [--loop --interval S --events F] [--injector SCEN.json]
  unclog      blockage-unclogging closed loop (probe collection -> chain-root pick -> cure application -> re-check -> verdict; dry-run by default)
                                                   -> tools/unclog.py
              cw.sh unclog --src DIR --world DIR [--candidates TSV | --chain-ledgers JSON...] [--apply] [--audit] [--probe-parallel K] [--rounds N] [--json out] [--events F] [--loop --interval S] [--injector DIR]
  cw-doctor   aggregate health check, four domains (environment/network/registry/clogs -> health score + advice; diagnosis only)
                                                   -> tools/cw_doctor.py
              cw.sh cw-doctor [--json out.json] [--registry PATH] [--src DIR --sample N] [--injector DIR]
  doc-lint    docs-to-implementation consistency linter, three checks (tool table / counts / flags; verdict consistent|drift)
                                                   -> tools/doc_lint.py
              cw.sh doc-lint [--repo DIR] [--json OUT] [--help-cap N]
  netname-normalize  .v.v double-suffix clean-name normalization (mapping table + --apply rename with md5 verification)
                                                   -> tools/netname_normalize.py
              cw.sh netname-normalize [--dir DIR] [--apply] [--map out.tsv] [--json out]
  select-audit batch-selection auditor (selection list vs order.txt full-table grep dedup + Require-surface audit v6)
                                                   -> tools/select_audit.py
              cw.sh select-audit [--order ORDER] [--select LIST] [--grep RX] [--requires F.v] [--json out]
  baseline-diff clog-baseline differ (two unclog --audit baselines -> added/removed/persistent three lists + four-state verdict; argv order old then new)
                                                   -> tools/baseline_diff.py
              cw.sh baseline-diff OLD.json NEW.json [--json out.json] [--md out.md]
  render-events  sentinel-event JSONL to markdown ledger (three-dimension distribution + per-event table; malformed-line tolerant)
                                                   -> tools/render_events.py
              cw.sh render-events --events F.jsonl [--dir DIR] [--md out.md] [--json out] [--top N]
  dispatch    red-event router (sentinel red events -> action presets; three tiers report-only/suggest/auto)
                                                   -> tools/red_dispatch.py
              cw.sh `dispatch` --event-file <json> [--preset report-only|suggest|auto] [--json OUT] [--state-file F] [--cooldown S] [--repo-path DIR] [--param K=V] [--dry-run]
  audit       registry hygiene auditor (dual-book read-only four-account output + deterministic prescription; --apply does not exist)
                                                   -> tools/registry_audit.py
              cw.sh audit --order ORDER --project _CoqProject | --git REPO --ref REF [--live-src DIR] [--anchor-src DIR] [--fix-plan] [--json out] [--md out]
  registry-fix registry prescription applier (applies audit fix-plan items one by one; dry-run by default)
                                                   -> tools/registry_fix.py
              cw.sh registry-fix --audit-json AUDIT.json --order ORDER.txt --project _CoqProject [--anchor-src DIR] [--json REPORT.json] [--apply] [--work-dir DIR]
  norm-lint   annotation-face normalization linter, report-only first form (header banner + five-field block / jargon mapping-table faces / CJK residue / forbidden classes / header budget; findings are data, the exit code never escalates on them)
                                                   -> tools/norm_lint.py
              cw.sh norm-lint --tree DIR | --file PATH [--jargon-map P] [--cjk-threshold F] [--cjk-whitelist P] [--json P] [--md P]
  registry-regen contribution registration-row regenerator (merge-target books verbatim + canonical #R<seq>-<md5-8> rows tail-appended in dependency order; dry-run by default)
                                                   -> tools/registry_regen.py
              cw.sh registry-regen --base-repo REPO --base-ref REF --contrib-repo REPO --contrib-ref REF --pieces M1,M2,... --anchor-src DIR [--dep-source require|coqdep|registry|auto] [--seq N] [--out DIR] [--apply] [--json P]
  contrib-intake contribution intake inspector (read-only four-gate verdicts over a contribution face vs a base face: registry union dry run / norm lint / gate expectation / lane isolation; gates never short-circuit, BLOCK verdicts are data and the exit code stays 0)
                                                   -> tools/contrib_intake.py
              cw.sh contrib-intake --contrib-repo PATH --contrib-ref REF --base-repo PATH [--base-ref REF] [--paths P1,P2] [--order-path PATH] [--project-path PATH] [--lane-prefix PREFIX] [--jargon-map PATH] [--rocq-cmd CMD] [--json P]
  evolve      autonomous evolution engine v1 (harvest five signal classes from the existing engines -> derive scored candidates -> draft the human-gated next-round task brief; draft-only: never executes a candidate, never writes the repository)
                                                   -> tools/evolve.py
              cw.sh evolve --draft-out PATH [--json P] [--top N] [--baseline P] [--watch-repo ORG/REPO]... [--sentinel-state F] [--suite-ledger F | --suite-now] [--registry-git REPO --registry-ref REF] [--selftest]
  vacgen      Lean vacuity probe skeleton generator (four-account casting, zero compile, pure stdlib; v1 CLI face preserved, v2 flags additive) -> tools/vacgen.py
              cw.sh vacgen --in F [--out DIR] [--toolchain T] [--snapshot S] [--preflight-all] [--taxonomy P] [--force]
  ci-triage   CI red-run triage, alias of triage (same target script) -> tools/ci_triage.py
              cw.sh ci-triage --repo ORG/REPO --run ID [--logs] | --offline JOBS.json [--json out]
  exp-append  experience-ledger appender (schema rocqwash-exp/1, idempotent seen set; the MCP exp_append face) -> tools/exp_port.py
              cw.sh exp-append --tool T --points P [--evidence E] [--batch B] [--id ID]
  baseline-diff-facade  clog-baseline differ, alias of baseline-diff (same target script) -> tools/baseline_diff.py
              cw.sh baseline-diff-facade OLD.json NEW.json [--json out.json] [--md out.md]
  mcp-server  rocqwash MCP stdio server (JSON-RPC 2.0 over stdio; capability true names follow docs/CAPABILITY-INDEX.md) -> tools/mcp_server.py
              cw.sh mcp-server   (stdio transport; drive from an MCP client, not interactively)
  periscope   six-source peripheral-intelligence sweep (sentinel companion window log + judgment draft skeleton; read-only GET) -> tools/periscope.py
              cw.sh periscope --config F [--out DIR] [--rounds N] [--dry-run]
  ai-flavor   AI-wording word-face detection body (36-face battery + separate em-dash battery; hits are data, not errors; word map read-only) -> tools/ai_flavor.py
              cw.sh ai-flavor --file <p> [--json out] | --tree DIR | --selftest
  ai-flavor-apply AI-wording advisory apply face (writes only through the rewrite provider; handoff leg default zero-network; http leg default-deny; zh ban faces never machine-written) -> tools/ai_flavor_apply.py
              cw.sh ai-flavor-apply --file <p> [--json out] [--emit-handoff out.jsonl | --apply-handoff in.jsonl --state p] [--provider handoff|http]
  auto-round  round-ledger admission/rollback/salvage body (auto/gated gear per autonomy.json; append-only ledger; rollback = drift archive then one revert; no reset no force no push) -> tools/auto_round.py
              cw.sh auto-round <command> [--repo-root P] [--autonomy P] [--state P] [--ledger P] [--continue] [--selftest]
  i18n-pipeline zh-en four-linkage i18n pipeline orchestration (P0 policy pre-check / P1 segmenter / P3 four-linkage apply / P6 ledger closure; refusal is a legal exit-0 ledgered outcome) -> tools/i18n_pipeline.py
              cw.sh i18n-pipeline --manifest run.json --stage p0|p1|p3|p6 [--json out] [--selftest]
  i18n-translate model-site layer P2 of the i18n pipeline (handoff emit/ingest default zero-network; http leg optional default-deny; NETRED ledger line per call) -> tools/i18n_translate.py
              cw.sh i18n-translate --segments <p> --emit out.jsonl [--prompts DIR] | --ingest in.jsonl [--provider handoff|http]
  i18n-verify P4 mechanical verify orchestration + P5 human ten-point form face (the engine emits the form and ingests verdicts, never judges) -> tools/i18n_verify.py
              cw.sh i18n-verify --verify-target <p> [--json out] | --emit-tenpoint <target> | --ingest-tenpoint verdicts.json | --selftest
  jargon-apply jargon-to-standard apply face over the 62-entry map (replace entries only; human rows never machine-written; plan zero-write default; apply rescans to residue zero; idempotent) -> tools/jargon_apply.py
              cw.sh jargon-apply --file <p> | --tree DIR [--plan | --apply] [--json out] [--guarded-interactive] [--selftest]
  termbase    read-only terminology thin layer over seeds/termbase/termbase.json (exact-face lookup; schema validation fail-loud; a miss is data, exit 0) -> tools/termbase.py
              cw.sh termbase --lookup <term> [--db <p>] [--json out] | --schema-check | --selftest
  gap-cluster aggregate TODO-SEAT and gap ledger entries into a family-shape-keyed gap ledger (deterministic; byte-identical reruns; zero gaps is data) -> tools/gap_cluster.py
              cw.sh gap-cluster [--ledger P]... [--reports P]... [--out FILE] [--json] | --selftest
  row-render  gap ledger to candidate taxonomy rows through the E4 P2 handoff form (vacgen admission gate; ten-point human gate; a draft is written only on full admission) -> tools/row_render.py
              cw.sh row-render --gaps P --emit OUT.jsonl | --ingest ROWS.jsonl | --check-draft DRAFT.json | --emit-tenpoint | --ingest-tenpoint V.json [--draft-out P] [--vacgen P] [--json]
  calibration-ledger  pair vacgen v2 predicted confidence with the measured compile-leg rc into per-row calibration entries (correlationId; idempotent seen set; row-rot signal face; signals are data) -> tools/calibration_ledger.py
              cw.sh calibration-ledger --report R.json --rc-file RC.json [--leg-map LM.json] [--default-leg NAME] [--ledger P] [--signal-threshold F] [--strict] [--dry-run] | --selftest
  lean-sweep  vacuity probe batch sweep orchestrator (bins, dedups, casts with a zero-compile precheck; the compile leg is a designed SKIP unless --fire and the toolchain probe passes) -> tools/lean_sweep.py
              cw.sh lean-sweep --batches B.json --out DIR [--json F] [--fire] [--lanes N] [--skip-ledgers F]... [--taxonomy FILE] [--bisect-max N] | --selftest
  verdict-diff mechanical judge for sweep ledgers (GREEN/ALERT/BLOCKED/MISSING/SKIPPED-TIERT plus an exception list; ALERT exits 2 stop-work; baseline convergence caliber) -> tools/verdict_diff.py
              cw.sh verdict-diff --results-lane "DIR/results-lane*.tsv" [--expected F | --batches F] [--json F] [--md F] [--baseline OLD.json] | --selftest
  symbiosis-bus  cross-repository experience bus over docs/exp-ledger.jsonl (swap schema rocqwash-symbio/1; import walks the exp_port append face one call per entry; export/status/diff read-only; zero network by design) -> tools/symbiosis_bus.py
              cw.sh symbiosis-bus export --out SWAP.jsonl [--ledger P] [--source-repo NAME] [--anchor HEX] [--dry-run] | import --swap SWAP.jsonl [--ledger P] [--dry-run] | status [--ledger P] [--swap F] | diff --a A --b B
  uplink      external return-package intake gate (verify / intake / pr-prep; md5 mismatch and missing declared members are fail-loud; the intake register row and the caller-named draft are the only writes; zero network by design) -> tools/uplink.py
              cw.sh uplink verify --package P.zip [--digest HEX|SIDECAR] [--manifest M.md5] | intake --package P.zip --source-seat SEAT --landed-ref REF [--digest HEX|SIDECAR] [--manifest M.md5] [--register F] [--dry-run] | pr-prep --package NAME --out DRAFT.md [--register F] [--signature LINE]
  evolution-dashboard  self-evolution dashboard over the three standing accounts (experience ledger + round ledger + vacgen v2 TODO-SEAT reports -> coverageLowerPct curve + rounds conversion + per-run gap thermometer; JSON + markdown faces; absent standing paths are data) -> tools/evolution_dashboard.py
              cw.sh evolution-dashboard [--repo ROOT] [--exp-ledger P] [--rounds P] [--reports P]... [--json-out P] [--md-out P] [--stdout markdown|json] [--selftest]
  bus-feeder  gap-ledger feeder for symbiosis swap packages (rocqwash-symbio/1 in, TODO-SEAT gap rows out; family-shape keyed, idempotent on id and fingerprint; the gap feed ledger is the only write face; zero network by design) -> tools/bus_feeder.py
              cw.sh bus-feeder feed --swap SWAP.jsonl [--ledger P] [--dry-run] | status [--ledger P] [--swap F] | --selftest
  axiom-guard repo-wide axiom guard (every .v compiled and tri-classified: compile-ok / compile-broken debt register / skip-no-toolchain; two-level detection on compile-ok files: per-theorem Print Assumptions census plus the authoritative coqchk -o kernel recheck; Closed zero axioms, empty default whitelist; --strict strict mode: compile-broken and trust-surface alarm files red (default debt, verdict-neutral); --strict-exclude strict-gate scope entry (repeatable): under --strict a file under it contributes no red of any kind and is named in the report's strict_excluded face, trust-surface alarms never excludable, inert without --strict; env-gated, rc 111 honest skip; zero repository writes) -> tools/axiom_guard.py
              cw.sh axiom-guard --repo DIR [--out DIR] [--rocq BIN] [--coqchk BIN] [--allow-axiom NAME]... [--timeout SEC] [--keep] [--strict] [--strict-exclude PATH]... | --selftest
  axiom-audit Coq-side axiom audit (fixture-corpus census per coqc engine; declared axioms with file/line/form, reverse map to introducing files, platform grades classical/funext/stdlib; live engine required, unconfigured skips honestly) -> tools/axiom_audit.py
              cw.sh axiom-audit census --repo DIR [--json OUT] | --selftest
  vacgen-coq Coq-side statement ingestion and probe-cast planner (Rocq vernacular extraction, premise/conclusion split, data-driven taxonomy rows, Coq-L3 coverage metric; ticket 14 work stream 1; zero network zero compile) -> tools/vacgen_coq.py
              cw.sh vacgen-coq --from-v FILE|DIR [--taxonomy FILE] [--out DIR] [--limit N] | --selftest
  source-fetch audit fetch face (dual-source cross-pin, sha256 pin from caller or CI-source file, HTML-trap sniff, NETRED backoff; honest-unverified and net-gated states are data) -> tools/source_fetch.py
  cw.sh source-fetch --url URL [--sha256 HEX] [--sha256-source URL] [--mirror URL] [--trap-sniff] [--out DIR] [--timeout SEC] [--retries N] | --selftest
  sweep-verdict batch sweep judge (per-lane result ledgers union-deduped into a GREEN/EXCEPTION/MISSING verdict table; expected-red interlock with baselinediff semantics; shared-append ledgers are the anti-pattern it exists to prevent) -> tools/sweep_verdict.py
  cw.sh sweep-verdict --lanes DIR [--expected-red FILE] [--out FILE] | --selftest
  release-chain release chain planner (issue body -> GitHub Release per-asset -> Zenodo deposit, three gated layers; dry-run by default, publish needs --confirm-publish; URLs and DOIs are taken verbatim from service responses) -> tools/release_chain.py
  cw.sh release-chain --issue N --release-title T --assets DIR [--zenodo-meta FILE] [--repo OWNER/NAME] [--stage 1|2|3|4] [--dry-run] [--confirm-publish] | --selftest
  claim-watch conclusion-level claim watch (the eight RH signals + three NS/Euler triggers from the seed config; machine-readable status endpoints; heartbeat silent-death and unverifiable registration; append-only actor-namespaced round ledger; live face) -> tools/claim_watch.py
  cw.sh claim-watch --config FILE [--round-label L] [--ledger FILE] [--actor A] | --offline-selftest
  axiom-sweep per-theorem Lean axiom-closure classifier (#print axioms via the target's own lake env; CLEAN / BENIGN-STANDARD trio / SORRY-ALARM / CUSTOM-AXIOM-ALARM / PRIVATE-COVERED / UNPARSED; closure snapshot plus baseline diff_alarm) -> tools/lean_axiom_sweep.py
  cw.sh axiom-sweep --root FILE|DIR [--json OUT] [--snapshot OUT] [--baseline SNAP] [--allow-axiom NAME]... | --selftest
  numeric-probe numerical claim verifier (stdlib exact arithmetic executes rational-bound and interval-containment claims; transcendental plans stay honestly PLANNED) -> tools/numeric_probe.py
  cw.sh numeric-probe --claim FILE [--out FILE] | --selftest
  prm-ledger  PRM calibration ledger face (append/read/state over docs/prm-calibration-ledger.jsonl; schema rocqwash-prm-ledger/1, idempotent seen set, append-only) -> tools/prm_ledger.py
  cw.sh prm-ledger [--append ROW.json] [--read] [--state] [--domain NAME] [--ledger FILE] | --selftest
  prm-pack  PRM evidence-pack packer face (pack-spec json to schema pack; --spec-dir batch face) -> tools/prm_pack.py
  cw.sh prm-pack --spec FILE [--spec-dir DIR] [--out FILE] [--rubric-ver VER] | --selftest
  prm-route  PRM routing face (deterministic verdict/grade/confidence to route row) -> tools/prm_route.py
  cw.sh prm-route [--verdict {MATCH,MISMATCH,INSUFFICIENT}] [--grade {G1,G2,G3}] [--confidence {HIGH,MED,LOW}] [--out FILE] | --selftest
  prm-score  PRM calibration scorer face (rows json array to calibration score json) -> tools/prm_score.py
  cw.sh prm-score --rows FILE [--out FILE] | --selftest
  verify-prm-install  one-shot install verifier for the PRM faces (four-face selftest battery plus MANIFEST md5 comparison) -> tools/verify_prm_install.py
  cw.sh verify-prm-install [--faces-dir DIR] [--manifest FILE] | --selftest
  prm-gt-backfill  PRM ground-truth backfill face (byte-surgical single-token replacement of the ground_truth null token with the typed GT object; JSON round-trip verified, forecast subtree zero-touch, md5 re-pin; the standardized GT backfill the R-PRM-1.5 rubric mandates) -> tools/prm_gt_backfill.py
  cw.sh prm-gt-backfill --prereg FILE --gt FILE --out FILE | --selftest
  prm-vocab-bridge  PRM route-to-ledger vocabulary bridge (MATCH/MISMATCH/INSUFFICIENT auto-translated to admitted/not-admitted/pending with the mapping logged, zero silent rewording; the ZT22/ZT38 first-shot refusal cure) -> tools/prm_vocab_bridge.py
  cw.sh prm-vocab-bridge --route {MATCH,MISMATCH,INSUFFICIENT} [--grade {G1,G2,G3}] | --selftest
  prm-mirror-census  PRM mirror-face census pre-flight (eight expected faces present/absent tri-state report with per-face md5; absence known at wave start, not discovered mid-wave) -> tools/prm_mirror_census.py
  cw.sh prm-mirror-census --dir DIR [--verbose] | --selftest
  statement-coq-gate  Coq/Rocq statement-face grammar gate (Theorem/Lemma/Corollary/Proposition/Definition statement extraction from .v files plus the toy-proof scan; the ZB31 statement-probes 12/12 UNPARSEABLE cure) -> tools/statement_coq_gate.py
  cw.sh statement-coq-gate --file FILE [--verbose] | --selftest
  ci-knowledge-validate knowledge-intake gate: validate a ci-knowledge.json update against the schema, the anchor forms, the S07 crosswalk references, the phase vocabulary, and the anchor ledger (schema rocqwash-ci-knowledge-validate/1; findings are data, pass/fail travels in the report's ok field) -> tools/ci_knowledge_validate.py
  cw.sh ci-knowledge-validate [--knowledge FILE] [--crosswalk FILE] [--phases FILE] [--anchor-ledger FILE] [--out FILE] | --selftest
  count-faces-gen count-face derivation source (generate / verify / apply; count_guard is the check-only gate) -> tools/count_faces_gen.py
  cw.sh count-faces-gen [--repo DIR] [--print] [--apply] [--json OUT] | --selftest
  prm-ci-knowledge CI knowledge query face (symptom/phase -> constraints, gates, techniques, fixes) -> tools/prm_ci_knowledge.py
  cw.sh prm-ci-knowledge --symptom TEXT [--phase PH00-PH05] [--gate NAME] [--id ID] [--limit N] [--out FILE] [--knowledge FILE] | --selftest
  skill-query query skill manifests (paths-not-contents, verbatim slices, read-time md5) -> tools/skill_query.py
  cw.sh skill-query [--selftest] {list,query,batch,selftest} ...
  statement-identity two-face statement identity prober (claimed vs proven normalization, three-seam classification, uncast-region matrix) -> tools/statement_identity.py
  cw.sh statement-identity --claimed FILE --proven FILE [--out FILE] | --selftest
  capability-index capability index reader (full and summary modes plus single-tool query over the census masters; summary exists because the full index overran harness response caps) -> tools/capability_index.py
  cw.sh capability-index [--mode full|summary] [--tool NAME] | --selftest
  flaky-guard flaky quarantine guard, repair class E2-3 (detect classifies each red case by an isolation probe: suite-red + alone-green = order-dependent, red in both contexts = content red that stays visible; --move quarantines into tests/advisory_roster.txt so the default suite drops it with a loud ADVISORY-OUT and the CI flaky-watch lane keeps observing it; scope-checked against tools/repair_scope.py, budget-capped at 2 per class per branch, ledgered in docs/repair-ledger.jsonl; dry-run by default; --restore needs green-round evidence) -> tools/flaky_guard.py
              cw.sh flaky-guard --detect --log LOG [--json OUT] [--no-probe] | --probe CASE | --move CASE [--apply] | --restore CASE [--apply] [--green-rounds N] | --status | --selftest
  repair-scope shared repair-scope exclusion table for the E2 guard family (frozen LEDGER8/CHECKERS rows read at runtime from certify/frozen8.py, the append-only ledger document, the frozen directory families; per-class writable faces + budget registry; the single source every repair guard imports) -> tools/repair_scope.py
              cw.sh repair-scope --check PATH... | --classes | --selftest
  roster-resync  roster count drift guard, repair class E2-2 (the run_tests.sh CASES roster is the only count authority; the doc_lint count lines of tests/README.md + README.md are re-derived one-way from it and the drifted digits are synced in place; the roster file is never written; scope-checked against tools/repair_scope.py, budget-capped at 2 per class per branch, every repaired line ledgered in docs/repair-ledger.jsonl; dry-run by default) -> tools/roster_resync.py
                 cw.sh roster-resync [--repo DIR] [--apply] [--ledger P] [--json OUT] | --selftest
  scheduler-lite  TODO-SEAT threshold trigger planner for the jargon tier-B auto gear (gap feed ledger + vacgen reports through tools/gap_cluster.py plus the round cadence of docs/round-ledger.jsonl; verdict quiet | due | blocked; ignition gated on the EF all-green marker; dry-run by design: zero apply, zero commit, zero network) -> tools/scheduler_lite.py
                 cw.sh scheduler-lite [--gap-ledger P]... [--reports P]... [--rounds P] [--autonomy P] [--state P] [--ef-marker P] [--threshold N] [--interval-seconds N] [--now-utc ISO8601Z] [--out F] [--json] | --selftest
  auto-merge  X5 auto-merge gate judge plus safety rail (six-verdict mergeability enum merge-ok / hold-red / hold-conflict / already-landed / superseded-landed-elsewhere / escalate-unknown over caller-gathered facts; the five-sample calibration set S-1..S-5 pinned; rail = supply/* head-branch whitelist + daily budget cap 3 + append-only merge ledger + the post-merge red revert arc; zero network, dry run by default) -> tools/auto_merge.py
              cw.sh auto-merge --facts F [--head-branch BR] [--allow-prefix P] [--daily-cap N] [--ledger P] [--merge-sha SHA] [--post-merge {green,transient,content,unrecognized}] [--apply] [--json OUT] | --selftest
  jargon-map-sync  jargon map sync, md table to seed JSON (the detector map curated superset absorbed into the apply map; single-form admission: parenthetical annotations stripped, em-dash cells land as rewrite_or_delete, slash alternations and the six note-guard markers rejected; existing entries preserved with their id/exempts/cross_track_note; exact count label; plan zero-write default, --apply writes the map) -> tools/jargon_map_sync.py
              cw.sh jargon-map-sync [--md P] [--map P] [--json P] | --apply | --selftest

  repair-weekly  repair-outcome ledger weekly distribution face, repair class E6 (aggregates docs/repair-ledger.jsonl into the ISO-week per-red outcome census plus the class/ticket distributions; read-only over the ledger, --out/--json are the only write faces; --record appends one per-red rocqwash-repair-ledger/2 row under the enforced vocabulary, --apply required) -> tools/repair_weekly.py
              cw.sh repair-weekly [--ledger P] [--date YYYY-MM-DD] [--out FILE] [--json P] | --record --class CLASS --target T --repair-outcome VALUE [--ticket K] [--evidence-file J] [--reason S] [--apply] | --selftest
  selfevolve-round  one deterministic mechanical round, cron face (scheduler_lite plan face verdict gate: quiet/blocked = loud data skip, due = the round fires, failure = loud fail-open with no trace; census jargon_apply --plan, then apply, then verify py_compile/bash -n hard gates plus norm_lint/doc_lint advisory, then auto_round commit carrying the plan's scheduling_input trace, then push, then route the CI judge; frozen faces excluded by jargon_apply; zero qualifying fixes = clean no-op pass; apply residue nonzero = fail-loud, no commit) -> tools/selfevolve_round.py
              cw.sh selfevolve-round [--dry-run]
  pin-repair  provenance-pin drift repair for the jargon seed map, triage row R15 auto-repair executor (re-signs drifted provenance.sources md5 pins behind the sync tool's zero-write plan IN-SYNC verdict; --plan writes nothing, --apply touches only md5 values and re-runs the seeds suite, red verify rolls back to the pre-apply bytes; not-IN-SYNC exits without touching the seed) -> tools/pin_repair.py
              cw.sh pin-repair --selftest | --plan | --apply [--seed P]
  learning-feedback  scheduling feedback face over the three standing ledgers (round ledger, round state, experience ledger read-only; casts schema rocqwash.scheduling-feedback/1 into docs/scheduling-feedback.json: the auto versus human-approved round split, the approval rate, the per-class breakdown, and the four-state repair outcome tally; missing or corrupt inputs land in the errors field, never guessed) -> tools/learning_feedback.py
              cw.sh learning-feedback [--selftest]
  b-gate  B-level generalization threshold audit over the round records (3 instances, each grounded in at least 1 executed round; per-class instance and round counts, a per-class readiness verdict, and an explicit gap list into docs/b-gate-audit.json, schema rocqwash.b-gate-audit/1; counts are measured from the records, never inflated) -> tools/b_gate_audit.py
              cw.sh b-gate [--selftest]
  tree-audit  read-only tree health audit over .lean/.v source trees (one JSON-line census: totals, declarations, the unsound-feature sweep, comment faces, per-directory and largest-file tables, import roots; byte-literal counting calibrated to the census oracle; zero subprocess, zero network, zero tree writes) -> tools/tree_audit.py
              cw.sh tree-audit --root DIR [--json OUT] | --selftest
  pipeline-lite  gap-to-admission pipeline executor, D2-2 data layer (scheduler_lite plan verdict imported, never re-derived; gap_cluster clusters transformed to row_render gap rows with the layer-law policyPrecheckRef stamped; emit packet then ingest a backfill into a draft whose rows enter at tenpointVerdict PENDING; quiet and blocked write nothing; pending-backfill and pending-human stops are data; code-layer faces (ten-point verdicts, taxonomy row integration, apply pass, auto_round commit and approve) stay human-gated and are never composed; b-gate audit counter carried read-only; zero network) -> tools/pipeline_lite.py
              cw.sh pipeline-lite [--plan F] [--gap-ledger P]... [--reports P]... [--rounds P] [--autonomy P] [--state P] [--ef-marker P] [--threshold N] [--interval-seconds N] [--now-utc ISO8601Z] [--gap-out F] [--render-gaps F] [--packet-out F] [--backfill F] [--draft-out F] [--b-gate-audit P] [--policy-ref S] [--stop-at {data,human}] [--json] | --selftest
  anchor-guard  anchor and certificate guard for one module directory (manifest validation V1-V10, module compile tri-classification in a private temp workdir, coqchk -o kernel recheck baseline, per-anchor probe face over vm_compute checks plus Print Assumptions, mutation kill matrix over the manifest's copied defect rows: a certificate that kills zero mutants is VACUOUS and red, a non-hold baseline is an unanchored anchor, module compile-broken is red; manifest copies its mutant rows from tools/mutants-v1.json, the guard never loads the library; env-gated, rc 111 honest skip; zero repository writes) -> tools/anchor_guard.py
              cw.sh anchor-guard --repo DIR --manifest FILE [--out DIR] [--rocq BIN] [--coqchk BIN] [--timeout SEC] [--keep] | --selftest

  attest-join   side-by-side join of the cw.attest/v1 module archive and the rocqwash.b-axiom-audit/1 axiom-audit report (juxtaposition on the exact module key, never an equality check: the two hash faces are different objects - compiled .vo bytes vs source bytes - so rows record both verbatim; keys land in matched / matched_local / unmatched sides, a missing side is a loud absent-side face, --basename-fallback relaxes the exact-key join; zero network, read-only) -> tools/attest_join.py
                cw.sh attest-join [--attest F] [--report F] [--out F] [--basename-fallback] | --selftest
  count-guard   six-face roster count reconciler (check-only: R1 tools count / R2 tree face / R3 MCP roster pair and docs/mcp.md tokens / R4 cw.sh route face / R5 routed-target face / R6 census declared-lag, rc-neutral by design; re-derives every standing tool-count face from its sources and fails loudly on cross-face inequality with both file:line faces and both values named - repair by token-swap; rc 0 all green, 1 drift, 2 missing-face) -> tools/count_guard.py
                cw.sh count-guard [--repo DIR] [--json F] | --selftest
  lean-parity-crosswalk  the Lean/Rocq axiom parity crosswalk engine (both parent tools' frozen vectors crosswalked row by row on the five mirror proposition keys clean / classical / funext / custom / sorry; the mapping is axiom_audit.LEAN_PARITY_ROWS verbatim, the Admitted <-> sorryAx mirror rule design-frozen; compile/Lean-engine gated legs honestly SKIP; schema rocqwash.parity.lean-census/1) -> tools/lean_parity_crosswalk.py
                cw.sh lean-parity-crosswalk [--fixtures DIR] [--rocq-face] [--lean-face] [--rocq BIN] [--lean-sweep-json F] [--census-json F] [--snapshot F] [--baseline F] [--json F] | --selftest

  mutant-manifest  anchor_guard manifest skeleton generator (the deterministic bridge from the frozen mutation library tools/mutants-v1.json, schema rocqwash.mutants/1, to a rocqwash.anchor/1 draft: selected mutant rows copied verbatim - never re-derived, never mechanically narrowed - the anchors array deliberately empty because anchor_guard rejects an empty anchors array by rule, so the skeleton is judgeable-by-design only after authoring; the authoring checklist prints loudly on stdout; --families selects rows by exact id, unknown id = fail-loud rc 2; sorted keys, double-run byte-identical; zero network, zero toolchain) -> tools/mutant_manifest.py
                cw.sh mutant-manifest --library F --module NAME.v [--families ID,ID] [--out F] | --selftest

  coqtop-batch  batch statement feed through coqtop with per-statement error classification (one stdin-fed session chunks on the toplevel prompt markers Rocq < / legacy Coq < ; nested proof prompts never split a chunk; every error lands at once with statement attribution - the interactive-batch face beside probe_engine's single-error compile face; binary resolves flag > ROCWASH_COQTOP > honest skip rc 111; zero network) -> tools/coqtop_batch.py
                cw.sh coqtop-batch --input FILE [--coqtop BIN] [--timeout SEC] [--json F] | --selftest

  qed-cost-lint  candidate Qed-cost lint over Proof..Qed blocks (the source face of the three-source design volume docs/qed-cost-lint-design-20261126.md: long non-fast blocks surface as candidates, fast-closure blocks demote, report-only by default with --gate adding rc semantics; the kernel slow-path grind is a recorded blind spot - the coqc -time log face is the follow-up ticket; zero toolchain, zero network) -> tools/qed_cost_lint.py
                cw.sh qed-cost-lint --file F.v | --tree DIR [--threshold N] [--gate] [--json F] | --selftest

  require-rewire  module-retirement rewiring orchestrator (given a retirement plan - module M retires onto successor S - scans a .v tree for every Require face referencing M via the three wash_shape-anchored line shapes (From Stdlib / From <dir> / bare, each with optional Import/Export), classifies Import vs Export per consumer, and emits a wash_engine-compatible patch ledger (tag/old/new/expect, the exact-string count-asserted form) so the standing engine applies the rewiring itself - the orchestrator plans, wash/wash_engine.py executes; the standalone --verify closure face fails loud on any surviving M reference, rc 0 clean / 1 survivors, and never requires the successor; the successor's drop-in compatibility is a plan authoring obligation (the anchor_guard independence-note precedent); deterministic: sorted consumers, double-run byte-identical; zero network, zero toolchain) -> tools/require_rewire.py
                cw.sh require-rewire --tree DIR --retire M --successor S [--out F] | --plan FILE [same flags] | --tree DIR --retire M --verify [--out F] | --selftest

  independence-screener  name-level independence screening over an anchor manifest against the mutant defect library (the mechanical first-pass face of the authoring obligation mutants-v1.json records and anchor_guard honestly leaves as future work beyond V7's non-emptiness: extracts each mutant's site identifiers from its regex-source pattern/replacement fields - a composed site name appears there as regex fragments, rsT_ / recipQ - and each anchor's independent_derivation tokens, and flags every underscore-part intersection (parts >= 3) as a collision, the VACUOUS-certificate risk shape; prose can never false-positive because a part counts only when it equals a real library fragment part, generic-name hits are listed as data for review; no-name rows (the CONST-001 numeric shape) are recorded, never judged; screening is not proof - the report records the library independence_note verbatim and states the obligation stays with review; zero network, zero toolchain) -> tools/independence_screener.py
                cw.sh independence-screener --manifest FILE --library FILE [--out F] | --selftest

  census-rescan  AST word-face census re-scan generator (the in-repo reproduction face of the census lane: the standing docs/census-tools.json was produced by a lane-side one-off absent from the repository, so this tool re-produces records under its own documented v1 rules - file facts, main guard, docstring head truncation at 600, argparse capture, import buckets incl. guarded conditionals, network classification with the git-bridge subset, skip-face token vocabulary, selftest flag vs token face, invocation reconstruction - and --merge appends the missing tools to the standing census with the old rows preserved verbatim and meta.rescan_generation recording the split: mixed-generation lineage is data, never passed off as one method; deterministic sorted rows, double-run byte-identical; zero network, zero subprocess on the scan face) -> tools/census_rescan.py
                cw.sh census-rescan --repo DIR [--tools DIR] [--only NAME,NAME] [--stand FILE] [--merge] [--out F] | --selftest
  manifest-repin  skill-manifest md5 repin (after docs/skill-sources/<id>/SKILL.md is edited, the pinned md5 in docs/skill-manifests/<id>.json goes stale and skill_query serves MANIFEST-STALE rc 4 fail-loud at every read - this tool recomputes the source md5 (and the byte size when the manifest carries the field) and writes the pin back in one step, then verifies the coupling by spawning tools/skill_query.py selftest against the manifest root; a pin writer ONLY - section/behavioral-line/header-line anchors are curation data it never re-derives, and when an edit moved lines the verify leg surfaces the anchor drift loudly (rc 7, the repinned pin STANDS on disk) so a human curation pass is required; defaults derive from this script's own location (repo root = the parent of tools/), never a machine-pinned absolute path; exit 0 repinned or already pinned, 2 usage, 3 manifest missing, 4 source missing or unreadable, 5 manifest unparsable / no skill_id / id mismatch, 6 manifest write failed, 7 verify red - skill_query selftest nonzero; zero network) -> tools/manifest_repin.py
                cw.sh manifest-repin repin <id> [--repo-root DIR] [--manifest-dir DIR] [--sources-dir DIR] [--no-verify] [--dry-run] [--verify-tool PATH] | status [--manifest-dir DIR] | selftest | --selftest
  capability-ratchet  the nine-metric capability ratchet (append-only capability readings that only roll forward: four capability-carrier metrics (triage classes, regression vectors, taxonomy rows, cure patterns) plus five mechanism metrics (MCP roster, selftest vectors, repair action rate, B-gate ready classes, calibration agreement rate) are re-derived from their source accounts at every run, never hand-filled; unmeasured is null, never 0; --measure derives fresh readings, --gate judges against a --baseline (below rc 1), --compare validates the whole ledger chain against fresh readings, --append lands exactly one chain-linked snapshot line and is the only write face; --selftest is an offline vector group, repository-write-free; zero network) -> tools/capability_ratchet.py
                cw.sh capability-ratchet [--repo DIR] [--measure [--json [PATH]]] [--gate --baseline FILE] [--compare FILE] [--append FILE [--allow-dirty-anchor]] [--from-sha SHA] | --selftest
  repo-sync-status  local repository sync offset reader (the staleness face a remote consumer checks before trusting this checkout: how far HEAD is ahead of and behind the last fetched origin/main, with head_sha, tag, origin_sha, and the up_to_date verdict, every field a {value, basis} pair; zero network - the origin side is the last fetched ref, never a live remote query; an unmeasurable offset is exit 9 with the reason, never a guessed zero) -> tools/repo_sync_status.py
                cw.sh repo-sync-status [--repo DIR] [--json OUT] | --selftest
  usage-audit  sticky-consumption auditor (the receipt/workflow markdown consumption audit under the dispatch protocol's three execution laws: every mcp__rocqwash__<face> word-face hit extracted with file:line evidence, the law-2 registration sections counted, every hit classified against the live roster (the mcp_server.py TOOL_SPECS AST joined with docs/census-tools.json), the frozen five-scenario coverage table, and the stickiness four propositions; unknown faces, stale scenario names, and unreadable files are loud RED rows; zero network) -> tools/usage_audit.py
                cw.sh usage-audit --scan PATH [--repo DIR] [--json OUT] | --selftest
  net-diag  network self-diagnosis with controlled repair (three probe lanes - git direct with the real insteadOf table read first, api candidate pool, browser via the host stack - resolved to one typed verdict family from the rocqwash-net-ops discriminant table: healthy / dead-pin / bridge-hijacked / probe-masked / deep-window; prescribe is the offline decision tree from a symptom family to a prescription (self-healing families carry net_repin steps); pool probes the candidate table hot/cold; repin performs the controlled repair (hosts pin, git http.curloptResolve set/unset, dns flush) with one audit JSONL line per action under env ROCWASH_NET_LOG; the MCP face is net-gated server-side per the ROCQWASH_MCP_ALLOW_NET convention; --selftest and prescribe are zero network and zero real-file) -> tools/net_diag.py
                cw.sh net-diag --action diagnose|prescribe|pool|repin [--symptom FAMILY] [--host HOSTNAME] [--target-ip IP] [--confirm-ip IP] [--pool IP,IP,..] [--unset-pin] [--skip-flush] [--json OUT] | --selftest
  solve-check  SOLVE entry-gate checker and draft-card minter (one mechanical pre-triage pass over a SOLVE report (the solution-first board comment exported as markdown, format draft v1 20261130) before the coordinator spends a human triage minute on it; five checks in the draft's order: C1 seven-field completeness (every missing field listed item by item), C2 evidence-section command word-faces, C3 distillation face names against the live roster (an unknown face is a red row naming it; the declared cap is 0-3 faces), C4 fix-section physical evidence, any one leg suffices (a commit sha verified by local git cat-file, or a file-list token existing on disk, or the only network leg - a GitHub PR URL reachability probe riding --pr-net AND the standing ROCQWASH_MCP_ALLOW_NET gate, default deny), C5 fuzzy duplicate title against the ENG cards and the promote-inbox candidates (a hit is a reminder row, never a rejection); --emit-card drafts an ENG-<slug>.md skeleton into the caller-named directory and never writes into the canon experience/ set; zero network by default) -> tools/solve_check.py
                cw.sh solve-check --report PATH [--repo DIR] [--emit-card DIR] [--json OUT] [--pr-net] | --selftest
  change-card-gen  CHANGE card generator and VERSIONS.json refresher (one mechanical change-record generation over the working repository: the commit range from the previous docs/VERSIONS.json anchor sha to HEAD plus the word-face roster and census deltas between the anchor tree and the working tree, rendered as one bilingual CHANGE card (CHANGE-<sha12>.md, a Chinese canon section and an English mirror section, face additions/removals, BREAKING markers on removed faces, and the migration guidance) and one refreshed docs/VERSIONS.json (the new anchor sha, the roster count and list, the breaking list, the change-card link); every field is measured from git and the word faces, nothing is invented - an unmeasurable input exits 9 with the reason; zero network) -> tools/change_card_gen.py
                cw.sh change-card-gen [--repo DIR] [--anchor-sha SHA] [--out-dir DIR] [--json OUT] | --selftest
  repo-sync-apply  repository alignment executor: check / apply / verify (check is the net-gated measurement: git fetch with the ghproxy fallback transport per the pushci convention, then the offset object {current, latest, behind, newFaces} - any network failure answers the typed NET-BLOCKED object with zero side effects; apply is the controlled fast-forward pull behind the server-side elicitation gate (identifier target_sha verbatim) with the three typed pre-refusals DIVERGED / DIRTY-TREE / NET-BLOCKED, then the credential gate bash tests/run_tests.sh under ROCWASH_SYNC_TEST_TIMEOUT (default 900 s) with the automatic reset --hard rollback on any gate red or timeout; verify is the post-restart re-check: the server selftest plus count_guard; every outcome one append-only JSONL audit line at ROCWASH_APPLY_LOG; zero network without the ROCWASH_MCP_ALLOW_NET opt-in) -> tools/repo_sync_apply.py
                cw.sh repo-sync-apply --mode check|apply|verify [--repo DIR] [--target-sha SHA] [--json OUT] | --selftest

  skill-mirror-sync  skill-canon to distribution-mirror sync (copies the in-repo skill canon (skills/) onto the distribution mirrors so every canon skill lands registry-eligible in the ZCode skill loader, which registers a skill only when SKILL.md frontmatter carries the standard description key (the measured silent-drop case: the two sticky entries shipped only descriptionZh/descriptionEn); when the key is absent it is synthesized deterministically on the MIRROR side from the descriptionEn block (descriptionZh fallback), folded to one line and truncated at a word boundary near 400 characters; the canon tree stays read-only, writes land under the mirror roots only; --verify is the read-only three-way md5 assertion form; idempotent; zero network) -> tools/skill_mirror_sync.py
                cw.sh skill-mirror-sync [--verify] [--canon DIR] [--mirror DIR]... [--json OUT] | --selftest
  mcp-shadow-client  shadow-server MCP client, fresh spawn per call (makes the repository tool faces callable immediately after an alignment lands, without reconnecting the platform-hosted MCP session: copies tools/mcp_server.py as it sits on disk right now into a patched shadow copy, spawns it as a fresh stdio JSON-RPC 2.0 server (a fresh process loads the fresh roster), walks initialize -> tools/call, auto-releases the elicitation gate (confirm_token plus confirm_identifier set to the identifierParam value verbatim), prints one JSON result line; --selftest runs the frozen vector group in-process; exit 0 call answered (isError carried as data), 9 spawn/protocol failure; zero writes outside the shadow-copy directory; zero network faces) -> tools/mcp_shadow_client.py
                cw.sh mcp-shadow-client <tool> [--args JSON] [--json-out P] [--allow-net] | --selftest

  help        this help (help <tool> = the tool's one-line usage hint)

Exit codes: 0=pass  2=unknown-tool  9=target-script-missing  others = each tool's own convention, passed through
Routing notes:
  - Arguments and exit codes pass through 1:1 (direct exec; fail-loud, never rewritten); same contract as cli/rocqwash.
  - All paths resolve relative to the repository root (ROOT is derived from this script's own directory) — the repo can be relocated freely; zero hardcoded absolute paths.
  - `cw.sh <tool>` with no args prints the tool's one-line hint to stderr, then passes through; `cw.sh help <tool>` prints the hint only.
EOF
}

# One-line usage hints (shared verbatim by `help <tool>` and the pre-passthrough no-args hint)
hint_for() {  # $1=tool
  case "$1" in
    scan4)       echo "cw.sh scan4 --file <f.v> [--json out.json] [--ids S] [--text]   # token-level qualified-identifier census -> scan/scan_v4_token.py" ;;
    cure)        echo "cw.sh cure --file <f.v> [--pack P] [--only IDS] [--json out] [--apply]   # consumer-cure canonical pack (dry-run by default) -> wash/cure_applier.py" ;;
    probe)       echo "cw.sh probe --candidates <tsv> --src DIR --world DIR --out ledger.json [--fresh]   # batch closure-compatibility probe -> wash/probe_engine.py" ;;
    chain)       echo "cw.sh chain <ledger.json...> [--json out] [--md out] [--top N]   # multi-ledger merge chain-root graph -> tools/chain_graph.py" ;;
    sync-ledger) echo "cw.sh sync-ledger --probe <json> --ledger <tsv> --out <tsv> [--report r.json]   # probe-ledger x status-ledger merge -> tools/ledger_sync.py" ;;
    erasure)     echo "cw.sh erasure --mli <f.mli> [--json scan.json] [--resolve N1,N2] [--md-out f.md]   # extraction erasure-position classification advisor -> verify/erasure_classifier.py" ;;
    dual-scan)   echo "cw.sh dual-scan --dir DIR | --file <f.v> [--out report.json]   # dual-scanner cross-check -> scan/dual_scan.py" ;;
    doctor)      echo "cw.sh doctor [--worker PATH] [--donor DIR] [--json out.json] [--smoke --coqc PATH]   # dyld toolchain-breakage diagnostics (diagnose only + restore advice; never executes) -> tools/toolchain_dyld_doctor.py" ;;
    net-probe)   echo "cw.sh net-probe [--endpoints URL,..] [--rounds N] [--interval S] [--stable-window] [--json out]   # network-window probe (double-probe stable window) -> tools/net_probe.py" ;;
    triage)      echo "cw.sh triage --repo ORG/REPO --run ID [--logs] | --offline JOBS.json [--json out]   # CI red-run triage (five families + green-run) -> tools/ci_triage.py" ;;
    union)       echo "cw.sh union --base B --main M --branch X --kind order [--out o --apply] | --git REPO --ref-base RB --ref-main RM --ref-branch XB   # registry union surgery (dry-run by default) -> tools/registry_union.py" ;;
    pushci)      echo "cw.sh pushci --repo-path DIR --branch B [--pre-scan-gate4] [--merge] [--max-heal N] [--json out] [--dry-run]   # push-CI one-shot pipeline (emission gate -> push -> watch -> heal -> verdict +- merge; seven-state verdict success/fix-content/toolchain/unstable/heal-exhausted/gate4-block/dry-run) -> tools/pushci.py" ;;
    sentinel)    echo "cw.sh sentinel --once | --loop [--interval S] [--watch-repo ORG/REPO [--branch B]...] [--watch-ledgers DIR] [--watch-buildlog FILE] [--state-file F] [--emit F] [--on-red 'CMD'] [--on-red-preset NAME]... [--on-red-arg K=V] [--injector F] [--json out]   # real-time watch sentinel (three signal sources CI runs / ledger chain-roots / buildlog tokens -> JSONL event stream; red is data not tool failure; no action by default; --on-red-preset five presets unclog/pushci/wash-shape/triage/cw-doctor, repeatable = chained in the given order, one failure continues the chain; mutually exclusive with --on-red; side-effect actions require --emit, both channels share the same guard) -> tools/cw_sentinel.py" ;;
    wash-shape)  echo "cw.sh wash-shape --file A.v [--file B.v...] | --dir TREE [--only KINDS] [--apply] [--header-map M] [--header-map-preset NAME] [--anchor-src DIR] [--json OUT] [--loop --interval S --events F] [--injector SCEN.json]   # canonical five-pass shaping pipeline (lexical/token/header/EOL/anchor; plan writes nothing by default; --apply applies, then re-runs the five passes for verification; --header-map-preset named header-template library tests/fixtures/header_map_v1.json, mutually exclusive with --header-map in the same slot) -> tools/wash_shape.py" ;;
    unclog)      echo "cw.sh unclog --src DIR --world DIR [--candidates TSV | --chain-ledgers JSON...] [--apply] [--audit] [--probe-parallel K] [--rounds N] [--top N] [--pack FILE] [--json out] [--events F] [--loop --interval S --loop-max N] [--injector DIR]   # blockage-unclogging closed loop (probe collection -> chain_graph chain-root pick -> cure_applier application -> re-scan/re-probe verification -> verdict unclogged/wall/rounds-exhausted/audit; dry-run by default; frozen-listed files refused loudly; --audit read-only clog baseline, zero writes, mutually exclusive with --apply/--loop; --probe-parallel K threads probe parallelism, jobs dimension recorded in the timing section) -> tools/unclog.py" ;;
    cw-doctor)   echo "cw.sh cw-doctor [--json out.json] [--workdir DIR] [--registry PATH] [--src DIR --sample N [--world DIR]] [--worker PATH] [--donor DIR] [--endpoints URL,..] [--guard PATH] [--timeout S] [--injector DIR]   # aggregate health check, four domains (dyld environment / net_probe network / registry anchor audit / clog probe + chain_graph -> aggregate health score 0-100 + verdict healthy/degraded + advice; diagnosis only, never executes; --injector offline-testable) -> tools/cw_doctor.py" ;;
    doc-lint)    echo "cw.sh doc-lint [--repo DIR] [--json OUT] [--help-cap N]   # docs-to-implementation consistency linter, three checks (1. cw.sh four-place tool-table cross-check + tools/ generic-entry reconciliation 2. CASES vs tests/README.md vs README.md counts 3. doc flag references vs each tool's real --help output; verdict consistent|drift; red is data not tool failure) -> tools/doc_lint.py" ;;
    netname-normalize) echo "cw.sh netname-normalize [--dir DIR] [--apply] [--map out.tsv] [--json out]   # .v.v double-suffix clean-name normalizer (mapping table + --apply rename with md5 verification) -> tools/netname_normalize.py" ;;
    select-audit) echo "cw.sh select-audit [--order ORDER] [--select LIST] [--grep RX] [--requires F.v] [--json out]   # batch-selection auditor (selection list vs tree order.txt full-table grep dedup + Require-surface audit v6 criteria) -> tools/select_audit.py" ;;
    render-events) echo "cw.sh render-events --events F.jsonl [--dir DIR] [--md out.md] [--json out] [--top N]   # sentinel-event JSONL to markdown ledger (kind/family/action three-dimension distribution + per-event table; malformed-line tolerant rc1; red is data not tool failure) -> tools/render_events.py" ;;
    baseline-diff) echo "cw.sh baseline-diff OLD.json NEW.json [--json out.json] [--md out.md]   # clog-baseline differ (two unclog --audit clog baselines, argv order old then new -> new_blocks/resolved_blocks/persistent three lists + score_delta; verdict improved/degraded/stable/incomparable; self-consistency precheck rejects hand-edited ledgers; timing excluded; red is data not tool failure) -> tools/baseline_diff.py" ;;
    dispatch)    echo "cw.sh dispatch --event-file <json> [--preset report-only|suggest|auto] [--json OUT] [--state-file F] [--cooldown S] [--repo-path DIR] [--param K=V] [--dry-run]   # red-event router (sentinel red events -> action presets; three presets: report-only default zero execution / suggest copy-paste command block / auto explicit only under a 60s cap, rc!=0 recorded without touching the exit code; dedup state + cooldown; all routes wired onto existing cw.sh routes, zero new engines; family-A content-red never auto-fixed, emits a fix list; red is data not tool failure) -> tools/red_dispatch.py" ;;
    audit)       echo "cw.sh audit --order ORDER --project _CoqProject | --git REPO --ref REF [--live-src DIR] [--anchor-src DIR] [--fix-plan] [--json out] [--md out]   # registry hygiene auditor (order.txt/_CoqProject dual-book read-only four-account output: duplicates / anchor collisions / seq-form / malformed / missing anchors / orphans / live topology + --fix-plan deterministic prescription, zero writes; --apply does not exist; keys and anchor canon reused from registry_union, zero re-invention; findings are data, exit 0) -> tools/registry_audit.py" ;;
    registry-fix) echo "cw.sh registry-fix --audit-json AUDIT.json --order ORDER.txt --project _CoqProject [--anchor-src DIR] [--json REPORT.json] [--apply] [--work-dir DIR]   # registry prescription applier (applies registry_audit --fix-plan prescriptions one by one; three prescription kinds DEDUP keep-first / anchor re-stamp / ORPHAN-ADD skip; dry-run by default; --apply writes, then three assertions hold or rollback; staging fully in-memory, zero writes; same-parameter discipline binds audit and applier verbatim) -> tools/registry_fix.py" ;;
    norm-lint)   echo "cw.sh norm-lint --tree DIR | --file PATH [--jargon-map P] [--cjk-threshold F] [--cjk-whitelist P] [--json P] [--md P]   # annotation-face normalization linter, report-only first form (prose faces of .py/.sh/.md: header banner + five-field block Purpose./Interface./Dependencies./Evidence./Exit-codes. verbatim; jargon mapping-table faces word-boundary; CJK residue warn; forbidden classes warn; header budget 30; findings are data, the exit code never escalates on them; *.zh.md and docs/zh/ archives skipped; default jargon map docs/jargon-to-standard-mapping-v1.md) -> tools/norm_lint.py" ;;
    registry-regen) echo "cw.sh registry-regen --base-repo REPO --base-ref REF --contrib-repo REPO --contrib-ref REF --pieces M1,M2,... --anchor-src DIR [--dep-source require|coqdep|registry|auto] [--seq N] [--out DIR] [--apply] [--json P]   # contribution registration-row regenerator (merge-target books verbatim as the draft bottom + canonical #R<seq>-<md5-8> rows for the named pieces tail-appended in dependency order, ties by the contribution registry's existing row order; BLOCK pieces listed with reasons and no rows; entity md5 cross-checked against the contribution-surface blob; three same-source assertions reused from registry_union; dry-run by default, --apply writes DIR/order.txt and DIR/_CoqProject) -> tools/registry_regen.py" ;;
    contrib-intake) echo "cw.sh contrib-intake --contrib-repo PATH --contrib-ref REF --base-repo PATH [--base-ref REF] [--paths P1,P2] [--order-path PATH] [--project-path PATH] [--lane-prefix PREFIX] [--jargon-map PATH] [--rocq-cmd CMD] [--json P]   # contribution intake inspector (read-only four-gate verdicts over a contribution face vs a base face, protocol four-check pipeline in one run: registry union dry run against the base face with a regeneration prescription on any assertion blast / norm lint of each new or changed prose face via norm_lint / gate expectation over changed .v faces with a gate7 probe precheck / lane isolation tally of changed paths outside --lane-prefix; gates never short-circuit, BLOCK verdicts are data and the exit code stays 0; zero writes into either face) -> tools/contrib_intake.py" ;;
    evolve)      echo "cw.sh evolve --draft-out PATH [--json P] [--top N] [--baseline P] [--watch-repo ORG/REPO]... [--sentinel-state F] [--suite-ledger F | --suite-now] [--registry-git REPO --registry-ref REF] [--selftest]   # autonomous evolution engine v1 (harvest five signal classes by subprocess of the existing engines: norm-lint fitness with frozen surfaces excluded / sentinel --once dual-repo new ci-red events / suite last state / registry audit accounts with increment / maintained UNRECOGNIZED sentinel events; derive fixed-rule scored candidates plus genetic standing candidates from the ledger lineage; draft the constitution three-law-preamble task brief to --draft-out; draft-only spawn gate: never executes a candidate, never writes the repository; adverse signals are data, exit 0; 2 usage; 9 missing/unreachable) -> tools/evolve.py" ;;
    vacgen)      echo "cw.sh vacgen --in F [--out DIR] [--toolchain T] [--snapshot S] [--preflight-all] [--taxonomy P] [--force]   # Lean vacuity probe skeleton generator (four-account casting, zero compile) -> tools/vacgen.py" ;;
    ci-triage)   echo "cw.sh ci-triage --repo ORG/REPO --run ID [--logs] | --offline JOBS.json [--json out]   # CI red-run triage, alias of triage -> tools/ci_triage.py" ;;
    exp-append)  echo "cw.sh exp-append --tool T --points P [--evidence E] [--batch B] [--id ID]   # experience-ledger appender (schema rocqwash-exp/1, idempotent seen set; the MCP exp_append face) -> tools/exp_port.py" ;;
    baseline-diff-facade) echo "cw.sh baseline-diff-facade OLD.json NEW.json [--json out.json] [--md out.md]   # clog-baseline differ, alias of baseline-diff -> tools/baseline_diff.py" ;;
    mcp-server)  echo "cw.sh mcp-server   # rocqwash MCP stdio server (JSON-RPC 2.0 over stdio) -> tools/mcp_server.py" ;;
    periscope)   echo "cw.sh periscope --config F [--out DIR] [--rounds N] [--dry-run]   # six-source peripheral-intelligence sweep -> tools/periscope.py" ;;
    ai-flavor)   echo "cw.sh ai-flavor --file <p> [--json out] | --tree DIR | --selftest   # AI-wording word-face detection body (36-face battery + em-dash battery; hits are data, not errors) -> tools/ai_flavor.py" ;;
    ai-flavor-apply) echo "cw.sh ai-flavor-apply --file <p> [--json out] [--emit-handoff out.jsonl | --apply-handoff in.jsonl --state p] [--provider handoff|http]   # AI-wording advisory apply face (writes only through the rewrite provider; handoff default zero-network; http leg default-deny) -> tools/ai_flavor_apply.py" ;;
    auto-round)  echo "cw.sh auto-round <command> [--repo-root P] [--autonomy P] [--state P] [--ledger P] [--continue] [--selftest]   # round-ledger admission/rollback/salvage body (commands commit/approve/anchor/rollback/salvage/merge-salvage/status/list/log; append-only; no reset no force no push) -> tools/auto_round.py" ;;
    i18n-pipeline) echo "cw.sh i18n-pipeline --manifest run.json --stage p0|p1|p3|p6 [--json out] [--selftest]   # zh-en four-linkage i18n pipeline orchestration (P0 policy / P1 segmenter / P3 apply / P6 closure; refusal is a legal exit-0 ledgered outcome) -> tools/i18n_pipeline.py" ;;
    i18n-translate) echo "cw.sh i18n-translate --segments <p> --emit out.jsonl [--prompts DIR] | --ingest in.jsonl [--provider handoff|http]   # model-site layer P2 (handoff emit/ingest default zero-network; http leg default-deny; NETRED ledger line per call) -> tools/i18n_translate.py" ;;
    i18n-verify) echo "cw.sh i18n-verify --verify-target <p> [--json out] | --emit-tenpoint <target> | --ingest-tenpoint verdicts.json | --selftest   # P4 mechanical verify orchestration + P5 human ten-point form (the engine never judges) -> tools/i18n_verify.py" ;;
    jargon-apply) echo "cw.sh jargon-apply --file <p> | --tree DIR [--plan | --apply] [--json out] [--guarded-interactive] [--selftest]   # jargon-to-standard apply face (replace entries only; plan zero-write default; apply rescans to residue zero; idempotent) -> tools/jargon_apply.py" ;;
    termbase)    echo "cw.sh termbase --lookup <term> [--db <p>] [--json out] | --schema-check | --selftest   # read-only terminology thin layer (exact-face lookup; schema fail-loud; a miss is data) -> tools/termbase.py" ;;
    gap-cluster) echo "cw.sh gap-cluster [--ledger P]... [--reports P]... [--out FILE] [--json] | --selftest   # aggregate TODO-SEAT and gap ledger entries into a family-shape-keyed gap ledger (deterministic; byte-identical reruns; zero gaps is data) -> tools/gap_cluster.py" ;;
    row-render)  echo "cw.sh row-render --gaps P --emit OUT.jsonl | --ingest ROWS.jsonl | --check-draft DRAFT.json | --emit-tenpoint | --ingest-tenpoint V.json [--draft-out P] [--vacgen P] [--json]   # gap ledger to candidate taxonomy rows through the E4 P2 handoff form (vacgen admission gate; ten-point human gate; a draft is written only on full admission) -> tools/row_render.py" ;;
    calibration-ledger) echo "cw.sh calibration-ledger --report R.json --rc-file RC.json [--leg-map LM.json] [--default-leg NAME] [--ledger P] [--signal-threshold F] [--strict] [--dry-run] | --selftest   # pair vacgen v2 predicted confidence with the measured compile-leg rc into per-row calibration entries (correlationId; idempotent seen set; row-rot signal face; signals are data) -> tools/calibration_ledger.py" ;;
    lean-sweep)  echo "cw.sh lean-sweep --batches B.json --out DIR [--json F] [--fire] [--lanes N] [--skip-ledgers F]... [--taxonomy FILE] [--bisect-max N] | --selftest   # vacuity probe batch sweep orchestrator (bins, dedups, casts with a zero-compile precheck; the compile leg is a designed SKIP unless --fire and the toolchain probe passes) -> tools/lean_sweep.py" ;;
    verdict-diff) echo "cw.sh verdict-diff --results-lane DIR/results-lane*.tsv [--expected F | --batches F] [--json F] [--md F] [--baseline OLD.json] | --selftest   # mechanical judge for sweep ledgers (GREEN/ALERT/BLOCKED/MISSING/SKIPPED-TIERT plus an exception list; ALERT exits 2 stop-work; baseline convergence caliber) -> tools/verdict_diff.py" ;;
    symbiosis-bus) echo "cw.sh symbiosis-bus export --out SWAP.jsonl [--ledger P] [--source-repo NAME] [--anchor HEX] [--dry-run] | import --swap SWAP.jsonl [--ledger P] [--dry-run] | status [--ledger P] [--swap F] | diff --a A --b B   # cross-repository experience bus over docs/exp-ledger.jsonl (swap schema rocqwash-symbio/1; import walks the exp_port append face one call per entry; duplicate ids skip idempotently; export/status/diff read-only; zero network by design) -> tools/symbiosis_bus.py" ;;
    uplink)      echo "cw.sh uplink verify --package P.zip [--digest HEX|SIDECAR] [--manifest M.md5] | intake --package P.zip --source-seat SEAT --landed-ref REF [--digest HEX|SIDECAR] [--manifest M.md5] [--register F] [--dry-run] | pr-prep --package NAME --out DRAFT.md [--register F] [--signature LINE]   # external return-package intake gate (verify / intake / pr-prep; md5 mismatch and missing declared members are fail-loud; the intake register row and the caller-named draft are the only writes; zero network by design) -> tools/uplink.py" ;;
    evolution-dashboard) echo "cw.sh evolution-dashboard [--repo ROOT] [--exp-ledger P] [--rounds P] [--reports P]... [--json-out P] [--md-out P] [--stdout markdown|json] [--selftest]   # self-evolution dashboard over the three standing accounts (experience ledger rocqwash-exp/1 + round ledger rocqwash-round/1 + vacgen v2 TODO-SEAT report faces -> coverageLowerPct curve with per-run TODO-SEAT delta and rise flag, rounds conversion greenPct/classConversionPct, per-run gap count thermometer; absent default-path inputs are data with present=false, explicitly flagged absent paths exit 9; writes only caller-named --json-out/--md-out files; zero network) -> tools/evolution_dashboard.py" ;;
    bus-feeder)  echo "cw.sh bus-feeder feed --swap SWAP.jsonl [--ledger P] [--dry-run] | status [--ledger P] [--swap F] | --selftest   # gap-ledger feeder for symbiosis swap packages (rocqwash-symbio/1 in, TODO-SEAT gap rows out; family-shape keyed, idempotent on id and fingerprint; the gap feed ledger is the only write face; zero network by design) -> tools/bus_feeder.py" ;;
    axiom-guard) echo "cw.sh axiom-guard --repo DIR [--out DIR] [--rocq BIN] [--coqchk BIN] [--allow-axiom NAME]... [--timeout SEC] [--keep] [--strict] [--strict-exclude PATH]... | --selftest   # repo-wide axiom guard (every .v compiled and tri-classified: compile-ok / compile-broken debt register / skip-no-toolchain; two-level detection on compile-ok files: per-theorem Print Assumptions census plus the authoritative coqchk -o kernel recheck; Closed zero axioms, empty default whitelist; --strict strict mode: compile-broken and trust-surface alarm files red (default debt, verdict-neutral); --strict-exclude strict-gate scope entry (repeatable): under --strict a file under it contributes no red of any kind and is named in the report's strict_excluded face, trust-surface alarms never excludable, inert without --strict; --selftest frozen offline vector group; write faces: the caller-named --out report and the private temp workdir only; rc 0=PASS 1=red 2=usage 9=fail-loud missing binary 111=honest skip unconfigured toolchain; ROCWASH_ROCQ/ROCWASH_COQCHK env gating; zero repository writes) -> tools/axiom_guard.py" ;;
    source-fetch) echo "cw.sh source-fetch --url URL [--sha256 HEX] [--sha256-source URL] [--mirror URL] [--trap-sniff] [--out DIR] [--timeout SEC] [--retries N] | --selftest   # audit fetch face (dual-source cross-pin, sha256 pin from caller or CI-source file, HTML-trap sniff, NETRED backoff; honest-unverified and net-gated states are data) -> tools/source_fetch.py" ;;
    sweep-verdict) echo "cw.sh sweep-verdict --lanes DIR [--expected-red FILE] [--out FILE] | --selftest   # batch sweep judge (per-lane result ledgers union-deduped into a GREEN/EXCEPTION/MISSING verdict table; expected-red interlock with baselinediff semantics) -> tools/sweep_verdict.py" ;;
    release-chain) echo "cw.sh release-chain --issue N --release-title T --assets DIR [--zenodo-meta FILE] [--repo OWNER/NAME] [--stage 1|2|3|4] [--dry-run] [--confirm-publish] | --selftest   # release chain planner (issue body -> GitHub Release per-asset -> Zenodo deposit, three gated layers; dry-run by default, publish needs --confirm-publish; URLs and DOIs are taken verbatim from service responses) -> tools/release_chain.py" ;;
    claim-watch) echo "cw.sh claim-watch --config FILE [--round-label L] [--ledger FILE] [--actor A] | --offline-selftest   # conclusion-level claim watch (the eight RH signals + three NS/Euler triggers from the seed config; machine-readable status endpoints; heartbeat silent-death and unverifiable registration; append-only actor-namespaced round ledger; live face) -> tools/claim_watch.py" ;;
    axiom-sweep) echo "cw.sh axiom-sweep --root FILE|DIR [--json OUT] [--snapshot OUT] [--baseline SNAP] [--allow-axiom NAME]... | --selftest   # per-theorem Lean axiom-closure classifier (#print axioms via the target's own lake env; CLEAN / BENIGN-STANDARD trio / SORRY-ALARM / CUSTOM-AXIOM-ALARM / PRIVATE-COVERED / UNPARSED; closure snapshot plus baseline diff_alarm) -> tools/lean_axiom_sweep.py" ;;
    numeric-probe) echo "cw.sh numeric-probe --claim FILE [--out FILE] | --selftest   # numerical claim verifier (stdlib exact arithmetic executes rational-bound and interval-containment claims; transcendental plans stay honestly PLANNED) -> tools/numeric_probe.py" ;;
    prm-ledger) echo "cw.sh prm-ledger [--append ROW.json] [--read] [--state] [--domain NAME] [--ledger FILE] | --selftest   # PRM calibration ledger face (append/read/state over docs/prm-calibration-ledger.jsonl; schema rocqwash-prm-ledger/1, idempotent seen set, append-only) -> tools/prm_ledger.py" ;;
    prm-pack) echo "cw.sh prm-pack --spec FILE [--spec-dir DIR] [--out FILE] [--rubric-ver VER] | --selftest   # PRM evidence-pack packer face (pack-spec json to schema pack; --spec-dir batch face) -> tools/prm_pack.py" ;;
    prm-route) echo "cw.sh prm-route [--verdict {MATCH,MISMATCH,INSUFFICIENT}] [--grade {G1,G2,G3}] [--confidence {HIGH,MED,LOW}] [--out FILE] | --selftest   # PRM routing face (deterministic verdict/grade/confidence to route row) -> tools/prm_route.py" ;;
    prm-score) echo "cw.sh prm-score --rows FILE [--out FILE] | --selftest   # PRM calibration scorer face (rows json array to calibration score json) -> tools/prm_score.py" ;;
    verify-prm-install) echo "cw.sh verify-prm-install [--faces-dir DIR] [--manifest FILE] | --selftest   # one-shot install verifier for the PRM faces (four-face selftest battery plus MANIFEST md5 comparison) -> tools/verify_prm_install.py" ;;
    prm-gt-backfill) echo "cw.sh prm-gt-backfill --prereg FILE --gt FILE --out FILE | --selftest   # PRM ground-truth backfill face (byte-surgical single-token replacement, JSON round-trip verified, md5 re-pin) -> tools/prm_gt_backfill.py" ;;
    prm-vocab-bridge) echo "cw.sh prm-vocab-bridge --route {MATCH,MISMATCH,INSUFFICIENT} [--grade {G1,G2,G3}] | --selftest   # PRM route-to-ledger vocabulary bridge (auto-translate with the mapping logged, zero silent rewording) -> tools/prm_vocab_bridge.py" ;;
    prm-mirror-census) echo "cw.sh prm-mirror-census --dir DIR [--verbose] | --selftest   # PRM mirror-face census pre-flight (eight expected faces tri-state, per-face md5) -> tools/prm_mirror_census.py" ;;
    statement-coq-gate) echo "cw.sh statement-coq-gate --file FILE [--verbose] | --selftest   # Coq/Rocq statement-face grammar gate (statement extraction plus the toy-proof scan) -> tools/statement_coq_gate.py" ;;
    ci-knowledge-validate) echo "cw.sh ci-knowledge-validate [--knowledge FILE] [--crosswalk FILE] [--phases FILE] [--anchor-ledger FILE] [--out FILE] | --selftest   # knowledge-intake gate: validate a ci-knowledge.json update against the schema, the anchor forms, the S07 crosswalk references, the phase vocabulary, and the anchor ledger (schema rocqwash-ci-knowledge-validate/1; findings are data, pass/fail travels in the report's ok field) -> tools/ci_knowledge_validate.py" ;;
    count-faces-gen) echo "cw.sh count-faces-gen [--repo DIR] [--print] [--apply] [--json OUT] | --selftest   # count-face derivation source (generate / verify / apply; count_guard is the check-only gate) -> tools/count_faces_gen.py" ;;
    prm-ci-knowledge) echo "cw.sh prm-ci-knowledge --symptom TEXT [--phase PH00-PH05] [--gate NAME] [--id ID] [--limit N] [--out FILE] [--knowledge FILE] | --selftest   # CI knowledge query face (symptom/phase -> constraints, gates, techniques, fixes) -> tools/prm_ci_knowledge.py" ;;
    skill-query) echo "cw.sh skill-query [--selftest] {list,query,batch,selftest} ...   # query skill manifests (paths-not-contents, verbatim slices, read-time md5) -> tools/skill_query.py" ;;
    statement-identity) echo "cw.sh statement-identity --claimed FILE --proven FILE [--out FILE] | --selftest   # two-face statement identity prober (claimed vs proven normalization, three-seam classification, uncast-region matrix) -> tools/statement_identity.py" ;;
    capability-index) echo "cw.sh capability-index [--mode full|summary] [--tool NAME] | --selftest   # capability index reader (full and summary modes plus single-tool query over the census masters; summary exists because the full index overran harness response caps) -> tools/capability_index.py" ;;
    axiom-audit) echo "cw.sh axiom-audit census --repo DIR [--json OUT] | --selftest   # Coq-side axiom audit (fixture-corpus census per coqc engine; declared axioms with file/line/form, reverse map, platform grades; live engine required) -> tools/axiom_audit.py" ;;
    vacgen-coq) echo "cw.sh vacgen-coq --from-v FILE|DIR [--taxonomy FILE] [--out DIR] [--limit N] | --selftest   # Coq-side statement ingestion and probe-cast planner (Rocq vernacular extraction, premise/conclusion split, data-driven taxonomy rows, Coq-L3 coverage; zero network zero compile) -> tools/vacgen_coq.py" ;;
    flaky-guard) echo "cw.sh flaky-guard --detect --log LOG [--json OUT] [--no-probe] | --probe CASE | --move CASE [--apply] | --restore CASE [--apply] [--green-rounds N] | --status | --selftest   # flaky quarantine guard, repair class E2-3 (isolation probe verdicts order-dependent vs content-red; --move quarantines into tests/advisory_roster.txt, the default suite drops it with ADVISORY-OUT and the CI flaky-watch lane keeps observing it; scope-checked against tools/repair_scope.py, budget 2 per class per branch, ledgered in docs/repair-ledger.jsonl; dry-run by default; --restore needs green-round evidence; findings and refusals are data, rc 0/1/2/9) -> tools/flaky_guard.py" ;;
    repair-scope) echo "cw.sh repair-scope --check PATH... | --classes | --selftest   # shared repair-scope exclusion table for the E2 guard family (runtime LEDGER8/CHECKERS read from certify/frozen8.py + the append-only ledger document + the frozen directory families; per-class writable faces and budget registry; --check exits 1 when any path is excluded, a refusal verdict is data) -> tools/repair_scope.py" ;;
    roster-resync) echo "cw.sh roster-resync [--repo DIR] [--apply] [--ledger P] [--json OUT] | --selftest   # roster count drift guard, repair class E2-2 (one-way recount from the run_tests.sh CASES roster into the doc_lint count lines of tests/README.md + README.md; the roster file is never written; scope-checked against tools/repair_scope.py, budget 2 per class per branch, ledgered in docs/repair-ledger.jsonl; dry-run by default) -> tools/roster_resync.py" ;;
    scheduler-lite) echo "cw.sh scheduler-lite [--gap-ledger P]... [--reports P]... [--rounds P] [--autonomy P] [--state P] [--ef-marker P] [--threshold N] [--interval-seconds N] [--now-utc ISO8601Z] [--out F] [--json] | --selftest   # TODO-SEAT threshold trigger planner for the jargon tier-B auto gear (verdict quiet | due | blocked; ignition gated on the EF all-green marker; dry-run by design: zero apply, zero commit, zero network) -> tools/scheduler_lite.py" ;;
    auto-merge) echo "cw.sh auto-merge --facts F [--head-branch BR] [--allow-prefix P] [--daily-cap N] [--ledger P] [--merge-sha SHA] [--post-merge {green,transient,content,unrecognized}] [--apply] [--json OUT] | --selftest   # X5 auto-merge gate judge plus safety rail (six-verdict mergeability enum merge-ok / hold-red / hold-conflict / already-landed / superseded-landed-elsewhere / escalate-unknown over caller-gathered facts; verdicts and rail outcomes are data rc 0, rail refusals rc 1; the five-sample calibration set S-1..S-5 pinned in --selftest; rail = supply/* head-branch whitelist + daily budget cap 3 + append-only merge ledger rows rocqwash-automerge/1 + the post-merge red revert arc: content prescribes git revert -m 1, transient a rerun window, unrecognized an escalation; zero network, dry run by default, --apply only appends ledger rows) -> tools/auto_merge.py" ;;
    jargon-map-sync) echo "cw.sh jargon-map-sync [--md P] [--map P] [--json P] | --apply | --selftest   # jargon map sync, md table -> seed JSON (detector-map superset absorbed into the apply map; single-form admission: parenthetical annotations stripped, em-dash cells land as rewrite_or_delete, slash alternations rejected, six note-guard markers rejected; existing entries preserved with their id/exempts/cross_track_note; exact count label; plan zero-write default, --apply writes the map) -> tools/jargon_map_sync.py" ;;
    repair-weekly) echo "cw.sh repair-weekly [--ledger P] [--date YYYY-MM-DD] [--out FILE] [--json P] | --record --class CLASS --target T --repair-outcome VALUE [--ticket K] [--evidence-file J] [--reason S] [--apply] | --selftest   # repair-outcome ledger weekly distribution face, repair class E6 (ISO-week per-red outcome census + class/ticket distributions; read-only over the ledger, --out/--json the only write faces; --record appends one per-red rocqwash-repair-ledger/2 row under the enforced vocabulary, --apply required) -> tools/repair_weekly.py" ;;
    selfevolve-round) echo "cw.sh selfevolve-round [--dry-run]   # one deterministic mechanical round, cron face (census jargon_apply --plan -> apply -> verify py_compile/bash -n hard gates + norm_lint/doc_lint advisory -> auto_round commit -> push -> dispatch the CI judge; frozen faces excluded by jargon_apply; zero qualifying fixes = clean no-op pass; apply residue != zero = fail-loud, no commit) -> tools/selfevolve_round.py" ;;
    pin-repair) echo "cw.sh pin-repair --selftest | --plan | --apply [--seed P]   # provenance-pin drift repair for the jargon seed map, triage row R15 auto-repair executor (re-signs drifted provenance.sources md5 pins behind the sync tool's zero-write plan IN-SYNC verdict; --plan writes nothing, --apply touches only md5 values and re-runs the seeds suite, red verify rolls back to the pre-apply bytes; not-IN-SYNC exits without touching the seed) -> tools/pin_repair.py" ;;
    learning-feedback) echo "cw.sh learning-feedback [--selftest]   # scheduling feedback face over the three standing ledgers (round ledger, round state, experience ledger read-only; casts schema rocqwash.scheduling-feedback/1 into docs/scheduling-feedback.json: the auto versus human-approved round split, the approval rate, the per-class breakdown, and the four-state repair outcome tally; missing or corrupt inputs land in the errors field, never guessed) -> tools/learning_feedback.py" ;;
    b-gate) echo "cw.sh b-gate [--selftest]   # B-level generalization threshold audit over the round records (3 instances, each grounded in at least 1 executed round; per-class instance and round counts, a per-class readiness verdict, and an explicit gap list into docs/b-gate-audit.json, schema rocqwash.b-gate-audit/1; counts are measured from the records, never inflated) -> tools/b_gate_audit.py" ;;
    tree-audit) echo "cw.sh tree-audit --root DIR [--json OUT] | --selftest   # read-only tree health audit over .lean/.v source trees (one JSON-line census; zero subprocess, zero network, zero tree writes) -> tools/tree_audit.py" ;;
    pipeline-lite) echo "cw.sh pipeline-lite [--plan F] [--gap-ledger P]... [--reports P]... [--rounds P] [--autonomy P] [--state P] [--ef-marker P] [--threshold N] [--interval-seconds N] [--now-utc ISO8601Z] [--gap-out F] [--render-gaps F] [--packet-out F] [--backfill F] [--draft-out F] [--b-gate-audit P] [--policy-ref S] [--stop-at {data,human}] [--json] | --selftest   # gap-to-admission pipeline executor, D2-2 data layer (verdict imported from scheduler_lite; rows enter PENDING; code-layer faces stay human-gated; zero network) -> tools/pipeline_lite.py" ;;
    anchor-guard) echo "cw.sh anchor-guard --repo DIR --manifest FILE [--out DIR] [--rocq BIN] [--coqchk BIN] [--timeout SEC] [--keep] | --selftest   # anchor and certificate guard for one module directory (manifest validation V1-V10; compile tri-classification; coqchk -o kernel baseline; per-anchor probe face; mutation kill matrix, zero kills = VACUOUS = red; env-gated rc 111 honest skip; write faces: the caller-named --out report and the private temp workdir; rc 0=PASS 1=red 2=usage 9=fail-loud 111=honest skip) -> tools/anchor_guard.py" ;;
    attest-join) echo "cw.sh attest-join [--attest F] [--report F] [--out F] [--basename-fallback] | --selftest   # side-by-side join of the cw.attest/v1 archive and the rocqwash.b-axiom-audit/1 report (juxtaposition on the exact module key, never an equality check; matched / matched_local / unmatched sides; read-only, zero network) -> tools/attest_join.py" ;;
    count-guard) echo "cw.sh count-guard [--repo DIR] [--json F] | --selftest   # six-face roster count reconciler (check-only: R1 tools count / R2 tree face / R3 MCP roster pair and docs/mcp.md tokens / R4 cw.sh route face / R5 routed-target face / R6 census declared-lag rc-neutral; cross-face inequality names both file:line faces and both values; rc 0 green / 1 drift / 2 missing-face) -> tools/count_guard.py" ;;
    lean-parity-crosswalk) echo "cw.sh lean-parity-crosswalk [--fixtures DIR] [--rocq-face] [--lean-face] [--rocq BIN] [--lean-sweep-json F] [--census-json F] [--snapshot F] [--baseline F] [--json F] | --selftest   # Lean/Rocq axiom parity crosswalk engine (five mirror proposition keys; mapping = axiom_audit.LEAN_PARITY_ROWS verbatim; Admitted <-> sorryAx mirror rule design-frozen; gated legs honestly SKIP; schema rocqwash.parity.lean-census/1) -> tools/lean_parity_crosswalk.py" ;;
    mutant-manifest) echo "cw.sh mutant-manifest --library F --module NAME.v [--families ID,ID] [--out F] | --selftest   # anchor_guard manifest skeleton generator (mutant rows verbatim from the frozen library; anchors empty by rule - the authoring checklist prints; unknown family id fail-loud rc 2; double-run byte-identical; zero network) -> tools/mutant_manifest.py" ;;
    coqtop-batch) echo "cw.sh coqtop-batch --input FILE [--coqtop BIN] [--timeout SEC] [--json F] | --selftest   # batch coqtop session with per-statement error classification (toplevel prompt chunks; nested proof prompts stay one chunk; honest skip rc 111 without a binary; zero network) -> tools/coqtop_batch.py" ;;
    qed-cost-lint) echo "cw.sh qed-cost-lint --file F.v | --tree DIR [--threshold N] [--gate] [--json F] | --selftest   # candidate Qed-cost lint (long non-fast Proof..Qed blocks nominate; vm_compute-family closure demotes; report-only default; design volume in docs/) -> tools/qed_cost_lint.py" ;;
    require-rewire) echo "cw.sh require-rewire --tree DIR --retire M --successor S [--out F] | --plan FILE [same flags] | --tree DIR --retire M --verify [--out F] | --selftest   # module-retirement rewiring orchestrator (plan -> wash_engine patch ledger -> standalone verify closure face; survivors fail loud rc 1; zero network, zero toolchain) -> tools/require_rewire.py" ;;
    independence-screener) echo "cw.sh independence-screener --manifest FILE --library FILE [--out F] | --selftest   # name-level independence screening (anchor manifest x mutant library; underscore-part collisions listed fail-loud rc 1; no-name rows recorded; screening is not proof; zero network) -> tools/independence_screener.py" ;;
    census-rescan) echo "cw.sh census-rescan --repo DIR [--tools DIR] [--only NAME,NAME] [--stand FILE] [--merge] [--out F] | --selftest   # census lane reproduction (AST word-face rows v1; --merge appends missing tools verbatim-preserving; meta generation split; zero network) -> tools/census_rescan.py" ;;
    manifest-repin) echo "cw.sh manifest-repin repin <id> [--repo-root DIR] [--manifest-dir DIR] [--sources-dir DIR] [--no-verify] [--dry-run] [--verify-tool PATH] | status [--manifest-dir DIR] | selftest | --selftest   # skill-manifest md5 repin (one-step pin write + skill_query selftest verify coupling; anchor drift surfaces rc 7 with the repinned pin standing; zero network) -> tools/manifest_repin.py" ;;
    capability-ratchet) echo "cw.sh capability-ratchet [--repo DIR] [--measure [--json [PATH]]] [--gate --baseline FILE] [--compare FILE] [--append FILE [--allow-dirty-anchor]] [--from-sha SHA] | --selftest   # nine-metric capability ratchet (append-only readings re-derived from source accounts, never hand-filled; unmeasured is null, never 0; --append is the only write face; zero network) -> tools/capability_ratchet.py" ;;
    repo-sync-status) echo "cw.sh repo-sync-status [--repo DIR] [--json OUT] | --selftest   # local repository sync offset reader (ahead/behind against the last fetched origin/main, {value, basis} fields, up_to_date verdict; zero network; unmeasurable is exit 9 with the reason) -> tools/repo_sync_status.py" ;;
    usage-audit) echo "cw.sh usage-audit --scan PATH [--repo DIR] [--json OUT] | --selftest   # sticky-consumption auditor (mcp__rocqwash__ word-face hits, not-applicable sections, live-roster classification, five-scenario coverage, stickiness propositions; unknown faces RED; zero network) -> tools/usage_audit.py" ;;
    net-diag) echo "cw.sh net-diag --action diagnose|prescribe|pool|repin [--symptom FAMILY] [--host HOSTNAME] [--target-ip IP] [--confirm-ip IP] [--unset-pin] [--skip-flush] [--json OUT] | --selftest   # network self-diagnosis with controlled repair (three lanes one typed verdict family; prescribe offline decision tree; pool hot/cold; repin audited controlled repair; --selftest zero network) -> tools/net_diag.py" ;;
    solve-check) echo "cw.sh solve-check --report PATH [--repo DIR] [--emit-card DIR] [--json OUT] [--pr-net] | --selftest   # SOLVE entry-gate checker and draft-card minter (five checks C1 completeness / C2 command word-faces / C3 roster face names / C4 physical evidence / C5 fuzzy duplicate; --emit-card drafts the promote-inbox skeleton; network leg gated --pr-net + ROCQWASH_MCP_ALLOW_NET default deny) -> tools/solve_check.py" ;;
    change-card-gen) echo "cw.sh change-card-gen [--repo DIR] [--anchor-sha SHA] [--out-dir DIR] [--json OUT] | --selftest   # CHANGE card generator and VERSIONS.json refresher (anchor-to-HEAD range plus roster/census deltas, one bilingual card with BREAKING markers; measured fields only, unmeasurable input exit 9; three frozen selftest vectors; zero network) -> tools/change_card_gen.py" ;;
    repo-sync-apply) echo "cw.sh repo-sync-apply --mode check|apply|verify [--repo DIR] [--target-sha SHA] [--json OUT] | --selftest   # repository alignment executor (check the net-gated offset+delta measurement, apply the elicitation-gated fast-forward pull with credential gate and rollback, verify the post-restart selftest+count_guard re-check; network faces gated ROCWASH_MCP_ALLOW_NET default deny) -> tools/repo_sync_apply.py" ;;
    skill-mirror-sync) echo "cw.sh skill-mirror-sync [--verify] [--canon DIR] [--mirror DIR]... [--json OUT] | --selftest   # skill-canon to distribution-mirror sync (registry-eligible mirror landing via the standard description key, deterministic synthesis on the mirror side, --verify read-only three-way md5 assertion, idempotent, zero network) -> tools/skill_mirror_sync.py" ;;
    mcp-shadow-client) echo "cw.sh mcp-shadow-client <tool> [--args JSON] [--json-out P] [--allow-net] | --selftest   # shadow-server MCP client, fresh spawn per call (fresh stdio server loads the fresh roster, elicitation auto-release, one JSON result line, zero writes outside the shadow-copy directory) -> tools/mcp_shadow_client.py" ;;
    *) return 1 ;;
  esac
}

# Passthrough execution (tool -> repo-root-relative script mapping; a missing script exits 9; with no args the one-line hint prints first, then passthrough)
run_tool() {  # $1=tool  $2=target-script (relative to ROOT)  rest=args passthrough
  local tool="$1" rel="$2"
  shift 2
  local script="$ROOT/$rel"
  if [ ! -f "$script" ]; then
    echo "cw.sh $tool: missing $rel" >&2
    exit 9
  fi
  if [ "$#" -eq 0 ]; then
    hint_for "$tool" >&2
  fi
  # Interpreter fallback chain (20261212; same form as tests/run_tests.sh): when
  # ROCWASH_PY is unset, probe the candidates in order and keep the first that
  # actually runs.  The Windows Store python3 alias silently exits rc=49 on some
  # hosts; "python" and "py" are the working fallbacks there.
  PY=${ROCWASH_PY:-}
  if [ -z "$PY" ]; then
    for cand in python3 python py; do
      if "$cand" -c "import sys" >/dev/null 2>&1; then
        PY="$cand"
        break
      fi
    done
  fi
  if [ -z "$PY" ] || ! "$PY" -c "import sys" >/dev/null 2>&1; then
    echo "FAIL-LOUD: PY=$PY does not run on this host (store alias or broken shim?) - set ROCQWASH_PY=<a working python> and retry" >&2
    exit 49
  fi
  exec "$PY" "$script" "$@"
}

case "${1:-}" in
  scan4)       shift; run_tool scan4       "scan/scan_v4_token.py"        "$@" ;;
  cure)        shift; run_tool cure        "wash/cure_applier.py"         "$@" ;;
  probe)       shift; run_tool probe       "wash/probe_engine.py"         "$@" ;;
  chain)       shift; run_tool chain       "tools/chain_graph.py"         "$@" ;;
  sync-ledger) shift; run_tool sync-ledger "tools/ledger_sync.py"         "$@" ;;
  erasure)     shift; run_tool erasure     "verify/erasure_classifier.py" "$@" ;;
  dual-scan)   shift; run_tool dual-scan   "scan/dual_scan.py"            "$@" ;;
  doctor)      shift; run_tool doctor      "tools/toolchain_dyld_doctor.py" "$@" ;;
  net-probe)   shift; run_tool net-probe   "tools/net_probe.py"           "$@" ;;
  triage)      shift; run_tool triage      "tools/ci_triage.py"           "$@" ;;
  union)       shift; run_tool union       "tools/registry_union.py"      "$@" ;;
  pushci)      shift; run_tool pushci      "tools/pushci.py"              "$@" ;;
  sentinel)    shift; run_tool sentinel    "tools/cw_sentinel.py"         "$@" ;;
  wash-shape)  shift; run_tool wash-shape  "tools/wash_shape.py"          "$@" ;;
  unclog)      shift; run_tool unclog      "tools/unclog.py"              "$@" ;;
  cw-doctor)   shift; run_tool cw-doctor   "tools/cw_doctor.py"           "$@" ;;
  doc-lint)    shift; run_tool doc-lint    "tools/doc_lint.py"            "$@" ;;
  netname-normalize) shift; run_tool netname-normalize "tools/netname_normalize.py" "$@" ;;
  select-audit) shift; run_tool select-audit "tools/select_audit.py"        "$@" ;;
  render-events) shift; run_tool render-events "tools/render_events.py"     "$@" ;;
  baseline-diff) shift; run_tool baseline-diff "tools/baseline_diff.py"     "$@" ;;
  dispatch)    shift; run_tool dispatch    "tools/red_dispatch.py"          "$@" ;;
  audit)       shift; run_tool audit       "tools/registry_audit.py"        "$@" ;;
  registry-fix) shift; run_tool registry-fix "tools/registry_fix.py"        "$@" ;;
  norm-lint)   shift; run_tool norm-lint   "tools/norm_lint.py"             "$@" ;;
  registry-regen) shift; run_tool registry-regen "tools/registry_regen.py" "$@" ;;
  contrib-intake) shift; run_tool contrib-intake "tools/contrib_intake.py" "$@" ;;
  evolve)      shift; run_tool evolve      "tools/evolve.py"              "$@" ;;
  vacgen)      shift; run_tool vacgen      "tools/vacgen.py"             "$@" ;;
  ci-triage)   shift; run_tool ci-triage   "tools/ci_triage.py"          "$@" ;;
  baseline-diff-facade) shift; run_tool baseline-diff-facade "tools/baseline_diff.py" "$@" ;;
  exp-append)  shift; run_tool exp-append  "tools/exp_port.py"          append "$@" ;;
  mcp-server)  shift; run_tool mcp-server  "tools/mcp_server.py"   "$@" ;;
  periscope)   shift; run_tool periscope   "tools/periscope.py"   "$@" ;;
  ai-flavor)   shift; run_tool ai-flavor   "tools/ai_flavor.py"   "$@" ;;
  ai-flavor-apply) shift; run_tool ai-flavor-apply "tools/ai_flavor_apply.py"   "$@" ;;
  auto-round)  shift; run_tool auto-round  "tools/auto_round.py"   "$@" ;;
  i18n-pipeline) shift; run_tool i18n-pipeline "tools/i18n_pipeline.py"   "$@" ;;
  i18n-translate) shift; run_tool i18n-translate "tools/i18n_translate.py"   "$@" ;;
  i18n-verify) shift; run_tool i18n-verify "tools/i18n_verify.py"   "$@" ;;
  jargon-apply) shift; run_tool jargon-apply "tools/jargon_apply.py"   "$@" ;;
  termbase)    shift; run_tool termbase    "tools/termbase.py"   "$@" ;;
  gap-cluster) shift; run_tool gap-cluster "tools/gap_cluster.py" "$@" ;;
  row-render)  shift; run_tool row-render  "tools/row_render.py" "$@" ;;
  calibration-ledger) shift; run_tool calibration-ledger "tools/calibration_ledger.py" "$@" ;;
  lean-sweep)  shift; run_tool lean-sweep  "tools/lean_sweep.py" "$@" ;;
  verdict-diff) shift; run_tool verdict-diff "tools/verdict_diff.py" "$@" ;;
  symbiosis-bus) shift; run_tool symbiosis-bus "tools/symbiosis_bus.py" "$@" ;;
  uplink)      shift; run_tool uplink "tools/uplink.py" "$@" ;;
  evolution-dashboard) shift; run_tool evolution-dashboard "tools/evolution_dashboard.py" "$@" ;;
  bus-feeder)  shift; run_tool bus-feeder "tools/bus_feeder.py" "$@" ;;
  axiom-guard) shift; run_tool axiom-guard "tools/axiom_guard.py" "$@" ;;
  source-fetch) shift; run_tool source-fetch "tools/source_fetch.py" "$@" ;;
  sweep-verdict) shift; run_tool sweep-verdict "tools/sweep_verdict.py" "$@" ;;
  release-chain) shift; run_tool release-chain "tools/release_chain.py" "$@" ;;
  claim-watch) shift; run_tool claim-watch "tools/claim_watch.py" "$@" ;;
  axiom-sweep) shift; run_tool axiom-sweep "tools/lean_axiom_sweep.py" "$@" ;;
  numeric-probe) shift; run_tool numeric-probe "tools/numeric_probe.py" "$@" ;;
  prm-ledger) shift; run_tool prm-ledger "tools/prm_ledger.py" "$@" ;;
  prm-pack) shift; run_tool prm-pack "tools/prm_pack.py" "$@" ;;
  prm-route) shift; run_tool prm-route "tools/prm_route.py" "$@" ;;
  prm-score) shift; run_tool prm-score "tools/prm_score.py" "$@" ;;
  verify-prm-install) shift; run_tool verify-prm-install "tools/verify_prm_install.py" "$@" ;;
  prm-gt-backfill) shift; run_tool prm-gt-backfill "tools/prm_gt_backfill.py" "$@" ;;
  prm-vocab-bridge) shift; run_tool prm-vocab-bridge "tools/prm_vocab_bridge.py" "$@" ;;
  prm-mirror-census) shift; run_tool prm-mirror-census "tools/prm_mirror_census.py" "$@" ;;
  statement-coq-gate) shift; run_tool statement-coq-gate "tools/statement_coq_gate.py" "$@" ;;
  ci-knowledge-validate) shift; run_tool ci-knowledge-validate "tools/ci_knowledge_validate.py" "$@" ;;
  count-faces-gen) shift; run_tool count-faces-gen "tools/count_faces_gen.py" "$@" ;;
  prm-ci-knowledge) shift; run_tool prm-ci-knowledge "tools/prm_ci_knowledge.py" "$@" ;;
  skill-query) shift; run_tool skill-query "tools/skill_query.py" "$@" ;;
  statement-identity) shift; run_tool statement-identity "tools/statement_identity.py" "$@" ;;
  capability-index) shift; run_tool capability-index "tools/capability_index.py" "$@" ;;
  axiom-audit) shift; run_tool axiom-audit "tools/axiom_audit.py" "$@" ;;
  vacgen-coq) shift; run_tool vacgen-coq "tools/vacgen_coq.py" "$@" ;;
  flaky-guard) shift; run_tool flaky-guard "tools/flaky_guard.py" "$@" ;;
  repair-scope) shift; run_tool repair-scope "tools/repair_scope.py" "$@" ;;
  roster-resync) shift; run_tool roster-resync "tools/roster_resync.py" "$@" ;;
  scheduler-lite) shift; run_tool scheduler-lite "tools/scheduler_lite.py" "$@" ;;
  auto-merge) shift; run_tool auto-merge "tools/auto_merge.py" "$@" ;;
  jargon-map-sync) shift; run_tool jargon-map-sync "tools/jargon_map_sync.py" "$@" ;;
  repair-weekly) shift; run_tool repair-weekly "tools/repair_weekly.py" "$@" ;;
  selfevolve-round) shift; run_tool selfevolve-round "tools/selfevolve_round.py" "$@" ;;
  pin-repair) shift; run_tool pin-repair "tools/pin_repair.py" "$@" ;;
  learning-feedback) shift; run_tool learning-feedback "tools/learning_feedback.py" "$@" ;;
  b-gate) shift; run_tool b-gate "tools/b_gate_audit.py" "$@" ;;
  tree-audit) shift; run_tool tree-audit "tools/tree_audit.py" "$@" ;;
  pipeline-lite) shift; run_tool pipeline-lite "tools/pipeline_lite.py" "$@" ;;
  anchor-guard) shift; run_tool anchor-guard "tools/anchor_guard.py" "$@" ;;
  attest-join) shift; run_tool attest-join "tools/attest_join.py" "$@" ;;
  count-guard) shift; run_tool count-guard "tools/count_guard.py" "$@" ;;
  mutant-manifest) shift; run_tool mutant-manifest "tools/mutant_manifest.py" "$@" ;;
  coqtop-batch) shift; run_tool coqtop-batch "tools/coqtop_batch.py" "$@" ;;
  qed-cost-lint) shift; run_tool qed-cost-lint "tools/qed_cost_lint.py" "$@" ;;
  require-rewire) shift; run_tool require-rewire "tools/require_rewire.py" "$@" ;;
  independence-screener) shift; run_tool independence-screener "tools/independence_screener.py" "$@" ;;
  census-rescan) shift; run_tool census-rescan "tools/census_rescan.py" "$@" ;;
  manifest-repin) shift; run_tool manifest-repin "tools/manifest_repin.py" "$@" ;;
  lean-parity-crosswalk) shift; run_tool lean-parity-crosswalk "tools/lean_parity_crosswalk.py" "$@" ;;
  capability-ratchet) shift; run_tool capability-ratchet "tools/capability_ratchet.py" "$@" ;;
  repo-sync-status) shift; run_tool repo-sync-status "tools/repo_sync_status.py" "$@" ;;
  usage-audit) shift; run_tool usage-audit "tools/usage_audit.py" "$@" ;;
  net-diag) shift; run_tool net-diag "tools/net_diag.py" "$@" ;;
  solve-check) shift; run_tool solve-check "tools/solve_check.py" "$@" ;;
  change-card-gen) shift; run_tool change-card-gen "tools/change_card_gen.py" "$@" ;;
  repo-sync-apply) shift; run_tool repo-sync-apply "tools/repo_sync_apply.py" "$@" ;;
  skill-mirror-sync) shift; run_tool skill-mirror-sync "tools/skill_mirror_sync.py" "$@" ;;
  mcp-shadow-client) shift; run_tool mcp-shadow-client "tools/mcp_shadow_client.py" "$@" ;;

  help|-h|--help)
    if [ "$#" -ge 2 ]; then
      if hint_for "$2"; then
        exit 0
      else
        echo "cw.sh help: unknown tool: $2 (legal: scan4|cure|probe|chain|sync-ledger|erasure|dual-scan|doctor|net-probe|triage|union|pushci|sentinel|wash-shape|unclog|cw-doctor|doc-lint|netname-normalize|select-audit|baseline-diff|render-events|dispatch|audit|registry-fix|norm-lint|registry-regen|contrib-intake|evolve)" >&2
        exit 2
      fi
    fi
    usage
    exit 0 ;;
  "") usage; exit 0 ;;
  *)
    echo "cw.sh: unknown tool: $1 (legal: scan4|cure|probe|chain|sync-ledger|erasure|dual-scan|doctor|net-probe|triage|union|pushci|sentinel|wash-shape|unclog|cw-doctor|doc-lint|netname-normalize|select-audit|baseline-diff|render-events|dispatch|audit|registry-fix|norm-lint|registry-regen|contrib-intake|evolve|help)" >&2
    usage >&2
    exit 2 ;;
esac
