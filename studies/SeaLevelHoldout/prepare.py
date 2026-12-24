"""Rebuild the frozen input from the original two Colorado data files."""
from pathlib import Path
from hashlib import sha256
import sys

sources = (
    ("OLD", "sl_ns_global.txt", 2018, "2130a55e7a782d9e7c25e6ed9c2d0efd5ef0b90956a3a8f09f10eeafafba72f0"),
    ("NEW", "gmsl_2026rel3_seasons_rmvd.txt", 2026, "921e804347285d8a53c7d6a7da0f9834925fcff585f8cceb3501c50de3de07ef"),
)
lines = ["BEGIN SL01"]
for key, filename, cutoff, digest in sources:
    data = Path(filename).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise SystemExit(f"Archive revision mismatch in {filename}")
    lines.append(key)
    for line in data.decode().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        t, level = line.split()
        if 1993 <= float(t) < cutoff:
            lines.append(f"{t} {level}")
lines.append("END SL01")
block = ("\n".join(lines) + "\n").encode()
if sha256(block).hexdigest() != "e719193fe6e515d8e32324326dc9c0856bd49b1252df9d1729143600f12664fc":
    raise SystemExit("Input does not match the frozen extract")
sys.stdout.buffer.write(block)
