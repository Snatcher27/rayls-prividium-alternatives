"""Independent RPC checks of the 12 Dec 2026 Rayls testnet bridge run (no CLI involved)."""
import json, urllib.request, sys
SOV = "http://127.0.0.1:8545"
PUB = "https://testnet-rpc.rayls.com/"
TOKEN = "0x96F3Ce39Ad2BfDCf92C0F6E2C2CAbF83874660Fc"
MIRROR = "0x4bAF6aa940Be0551D2c5065dF01dbC4132aa78a6"
RECIP = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
BRIDGE_TX = "0x1c52debc944a43d76e99355945a859d3d4c8d0bec62ee24dc5d10ea443aadb73"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
def rpc(url, method, params):
    req = urllib.request.Request(url, data=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode(),
                                 headers={"Content-Type":"application/json","User-Agent":"rayls-bridge-test/1.0"})
    r = json.load(urllib.request.urlopen(req, timeout=60))
    if "error" in r: raise RuntimeError(r["error"])
    return r["result"]
def call(url, to, data): return int(rpc(url, "eth_call", [{"to":to,"data":data}, "latest"]), 16)
def bal(url, tok, who): return call(url, tok, "0x70a08231" + who[2:].lower().rjust(64, "0"))
def supply(url, tok): return call(url, tok, "0x18160ddd")
E = 10**18
out = {}
out["sovereign_chain_id"] = int(rpc(SOV, "eth_chainId", []), 16)
out["public_chain_id"] = int(rpc(PUB, "eth_chainId", []), 16)
out["sov_total_supply"] = supply(SOV, TOKEN) / E
out["sov_token_contract_holds"] = bal(SOV, TOKEN, TOKEN) / E
out["sov_recipient_balance"] = bal(SOV, TOKEN, RECIP) / E
out["pub_mirror_total_supply"] = supply(PUB, MIRROR) / E
out["pub_recipient_balance"] = bal(PUB, MIRROR, RECIP) / E
pub_head = int(rpc(PUB, "eth_blockNumber", []), 16)
logs = rpc(PUB, "eth_getLogs", [{"address": MIRROR, "fromBlock": hex(pub_head - 90000), "toBlock": hex(pub_head), "topics": [TRANSFER]}])  # mirror was deployed minutes earlier
out["pub_mirror_transfer_events"] = [{"from": "0x"+l["topics"][1][-40:], "to": "0x"+l["topics"][2][-40:],
    "amount": int(l["data"], 16) / E, "tx": l["transactionHash"], "block": int(l["blockNumber"], 16)} for l in logs]
for ev in out["pub_mirror_transfer_events"]:
    ev["sent_by"] = rpc(PUB, "eth_getTransactionByHash", [ev["tx"]])["from"]
out["pub_has_bridge_tx"] = rpc(PUB, "eth_getTransactionByHash", [BRIDGE_TX]) is not None
out["pub_code_at_sovereign_token_address"] = rpc(PUB, "eth_getCode", [TOKEN, "latest"]) not in ("0x", "0x0")
out["pub_code_at_mirror"] = len(rpc(PUB, "eth_getCode", [MIRROR, "latest"])) > 2
# Every transaction ever recorded on the Sovereign chain, looked up on the public testnet.
head = int(rpc(SOV, "eth_blockNumber", []), 16)
hashes = []
for b in range(0, head + 1):
    hashes += rpc(SOV, "eth_getBlockByNumber", [hex(b), False])["transactions"]
found = [h for h in hashes if rpc(PUB, "eth_getTransactionByHash", [h]) is not None]
out["sov_blocks"] = head + 1
out["sov_tx_total"] = len(hashes)
out["sov_tx_found_on_public"] = len(found)
open("/root/rayls-testnet/evidence/sovereign-tx-hashes.txt", "w").write("\n".join(hashes) + "\n")
print(json.dumps(out, indent=2))
