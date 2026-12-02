# RECOVERY STATUS: EXACT
# Original source preserved in the prior SCAN 2026 preparation conversation.

import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ETHERSCAN_API_KEY")

if not api_key:
    raise RuntimeError("ETHERSCAN_API_KEY가 .env에 없습니다.")

params = {
    "chainid": "1",
    "module": "proxy",
    "action": "eth_blockNumber",
    "apikey": api_key,
}

response = requests.get(
    "https://api.etherscan.io/v2/api",
    params=params,
    timeout=20,
)
response.raise_for_status()

print(response.json())
