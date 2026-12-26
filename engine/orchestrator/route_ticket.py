#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""route_ticket.py - the heavy-route ticket bridge (orchestrator mount A).

Position.  Bridge module inside engine/orchestrator/ (INPUT 3.3 mount A
item 1; design/upgrade-ledger8.json H-A1): it mints and verifies the
route-ticket/1 objects that gate the managed heavy plan classes before
the fix-until-green loop spawns anything.  The route decision itself is
never recomputed here: the caller passes the route-stage observation
payload (the heavy-gate route decision payload, route-preview/1 shape)
and this module hashes it canonically, stamps the pinned decision
vocabulary and the mechanical gate-class authority, and re-verifies the
stamp at loop time.  One schema definition is shared with the mount-C
consumers (H-C5, the tools/rsi_exec.py leafify-plan leg).

Ticket shape (route-ticket/1 upgraded binding, INPUT 3.3 mount A item
1; the work-order 20261226 section 4.3 stop-bleed):

    {"schema": "route-ticket/1", "decision": "ExtractFilterA",
     "branch": "B1", "observation_sha256": "<sha256>",
     "model_md5": "<md5>",
     "allowed_gate_classes": ["extract-filter-a", "verify-four"],
     "forbidden_gate_classes": ["leafify-split", "generic-recast"],
     "target_source_sha256": "<sha256>",   (optional at issue; the
                                            separated file-bytes domain)
     "observation_json": {...}}            (the issuing payload, carried
                                            for issuer-side binding)

Canonical observation binding.  observation_sha256 is sha256 over the
canonical JSON bytes of the payload the ticket was issued from:
json.dumps(payload, sort_keys=True, separators=(",", ":"),
ensure_ascii=True).encode("utf-8").  It lives in the observation-JSON
domain and is never compared against target file bytes.  Freshness is
defined against the current route-stage observation: re-observing a
changed target yields a different payload and the old ticket verifies
stale (no old green ticket runs new work).  The orchestrator pre-gate
(H-A3) canonically hashes the gate's inline observation_json value and
never trusts an externally supplied sha string (the work-order section 4.3
fixture-2 override is dead).  Proving freshness against the current
target file bytes rides the separated target_source_sha256 field and
stays the mount-C leg (INPUT 3.3 mount C item 4c); the full
route-ticket/2 schema (disposition_tag, model_bundle_sha256,
collector_bundle_sha256, boundary) is the work-order section 7.7 Wave-2
migration and is not minted here.

Model pin.  MODEL_MD5_PIN is the md5 over the heavy_route model family
bytes, heavy_obs.v followed by heavy_joint.v, concatenated in that
order.  Measured December 25, 2026 on the feat/rw-upg8-20261225 working
tree (HEAD 4efc1fd plus the lane-A family).  A lane-A model amendment
changes the composite, and every ticket minted before it then verifies
stale: refresh the pin at the A-then-B merge boundary (file-plan
lane_order).  model_md5_measured(repo_root) recomputes the composite
from disk; --selftest vector V9 re-checks the pin against the disk
(deliberate drift alarm, never a silent green).

Gate-class authority.  DECISION_GATE_CLASSES pins, per decision token,
the short-circuit branch (finalize part 2, B0-B7) and the mechanical
allowed/forbidden plan-gate classes.  The token set is the Coq
tok_of_route vocabulary (verified/heavy_route/heavy_joint.v:315-330,
13 tokens): the hand-added DualFaceComputeModel row is removed (the
work-order section 4.3 vocabulary-drift finding - the Coq model has no such
constructor, so the bridge never mints or verifies its tickets again).
The worked example of INPUT 3.3 mount A item 1 (ExtractFilterA allows
extract-filter-a + verify-four, forbids leafify-split +
generic-recast) is pinned verbatim; every other row follows the same
B-order semantics.  verify_route_ticket re-derives the row from this
table, so a hand-forged class list fails verification.

Issue-side authority.  issue_route_ticket mints production tickets
only for tokens that authorize execution: a Refuse* decision (B0
verdicts; the refusal rides the route payload itself) and any token
outside the Coq vocabulary raise RouteTicketFault and never mint.
The payload must declare the route-preview/1 schema it claims to
carry.  Verification-side, verify_route_ticket takes a mandatory
expected_decision (supplied by the caller from its route stage -
route_preview or the native route_gate) and refuses a ticket whose
decision disagrees with it; a ticket is never verified against its
own claim (the work-order section 4.3 self-signing-oracle fix).  The issuer
trust boundary is documented in the work-order section 7.7: the security
answer is verifier-side recomputation, not caller ignorance.

