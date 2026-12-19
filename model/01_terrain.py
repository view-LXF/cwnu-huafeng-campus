# coding: utf-8
from pathlib import Path
from collections import Counter
from lxml import etree as et
from shapely.geometry import Polygon, LineString
import numpy as np

root = et.parse("data/osm.xml")


def tags(n):
    return {t.get("k"): t.get("v") for t in n.findall("tag")}


nodes = {
    n.get("id"): ((float(n.get("lon")) - 106.061) * 95660, (30.817 - float(n.get("lat"))) * 110870)
    for n in root.findall("node")
}
ways = {
    n.get("id"): ([nodes[i.get("ref")] for i in n.findall("nd")], tags(n))
    for n in root.findall("way")
}
import shapely as sh, math, random, json, struct, gzip, base64
from math import cos, sin, atan2, hypot, pi, sqrt
from PIL import Image, ImageFont, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
from collections import defaultdict

SPEC = dict(
    unit="m",
    origin=[106.061, 30.817],
    north="-Z",
    lens=36,
    aspect=2.15,
    floors=[3.15, 3.85],
    bay=3.6,
    hero=[58, 25, 39],
    targets=["WebGL", "Cycles"],
)
random.seed(1946)
R = random.random


def oid(i):
    return ways[str(i)][0]


camp = sh.union_all([Polygon(oid(i)) for i in [551179381, 551179384]])
data = {
    "spec": SPEC,
    "bounds": [oid(i) for i in [551179381, 551179384]],
    "blocks": [],
    "roads": [],
    "trees": [],
    "lakes": [],
    "names": [],
    "lamps": [],
    "counts": {},
}


def clean(p):
    return [[round(x, 2), round(z, 2)] for x, z in p]


buildings = {}
for i, (p, t) in ways.items():
    if "building" in t and Polygon(p).intersects(camp):
        buildings[i] = (Polygon(p).buffer(0), t)
for n in root.findall("relation"):
    t = tags(n)
    if "building" in t:
        p = [oid(i.get("ref")) for i in n.findall("member") if i.get("role") == "outer"][0]
        holes = [oid(i.get("ref")) for i in n.findall("member") if i.get("role") == "inner"]
        buildings[n.get("id")] = (Polygon(p, holes).buffer(0), t)
from shapely.affinity import translate as _shift

_tower, _tag = buildings["1350866719"]
buildings["1350866719"] = (_shift(_tower, 134 - _tower.centroid.x, -99 - _tower.centroid.y), _tag)
lakes = [Polygon(oid(k)) for k in [228941827, 1349751073]]
data["lakes"] = [clean(p.exterior.coords) for p in lakes]
# height grid on 4 m centers, using surface model as low frequency relief
dem = np.array(Image.open("data/dem.tif"))


def raw(x, z):
    return (
        map_coordinates(
            dem, [(0.183 + z / 110870) * 3600, (0.061 + x / 95660) * 3600], order=1, mode="nearest"
        )
        - 270
    )


zz, xx = np.mgrid[-1400:804:4, -1000:1404:4]
base = gaussian_filter(raw(xx, zz), 7)


def mound(x, z, w, d):
    return np.exp(-(((xx - x) / w) ** 2) - ((zz - z) / d) ** 2)


h = (
    9.0
    + 5 * np.clip((400 - xx) / 500, 0, 1)
    + 32 * mound(128, -102, 96, 80)
    + 22 * mound(-135, -413, 148, 150)
    + 16 * mound(140, -660, 104, 100)
    + 16 * mound(-45, 254, 210, 205)
)
mix = np.clip(sh.distance(sh.points(xx, zz), camp) / 145, 0, 1)
h = h * (1 - mix) + base * mix


def flat(x, z, w, d, y, blur=20):
    global h
    t = np.clip(
        1 - np.hypot(np.maximum(0, abs(xx - x) - w), np.maximum(0, abs(zz - z) - d)) / blur, 0, 1
    )
    h = h * (1 - t) + t * y


flat(455, -825, 258, 138, 9, 65)
flat(382, -635, 76, 67, 14.4, 40)
flat(229, -525, 70, 55, 12.5, 48)
flat(124, -400, 79, 99, 12, 18)
flat(320, -690, 82, 76, 12, 22)
flat(-197, -38, 141, 117, 14, 54)
flat(442, 115, 128, 116, 9, 25)
flat(80, 132, 117, 64, 15, 30)
axis = -0.129


def uv(x, z, a, u, v):
    return x + cos(a) * u - sin(a) * v, z + sin(a) * u + cos(a) * v


