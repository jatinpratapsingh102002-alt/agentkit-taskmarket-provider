# Track A — TaskMarket × Coinbase AgentKit

- **Bounty URL:** https://taskmarket.dev/tasks/0x8e416ba0f3e473d2dddc7f7afc03ca35ab12b95972818808e9eff0d1e98e31fb
- **Task ID:** `0x8e416ba0f3e473d2dddc7f7afc03ca35ab12b95972818808e9eff0d1e98e31fb`
- **Reward:** multi-winner, up to nine × 0.50 USDC (4.5 USDC pool)
- **Deadline:** ~2026-08-22
- **Target product:** [Coinbase AgentKit](https://github.com/coinbase/agentkit)

## Required evidence

- Official project name, repo, website
- Proof TaskMarket not already integrated
- Public PR URL + commit SHA
- Tests + reproducible demo
- Screenshots/logs
- Status: merged / approved / submitted/open / blocked

## Our deliverable

Custom AgentKit action provider `taskmarket` with:

1. `taskmarket_list_open_tasks`
2. `taskmarket_get_task`
3. `taskmarket_prepare_delegation` (draft only; requires user approval fields)
4. `taskmarket_submit_work` (blocked unless `userAuthorized === true`)

No silent spends. No private-key exposure.
