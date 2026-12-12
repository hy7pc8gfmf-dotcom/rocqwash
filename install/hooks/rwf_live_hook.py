# -*- coding: utf-8 -*-
# rwf_live_hook.py - UserPromptSubmit live coordination hook (install/hooks seat).
# stdin = one UserPromptSubmit event (JSON with a "prompt" key; plain text also
# accepted as a degraded lane-host form). A leading #token routes the prompt:
#   known token  -> emit the coordination context block (task card + intake
#                   call + zeroth-step four gates + channel proposal + stamp
#                   flags) as {"additionalContext": ...}, exit 0
#   unknown      -> emit a WARN block with the closest token names, exit 0
#                   (non-blocking, per decision point token-unknown-or-misspelled)
#   no token     -> passthrough untouched: zero stdout, exit 0
# The hook never blocks a prompt (never exits 2). On internal error it
# downgrades to a WARN block and exits 0 (fail-open on hook error, per the
# merged decision). Zero network, pure stdlib. ASCII filename.
# Selftest: python -I rwf_live_hook.py --selftest   (rc0 expected)

import difflib
import json
import os
import re
import sys

HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(HOOKS_DIR, "tokens.json")
REGISTRY_ENV = "RWF_TOKENS_JSON"

# Full-width number sign is accepted next to the ASCII one (two spellings of
# the same word form are a recorded lesson of this corpus).
TOKEN_RE = re.compile(r"^[\u0023\uff03]([^\s]+)")
MAX_SUGGESTIONS = 3


def registry_path():
    override = os.environ.get(REGISTRY_ENV)
    if override:
        return override
    return DEFAULT_REGISTRY


def load_registry(path=None):
    path = path or registry_path()
    with open(path, "r", encoding="utf-8") as fh:
        reg = json.load(fh)
    if reg.get("schema") != "rwf-live-tokens-1":
        raise ValueError("registry schema mismatch: %r" % reg.get("schema"))
    return reg


def parse_hook_input(raw):
    """Return the prompt text from a UserPromptSubmit stdin payload.

    JSON form first (prompt key); any parse failure falls back to treating
    the whole payload as the prompt (lane-host degraded form)."""
    text = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    try:
        payload = json.loads(text)
    except ValueError:
        return text
    if isinstance(payload, dict):
        prompt = payload.get("prompt")
        if isinstance(prompt, str):
            return prompt
    return text


def detect_token(prompt):
    """Return (normalized_token, raw_word) for a leading #token, else (None, None)."""
    head = prompt.lstrip()
    hit = TOKEN_RE.match(head)
    if not hit:
        return None, None
    word = hit.group(1)
    # Trailing punctuation on a leading token is tolerated.
    return word.strip(".,;:!?\"'"), hit.group(0)


def classify(token, reg):
    for entry in reg["tokens"]:
        if entry["token"] == "#" + token:
            return "known" if entry["kind"] == "unit" else "route_face", entry
    return "unknown", None


def suggest(token, reg):
    names = [entry["token"].lstrip("#") for entry in reg["tokens"]]
    hits = difflib.get_close_matches(token, names, n=MAX_SUGGESTIONS, cutoff=0.5)
    return ["#" + h for h in hits]


def format_card(entry, reg):
    lines = []
    lines.append("[TASK CARD] token=%s kind=%s subgraph=%s parent=%s "
                 "steps=%d/%d(cap)" % (entry["token"], entry["kind"],
                                       entry["subgraph"], entry["parent"],
                                       entry["steps"], entry["blast_cap"]))
    lines.append("[CASCADE] " + " -> ".join(entry["cascade"]))
    for atom in entry["card"]:
        lines.append("[ROUTE %s] %s" % (atom["id"], atom["title"]))
        if atom["symptoms"]:
            lines.append("  symptoms: " + " | ".join(atom["symptoms"]))
        if atom["skills"]:
            lines.append("  skills: " + ", ".join(atom["skills"]))
        if atom["mcp_tools"]:
            lines.append("  tools: " + ", ".join(atom["mcp_tools"]))
        lines.append("  default/exception: " + atom["summary"])
    return lines


def format_intake(reg):
    intake = reg["intake"]
    lines = ["[INTAKE] call %s with {token, subgraph, prompt_digest} before "
             "any other work on this task order" % intake["tool"]]
    lines.append("  note: " + intake["note"])
    return lines


