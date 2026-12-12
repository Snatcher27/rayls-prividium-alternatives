# Rayls testnet bridge test (12 December 2026)

A repeat of the local test, this time against the Rayls public testnet (chain ID 7295799).

**Result:** 100 tokens bridged from a Rayls Sovereign chain were locked on the Sovereign side and minted once on the Rayls testnet. None of the Sovereign chain's 159 transactions appear on the testnet. Only the recipient and amount were public.

## What I ran
- Official Rayls Sovereign CLI, commit c356f92, `rayls verify public-chain`, pointed at `https://testnet-rpc.rayls.com/`.
- Run window: 2026-12-12 01:01:25 to 01:02:37 UTC. Full output: `verify-public-chain-testnet.log`.

## Check it yourself on the explorer
- Mint transaction (block 28084543, sent by the relayer 0x150216C1c3ec66a31a63B406767aB830beFBc3aB): https://testnet-explorer.rayls.com/tx/0xa488d9afa6f2364c6d154ad92b892b61a513f11f5167b98d838e195347ff97c3
- Mirror token DEMO_2EB09A: https://testnet-explorer.rayls.com/token/0x4bAF6aa940Be0551D2c5065dF01dbC4132aa78a6
- Sovereign-side token: 0x96F3Ce39Ad2BfDCf92C0F6E2C2CAbF83874660Fc (no code at this address on the testnet).

## Independent RPC check
`check_testnet.py` reads both chains directly. Output is in `rpc-check-testnet.json`:

| Check | Value |
|---|---|
| Sovereign total supply | 100 |
| Held by the Sovereign token contract (locked) | 100 |
| Recipient balance on the Sovereign chain | 0 |
| Testnet mirror total supply | 100 |
| Recipient balance on the testnet | 100 |
| Transfer events on the mirror | 1 (mint 0x0 → recipient, 100) |
| Sovereign transactions found on the testnet | 0 of 159 (`sovereign-tx-hashes.txt`) |

## Scope
One Sovereign chain without a Private Network Hub, so no Enygma and no auditor view. Testnet, not mainnet. Nothing here measures performance or security. The recipient is the CLI's default test address.
