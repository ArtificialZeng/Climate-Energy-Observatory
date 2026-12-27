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
data = "".join(",".join(map(str, row)) + chr(10) for row in rows if 1959 <= row[0] <= 2025).encode()
workbook.close()
if sha256(data).hexdigest() != "f38839de20c712ae0c2825bab36308c658e4412b7f1efe0b7bba8e9e2a1017fc":
    raise ValueError("Transcript differs from the frozen input.")
(root / "input.csv").write_bytes(data)
