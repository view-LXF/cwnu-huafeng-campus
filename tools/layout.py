from pathlib import Path
import numpy as np, shapely as sh, json, gzip, re, math, random, sys
from shapely.geometry import Point, Polygon, LineString

r = Path("build")
d = json.loads((r / "scene.json").read_text("utf8"))
buf = gzip.decompress((r / "scene.gz").read_bytes())
grid = np.frombuffer(buf, dtype="<i2", count=601 * 551).reshape(551, 601) * 0.01


def H(x, z):
    u, v = (x + 1000) / 4, (z + 1400) / 4
    i = int(u)
    j = int(v)
    u -= i
    v -= j
    return float(
        grid[j, i] * (1 - u - v)
        + grid[j, i + 1] * u
        + grid[j + 1, i] * v
        + min(u, v) * (grid[j, i] + grid[j + 1, i + 1] - grid[j, i + 1] - grid[j + 1, i])
    )


off = 601 * 551 * 2
group = []
for name, count in d["chunks"]:
    if name in ["street", "sidewalk", "footpath", "gwalk", "road", "pave"]:
        q = np.frombuffer(buf, dtype="<i4", offset=off, count=count * 3).reshape(-1, 3, 3) / 1000
        group.append(q)
    off += count * 12
xyz = np.vstack(group)
polys = sh.polygons(xyz[:, :, [0, 2]])
surface = sh.STRtree(polys)


def elevation(p):
    ids = surface.query(p, predicate="intersects")
    if not len(ids):
        return None
    f = xyz[ids]
    return max(
        [H(p.x, p.y) + 0.10]
        + [
            float(a[1] - (n[0] * (p.x - a[0]) + n[2] * (p.y - a[2])) / n[1])
            for a, b, c in f
            if abs((n := np.cross(b - a, c - a))[1]) > 0.000001
        ]
    )


obstacles = [Polygon(q).buffer(0.035) for q in d["blocks"] + d["lakes"]]
obstacles.extend(
    [Point(x, z).buffer(0.24 if ht > 3 else 0.27) for x, y, z, ht, *_ in d["trees"] if ht > 1.15]
)
obstacles.extend(Point(x, z).buffer(0.21) for x, y, z, *_ in d["lamps"])
for q in d["bridges"]:
    pass
obstacles.extend(LineString(row).buffer(0.26) for row in d.get("rail11", []))
lines = [(LineString(q), w) for q, w, n in d["roads"]]
for i in (235, 236):
    l, w = lines[i - 1]
    obstacles.append(l.buffer(0.64))
for p in [
    (353.2, 116.8),
    (513.7, 233.3),
    (575, 316.2),
    (549.35, 281.26),
    (-24, -26),
    (536, 263),
    (515.862, 230.397),
    (513.014, 232.342),
    (344, -1),
    (-95, 3),
    (-46, -21),
    (535.2, 159.45),
    (506.08, 221.12),
    (389.505, 338.056),
    (392.944, 339.122),
    (451, 211),
    (451, 232),
    (455, 266),
    (-351, 73.3),
    (463, 221),
    (505, 302),
    (450, 211),
    (533, 141),
    (506, 302),
]:
    obstacles.append(Point(*p).buffer(1.58))
fixed = sh.STRtree(obstacles)


def free(poly):
    return not len(fixed.query(poly, predicate="intersects"))


def zone(l, start, end, lat):
    a = l.interpolate(start)
    b = l.interpolate(end)
    ang = math.atan2(b.y - a.y, b.x - a.x)
    x = (a.x + b.x) / 2 - math.sin(ang) * lat
    z = (a.y + b.y) / 2 + math.cos(ang) * lat
    return x, z, ang


def uv(x, z, t, u, v):
    return (x + u * math.cos(t) - v * math.sin(t), z + u * math.sin(t) + v * math.cos(t))


def box(x, z, t, a, b):
    return Polygon([uv(x, z, t, u, v) for u, v in [(a, b), (-a, b), (-a, -b), (a, -b)]])


cars = []
bikes = []
paths = []
extras = []
taken = []
tracks = []
rng = random.Random(511)


def keep(o):
    return free(o) and all(not x.intersects(o) for x in taken)


