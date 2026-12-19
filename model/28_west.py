def west10():
    rng = random.Random(122010)
    near = sh.box(-473, -11, -257, 125)
    tower10 = LineString(next(q for q, w, n in data["roads"] if n == "灯塔路"))
    roads10 = sh.union_all(
        [
            LineString(q).buffer(w * 0.5, quad_segs=5)
            for q, w, n in data["roads"]
            if LineString(q).intersects(near)
        ]
    )
    garden = sh.union_all(
        [LineString(q).buffer(0.93, quad_segs=4) for q in data["garden234"]]
        + [sh.Point(-352.5, 22.3).buffer(4.05)]
    )
    keep = sh.union_all([roads10, garden])
    # Return the forecourts to the carriageway across the old strip of unbroken grass.
    front10 = []
    for ix, width, centres in ((0, 112, (14, 56, 98)), (1, 65, (32.5,))):
        T = lambda u, v: ct9xy(ix, u, v)
        B = local(*T(0, 0), _ct9ang)
        ring10 = [T(0, -0.49), T(width, -0.49), T(width, -14.2), T(0, -14.2)]
        pad10 = Polygon(ring10).difference(roads10.buffer(-0.03))
        front10.append(pad10)
        drape("stone", pad10, 0.113)
        for u in np.arange(1.4, width, 3.08):
            p10 = LineString([T(u, -7.0), T(u, -14.2)]).buffer(0.015).intersection(pad10)
            if not p10.is_empty:
                drape("ash", p10, 0.119)
        for u in np.arange(1.3, width - 1, 2.06):
            if min(abs(u - c) for c in centres) < 4.0:
                continue
            x, z = T(u, -1.83)
            y = H(x, z)
            B("w10Sill", u, -1.83, y + 0.108, 2.044, 1.65, 0.38)
            B("w10Bed", u, -1.83, y + 0.49, 2.028, 1.49, 0.065)
            for k in range(6):
                tx, tz = T(
                    u + (k % 3 - 1) * 0.63 + rng.uniform(-0.104, 0.104),
                    -1.83 + (0.29 if k < 3 else -0.29),
                )
                trees.append([tx, y + 0.502, tz, rng.uniform(0.78, 1.2), 0, rng.random() * 6.28])
    # Low service-yard enclosure and pair of bins behind the right garden (135.82 s).
    B = local(*meal_T(52.96, -14.3), meal_angle + pi / 2, H(-394.6, 4.5))
    B("w10Gate", 1.09, 0, 0.1, 0.16, 5.60, 1.91)
    B("w10Sill", 1.195, 0.09, 0.39, 0.056, 4.98, 1.51)
    for v in (-2.78, -2.5, 0.0, 2.5, 2.78):
        B("w10Gate", 1.21, v, 0.1, 0.14, 0.14, 2.03)
    for v in (-2.11, -0.83):
        B("w10Bin", 1.98, v, 0.23, 1.04, 1.13, 1.24)
        B("w10Gate", 1.98, v, 1.43, 1.14, 1.21, 0.1)
        for u in (1.66, 2.29):
            B("w10Gate", u, v, 0.128, 0.122, 0.984, 0.12)
    # Road network unchanged. Blue surfaced path and circular look-out based on the park image.
    blue = LineString(data["garden234"][3])

    def ribbon10(key, p, w):
        strip(key, p, w, dy=0.22, step=0.69)

    ribbon10("w10Deck", list(blue.coords), 1.69)
    for k in (-0.81, 0.81):
        ribbon10("w10Cut", list(blue.offset_curve(k).coords), 0.064)
    for d10 in np.arange(0.6, blue.length - 4, 0.62):
        a, b = blue.interpolate(d10 - 0.17), blue.interpolate(d10 + 0.17)
        x, z = blue.interpolate(d10).coords[0]
        a10 = math.atan2(b.y - a.y, b.x - a.x)
        mark = [uv(x, z, a10, 0, r) for r in (-0.82, 0.82)]
        strip("w10Smoky", mark, 0.043, dy=0.23, step=0.41)
    for i10 in range(3):
        x, z = uv(-352.5, 22.3, 1.96 + i10 * 1.54, 3.02, 0)
        B = local(x, z, 1.96 + i10 * 1.54, H(x, z))
        for k in (-0.65, 0.65):
            B("w10Terra", 0, k, 0.103, 0.4, 0.19, 0.407)
        B("w10Cut", 0, 0, 0.51, 0.54, 1.84, 0.125)
    # Two fields on the crest with small ochre paths, irregular spring flowering rows.
    bank = Polygon(
        [(-357, 2), (-333, 8), (-314, 35), (-328, 43), (-363, 41), (-361, 14)]
    ).difference(keep.buffer(0.92))
    trees[:] = [
        t
        for t in trees
        if not (
            -372 < t[0] < -291
            and -6 < t[2] < 57
            and (
                bank.distance(sh.Point(t[0], t[2])) < 1.58
                or keep.distance(sh.Point(t[0], t[2])) < 0.58
            )
        )
    ]
    spots = []
    for i in range(34):
        for j in range(30):
            x, z = uv(-341, 24.0, 0.515, (i - 16) * 1.33, (j - 15) * 1.19)
            x += rng.uniform(-0.24, 0.24)
            z += rng.uniform(-0.19, 0.19)
            if not sh.contains_xy(bank, x, z) or i % 10 == 0:
                continue
            y = H(x, z)
            trees.append([x, y, z, rng.uniform(0.68, 1.08), 0, rng.random() * 6.28])
            for k in range(6):
                a = rng.random() * 6.28
                X, Z = uv(x, z, a, rng.random() * 0.6, 0)
                r10 = rng.uniform(0.104, 0.233)
                Y = H(X, Z) + rng.uniform(0.69, 0.98)
                key = "w10Flower" if rng.random() < 0.62 else "w10Crown"
                head = (X, Y + 0.084, Z)
                root = (X, Y - 0.069, Z)
                corners = [
                    pt(
                        uv(X, Z, a + j10 * 2 * pi / 5, r10 * (0.62 + 0.27 * cos(j10 * 9.0 + a)), 0),
                        Y + 0.028 * cos(j10 * 4 + a),
                    )
                    for j10 in range(5)
                ]
                for j10 in range(5):
                    tri(key if j10 % 3 else "w10Crown", corners[j10 - 1], corners[j10], head)
                    tri("w10Flower", corners[j10], corners[j10 - 1], root)
                for direction in (a, a + 1.57):
                    A, C = uv(X, Z, direction, -r10 * 0.37, 0), uv(X, Z, direction, r10 * 0.37, 0)
                    tri("w10Leaf", pt(A, Y - 0.05), pt(C, Y - 0.05), (X, Y - 0.67, Z))
    for i in range(90):
        x, z = rng.uniform(-342, -296), rng.uniform(-3.0, 57.0)
        q = sh.Point(x, z)
        if (
            bank.distance(q) < 1.43
            or keep.distance(q) < 1.58
            or any((x - a) ** 2 + (z - b) ** 2 < 10 for a, b in spots)
        ):
            continue
        trees.append(
            [x, H(x, z), z, rng.uniform(1.33, 3.94), rng.choice([0, 0, 0, 1]), rng.random() * 6.28]
        )
        spots.append((x, z))