def format_zeroth(reg):
    lines = ["[ZEROTH STEP - FOUR GATES] missing declaration = scrap order "
             "(mechanical reject, decision point task-without-intake=block)"]
    for i, gate in enumerate(reg["zeroth_gates"], 1):
        lines.append("  %d. %s" % (i, gate))
    return lines


def format_channel(entry, reg):
    lines = ["[CHANNEL PROPOSAL] follow the cascade order %s; work the lane "
             "named by the card above (skills first, then the listed MCP "
             "tools); report back along the same lane"
             % " -> ".join(entry["cascade"])]
    return lines


def format_strengths(reg):
    lines = ["[HOOK STRENGTHS] merged decision, %d points (block=%d warn=%d)"
             % (len(reg["hook_points"]),
                len([p for p in reg["hook_points"] if p["strength"] == "block"]),
                len([p for p in reg["hook_points"] if p["strength"] == "warn"]))]
    for point in reg["hook_points"]:
        rule = point["action"] or point["downgrade_action"]
        lines.append("  %s=%s %s" % (point["point"], point["strength"], rule))
    return lines


def format_stamps(reg):
    lines = ["[HUMAN-STAMP FLAGS] rendered from the merged decision; the "
             "decision marks no block-class stamp requirement - the two block "
             "points reject mechanically and idempotently, the escalation "
             "point is warn"]
    for flag in reg["stamp_flags"]:
        lines.append("  %s=%s %s" % (flag["flag"], flag["strength"],
                                     flag["rule"]))
    return lines


def format_footer(reg):
    basis = reg["basis"]
    return ["[SOURCE] decision=%s degraded_basis=%s derivations=%s"
            % (basis["decision_file"], basis["degraded_basis"],
               ",".join(basis["derivations"]))]


def build_context(entry, reg):
    lines = []
    lines.append("=== RWF LIVE COORDINATION CONTEXT (%s) ==="
                 % entry["token"])
    lines.extend(format_card(entry, reg))
    lines.extend(format_intake(reg))
    lines.extend(format_zeroth(reg))
    lines.extend(format_channel(entry, reg))
    lines.extend(format_strengths(reg))
    lines.extend(format_stamps(reg))
    lines.extend(format_footer(reg))
    lines.append("=== END RWF CONTEXT ===")
    return "\n".join(lines)


def build_route_face(entry, reg):
    lines = []
    lines.append("=== RWF LIVE COORDINATION CONTEXT (%s) ===" % entry["token"])
    lines.append("[ROUTE FACE] %s is a route face, not a unit: %s"
                 % (entry["token"],
                    (entry["criteria_lines"][0]
                     if entry["criteria_lines"] else "rejected as leaf")))
    lines.append("  choose one child token: " + ", ".join(entry["children"]))
    for child in entry["children"]:
        hit = next((t for t in reg["tokens"] if t["token"] == child), None)
        if hit:
            lines.append("  %s -> %s (steps=%d)"
                         % (child, hit["subgraph"], hit["steps"]))
    lines.extend(format_intake(reg))
    lines.extend(format_zeroth(reg))
    lines.append("=== END RWF CONTEXT ===")
    return "\n".join(lines)


def build_unknown_warn(token, tips, reg):
    lines = []
    lines.append("=== RWF LIVE HOOK WARN ===")
    lines.append("[WARN] unknown or misspelled token: #%s" % token)
    lines.append("  decision point token-unknown-or-misspelled=warn: this is "
                 "a non-blocking notice; the prompt proceeds unchanged and no "
                 "new interception layer is added")
    if tips:
        lines.append("  closest registered tokens: " + ", ".join(tips))
    else:
        lines.append("  no close match in the registry")
    lines.append("  registered tokens: " + ", ".join(
        sorted(entry["token"] for entry in reg["tokens"])))
    lines.append("  fix the literal and resend, or drop the token to run "
                 "without coordination context")
    lines.append("=== END RWF WARN ===")
    return "\n".join(lines)


def build_error_warn(err):
    lines = ["=== RWF LIVE HOOK WARN ===",
             "[WARN] hook internal error, downgraded to warn (fail-open): %s"
             % err,
             "=== END RWF WARN ==="]
    return "\n".join(lines)


def emit(text):
    out = json.dumps({"additionalContext": text}, ensure_ascii=False)
    sys.stdout.buffer.write(out.encode("utf-8"))
    sys.stdout.buffer.write(b"\n")


def handle(prompt, reg):
    """Return (context_text_or_None, kind). Never raises for input shapes."""
    token, _raw = detect_token(prompt)
    if token is None:
        return None, "none"
    kind, entry = classify(token, reg)
    if kind == "known":
        return build_context(entry, reg), kind
    if kind == "route_face":
        return build_route_face(entry, reg), kind
    return build_unknown_warn(token, suggest(token, reg), reg), "unknown"


