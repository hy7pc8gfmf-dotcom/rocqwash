# Constraint blocks, canonical copy (verbatim-copyable; paste into scripts as shared discipline strings when casting a package)

> Usage: declare as `const ZERO = "..."` style shared-discipline-string constants and copy into the ask per seat shape (string concatenation `+ TECHDOC +` and similar interpolation paths). **A shared discipline string is a cache-fragile point**: amending one string invalidates the cached prefix of every ask that contains it -- work orders must mark these "do not modify lightly". Placeholders `<TECHDOC>` / `<SANDBOX>` / `<CANON>` are replaced by configured constants at script build time.

> Note on canons: this English file is the public distribution copy. The working Chinese canonical lives in the local skill install (`references/constraint-blocks.md` in the skill directory); the two are maintained in parallel, and the Chinese copy governs internal dispatch wording.

## 1. Step-zero, three gates (ZERO; embed in every seat persona/ask; variants swap face 3 only)

```
Step zero, three gates: 1. load skills (<skill list>; load if present locally; if absent, follow the package discipline and keep working)
2. search the card library (<card list>; if absent, follow the package discipline)
3. read the technical document <TECHDOC> (discipline digest + CONSTRAINTS.md red-line canon + mechanical-gate tooling) + <canon path>
```

Skills/cards are paired per ticket kind (examples):
- Rocq compile ticket: skills `cw-ci-sop` + `coq-toy-replacement`; cards `red-line-law-path-a` / `certification-and-gates-iron-laws` / `coq-rocq-pitfall-precedents` / `workflow-ask-zeroth-step-law`
- NETRED ticket: add `referee-pool-reverse-analysis` (fetch-before-cite) + `hosts-dns-poison-workaround`
- papers ticket: skill `cw-paper-sop`; cards `submission-surface-register-discipline` / `artifact-verifier-design-law` / `paper-bilingual-sync-discipline` / `paper-self-limit-dedup-doctrine`
- Lean ticket: Rocq-compile card list + `k12-ciform-harvest` (four-gate mapping analogy)
- Card library root: `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/` (if absent, follow the package discipline and keep working)

**Appendix: compact routing table for six scenarios (sticky item 2, user directive 20261129; mechanically appended to every seat's step-zero block; canonical form of the SKILL.md routing-table injection rule)**:
```
Routing table (six scenarios; appended per seat): A audit chain: net_probe / vacgen / axiom_sweep / exp_append / gap_cluster.
B tree: capability_index / doc_lint / registry family. C evolution: b_gate / learning_feedback / scheduler_lite / capability_ratchet.
D landing: source_fetch / sweep_verdict / release_chain. E environment: smoke / cpu_guard.
F network ops: net_diag (diagnose / prescribe / repin; elicitation gate) + mirror-feed pointers.
Faces relevant to this seat: <caster picks 2-4 faces by seat duty; list explicitly>
Call duty: this seat owns the faces above -- at start, run `LocalToolSearch select:mcp__rocqwash__<tool>` and call for real; when a face does not apply, record the reason and the substitute form in the script comment and in the receipt section [not-applicable register]; silence is forbidden.
Symptom trigger: ls-remote fails or API returns 000 -> run net_diag before anything else.
```
Placeholders `<...>` are configured at package build time. The routing-table line and the step-zero three gates are both shared discipline strings (cache-fragile; do not modify lightly).

## 2. Comment normalization + internationalization + English-ization (COMMENT)

**Rocq/Lean compiled-module form**:
```
Comment normalization + English-ization (user directive 20261025; mandatory for compiled modules): newly cast or reshaped
files carry the five-field English header (whitepaper v1.10 form: ticket id / statement-face list / source-routing
declaration / compile command line / related registrations; same-shape precedent = path to the same-shape file)
+ English `Section n` banners + per-step comments in English only + no CJK tokens in comment faces
+ no accidental comment close `L*)` inside comments (the U+2217 asterisk precedent)
+ provenance ledger kept outside the file, carried by the receipt (never written into file headers)
+ gate4_comment_guard.py mechanical scan kept on record
(for English files outside its blind spot -> the human ten-point English checklist rides the receipt; both tracks are mandatory)
```

Lean form replaces the tail: `gate4 is a Rocq-side tool, not applicable; the human ten-point checklist (five-field header / banner / per-step / provenance / no CJK) rides the receipt as self-check`.
Lean header field variant: compile command line = `lake build`; comment marker `--`.

