# RECOVERY STATUS: RECONSTRUCTED FROM ACTUAL EXECUTION TRACE
#
# Confirmed original path:
#   scripts/bitcoin/inspect_8_5_candidates.py
#
# Observed behavior:
# - fetch candidate TX
# - collect input-address set and total input value
# - classify outputs paying back to an input address as CHANGE
# - classify other outputs as EXTERNAL
# - emit possible flag candidates from external outputs
#
# The first retained candidate TXID is included, along with several other TXIDs
# explicitly visible in the saved run. The full original candidate list is not
# recoverable byte-for-byte from the available transcript.


import requests

API = "https://mempool.space/api"
SAT = 100_000_000
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "scan2026-recovered/1.0"})


def get_tx(txid):
    r = SESSION.get(f"{API}/tx/{txid}", timeout=30)
    r.raise_for_status()
    return r.json()


def addr(prevout_or_vout):
    return (prevout_or_vout or {}).get("scriptpubkey_address") or "(no-address)"


def value(prevout_or_vout):
    return int((prevout_or_vout or {}).get("value") or 0)


ETH_DEPOSIT_TS = 1725842195  # 2024-09-09T00:36:35Z

TXIDS = [
    "07cb2f633af8f8bc29cc7f32b9c6fa84198fde6fdd6703836dd4d247f39b2cdc",
    "15bc7513d4da776b9feeecb363a7e1ab77be67f7b9fbb30ea7c1223c4b046e46",
    "6799492fbede839fc302c3e8a1899093d898ed57e9802768346139a22cdd3ba9",
    "2777957f4f9908e32c68d5bbb6170df92f7f1c72573b1db45c7806c733eed872",
    "9458b472c23bc87382465304332380ad89c444e36e495f63820327f445ae2e77",
    "d7544d25ace04496a1d7dfbb9c1125c6afc7e6830daabf81b462cb88968424ac",
    "07967cb7be54b7c74297ad6d8dfdf4f30f4829850ef1bcc6e0c6a3cd52a08e44",
    "09377cc0fba568f1be75b428de454b008a3eeb547f4dd66f4179f91cff5de897",
    "2777b132ad5f20bf41c143dfb1cd02e3be69f2c0c5678f52bf577f52e12725ae",
]


def main():
    for txid in TXIDS:
        tx = get_tx(txid)
        status = tx.get("status", {})
        block_height = status.get("block_height")
        block_time = status.get("block_time")
        delta = (int(block_time) - ETH_DEPOSIT_TS) if block_time else None

        input_addresses = {
            addr(vin.get("prevout"))
            for vin in tx.get("vin", [])
            if addr(vin.get("prevout")) != "(no-address)"
        }
        total_input = sum(value(vin.get("prevout")) for vin in tx.get("vin", []))

        external = []
        change = []
        for i, out in enumerate(tx.get("vout", [])):
            item = (i, addr(out), value(out))
            if item[1] in input_addresses:
                change.append(item)
            else:
                external.append(item)

        print("\n" + "=" * 110)
        print("TXID:", txid)
        print("block:", block_height, "delta:", delta)
        print("input count:", len(tx.get("vin", [])))
        print("output count:", len(tx.get("vout", [])))
        print("input addresses:", input_addresses)
        print("total input:", total_input)

        print("\nEXTERNAL OUTPUTS")
        for i, a, v in external:
            print(i, a, v, f"{v / SAT:.8f} BTC")

        print("\nCHANGE OUTPUTS")
        for i, a, v in change:
            print(i, a, v, f"{v / SAT:.8f} BTC")

        print("\nEXTERNAL-OUTPUT CANDIDATES")
        for _, a, v in external:
            if a != "(no-address)" and delta is not None:
                print(f"{txid} | {v} sat | {a} | +{delta}s")


if __name__ == "__main__":
    main()
