from pathlib import Path
import json, gzip, numpy as np, shapely as sh

d = json.load(open("build/scene.json", encoding="utf8"))
buf = gzip.decompress(Path("build/scene.gz").read_bytes())
o = 601 * 551 * 2
p = sh.Polygon(d["lakes"][0])
print("nominal lake area", p.area)
for name, count in d["chunks"]:
    if name in ("grass", "lake", "turf", "street", "hills", "sidewalk", "lawn"):
        a = np.frombuffer(buf, dtype="<i4", count=count * 3, offset=o).reshape(-1, 3, 3)
        a = (
            a[
                (a[:, :, 0].max(1) >= -8000)
                & (a[:, :, 0].min(1) <= 185000)
                & (a[:, :, 2].max(1) >= -485000)
                & (a[:, :, 2].min(1) <= -299000)
            ]
            / 1000
        )
        if len(a):
            q = sh.polygons(a[:, :, [0, 2]])
            q = q[sh.is_valid(q)]
            q = sh.union_all(q)
            print(
                name,
                len(a),
                "intersection m2",
                round(p.intersection(q).area, 3),
                "1m inset m2",
                round(p.buffer(-1).intersection(q).area, 3),
                "water level" if name == "lake" else "",
                a[:, :, 1].max() if name == "lake" else "",
            )
    o += count * 12
print(
    "trees in open water",
    sum(sh.contains_xy(p.buffer(-0.3), x, z) for x, y, z, h, *_ in d["trees"] if h > 1.25),
)
