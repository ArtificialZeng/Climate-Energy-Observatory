"""Project GCB 2026 fields from an unmodified local workbook. Use Python 3 and openpyxl."""
from pathlib import Path
from hashlib import sha256
import openpyxl
root = Path(__file__).resolve().parent
path = root / "gcb.xlsx"
if sha256(path.read_bytes()).hexdigest() != "b46051d3f255eb39f74c60f3c1a20450d36795a34865bb2dfb90949c0bf3e4a2":
    raise ValueError("Workbook changed. Treat a new release as a separate test.")
workbook = openpyxl.load_workbook(path, data_only=True, read_only=True)
sheet = workbook["Global Carbon Budget"]
rows = sheet.iter_rows(min_row=23, max_row=89, max_col=8, values_only=True)
data = "".join(" ".join(map(str, row)) + chr(10) for row in rows if row[0] >= 2005).encode()
workbook.close()
if sha256(data).hexdigest() != "085806b6bb7fbf5e35b7a2736062724768a1e2188b338a85fb5eac22ca797c50":
    raise ValueError("Transcript differs from the frozen input.")
(root / "data.txt").write_bytes(data)
