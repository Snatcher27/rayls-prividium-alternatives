import json, urllib.request, sys
PRIV="http://127.0.0.1:8545"; PUB="http://127.0.0.1:8845"
PT="0x96F3Ce39Ad2BfDCf92C0F6E2C2CAbF83874660Fc"; MT="0xBC985EE911E040C9DD9D14173c54d7Ce50fFe690"
R="0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
BR="0xa3da1a6f83f9e6bfb7c8acbf1a88b3af9b464edfd315dab2b3417a6a6155ee7b"
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def rpc(u,m,p):
    r=op.open(urllib.request.Request(u,json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode(),{"Content-Type":"application/json"}))
    return json.loads(r.read()).get("result")
def call(u,to,data): return rpc(u,"eth_call",[{"to":to,"data":data},"latest"])
bal=lambda u,t,a: int(call(u,t,"0x70a08231"+a[2:].lower().rjust(64,"0")),16)
ts=lambda u,t: int(call(u,t,"0x18160ddd"),16)
out={}
for n,u in (("sovereign",PRIV),("public",PUB)):
    out[n+"_chainId"]=int(rpc(u,"eth_chainId",[]),16); out[n+"_block"]=int(rpc(u,"eth_blockNumber",[]),16)
out["sovereign_token_balance_recipient"]=bal(PRIV,PT,R); out["sovereign_token_totalSupply"]=ts(PRIV,PT)
out["public_mirror_balance_recipient"]=bal(PUB,MT,R); out["public_mirror_totalSupply"]=ts(PUB,MT)
out["public_getCode_of_sovereign_token_len"]=len(rpc(PUB,"eth_getCode",[PT,"latest"]) or "0x")
out["public_lookup_of_sovereign_bridge_tx"]=rpc(PUB,"eth_getTransactionByHash",[BR])
rc=rpc(PRIV,"eth_getTransactionReceipt",[BR]); out["sovereign_bridge_tx_status"]=rc and rc["status"]; out["sovereign_bridge_tx_block"]=rc and int(rc["blockNumber"],16)
out["sovereign_bridge_tx_log_emitters"]=rc and sorted({l["address"] for l in rc["logs"]})
logs=rpc(PUB,"eth_getLogs",[{"fromBlock":"0x0","toBlock":"latest","address":MT,"topics":["0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"]}])
out["public_mirror_transfer_logs"]=[{"tx":l["transactionHash"],"block":int(l["blockNumber"],16),"from":"0x"+l["topics"][1][-40:],"to":"0x"+l["topics"][2][-40:],"value":int(l["data"],16)} for l in logs]
for l in out["public_mirror_transfer_logs"]:
    t=rpc(PUB,"eth_getTransactionByHash",[l["tx"]]); l["tx_sender"]=t["from"]; l["tx_to"]=t["to"]
print(json.dumps(out,indent=1))
