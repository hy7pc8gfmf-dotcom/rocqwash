# -*- coding: utf-8 -*-
# Merge-seat emitter for tokens-hooks-decision.json (ask-cast schema, strict).
# Pure stdlib, zero network, fail-loud, selftest built in. ASCII filename.
# Run: python -I emit-tokens-hooks-decision.py   (cwd = hooks dir or pass abs path)
import json, os, re, sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tokens-hooks-decision.json")


def tok(token, subgraph, parent, blast, closure, nonred, economy):
    return {
        "token": token,
        "subgraph": subgraph,
        "parent": parent,
        "criteria_lines": [
            "C-demand: PASS - routing atom on disk (routing.jsonl, wc=8 re-run by merge seat)",
            "C-blast: " + blast,
            "C-closure: " + closure,
            "C-nonredundancy: " + nonred,
            "C-economy: " + economy,
            "verdict: ACCEPT",
        ],
    }


tokens = [
    tok("#live", "RT-01", "root",
        "PASS - 12 <= 16 (ci_triage 1 + sentinel_status 1 + pushci_status 1 + tasks_create/status/result 3 + six-redline acceptance 6; R2 counting; cap 16 legal this round per cost-model J3 P1 user round order)",
        "PASS - symptom -> ci_triage 4-way triage -> action -> six-redline acceptance -> sentinel/pushci watch, closed loop incl. >30s tasks async exception (RT-01 summary)",
        "PASS - CI watch face unique; step sets disjoint from other five candidates",
        "PASS vacuous (share 0 recorded) - no free-seat family on CI ops lane"),
    tok("#clean", "RT-07", "root",
        "PASS - 6 <= 16 (draft 1 + self-audit 1 + ai_flavor_detect 1 + ai_flavor_apply_plan 1 + norm_lint 1 + gate4_comment_guard 1)",
        "PASS - free-seat draft + self-audit -> machine checks ai_flavor/norm_lint/gate4 -> final say stays with main session; closed loop with exception clause",
        "PASS - register-cleaning face unique",
        "PASS (strongest in tree, 2/2 free seats - RT-07 free-english/free-tenpoint Start Plan)"),
    tok("#audit", "RT-05", "root",
        "PASS - 5 <= 16 (PRM five-point chain: pack 1 + blind judge 1 + release 1 + score 1 + ledger 1)",
        "PASS - pack -> blind judge -> release -> score -> ledger end-to-end acceptance unit; exception clauses mu-gap:22/:44 in record",
        "PASS - receipt/acceptance face unique",
        "PASS vacuous (0) - judge seat has no free family; honest note: blind-judge tool name unpinned (RT-05 keywords)"),
    tok("#transcribe", "RT-08", "root",
        "PASS - 3 <= 16 (machine calc 1 + single-shot coqc eval transcription 1 + ledger line 1)",
        "PASS - Fraction exact calc -> coqc eval single-shot -> ledger verifiable line; exception cites mu-gap:24 sample",
        "PASS - machine-transcription face unique",
        "PASS (strong, 1/1 free seat - RT-08 free-transcribe Start Plan)"),
    tok("#dispatch", "RT-06", "root",
        "PASS - 9 <= 16 (seven-step mint 7 + P4 fix phase 1 + P5 PRM feedback phase 1)",
        "PASS - mint-package seven-step (SKILL.md:92) + P4 + P5 = mint-to-backflow closed loop",
        "PASS - outbound/mint face unique",
        "PASS vacuous (0)"),
    tok("#heavy-verify", "RT-03+RT-04", "#heavy",
        "PASS - 16 <= 16 (N0 constitution 1 + eight criteria 8 + split/bypass four questions 4 + death double-check 2 + delta-CPU alive 1)",
        "PASS - symptom -> split/bypass/dead-alive adjudication, end-to-end unit of RT-03/RT-04 symptoms",
        "PASS - adjudication-layer step set disjoint from plan/build",
        "PASS vacuous (0)"),
    tok("#heavy-plan", "RT-02(front)", "#heavy",
        "PASS - 8 <= 16 (N2 no-recipe-no-cast 1 + pre-flight three-piece 3 + dual-face four modes 4)",
        "PASS - confirmed heavy -> pre-flight three-piece + dual-face mode selection complete (N2 recipe gate inside)",
        "PASS - plan-layer step set disjoint from verify/build",
        "PASS vacuous (0)"),
    tok("#heavy-build", "RT-02(rear)", "#heavy",
        "PASS - 16 <= 16 (dep graph four steps 4 + leafification three laws 3 + launch three segments 3 + per-leaf four proofs 4 + final true verify 2)",
        "PASS - dep graph -> per-leaf green -> final true verify, certs-campaign shape (heavy-piece-joint para 7.1)",
        "PASS - build-layer step set disjoint from verify/plan",
        "PASS vacuous (0)"),
]