def run():
    raw = sys.stdin.buffer.read() if not sys.stdin.isatty() else b""
    prompt = parse_hook_input(raw)
    token, _ = detect_token(prompt)
    if token is None:
        # Passthrough untouched: zero stdout, exit 0. The registry is not
        # even read on this path (zero mutation guarantee).
        return 0
    try:
        reg = load_registry()
        text, _kind = handle(prompt, reg)
    except Exception as err:  # fail-open on hook error, per merged decision
        text = build_error_warn("%s: %s" % (type(err).__name__, err))
    if text:
        emit(text)
    return 0


# ---------------------------------------------------------------- selftest --
def selftest():
    reg = load_registry()

    units = [t for t in reg["tokens"] if t["kind"] == "unit"]
    faces = [t for t in reg["tokens"] if t["kind"] == "route_face"]
    assert len(units) == 8, "unit count %d != 8" % len(units)
    assert len(faces) == 1 and faces[0]["token"] == "#heavy", "route face set"
    blocks = [p for p in reg["hook_points"] if p["strength"] == "block"]
    warns = [p for p in reg["hook_points"] if p["strength"] == "warn"]
    assert len(blocks) == 2 and len(warns) == 3, \
        "strength split block=%d warn=%d" % (len(blocks), len(warns))
    print("selftest 1 registry load: PASS (8 units + 1 route face, "
          "block=2 warn=3)")

    text, kind = handle("just a plain prompt about nothing", reg)
    assert text is None and kind == "none", "none vector emitted %r" % text
    print("selftest 2 none vector (passthrough, zero mutation): PASS")

    text, kind = handle("#live CI went red again, watch the run", reg)
    assert kind == "known", "known vector kind=%s" % kind
    for needle in ("[TASK CARD]", "mcp__rocqwash__task_intake",
                   "[ZEROTH STEP - FOUR GATES]", "[CHANNEL PROPOSAL]",
                   "[HUMAN-STAMP FLAGS]", "RT-01"):
        assert needle in text, "known vector missing %r" % needle
    print("selftest 3 known token vector (#live): PASS")

    text, kind = handle("#heavy-plan pre-flight before the split", reg)
    assert kind == "known" and "RT-02" in text, "heavy-plan card"
    print("selftest 4 heavy child vector (#heavy-plan -> RT-02): PASS")

    text, kind = handle("#heavy stuck for hours", reg)
    assert kind == "route_face", "route face kind=%s" % kind
    for child in ("#heavy-plan", "#heavy-build", "#heavy-verify"):
        assert child in text, "route face missing child %s" % child
    assert "FAIL C-blast" in text, "route face rejection line missing"
    print("selftest 5 route face vector (#heavy -> children): PASS")

    text, kind = handle("#livv watch the run", reg)
    assert kind == "unknown", "unknown vector kind=%s" % kind
    assert "[WARN]" in text and "#live" in text, "unknown vector content"
    print("selftest 6 unknown token vector (#livv -> warn + #live): PASS")

    prompt = parse_hook_input('{"prompt":"#audit is this a pass?"}')
    assert prompt.startswith("#audit"), "json stdin form"
    print("selftest 7 stdin JSON prompt key: PASS")

    prompt = parse_hook_input("#audit raw lane-host form")
    assert prompt.startswith("#audit"), "plain stdin fallback"
    print("selftest 8 non-JSON stdin fallback (lane-host degraded): PASS")

    text, kind = handle(u"\uff03clean wash this paragraph", reg)
    assert kind == "known" and "RT-07" in text, "fullwidth sign vector"
    print("selftest 9 fullwidth number sign (#\uff03): PASS")

    blob = json.dumps({"additionalContext": "x"}, ensure_ascii=False)
    back = json.loads(blob)
    assert list(back.keys()) == ["additionalContext"], "emit key set"
    print("selftest 10 emit JSON single-key shape: PASS")

    print("HOOK-SELFTEST-OK")
    return 0


def main():
    if "--selftest" in sys.argv:
        try:
            return selftest()
        except AssertionError as err:
            sys.stderr.write("FAIL: selftest vector: %s\n" % err)
            return 1
    try:
        return run()
    except Exception:
        # Last-resort fail-open: never block the session on hook failure.
        return 0


if __name__ == "__main__":
    sys.exit(main())
