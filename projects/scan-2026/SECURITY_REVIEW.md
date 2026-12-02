# SCAN 2026 Security Review

## Included

- Nine recovered Python files.
- Recovery manifest and unrecovered-file inventory.
- Public blockchain identifiers and public service endpoints required to understand the analysis.

## Sanitized

- Replaced generated `flag{...}` strings and `FLAG` headings with neutral candidate output.
- Replaced local `C:\CTF\SCAN2026\...` references with repository-relative original paths.
- Removed the recovered example command's concrete transaction output from `UNRECOVERED_FILES.md`; it was not needed to explain why source files remain unrecovered.

## Excluded

- Challenge answers and unnecessary decoded answer strings.
- `.env` files and credential values.
- Unrecovered Ethereum solver implementations; there was not enough evidence to reconstruct them without invention.

Public wallet addresses and transaction IDs remain where they are analysis inputs or reproducibility evidence. They are public-chain identifiers, not private keys or wallet seeds.