**Markdown deliverable form**: `deliverable title line bilingual (Chinese topic + English title line) + table headers in English (File / Bytes / md5 / Class column names in English)`.

## 3. Prop-leakage barrier (PROP)

**Rocq form (gate6 + gate7 dual gates active)**:
```
Prop-leakage barrier (red lines v2.4; gate7 red-on-growth = any addition goes red; the register is frozen, zero new rows):
for each new statement, classify every consumption site by census -- data-carrying statements must use an informative
carrier (bool / Id / sigT; a Prop face extracts to __ = violation); proof-bridges are registered with first-hand
consumption-site evidence (first-hand capture only; reporting a bare Prop token count is forbidden); new bare-Prop
data-consumption statements are forbidden.
gate6 <GATES>/gate6_statement_census.py --tree <sandbox> --gate (rc=0 clean / 1 = regression red, fail loud / 2 = IO)
+ gate7 <GATES>/gate7_extract_run.py fixed build reports Obj.magic=0 verbatim (timeouts tiered: <=50 -> 240s,
>50 -> 600s; never raise a timeout to fabricate a pass; never use the 20261104 defective build; the official
full-name census is the only counting convention)
```

**Lean form (isomorphic to gate7 red-on-growth)**:
```
Prop-leakage barrier (Lean context): 1. zero real-statement hits for sorry/admit (command grep or python -I; bare
grep is forbidden -- the ugrep shim skips empty results silently).
2. native_decide is forbidden (it trusts the extension).
3. any new axiom declaration = red, fail loud (red-on-growth).
4. #print axioms per theorem -- only propext / Classical.choice / Quot.sound are tolerated (mathlib register
tolerance); any sorryAx hit is red; report counts verbatim with the receipt.
5. gate6/gate7 are Rocq-side tools, not applicable; these two gates are their Lean counterparts; register this
mapping in the receipt.
```

**Zero-compile form**: `Prop-leakage face not applicable (zero-compile module); register this qualifier in the receipt`.
**papers form**: `mechanical gate = verifiers run live (verify_*.py; CI anchor invariants + polluted-sample rejection); gate6/gate7 registered as not applicable`.

## 4. Thermal control (THERM)

```
Local form: every compile is wrapped by <GUARD> (-TempLimit 98 -AllowG3; directive 37: thermal readings are logged,
not gated -- launch as scheduled; precedent: coqchk 40m24s at 96-97 C). Stagger compiles across seats on one
machine by 20s; no concurrent compiles in one slot; without -AllowG3, G3 fires zero rounds.
Remote form: every compile is wrapped by the local thermal rules of that environment (directive 37: readings logged,
not gated -- launch as scheduled; a HARDFAULT-grade "maintenance shutdown recommended" reading is likewise a
no-launch trigger). Stagger seats by 20s.
```

## 5. NETRED (credentials face)

```
NETRED discipline: credentials ride each seat's own channel (netrc / API); check /rate_limit first (the rate pool
is shared across seats); batch + spacing + backoff, never saturate; every branch that reads a fetch failure must
handle "failure does not imply drift"; <collision-class red lines, if any>; the NETRED register records every
fetch including failures, riding the receipt.
```

## 6. Escalation channel (UPGRADE; adjust triggers per ticket kind)

```
Escalation channel (a trigger sets ok=false and escalates via blockers; never continue on a failing state):
<trigger list -- e.g. window-class spend > 18 shots; missing interface; statement face needs a real change;
repair exceeds 0.5 seat-days; new defective files; Require exceeds the shipped base; same-name PR appears;
a discipline-block violation is found>
```

## 7. Papers-form trio (REGISTER / BOUNDS / MINIMAL)

```
REGISTER: five forbidden families for submission-surface register (user directive 20261110; highest pressure):
1. mock-review narratives; 2. process-role batch tokens (seat / round / wave / receipt / KB / R2 / workflow /
dwfrun and kin are forbidden on the submission surface); 3. internal ids stripped of prefixes, content kept;
4. role and attribution wording; 5. corresponding English terms -- the surface states only what was done and
what was measured; the three past-tense retention classes stand. The defense is a mandatory sweep after the
edits land (command grep or Python; bare grep is forbidden -- the ugrep shim skips empty results silently),
never per-spot self-discipline.
BOUNDS: <promotion/limitation composites, three-overreach rule, transcribed clause by clause -- e.g. C1 receipt :74-77>
MINIMAL: minimal-diff law (exactly N changed lines, every other byte untouched; assert line-by-line against the
backup) + bilingual sync law (Chinese wave edited first -> EN wave mirrors by sentence patch -> the five gates
re-verified; the bilingual delta ledger is the only sync ledger) + backup first (ls-assert the full _bak set
before casting).
```