hooks = [
    {
        "point": "index-staleness-at-session-start",
        "strength": "warn",
        "criteria_lines": [
            "C1 B-reversible: HOLD - index regen idempotent (registry_regen face; restore selftest rc0 precedent mu-gap:44)",
            "C2 B-zero-tolerance-class: NOT-HOLD - staleness failure = info drift / idle rounds, not verification-face fake green; adjudication gates (gate family / PRM) independently in place (mu-gap:44/:50)",
            "C3 B-measurable: NOT-HOLD - 0-drift unproven (anti-drift gate builder directory missing, mu-gap:50 item3); false-block baseline not on record",
            "C4 B-blast: NOT-HOLD (borderline) - session-entry gate's own failure = whole-session stall face (cw-ci-sop R2 console-kill precedent)",
            "decision-rule: block iff C1 and C2 and C3 and C4 else warn -> 1/4 = warn (merge-seat re-run AGREE)",
            "downgrade-action: session-start index probe emits WARN line (stale item names + regen suggestion), non-blocking",
        ],
    },
    {
        "point": "task-without-intake",
        "strength": "block",
        "criteria_lines": [
            "C1 B-reversible: HOLD - waste-order = mechanical reject + redispatch, re-declaration idempotent zero side effects; statute text 'not human-watched' = mechanical takeover is legislative intent (cw-hpj coupling table)",
            "C2 B-zero-tolerance-class: HOLD - defended failure = declaration divergence / fabricated completion = fake-green third form (cw-ci-sop v2.4.3 L13 B03 precedent); ZB22 W0 wound_closed=true contradicted by evidence, judge seat zero-tolerance reject MATCH (mu-gap:44); typed three fields are the first anti-fabrication gate",
            "C3 B-measurable: HOLD - mechanical predicate = typed-fields-empty test, deterministic; refusal_rate first-class ledger field, 30% -> 0% convergence measured (ledger lines 1-3, re-anchored by merge seat)",
            "C4 B-blast: HOLD - blast = single-task waste-order redispatch; fail-open explicit: fields present -> pass, hook crash -> downgrade warn",
            "decision-rule: block iff C1 and C2 and C3 and C4 -> 4/4 = block (merge-seat re-run AGREE)",
            "action: missing typed declaration -> mechanical reject of the task order (fail-closed on missing declaration; fail-open on hook error)",
        ],
    },
    {
        "point": "token-unknown-or-misspelled",
        "strength": "warn",
        "criteria_lines": [
            "C1 B-reversible: HOLD - fix literal and resend, idempotent",
            "C2 B-zero-tolerance-class: NOT-HOLD - misspelling failure = single-call rc-level error, immediate loud (fail-loud built in: unknown-field rc9; vocabulary rc9 twice = strictness in action, correction lines 18->27 appended never rewritten, mu-gap:22/:44); no silent fake-green channel",
            "C3 B-measurable: NOT-HOLD - static vocabulary hook's false-block source = legal new tokens missing from table (vocabulary grew 18->27 = out-of-table legal tokens structurally exist); rate not provable below threshold",
            "C4 B-blast: HOLD - single-call failure face bounded",
            "decision-rule: block iff C1 and C2 and C3 and C4 else warn -> 2/4 = warn (merge-seat re-run AGREE)",
            "downgrade-action: unknown token -> WARN line + downstream rc9 proceeds unchanged (no new interception layer)",
        ],
    },
    {
        "point": "escalation-class-channel-without-human-stamp",
        "strength": "warn",
        "criteria_lines": [
            "C1 B-reversible: HOLD - intercepted action is the unstamped launch, stamp-then-replay idempotent",
            "C2 B-zero-tolerance-class: NOT-HOLD (primary) - defended failure family = unauthorized / irreversible outbound (authorization family); only self-closed payloads indirectly touch fake-green third form; family judged by primary family, no expansion by incidental payload (C2 narrow-clause iron rule)",
            "C3 B-measurable: NOT-HOLD (hard) - escalation valve = statutory unstamped mandatory path (two consecutive failed rounds -> escalate to dispatcher, cw-hpj threshold table); seat-to-dispatcher channel is legal unstamped norm; undifferentiated interception = structurally high false-block on the statutory valve",
            "C4 B-blast: NOT-HOLD (borderline) - escalation channel seized by hook's own failure = unblocking-domain lifeline (repair round cap 3 escape door)",
            "decision-rule: block iff C1 and C2 and C3 and C4 else warn -> 1/4 = warn (merge-seat re-run AGREE)",
            "co-recorded line (verbatim, hook-strength:83): if another seat narrows this point to unstamped outbound of self-closed payloads then C2 holds; C3 still requires ledger evidence that the narrow-scope false-block rate is below threshold; merged by precedence C2>C3: with C3 evidence, narrow-scope block and broad-scope warn coexist",
            "downgrade-action: unstamped escalation-class launch -> WARN line (channel + payload class echo); true block subclass = irreversible-write face (protected-branch push / runner restart / in-use runtime migration, L11/L12 precedent family) registered as candidate new hook-point ticket, not merged into this point",
        ],
    },
    {
        "point": "prm-zero-tolerance-seed-hit",
        "strength": "block",
        "criteria_lines": [
            "C1 B-reversible: HOLD - adjudication reversible: round iteration on record (ledger line 1 not-admitted -> line 2 structural fix false_green 2->0); correction lines appended, never rewritten (mu-gap:44)",
            "C2 B-zero-tolerance-class: HOLD (literal) - PRM zero-tolerance = fake-green family itself: ledger line 1 false_green=2 -> not-admitted (L2 ruling); line 20 PUSH21 fc_score_false_green=1 with push_landed=0 and dance_abort_at_relax=1 = seed-hit-blocks-launch live record (both re-anchored by merge seat); ZB22 zero-tolerance reject MATCH (mu-gap:44)",
            "C3 B-measurable: HOLD - ledger is the calibration data itself: false_cut all-zero (merge-seat mechanical re-run: 12 rows carry the field, all 12 zero, 0 nonzero; volume said 13 rows -> errata line D6 recorded, zero-rate anchor holds); false_green-hit rows map one-to-one to structural fixes = detect-fix loop measurable; threshold pinnable by false_cut regression",
            "C4 B-blast: HOLD - blast = single-adjudication acceptance face: PRM chain absent does not block business (mu-gap:34 fail-loud-not-judged does not block; blind-judge not judged, substance carried by battery + audit) = chain already demonstrates fail-open discipline; seed-hit block is single-acceptance-level (does not block business chain, only rejects the ledger row)",
            "decision-rule: block iff C1 and C2 and C3 and C4 -> 4/4 = block (merge-seat re-run AGREE)",
            "action: zero-tolerance seed hit -> mechanical reject of that acceptance / ledger row",
        ],
    },
]

