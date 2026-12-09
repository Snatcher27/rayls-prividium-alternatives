# Rayls Sovereign → public chain bridge: local run evidence (9 Dec 2026)

Evidence for the article "What are the alternatives to ZKsync Prividium?".

## What was run
- Official CLI: https://github.com/raylsnetwork/rayls-sovereign-cli at commit `c356f9211b168c643d8f25d26df709af7dc4dd92` (2026-08-26)
- `rayls init --public-chain local --no-blockscout`, then `rayls start`, then `rayls verify public-chain`
- Lean, hub-less stack: one Sovereign privacy node (chain ID 12345) and an in-stack Axyl public chain (chain ID 7331). Pulled images and their digests are listed in `environment.txt`.
- One deviation: the `certs-init` container could not reach the Alpine package mirror from the sandbox. The same certificate script ran on the host into the same Docker volume (`stack_rayls-certs`), then `rayls start` was run.

## Result
| Item | Value |
|---|---|
| Sovereign token | `DEMO_3012A6` `0x96F3Ce39Ad2BfDCf92C0F6E2C2CAbF83874660Fc` |
| Public mirror | `0xBC985EE911E040C9DD9D14173c54d7Ce50fFe690` |
| Bridge tx (Sovereign) | `0xa3da1a6f83f9e6bfb7c8acbf1a88b3af9b464edfd315dab2b3417a6a6155ee7b` |
| Mint tx (public) | `0xcdd1bff099618bbebabea2a11ef95f1d2343bb7def215a690e950b3d7210cec7` |
| Final public balance | 100000000000000000000 wei (100 tokens) |
| Sovereign lock | token contract holds 100; recipient Sovereign balance 0; total supply unchanged |
| Public chain has the Sovereign tx? | No (`eth_getTransactionByHash` returns null) |
| Tx counts | public 57 / Sovereign 159 |

## Files
- `verify-public-chain.log`: CLI output (ANSI codes stripped)
- `rpc-check.json`, `lock-check.txt`: independent JSON-RPC queries against both chains
- `check.py`: the query script (standard library only)
- `environment.txt`: CLI commit, image digests, host
- `docker-compose.generated.yaml`: the compose file the CLI generated

## Limits
This is a local development stack, not Rayls mainnet or a bank deployment. There was no Private Network Hub, Enygma or auditor view, and no performance or security testing. The addresses are local dev chain addresses and won't resolve on any public explorer.