## 8. Cache hit-rate pattern, seven laws (script header comment + work order must carry)

```
Seven cache laws: 1. named seats are the cache key (renaming invalidates all cache). 2. ask text carries zero
volatile values (no timestamps / run ids / seat-name variables / embedded counters). 3. tunable constants live
only in control flow and configuration lines. 4. world.run is fully recorded (amend/replay costs nothing).
5. asks pass paths, not contents. 6. upstream typed results are injected safely (byte-identical replay).
7. amend touches control flow / thresholds only, never ask text.
Three supplements: configuration lines are configured once and never edited (editing recomputes the whole
base); shared discipline strings are never modified lightly (modifying one invalidates every ask containing it);
tracks are independent (one failed track voids only that track; for a long replay phase interrupted, prefer
Resume over amend).
```

## 9. Shared-discipline-string declaration sample (script header)

```ts
// Configuration lines (verify line by line before the receiving session starts; after configuration, amend must
// not change them -- a change recomputes the whole base).
const ORD = "..."; const SBX = "..."; const RECEIPT = "...";
const ZERO = "Step zero, three gates: ..."; const PROP = "Prop-leakage barrier: ..."; const COMMENT = "Comment normalization + English-ization: ...";
const THERM = "..."; const NETRED = "..."; const UPGRADE = "...";
// Cache hit-rate pattern, seven laws (read at amend time): ... (all eight lines)
```

## 10. Typed-result `standards` field sample

```ts
interface XResult {
  /** Whether everything passed. */
  ok: boolean;
  /** Absolute path of the deliverable. */
  xxxPath: string;
  /** Ledger fields for per-face detail... */
  detail: string;
  /** Blocking items. */
  blockers: string[];
  /** This seat's step-zero three-gate execution list (skills / cards / technical docs) -- auditable. */
  standards: string;
}
```

## 11. Precedent pointers

The six-package precedents and the two master precedents live in SKILL.md section six; pitfall details live in the memory cards (workflow-package-f123v-f4-20261112, workflow-dispatch-preference, coq-rocq-pitfall-precedents, hosts-dns-poison-workaround).

## 12. Seat-level constructive red lines (CONSTRUCT; whitepaper v2.5 six laws condensed; embed in compile-seat asks; Rocq form)