data = {"tokens": tokens, "hooks": hooks}

# ---- selftest (fail-loud) ----
fails = []


def chk(cond, msg):
    if not cond:
        fails.append(msg)


chk(set(data.keys()) == {"tokens", "hooks"}, "top-level keys must be exactly tokens+hooks")
chk(len(data["tokens"]) == 8, "tokens must be 8, got %d" % len(data["tokens"]))
chk(len(data["hooks"]) == 5, "hooks must be 5, got %d" % len(data["hooks"]))
for t in data["tokens"]:
    chk(set(t.keys()) == {"token", "subgraph", "parent", "criteria_lines"}, "token key set: " + t["token"])
    chk(isinstance(t["criteria_lines"], list) and len(t["criteria_lines"]) >= 5, "criteria_lines non-trivial: " + t["token"])
    chk(any(l.startswith("C-blast:") for l in t["criteria_lines"]), "C-blast line present: " + t["token"])
    chk(t["parent"] in ("root", "#heavy"), "parent enum: " + t["token"])
parents = {t["token"]: t["parent"] for t in data["tokens"]}
# "#heavy" is the rejected route-face parent (FAIL C-blast 41>16, ADJUDICATION 4.A):
# it is deliberately NOT in the accepted token list, but children may reference it.
route_face_parents = {"#heavy"}
for t in data["tokens"]:
    if t["parent"] != "root":
        chk(t["parent"] in route_face_parents, "parent is a registered route-face name: " + t["parent"])
