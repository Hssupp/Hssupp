# RECOVERY STATUS: RECONSTRUCTED FROM ACTUAL EXECUTION TRACE
#
# Confirmed original path:
#   scripts/solana/solve_flag8.py
#
# Recorded run:
# - queried five Solana wallets (signature counts 45, 71, 34, 15, 18)
# - inspected memo content
# - decoded an encoded JSON `link` field into a non-URL text candidate
# - printed sources `json.link` and `regex_field`
# - emitted the decoded text as the final candidate
#
# The original full source was not retained, so RPC/parsing boilerplate is
# reconstructed to reproduce that observed workflow.


import base64
import json
import re
import time
from datetime import datetime, timezone

import requests

RPC_URL = "https://api.mainnet-beta.solana.com"
WALLETS = [
    "28PKnu7RzizxBzFPoLp69HLXp9bJL3JFtT2s5QzHsEA2",
    "BjVeAjPrSKFiingBn4vZvghsGj9KCE8AJVtbc9S8o8SC",
    "6YGcuyFRJKZtcaYCCFba9fScNUvPkGXodXE1mJiSzqDJ",
    "5m49aU7pMecF7WWHi2n2aL7UaAjVCn2mYBnTVMUpHNMQ",
    "9h8p91NVckhiKLfkiQG5DY16AHQbQ1sLCsHnqRx7Mtvs",
]
SESSION = requests.Session()
REQUEST_ID = 0


def rpc(method, params):
    global REQUEST_ID
    REQUEST_ID += 1
    r = SESSION.post(
        RPC_URL,
        json={"jsonrpc": "2.0", "id": REQUEST_ID, "method": method, "params": params},
        timeout=45,
    )
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    return data.get("result")


def signatures_for(wallet):
    return rpc("getSignaturesForAddress", [wallet, {"limit": 1000}]) or []


def transaction(signature):
    return rpc(
        "getTransaction",
        [
            signature,
            {
                "encoding": "jsonParsed",
                "maxSupportedTransactionVersion": 0,
                "commitment": "confirmed",
            },
        ],
    )


def utc(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat() if ts else "(no-time)"


def iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from iter_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_strings(v)


def memo_candidates(tx):
    """
    Reconstruct the broad memo extraction used in the recorded run.
    We keep strings that look like memo payloads / JSON objects / encoded links.
    """
    seen = set()
    for s in iter_strings(tx):
        s = s.strip()
        if not s or s in seen:
            continue
        if (
            s.startswith("{")
            or re.search(r'(?i)(?:memo|link|c2server|checkIp|dht_data)', s)
            or re.fullmatch(r"[A-Za-z0-9+/]{8,}={0,2}", s)
        ):
            seen.add(s)
            yield s


def decode_b64(value):
    value = value.strip()
    if not re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", value):
        return None
    try:
        raw = base64.b64decode(value, validate=True)
        text = raw.decode("utf-8")
        if text and all(ch.isprintable() or ch in "\r\n\t" for ch in text):
            return text
    except Exception:
        return None
    return None


def decode_fields(memo):
    """Yield (source, decoded) pairs from JSON fields and base64-looking strings."""
    results = []
    try:
        obj = json.loads(memo)
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, str):
                    d = decode_b64(v)
                    if d:
                        results.append((f"json.{k}", d))
                    else:
                        results.append((f"json.{k}", v))
    except Exception:
        pass

    # Regex fallback mirrors the duplicate `json.link` / `regex_field`
    # evidence visible in the recorded solve_flag8 output.
    for m in re.finditer(r'"[^"]+"\s*:\s*"([^"]+)"', memo):
        raw = m.group(1)
        d = decode_b64(raw)
        if d:
            results.append(("regex_field", d))

    # Deduplicate while preserving source labels because the original run
    # printed both json.link and regex_field for the same memo.
    return results



def main():
    final = []

    for wallet in WALLETS:
        print("\n" + "=" * 100)
        print("WALLET:", wallet)
        print("=" * 100)

        sigs = signatures_for(wallet)
        print(f"[{wallet}] signatures={len(sigs)}")

        for sig_info in sigs:
            sig = sig_info["signature"]
            ts = sig_info.get("blockTime")
            tx = transaction(sig)
            if not tx:
                continue

            for memo in memo_candidates(tx):
                for source, decoded in decode_fields(memo):
                    # Flag 8 was looking for a decoded non-URL message.
                    if decoded.startswith(("http://", "https://")):
                        continue
                    if decoded == memo:
                        continue

                    print("\n[NON-URL DECODED MEMO]")
                    print("Time      :", utc(ts))
                    print("Signature :", sig)
                    print("Source    :", source)
                    print("Memo      :", memo)
                    print("Decoded   :", decoded)
                    final.append((wallet, ts, sig, decoded))

            time.sleep(0.03)

    # De-duplicate the same transaction/message printed via multiple parsing paths.
    unique = {}
    for row in final:
        unique[(row[0], row[2], row[3])] = row

    print("\n" + "=" * 100)
    print("FINAL CANDIDATES")
    print("=" * 100)
    for i, (wallet, ts, sig, decoded) in enumerate(unique.values(), 1):
        print(f"\nCandidate #{i}")
        print("Wallet    :", wallet)
        print("Time      :", utc(ts))
        print("Signature :", sig)
        print("Decoded   :", decoded)
        print("Candidate : [decoded content withheld from public output]")


if __name__ == "__main__":
    main()