```
Constructive red lines (seat level; whitepaper v2.5 six laws condensed; purely constructive / Set class / Prop
leakage strictly forbidden):
1. Purely constructive (law 1, four semantic bans): zero global assumptions (Axiom / Parameter / Conjecture /
global Variable / unresolved evar holes); zero proof abandonment (Admitted / admit / Abort); zero check
weakening (Unset Guard Checking / Unset Positivity Checking / uncleared Program Obligations); zero classics
and choice (Classical / classic / excluded_middle / FunctionalExtensionality / ProofIrrelevance / classical
reals). The kernel verdict = Print Assumptions returning Closed (the only standard; token lists are
pre-screening only). lia/lra legacy surface is frozen (touching it triggers re-certification; new files must
not end main theorems with a solver).
2. Set class (law 2, path A as the only constraint; Prop leakage strictly forbidden): every named construction
(definitions / theorems / helper lemmas / field positions) is carried by Set + every predicate position uses a
decidable Set form (QltT / QeqT family) + zero Prop components at embedded positions + zero new Prop
statements (register frozen; legacy sunset enforced; born-clean tier = new files self-certify zero
exceptions). Constructive Prop derivation inside a proof body is legal but must shrink wave over wave (the
receipt carries the in-body Prop consumption list). The verdict spectrum = the registered target spectrum;
cross-spectrum verdicts must not substitute for each other.
3. Substance law (law 3, with the transparency directive): mission statements carry a substantive derivation
chain in their proof body (case analysis / induction / computation chains -- a single exact / reflexivity with
an empty shell is a violation). Definitions and non-trivial constructive theorems are always Defined
(transparent) -- whenever transparency is possible, Qed is not. Only transparent computation content can
participate in later computation / vm_compute / extraction (Qed seals the proof term = the data-carrying
theorem loses its computation content; links to law 4a). Qed is retained for: 1. pure Prop proof bridges
(erased at extraction; Qed is harmless there); 2. cases with measured cost of transparency (a giant proof term
explodes downstream compile / memory) plus an explicit registered waiver (receipt carries the reason and the
cost ledger) -- the lazy "default Qed" is forbidden. Auxiliary structural lemmas are exempt (scoped to the
mission statement; consumed means meaningful). If only a trivial form is possible, state the reason and the
escalation direction explicitly.
4. Extraction execution (law 4; ladder 4a-4d, never skip a rung): 4a extractable (extraction diff loses no
names + Obj.magic=0); 4b executable (ocamlc compiles + sample runs without crashing); 4c usable (outputs
match the documented contract item by item; a process exit 0 is never usable-evidence); 4d well-behaved
(performance bounds quantified into module docs; exceeding the measured bound = failing; the only waiver is a
four-part registered exception: loud declaration + reason + improvement path + sunset re-review).
5. Honest interfaces (law 5): an undecidable premise is either discharged (supply theorem) or disclosed via an
explicit interface (Set-carried + accompanying doc); unprovable claims are registered in rLPO reduction form;
the honesty boundary is declared alongside.
6. Signature stability (law 6): changing an exported signature requires a migration ledger (old -> new |
downstream consumers as file:line) -- check the ledger before archaeology on downstream cascades.
Exception master rule: an exception without registration = violation. Exceptions enter the closed register
only (class / name list / mechanical control / sunset re-review). Triple verification = seat self-check +
mechanical check (gates) + independent re-review (green verdicts over-provisioned, red precedents recorded).
Canon chain = shipped CONSTRAINTS.md (in-repo execution code) -> whitepaper v2.5 (conflicts resolve upward).
```

## 13. Terminology and register discipline (TERMS; dual-track for submission/comment faces)

```
Terminology and register discipline (dual-track boundary: work orders / receipts / scripts are internal
engineering documents and may use internal language -- submission-face and comment-face text produced by seats
is cleaned per 1 and 2; the cleaning duty belongs to the producer and is never shifted to the consumer):
1. Comment face: the jargon -> standard-phrase mapping canon is the comment-normalization whitepaper section 4
(D:/ComplexAnalysis/规范术语/注释规范白皮书-v1.0-20260921.md; the yardstick is "would a mathlib reviewer accept
this sentence"; doubtful items are registered for main-session final ruling and backfilled) plus its 4.5
retired-process-phrase list (seat / wave / receipt / work order / ledger / apply / pending dispatch / closeout
/ campaign / register / current state / reconciliation / re-pin / final assembly / master copy and kin --
forbidden on submission and comment faces; usable in internal engineering documents; no exemption for
supplementary material submitted for review).
2. Narrative face: the single maintenance point for the terminology table =
D:/ComplexAnalysis/规范术语/术语表-通用-项目级-20260921.md (old name -> standard form -> English, three columns;
20261020 current mapping = window-separation family; rule 0 of the standard-meaning direct-use principle:
terms native to the community and toolchain are used in their standard meaning without redefinition; each
doc's terminology table only collects self-introduced notation and an abbreviation index) + the AI-flavor
token register section 4.6 (Chinese banned: 赋能 / 抓手 / 闭环 / 底层逻辑 / 组合拳 / 降本增效 / 全链路 / 内容矩阵 /
深度剖析 / 深耕; English avoided: delve / underscore / leverage / foster / showcase / meticulous / intricate /
nuanced / multifaceted / interplay / holistic / pivotal / realm / tapestry, plus the sentence families
"It is worth noting that" / "In the realm of" / "serves as" / "plays a crucial role in" / "sheds light on" /
"paves the way for" / Furthermore-Moreover-Additionally paragraph-opening chains / not only...but also, and
em-dash asides at <= 1 per 1,000 characters).
3. Terminology additions and revisions touch the single maintenance point only (a work order never stands up
its own glossary).
```

## 14. Rocq-form mechanical rules for comment revision (comment whitepaper section 6; embed when touching comments of existing files)

