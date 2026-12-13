#!/usr/bin/env python3
# -*- coding: ascii -*-
"""Demo drive harness (engine/orchestrator/demo/ write scope only).

This harness re-implements nothing: it makes one call to the orchestrator
core entry rwf_orchestrator.run() with every output path pinned inside
engine/orchestrator/demo/ and prints the summary dict.  Usage:

    python -I _drive_orchestrator.py <card.json> <spool-dir-name>
"""
import json
import os
import sys

ORCH_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO_DIR = os.path.join(ORCH_DIR, "demo")
if ORCH_DIR not in sys.path:
    sys.path.insert(0, ORCH_DIR)

import rwf_orchestrator as orch  # noqa: E402  (pinned above)


def main(argv):
    card_path = os.path.abspath(argv[0])
    spool_name = argv[1]
    code, receipt_path, reds, summary = orch.run(
        card_path,
        plans_dir=os.path.join(DEMO_DIR, "plans"),
        spool_dir=os.path.join(DEMO_DIR, spool_name),
        journal_dir=DEMO_DIR,
        receipts_dir=os.path.join(DEMO_DIR, "receipts"),
        gaps_path=os.path.join(DEMO_DIR, "gaps-demo.jsonl"),
        sediment_path=os.path.join(DEMO_DIR, "sediment-demo.jsonl"),
        derivations_dir=os.path.join(DEMO_DIR, "derivations"),
    )
    print(json.dumps({
        "exit_code": code,
        "task_id": summary["task_id"],
        "wave_id": summary["wave_id"],
        "plan_status": summary["plan_status"],
        "verdict": summary["verdict"],
        "loop_green": summary["loop"]["green"],
        "loop_rounds": summary["loop"]["rounds"],
        "prm_status": summary["prm"].get("status"),
        "promotion": summary["promotion"],
        "receipt_path": receipt_path,
        "driver_present": summary["driver_present"],
        "spawn": summary["spawn"].get("summary"),
        "red_lines": [r.line() for r in reds],
        "receipt_records": summary["receipt_records"],
    }, ensure_ascii=True, indent=1))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
