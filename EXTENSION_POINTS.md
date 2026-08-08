# AgentKit extension research

## Target

- Repo: https://github.com/coinbase/agentkit
- Docs: https://docs.cdp.coinbase.com/agent-kit/welcome
- Pattern: TypeScript `ActionProvider` + `@CreateAction` decorator (same as DefiLlama)

## Extension point

Providers live under:

`typescript/agentkit/src/action-providers/<name>/`

Minimal files (mirror DefiLlama):

- `index.ts` — re-exports
- `<name>ActionProvider.ts` — class extending `ActionProvider`
- `schemas.ts` — zod input schemas
- `constants.ts` — API base URL
- Unit test under `typescript/agentkit/src/action-providers/<name>/...test.ts` (if present for peers)

Export from `typescript/agentkit/src/action-providers/index.ts` and package public API if required.

## Why not already integrated

As of campaign start, AgentKit action-providers list includes wallet/DeFi/x402/social providers but **no TaskMarket / Daydreams task-market provider**. Confirmed by listing `typescript/agentkit/src/action-providers/` (no `taskmarket` directory).

## Auth / spend policy (bounty requirement)

- Browse/get tasks: free, no wallet spend.
- `prepare_delegation`: returns a draft payload; does **not** create/fund a task.
- `submit_work` / any future create-task action: require `userAuthorized: true` and optional `spendingLimitUsdc`. Refuse otherwise with an explicit error string.

## PR strategy

1. Develop provider in-tree under our workspace `src/taskmarket-action-provider/` (standalone copy for demo).
2. Port into a fork of `coinbase/agentkit` and open PR.
3. Evidence pack references PR URL + commit SHA.
