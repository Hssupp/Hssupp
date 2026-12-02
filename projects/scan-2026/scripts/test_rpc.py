# RECOVERY STATUS: EXACT
# Original source preserved in the prior SCAN 2026 preparation conversation.

import os
import requests
from dotenv import load_dotenv

load_dotenv()

rpc_url = os.getenv("ETH_RPC_URL")

if not rpc_url:
    raise RuntimeError("ETH_RPC_URL이 .env에 없습니다.")

payload = {
    "jsonrpc": "2.0",
    "method": "eth_blockNumber",
    "params": [],
    "id": 1,
}

response = requests.post(
    rpc_url,
    json=payload,
    timeout=20,
)
response.raise_for_status()

result = response.json()

print("Raw block number:", result["result"])
print("Decimal block number:", int(result["result"], 16))
