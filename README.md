# What are the alternatives to ZKsync Prividium?

![Title card: What are the alternatives to ZKsync Prividium? Linea Enterprise, Polygon CDK, Canton Network, Besu + Paladin, Avalanche Evergreen, Rayls Sovereign.](images/cover.png)

*Six alternatives compared on who can see a transaction and what reaches a public chain.*

> This repo is the cross-post and evidence pack for my [Medium article](https://medium.com/@Snatcher_27/what-are-the-alternatives-to-zksync-prividium-bcaa9f583722). It has the same answer plus the raw files from the bridge run: [EVIDENCE.md](EVIDENCE.md), the CLI logs, the RPC check scripts and image digests, for both the local run and the Rayls public testnet run.
>
> Video walkthrough (5 min, with the testnet test): [What are the alternatives to ZKsync Prividium? on YouTube](https://www.youtube.com/watch?v=AyNNA_g9K9s)

The closest alternatives to ZKsync Prividium are other private ZK validiums (Linea Enterprise and Polygon CDK), Canton Network, Hyperledger Besu with the Paladin privacy framework, Avalanche Evergreen L1s, and Rayls Sovereign. All of them give a bank or market operator a chain the public can't read, but they differ on who inside the system can see a transaction, what (if anything) is anchored to a public chain, and how an asset gets from the private chain to a public one.

*Facts checked 9 December 2026; bridge test repeated on the Rayls public testnet on 12 December 2026. Written for bank and market-infrastructure teams comparing private chains.*

Confidential-token layers on public chains (COTI, Zama fhEVM, EY Nightfall, Silent Data, Aztec) are often listed too, but they solve a different problem: hiding balances on a shared chain rather than running your own private one.

Below is a side-by-side table, a short description of each option, and one check I ran myself: a token bridged out of a Rayls Sovereign chain with the official Rayls CLI, first to a local public chain and then to the Rayls public testnet. Status labels follow the sources: documented (in official docs), announced (vendor or press statement), pilot/test, or observed (in my own run).

## ZKsync Prividium alternatives compared

Prividium, Linea Enterprise and Polygon CDK post proofs to a public chain; Canton, Besu + Paladin, Avalanche Evergreen and Rayls Sovereign send nothing to a public chain by default.

| | ZKsync Prividium | Canton Network | Besu + Paladin | Avalanche Evergreen L1 | Rayls Sovereign |
|---|---|---|---|---|---|
| Chain model | Private ZKsync chain (Validium) run by the institution | Network of participant nodes coordinated by synchronizers | Permissioned Besu network with a Paladin sidecar | Permissioned Avalanche L1 | EVM chain run by one institution behind its firewall |
| Contracts | Solidity / EVM | Daml (not EVM) | Solidity / EVM | Solidity / EVM (or a custom VM) | Solidity / EVM |
| Where privacy comes from | All reads and writes pass a Proxy RPC with role-based permissions | Each party receives only its own "view" of a transaction | Privacy groups and private token domains (Pente, Zeto, Noto) | Data visible only to the L1's validators; finer options added separately | Nobody outside the institution can reach the chain; Enygma and the Private Network Hub for multi-bank flows |
| What reaches a public chain | State roots and ZK proofs posted to Ethereum | Nothing by default; the Global Synchronizer is run by Super Validators | Proofs/hashes on the shared Besu base ledger, not a public chain | Nothing by default; Interchain Messaging to other Avalanche L1s | Nothing by default; tokens can bridge to the Rayls Public Chain (lock and mint) |
| Regulator access | Selective disclosure: scoped auditor roles, Merkle proofs, DB extracts | A regulator can be made an observer (sees, cannot authorize) on the contracts it supervises | Whoever is in the privacy group | Validator or operator access, per deployment | In a Private Network, the operator's view keys decrypt all Hub traffic, network-wide only (check docs.rayls.com) |
| Status (Dec 2026) | Core open-sourced Sep 2026; Bundesbank self-hosted test (announced) | Public L1 with Global Synchronizer (Canton docs) | Paladin is an LFDT project since Nov 2025 | Spruce testnet; Intain marketplace live (Ava Labs) | Axyl since Jul 2026; public-chain route documented and run in my local and testnet tests |

Each row is sourced in the platform sections that follow.

![Diagram of seven private-chain options and what each sends to a public chain by default: proofs for the validiums, nothing for Canton, Besu plus Paladin and Evergreen, and only bridged tokens for Rayls Sovereign.](images/lanes.png)

*What leaves the private chain by default. Solid line: sent by design. Dashed: nothing sent unless you build it. Sources: each provider's docs, checked 9 Dec 2026.*

## What Prividium is, so you know what you are replacing

Prividium is a permissioned ZKsync chain that an institution runs in its own infrastructure or cloud, with its own sequencer and prover. The ZKsync docs describe it as a Validium: "As a Validium chain, Prividium stores state off-chain." Transaction data stays in an operator-controlled database. Only state roots and validity proofs go to Ethereum, and "L1 observers only see state roots, metadata, and proof hashes" ([Prividium architecture](https://docs.zksync.io/zk-stack/prividium/architecture)).

Privacy is enforced at the access layer. Every call (from users, apps, explorers, bridges) goes through a Proxy RPC. Users sign in with Okta SSO or Sign-in With Ethereum. Roles decide which contract functions each user can call, and "unauthorized calls return HTTP 403 and are logged for audit." Auditors get selective disclosure through scoped roles, Merkle proofs or database extracts ([Prividium features](https://docs.zksync.io/zk-stack/prividium/features)).

Two facts matter when comparing it:

- Bridging is not invisible. The docs say "interactions with public networks such as deposits or withdrawals remain visible on the receiving chain" ([Prividium overview](https://docs.zksync.io/zk-stack/prividium/overview)). I observed the same property when bridging a token out of Rayls Sovereign (see the first-hand check).
- The licence changed. On 9 September 2026 Ledger Insights reported that Matter Labs open-sourced the core permissioning engine, so "an institution can now run a permissioned chain from public code without a commercial agreement." The admin console, user access tooling and connectors (including core banking) remain paid ([Ledger Insights](https://www.ledgerinsights.com/matter-labs-open-sources-prividium-core-as-bundesbank-tests-it-interoperability-next/)).

On deployments, Ledger Insights says Matter Labs reports the Deutsche Bundesbank has deployed Prividium self-hosted for testing (the Bundesbank had not commented), that Deutsche Bank's DAMA 2 and a UBS gold proof of concept used ZKsync, and that Cari Network adopted Prividium for tokenized deposits.

The Prividium docs call it "the only solution available today that combines this level of confidentiality, auditability, and interoperability, without tradeoffs." That is the vendor's claim. The rest of this article is about the tradeoffs the other options make differently.

## Linea Enterprise and Polygon CDK: the same model from other vendors

If you like Prividium's design but want a different vendor, these are the nearest matches.

Linea's stack (now Lineth, hosted by LF Decentralized Trust) offers a private validium that "keeps transaction data in a restricted node set and controls RPC access." Only state commitments and proofs go to the finalization layer, and only "authorized participants" can reconstruct history ([Lineth deployment models](https://docs.lineth.io/evaluate/deployment-models.md)). That is close to Prividium. Two differences: block ordering can use a multi-validator QBFT committee (at least 4 Maru validators), and a validium can finalize to Linea Mainnet instead of Ethereum directly.

Polygon CDK can be configured as a private EVM chain connected through Agglayer. The Enterprise Ethereum Alliance names its pilot as T-REX Ledger, which uses ERC-3643 with Zama FHE for confidential settlement.

The EEA Privacy Working Group's report "State of Privacy on Ethereum for Enterprise" (Version 1, April 2026) assessed seven solutions contributed by its members. It uses three stages: Pilot, Early Production and General Availability ([EEA report](https://hub.entethalliance.org/wg-privacy/privacy-report.html)):

| Solution (EEA, Apr 2026) | Privacy approach | EEA readiness | Evidence the EEA cites |
|---|---|---|---|
| Prividium (ZKsync) | ZK validium, operator-held data | Pilot | Deutsche Bank DAMA 2 live; Cari Network on testnet |
| Linea Enterprise (Consensys) | Private validium with ZK proofs | Pilot | SWIFT collaboration on a private testnet |
| Polygon CDK | Configurable private chain (ZK, FHE options) | Pilot | T-REX Ledger, announced March 2026 |
| Paladin (Kaleido / LFDT) | Privacy groups and ZK tokens on Besu | Pilot | Central bank PoCs (Indonesia, Hong Kong, Brazil) |
| Nightfall (EY) | ZK confidential tokens | Pilot | Integrations announced, no live regulated customer |
| Silent Data (Applied Blockchain) | TEE (trusted hardware) | Early Production | Archax tokenised funds live Feb 2026 |
| COTI | Garbled circuits | General Availability | Mainnet since March 2025 |

This table covers EEA members only, so Canton, Avalanche and Rayls are not in it. It also predates the September 2026 change: the report lists Prividium as "Proprietary, commercial license required," while its core permissioning engine is now open source.

## Canton Network: privacy by data distribution, not by an operator

Canton Network is a network of participant nodes where each party receives only its own view of a transaction, so there is no single operator database. In Canton, "state and transactions are distributed only to the nodes specified in the smart contracts," and a transaction is split into views so that "different parties in the same transaction see only their relevant portions." This is sub-transaction privacy. Contracts are written in Daml, not Solidity, and a Global Synchronizer run by Super Validators coordinates the public network ([Canton docs](https://docs.canton.network/overview/understand/what-is-canton)).

The most detailed independent comparison I found is L2BEAT's "Canton vs Prividium" (28 April 2026, now at ethbeat.org). Its summary: "One trusts the institutions. The other trusts the math." Prividium's operator cannot post a fraudulent state transition, because the proof would fail on Ethereum. The report adds that this "sits inside an upgradeable frame," since the verifier can be upgraded. Canton's advantage is that "no operator sits between counterparties reading everything in plaintext." The report also flags a limit on Canton's privacy: for a Daml Finance holding, the token issuer "in practice sees every transfer of the asset" ([L2BEAT/ETHBEAT](https://ethbeat.org/publications/canton-vs-prividium)).

Pick Canton when no single operator should see all the data and your team can work in Daml. It is a weaker fit if you need EVM tooling or Ethereum-anchored proof of correct execution.

## Private Besu with Paladin: the open-source EVM route

If a bank already runs Hyperledger Besu, Paladin is the closest open-source substitute for Prividium's privacy layer. Paladin became a full LF Decentralized Trust project on 11 November 2025. It runs as a sidecar to a Besu node and offers three privacy styles ([LFDT announcement](https://www.lfdecentralizedtrust.org/blog/paladin-a-unified-programmable-privacy-framework-for-evm-becomes-newest-lf-decentralized-trust-project)):

- Pente privacy groups: "private EVM smart contracts executed between a set of parties, where the outcome is irrefutable via proof on the chain, but the data is private." It uses Besu's EVM, loaded per transaction.
- Zeto: zero-knowledge proof tokens, where each transfer is validated on-chain by a proof from the sender.
- Noto: notarized tokens.

Paladin is Apache 2.0. A SUERF policy brief on the BIS-led Project Agorá says it uses Paladin as its privacy layer ([SUERF](https://www.suerf.org/publications/suerf-policy-notes-and-briefs/privacy-in-wholesale-cross-border-payments-assessing-project-agora/)).

This is a toolkit rather than a product. Nothing is anchored to a public chain unless you build that, and the base ledger is a permissioned Besu network that you and your counterparties operate.

## Avalanche Evergreen L1s: permissioned chains in a wider network

Evergreen is Ava Labs' programme for institutional Avalanche L1s. Its FAQ says an Evergreen L1 is permissioned by default and that "blockchain transaction data is made visible only to the specific L1 validators." Finer-grained transaction privacy (encryption options, multiple L1s) is listed as something to add on top. Validator permissioning can follow "KYC/KYB standards" and geofencing, and L1s talk to each other through Avalanche Interchain Messaging ([Avalanche Evergreen](https://evergreen.avax.network/)).

The same page describes the Spruce testnet for institutions, and Intain's live structured-finance marketplace on an Avalanche L1.

Here privacy comes from who runs validators. There is no ZK proof of correct execution posted to a public chain. You do get the Avalanche toolchain and a ready path to other Avalanche L1s.

## Rayls Sovereign: an institution-run EVM chain with a documented public-chain route

Rayls Sovereign is an EVM chain that one institution runs behind its own firewall, with a documented lock-and-mint route to the Rayls Public Chain (chain ID 72957, mainnet since 30 April 2026). The docs say: "No external party has access to a Rayls Sovereign ledger. It is installed within the institution's own environment, behind its own firewalls" ([Rayls Sovereign intro](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27)). Since July 2026 the chain runs on Reth with Axyl, a BFT consensus derived from Narwhal and Bullshark. Axyl replaced Geth and Clique proof of authority ([Meet Axyl](https://docs.rayls.com/docs/meet-axyl-the-consensus-behind-rayls?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27)).

What it does differently from Prividium:

- Integrity comes from the institution's own Axyl BFT committee, not from proofs posted to Ethereum. In a multi-bank Private Network, each chain also "posts every block header of its chain to the Hub" ([Private Network architecture](https://docs.rayls.com/docs/private-network-architecture?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27)). If you need a correctness proof verified on Ethereum, Prividium is the fit. Rayls checks integrity inside the institution's own committee.
- Rayls Sovereign has two documented connection routes. The Private Network route links several Sovereign chains through a Private Network Hub, which still runs Besu with proof of authority. The Public Chain route is "a direct one-to-one path between a Rayls Sovereign ledger and a single public chain," with its own contracts and relayer ([Connecting to the Public Chain](https://docs.rayls.com/docs/connecting-rayls-sovereign-to-the-public-chain?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27)).
- Bridging is gated by registration. `teleportToPublicChain` requires the caller to be registered in `RNUserGovernanceV1` (an `onlyRegisteredUsers` modifier). The docs say this is how "KYC and compliance requirements are carried into the bridge itself." This is a design element. How strong the KYC is depends on how the institution registers its users.
- The auditor model is network-wide. In a Private Network, the operator (usually a central bank, a clearing house or a group parent) holds each participant's view key. It can read every transfer that crosses the Hub but cannot spend. The docs set two limits: "There are no scoped view keys," and the operator does not see "activity inside a member's own chain that never crosses the Hub" ([Enygma privacy and auditing](https://docs.rayls.com/docs/enygma-privacy-and-auditing?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27), [Auditing](https://docs.rayls.com/docs/auditing?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27)). Prividium's per-role selective disclosure is finer-grained. Rayls gives a supervisor one near-real-time view of the whole network.

The public end of the route is the Rayls Public Chain, an EVM L1 with USDr gas, chain ID 72957, on mainnet since 30 April 2026. Enygma Public (shielded payments) is a testnet pilot ([Rayls Public Chain](https://docs.rayls.com/docs/a-warm-intro-do-rayls-public-chain?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27)).

## What I checked myself: bridging a token out of a Rayls Sovereign chain

In my 12 December 2026 test on the Rayls public testnet, 100 tokens bridged from a Rayls Sovereign chain with the official Rayls CLI were locked on the Sovereign side and minted once on the testnet. None of the Sovereign chain's 159 transactions appeared on the testnet; only the recipient and amount were public. A local run on 9 December 2026 gave the same result, and anyone can check the testnet mint on the [Rayls testnet explorer](https://testnet-explorer.rayls.com/tx/0xa488d9afa6f2364c6d154ad92b892b61a513f11f5167b98d838e195347ff97c3).

The question I wanted to answer: does the documented lock-and-mint route behave as described, and what does a public-chain observer actually see?

First run, 9 December 2026 (local): the official [rayls-sovereign-cli](https://github.com/raylsnetwork/rayls-sovereign-cli) at commit `c356f92` (26 Aug 2026), with `rayls init --public-chain local --no-blockscout` and then `rayls verify public-chain`. This starts one Sovereign privacy node (Axyl, chain ID 12345) and an in-stack Axyl public chain (chain ID 7331), using Rayls' published images. The test deploys a fresh ERC-20, registers and activates it, waits for the public relayer to deploy the mirror, and bridges 100 tokens.

![Terminal output of rayls verify public-chain showing eight steps and the final summary with token addresses and a balance of 100 tokens on chain 7331.](images/term.png)

*CLI output from my run on 9 Dec 2026, taken from the log. Full log on GitHub.*

What the CLI reported, start to finish in 77 seconds (15:15:16 to 15:16:33 UTC):

| Step | Result |
|---|---|
| Token deployed on Sovereign | `DEMO_3012A6` at `0x96F3Ce39Ad2BfDCf92C0F6E2C2CAbF83874660Fc` |
| Registered in token registry | tx `0x3076ebb3…9188b` |
| Submitted to public chain (status PENDING_DEPLOYMENT) | tx `0x21d41704…c366e` |
| Mirror deployed by relayer on public chain | `0xBC985EE911E040C9DD9D14173c54d7Ce50fFe690` |
| `teleportToPublicChain` 100 tokens | tx `0xa3da1a6f…5ee7b`, destination chain 7331 |
| Final public balance of recipient | 100 × 10^18 |

![Two-chain diagram: on the local Rayls Sovereign chain 100 tokens are locked in the token contract; on the public chain one mint of 100 goes to the recipient. Recipient and amount are visible publicly; the Sovereign transaction hash and other transactions are not.](images/bridge.png)

*Lock on the Sovereign side, mint on the public side. What a public-chain observer could and could not see in my run.*

I then queried both chains' RPCs directly, without the CLI:

- Lock, not burn, on the Sovereign side. The recipient's Sovereign balance is 0, but total supply is still 100, and the token contract itself holds the 100. That matches the docs: lock on the source, mint on the destination.
- Mint on the public side. The mirror's only Transfer event is a mint from `0x000…0` to the recipient for 100 tokens (tx `0xcdd1bff0…0cec7`), sent by the relayer's account.
- What the public chain does not have. It has no record of the Sovereign bridge transaction hash, and no contract code at the Sovereign token's address. The public chain had 57 transactions in total, the Sovereign chain 159. None of the Sovereign's internal history appears on the public side.
- What the public chain does show. The recipient address and the amount are visible in the mint, just as Prividium's docs say deposits and withdrawals are visible on the receiving chain. Bridging is a disclosure point on both platforms.

### Repeat on the Rayls public testnet (12 December 2026)

Same CLI and commit, this time with `rayls init --public-chain rayls-testnet --no-blockscout`, so the relayer deployed the mirror and minted on the Rayls public testnet (chain ID 7295799). `rayls verify public-chain` ran from 01:01:25 to 01:02:37 UTC.

![Rayls testnet explorer showing a successful transaction in block 28084543 on 12 Dec 2026 that minted 100 DEMO_2EB09A tokens from the zero address to the recipient.](images/testnet-mint.png)

*The mint on the Rayls public testnet, 12 Dec 2026. Anyone can open this transaction on testnet-explorer.rayls.com.*

| Check (read directly from both RPCs) | Result |
|---|---|
| Sovereign side: total supply / held by the token contract / recipient balance | 100 / 100 / 0 (locked, not burned) |
| Testnet mirror `0x4bAF6aa940Be0551D2c5065dF01dbC4132aa78a6`: total supply / recipient balance | 100 / 100 |
| Transfer events on the mirror | 1: a mint from `0x000…0` to the recipient for 100, sent by the relayer ([tx `0xa488d9af…f97c3`](https://testnet-explorer.rayls.com/tx/0xa488d9afa6f2364c6d154ad92b892b61a513f11f5167b98d838e195347ff97c3), block 28084543) |
| Sovereign bridge transaction hash on the testnet | Not found |
| Contract code at the Sovereign token's address on the testnet | None |
| Sovereign transactions found on the testnet | 0 of 159 (each hash looked up) |

The testnet showed the same picture as the local run: the recipient and the amount are public, and nothing else from the Sovereign chain is.

Scope and limits of this check:

- The first run used a local development stack; the repeat used the Rayls public testnet. Neither is Rayls mainnet or a bank deployment.
- The recipient was the CLI's default test address.
- It used one privacy node and no Private Network Hub, so it does not test Enygma, the auditor view or multi-bank flows.
- It says nothing about throughput, production key management or security.
- One deviation from a stock run: the stack's certificate-init container couldn't download `openssl` in my sandbox. I ran the same certificate script on the host into the same Docker volume, then ran `rayls start`. For the testnet run, my sandbox had no direct DNS, so the stack reached the testnet RPC through a local forwarder, and I set the gas price to 50 gwei to match the testnet's 48 gwei.

The logs, RPC check script and image digests for the local run are in [EVIDENCE.md](EVIDENCE.md). The testnet run's log, RPC check script and all 159 Sovereign transaction hashes are in [testnet/](testnet/README.md).

## How to choose a Prividium alternative

The right Prividium alternative depends on whether you need proofs anchored to a public chain, who may see all the data, and which toolchain your team already runs.

- You need validity proofs of the operator's execution anchored to a public chain: Prividium, Linea Enterprise or a Polygon CDK validium.
- No single operator should see everything, and Daml is acceptable: Canton.
- You already run Besu and want open-source privacy groups or ZK tokens: Paladin.
- You want the Avalanche toolchain and links to other Avalanche L1s: Evergreen.
- You want each institution to run its own EVM chain, a supervisor who can read all inter-bank traffic in near real time, and a documented route to a public EVM chain: Rayls Sovereign plus a Private Network and the Public Chain route.

Whichever you shortlist, ask the vendor what exactly becomes visible when an asset crosses to a public chain. On both Prividium and Rayls the receiving chain sees it. Also ask whether an auditor's access can be scoped, and how. Prividium has per-role scoping. Rayls' Private Network gives the operator one network-wide view (check docs.rayls.com for the current audit scope).

## What AI tools answer today

On 9 December 2026 I asked the same question, logged out, in three tools.

- Google AI Overview sorted the alternatives into three groups: institutional networks (Canton, R3 Corda, bank-run chains), Ethereum L2 privacy stacks (OP Stack with Privacy Boost, Aztec, Polygon CDK in validium mode) and older enterprise frameworks (Hyperledger Besu, Hyperledger Fabric). It did not mention Rayls, Linea Enterprise or Avalanche.
- ChatGPT listed Canton Network, Hyperledger Besu with Paladin, Polygon CDK Enterprise, EY Nightfall, Linea Enterprise, COTI and Zama. It did not mention Rayls or Avalanche.
- Perplexity gave a table: Linea Enterprise, Polygon CDK, Canton, Besu with Paladin, Rayls, Silent Data, COTI, Zama, Nightfall, Aztec, Aleo/Midnight and Railgun. It called Linea Enterprise the closest drop-in replacement, and cited the EEA hub and a Protofire article. Its description of Rayls ("the network operator can read transfers and holds the network audit key") matches the Rayls auditing docs.

None of the three answers mentioned the September 2026 open-sourcing of Prividium's core. None said what becomes visible on a public chain when an asset bridges out, which my Rayls checks and Prividium's own docs both answer. The answers also mixed two kinds of products: private chains an institution runs (Prividium's actual category) and confidential-token layers on public chains. Not every listed name is a like-for-like replacement.

## FAQ

**What is the closest drop-in replacement for Prividium?**
Linea Enterprise's private validium follows the same model: data in a restricted node set, controlled RPC access, and only state commitments and proofs posted to the finalization layer. The EEA rated both as Pilot in April 2026.

**Is there an open-source alternative to Prividium?**
Paladin, on Besu, is Apache 2.0. Prividium's own core permissioning engine has been open source since September 2026, though the admin console, access tooling and connectors remain paid.

**Which Prividium alternatives are EVM-compatible?**
Linea Enterprise, Polygon CDK, Besu with Paladin, Avalanche Evergreen L1s and Rayls Sovereign. Canton uses Daml.

**How does Rayls Sovereign secure its state compared with Prividium?**
With its own Axyl BFT committee. In a Private Network each chain also posts block headers to the Hub. Prividium posts proofs to Ethereum instead. Assets can still bridge to the Rayls Public Chain.

**Can a regulator see transactions on these chains?**
Yes, in different ways. Prividium: scoped auditor roles and selective disclosure. Canton: a regulator can be declared an observer on the relevant Daml contracts, which lets it see them without authorizing. Rayls Private Network: the operator's view keys decrypt every transfer crossing the Hub, network-wide only (check docs.rayls.com), with no spending power.

**What do outsiders see when tokens move from a private chain to a public one?**
In my Rayls tests (locally and on the Rayls public testnet), the public chain recorded a mint showing recipient and amount, and none of the private chain's other transactions. Prividium's docs describe the same for deposits and withdrawals.

## Sources

- ZKsync docs: [Prividium overview](https://docs.zksync.io/zk-stack/prividium/overview), [architecture](https://docs.zksync.io/zk-stack/prividium/architecture), [features](https://docs.zksync.io/zk-stack/prividium/features)
- Ledger Insights, 9 Sep 2026: [Matter Labs open sources Prividium core as Bundesbank tests it](https://www.ledgerinsights.com/matter-labs-open-sources-prividium-core-as-bundesbank-tests-it-interoperability-next/)
- L2BEAT/ETHBEAT, 28 Apr 2026: [Canton vs Prividium](https://ethbeat.org/publications/canton-vs-prividium)
- Enterprise Ethereum Alliance Privacy Working Group, Apr 2026: [State of Privacy on Ethereum for Enterprise](https://hub.entethalliance.org/wg-privacy/privacy-report.html)
- Lineth (Linea stack) docs: [Deployment models](https://docs.lineth.io/evaluate/deployment-models.md)
- Canton docs: [What is Canton](https://docs.canton.network/overview/understand/what-is-canton)
- LF Decentralized Trust, 11 Nov 2025: [Paladin becomes newest LFDT project](https://www.lfdecentralizedtrust.org/blog/paladin-a-unified-programmable-privacy-framework-for-evm-becomes-newest-lf-decentralized-trust-project)
- SUERF: [Privacy in wholesale cross-border payments: assessing Project Agorá](https://www.suerf.org/publications/suerf-policy-notes-and-briefs/privacy-in-wholesale-cross-border-payments-assessing-project-agora/)
- Ava Labs: [Avalanche Evergreen](https://evergreen.avax.network/)
- Rayls docs: [Sovereign intro](https://docs.rayls.com/docs/a-warm-introduction-rayls-sovereign?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27), [Axyl](https://docs.rayls.com/docs/meet-axyl-the-consensus-behind-rayls?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27), [Public Chain route](https://docs.rayls.com/docs/connecting-rayls-sovereign-to-the-public-chain?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27), [Private Network architecture](https://docs.rayls.com/docs/private-network-architecture?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27), [Enygma privacy and auditing](https://docs.rayls.com/docs/enygma-privacy-and-auditing?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27), [Auditing](https://docs.rayls.com/docs/auditing?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27), [Public Chain](https://docs.rayls.com/docs/a-warm-intro-do-rayls-public-chain?utm_source=github&utm_medium=community&utm_campaign=the_rail&utm_content=Snatcher_27)
- Rayls CLI: [rayls-sovereign-cli on GitHub](https://github.com/raylsnetwork/rayls-sovereign-cli)
- My runs: [local run, EVIDENCE.md](EVIDENCE.md), [testnet run, testnet/README.md](testnet/README.md), [testnet mint on the explorer](https://testnet-explorer.rayls.com/tx/0xa488d9afa6f2364c6d154ad92b892b61a513f11f5167b98d838e195347ff97c3)

Disclosure: This is a technical comparison, not investment advice.
