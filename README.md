# AgentKit TaskMarket Action Provider

Public integration of [TaskMarket](https://taskmarket.dev) into [Coinbase AgentKit](https://github.com/coinbase/agentkit).

## What this is
A drop-in ActionProvider (	askmarket) that lets agents:
- list open TaskMarket tasks
- fetch a task brief
- prepare a delegation draft (never auto-funds)
- prepare a work submission only when `userAuthorized=true`

## Security
- No private keys
- No silent USDC spends
- Create/fund stays behind explicit human authorization + spending limit

## Layout
- `taskmarket/` — TypeScript provider sources (AgentKit-shaped)
- `agentkit-patch/taskmarket/` — files to copy into `typescript/agentkit/src/action-providers/taskmarket`
- `taskmarket_core.py` — standalone demo/test client
- `tests/` `demos/` — reproducible verification

## Integrate into AgentKit
1. Copy `agentkit-patch/taskmarket` into `coinbase/agentkit` at `typescript/agentkit/src/action-providers/taskmarket`
2. Add `export * from "./taskmarket";` to `action-providers/index.ts`
3. Use `taskmarketActionProvider()` alongside other providers

## Verify without Node AgentKit build
```bash
python tests/test_taskmarket_core.py -v
python demos/run_demo.py
```