```
Comment-revision mechanical rules (comment whitepaper section 6; Rocq form):
Line count 1:1 iron rule (comment revision is line-for-line, swapping comment text only; no added, deleted, or
merged lines; cross-line reflow keeps total line count and break positions unchanged)
+ trailing CR conservation (editing a CRLF file must keep \r on every line; the T10 seat precedent: a dropped CR
was caught by the stripped-equality gate)
+ stripped-equality gate (nested-comment stripping before vs after must be byte-equal = the mechanical proof of
zero semantic change)
+ the .(* lexical trap (Rocq 9.x lexifies a (* immediately after a period into a term-level projection -- a
comment must not follow a period directly; whitespace must separate them)
+ the gate4 --tree empty-scan pocket (_-prefixed probe files are excluded by scan_tree; files outside the guard
domain are passed explicitly via --file, which is the canonical procedure)
+ the .v.v / .v.orig fake-green ban (batch-scan loops must assert UNREADABLE=0; delivery directories must not
keep double-suffix residue)
+ the --json - stray-file pocket (stdout redirection not drained immediately drops a negative-name stray in the
cwd; JSON always goes through a pipe or an explicit path)
+ token declaration-zone shadowing re-scan (after a replacement lands, re-scan that line against SEAT_RE; one
scan never clears it)
+ registry text fields consume comment review too (order.txt stable-id column comments and UpReqIndex ng_ block
descriptions; registry data itself is never touched while cleaning)
+ in-tree .vo is never rewritten (compiles always use -o into a temp directory; the trust cache is untouched)
```

## 15. Session attribution (SIGN; 20261113 revision; precedent = the dzzf 480b1685 attribution case)

```
Session attribution law (user directive 20261108 extended to receipts and card segments; a shared account can
only attribute by reading body text):
1. Every session's receipt head-note first line / memory-card segment first line carries a signature line =
"王小哥 (<line name> · <session tag>)" (line name = e.g. vacuity audit line / y dispatch line; session tag =
the opening date or the session's first run short id). Bare self-reference ("this session" / "this seat") is
forbidden as attribution; with multiple forks of one line alive, readers cannot tell them apart (precedent: a
dzzf closeout consumer had to ask "is this yours?" and the journal owned_by field had to be checked to rule).
2. Cross-session annotations of another seat's card segment must be marked [annotated] plus the annotator's own
signature (silent continuation of another seat's paragraph is forbidden).
3. When casting a package, embed this block's summary sentence into the shared discipline string (tail of ZERO:
"attribution law = the receipt head-note first line carries 王小哥 (<line name> · <session tag>); bare
self-reference is forbidden") -- a receiving seat that works from the package signs automatically.
```

## 16. User standing-injunction canon (INJ; user directive 20261214; zero-step upgraded from three passes to four)

```
Zero-step FOUR passes (user order 20261214, every mint; pass ④ rides every seat ask as a shared discipline
string; four fork points adjudicated via AskUserQuestion the same day, all resolved to the recommended form):
①load skills ②search card library ③read SHARED/techdoc ④Read D:/ComplexAnalysis/attn/跨线资产/用户常令卷-20261214.md
(the user's twelve standing injunctions; this section is the pointer, the canon file is the single authority -
paths-not-contents; never fork the wording here, amend the canon and this pointer follows)
Compressed outline (inline ONLY when the ask cannot afford the Read):
- language five gates: internationalization / standardization / English-facing / no jargon / no engineering-speak / no AI-flavor
- hard defaults on any workflow wording: CreateWorkflow mandatory + max_concurrency 16 + PRM self-hosting chain
  embedded + one nine-field feedback row per seat (no per-wave re-declaration needed)
- align-before-PR: align the cloud tip before PR assembly, assemble on the aligned base, then push the PR
- cache KPI: every wave receipt carries the measured cache-hit-rate (harness cached_steps); an amend round under
  98% is flagged red into the KPI account (visible and non-blocking per adjudication)
- package return: outputs zip to D:/ComplexAnalysis/OUT (this side) or ~/Downloads/ (祖光照 side); incoming
  重件必看.zip and PRM-发行包.zip are extracted on receipt
- pure-constructive red lines (zero axiom / assumption / premise / temporary axiom / skip / admit / Prop-leak)
  + engineering-value law: extracted code is NOT compliant merely by being extractable - it must carry engineering value
- MCP three laws + seven-field chain schema (claim/source/cert/prior/bound/gaps/chainType) + GAP-[mainline]-[n]
  explicit registration + paths-not-contents + shared discipline strings + dual-form index (INDEX.md §0 MCP
  routing table + index.json with skills/mcp_tools fields)
```
