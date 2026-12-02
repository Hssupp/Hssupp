# Portfolio Security Review

## Scope

The SCAN source archive was reviewed before files were selected. Public copies were checked for credential-like strings, local paths, challenge answer formatting, and ownership ambiguity.

## Excluded

- `.env` files, credentials, private keys, seed phrases, wallet files, and private datasets: none were included.
- `KoreaUnivAP_profile install.zip`: excluded because it contains an installer executable, not a GitHub profile repository.
- The `.source-scan/` review directory is ignored by Git and retained locally only as a source-archive extraction area.

## Sanitized

- Challenge `flag{...}` output formatting was replaced with neutral candidate labels in the public SCAN copies. Analysis logic and provenance labels remain intact.
- Recovered comments and recovery documentation were changed from `C:\CTF\SCAN2026\...` to repository-relative original paths.
- The recovered `UNRECOVERED_FILES.md` Ethereum command contained public transaction/address observations but no key. The local path references were generalized.

## Not Sensitive

Public blockchain transaction IDs, wallet addresses, public RPC/API endpoints, and environment-variable names are retained where they are part of the technical evidence. No environment-variable values are included.
