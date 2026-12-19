import json, sys, shapely as sh
from shapely.geometry import Point, LineString, Polygon
from PIL import Image, ImageDraw, ImageFont

v = "build"
d = json.load(open(v + "/scene.json", encoding="utf8"))
features = json.load(open("reference/Huafeng.geojson", encoding="utf8"))["features"]


def footprint(f):
    q = [
        [(round((x - 106.061) * 95660, 3), round((30.817 - y) * 110870, 3)) for x, y in r]
        for r in f["geometry"]["coordinates"]
    ]
    return Polygon(q[0], q[1:]).buffer(0)


pgs = [footprint(f) for f in features]
asbuilt = sh.union_all(pgs)
rs = [(LineString(q), w, n) for q, w, n in d["roads"]]

import numpy as np, gzip

h = (
    np.frombuffer(gzip.open(v + "/scene.gz").read(601 * 551 * 2), dtype="<i2").reshape(551, 601)
    / 100
)


def H(x, z):
    u, v = (x + 1000) / 4, (z + 1400) / 4
    i, j = u.astype(int).clip(0, 599), v.astype(int).clip(0, 549)
    u, v = (u - i).clip(0, 1), (v - j).clip(0, 1)
    return (
        h[j, i] * (1 - u - v)
        + h[j, i + 1] * u
        + h[j + 1, i] * v
        + np.minimum(u, v) * (h[j + 1, i + 1] + h[j, i] - h[j + 1, i] - h[j, i + 1])
    )


blocks = [Polygon(p).buffer(0) for p in d["blocks"]]
b = sh.union_all(blocks)
from shapely.ops import nearest_points

import csv
from pathlib import Path
from collections import Counter

out = Path("build")
solid = sh.union_all(blocks)
sh.prepare(solid)
stream = gzip.decompress(Path(v + "/scene.gz").read_bytes())
offset = 601 * 551 * 2
hit = []
surf = []
grade = []
bad = []
total = 0
for name, count in d["chunks"]:
    a = np.frombuffer(stream, dtype="<i4", offset=offset, count=count * 3).reshape(-1, 3, 3)
    offset += 12 * count
    if name not in (
        "road",
        "street",
        "footpath",
        "sidewalk",
        "streettop",
        "fhdeck",
        "tnsole",
        "tnpave",
        "gwalk",
    ):
        continue
    a = a / 1000.0
    total += len(a)
    pg = sh.polygons(a[:, :, [0, 2]])
    if name in ("street", "footpath", "sidewalk", "road"):
        # All three corners, the three edge midpoints, and triangle barycenter.
        xyz = np.concatenate(
            (a, (a + np.roll(a, 1, axis=1)) * 0.5, a.mean(axis=1)[:, None, :]), axis=1
        )
        diff = xyz[:, :, 1] - H(xyz[:, :, 0], xyz[:, :, 2])
        grade.append(
            [name, len(a), round(float(diff.min()), 3), int((diff.min(axis=1) < -0.002).sum())]
        )
        under = diff.min(axis=1) < -0.002
        bad.extend(pg[under].tolist())
    poly = pg[sh.area(pg) > 1.0e-7]
    surf.extend(poly.tolist())
    cand = poly[sh.intersects(solid, poly)]
    if len(cand):
        pool = sh.intersection(cand, solid)
        print("material beneath obstacles", name, round(sh.union_all(pool).area, 4))
        hit.extend(pool[sh.area(pool) > 0.000001].tolist())
assert offset == len(stream)
intrusion = sh.union_all(hit)
sh.prepare(intrusion)
low = sh.union_all(bad)
sh.prepare(low)
trees = np.array(d["trees"])
trunk = sh.points(trees[trees[:, 3] > 1.25][:, [0, 2]])
idx = sh.STRtree(trunk)
rows = []
for i, (l, w, n) in enumerate(rs):
    pad = l.buffer(w * 0.5, quad_segs=12, cap_style=2)
    body = pad.intersection(solid).area
    round_cap = l.buffer(w * 0.5, quad_segs=12).intersection(solid).area
    overlap = intrusion.intersection(pad).area if intrusion.intersects(pad) else 0.0
    if n in ("通贤桥", "飞虹桥", "鼎新大道", "朝阳门旁地下通道（推定）"):
        slope = "分层"
    else:
        seq = sh.get_coordinates(sh.segmentize(l, 0.25))
        dy = np.abs(np.diff(H(*seq.T)))
        slope = round(
            100 * np.max(dy / np.maximum(1e-5, np.linalg.norm(np.diff(seq, axis=0), axis=1))), 2
        )
    count = len(idx.query(pad, predicate="intersects"))
    gap = l.intersection(solid).length
    warning = []
    if gap > 0.02:
        warning.append("中心线")
    if body > 0.01:
        warning.append(
            "全幅贴近闸机或门柱"
            if n in ("新栋梁门人行入口", "栋梁门车行入口", "梓州路")
            else "全幅投影"
        )
    if round_cap - body > 0.01:
        warning.append("圆端延伸")
    if overlap > 0.02:
        warning.append("实体投影下有路面")
    if low.intersects(pad):
        warning.append("局部高程")
    if count:
        warning.append("树干")
    if isinstance(slope, float) and slope > 18:
        warning.append("坡度")
    rows.append(
        [
            f"R{i + 1:03d}",
            n,
            round(l.length, 1),
            w,
            round(gap, 3),
            round(body, 3),
            round(round_cap - body, 3),
            round(overlap, 3),
            slope,
            count,
            " / ".join(warning),
        ]
    )
print(
    "triangle count",
    total,
    "relative elevation",
    grade,
    "paving beneath obstacles (m2)",
    round(intrusion.area, 3),
)
print("totals", Counter(a for row in rows for a in row[-1].split(" / ") if a))
for row in rows:
    if row[-1]:
        print(*row)
with (out / (v + "-width.csv")).open("w", encoding="utf-8-sig", newline="") as fh:
    cw = csv.writer(fh)
    cw.writerow(
        [
            "编号",
            "名称",
            "长度米",
            "宽度米",
            "中心线重叠米",
            "平端全幅重叠㎡",
            "附加圆头重叠㎡",
            "碰撞体下的路面投影㎡",
            "地形最大纵坡%",
            "高于1.25米植被中心数",
            "筛查提示",
        ]
    )
    cw.writerows(rows)
for l, r in ((214, 215), (225, 226)):
    print("junction gap", l + 1, r + 1, rs[l][0].distance(rs[r][0]))