def xishan_footprints():
    def outline(x, z, w, d):
        return [
            uv(x, z, 0.386, u * w / 2, v * d / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]

    q = Polygon(outline(114, 179, 79, 109), [outline(114, 179, 28, 59)])
    g = Polygon(outline(137.2, 121.8, 42, 14))
    data["adjustedPhase"] = {}
    for key, poly in [("19323339", q), ("1412385697", g)]:
        buildings[key] = (poly, buildings[key][1])
        data["adjustedPhase"][key] = [clean(r.coords) for r in [poly.exterior, *poly.interiors]]


xishan_footprints()


def _tian12_front():
    key = "1350180902"
    pts = list(ways[key][0])
    pts[:10] = [
        (259.2, -37.62),
        (262.24, -33.74),
        (269.59, -39.51),
        (283.06, -22.42),
        (257.45, -2.68),
        (258.29, -1.49),
        (255.68, 0.6),
        (249.4, 5.6),
        (248.02, 6.71),
        (245.69, 3.73),
    ]
    pts[-1] = pts[0]
    # The former OSM corner at 240.6,-11.5 created a deep slot along the outward stair risalit.
    pts[35] = (240.75, -23.18)
    for k, q in [(key, pts), ("1350180905", [pts[7], *ways["1350180905"][0][1:3], pts[6], pts[7]])]:
        pg = Polygon(q)
        assert pg.is_valid, (k, pg)
        ways[k] = (q, ways[k][1])
        buildings[k] = (pg, buildings[k][1])
        data.setdefault("adjustedPhase", {})[k] = [clean(pg.exterior.coords)]


_tian12_front()

# The original way surrounds the site. This two-storey proxy assumes
# comparable floor plates. Its precise aspect and setback remain unmeasured.
meal_angle = pi / 2 + 0.307


def meal_T(u, v):
    return uv(-394.6, 4.5, meal_angle, u, v)


def meal_F(u, v):
    return uv(534.63902539, 211.45115753, 2.5770443325, u, v)


def lyFront12(u, v):
    return uv(489.46, 199.73, 0.945303649878, u, -v)


def lyNW12(u, v):
    return uv(519.9408, 205.41994, -0.8681, u, v)


def meal_footprint(k, pg):
    buildings[k] = (pg, buildings[k][1])
    data.setdefault("adjustedPhase", {})[k] = [clean(pg.exterior.coords)]


meal_footprint(
    "1412377390",
    Polygon(
        [meal_T(u, v) for u, v in [(-34, -22.055), (34, -22.055), (34, 22.055), (-34, 22.055)]]
    ),
)

# Three hipped wings joined across their rear court and one detached block.
_ct9ang = 0.079


def ct9xy(i, u, v):
    return uv(*[(-463.5, 78.3), (-331.0, 89.6)][i], _ct9ang, u, v)


meal_footprint(
    "1412364015",
    Polygon(
        [
            ct9xy(0, u, v)
            for u, v in [
                (0, 0),
                (28, 0),
                (28, 38),
                (42, 38),
                (42, 0),
                (70, 0),
                (70, 38),
                (84, 38),
                (84, 0),
                (112, 0),
                (112, 46),
                (84, 46),
                (84, 42),
                (70, 42),
                (70, 46),
                (42, 46),
                (42, 42),
                (28, 42),
                (28, 46),
                (0, 46),
            ]
        ]
    ),
)
meal_footprint(
    "1412364014", Polygon([ct9xy(1, u, v) for u, v in [(0, 0), (65, 0), (65, 25), (0, 25)]])
)

# The small rectangular protrusion on the NW edge lies in the stair bay.
# Keep it as a separate collision volume, not a four-storey extruded box.
_mealpts = [p for p in oid(551178470) if not (522 < p[0] < 537 and 187 < p[1] < 201)]
meal_footprint("551178470", Polygon(_mealpts))


def axispt(u, v):
    return uv(384.5, -627.6, axis, u, v)


U = (xx - 384.5) * cos(axis) + (zz + 627.6) * sin(axis)
V = -(xx - 384.5) * sin(axis) + (zz + 627.6) * cos(axis)
mix = np.clip(
    1
    - np.hypot(np.maximum(0, abs(U) - np.where(V < 42, 62, 19)), np.maximum(0, abs(V - 120) - 157))
    / 24,
    0,
    1,
)
h = h * (1 - mix) + mix * (
    9 + np.clip((233 - V) / 169, 0, 1) * 3 + np.clip((28 - V) / 10, 0, 1) * 2.4
)
h = gaussian_filter(h, 1.05)


def H(x, z):
    i = min(599, max(0, int((x + 1000) / 4)))
    j = min(549, max(0, int((z + 1400) / 4)))
    u = min(1, max(0, (x + 1000) / 4 - i))
    v = min(1, max(0, (z + 1400) / 4 - j))
    return float(
        h[j, i] * (1 - u - v)
        + h[j, i + 1] * u
        + h[j + 1, i] * v
        + min(u, v) * (h[j + 1, i + 1] + h[j, i] - h[j, i + 1] - h[j + 1, i])
    )


# flatten lake margins and running surfaces
for p, y in zip(lakes, [11.55, 11.65]):
    dist = sh.distance(sh.points(xx, zz), p)
    mix = np.clip(1 - np.maximum(0, dist - 3) / 12, 0, 1)
    h = h * (1 - mix) + mix * (y + 0.25)
for p, t in buildings.values():
    x, z = p.centroid.coords[0]
    if abs(x - 384) < 65 and abs(z + 637) < 42:
        continue
    if t.get("name") == "钟鼓楼":
        continue
    a, b, c, d = p.bounds
    j = slice(max(0, int((b + 1376) / 4)), int((d + 1424) / 4))
    i = slice(max(0, int((a + 976) / 4)), int((c + 1024) / 4))
    dist = sh.distance(sh.points(xx[j, i], zz[j, i]), p)
    mix = np.clip((17 - dist) / 14, 0, 1)
    h[j, i] = h[j, i] * (1 - mix) + mix * H(x, z)
h = np.where(
    (abs(U) < 26) & (V > 14) & (V < 46), np.minimum(h, 11.87 + np.clip((25 - V) * 0.20, 0, 2.4)), h
)
# Neighbouring river. Map supplies its centreline, width is approximate.
river = LineString(oid(768789254)).intersection(sh.box(-970, -1310, 1320, 720))
river = max(sh.get_parts(river), key=lambda g: g.length)
riparian = river.buffer(28, quad_segs=4)
waterdist = sh.distance(sh.points(xx, zz), river)
h = h * (1 - np.clip((43 - waterdist) / 17, 0, 1)) + np.clip((43 - waterdist) / 17, 0, 1) * 2.3

_yingxi = lakes[0]
_yx_walk = LineString(oid(1412377407))
_yx_square = Polygon(oid(1412377405)).buffer(0)


def _yx_grade():
    # Dry soil above the water level and a submerged shallow shelf.
    ij = np.s_[214:289, 237:321]
    X, Z = xx[ij], zz[ij]
    d = sh.distance(sh.points(X, Z), _yingxi)
    g = sh.distance(sh.points(X, Z), _yx_square)
    wave = 0.055 * np.sin(X * 0.14 + Z * 0.054) + 0.04 * np.cos(Z * 0.236)
    blend = np.clip((16 - d) / 8, 0, 1)
    shelf = 11.755 + 0.474 * np.clip(d / 4.5, 0, 1) + wave
    curve = np.clip((7 - g) / 5, 0, 1)
    h[ij] = h[ij] * (1 - blend) + shelf * blend
    h[ij] = h[ij] * (1 - curve) + 12.21 * curve


_yx_grade()


# Estimated grading through the procedural hills. Keep the existing alignments.
def approach(points, inner, outer):
    x0, z0 = np.min(points, axis=0)[:2] - outer
    x1, z1 = np.max(points, axis=0)[:2] + outer
    mask = (xx > x0) & (xx < x1) & (zz > z0) & (zz < z1)
    X = xx[mask]
    Z = zz[mask]
    dist = np.full_like(X, 999, dtype=float)
    grade = h[mask].copy()
    for (a, b, start), (c, d, end) in zip(points, points[1:]):
        t = np.clip(((X - a) * (c - a) + (Z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1)
        ds = np.hypot(X - a - t * (c - a), Z - b - t * (d - b))
        grade = np.where(ds < dist, start + t * (end - start), grade)
        dist = np.minimum(dist, ds)
    t = np.clip((outer - dist) / (outer - inner), 0, 1)
    t = t * t * (3 - 2 * t)
    h[mask] += t * (grade - h[mask])


approach(
    [
        (-54, -258, 16.135),
        (-56, -275, 17.2),
        (-58, -293, 18.56),
        (-53, -326, 20.5),
        (122, -521, 13),
        (203, -618, 16),
        (292, -729, 12),
        (330, -776, 10.5),
        (343, -791, 9.35),
        (343, -797, 9),
    ],
    9,
    27,
)
approach(
    [
        (161, -233, 13.735),
        (162, -217, 14),
        (205, -163, 15.7),
        (274, -76, 12.9),
        (314, -27, 9.56),
        (371, 42, 9),
    ],
    9,
    22,
)
approach(
    [
        (80, 30, 17.3),
        (66, 25, 17.4),
        (61, 17, 17.5),
        (-28, -112, 16.6),
        (-44, -152, 14.5),
        (-46, -169, 14.6),
        (-48, -198, 15.6),
        (-50, -217, 16.135),
    ],
    9,
    20,
)
approach(
    [
        (48, -303, 12.2),
        (27, -302, 12.3),
        (12, -301, 12.85),
        (-5, -311, 14),
        (-7, -324, 14.8),
        (-7, -335, 14.95),
        (0, -345, 14.6),
        (8, -354, 13.65),
        (17, -359, 12.9),
        (24, -370, 12.68),
        (32, -377, 12.58),
        (38, -385, 12.42),
        (43, -395, 12.22),
    ],
    5,
    16,
)
approach(
    [
        (43, -395, 12.22),
        (45, -411, 12.35),
        (49, -418, 12.42),
        (62, -429, 12.38),
        (107, -477, 12.2),
        (119, -484, 12.2),
        (128, -489, 12.2),
        (115, -500, 12.46),
        (125, -512, 12.96),
        (225, -436, 12.14),
        (206, -411, 12.15),
    ],
    5,
    14,
)


# Continuous grade along Xihua Rd. Values under the two overpasses are estimates.
def _grade5():
    north = np.interp(xx, [-678, -434.1, 359.6, 427.3], [-197.6, -216.1, -279.7, -285.4])
    south = np.interp(xx, [-678, -448.8, -259.3, 429], [-181.6, -194.5, -210.3, -274.9])
    dist = np.maximum(north - zz, zz - south)
    y = np.interp(
        xx,
        [-678, -448, -260, -110, -52, 158, 275, 360, 430],
        [13.4, 13.3, 12.3, 10.6, 9.92, 7.54, 8.54, 9.02, 9.05],
    )
    mix = (
        np.clip((24 - dist) / 16, 0, 1)
        * np.clip((xx + 650) / 152, 0, 1)
        * np.clip((442 - xx) / 28, 0, 1)
    )
    protect = np.zeros_like(xx, dtype=float)
    # The embankments return to campus grade at the two bridge abutments.
    for wid, deck in [("550986790", 13.85), ("551178916", 16.25)]:
        p, q = oid(wid)
        dx, dz = np.subtract(q, p)
        L = hypot(dx, dz)
        u = ((xx - p[0]) * dx + (zz - p[1]) * dz) / L
        v = abs((xx - p[0]) * dz - (zz - p[1]) * dx) / L
        t = np.clip((23 - v) / 13, 0, 1) * np.clip((24 - np.maximum(-u, u - L)) / 17, 0, 1)
        h[:] = h * (1 - t) + (deck - 0.115) * t
        endMask = np.clip((np.minimum(u, L - u) - 4.44) / 2.66, 0, 1)
        mix = mix * (1 - t) + endMask * t
        protect = np.maximum(protect, (1 - endMask) * t)
    # Preserve a continuous road shoulder even where the bridge cut intersects the terrain diagonally.
    mix = np.maximum(
        mix,
        np.clip((10.14 - dist) / 1.23, 0, 1)
        * np.clip((xx + 300) / 50, 0, 1)
        * np.clip((365 - xx) / 35, 0, 1)
        * (1 - protect),
    )
    h[:] = h * (1 - mix) + mix * y
    # Entry plateau beside the fountain.
    t = np.clip((48 - abs(xx - 363)) / 26, 0, 1) * np.clip((78 - abs(zz + 276)) / 16, 0, 1)
    h[:] = h * (1 - t) + t * 9.02


_grade5()


def _tjb_terrace():
    # One continuous floor datum. The earlier independent DEM pads tore the connecting galleries.
    region = np.s_[322:389, 284:352]
    field = sh.union_all(
        [buildings[str(k)][0] for k in (*range(1350180899, 1350180906), 1412385696)]
    )
    dist = sh.distance(sh.points(xx[region], zz[region]), field)
    weight = np.clip((25 - dist) / 19, 0, 1)
    h[region] += weight * (10.25 - h[region])


_tjb_terrace()


# Smooth isolated peaks at the studied road junctions. These are design grades.
approach([(28, 213, 21.85), (40, 228, 22.7), (125, 259, 19.5), (147, 258, 18.6)], 7, 19)
approach(
    [
        (-6.6, 233.7, 25.5),
        (19.23, 241.21, 24.3),
        (65, 254, 22.55),
        (141, 277, 18.8),
        (160, 282, 17.6),
        (185, 289, 16),
        (205, 295, 14.6),
    ],
    7,
    17,
)
approach([(66, 107, 15), (44, 164, 17), (28, 213, 21.85), (19.23, 241.21, 24.3)], 6, 17)
approach([(160, 61, 14.5), (205.17, 78.65, 12.8), (247.59, 95.13, 11.8)], 7, 16)
approach([(196, 130, 14.9), (207.75, 79.65, 12.8)], 6, 15)
approach([(205.17, 78.65, 12.8), (220.99, 53.07, 10.5), (229, 46, 10.9)], 4, 10)
approach(
    [(150, 3.6, 18), (183, -9, 16.9), (233, -45, 15.1), (274, -75, 12.9), (303, -101, 11.2)], 6, 13
)

approach([(-244, 83, 15.1), (-219, 85, 15.2), (-176, 89.5, 17.3), (-148, 92.2, 17.28)], 6.7, 14)
approach([(82, -201, 18.1), (110, -207, 17.55), (138, -212, 15.7), (162.43, -216.82, 14.0)], 6, 12)
approach(
    [(265.6, 238.6, 11.65), (275.3, 215.8, 11.08), (286.6, 173.8, 10.27), (293.6, 142.9, 9.7)],
    5.5,
    12,
)
approach([(286.6, 173.8, 10.27), (304, 178, 9.35), (321, 183, 9.0)], 4, 10)
approach([(311, -171, 10.3), (294, -173, 11.05), (277, -164, 12.35), (263, -151, 13.24)], 4.6, 9)
approach([(264, 126, 11.65), (282, 156, 10.88), (268, 210, 11.57), (262, 246, 11.82)], 4.3, 8.4)

approach(
    [
        (275.2, -163.8, 12.38),
        (256.9, -141.2, 13.46),
        (249.2, -132.5, 13.86),
        (238.16, -121.12, 14.27),
    ],
    4,
    9,
)


def terrain7():
    # Use the roadmap available before mesh compilation. Nearly all problematic grades
    # lie on the west and north ridges and around the former DEM patch boundary.
    import cv2

    survey = json.loads(Path("data/terrain-survey.json").read_text("utf8"))
    roads7 = survey["roads"]
    paint = np.zeros_like(h, dtype="uint8")
    for r, (q, w, nm) in enumerate(roads7):
        if nm in ("通贤桥", "飞虹桥", "朝阳门旁地下通道（推定）", "鼎新大道"):
            continue
        if (
            min(pt[1] for pt in q) > -253
            and min(pt[0] for pt in q) > -590
            and max(pt[0] for pt in q) < 760
        ):
            continue
        pts = np.round((np.array(q) + [1000, 1400]) / 4).astype("int32")
        cv2.polylines(paint, [pts], False, 1, int(np.ceil(w / 4)) + 2)
    # Preserve both overpasses and the central monumental stair landing.
    paint[(abs(zz + 243 + 0.087 * xx) < 22) & (xx > -430) & (xx < 418)] = 0
    paint[(abs(zz + 612) < 16) & (abs(xx - 383) < 40)] = 0
    # Only retain connected regions in which there is a pronounced terrain kink.
    high = (
        np.maximum(
            abs(np.diff(h, axis=0, append=h[-1:])), abs(np.diff(h, axis=1, append=h[:, -1:]))
        )
        > 0.47
    ) & (paint > 0)
    near = cv2.dilate(high.astype("uint8"), np.ones((25, 25), "uint8")).astype(bool)
    mask = near & (paint > 0)
    # Project opposing slopes onto the feasible interval. Limiting each axial derivative to
    # 0.12 bounds every directional slope to 0.17 on the actual triangular mesh.
    sel = np.arange(h.size).reshape(h.shape)
    a0 = sel[:, :-1][mask[:, 1:] | mask[:, :-1]]
    a1 = sel[:-1, :][mask[1:, :] | mask[:-1, :]]
    A = np.r_[a0, a1]
    B = np.r_[a0 + 1, a1 + sel.shape[1]]
    orig = h.copy()
    v = h.ravel().copy()
    weight = np.ones(h.shape)
    for group, t in (("blocks", 0.08), ("lakes", 0.002)):
        for wall in survey[group]:
            cv2.fillPoly(weight, [np.round((np.array(wall) + [1000, 1400]) / 4).astype("int32")], t)
    weight[(xx > -17) & (xx < 107) & (zz < -293) & (zz > -445) & (h < 13.1)] = 0.002
    far = weight.ravel() <= 0.08
    wt = weight.ravel()
    zone = cv2.dilate(far.reshape(h.shape).astype("uint8"), np.ones((3, 3), "uint8")).ravel() > 0
    target = np.where(
        far,
        np.where(((xx > 149) & (xx < 187) & (zz < -628) & (zz > -659)).ravel(), 0.95, 0.16),
        np.where(zone, 3.8, 8),
    )
    lo = orig.ravel() - target
    hi = orig.ravel() + target
    wa = 0.45 * wt[A] / (wt[A] + wt[B])
    wb = 0.45 * wt[B] / (wt[A] + wt[B])
    for j in range(1250):
        diff = v[B] - v[A]
        bad = np.abs(diff) > 0.46
        if not bad.any():
            break
        move = diff[bad] - np.clip(diff[bad], -0.458, 0.458)
        np.add.at(v, A[bad], move * wa[bad])
        np.add.at(v, B[bad], -move * wb[bad])
        np.clip(v, lo, hi, out=v)
    # Blend the correction into the adjoining verge instead of making a wall at the edge.
    changed = v.reshape(h.shape) - orig
    smooth = gaussian_filter(changed, 1.25)
    fringe = cv2.dilate(mask.astype("uint8"), np.ones((3, 3), "uint8")) > 0
    h[:] = orig + np.where(fringe, changed, smooth * 0.64)
    # Preserve the footprint elevations and relax remaining directional outliers along paths.
    I = []
    C = []
    for seq, w, nm in roads7:
        if nm in ("通贤桥", "飞虹桥", "朝阳门旁地下通道（推定）", "鼎新大道"):
            continue
        if (
            min(pt[1] for pt in seq) > -253
            and min(pt[0] for pt in seq) > -590
            and max(pt[0] for pt in seq) < 760
        ):
            continue
        pts = sh.get_coordinates(sh.segmentize(LineString(seq), 0.18))
        if not np.any(
            near[
                np.round((pts[:, 1] + 1400) / 4).astype(int),
                np.round((pts[:, 0] + 1000) / 4).astype(int),
            ]
        ):
            continue
        unit = np.diff(pts, axis=0)
        length = np.linalg.norm(unit, axis=1)
        good = length > 0.001
        if not good.any():
            continue
        dx, dz = (unit[good] / length[good, None] / 4).T
        for endpoints in [pts[:-1], pts[1:]]:
            X, Z = (endpoints[good].T + np.array([[1000], [1400]])) / 4
            ix = X.astype(int)
            iz = Z.astype(int)
            k = iz * 601 + ix
            low = (X - ix) < (Z - iz)
            I.append(np.stack([k, k + 1, k + 601, k + 602], axis=1))
            C.append(
                np.stack(
                    [
                        np.where(low, -dz, -dx),
                        np.where(low, 0, dx - dz),
                        np.where(low, dz - dx, 0),
                        np.where(low, dx, dz),
                    ],
                    axis=1,
                )
            )
    ij = np.concatenate(I)
    cc = np.concatenate(C)
    # Duplicate gradient constraints occur when multiple samples occupy a single face.
    _, idx = np.unique(np.c_[ij[:, 0], np.round(cc, 5)], axis=0, return_index=True)
    ij = ij[idx]
    cc = cc[idx]
    for j in range(260):
        grad = (h.ravel()[ij] * cc).sum(axis=1)
        hit = np.abs(grad) > 0.157
        if not hit.any():
            break
        z = ij[hit]
        c = cc[hit]
        g = grad[hit]
        inv = wt[z] ** 0.5
        delta = ((np.clip(g, -0.155, 0.155) - g) / np.sum(c * c * inv, axis=1))[:, None] * inv * c
        valid = abs(c) > 0.000001
        ix = z[valid]
        delta = delta[valid]
        div = np.bincount(ix, minlength=h.size)
        np.add.at(h.ravel(), ix, 0.84 * delta / div[ix])
        np.clip(h.ravel(), lo, hi, out=h.ravel())

    print("V7 grade adjustment", round(np.max(abs(changed)), 3), flush=True)
