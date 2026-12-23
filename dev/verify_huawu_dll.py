"""Check the x64 PE header and every nonempty translation in the staged DLL."""
import json
from pathlib import Path
import re
import struct
import sys

dll = Path(sys.argv[1]).read_bytes()
pe = struct.unpack_from("<I", dll, 60)[0]
if dll[:2] != b"MZ" or dll[pe:pe+6] != b"PE\0\0\x64\x86" or not struct.unpack_from("<H", dll, pe+22)[0] & 0x2000:
    raise ValueError("Not an x64 PE DLL")
src = Path(__file__).resolve().parents[1] / "src/huawu_dict/generated.inc"
rows = re.findall(r'\{0x[0-9A-F]{8}u, (".*")\},', src.read_text(encoding="utf-8"))
texts = {json.loads(s).encode("utf-8") for s in rows}
strings = set(dll.split(b"\x00"))
# The linker can share suffixes or put data immediately before a string.
missing = [s for s in texts - strings if s + b"\0" not in dll]
if missing or len(rows) != 4898 or b"Nightly 01481 (186a3435)" not in dll:
    raise ValueError(f"Translation validation failed: {len(rows)} entries, {len(missing)} missing: {missing[:3]}")
print(f"x64 PE DLL, {len(rows)} entries, {len(texts)} unique translations confirmed.")
