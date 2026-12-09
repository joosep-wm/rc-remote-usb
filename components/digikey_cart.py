import csv
import tomllib
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).parent.parent
OUT = ROOT / "build" / "digikey_cart.csv"

components = tomllib.loads((ROOT / "components" / "components.toml").read_text())

rows = []
for name, component in components.items():
    if "digikey" in component:
        rows.append((component["quantity"], component["digikey"], name))

OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("w", newline="") as file:
    csv.writer(file).writerows(rows)

query = {}
for index, (quantity, part_number, name) in enumerate(rows, start=1):
    query[f"part{index}"] = part_number
    query[f"qty{index}"] = quantity
    query[f"cref{index}"] = name
print(OUT)
print("https://www.digikey.com/classic/ordering/fastadd.aspx?" + urlencode(query))
