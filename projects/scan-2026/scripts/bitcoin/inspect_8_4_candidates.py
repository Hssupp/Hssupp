# RECOVERY STATUS: RECONSTRUCTED FROM ACTUAL EXECUTION TRACE
#
# Confirmed original path:
#   scripts/bitcoin/inspect_8_4_candidates.py
#
# The retained terminal output proves this script fetched selected candidate
# transactions and printed every input address/value and output index/address/value.
# The original complete TXID list was not preserved contiguously, so only TXIDs
# directly visible in the retained execution record are included here.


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


TXIDS = [
    "5a48761a5d65bf8f0eaf20bcb83b53d6957eb4edf3d00c49407e3306aa98253a",
    "3de7cfdd7198c78a36d22acc319fbc37649e0f5dbb7a59e7a7e81ffa6dee5078",
    "539f8adea309af71dac8e9b57df112973f7a52513ba6ffcfd4aafb1888396726",
    "a16db9ae66715ddfb3680bcffe51b85d8816d531e514b9bfe0301a1f31fcc803",
    "5f2050905e49a06ec36439d5bc5a8915c4ba881034956814ba06edee3a17b85e",
]


def main():
    for txid in TXIDS:
        tx = get_tx(txid)
        print("\n" + "=" * 100)
        print("TXID:", txid)
        print("INPUTS")
        for vin in tx.get("vin", []):
            p = vin.get("prevout")
            print(addr(p), value(p))

        print("OUTPUTS")
        for i, out in enumerate(tx.get("vout", [])):
            print(i, addr(out), value(out))


if __name__ == "__main__":
    main()
