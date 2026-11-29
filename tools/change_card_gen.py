#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""change_card_gen.py - CHANGE card generator and VERSIONS.json refresher
(rocqwash tools/).
Purpose.  One mechanical change-record generation over the working
  repository: the commit range from the previous docs/VERSIONS.json anchor
  sha to HEAD, plus the word-face roster and census deltas between the
  anchor tree and the working tree, rendered as one bilingual CHANGE card
  (CHANGE-<sha12>.md, a Chinese canon section and an English mirror
  section, face additions/removals, BREAKING markers on removed faces, and
  the migration guidance) and one refreshed docs/VERSIONS.json (the new
  anchor sha, the roster count and list, the breaking list, the change-card
  link).  Every field is measured from git and the word faces; nothing is
  invented - an unmeasurable input (not a git work tree, an unreadable
  anchor tree) is exit 9 with the reason.
Interface.  `python -I tools/change_card_gen.py [--repo DIR]
  [--anchor-sha SHA] [--out-dir DIR] [--json OUT] | --selftest`.
  --anchor-sha overrides the anchor recorded in docs/VERSIONS.json (a
  missing VERSIONS.json anchors at HEAD, the bootstrap form: the roster
  delta is then the working tree against the HEAD tree).  --out-dir writes
  the CHANGE card outside docs/ (default docs/ beside VERSIONS.json).
  Exit codes: 0 measured (including an empty delta - the card then says
  so); 2 usage error (unknown flag); 9 not measurable (the stderr reason
  names which input failed).  --selftest runs the three frozen vectors on
  private temporary git fixtures: the green two-generation generation (a
  roster growth, BREAKING marker absent, VERSIONS.json refreshed), the
  breaking form (a face removed, the BREAKING marker and the breaking list
  present), and the closed-shape face (card sections, frontmatter keys,
  and the VERSIONS.json closed key set, plus the empty-range bootstrap
  form); zero network, zero writes outside the temporary directory.
Dependencies.  Python 3 standard library only; `git` on PATH; zero
  network; the only writes are the caller-named CHANGE card and the
  refreshed docs/VERSIONS.json inside --repo (both documented data faces
  of this generator, never silent).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

SCHEMA = "rocqwash-change-card/1"
VERSIONS_REL = os.path.join("docs", "VERSIONS.json")
ROSTER_REL = "tools/mcp_server.py"
GIT_TIMEOUT_S = 60

CARD_HEADER = "# {0}"
CARD_FRONT_KEYS = ("id", "date", "anchor_sha", "head_sha", "breaking",
                   "roster_from", "roster_to")
CARD_ZH_TITLE = "## 中文正本"
CARD_EN_TITLE = "## English mirror"
BREAKING_TOKEN = "BREAKING:"