def park(i, lo, hi, lat, typ, limit):
    l, w = lines[i - 1]
    ct = 0
    for st in np.arange(lo, min(l.length, hi), 0.87 if typ else 1.06):
        x, z, t = zone(l, st - 0.4, st + 0.4, lat)
        if typ:
            t += 1.13 + rng.uniform(-0.107, 0.107)
        a, b = (0.96, 0.355) if typ else (2.34, 1.05)
        o = box(x, z, t, a, b)
        if not keep(o):
            continue
        if typ and any(
            line.distance(o) < width * 0.5 - 0.15
            for line, width in lines
            if width >= 4.6 and line.distance(l) < 10
        ):
            continue
        if any(
            line.distance(o) < (0.8 if typ else 1.8)
            for line, width in lines
            if line.distance(l) < 9
        ):
            continue
        samples = [
            elevation(Point(*uv(x, z, t, u, v)))
            for u in (-a * 0.65, 0, a * 0.65)
            for v in (-b * 0.68, b * 0.68)
        ]
        if None in samples or max(samples) - min(samples) > (0.094 if typ else 0.164):
            continue
        y = np.mean(samples)
        pitch = (np.mean(samples[4:]) - np.mean(samples[:2])) / (1.3 * a)
        if not typ and abs(pitch) > 0.028:
            continue
        if rng.random() < 0.19:
            continue
        (bikes if typ else cars).append(
            [
                round(q, 4)
                for q in [
                    x,
                    y,
                    z,
                    t + (math.pi if not typ and lat < 0 else 0),
                    pitch * (-1 if not typ and lat < 0 else 1),
                    rng.random(),
                ]
            ]
        )
        item = (bikes if typ else cars)[-1]
        xl, yl, zl, t1, slope, k = item
        scale = (0.92 + 0.075 * k) if typ else (0.91 + k * 0.082)
        samples = []
        for side in (0,) if typ else [-1, 1]:
            for axle in [-0.535, 0.535] if typ else [-1.413, 1.397]:
                px, pz = uv(xl, zl, t1, scale * axle, scale * 0.918 * side)
                yy = elevation(Point(px, pz))
                if yy is None:
                    yy = H(px, pz) + 0.118
                samples.append(round((yy - yl) / scale - slope * axle, 5))
        if max(map(abs, samples)) > 0.073:
            (bikes if typ else cars).pop()
            continue
        item.append(samples)
        taken.append(o)
        ct += 1
        if ct >= limit:
            break
    print("parking", i, lat, typ, ct)


for side in (1, -1):
    for lo, hi in [(16, 95), (101, 188), (215, 285), (337, 396), (414, 495)]:
        park(5, lo, hi, side * 3.92, 0, 4 if lo < 200 else 2)
park(6, 12, 160, 3.91, 0, 4)
park(9, 34, 203, -3.98, 0, 5)
for i, lo, hi, distance, limit in [
    (237, 7, 59, -2.3, 8),
    (249, 6, 41, 4.05, 6),
    (49, 164, 242, 3.41, 7),
    (5, 24, 115, 6.33, 10),
    (5, 0, 100, -6.34, 8),
    (51, 76, 212, 3.22, 7),
    (5, 262, 330, -6, 7),
    (30, 40, 237, -4.79, 6),
    (220, 4, 18, -3.3, 5),
    (250, 9, 45, -3.35, 6),
    (47, 14, 64, -3.12, 6),
]:
    park(i, lo, hi, distance, 1, limit)
old = rng.getstate()
for i, X, Z, length, doors in [(0, -463.5, 78.3, 112, [14, 56, 98]), (1, -331.0, 89.6, 65, [32.5])]:
    for s in np.arange(1.4, length - 1.15, 2.275):
        if any(abs(s - u) < 4.3 for u in doors) or rng.random() < 0.36:
            continue
        x, z = uv(X, Z, 0.079, s, -7.98 + rng.uniform(-0.10, 0.10))
        t = 0.079 + rng.uniform(-0.45, 0.35) + rng.choice((0, math.pi))
        o = box(x, z, t, 0.96, 0.355)
        if not keep(o) or lines[29][0].distance(o) < 4.18:
            continue
        k = rng.random()
        scale = 0.92 + 0.075 * k

        def hy(u):
            px, pz = uv(x, z, t, u * scale, 0)
            return H(px, pz) + 0.12

        m = (hy(0.535) - hy(-0.535)) / (1.07 * scale)
        if abs(m) > 0.066:
            continue
        bikes.append(
            [round(q, 4) for q in (x, (hy(0.535) + hy(-0.535)) * 0.5, z, t, m, k)] + [[0, 0]]
        )
        taken.append(o)
rng.setstate(old)


