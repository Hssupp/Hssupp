# SCAN 2026 — Blockchain Transaction Investigation

## Context

This project preserves code from a SCAN 2026 blockchain CTF investigation. The recovered evidence shows programmatic analysis across Bitcoin and Solana, with an Ethereum event used to derive Bitcoin investigation windows.

Every Python file is labeled at the top:

- **EXACT**: complete source was retained and copied with a provenance header.
- **RECONSTRUCTED**: execution traces established the workflow, inputs, outputs, and algorithm, but the original full file was not retained. These files are not claimed as byte-for-byte originals.

See [RECOVERY_MANIFEST.md](RECOVERY_MANIFEST.md) for file-level provenance and [UNRECOVERED_FILES.md](UNRECOVERED_FILES.md) for known gaps.

## What I Investigated

- Correlated an Ethereum event timestamp with a bounded Bitcoin time window.
- Located the first Bitcoin block at or after a target time using binary search over block heights.
- Iterated block transaction pages and outputs, retaining candidates by satoshi-denominated value ranges.
- Inspected input and output structures and used input-address reuse as a practical change-output heuristic.
- Enumerated Solana wallet signatures and transactions, inspected memo-like strings, decoded JSON/Base64 fields, extracted IPv4 indicators, and compared results across wallets.

## Technical Approach

```mermaid
flowchart LR
    A[Ethereum event time] --> B[Bitcoin time window]
    B --> C[Binary-search block height]
    C --> D[Scan block transactions and vouts]
    D --> E[Generate candidates]
    E --> F[Inspect inputs and outputs]
    F --> G[Separate external and possible change outputs]
```

The block lookup in [`first_block_at_or_after()`](scripts/bitcoin/solve_8_4.py) avoids scanning from genesis or guessing heights. [`iter_block_txs()`](scripts/bitcoin/solve_8_4.py) handles the provider's paginated block transactions, while candidate values remain integer satoshis until display.

The Solana workflow is separate:

```mermaid
flowchart LR
    A[Wallet] --> B[Enumerate signatures]
    B --> C[Fetch transactions]
    C --> D[Inspect memo-like fields]
    D --> E[JSON / Base64 decoding]
    E --> F[Indicator extraction]
    F --> G[Cross-wallet comparison]
```

## Code Structure

| Area | Evidence | What it demonstrates |
|---|---|---|
| Bitcoin discovery | [`solve_8_4.py`](scripts/bitcoin/solve_8_4.py), [`solve_8_5.py`](scripts/bitcoin/solve_8_5.py) | Time-window derivation, block-height binary search, paginated transaction/vout scanning, satoshi-level filters |
| Bitcoin inspection | [`inspect_8_4_candidates.py`](scripts/bitcoin/inspect_8_4_candidates.py), [`inspect_8_5_candidates.py`](scripts/bitcoin/inspect_8_5_candidates.py) | Prevout inspection and external/change-output reasoning |
| Solana analysis | [`solve_flag8.py`](scripts/solana/solve_flag8.py), [`solve_flag9.py`](scripts/solana/solve_flag9.py) | RPC traversal, memo parsing, JSON/Base64 decoding, IPv4 extraction, per-wallet correlation |
| Encoding utility | [`convert.py`](scripts/encoding/convert.py) | Exact retained utility for hex, Base64, integer, and timestamp inspection |
| Connectivity checks | [`test_rpc.py`](scripts/test_rpc.py), [`test_etherscan.py`](scripts/test_etherscan.py) | Exact retained environment-based RPC/API checks without embedded credentials |

## Interesting Engineering and Investigation Points

- The Bitcoin scanners separate timestamp-to-height discovery from candidate inspection, allowing broad filtering before deeper transaction analysis.
- Amounts are compared as integer satoshis, avoiding floating-point comparisons during candidate generation.
- The change-output classification is an investigation heuristic, not a universal proof of wallet ownership; it labels outputs returning to known input addresses as possible change.
- The Solana parsers walk nested response strings and use both structured JSON parsing and a regex fallback to recover encoded fields.
- Reconstructed files retain explicit caveats where the original endpoint, threshold, parser boilerplate, or complete candidate list was unavailable.

## Public-Safety Changes

Challenge answer formatting was replaced with neutral `Candidate` output labels, and local absolute paths were generalized. No analysis algorithm or EXACT/RECONSTRUCTED status was changed. Details are in [SECURITY_REVIEW.md](SECURITY_REVIEW.md).