def _now_iso():
    """One UTC ISO-8601 timestamp to the second."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _now_date():
    """One UTC date stamp for the card id."""
    return time.strftime("%Y%m%d", time.gmtime())


def _git(repo, *args):
    """One local git call; (stdout strip, "") on success, (None, stderr) on
    any failure."""
    try:
        completed = subprocess.run(
            ["git", "-C", repo] + list(args),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=GIT_TIMEOUT_S,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, "git call failed to run: {0}".format(exc)
    if completed.returncode != 0:
        return None, completed.stderr.decode("utf-8", "replace").strip()
    return completed.stdout.decode("utf-8", "replace").strip(), ""


def _roster_names(text):
    """The roster: the `name` string constants of the TOOL_SPECS assignment
    of one mcp_server.py source text, in registration order (the same AST
    face the count guard's R3 reads; fixture literals elsewhere in the file
    are never counted)."""
    import ast
    names = []
    for node in ast.walk(ast.parse(text)):
        targets = getattr(node, "targets", None) or (
            [node.target] if hasattr(node, "target") else [])
        if not any(isinstance(t, ast.Name) and t.id == "TOOL_SPECS"
                   for t in targets):
            continue
        value = getattr(node, "value", None)
        if not isinstance(value, ast.List):
            continue
        for item in value.elts:
            if not isinstance(item, ast.Dict):
                continue
            for key, val in zip(item.keys, item.values):
                if (isinstance(key, ast.Constant) and key.value == "name"
                        and isinstance(val, ast.Constant)
                        and isinstance(val.value, str)):
                    names.append(val.value)
        break
    return names
def _roster_at(repo, ref):
    """The word-face roster of one tree-ish's tools/mcp_server.py:
    (names, "") or (None, reason).  The working tree is HEAD-side `ref`
    value None."""
    if ref is None:
        path = os.path.join(repo, ROSTER_REL.replace("/", os.sep))
        if not os.path.isfile(path):
            return None, "working tree carries no {0}".format(ROSTER_REL)
        with open(path, encoding="utf-8", errors="replace") as handle:
            return _roster_names(handle.read()), ""
    text, err = _git(repo, "show", "{0}:{1}".format(ref, ROSTER_REL))
    if text is None:
        return None, ("tree {0} carries no readable {1} ({2})"
                      .format(ref, ROSTER_REL, err))
    return _roster_names(text), ""


def _tools_listing_at(repo, ref):
    """The sorted non-underscore .py file names of one tree's tools/
    directory (the census face): (names, "") or (None, reason)."""
    if ref is None:
        tools_dir = os.path.join(repo, "tools")
        if not os.path.isdir(tools_dir):
            return None, "the working tree carries no tools/ directory"
        return sorted(n for n in os.listdir(tools_dir)
                      if n.endswith(".py") and not n.startswith("_")), ""
    out, err = _git(repo, "ls-tree", "--name-only", ref, "tools/")
    if out is None:
        return None, "tree {0} tools/ listing failed ({1})".format(ref, err)
    return sorted(ln.rsplit("/", 1)[-1] for ln in out.splitlines()
                  if ln.endswith(".py") and not
                  os.path.basename(ln).startswith("_")), ""


def _commits(repo, anchor, head):
    """The commit range anchor..HEAD as [{sha, subject}] ("" when the range
    is empty) or (None, reason)."""
    out, err = _git(repo, "log", "--format=%H%x1f%s", "{0}..{1}".format(
        anchor, head))
    if out is None:
        return None, "git log {0}..{1} failed ({2})".format(anchor, head, err)
    commits = []
    for line in out.splitlines():
        if not line.strip():
            continue
        sha, _, subject = line.partition("\x1f")
        commits.append({"sha": sha, "subject": subject})
    return commits, ""


def _render_card(card_id, date, anchor, head, commits, added, removed,
                 census_added, census_removed, roster_from, roster_to):
    """The bilingual CHANGE card text: a Chinese canon section (the
    machine-checked surface) and an English mirror section, breaking
    markers on removed faces, and the migration guidance.  Pure string
    assembly - every number comes from the measured lists."""
    breaking = removed
    lines = []
    lines.append(CARD_HEADER.format(card_id))
    lines.append("")
    front = [
        "id: {0}".format(card_id),
        "date: {0}".format(date),
        "anchor_sha: {0}".format(anchor),
        "head_sha: {0}".format(head),
        "breaking: {0}".format(", ".join(breaking) if breaking else "none"),
        "roster_from: {0}".format(len(roster_from)),
        "roster_to: {0}".format(len(roster_to)),
    ]
    lines.extend(front)
    lines.append("")
    lines.append(CARD_ZH_TITLE)
    lines.append("")
    lines.append("- 锚点：`{0}` → 头部：`{1}`；名册 {2} → {3}。".format(
        anchor[:12] or "(bootstrap)", head[:12], len(roster_from),
        len(roster_to)))
    if commits:
        lines.append("- 提交区间 {0}..{1}：{2} 个提交。".format(
            anchor[:12], head[:12], len(commits)))
        for c in commits:
            lines.append("  - `{0}` {1}".format(c["sha"][:12],
                                                c["subject"]))
    else:
        lines.append("- 提交区间为空（锚点即头部）：名册差按工作树对照锚点树计。")
    if added:
        lines.append("- 新增能力面（{0}）：{1}。".format(
            len(added), ", ".join("`{0}`".format(a) for a in added)))
    if removed:
        lines.append("- 移除能力面（{0}）：{1}。".format(
            len(removed), ", ".join("`{0}`".format(r) for r in removed)))
    if census_added:
        lines.append("- 工具清单新增（{0}）：{1}。".format(
            len(census_added), ", ".join(census_added)))
    if census_removed:
        lines.append("- 工具清单移除（{0}）：{1}。".format(
            len(census_removed), ", ".join(census_removed)))
    if not (added or removed or census_added or census_removed):
        lines.append("- 名册与工具清单零增删（增量生成维持现值）。")
    if breaking:
        for b in breaking:
            lines.append("- {0} 能力面 `{1}` 已从名册移除——调用方须迁移。".format(
                BREAKING_TOKEN, b))
        lines.append("- 迁移指引：移除面的调用点改走其底层 CLI（docs/CAPABILITY-INDEX.md）"
                     "或等待重接线增量；重启 MCP 服务器前旧名册仍由现进程持有。")
    else:
        lines.append("- 迁移指引：本增量无破坏性变更；新面/新 schema 需重启 MCP 服务器后生效，"
                     "既有面对新代码即时生效。")
    lines.append("")
    lines.append(CARD_EN_TITLE)
    lines.append("")
    lines.append("- Anchor `{0}` -> head `{1}`; roster {2} -> {3}.".format(
        anchor[:12] or "(bootstrap)", head[:12], len(roster_from),
        len(roster_to)))
    if commits:
        lines.append("- Commit range {0}..{1}: {2} commit(s).".format(
            anchor[:12], head[:12], len(commits)))
    else:
        lines.append("- Empty commit range (the anchor is the head); the "
                     "roster delta is the working tree against the anchor "
                     "tree.")
    if added:
        lines.append("- Faces added ({0}): {1}.".format(
            len(added), ", ".join(added)))
    if removed:
        lines.append("- Faces removed ({0}): {1}.".format(
            len(removed), ", ".join(removed)))
    if census_added:
        lines.append("- Tool census added ({0}): {1}.".format(
            len(census_added), ", ".join(census_added)))
    if census_removed:
        lines.append("- Tool census removed ({0}): {1}.".format(
            len(census_removed), ", ".join(census_removed)))
    if breaking:
        for b in breaking:
            lines.append("- {0} face `{1}` left the roster - callers must "
                         "migrate.".format(BREAKING_TOKEN, b))
        lines.append("- Migration: route removed-face callers at the "
                     "underlying CLI (docs/CAPABILITY-INDEX.md) or wait for "
                     "a rewire increment; the running MCP server keeps the "
                     "old roster until the restart.")
    else:
        lines.append("- Migration: no breaking change in this increment; "
                     "new faces/schema need a server restart, existing "
                     "faces serve new code immediately.")
    lines.append("")
    return "\n".join(lines)


def generate(repo, anchor_override=None, out_dir=None):
    """The generation: (result dict, "") or (None, reason) when an input is
    not measurable.  Writes the CHANGE card and refreshes
    docs/VERSIONS.json - the two documented write faces of this tool."""
    head, err = _git(repo, "rev-parse", "HEAD")
    if head is None:
        return None, ("not measurable: git rev-parse HEAD failed at {0} "
                      "({1}) - the path is not a git work tree"
                      .format(repo, err or "no output"))
    versions_path = os.path.join(repo, *VERSIONS_REL.split("/"))
    anchor = anchor_override
    if not anchor:
        if os.path.isfile(versions_path):
            try:
                with open(versions_path, encoding="utf-8") as handle:
                    prior = json.load(handle)
                anchor = prior.get("latest_sha") or head
            except ValueError as exc:
                return None, ("not measurable: {0} unreadable ({1})"
                              .format(VERSIONS_REL, exc))
        else:
            anchor = head
    anchor_verify, aerr = _git(repo, "rev-parse", "--verify",
                               anchor + "^{commit}")
    if anchor_verify is None:
        return None, ("not measurable: the anchor {0} does not resolve "
                      "({1})".format(anchor, aerr))
    anchor = anchor_verify
    commits, cerr = _commits(repo, anchor, head)
    if commits is None:
        return None, cerr
    roster_from, rerr = _roster_at(repo, anchor)
    if roster_from is None:
        return None, rerr
    roster_to, werr = _roster_at(repo, None)
    if roster_to is None:
        return None, werr
    census_from, cerr2 = _tools_listing_at(repo, anchor)
    if census_from is None:
        return None, cerr2
    census_to, werr2 = _tools_listing_at(repo, None)
    if census_to is None:
        return None, werr2
    added = [n for n in roster_to if n not in set(roster_from)]
    removed = [n for n in roster_from if n not in set(roster_to)]
    census_added = [n for n in census_to if n not in set(census_from)]
    census_removed = [n for n in census_from if n not in set(census_to)]
    card_id = "CHANGE-{0}-{1}".format(_now_date(), head[:12])
    card_text = _render_card(card_id, _now_date(), anchor, head, commits,
                             added, removed, census_added, census_removed,
                             roster_from, roster_to)
    card_dir = out_dir if out_dir else os.path.dirname(versions_path)
    if not card_dir:
        card_dir = "."
    os.makedirs(card_dir, exist_ok=True)
    card_rel = os.path.join(card_dir, card_id + ".md")
    with open(card_rel, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(card_text)
    versions = {
        "schema": "rocqwash-versions/1",
        "anchor_sha": anchor,
        "latest_sha": head,
        "roster_count": len(roster_to),
        "roster": roster_to,
        "breaking": removed,
        "change_card": os.path.relpath(card_rel, repo).replace(os.sep, "/"),
        "updated_at": _now_iso(),
    }
    os.makedirs(os.path.dirname(versions_path), exist_ok=True)
    with open(versions_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(versions, ensure_ascii=False,
                                sort_keys=True, indent=1) + "\n")
    return {
        "schema": SCHEMA,
        "repo": os.path.abspath(repo),
        "anchor_sha": anchor,
        "head_sha": head,
        "commits": commits,
        "faces_added": added,
        "faces_removed": removed,
        "census_added": census_added,
        "census_removed": census_removed,
        "roster_from": len(roster_from),
        "roster_to": len(roster_to),
        "breaking": removed,
        "change_card": os.path.relpath(card_rel, repo).replace(os.sep, "/"),
        "versions_updated": os.path.relpath(versions_path,
                                            repo).replace(os.sep, "/"),
    }, ""


# ---- the three frozen selftest vectors ----

def _gitrun(args, cwd):
    """One fixture git call; (rc, stdout, stderr)."""
    completed = subprocess.run(args, cwd=cwd, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=GIT_TIMEOUT_S, check=False)
    return (completed.returncode, completed.stdout.decode("utf-8",
                                                          "replace"),
            completed.stderr.decode("utf-8", "replace"))


def _init_main(path):
    """git init with an explicit main branch, version-tolerant."""
    rc, _, _ = _gitrun(["git", "init", "-q"], path)
    if rc != 0:
        return rc
    return _gitrun(["git", "symbolic-ref", "HEAD", "refs/heads/main"],
                   path)[0]


def _commit_file(path, name, text, message):
    """One file write + add + commit on the fixture."""
    full = os.path.join(path, name)
    parent = os.path.dirname(full)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    _gitrun(["git", "add", name], path)
    return _gitrun(["git", "-c", "user.email=t@local", "-c", "user.name=t",
                    "commit", "-q", "-m", message], path)


def _mcp_fake(names):
    """A minimal word-face mcp_server.py stand-in for the roster extraction."""
    body = ",\n".join('        {{\n            "name": "{}",\n'
                      '            "kind": "cli",\n        }}'.format(n)
                      for n in names)
    return ("TOOL_SPECS = [\n" + body + "\n]\n")


def _selftest():
    """Three frozen vectors on private temporary fixtures; 0 green, 1 red."""
    failures = []

    def check(name, cond, detail=""):
        print("[SELFTEST] {0} {1}{2}".format("PASS" if cond else "FAIL", name,
                                             (": " + detail) if detail and not cond else ""))
        if not cond:
            failures.append(name)

    root = tempfile.mkdtemp(prefix="change-card-selftest-")
    try:
        repo = os.path.join(root, "repo")
        os.makedirs(repo)
        _init_main(repo)
        _commit_file(repo, "tools/mcp_server.py",
                     _mcp_fake(["alpha_face", "beta_face"]), "roster v1")
        _commit_file(repo, "tools/keep_tool.py", "# keep\n", "keep tool")
        anchor, _ = _git(repo, "rev-parse", "HEAD")
        _commit_file(repo, "tools/mcp_server.py",
                     _mcp_fake(["alpha_face", "beta_face", "gamma_face"]),
                     "roster v2 +gamma")
        _commit_file(repo, "tools/new_tool.py", "# new\n", "new tool")
        head, _ = _git(repo, "rev-parse", "HEAD")

        # V1 green generation: roster grows by one, census grows by one,
        # no breaking faces, the card carries both sections, VERSIONS.json
        # is refreshed with the new anchor and the card link.
        result, reason = generate(repo, anchor_override=anchor,
                                  out_dir=os.path.join(repo, "docs"))
        card_path = os.path.join(repo, result["change_card"]
                                 .replace("/", os.sep)) if result else None
        card_ok = False
        if card_path and os.path.isfile(card_path):
            with open(card_path, encoding="utf-8") as handle:
                text = handle.read()
            card_ok = (CARD_ZH_TITLE in text and CARD_EN_TITLE in text
                       and "gamma_face" in text
                       and BREAKING_TOKEN not in text)
        versions = {}
        vpath = os.path.join(repo, "docs", "VERSIONS.json")
        if os.path.isfile(vpath):
            with open(vpath, encoding="utf-8") as handle:
                versions = json.load(handle)
        check("v1-green-generation",
              bool(result) and result["faces_added"] == ["gamma_face"]
              and result["faces_removed"] == []
              and result["census_added"] == ["new_tool.py"]
              and card_ok
              and versions.get("latest_sha") == head
              and versions.get("anchor_sha") == anchor
              and versions.get("roster_count") == 3
              and versions.get("breaking") == []
              and versions.get("change_card") == result["change_card"],
              reason or json.dumps({k: versions.get(k) for k in
                                    ("latest_sha", "roster_count",
                                     "breaking")}, sort_keys=True))

        # V2 breaking form: the next generation removes a face; the card
        # carries the BREAKING marker and the migration line, and the
        # refreshed VERSIONS.json breaking list names it.
        _commit_file(repo, "tools/mcp_server.py",
                     _mcp_fake(["alpha_face", "gamma_face"]),
                     "roster v3 -beta (breaking)")
        result2, reason2 = generate(repo,
                                    anchor_override=versions["latest_sha"],
                                    out_dir=os.path.join(repo, "docs"))
        card2 = os.path.join(repo, result2["change_card"]
                             .replace("/", os.sep)) if result2 else None
        card2_ok = False
        if card2 and os.path.isfile(card2):
            with open(card2, encoding="utf-8") as handle:
                text2 = handle.read()
            card2_ok = (BREAKING_TOKEN in text2 and "beta_face" in text2
                        and CARD_ZH_TITLE in text2)
        versions2 = {}
        if os.path.isfile(vpath):
            with open(vpath, encoding="utf-8") as handle:
                versions2 = json.load(handle)
        check("v2-breaking-marker",
              bool(result2) and result2["faces_removed"] == ["beta_face"]
              and result2["breaking"] == ["beta_face"] and card2_ok
              and versions2.get("breaking") == ["beta_face"]
              and versions2.get("roster_count") == 2,
              reason2)

        # V3 closed shapes + bootstrap form: the VERSIONS.json key set is
        # closed, the card frontmatter keys are closed, and the anchorless
        # bootstrap generation answers the empty-range face (the anchor is
        # the head; the roster delta is the working tree against it).
        vkeys = set(versions2.keys())
        card_src = card2 if card2 else None
        front_ok = False
        if card_src and os.path.isfile(card_src):
            with open(card_src, encoding="utf-8") as handle:
                head_keys = [ln.split(":", 1)[0].strip()
                             for ln in handle.read().splitlines()
                             if ln and not ln.startswith("#")
                             and ":" in ln]
            front_ok = all(k in head_keys for k in CARD_FRONT_KEYS)
        result3, reason3 = generate(repo, anchor_override=None,
                                    out_dir=os.path.join(repo, "docs"))
        check("v3-closed-shapes-bootstrap",
              bool(result3) and vkeys == {"schema", "anchor_sha",
                                          "latest_sha", "roster_count",
                                          "roster", "breaking",
                                          "change_card", "updated_at"}
              and front_ok
              and result3["anchor_sha"] == result3["head_sha"]
              and result3["commits"] == []
              and result3["faces_added"] == []
              and result3["faces_removed"] == [],
              reason3)
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print("CHANGE-CARD-GEN-SELFTEST: {0} vector(s), {1} FAIL".format(
        3, len(failures)))
    return 1 if failures else 0


def main():
    if "--selftest" in sys.argv:
        sys.exit(_selftest())
    parser = argparse.ArgumentParser(
        prog="change_card_gen",
        description="CHANGE card generator and VERSIONS.json refresher "
                    "(schema " + SCHEMA + "; zero network; the commit range "
                    "from the previous VERSIONS anchor plus the word-face "
                    "roster/census deltas, rendered bilingual with BREAKING "
                    "markers and migration guidance)")
    parser.add_argument("--repo", default=".",
                        help="repository root to record (default: the "
                             "working directory)")
    parser.add_argument("--anchor-sha", default=None, dest="anchor_sha",
                        help="the previous anchor sha (default: the "
                             "docs/VERSIONS.json latest_sha, else HEAD - "
                             "the bootstrap form)")
    parser.add_argument("--out-dir", default=None, dest="out_dir",
                        help="write the CHANGE card here (default: docs/ "
                             "beside VERSIONS.json)")
    parser.add_argument("--json", default=None, metavar="OUT",
                        help="write the result JSON object to this path")
    args = parser.parse_args()
    result, reason = generate(args.repo, args.anchor_sha, args.out_dir)
    if result is None:
        sys.stderr.write(reason + "\n")
        sys.exit(9)
    text = json.dumps(result, ensure_ascii=False, sort_keys=True)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
    else:
        print(text)
    sys.exit(0)


if __name__ == "__main__":
    main()
