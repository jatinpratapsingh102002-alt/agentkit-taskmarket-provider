"""Reproducible demo: list live TaskMarket tasks + show auth gates."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(ROOT))

import taskmarket_core as tm  # noqa: E402

OUT = Path(__file__).resolve().parent / "demo_log.json"


def main() -> None:
    lines: list[dict] = []
    lines.append({"step": "already_integrated_check", "result": tm.already_integrated_check()})
    listed = tm.list_open_tasks(limit=5)
    lines.append({"step": "list_open_tasks", "result": listed})
    target = "0x8e416ba0f3e473d2dddc7f7afc03ca35ab12b95972818808e9eff0d1e98e31fb"
    lines.append({"step": "get_task", "result": tm.get_task(target)})
    lines.append(
        {
            "step": "prepare_delegation_pending",
            "result": tm.prepare_delegation(
                description="Example research summary",
                reward_usdc=2.0,
                duration_hours=48,
                spending_limit_usdc=5.0,
                user_authorized=False,
            ),
        }
    )
    lines.append(
        {
            "step": "submit_work_blocked",
            "result": tm.submit_work(
                task_id=target,
                deliverable_summary="should block",
                user_authorized=False,
            ),
        }
    )
    payload = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "provider": "taskmarketActionProvider (standalone core demo)",
        "steps": lines,
    }
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    print(f"\nWrote {OUT}")


if __name__ == "__main__":
    main()
