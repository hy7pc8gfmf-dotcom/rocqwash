"""Batch-filter tests for the exp_list MCP face (the u17 feedback fix).

The u17 feedback: exp_list had no batch filter, so a caller that groups
its experience-card writes into batches could only read the whole index
back every time.  The face now takes an optional batch string that
exact-matches each index row's batch field; the without-parameter wire
face stays byte-identical to the standing contract (pinned here against
the exact payload text), and the filters report names the batch key only
when the filter is supplied.

Direct-run: python -I tests/test_exp_list_batch_filter.py
(a fixture index directory is created per test; no repository file is
touched -- ROCQWASH_HOME rides a temporary directory).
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

# A two-batch fixture: two rows carry batch u17, one row carries batch
# u18, and one row predates the batch field entirely (no batch key).
# The no-batch row must never match a supplied batch filter.
FIXTURE = {
    "entries": [
        {"id": "EXP-B1-A", "type": "tool-lesson", "tags": ["alpha"],
         "batch": "u17", "path": "experience/EXP-B1-A.md"},
        {"id": "EXP-B1-B", "type": "incident", "tags": ["beta"],
         "batch": "u17", "path": "experience/EXP-B1-B.md"},
        {"id": "EXP-B2-A", "type": "tool-lesson", "tags": ["alpha"],
         "batch": "u18", "path": "experience/EXP-B2-A.md"},
        {"id": "EXP-NOBATCH", "type": "tool-lesson", "tags": ["alpha"],
         "path": "experience/EXP-NOBATCH.md"},
    ]
}

# Byte pin: the exact no-parameter payload text over the fixture above,
# re-captured at PRM-FBUP3-20261229 (the U3-6 two-store split note extended
# the face hint; the fbup2-era pin predated that sentence and broke loudly -
# same pin-rot family as the face schema line pins, refresh is dated).
# json.dumps sort_keys form, 1211 chars.  Any drift in the without-parameter
# face breaks this pin loudly.
NO_PARAM_BYTES = (
    '{"count": 4, "dedup_final": true, "entries": [{"batch": "u17", "id": "EXP-B1-A", '
    '"path": "experience/EXP-B1-A.md", "tags": ["alpha"], "type": "tool-lesson"}, '
    '{"batch": "u17", "id": "EXP-B1-B", "path": "experience/EXP-B1-B.md", "tags": '
    '["beta"], "type": "incident"}, {"batch": "u18", "id": "EXP-B2-A", "path": '
    '"experience/EXP-B2-A.md", "tags": ["alpha"], "type": "tool-lesson"}, {"id": '
    '"EXP-NOBATCH", "path": "experience/EXP-NOBATCH.md", "tags": ["alpha"], "type": '
    '"tool-lesson"}], "filters": {"tag": null, "type": null}, "hint": "This lookup '
    'result is final data, not a progress signal: count=0 confirms absence under the '
    'given filter. Do NOT re-list with tag variants. If you intend to add an entry, '
    'call exp_append now -- it is idempotent (a repeat append returns the existing id '
    'and writes nothing), so pre-append dedup lookups are unnecessary. This face '
    'reads the card index only: rows appended by exp_append land in the '
    'docs/exp-ledger.jsonl ledger store, so a count=0 here is not proof a batch row '
    'is absent - read that store back with exp_list store=ledger (id/batch/actor '
    'filters), the two-store split is the standing shape (U3-6).", "schema": '
    '"rocqwash-exp-list/1", "total": 4, "unparsable_entries": 0}'
)


def _result_text(res):
    """One tools/call JSON-RPC envelope in, the raw first-content text out."""
    inner = res.get("result", res)
    return inner["content"][0]["text"]


def _result_payload(res):
    """One tools/call result envelope in, the parsed JSON payload out."""
    return json.loads(_result_text(res))


def _is_error(res):
    inner = res.get("result", res)
    return bool(inner.get("isError"))


class BatchFilterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="exp-batch-")
        os.makedirs(os.path.join(self.tmp, "experience"))
        with open(os.path.join(self.tmp, "experience", "_index.json"),
                  "w", encoding="utf-8") as fh:
            json.dump(FIXTURE, fh, ensure_ascii=False)
        self._old_home = os.environ.get(HOME_ENV)
        os.environ[HOME_ENV] = self.tmp
        with mcp_server._EXP_LOOP_LOCK:
            mcp_server._EXP_LOOP_STREAK = 0

    def tearDown(self):
        if self._old_home is None:
            os.environ.pop(HOME_ENV, None)
        else:
            os.environ[HOME_ENV] = self._old_home

    def _exp_list(self, arguments):
        res = mcp_server._handle_tools_call(
            "t", {"name": "exp_list", "arguments": arguments}
        )
        self.assertFalse(_is_error(res), "unexpected hard fail: %s" % _result_text(res))
        return _result_payload(res)

    def test_01_two_batch_fixture_returns_only_matching_rows(self):
        payload = self._exp_list({"batch": "u17"})
        self.assertEqual(payload["count"], 2)
        self.assertEqual(payload["total"], 4)
        self.assertEqual(
            [e["id"] for e in payload["entries"]],
            ["EXP-B1-A", "EXP-B1-B"],
        )
        self.assertEqual(
            payload["filters"], {"tag": None, "type": None, "batch": "u17"}
        )
        payload18 = self._exp_list({"batch": "u18"})
        self.assertEqual(payload18["count"], 1)
        self.assertEqual(
            [e["id"] for e in payload18["entries"]], ["EXP-B2-A"]
        )

    def test_02_row_without_batch_field_never_matches(self):
        payload = self._exp_list({"batch": "u17"})
        ids = [e["id"] for e in payload["entries"]]
        self.assertNotIn("EXP-NOBATCH", ids)
        payload_empty = self._exp_list({"batch": ""})
        self.assertEqual(payload_empty["count"], 0)
        self.assertEqual(payload_empty["entries"], [])

    def test_03_batch_composes_and_with_tag_and_type(self):
        payload = self._exp_list({"tag": "alpha", "batch": "u17"})
        self.assertEqual(payload["count"], 1)
        self.assertEqual(
            [e["id"] for e in payload["entries"]], ["EXP-B1-A"]
        )
        self.assertEqual(
            payload["filters"],
            {"tag": "alpha", "type": None, "batch": "u17"},
        )
        payload_type = self._exp_list({"type": "incident", "batch": "u17"})
        self.assertEqual(payload_type["count"], 1)
        self.assertEqual(
            [e["id"] for e in payload_type["entries"]], ["EXP-B1-B"]
        )

    def test_04_zero_match_is_a_legal_outcome(self):
        payload = self._exp_list({"batch": "no-such-batch"})
        self.assertEqual(payload["count"], 0)
        self.assertTrue(payload["dedup_final"])
        self.assertEqual(payload.get("NEXT_ACTION"), "exp_append")
        self.assertEqual(
            payload["filters"],
            {"tag": None, "type": None, "batch": "no-such-batch"},
        )

    def test_05_without_parameter_the_face_is_byte_stable(self):
        payload = self._exp_list({})
        # The filters report carries no batch key when no batch filter was
        # supplied: the standing contract shape, pinned exactly.
        self.assertEqual(payload["filters"], {"tag": None, "type": None})
        self.assertEqual(payload["count"], 4)
        text = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        self.assertEqual(text, NO_PARAM_BYTES)

    def test_06_wire_face_declares_batch_and_stays_closed(self):
        spec = next(s for s in mcp_server.TOOL_SPECS if s["name"] == "exp_list")
        self.assertEqual(
            spec["params"], ("tag", "type", "batch", "store", "id", "actor"))
        properties = spec["schema"]["properties"]
        self.assertEqual(
            list(properties),
            ["tag", "type", "batch", "store", "id", "actor"])
        self.assertEqual(properties["batch"]["type"], "string")
        self.assertNotIn("batch", spec["schema"]["required"])
        self.assertIn("batch", spec["description"])
        # The closed-schema guard still refuses an undeclared argument.
        res = mcp_server._dispatch(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
             "params": {"name": "exp_list", "arguments": {"bogus": "x"}}}
        )
        self.assertEqual(res.get("error", {}).get("code"), -32602)


if __name__ == "__main__":
    unittest.main(verbosity=2)
