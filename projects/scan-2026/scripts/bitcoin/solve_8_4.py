# RECOVERY STATUS: RECONSTRUCTED FROM ACTUAL EXECUTION TRACE
#
# Confirmed original path:
#   scripts/bitcoin/solve_8_4.py
#
# The terminal record preserves:
# - ETH deposit = 2024-08-30T19:13:59Z
# - BTC search window = +5 min through +45 min
# - timestamp -> block-height binary search
# - first block 859123
# - scans of blocks 859123 and 859124
# - 57 + 25 candidate outputs
# - candidate fields and flag-format output
#
# The exact original REST endpoint string and amount-threshold constants were
# not preserved. Those implementation details are reconstructed below.


import time
from datetime import datetime, timezone

import requests

# The exact public Bitcoin REST provider string was not retained in the transcript.
# mempool.space exposes the response shape needed by the recorded execution.
API = "https://mempool.space/api"
SAT = 100_000_000
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "scan2026-recovered/1.0"})


def get_text(path):
    r = SESSION.get(API + path, timeout=30)
    r.raise_for_status()
    return r.text.strip()


def get_json(path):
    r = SESSION.get(API + path, timeout=60)
    r.raise_for_status()
    return r.json()


def block_hash(height):
    return get_text(f"/block-height/{height}")


def block_info(height):
    h = block_hash(height)
    b = get_json(f"/block/{h}")
    return {
        "height": b["height"],
        "hash": b["id"],
        "timestamp": b["timestamp"],
        "tx_count": b["tx_count"],
    }


def tip_height():
    return int(get_text("/blocks/tip/height"))


def first_block_at_or_after(target_ts):
    """Binary-search the first block whose timestamp is >= target_ts."""
    lo, hi = 0, tip_height()
    best = None

    while lo <= hi:
        mid = (lo + hi) // 2
        b = block_info(mid)
        ts = int(b["timestamp"])
        print(f"[binary search] height={mid}, time={ts}")

        if ts >= target_ts:
            best = b
            hi = mid - 1
        else:
            lo = mid + 1

    if best is None:
        raise RuntimeError("No block found at/after target timestamp")
    return best


def iter_block_txs(block_hash_value, tx_count):
    """
    mempool.space returns 25 transactions per /txs/{start_index} page.
    Iterate the entire block, matching the thousands-of-transactions scans
    visible in the recorded terminal output.
    """
    for start in range(0, tx_count, 25):
        page = get_json(f"/block/{block_hash_value}/txs/{start}")
        if not page:
            break
        for tx in page:
            yield tx
        time.sleep(0.02)


def output_address(vout):
    return vout.get("scriptpubkey_address") or "(no-address)"


def iso(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def scan_window(start_ts, end_ts, min_sat, max_sat):
    first = first_block_at_or_after(start_ts)

    print("\n" + "=" * 100)
    print("FIRST BLOCK")
    print("=" * 100)
    print(first)

    candidates = []
    height = first["height"]

    while True:
        b = block_info(height)
        ts = int(b["timestamp"])
        if ts > end_ts:
            break

        block_candidates = []
        for tx in iter_block_txs(b["hash"], b["tx_count"]):
            vin_count = len(tx.get("vin", []))
            vouts = tx.get("vout", [])

            for n, out in enumerate(vouts):
                value = out.get("value")
                addr = output_address(out)
                if value is None or addr == "(no-address)":
                    continue
                if min_sat <= int(value) <= max_sat:
                    block_candidates.append({
                        "height": height,
                        "block_time": ts,
                        "txid": tx["txid"],
                        "vout": n,
                        "amount_sat": int(value),
                        "address": addr,
                        "vin_count": vin_count,
                        "vout_count": len(vouts),
                    })

        print(f"\n[scan] height={height} time={iso(ts)} txs={b['tx_count']}")
        print(f"[scan] candidate outputs={len(block_candidates)}")
        candidates.extend(block_candidates)
        height += 1

    return first, candidates


def print_candidates(candidates, deposit_ts):
    print("\n" + "=" * 140)
    print("CANDIDATE BTC OUTPUTS")
    print("=" * 140)

    for i, c in enumerate(candidates, 1):
        delta = c["block_time"] - deposit_ts
        print(f"\n[CANDIDATE #{i}]")
        print(f"block height : {c['height']}")
        print(f"block time   : {iso(c['block_time'])}")
        print(f"seconds after: {delta}")
        print(f"txid         : {c['txid']}")
        print(f"vout         : {c['vout']}")
        print(f"amount sat   : {c['amount_sat']}")
        print(f"amount BTC   : {c['amount_sat'] / SAT:.8f}")
        print(f"address      : {c['address']}")
        print(f"structure    : {c['vin_count']} inputs / {c['vout_count']} outputs")
        print(
            "candidate    : "
            f"{c['txid']} | {c['amount_sat']} sat | {c['address']} | +{delta}s"
        )


ETH_DEPOSIT = datetime(2024, 8, 30, 19, 13, 59, tzinfo=timezone.utc)
BTC_START = datetime(2024, 8, 30, 19, 18, 59, tzinfo=timezone.utc)
BTC_END = datetime(2024, 8, 30, 19, 58, 59, tzinfo=timezone.utc)

# Reconstructed from the retained candidate set (roughly 8–13 BTC).
MIN_SAT = 8 * SAT
MAX_SAT = 13 * SAT


def main():
    print("=" * 100)
    print("TIME WINDOW")
    print("=" * 100)
    print("ETH deposit :", ETH_DEPOSIT.isoformat())
    print("BTC start   :", BTC_START.isoformat())
    print("BTC end     :", BTC_END.isoformat())

    _, candidates = scan_window(
        int(BTC_START.timestamp()),
        int(BTC_END.timestamp()),
        MIN_SAT,
        MAX_SAT,
    )
    print_candidates(candidates, int(ETH_DEPOSIT.timestamp()))


if __name__ == "__main__":
    main()
