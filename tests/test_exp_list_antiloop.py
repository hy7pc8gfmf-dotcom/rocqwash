"""Anti-attractor guard tests for the exp_list / exp_append MCP faces.

Covers the 20261210 client-loop incident (BUG-吸引子循环-成因与升级方案
-20261210.md): consecutive zero-hit exp_list lookups escalate from
structured guidance to a session-local lock, any other tool invocation
resets the run, and exp_append's dedup_tag folds the pre-append dedup
lookup into one atomic call.

Direct-run: python -I tests/test_exp_list_antiloop.py
(a ledger fixture directory is created per test; the in-repo
docs/exp-ledger.jsonl is never touched -- the appended miss-branch rows
land under the temporary ROCQWASH_HOME).
"""

import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOLS = os.path.join(ROOT, "tools")
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import mcp_server  # noqa: E402

HOME_ENV = "ROCQWASH_HOME"


def _result_text(res):
    """One tools/call JSON-RPC envelope in, the raw first-content text out.
    _handle_tools_call returns the _result(...) response wrapper
    ({"jsonrpc":..., "id":..., "result": {...}}); unwrap it when present
    so both the bare-payload and full-envelope shapes parse."""
    inner = res.get("result", res)
    return inner["content"][0]["text"]


def _result_payload(res):
    """One tools/call result envelope in, the parsed JSON payload of the
    first text content out (or the raw text when it is not JSON)."""
    text = _result_text(res)
    try:
        return json.loads(text)
    except ValueError:
        return text


def _is_error(res):
    inner = res.get("result", res)
    return bool(inner.get("isError"))


class AntiAttractorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="exp-antiloop-")
        os.makedirs(os.path.join(self.tmp, "experience"))
        index = {
            "entries": [
                {"id": "EXP-A", "type": "incident", "tags": ["五层根因"],
                 "path": "experience/EXP-A.md"},
                {"id": "EXP-B", "type": "incident", "tags": ["trust-cache"],
                 "path": "experience/EXP-B.md"},
            ]
        }
        with open(os.path.join(self.tmp, "experience", "_index.json"),
                  "w", encoding="utf-8") as fh:
            json.dump(index, fh, ensure_ascii=False)
        self._old_home = os.environ.get(HOME_ENV)
        os.environ[HOME_ENV] = self.tmp
        with mcp_server._EXP_LOOP_LOCK:
            mcp_server._EXP_LOOP_STREAK = 0

    def tearDown(self):
        if self._old_home is None:
            os.environ.pop(HOME_ENV, None)
        else:
            os.environ[HOME_ENV] = self._old_home

    def _call(self, name, arguments):
        return mcp_server._handle_tools_call(
            "t", {"name": name, "arguments": arguments}
        )

    def _exp_list(self, tag):
        res = self._call("exp_list", {"tag": tag})
        self.assertFalse(_is_error(res), "unexpected hard fail")
        return _result_payload(res)

    def test_01_terminal_hint_on_hit(self):
        payload = self._exp_list("五层根因")
        self.assertEqual(payload["count"], 1)
        self.assertTrue(payload["dedup_final"])

    def test_02_loop_escalation_then_lock(self):
        # Six consecutive zero-hit tag-variant lookups: N>=3 flags the
        # loop (escalation=hard), the face locks after the run reaches
        # the N>=6 threshold, and the lock text names the breaker (a
        # different tool invocation).
        seen_loop = False
        for n in range(1, 7):
            payload = self._exp_list("variant-%d" % n)
            self.assertEqual(payload["count"], 0)
            if n >= mcp_server.EXP_LOOP_WARN_AT:
                self.assertTrue(payload.get("loop_detected"))
                self.assertEqual(payload.get("escalation"), "hard")
                seen_loop = True
            if n >= 2:
                self.assertTrue(payload.get("absence_confirmed"))
        self.assertTrue(seen_loop)
        locked = self._call("exp_list", {"tag": "variant-7"})
        self.assertTrue(_is_error(locked))
        lock_text = _result_text(locked)
        self.assertIn("locked for this session", lock_text)
        self.assertIn("other tool", lock_text)

    def test_03_other_tool_resets_the_run(self):
        for n in range(1, 4):
            self._exp_list("variant-pre-%d" % n)
        # A different builtin face invocation resets the zero-hit run
        # even when that face itself answers with a loud error (the
        # reset rides the invocation, not its outcome).
        res = self._call("exp_get", {"id": "no-such-id"})
        self.assertTrue(_is_error(res))
        payload = self._exp_list("variant-post-reset")
        self.assertEqual(payload["count"], 0)
        self.assertNotIn("loop_detected", payload)

    def test_04_dedup_tag_hit_returns_entries_without_write(self):
        res = self._call(
            "exp_append",
            {"tool": "t", "points": "p", "dedup_tag": "五层根因"},
        )
        self.assertFalse(_is_error(res))
        payload = _result_payload(res)
        self.assertTrue(payload["exists"])
        self.assertFalse(payload["appended"])
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["entries"][0]["id"], "EXP-A")
        ledger = os.path.join(self.tmp, "docs", "exp-ledger.jsonl")
        self.assertFalse(os.path.exists(ledger), "dedup hit must not write")

    def test_05_dedup_tag_miss_appends_then_stays_index_gated(self):
        tools_src = os.path.join(TOOLS, "exp_port.py")
        tools_dst_dir = os.path.join(self.tmp, "tools")
        os.makedirs(tools_dst_dir, exist_ok=True)
        with open(tools_src, "rb") as fh:
            data = fh.read()
        with open(os.path.join(tools_dst_dir, "exp_port.py"), "wb") as fh:
            fh.write(data)
        res = self._call(
            "exp_append",
            {"tool": "t", "points": "p-one", "dedup_tag": "brand-new"},
        )
        self.assertFalse(_is_error(res))
        self.assertIn("EXP-", _result_text(res))
        ledger = os.path.join(self.tmp, "docs", "exp-ledger.jsonl")
        self.assertTrue(os.path.exists(ledger))
        with open(ledger, encoding="utf-8") as fh:
            rows = [l for l in fh if l.strip()]
        self.assertEqual(len(rows), 1)
        # The index is not rebuilt by append, so the same dedup tag stays
        # a miss on a second call (documented index-freshness gap of the
        # index-gated dedup design; the ledger keeps the real state).
        res2 = self._call(
            "exp_append",
            {"tool": "t", "points": "p-two", "dedup_tag": "brand-new"},
        )
        self.assertFalse(_is_error(res2))
        with open(ledger, encoding="utf-8") as fh:
            rows2 = [l for l in fh if l.strip()]
        self.assertEqual(len(rows2), 2)

    def test_06_committed_hint_still_present(self):
        payload = self._exp_list("absent-tag-xyz")
        self.assertTrue(payload["dedup_final"])
        self.assertIn("exp_append", payload["hint"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
