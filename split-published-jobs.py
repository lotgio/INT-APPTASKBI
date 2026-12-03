import json
from pathlib import Path

directory = Path("dist")
source = directory / "jobs.json"
with source.open(encoding="utf-8") as handle:
    records = json.load(handle)
if not isinstance(records, list):
    raise ValueError("jobs.json must contain an array")

# Leave headroom below GitHub's 100 MiB per-file limit.
max_bytes = 40 * 1024 * 1024
parts = []
chunk = []
size = 2

def write_part():
    global chunk, size
    name = f"jobs-part-{len(parts):04d}.json"
    with (directory / name).open("w", encoding="utf-8") as handle:
        handle.write("[" + ",".join(chunk) + "]")
    parts.append(name)
    chunk = []
    size = 2

for record in records:
    item = json.dumps(record, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    item_size = len(item.encode("utf-8"))
    if item_size + 2 > max_bytes:
        raise ValueError("Single record exceeds part size")
    if chunk and size + 1 + item_size > max_bytes:
        write_part()
    size += item_size + (1 if chunk else 0)
    chunk.append(item)
if chunk or not parts:
    write_part()

with source.open("w", encoding="utf-8") as handle:
    json.dump({"format": "jobs-parts-v1", "parts": parts, "count": len(records)}, handle, separators=(",", ":"))
print(f"Published {len(records)} records in {len(parts)} parts")
