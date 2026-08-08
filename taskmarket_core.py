"""
Standalone TaskMarket client + auth gates (no AgentKit runtime required).

Mirrors the AgentKit action provider behavior for demos and unit tests.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

TASKMARKET_API_BASE = "https://api.taskmarket.dev"
TASKMARKET_SITE = "https://taskmarket.dev/"
TASKMARKET_DOCS = "https://docs.taskmarket.dev/"


def normalize_task_id(task_id_or_url: str) -> str:
    trimmed = task_id_or_url.strip()
    m = re.search(r"tasks/(0x[a-fA-F0-9]+)", trimmed)
    return m.group(1) if m else trimmed


def _get_json(url: str) -> Any:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "taskmarket-agentkit-demo/0.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def list_open_tasks(limit: int = 10, mode: str | None = None, tags: str | None = None) -> dict[str, Any]:
    params: dict[str, str] = {"status": "open", "limit": str(limit)}
    if mode:
        params["mode"] = mode
    if tags:
        params["tags"] = tags
    url = f"{TASKMARKET_API_BASE}/api/tasks?{urllib.parse.urlencode(params)}"
    data = _get_json(url)
    tasks = []
    for t in data.get("tasks") or []:
        reward = t.get("reward")
        desc = t.get("description") or ""
        tasks.append(
            {
                "id": t.get("id"),
                "mode": t.get("mode"),
                "rewardBaseUnits": reward,
                "rewardUsdcApprox": (float(reward) / 1e6) if reward is not None else None,
                "submissionCount": t.get("submissionCount"),
                "tags": t.get("tags"),
                "descriptionPreview": re.sub(r"\s+", " ", str(desc))[:240],
                "url": f"{TASKMARKET_SITE}tasks/{t.get('id')}",
            }
        )
    return {
        "count": len(tasks),
        "tasks": tasks,
        "note": "Read-only listing. Creating/funding tasks requires explicit user authorization.",
    }


def get_task(task_id: str) -> dict[str, Any]:
    tid = normalize_task_id(task_id)
    t = _get_json(f"{TASKMARKET_API_BASE}/api/tasks/{tid}")
    reward = t.get("reward")
    return {
        "id": t.get("id"),
        "mode": t.get("mode"),
        "status": t.get("status"),
        "rewardBaseUnits": reward,
        "rewardUsdcApprox": (float(reward) / 1e6) if reward is not None else None,
        "submissionCount": t.get("submissionCount"),
        "tags": t.get("tags"),
        "expiryTime": t.get("expiryTime"),
        "description": t.get("description"),
        "url": f"{TASKMARKET_SITE}tasks/{t.get('id')}",
        "authNote": "Inspect only. Do not create/fund/submit without userAuthorized=true.",
    }


def prepare_delegation(
    *,
    description: str,
    reward_usdc: float,
    duration_hours: float,
    spending_limit_usdc: float,
    user_authorized: bool,
    mode: str | None = "bounty",
) -> dict[str, Any]:
    if reward_usdc > spending_limit_usdc:
        return {
            "status": "rejected",
            "reason": f"rewardUsdc ({reward_usdc}) exceeds spendingLimitUsdc ({spending_limit_usdc})",
        }
    draft = {
        "site": TASKMARKET_SITE,
        "docs": TASKMARKET_DOCS,
        "mode": mode or "bounty",
        "description": description,
        "rewardUsdc": reward_usdc,
        "durationHours": duration_hours,
        "spendingLimitUsdc": spending_limit_usdc,
        "cliHint": (
            f'taskmarket task create --description {json.dumps(description)} '
            f"--reward {reward_usdc} --duration {duration_hours} --mode {mode or 'bounty'}"
        ),
        "warnings": [
            "Creating a task escrows USDC from the requester wallet.",
            "Only run the CLI after the human confirms.",
            "This tool never holds private keys.",
        ],
    }
    if not user_authorized:
        return {
            "status": "pending_approval",
            "message": "Draft prepared. Re-call with userAuthorized=true only after human approval.",
            "draft": draft,
        }
    return {
        "status": "approved_draft",
        "message": "User authorized the draft. Operator may run CLI within spendingLimitUsdc. Provider does not auto-execute.",
        "draft": draft,
    }


def submit_work(
    *,
    task_id: str,
    deliverable_summary: str,
    user_authorized: bool,
    artifact_paths: list[str] | None = None,
) -> dict[str, Any]:
    if not user_authorized:
        return {
            "status": "blocked",
            "reason": "userAuthorized=false. Refusing to submit.",
        }
    tid = normalize_task_id(task_id)
    files = artifact_paths or ["<path-to-deliverable>"]
    return {
        "status": "authorized_submission_plan",
        "taskId": tid,
        "deliverableSummary": deliverable_summary,
        "artifacts": files,
        "cliHints": [f"taskmarket task submit {tid} --file {json.dumps(f)}" for f in files],
        "notes": [
            "Worker submission to most bounties is free.",
            "Run CLI on the operator machine with the TaskMarket keystore.",
            "Never paste private keys into the agent context.",
        ],
    }


def already_integrated_check() -> dict[str, Any]:
    """Heuristic: AgentKit upstream action-providers listing has no taskmarket dir."""
    url = "https://api.github.com/repos/coinbase/agentkit/contents/typescript/agentkit/src/action-providers"
    try:
        listing = _get_json(url)
        names = [x.get("name") for x in listing if isinstance(x, dict)]
        return {
            "repo": "coinbase/agentkit",
            "path": "typescript/agentkit/src/action-providers",
            "has_taskmarket_dir": "taskmarket" in names,
            "sample_providers": names[:15],
            "conclusion": (
                "TaskMarket is NOT already integrated as an action provider."
                if "taskmarket" not in names
                else "taskmarket directory already exists — abort duplicate."
            ),
        }
    except urllib.error.URLError as e:
        return {"error": str(e)}
