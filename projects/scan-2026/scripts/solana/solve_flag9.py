# RECOVERY STATUS: RECONSTRUCTED FROM ACTUAL EXECUTION TRACE
#
# Confirmed original path:
#   scripts/solana/solve_flag9.py
#
# The retained run shows:
# - same five wallets
# - Solana mainnet RPC
# - per-wallet raw signature count, memo transaction count, and unique IPv4s
# - selection of the wallet that referenced exactly one unique IP
# - selected a final single-IP wallet candidate
# - evidence lines decoded from JSON/base64 memo values
#
# Full source was not retained; RPC/memo traversal is reconstructed.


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


IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")


def valid_ipv4(ip):
    try:
        return all(0 <= int(part) <= 255 for part in ip.split("."))
    except Exception:
        return False


def main():
    print("RPC URL:", RPC_URL)

    summaries = {}
    evidence_by_wallet = {}

    for wallet in WALLETS:
        print("\n" + "=" * 100)
        print("WALLET:", wallet)
        print("=" * 100)

        sigs = signatures_for(wallet)
        times = [s.get("blockTime") for s in sigs if s.get("blockTime")]
        if times:
            print(f"[debug] raw={len(sigs)}, newest={max(times)}, oldest={min(times)}")

        wallet_ips = set()
        evidence = []
        memo_tx_count = 0

        for sig_info in sigs:
            sig = sig_info["signature"]
            ts = sig_info.get("blockTime")
            tx = transaction(sig)
            if not tx:
                continue

            found_memo = False
            for memo in memo_candidates(tx):
                decoded_items = [(None, memo)] + decode_fields(memo)
                local_hit = False

                for source, decoded in decoded_items:
                    ips = {ip for ip in IP_RE.findall(decoded) if valid_ipv4(ip)}
                    if not ips:
                        continue
                    local_hit = True
                    wallet_ips.update(ips)
                    evidence.append({
                        "time": ts,
                        "signature": sig,
                        "memo": memo,
                        "decoded": decoded,
                        "ips": sorted(ips),
                        "source": source,
                    })

                if local_hit:
                    found_memo = True

            if found_memo:
                memo_tx_count += 1
            time.sleep(0.03)

        print("Scenario-window transactions:", len(sigs))
        print("Memo transactions:", memo_tx_count)
        print("Unique IPv4 addresses:", sorted(wallet_ips))

        summaries[wallet] = sorted(wallet_ips)
        evidence_by_wallet[wallet] = evidence

    print("\n" + "=" * 100)
    print("PER-WALLET IP SUMMARY")
    print("=" * 100)

    for wallet, ips in summaries.items():
        print("\nWallet   :", wallet)
        print("IP count :", len(ips))
        print("IPs      :", ", ".join(ips) if ips else "(none)")

    print("\n" + "=" * 100)
    print("SINGLE-IP WALLET CANDIDATES")
    print("=" * 100)

    found = False
    for wallet, ips in summaries.items():
        if len(ips) != 1:
            continue
        found = True
        ip = ips[0]
        print("\nWallet :", wallet)
        print("IP     :", ip)
        print("Candidate IP: [withheld from public summary]")
        print("Evidence:")

        for e in evidence_by_wallet[wallet]:
            if ip not in e["ips"]:
                continue
            print("-" * 100)
            print("Time      :", utc(e["time"]))
            print("Signature :", e["signature"])
            print("Memo      :", e["memo"])
            print("Decoded   :", e["decoded"])

    if not found:
        print("단일 IP만 참조한 지갑을 찾지 못했습니다.")


if __name__ == "__main__":
    main()