west10()

extra_palette.update(
    rail8="969993",
    yxSoil8="4c422d",
    yxPalm8="405628",
    yxLeaf8="698039",
    yxBowl8="c0b59b",
    yxLamp8="edd07d",
)
data["blocks"].extend(data["shoreSolids8"])


def layered8():
    # Low, irregular clumps above the willows on the west and southwest banks (H49).
    rng = random.Random(8014)
    edge = _yingxi.buffer(5.6).exterior
    path8 = sh.union_all([LineString(ps).buffer(w * 0.5 + 0.75) for ps, w, n in data["roads"]])
    solids8 = sh.union_all([Polygon(b).buffer(0.4) for b in data["blocks"]])
    sh.prepare(path8)
    sh.prepare(solids8)
    count = 0
    for m in np.arange(0, edge.length, 4.5):
        pt0 = edge.interpolate(m)
        if _yx_square.distance(pt0) < 5 or rng.random() < 0.29:
            continue
        for i in range(rng.randint(3, 9)):
            x = pt0.x + rng.uniform(-1.6, 1.6)
            z = pt0.y + rng.uniform(-1.68, 1.68)
            if sh.contains_xy(path8, x, z) or sh.contains_xy(solids8, x, z):
                continue
            if _yingxi.distance(sh.Point(x, z)) < 2.52:
                continue
            trees.append(
                [
                    round(x, 2),
                    round(H(x, z) - 0.084, 2),
                    round(z, 2),
                    round(rng.uniform(1.06, 1.88), 2),
                    0,
                    rng.uniform(0, 6.28),
                ]
            )
            count += 1
    # BV1ewMrzrEc8 at 70 s shows woods directly behind the red-and-white residences.
    forest = Polygon(oid(1349741921)).buffer(-2)
    occupied = sh.union_all([Polygon(q).buffer(3.62) for q in data["blocks"]])
    pathclear = sh.union_all([LineString(ps).buffer(w * 0.5 + 2.85) for ps, w, n in data["roads"]])
    old = [(x, z) for x, _, z, h, _, _ in trees if -165 < x < 126 and -561 < z < -284 and h > 3.0]
    new = 0
    for z0 in range(-540, -327, 5):
        for x0 in range(-123, 100, 5):
            x = x0 + rng.uniform(-1.87, 1.87)
            z = z0 + rng.uniform(-1.94, 1.94)
            if (
                not sh.contains_xy(forest, x, z)
                or sh.contains_xy(occupied, x, z)
                or sh.contains_xy(pathclear, x, z)
            ):
                continue
            if min([999] + [(x - i) ** 2 + (z - j) ** 2 for i, j in old]) < 12.2:
                continue
            if _yingxi.distance(sh.Point(x, z)) < 10:
                continue
            old.append((x, z))
            trees.append(
                [
                    round(x, 2),
                    round(H(x, z) - 0.06, 2),
                    round(z, 2),
                    rng.uniform(7.1, 13.5),
                    rng.choice([0, 0, 1, 1, 2]),
                    rng.uniform(0, 6.28),
                ]
            )
            new += 1
    print("Expert house woodland", new, flush=True)
    print("Lake shrubs, clipped terrain faces", count, data["shoreCut8"], flush=True)