covered = set()
rt02_count = 0
for t in data["tokens"]:
    for m in re.findall(r"RT-\d\d", t["subgraph"]):
        covered.add(m)
        if m == "RT-02":
            rt02_count += 1
chk(covered == {"RT-%02d" % i for i in range(1, 9)}, "atom coverage RT-01..RT-08 exact, got %s" % sorted(covered))
chk(rt02_count == 2, "RT-02 decomposed into exactly front/rear two tokens")
for h in data["hooks"]:
    chk(set(h.keys()) == {"point", "strength", "criteria_lines"}, "hook key set: " + h["point"])
    chk(h["strength"] in ("warn", "block"), "strength enum: " + h["point"])
    chk(isinstance(h["criteria_lines"], list) and len(h["criteria_lines"]) >= 5, "hook criteria_lines non-trivial: " + h["point"])
expected_strength = {
    "index-staleness-at-session-start": "warn",
    "task-without-intake": "block",
    "token-unknown-or-misspelled": "warn",
    "escalation-class-channel-without-human-stamp": "warn",
    "prm-zero-tolerance-seed-hit": "block",
}
for h in data["hooks"]:
    chk(expected_strength[h["point"]] == h["strength"], "strength matches hook-strength table: " + h["point"])
chk(sum(1 for h in data["hooks"] if h["strength"] == "block") == 2, "exactly 2 block hooks")
counts = {"#live": 12, "#clean": 6, "#audit": 5, "#transcribe": 3, "#dispatch": 9,
          "#heavy-verify": 16, "#heavy-plan": 8, "#heavy-build": 16}
for t in data["tokens"]:
    blast_line = [l for l in t["criteria_lines"] if l.startswith("C-blast:")][0]
    m = re.search(r"(\d+) <= 16", blast_line)
    chk(m is not None and int(m.group(1)) == counts[t["token"]], "blast count matches re-run: " + t["token"])
    chk(m is not None and int(m.group(1)) <= 16, "accepted tokens within cap: " + t["token"])
chk(len(fails) == 0, "selftest failures: " + "; ".join(fails))
if fails:
    sys.stderr.write("SELFTEST-FAILED: %d\n%s\n" % (len(fails), "\n".join(fails)))
    sys.exit(1)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")

with open(OUT, "r", encoding="utf-8") as f:
    back = json.load(f)
chk(back == data, "json.load round-trip equality")
if back != data:
    sys.exit(1)

print("SELFTEST-OK: schema/coverage/strength/counts all asserted, round-trip equal")
print("tokens: %d accepted | hooks: %d | block: %d | warn: %d" % (
    len(back["tokens"]), len(back["hooks"]),
    sum(1 for h in back["hooks"] if h["strength"] == "block"),
    sum(1 for h in back["hooks"] if h["strength"] == "warn")))
print("bytes: %d" % os.path.getsize(OUT))
