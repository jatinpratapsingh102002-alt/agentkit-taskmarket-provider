"""Unit tests for TaskMarket auth gates + API helpers."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(ROOT))

import taskmarket_core as tm  # noqa: E402


class AuthGateTests(unittest.TestCase):
    def test_prepare_pending_without_auth(self):
        out = tm.prepare_delegation(
            description="demo",
            reward_usdc=1.0,
            duration_hours=24,
            spending_limit_usdc=5.0,
            user_authorized=False,
        )
        self.assertEqual(out["status"], "pending_approval")

    def test_prepare_approved_with_auth(self):
        out = tm.prepare_delegation(
            description="demo",
            reward_usdc=1.0,
            duration_hours=24,
            spending_limit_usdc=5.0,
            user_authorized=True,
        )
        self.assertEqual(out["status"], "approved_draft")

    def test_prepare_rejects_over_limit(self):
        out = tm.prepare_delegation(
            description="demo",
            reward_usdc=10.0,
            duration_hours=24,
            spending_limit_usdc=5.0,
            user_authorized=True,
        )
        self.assertEqual(out["status"], "rejected")

    def test_submit_blocked_without_auth(self):
        out = tm.submit_work(
            task_id="0xabc",
            deliverable_summary="x",
            user_authorized=False,
        )
        self.assertEqual(out["status"], "blocked")

    def test_submit_plan_with_auth(self):
        out = tm.submit_work(
            task_id="https://taskmarket.dev/tasks/0x8e416ba0f3e473d2dddc7f7afc03ca35ab12b95972818808e9eff0d1e98e31fb",
            deliverable_summary="evidence",
            user_authorized=True,
            artifact_paths=["evidence/SUBMISSION.md"],
        )
        self.assertEqual(out["status"], "authorized_submission_plan")
        self.assertTrue(out["taskId"].startswith("0x8e416ba0"))

    def test_normalize_task_id(self):
        tid = "0x8e416ba0f3e473d2dddc7f7afc03ca35ab12b95972818808e9eff0d1e98e31fb"
        self.assertEqual(tm.normalize_task_id(f"https://taskmarket.dev/tasks/{tid}"), tid)


class LiveApiTests(unittest.TestCase):
    def test_list_and_get(self):
        listed = tm.list_open_tasks(limit=5)
        self.assertIn("tasks", listed)
        self.assertGreaterEqual(listed["count"], 1)
        tid = listed["tasks"][0]["id"]
        detail = tm.get_task(tid)
        self.assertEqual(detail["id"], tid)

    def test_not_already_integrated(self):
        check = tm.already_integrated_check()
        self.assertFalse(check.get("has_taskmarket_dir", True), msg=json.dumps(check, indent=2))


if __name__ == "__main__":
    unittest.main()