layered8()


def _science9clear():
    # Western corner at Shuyuan Road. Keep the trunk and cap estimated canopy radius.
    trees[:] = [
        [x, h, z, min(size, 8.4), kind, r]
        if abs(x - 288.39) < 0.1 and abs(z + 71.68) < 0.1
        else [x, h, z, size, kind, r]
        for x, h, z, size, kind, r in trees
    ]
    blank = sh.union_all([sh.box(373, -71.4, 432, -65.3), *_sc9courts()])
    trees[:] = [
        r
        for r in trees
        if not (
            347 < r[0] < 441
            and -172 < r[2] < 33
            and blank.distance(sh.Point(r[0], r[2])) < 0.52 + r[3] * 0.245
        )
    ]


_science9clear()
trees.append([438.64, H(438.64, 20.95) + 0.334, 20.95, 7.114, 0, 1.843])
trees.extend(data.pop("lab13Plant", []))

data["registered"] = {
    key: [round(pg.centroid.x, 2), round(pg.centroid.y, 2)] for key, (pg, tag) in buildings.items()
}
data["roads"].sort(key=lambda r: r[2].startswith("公寓纵向通道"))

extra_palette.update(
    brickpier11="94513d",
    piercap11="967968",
    metalbar11="302e31",
    heel11="59534d",
    tintpier11="aa6349",
)


def install11():
    data["rail11"] = []
    for i, L, gates in [(0, 112, [14, 56, 98]), (1, 65, [32.5])]:

        def P(u):
            return ct9xy(i, u, -6.55)

        def C(u, y, w, d, h, m):
            box(m, *P(u), y, w, d, h, _ct9ang)

        for a, b in zip([0] + [g + 3.4 for g in gates], [g - 3.4 for g in gates] + [L]):
            data["rail11"].append([P(a), P(b)])
            n = max(1, round((b - a) / 3.38))
            for j in range(n + 1):
                u = a + (b - a) * j / n
                h = H(*P(u)) + 0.103
                door = j in (0, n)
                hei = 2.49 if door else 2.23
                w = 0.53 if door else 0.398
                C(u, h - 0.12, w, w, hei + 0.12, "brickpier11")
                C(u, h - 0.045, w + 0.04, w + 0.04, 0.22, "heel11")
                for r in range(1, 9):
                    C(u, h + 0.09 + r * 0.224, w + 0.008, w + 0.008, 0.045, "tintpier11")
                for dh, s, m in [
                    (-0.13, 0.054, "tintpier11"),
                    (-0.062, 0.13, "piercap11"),
                    (0.006, 0.075, "heel11"),
                ]:
                    C(u, h + hei + dh, w + s, w + s, 0.067, m)
                if j == n:
                    continue
                l = (b - a) / n
                h = min(h, H(*P(u + l)) + 0.103)
                C(u + l / 2, h - 0.095, l, 0.225, 0.32, "heel11")
                for dy in [0.24, 0.53, 1.63, 1.88]:
                    C(u + l / 2, h + dy, l, 0.059, 0.054, "metalbar11")
                count = round(l / 0.146)
                for r in range(2, count - 1):
                    C(u + l * r / count, h + 0.195, 0.028, 0.036, 1.76, "metalbar11")
                    if r % 2:
                        C(u + l * r / count, h + 1.721, 0.078, 0.039, 0.078, "metalbar11")


install11()
for i, (x, y, z, sz, k, ang) in enumerate(trees):
    if (-268 < x < -248 and 84 < z < 101 or -355 < x < -325 and 76 < z < 98) and sz > 5:
        trees[i] = [x, y, z, 2.48 + 0.95 * abs(math.sin(x)), 0, ang]


extra_palette.update(
    kLime12="c4b99e",
    kCut12="b6aa8f",
    kHair12="a39579",
    kLight12="dcd1b5",
    kRoot12="8a775a",
    kBase12="a6a092",
    kStep12="c3beb1",
    kMark12="915b4a",
    kBand12="877e6d",
    kPave12="bcb6a7",
)
