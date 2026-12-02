# Recovery manifest

| File | Status | Basis |
|---|---|---|
| `scripts/encoding/convert.py` | EXACT | Complete code block retained |
| `scripts/test_etherscan.py` | EXACT | Complete code block retained |
| `scripts/test_rpc.py` | EXACT | Complete code block retained |
| `scripts/bitcoin/solve_8_4.py` | RECONSTRUCTED | Full terminal run: timestamps, binary-search sequence, block scans, candidate output format |
| `scripts/bitcoin/solve_8_5.py` | RECONSTRUCTED | Copy-from-8_4 command + full modified terminal run |
| `scripts/bitcoin/inspect_8_4_candidates.py` | RECONSTRUCTED | Executed TXID/input/output inspection output retained |
| `scripts/bitcoin/inspect_8_5_candidates.py` | RECONSTRUCTED | Extensive executed change/external-output classification retained |
| `scripts/solana/solve_flag8.py` | RECONSTRUCTED | Full high-level execution output and decoded memo evidence retained |
| `scripts/solana/solve_flag9.py` | RECONSTRUCTED | Full per-wallet IP summary and evidence output retained |

## Reconstruction caveats

### Bitcoin REST provider
The original public REST endpoint string was not found. The reconstructed versions use `https://mempool.space/api`, which supports the transaction/block fields demonstrated in the retained output.

### Bitcoin amount filters
The exact original numeric filter constants are not preserved. They are reconstructed from the retained candidate populations:
- 8_4: approximately 8–13 BTC
- 8_5: approximately 30–50 BTC

### Solana parser implementation
The exact original memo-parser code is not preserved. The reconstructed scripts reproduce the recorded logic using Solana JSON-RPC, recursive string inspection, JSON/base64 decoding, and IPv4 extraction.

## What is genuinely established by the record

The code was actually used to perform:
- Ethereum-event → Bitcoin-time-window correlation
- binary search over Bitcoin block height by timestamp
- multi-block transaction/output scanning
- candidate transaction formatting
- input/output and change-output analysis
- Solana wallet transaction enumeration
- memo/base64 decoding
- IP extraction and per-wallet correlation