def peds(i, lat, n, start, end, minlen=7):
    l, w = lines[i - 1]
    cur = []
    options = []

    def close():
        if len(cur) >= minlen + 1:
            options.append(cur[:])
        cur.clear()

    for u in np.arange(start, min(end, l.length), 1):
        x, z, t = zone(l, u, u + 0.18, lat)
        y = elevation(Point(x, z))
        a = Point(x, z).buffer(0.52)
        if (
            y is None
            or not keep(a)
            or (
                cur
                and (
                    abs(y - cur[-1][1]) > 0.156 or math.hypot(x - cur[-1][0], z - cur[-1][2]) > 1.56
                )
            )
        ):
            close()
            continue
        if cur:
            line = LineString([(cur[-1][0], cur[-1][2]), (x, z)]).buffer(0.47)
            if not keep(line):
                close()
                continue
        cur.append([round(x, 3), round(y, 3), round(z, 3)])
        if len(cur) >= 25:
            close()
    close()
    for pts in sorted(options, key=len, reverse=True)[:n]:
        line = LineString([(p[0], p[2]) for p in pts])
        area = line.buffer(0.46)
        if any(g.intersects(area) for g in tracks):
            continue
        tracks.append(area)
        paths.append([i, pts, round(rng.random(), 4)])


for line in [
    (237, -0.49, 3, 0, 69),
    (237, 0.62, 3, 0, 69),
    (249, 2.2, 2, 1, 48),
    (249, -2.25, 2, 1, 48),
    (250, 1.75, 2, 2, 47),
    (251, -1.63, 2, 2, 36),
    (49, -1.72, 5, 132, 316),
    (47, 1.43, 3, 4, 95),
    (220, 0.74, 2, 0, 31),
    (220, -0.74, 1, 1, 29),
    (5, -5.91, 12, 0, 515),
    (5, 5.87, 12, 0, 515),
    (5, 2.27, 8, 0, 505),
    (6, 5.8, 4, 0, 159),
    (9, -5.87, 5, 5, 185),
    (30, 3.1, 4, 120, 460),
    (229, 1.23, 3, 0, 118),
    (233, -1.4, 3, 0, 110),
    (234, 0.15, 3, 0, 146),
    (51, 1.59, 5, 70, 270),
    (84, -1.68, 3, 0, 130),
    (86, 1.6, 2, 0, 90),
]:
    peds(*line)


def _parkBC12():
    before = len(cars)
    for j, side in [
        (1, 1),
        (6, -1),
        (5, 1),
        (2, -1),
        (8, -1),
        (4, -1),
        (0, -1),
        (8, 1),
        (3, 1),
        (6, 1),
        (0, 1),
        (5, -1),
        (1, -1),
    ]:
        u = -6.675 + 2.75 * j
        x, z = uv(321.55, 17.18, 2.457, u, side * (6.64 + 0.056 * math.sin(j * 3.12)))
        t = (
            2.457
            + side * math.pi / 2
            + (math.pi if (j * side) % 3 else 0)
            + 0.015 * math.sin(j + side)
        )
        k = (0.22831 + abs(math.sin(14.41 * j + side))) % 1
        scale = 0.91 + k * 0.082
        o = box(x, z, t, 2.34, 1.05)
        if not keep(o) or any(o.intersects(g) for g in tracks):
            continue
        pts = [
            uv(x, z, t, scale * a, scale * 0.918 * sg) for sg in [-1, 1] for a in [-1.413, 1.397]
        ]
        yy = [elevation(Point(p)) for p in pts]
        if None in yy or max(yy) - min(yy) > 0.162:
            continue
        y = sum(yy) / 4
        m = (yy[1] + yy[3] - yy[0] - yy[2]) / (2 * 2.81 * scale)
        dy = [round((v - y) / scale - m * a, 5) for v, a in zip(yy, [-1.413, 1.397] * 2)]
        if max(map(abs, dy)) > 0.070 or abs(m) > 0.028:
            continue
        cars.append([round(v, 4) for v in (x, y, z, t, m, k)] + [dy])
        taken.append(o)
        if len(cars) - before >= 10:
            break
    print("TJB B/C parked vehicles", len(cars) - before)


_parkBC12()

print("cars bikes peds", len(cars), len(bikes), len(paths))
print("path by id", sorted({x[0] for x in paths}))
assert all(free(o) for o in taken)
(r / "layout.json").write_text(
    json.dumps([cars, bikes, paths], separators=(",", ":")), encoding="utf8"
)
with (r / "街道布置.csv").open("w", encoding="utf-8-sig", newline="") as fp:
    import csv

    w = csv.writer(fp)
    w.writerow(
        [
            "类型（情景示意）",
            "序号",
            "坐标X",
            "地面高程",
            "坐标Z",
            "路段或角度",
            "与建筑及树干平面投影检查",
        ]
    )
    for name, rows in [("停放车辆", cars), ("非机动车", bikes), ("步行", paths)]:
        for j, row in enumerate(rows):
            w.writerow(
                [
                    name,
                    j + 1,
                    *((row[1][0] + [f"R{row[0]:03d}"]) if name == "步行" else row[:4]),
                    "通过",
                ]
            )
