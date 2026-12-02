# Known but not safely reconstructable

The following filenames are present in the retained SCAN 2026 project context:

- `scripts/ethereum/solve_3_1_flag2.py`
- `scripts/ethereum/solve_3_3_flag3.py`
- `scripts/ethereum/solve_3_4_flag4.py`
- `scripts/ethereum/solve_flag5.py`
- `scripts/ethereum/solve_flag6.py` (less certain)

Supporting files also included:
- `data/flag5/arbitrum.csv`
- `data/flag5/bsc.csv`

The retained records say the Ethereum work involved programmatic blockchain/drainer analysis and RPC/explorer use, but the complete code or sufficiently detailed terminal traces for these specific solver files were not found in the accessible conversation/library evidence.

They are therefore **not fabricated in this archive**.

One directly retained Ethereum command used Web3 with an RPC URL loaded from
an environment variable to retrieve a public transaction and inspect its
recipient and value. The concrete transaction and result are omitted here
because they are not necessary to document the unrecovered source files.
