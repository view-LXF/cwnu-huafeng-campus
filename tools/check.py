"""Check the model, audit mesh access, and optionally compare a release byte for byte."""

from pathlib import Path
import gzip
import hashlib
import json
import subprocess
import sys
import os

root = Path(__file__).resolve().parents[1]
os.chdir(root)
build = Path("build")
data = json.loads((build / "scene.json").read_text("utf8"))
layout = json.loads(Path("data/layout.json").read_text("utf8"))
rows = json.loads(Path("data/buildings.json").read_text("utf8"))
counts = data["counts"]
assert len(rows) == counts["footprints"]
assert len(set(row[4] for row in rows)) == len(rows), "Duplicate building IDs"
assert len(data["roads"]) == counts["roadSegments"]
assert len(data["trees"]) == counts["trees"]
assert all(n % 3 == 0 and material in data["palette"] for material, n in data["chunks"])
vertices = sum(n for _, n in data["chunks"])
with gzip.open(build / "scene.gz", "rb") as source:
    assert len(source.read()) == 551 * 601 * 2 + vertices * 12
print(
    counts, "triangles", vertices // 3, "cars / bikes / paths", list(map(len, layout)), flush=True
)
for check in ("mesh", "rail", "lake"):
    subprocess.run([sys.executable, f"tools/{check}.py"], check=True)
if "--release" in sys.argv:

    def digest(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    for generated, reference in [
        ("index.html", "index.html"),
        ("scene.gz", "reference/scene.gz"),
        ("scene.json", "reference/scene.json"),
    ]:
        sha = digest(build / generated)
        assert sha == digest(Path(reference)), f"{generated} differs from XIII"
        print("MATCH", generated, sha, flush=True)
