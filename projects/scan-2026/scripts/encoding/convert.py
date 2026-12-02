# RECOVERY STATUS: EXACT
# Original source preserved in the prior SCAN 2026 preparation conversation.

import base64
import sys
from datetime import datetime, timezone

value = sys.argv[1]

print("[Input]")
print(value)

try:
    raw = bytes.fromhex(value.removeprefix("0x"))
    print("\n[Hex → Bytes]")
    print(raw)

    print("\n[Hex → UTF-8]")
    print(raw.decode("utf-8", errors="replace"))

    print("\n[Hex → Integer]")
    print(int.from_bytes(raw, byteorder="big"))
except ValueError:
    pass

try:
    decoded = base64.b64decode(value, validate=True)
    print("\n[Base64 → Bytes]")
    print(decoded)

    print("\n[Base64 → UTF-8]")
    print(decoded.decode("utf-8", errors="replace"))
except Exception:
    pass

try:
    timestamp = int(value, 0)
    print("\n[Unix Timestamp]")
    print(datetime.fromtimestamp(timestamp, tz=timezone.utc))
except Exception:
    pass