Exit-codes.  --selftest: 0 when every vector holds, 1 otherwise.
issue_route_ticket raises RouteTicketFault (typed, fail loud, a
decision is never guessed); verify_route_ticket returns (ok, reason)
instead of raising.
"""

import argparse
import hashlib
import json
import os
import sys

SCHEMA = "route-ticket/1"
OBSERVATION_SCHEMA = "route-preview/1"

# The managed heavy plan classes (INPUT 3.3 mount A item 3): a plan
# gate in one of these classes must carry a verified route ticket
# before the loop may spawn its command.  Normal-compile gates and
# classes outside this tuple are unmanaged.
MANAGED_HEAVY_CLASSES = ("leafify-split", "extract-filter-a",
                         "algorithm-switch")

# Decision token -> (branch, allowed gate classes, forbidden gate
# classes).  Allowed tuples name the plan gate heavy_class values the
# decision's prescription may run; "verify-four" is the evidence-four
# verification gate every prescription carries.  A decision with an
# empty allowed tuple authorizes no plan gate at all.
_DEC_FORBID_ALL = ("leafify-split", "extract-filter-a",
                   "algorithm-switch", "generic-recast")
_DEC_FORBID_SPLIT = ("leafify-split", "generic-recast")
DECISION_GATE_CLASSES = {
    "RefuseUsage": {"branch": "B0", "allowed": (),
                    "forbidden": _DEC_FORBID_ALL},
    "RefuseN0": {"branch": "B0", "allowed": (),
                 "forbidden": _DEC_FORBID_ALL},
    "ExtractFilterA": {"branch": "B1",
                       "allowed": ("extract-filter-a", "verify-four"),
                       "forbidden": _DEC_FORBID_SPLIT},
    "PrintBlockPrune": {"branch": "B1",
                        "allowed": ("print-block-prune", "verify-four"),
                        "forbidden": _DEC_FORBID_SPLIT},
    "GreenFreezeReadOnly": {"branch": "B2", "allowed": (),
                            "forbidden": _DEC_FORBID_ALL},
    "AgentRecast": {"branch": "B2",
                    "allowed": ("recast-leaf", "verify-four"),
                    "forbidden": _DEC_FORBID_SPLIT},
    "AlgorithmSwitch": {"branch": "B3",
                        "allowed": ("algorithm-switch", "verify-four"),
                        "forbidden": ("leafify-split", "extract-filter-a",
                                      "generic-recast")},
    "NoCutpointNoSplit": {"branch": "B4", "allowed": ("verify-four",),
                          "forbidden": _DEC_FORBID_ALL},
    "DualFaceLocal": {"branch": "B5", "allowed": ("verify-four",),
                      "forbidden": _DEC_FORBID_SPLIT},
    "LetShareBridge": {"branch": "B5", "allowed": ("verify-four",),
                       "forbidden": _DEC_FORBID_SPLIT},
    "DetourLayer": {"branch": "B6", "allowed": ("verify-four",),
                    "forbidden": _DEC_FORBID_SPLIT},
    "LeafifySplit": {"branch": "B6",
                     "allowed": ("leafify-split", "verify-four"),
                     "forbidden": ("extract-filter-a", "generic-recast")},
    "NormalGate": {"branch": "B7",
                   "allowed": ("normal-compile", "verify-four"),
                   "forbidden": ("leafify-split", "extract-filter-a",
                                 "algorithm-switch")},
}

# md5 over heavy_obs.v + heavy_joint.v bytes concatenated in this order
# (measured December 25, 2026; see the module docstring).
MODEL_MD5_PIN = "7476f504a1bd5b97232adb8d3f492a41"
MODEL_FAMILY_FILES = (os.path.join("verified", "heavy_route",
                                   "heavy_obs.v"),
                      os.path.join("verified", "heavy_route",
                                   "heavy_joint.v"))

_MD5_HEX = "0123456789abcdef"


class RouteTicketFault(Exception):
    """Typed issue-side fault: fail loud, never guess a decision."""

    def __init__(self, code, field, human):
        Exception.__init__(self, human)
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "FAULT %s field=%s :: %s" % (self.code, self.field,
                                            self.human)


def canonical_observation_sha256(payload):
    """sha256 over the canonical JSON bytes of the payload (sorted
    keys, tight separators, ASCII escape).  Equal payloads give equal
    shas; any payload difference gives a different sha."""
    canonical = json.dumps(payload, sort_keys=True,
                           separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def model_md5_measured(repo_root):
    """Recompute the model pin composite from disk (the pin-refresh
    helper; the fail-loud companion of MODEL_MD5_PIN)."""
    digest = hashlib.md5()
    for rel in MODEL_FAMILY_FILES:
        with open(os.path.join(repo_root, rel), "rb") as handle:
            digest.update(handle.read())
    return digest.hexdigest()


def issue_route_ticket(observation_json, model_version_md5,
                       target_source_sha256=None):
    """Mint one route-ticket/1 dict from the route-stage observation
    payload and the caller-supplied model md5 (INPUT 3.3 mount A item
    1).  Fails loud with RouteTicketFault when the payload does not
    declare the route-preview/1 schema, when it carries no
    pinned-vocabulary decision (an InsufficientEvidence route stage
    issues no ticket), when the decision is a Refuse* verdict (a
    refusal authorizes no execution and rides the route payload
    itself), when the payload disagrees with the pinned branch, when
    the model md5 is not a 32-character lowercase hex digest, or when
    the optional target_source_sha256 is not a 64-character lowercase
    sha256 hex digest.  The issuing payload is carried verbatim in the
    ticket so a verifier can bind the stamp to the payload it was
    minted from."""
    fault = "E-ROUTE-TICKET-UNISSUABLE"
    if not isinstance(observation_json, dict):
        raise RouteTicketFault(
            fault, "observation_json",
            "route-stage payload must be a JSON object, got %s"
            % type(observation_json).__name__)
    if observation_json.get("schema") != OBSERVATION_SCHEMA:
        raise RouteTicketFault(
            fault, "schema",
            "payload schema %r is not %s; a ticket mints only from a "
            "route-stage payload (fail loud, never guessed)"
            % (observation_json.get("schema"), OBSERVATION_SCHEMA))
    decision = observation_json.get("decision")
    if not isinstance(decision, str) or not decision:
        raise RouteTicketFault(
            fault, "decision",
            "payload carries no decision; a route stage that did not "
            "decide issues no ticket (fail loud, never guessed)")
    if decision.startswith("Refuse"):
        raise RouteTicketFault(
            fault, "decision",
            "decision %s is a B0 refusal; a refusal authorizes no "
            "execution and rides the route payload itself, so it "
            "issues no production ticket" % decision)
    row = DECISION_GATE_CLASSES.get(decision)
    if row is None:
        raise RouteTicketFault(
            fault, "decision",
            "decision %r is outside the Coq tok_of_route vocabulary; "
            "no ticket authority exists for it" % decision)
    if not (isinstance(model_version_md5, str)
            and len(model_version_md5) == 32
            and all(ch in _MD5_HEX for ch in model_version_md5)):
        raise RouteTicketFault(
            fault, "model_version_md5",
            "expected a 32-character lowercase md5 hex digest, got %r"
            % (model_version_md5,))
    if target_source_sha256 is not None \
            and not (isinstance(target_source_sha256, str)
                     and len(target_source_sha256) == 64
                     and all(ch in _MD5_HEX
                             for ch in target_source_sha256)):
        raise RouteTicketFault(
            fault, "target_source_sha256",
            "expected a 64-character lowercase sha256 hex digest, got "
            "%r" % (target_source_sha256,))
    declared_branch = observation_json.get("branch")
    if declared_branch is not None and declared_branch != row["branch"]:
        raise RouteTicketFault(
            fault, "branch",
            "payload branch %r disagrees with the pinned branch %s for "
            "decision %s" % (declared_branch, row["branch"], decision))
    ticket = {"schema": SCHEMA,
              "decision": decision,
              "branch": row["branch"],
              "observation_sha256":
                  canonical_observation_sha256(observation_json),
              "model_md5": model_version_md5,
              "allowed_gate_classes": list(row["allowed"]),
              "forbidden_gate_classes": list(row["forbidden"]),
              "observation_json": observation_json}
    if target_source_sha256 is not None:
        ticket["target_source_sha256"] = target_source_sha256
    return ticket


def verify_route_ticket(ticket, current_obs_sha, expected_decision,
                        expected_model_md5=None):
    """Verify one ticket against the current observation binding and
    the caller-computed route decision (INPUT 3.3 mount A item 1 plus
    the work-order 20261226 section 4.3 stop-bleed): returns (ok, reason).
    Checks in order, first failure wins: object shape and schema; the
    decision is in the Coq tok_of_route vocabulary; expected_decision
    is a non-empty token the caller computed from its route stage
    (route_preview or the native route_gate) and equals the ticket
    decision (a ticket is never verified against its own claim);
    branch and both class lists equal the pinned authority rows; the
    freshness binding equals the current observation sha (an absent
    binding is unprovable and refused); a carried observation_json
    payload must canonically hash to that same current sha (a ticket
    bound to a different payload than the one presented refuses);
    model_md5 equals expected_model_md5 when supplied, else the pinned
    model hash."""
    if not isinstance(ticket, dict):
        return False, ("ticket must be a JSON object, got %s"
                       % type(ticket).__name__)
    if ticket.get("schema") != SCHEMA:
        return False, ("schema mismatch: expected %s, got %r"
                       % (SCHEMA, ticket.get("schema")))
    decision = ticket.get("decision")
    row = DECISION_GATE_CLASSES.get(decision) \
        if isinstance(decision, str) else None
    if row is None:
        return False, ("decision %r is outside the Coq tok_of_route "
                       "vocabulary" % (decision,))
    if not (isinstance(expected_decision, str) and expected_decision):
        return False, ("no expected_decision was supplied; the "
                       "verifier never checks a ticket against its own "
                       "claim - compute it from the route stage "
                       "(route_preview or the native route_gate) and "
                       "pass it (fail loud)")
    if decision != expected_decision:
        return False, ("decision mismatch: the ticket claims %s but "
                       "the route stage computed %s (a ticket never "
                       "outruns the decision it was minted from)"
                       % (decision, expected_decision))
    if ticket.get("branch") != row["branch"]:
        return False, ("branch %r does not match the pinned branch %s "
                       "for %s" % (ticket.get("branch"), row["branch"],
                                   decision))
    if list(ticket.get("allowed_gate_classes") or []) \
            != list(row["allowed"]):
        return False, ("allowed_gate_classes %r do not match the "
                       "pinned authority for %s"
                       % (ticket.get("allowed_gate_classes"), decision))
    if list(ticket.get("forbidden_gate_classes") or []) \
            != list(row["forbidden"]):
        return False, ("forbidden_gate_classes %r do not match the "
                       "pinned authority for %s"
                       % (ticket.get("forbidden_gate_classes"),
                          decision))
    if not isinstance(current_obs_sha, str) or not current_obs_sha:
        return False, ("no current observation binding was supplied; "
                       "freshness is unprovable and the ticket is "
                       "refused (fail loud)")
    if "observation_json" in ticket:
        embedded_sha = canonical_observation_sha256(
            ticket["observation_json"])
        if embedded_sha != current_obs_sha:
            return False, ("bound to a different observation payload: "
                           "the ticket carries the payload it was "
                           "minted from (%s...) but the presented "
                           "observation binds %s... (no payload swap)"
                           % (embedded_sha[:16], current_obs_sha[:16]))
    if ticket.get("observation_sha256") != current_obs_sha:
        return False, ("stale: the ticket is bound to observation %s "
                       "but the current observation binds %s (no old "
                       "green ticket runs new work)"
                       % (str(ticket.get("observation_sha256"))[:16],
                          current_obs_sha[:16]))
    pinned = expected_model_md5 if expected_model_md5 else MODEL_MD5_PIN
    if ticket.get("model_md5") != pinned:
        return False, ("model_md5 %r does not equal the expected model "
                       "hash %s (model amended after mint, or a "
                       "wrong-model ticket)"
                       % (ticket.get("model_md5"), pinned))
    return True, "ok"


# --------------------------------------------------------------------------
# selftest (pure vectors plus one disk pin check; zero network)
# --------------------------------------------------------------------------

def _expect_fault(vectors, name, fn):
    try:
        fn()
    except RouteTicketFault as fault:
        vectors.append((True, name, fault.code + " raised as expected"))
        return
    vectors.append((False, name, "RouteTicketFault was not raised"))


def selftest():
    vectors = []
    payload = {"schema": "route-preview/1", "decision": "ExtractFilterA",
               "branch": "B1", "boundary": "set"}

    # V1 issue happy path: pinned shape, branch from the pinned map,
    # the issuing payload carried verbatim.
    ticket = issue_route_ticket(payload, MODEL_MD5_PIN)
    vectors.append((
        ticket["schema"] == SCHEMA
        and ticket["decision"] == "ExtractFilterA"
        and ticket["branch"] == "B1"
        and ticket["allowed_gate_classes"] == ["extract-filter-a",
                                               "verify-four"]
        and ticket["forbidden_gate_classes"] == ["leafify-split",
                                                 "generic-recast"]
        and ticket["observation_json"] == payload
        and "target_source_sha256" not in ticket,
        "V1 issue happy path", json.dumps(ticket, sort_keys=True)))

    # V1b an explicit target_source_sha256 stamps the separated
    # file-bytes domain field; a malformed digest refuses at issue.
    bound = issue_route_ticket(payload, MODEL_MD5_PIN,
                               target_source_sha256="a" * 64)
    vectors.append((bound.get("target_source_sha256") == "a" * 64,
                    "V1b target binding stamps the separated domain",
                    str(bound.get("target_source_sha256"))[:16]))
    _expect_fault(vectors, "V1c malformed target digest refuses",
                  lambda: issue_route_ticket(payload, MODEL_MD5_PIN,
                                             target_source_sha256="zz"))

    # V2 sha determinism: same payload twice, same sha; a changed
    # payload, different sha.
    sha_a = canonical_observation_sha256(payload)
    sha_b = canonical_observation_sha256(json.loads(json.dumps(payload)))
    payload2 = dict(payload)
    payload2["decision"] = "LeafifySplit"
    sha_c = canonical_observation_sha256(payload2)
    vectors.append((sha_a == sha_b and sha_a != sha_c
                    and len(sha_a) == 64,
                    "V2 canonical sha determinism", sha_a[:16]))

    # V3 verify happy path (expected_decision from the route stage).
    ok, why = verify_route_ticket(ticket, sha_a, "ExtractFilterA")
    vectors.append((ok and why == "ok", "V3 verify happy path", why))

    # V4 stale binding: a different current sha refuses the ticket
    # (the carried payload stripped, so the pure staleness path fires;
    # the carried-payload swap path is V7d).
    stripped4 = {k: v for k, v in ticket.items()
                 if k != "observation_json"}
    ok, why = verify_route_ticket(stripped4, "f" * 64, "ExtractFilterA")
    vectors.append((not ok and why.startswith("stale:"),
                    "V4 stale binding refused", why))

    # V5 wrong model md5 refuses.
    tampered = dict(ticket)
    tampered["model_md5"] = "0" * 32
    ok, why = verify_route_ticket(tampered, sha_a, "ExtractFilterA")
    vectors.append((not ok and "model_md5" in why,
                    "V5 wrong model md5 refused", why))

    # V5b an expected_model_md5 that disagrees with the ticket (the
    # RSI-side measured-composite form) refuses.
    ok, why = verify_route_ticket(ticket, sha_a, "ExtractFilterA",
                                  expected_model_md5="1" * 32)
    vectors.append((not ok and "model_md5" in why,
                    "V5b expected model md5 mismatch refused", why))

    # V6 forged allowed list refuses (the authority is re-derived from
    # the pinned map, not trusted from the ticket).
    forged = dict(ticket)
    forged["allowed_gate_classes"] = ["leafify-split"]
    ok, why = verify_route_ticket(forged, sha_a, "ExtractFilterA")
    vectors.append((not ok and "allowed_gate_classes" in why,
                    "V6 forged allowed list refused", why))

    # V7 absent binding refuses (freshness unprovable).
    ok, why = verify_route_ticket(ticket, None, "ExtractFilterA")
    vectors.append((not ok and "unprovable" in why,
                    "V7 absent binding refused", why))

    # V7b a missing expected_decision refuses (a ticket is never
    # verified against its own claim).
    ok, why = verify_route_ticket(ticket, sha_a, None)
    vectors.append((not ok and "expected_decision" in why,
                    "V7b absent expected decision refused", why))

    # V7c an expected_decision that disagrees with the ticket refuses.
    ok, why = verify_route_ticket(ticket, sha_a, "LeafifySplit")
    vectors.append((not ok and "decision mismatch" in why,
                    "V7c decision-vs-expected mismatch refused", why))

    # V7d a payload swap: the ticket carries the payload it was minted
    # from; presenting a different observation payload refuses.
    swapped = dict(ticket)
    swapped["observation_json"] = payload2
    ok, why = verify_route_ticket(swapped, sha_a, "ExtractFilterA")
    vectors.append((not ok and "different observation payload" in why,
                    "V7d payload swap refused", why))

    # V7e a stripped ticket (no carried payload) verifies against the
    # supplied binding as before (the orchestrator presents its own
    # observation).
    stripped = {k: v for k, v in ticket.items()
                if k != "observation_json"}
    ok, why = verify_route_ticket(stripped, sha_a, "ExtractFilterA")
    vectors.append((ok and why == "ok",
                    "V7e stripped ticket verifies against the "
                    "presented binding", why))

    # V8 issue refusals: InsufficientEvidence, unknown token, missing
    # decision, non-object payload, bad model md5, branch mismatch.
    _expect_fault(vectors, "V8a InsufficientEvidence issues no ticket",
                  lambda: issue_route_ticket(
                      {"schema": "route-preview/1",
                       "decision": "InsufficientEvidence"},
                      MODEL_MD5_PIN))
    _expect_fault(vectors, "V8b unknown decision",
                  lambda: issue_route_ticket({"decision": "NotAToken"},
                                             MODEL_MD5_PIN))
    _expect_fault(vectors, "V8c missing decision",
                  lambda: issue_route_ticket({"schema": SCHEMA},
                                             MODEL_MD5_PIN))
    _expect_fault(vectors, "V8d non-object payload",
                  lambda: issue_route_ticket("not-a-dict", MODEL_MD5_PIN))
    _expect_fault(vectors, "V8e bad model md5 shape",
                  lambda: issue_route_ticket(payload, "xyz"))
    _expect_fault(vectors, "V8f branch mismatch",
                  lambda: issue_route_ticket(
                      {"decision": "ExtractFilterA", "branch": "B7"},
                      MODEL_MD5_PIN))

    # V8g the self-signing-oracle fixture (work-order section 4.3): a bare
    # dict asserting a decision with zero route-stage evidence carries
    # no route-preview/1 schema and issues no ticket.
    _expect_fault(vectors, "V8g bare self-assert payload issues no "
                  "ticket",
                  lambda: issue_route_ticket(
                      {"decision": "LeafifySplit",
                       "note": "caller just asserts LeafifySplit with "
                               "zero observation evidence"},
                      MODEL_MD5_PIN))

    # V8h a Refuse* verdict issues no production ticket (B0 refusals
    # ride the route payload; they authorize no execution).
    _expect_fault(vectors, "V8h RefuseN0 issues no ticket",
                  lambda: issue_route_ticket(
                      {"schema": "route-preview/1",
                       "decision": "RefuseN0", "branch": "B0"},
                      MODEL_MD5_PIN))
    _expect_fault(vectors, "V8h2 RefuseUsage issues no ticket",
                  lambda: issue_route_ticket(
                      {"schema": "route-preview/1",
                       "decision": "RefuseUsage"},
                      MODEL_MD5_PIN))

    # V8i the hand-added DualFaceComputeModel token is outside the Coq
    # tok_of_route vocabulary (heavy_joint.v has no such constructor):
    # no ticket mints, and a retagged ticket fails verification.
    _expect_fault(vectors, "V8i DualFaceComputeModel issues no ticket",
                  lambda: issue_route_ticket(
                      {"schema": "route-preview/1",
                       "decision": "DualFaceComputeModel",
                       "branch": "B1"},
                      MODEL_MD5_PIN))
    retagged = dict(ticket)
    retagged["decision"] = "DualFaceComputeModel"
    ok, why = verify_route_ticket(retagged, sha_a, "DualFaceComputeModel")
    vectors.append((not ok and "vocabulary" in why,
                    "V8i2 retagged DualFaceComputeModel fails "
                    "verification", why))

    # V9 the pinned model pin equals the disk composite (drift alarm:
    # a lane-A model amendment turns this vector red until the pin is
    # refreshed at the merge boundary).
    repo_root = os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))
    measured = model_md5_measured(repo_root)
    vectors.append((measured == MODEL_MD5_PIN,
                    "V9 model pin equals disk composite",
                    "pin=%s measured=%s" % (MODEL_MD5_PIN, measured)))

    fails = [v for v in vectors if not v[0]]
    for ok, name, detail in vectors:
        print("[%s] %s (%s)" % ("PASS" if ok else "FAIL", name, detail))
    print("ROUTE-TICKET-SELFTEST %s (%d vectors, %d FAIL)"
          % ("PASS" if not fails else "FAIL", len(vectors), len(fails)))
    return 0 if not fails else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="heavy-route ticket bridge (orchestrator mount A)")
    parser.add_argument("--selftest", action="store_true",
                        help="run the embedded vector set")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
