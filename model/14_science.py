def villa8(k, p, y):
    rr = random.Random(int(k))
    ox, oz = p.centroid.coords[0]
    theta = -0.797

    def P(x, z):
        return uv(ox, oz, theta, x, z)

    def T(x, z, h):
        return pt(P(x, z), h + y)

    B = local(ox, oz, theta, y)

    def glass(x, z, base, w, h, ang=0):
        a = theta + ang

        def F(m, dep, u, v, s, t):
            panel(m, *uv(*P(x, z), a, u, dep), a, s, base + y + v, t)

        F("t8Slate", 0.021, 0, -0.055, w + 0.16, h + 0.12)
        F("frame", 0.043, 0, -0.01, w + 0.087, h + 0.064)
        F(rr.choice(["glass", "t8Glaze", "skyglass", "dark"]), 0.067, 0, 0, w, h)
        for v in (-1, 1):
            F("frame", 0.084, w * v / 6, 0, 0.043, h)
        F("frame", 0.088, 0, h * 0.76, w, 0.053)
        box("v8Ledge", *uv(*P(x, z), a, 0, 0.11), base + y - 0.09, w + 0.28, 0.23, 0.079, a)

    B("v8Ledge", 0, -0.85, -2.4, 25.94, 15.57, 5.79)
    B("v8Rust", 0, -0.85, 3.39, 25.94, 15.57, 6.33)
    B("v8Render", 0, -1.44, 9.72, 25.94, 14.39, 3.15)
    B("roof", 0, -1.44, 12.87, 26.04, 14.56, 0.16)
    B("v8Render", 0, -4.43, 13.03, 22.8, 8.46, 2.83)
    for sg in [-1, 1]:
        for z in [-6.45, -1.34, 3.22]:
            for j in range(4):
                if j not in [1, 2] or z < 0:
                    glass(
                        sg * 12.97, z, 0.98 + 3.13 * j, 1.45 if j % 2 else 1.72, 1.5, -sg * pi / 2
                    )
        for j in range(4):
            for x in (2.3, 6.35, 10.44):
                glass(sg * x, -8.64, 0.96 + 3.13 * j, 2.04, 1.52, pi)
        for j in range(3):
            for x in (1.73, 10.78):
                glass(sg * x, 6.935, 0.9 + j * 3.14, 2.16, 1.58)
        for x in (2.35, 6.06, 9.6):
            glass(sg * x, 5.755, 10.37, 2.67, 1.71)
            glass(sg * x, -0.2, 13.39, 2.63, 1.92)
        c = sg * 6.34
        B("v8Render", c, 7.75, 0.07, 6.23, 1.63, 3.15)
        glass(c, 8.565, 0.53, 4.17, 2.24)
        for j in range(1, 4):
            h = 3.19 + j * 3.14
            z = 6.935 if j <= 2 else 5.755
            if j <= 2:
                glass(c, z, h - 2.75, 4.97, 2.52)
            B("v8Render", c, 7.21, h, 6.42, 3.69, 0.174)
            for dx in (-3, 3):
                B("v8Render", c + dx, 8.81, h - 2.98, 0.276, 0.31, 2.98)
            B("rail8", c, 8.843, h + 1.08, 5.92, 0.046, 0.046)
            for l in range(25):
                B("rail8", c + (l - 12) * 0.24, 8.843, h + 0.174, 0.021, 0.021, 0.901)
            for dx in (-1, 1):
                B("rail8", c + dx * 2.95, 7.27, h + 1.08, 0.044, 3.18, 0.046)
        B("v8Render", c, 6.46, 9.66, 6.33, 4.83, 0.172)
        for a8 in (2.38, 10.88):
            B("AC", a8 * sg, 7.135, 6.52, 0.86, 0.36, 0.48)
            B("jamb", a8 * sg, 7.324, 6.59, 0.57, 0.021, 0.32)
        if int(k) % 2:
            for d8 in (-1, 1):
                B("frame", c + d8 * 2.9, 6.98, 13.04, 0.12, 0.12, 2.21)
            for step in range(11):
                B(
                    "v8Cool" if k == "1349741927" else "v8Ledge",
                    c,
                    1.05 + step * 0.604,
                    15.25,
                    6.15,
                    0.092,
                    0.10,
                )
    for left, right in [(-9.11, -4.43), (-4.43, 0.31)]:
        e = 17.21 if left == -4.43 else 15.86
        f = 15.86 if left == -4.43 else 17.21
        face(
            "v8Roof", T(-11.99, left, e), T(11.99, left, e), T(11.99, right, f), T(-11.99, right, f)
        )
        for i in range(97):
            a = -11.99 + i * 0.248
            face(
                "v8Rust",
                T(a, left, e + 0.037),
                T(a + 0.028, left, e + 0.037),
                T(a + 0.028, right, f + 0.037),
                T(a, right, f + 0.037),
            )
        for sg in [-1, 1]:
            x = sg * 11.4
            tri("v8Render", T(x, -8.66, 15.86), T(x, -4.43, 17.21), T(x, -0.20, 15.86))
    B("v8Ledge", 0, -4.43, 17.208, 24, 0.17, 0.072)


_sc9 = {
    "551178469": "理科楼北翼 · 实验中心",
    "1349741914": "理科楼南翼 · 五环大道侧",
    "1349741915": "理科楼内院附楼（推估）",
}
extra_palette.update(
    sc9Blue="637983",
    sc9Moss="647a77",
    sc9Graphite="4b5d61",
    sc9Shadow="374549",
    sc9White="e8e9e3",
    sc9Pearl="d5dbd7",
    sc9Stone="999f96",
    sc9Tile="b7ae9e",
    sc9Weather="8e897c",
    sc9Crown="827e75",
    sc9Rubber="414545",
    sc9Vent="57646b",
    sc9Pale="b6d6da",
    sc9Silver="c1ccc8",
    sc9Copper="ae8240",
    sc9Gold="d8a954",
    sc9Red="991e20",
    sc9Aqua="418077",
    sc9Green="225752",
    sc9Cloud="508477",
    sc9Ash="485961",
    sc9Pool="326863",
    sc9Glass="405765",
)


def _sc9courts():
    # Intersect the photographed landings with the nominal edge of the existing campus roads.
    return [
        Polygon(
            [
                (363, -145.37),
                (374, -139),
                (389.4, -151),
                (387.93, -161.25),
                (361.37, -167.39),
                (351.36, -152.98),
            ]
        ),
        Polygon(
            [
                (427.1, 19.15),
                (430.31, 14.21),
                (438.79, 14),
                (439.96, 23.85),
                (440.18, 29.49),
                (436.21, 30.45),
            ]
        ),
        Polygon([(429.48, -71.15), (431.8, -71.83), (432.83, -65.23), (429.7, -65.3)]),
    ]


def _sc9pave(pg, k):
    via = sh.union_all(
        [
            LineString(ps).buffer(w / 2 + 0.01)
            for ps, w, n in data["roads"]
            if LineString(ps).distance(pg) < 24.0
        ]
    )
    for i in [0, 2] if k == "551178469" else [1]:
        tile = _sc9courts()[i].difference(via).difference(pg)
        if i == 1:
            tile = tile.difference(
                Polygon([(426.82, 19.67), (430.36, 14.22), (434.06, 16.57), (430.52, 22.04)])
            )
        minx, minz, maxx, maxz = tile.bounds
        for j, x in enumerate(np.arange(minx, maxx, 1.64)):
            for h9, z in enumerate(np.arange(minz, maxz, 1.64)):
                sq = sh.box(x, z, x + 1.64, z + 1.64)
                if not sq.intersects(tile):
                    continue
                patch = tile.intersection(sq)
                if not patch.area > 1e-4:
                    continue
                mat = "sc9Stone" if i == 1 or j % 7 == 4 else "sc9Tile"
                for tri9 in sh.constrained_delaunay_triangles(patch).geoms:
                    tri(
                        mat,
                        *[(xx, H(xx, zz) + 0.155, zz) for xx, zz in list(tri9.exterior.coords)[:3]],
                    )


def science9(k):
    north = k == "551178469"
    south = k == "1349741914"
    annex = k == "1349741915"
    rng = random.Random(int(k) + 117)
    pg = Polygon(ways[k][0])
    if not annex:
        _sc9pave(pg, k)
    c = list(pg.exterior.coords)
    n = 3 if annex else 5
    unit = 4.37 if south else 4.01 if north else 3.83
    b = 9.39 if north else 9.12
    roof = unit * n

    def fac(A, Z):
        return math.dist(A, Z), atan2(Z[1] - A[1], Z[0] - A[0])

    def pale(p, q, small=False):
        # Weathering strips along the inner parapet and a slab cap.
        L, a = fac(p, q)
        B = local(*p, a, b)
        B("sc9Pearl", L / 2, 0, roof + 0.54, L + 0.046, 0.27, 0.091)
        B("sc9Rubber", L / 2, -0.159, roof + 0.06, L, 0.055, 0.39)
        B("sc9Crown", L / 2, -0.155, roof + 0.48, L, 0.12, 0.062)

    def ac(P, a, u, y):
        B = local(*P, a, b)
        B("AC", u, 0.292, y, 0.877, 0.472, 0.557)
        B("sc9Shadow", u - 0.074, 0.53, y + 0.045, 0.551, 0.018, 0.46)
        for j in range(6):
            B("sc9Silver", u - 0.074, 0.543, y + 0.087 + j * 0.072, 0.558, 0.02, 0.023)
        for side in (-1, 1):
            B("steel", u + 0.336 * side, 0.273, y - 0.06, 0.047, 0.514, 0.06)
        B("sc9Pearl", u + 0.43, 0.081, y + 0.13, 0.046, 0.072, 0.67)

    def window(P, a, x, y, w, h, parts, gate=False, bar=False):
        B = local(*P, a, b)

        def pane(m, u, v, wd, z, ht):
            panel(m, *uv(*P, a, u, v), a, wd, b + z, ht)

        pane("sc9Shadow", x, 0.025, w + 0.15, y - 0.076, h + 0.172)
        pane("frame", x, 0.048, w + 0.044, y, h + 0.047)
        pitch = (w - 0.038) / parts
        mat = rng.choice(["sc9Glass", "tjbGlaze", "skyglass", "sc9Ash", "sc9Glass"])
        openpane = rng.randrange(parts) if rng.random() < 0.19 and not gate else -1
        drape = rng.choice([0, parts - 1]) if rng.random() < 0.34 and not gate else -1
        for j in range(parts):
            u = x + (j + 0.5 - parts * 0.5) * pitch
            pane(mat if j != openpane else "dark", u, 0.068, pitch - 0.05, y + 0.03, h - 0.06)
            pane(
                "sc9Glass" if rng.random() < 0.22 else mat,
                u,
                0.08,
                pitch - 0.054,
                y + 0.765 * h,
                0.211 * h,
            )
            if openpane == j:
                pane("sc9Pearl", u + 0.109 * pitch, 0.092, pitch * 0.61, y + 0.11, 0.57 * h)
                pane(
                    mat, u + 0.109 * pitch, 0.108, pitch * 0.61 - 0.05, y + 0.139, 0.57 * h - 0.057
                )
            if drape == j:
                pane("tjbCoping", u, 0.083, pitch * 0.85, y + 0.088, 0.64 * h)
        B("sc9Stone", x, 0.147, y - 0.094, w + 0.255, 0.301, 0.081)
        B("sc9Shadow", x, 0.087, y + h + 0.055, w + 0.167, 0.184, 0.054)
        pane("sc9White", x, 0.114, w, y + 0.728 * h, 0.051)
        if bar:
            for dx in np.linspace(-w * 0.49, w * 0.49, max(3, int(w / 0.169))):
                pane("steel", x + dx, 0.145, 0.026, y + 0.061, h - 0.131)
            pane("steel", x, 0.153, w, y + 0.29 * h, 0.032)
        if gate:
            for dx in (-0.19, 0.19):
                B("sc9Silver", x + dx, 0.21, y + 0.682, 0.04, 0.046, 0.62)
            B("steel", x, 0.112, y + 0.88, w, 0.078, 0.071)

    def curtain(A, Z, y0, y1, rows=3, shade=False):
        L, a = fac(A, Z)
        B = local(*A, a, b)
        count = max(1, round(L / 1.27))
        pitch = L / count
        for r in range(rows):
            y = y0 + (y1 - y0) * r / rows
            dy = (y1 - y0) / rows
            for i in range(count):
                u = (i + 0.5) * pitch
                mat = (
                    ("sc9Cloud" if rng.random() < 0.07 else "sc9Aqua")
                    if not shade
                    else ("sc9Green" if rng.random() < 0.26 else "sc9Pool")
                )
                panel(mat, *uv(*A, a, u, 0.057), a, pitch + 0.007, b + y, dy + 0.012)
                if i and r == 1 and rng.random() < 0.065:
                    B("sc9Shadow", u, 0.122, y + 0.28, 0.76, 0.153, 0.23)
            B("sc9Graphite", L / 2, 0.095, y, L, 0.06, 0.037)
        for i in range(count + 1):
            B("sc9Graphite", i * pitch, 0.096, y0, 0.039, 0.05, y1 - y0)

    def band(A, Z, y, ht, depth, m, off=0.035):
        L, a = fac(A, Z)
        local(*A, a, b)(m, L / 2, off, y, L + 0.031, depth, ht)

    # Broad, flat service roofs subdivided into panels, flashing and inset service strips.
    cap("sc9Tile", pg, b + roof)
    inner = pg.buffer(-0.28, join_style=2)
    cap("sc9Weather", inner.difference(inner.buffer(-0.42, join_style=2)), b + roof + 0.03)
    ctr = pg.centroid.coords[0]
    alpha = fac(c[10], c[11])[1] if north else fac(c[16], c[17])[1] if south else fac(c[0], c[1])[1]
    for angle in (alpha, alpha + pi / 2):
        for v in np.arange(-89, 91, 5.11):
            for ln in sh.get_parts(
                LineString([uv(*ctr, angle, u, v) for u in [-145, 145]]).intersection(inner)
            ):
                if ln.length > 0.25:
                    beam("sc9Weather", ln.coords[0], ln.coords[-1], b + roof + 0.007, 0.039, 0.019)
    for j in range(194 if not annex else 23):
        x = rng.uniform(*pg.bounds[::2])
        z = rng.uniform(*pg.bounds[1::2])
        if inner.contains(sh.Point(x, z).buffer(1.12)):
            local(x, z, alpha, b)(
                "sc9Weather",
                0,
                0,
                roof + 0.028,
                rng.uniform(0.23, 1.62),
                rng.uniform(0.08, 0.32),
                0.006,
            )

    # 603–608s BV1nnMG6dEp3, 94–97s BV1ewMrzrEc8. The narrow return is well
    # behind the outer ends. Trim the two neighbouring walls at their exact joins.
    if south:

        def cut13(P, d):
            return tuple(float(j + (i - j) * d / math.dist(c[15], P)) for i, j in zip(P, c[15]))

        V13, W13 = cut13(c[14], 3.82), cut13(c[16], 4.56)
        span13, ang13 = fac(V13, W13)
        X13, Z13 = uv(*V13, ang13, span13 / 2, 0)

        def Q13(u, v):
            return uv(X13, Z13, ang13, u, v)

        half13 = span13 / 2

        def edge13(P):
            dx = P[0] - X13
            dz = P[1] - Z13
            return (dx * cos(ang13) + dz * sin(ang13), -dx * sin(ang13) + dz * cos(ang13))

        sl13 = (edge13(c[14])[0] + half13) / edge13(c[14])[1]
        sr13 = (edge13(c[16])[0] - half13) / edge13(c[16])[1]

        def lr13(v):
            return (-half13 + sl13 * v, half13 + sr13 * v)

        def fan13(v):
            ul, ur = lr13(v)
            return Polygon([V13, W13, Q13(ur, v), Q13(ul, v)])

        slab13 = Polygon([V13, c[15], W13])
        cap("sc9Tile", slab13, b + roof)
        # Recess the vestibule inside the source boundary. Only the collision
        # polygon changes. Keep source map geometry and the labels intact.
        cutout13 = [
            *c[:15],
            V13,
            Q13(-half13, -5.98),
            Q13(-0.788, -5.98),
            Q13(-0.788, -9.35),
            Q13(0.788, -9.35),
            Q13(0.788, -5.98),
            Q13(half13, -5.98),
            W13,
            *c[16:],
        ]
        assert Polygon(cutout13).is_valid
        for ix13 in range(len(data["blocks"]) - 1, -1, -1):
            old13 = data["blocks"][ix13]
            if len(old13) == len(c) and min(math.dist(c[15], p13) for p13 in old13) < 0.025:
                data["blocks"][ix13] = clean(cutout13)
                break
        else:
            raise AssertionError("Science south wing collision not registered")
    # Exposure and fenestration follow the surveyed perimeter. The inside of each court is white.
    for idx, (A, Z) in enumerate(zip(c, c[1:])):
        if pg.exterior.is_ccw:
            A, Z = Z, A
        if south and idx == 14:
            Z = V13
        if south and idx == 15:
            A = W13
        L, a = fac(A, Z)
        B = local(*A, a, b)
        if annex and idx == 10:
            continue
        if south and idx == 3:
            continue
        iscourt = (
            (north and idx in (0, 14, 15, 16, 17))
            or (south and idx in (2, 4, 5, 6, 7, 8, 9, 10))
            or annex
        )
        front = north and 5 <= idx <= 8
        endwhite = south and idx in (11, 12, 13)
        eastern = north and idx == 1 or south and idx == 16
        shade = (
            "sc9White"
            if iscourt or endwhite
            else "sc9Moss"
            if north and idx in (10, 11, 12)
            else "sc9Blue"
        )
        wall(shade, A, Z, b + (3.421 if front else -2.73), b + roof + 0.54)
        pale(A, Z)
        if not front:
            B("sc9Graphite", L / 2, 0.052, -1.86, L, 0.154, 2.32)
        if not front:
            B("sc9Stone", L / 2, 0.065, 0.45, L, 0.192, 0.098)

        if front:
            # S32 and BV1ewMrzrEc8 85 s. Narrow horizontal aluminium flashings under grey-tiled fascias.
            for f in range(1, 5):
                y = f * unit
                curtain(A, Z, y + 0.34, y + unit - 0.286, 3, False)
                band(A, Z, y - 0.191, 0.438, 0.348, "sc9Graphite")
                band(A, Z, y + 0.256, 0.112, 0.362, "sc9White")
                band(A, Z, y - 0.278, 0.074, 0.392, "sc9Silver")
                if idx == 6 and f in (2, 4):
                    B("sc9Shadow", L * 0.762, 0.166, y + 1.68, 0.688, 0.151, 0.407)
                    B("sc9Pool", L * 0.762, 0.268, y + 1.72, 0.59, 0.062, 0.312)
            band(A, Z, roof - 0.277, 0.832, 0.273, "sc9Graphite")
            band(A, Z, roof + 0.49, 0.086, 0.325, "sc9Silver")
            for ij in range(7):
                B("sc9Shadow", L * (ij + 0.5) / 7, 0.169, roof - 0.231, 0.027, 0.067, 0.692)

            continue
        # 2025 drone footage shows a continuous parapet above four rectangular solar screens.
        if north and idx in (2, 3):
            for i12 in range(2):
                u12 = (i12 + 0.5) * L / 2
                B("sc9Graphite", u12, 0.20, roof - 3.962, L * 0.473, 0.452, 3.91)
                B("sc9Weather", u12, 0.441, roof - 3.42, L * 0.431, 0.091, 2.597)
                for k12 in range(10):
                    B("sc9Tile", u12, 0.516, roof - 3.423 + 0.25 * k12, L * 0.435, 0.119, 0.189)
                B("sc9Blue", i12 * L / 2 + 0.23, 0.307, 3.428, 0.69, 0.682, roof - 3.41)
                for j12 in range(4):
                    window(A, a, u12, j12 * unit + 0.643, L * 0.404, 2.788, 8, False, j12 == 0)
            for j12 in range(1, 5):
                B("sc9White", L / 2, 0.215, j12 * unit - 0.13, L + 0.136, 0.681, 0.126)
            continue
        # The tall projecting glass stair stack faces Wuhuan, as seen at 94 s.
        if south and idx == 10:
            for j in range(5):
                curtain(A, uv(*A, a, 3.72, 0), j * unit + 0.159, (j + 1) * unit - 0.125, 3, True)
            continue

        if south and idx in (14, 15):
            # Upper centre windows, broad blind cheek on the right and one end bay.
            # This is a re-entrant corner. The sill on either side ends at the joint.
            for f13 in (2, 3, 4, 5):
                for d13 in (-0.129, 0.031):
                    B("sc9Pearl", L / 2, 0.024, unit * f13 + d13, L, 0.131, 0.082)
            if idx == 14:
                B("sc9White", 0.215, 0.055, 0.12, 0.453, 0.18, roof + 0.37)
                # Two narrow flashings at the end wall and a notice case in the recess.
                B("sc9Pearl", 0.573, 0.132, 0.314, 0.089, 0.099, roof - 0.18)
                B("sc9Graphite", L - 6.91, 0.131, 3.118, 2.719, 0.243, 1.183)
                B("sc9Silver", L - 6.91, 0.272, 3.166, 2.624, 0.063, 1.09)
                B("sc9White", L - 6.91, 0.314, 3.206, 2.526, 0.067, 1.005)
                B("sc9Green", L - 6.91, 0.362, 4.034, 2.525, 0.06, 0.172)
                for jj13 in range(4):
                    B("sc9Stone", L - 7.837 + jj13 * 0.622, 0.363, 3.277, 0.528, 0.041, 0.633)
                    B("sc9Pearl", L - 7.837 + jj13 * 0.622, 0.398, 3.301, 0.487, 0.039, 0.585)
                B("sc9Shadow", L - 6.918, 0.186, 4.302, 2.876, 0.464, 0.071)
                for f13 in (1, 2, 3, 4):
                    y13 = unit * f13 + 0.692
                    window(
                        A,
                        a,
                        L - 3.54,
                        y13 + (0.935 if f13 == 1 else 0),
                        3.41,
                        2.95 - (0.935 if f13 == 1 else 0),
                        4,
                    )
                    if f13 in (3, 4):
                        ac(A, a, L - 2.92, y13 - 0.106)
            else:
                for f13 in (1, 2, 3, 4):
                    y13 = unit * f13 + 0.682
                    window(A, a, L - 1.555, y13, 2.53, 2.93, 3)
                window(A, a, L - 1.82, 2.728, 3.112, 2.189, 4, False, True)
                window(A, a, 5.004, 2.513, 5.282, 2.462, 6)
                B("sc9Graphite", L / 2, 0.036, 0.481, L, 0.121, 1.927)
                B("sc9Pearl", L / 2, 0.078, 2.427, L, 0.212, 0.107)
                for dx13 in [2.304, 4.934, 7.69]:
                    B("sc9Stone", dx13, 0.126, 2.51, 0.126, 0.24, 2.606)
                B("sc9Pearl", L - 0.054, 0.097, 0.233, 0.107, 0.196, roof + 0.224)
            continue
        if north and idx in (4, 9):
            for j in range(1, n):
                B("sc9White", L / 2, 0.04, j * unit - 0.036, L, 0.126, 0.18)
            continue

        if endwhite:
            # Douyin 7667135425409314043 106 s. Four tall apertures plus a blind white strip;
            # bottom storey partly screened by the trees, projecting top beams in a stepped arc.
            bays = {11: [(0.28, 0.378), (0.759, 0.329)], 12: [(0.676, 0.437)], 13: [(0.437, 0.5)]}[
                idx
            ]
            B("sc9White", L / 2, 0.168, roof + 0.28, L + 0.238, 0.576, 0.68)
            B("sc9White", L / 2, 0.221, roof + 4.185, L + 0.64, 0.88, 1.105)
            B("sc9Stone", L / 2, 0.26, roof + 4.142, L + 0.46, 0.774, 0.049)
            B("sc9Pearl", L / 2, 0.238, roof + 5.29, L + 0.661, 0.925, 0.132)
            B("sc9White", L / 2, 0.226, 0.1, L + 0.162, 0.55, 0.697)
            ends = []
            for center, span in bays:
                u = L * center
                wide = L * span
                for j in range(5):
                    window(A, a, u, j * unit + 0.7, wide, 2.91, 6, False, j == 0)
                    for m12 in range(1, 6):
                        B(
                            "sc9White",
                            u + (m12 - 3) * wide / 6,
                            0.155,
                            j * unit + 0.679,
                            0.063,
                            0.084,
                            2.963,
                        )
                ends.append((u - wide * 0.5, u + wide * 0.5))
            ends = [(0.0, 0.0)] + ends + [(L, L)]
            for r12, l12 in zip(ends, ends[1:]):
                start12, stop12 = r12[1], l12[0]
                B(
                    "sc9White",
                    (start12 + stop12) / 2,
                    0.119,
                    0.192,
                    stop12 - start12 + 0.028,
                    0.67,
                    roof + 4.28,
                )
                if stop12 - start12 > 2:
                    B("sc9Pearl", start12 + 0.096, 0.508, 0.33, 0.071, 0.17, roof + 3.924)
            for j in range(1, 5):
                B("sc9White", L / 2, 0.152, j * unit - 0.21, L + 0.193, 0.42, 0.88)
                B("sc9Pearl", L / 2, 0.206, j * unit - 0.3, L + 0.171, 0.454, 0.079)
            continue
        if L < 3.9:
            continue
        if eastern:
            # Repeated stair risers project beyond the long elevation along Juxian Road.
            cnt = 3 if north else 2
            for u0 in [(i + 0.5) * L / cnt for i in range(cnt)]:
                B("sc9Graphite", u0, 0.451, 0.25, 3.98, 0.925, roof + 0.61)
                for sg12 in (-1, 1):
                    B("sc9Pearl", u0 + sg12 * 1.92, 0.46, 0.176, 0.134, 0.977, roof + 0.5)
                    B("sc9Shadow", u0 + sg12 * 2.002, 0.13, 0.44, 0.062, 0.288, roof - 0.14)
                B("sc9Blue", u0, -2.21, roof + 0.01, 4.12, 5.95, 1.24)
                B("sc9Pearl", u0, -2.21, roof + 1.25, 4.26, 6.06, 0.143)
                for j in range(n):
                    curtain(
                        uv(*A, a, u0 - 1.824, 0.917),
                        uv(*A, a, u0 + 1.824, 0.917),
                        j * unit + 0.224,
                        (j + 1) * unit - 0.083,
                        3,
                        True,
                    )
                    B("sc9White", u0, 0.993, j * unit - 0.014, 3.82, 0.164, 0.203)
                B("sc9Pale", u0, -3.2, roof + 1.405, 4.62, 8.09, 0.17)
                for sg in (-1, 1):
                    B("sc9Silver", u0 + sg * 1.98, -3.21, roof + 0.11, 0.125, 7.83, 0.576)

            # Fill each lab section between stair projections instead of deleting bays
            # from a grid whenever they land on a tower.
            gaps13 = (
                [0.0]
                + [
                    u13
                    for i13 in range(cnt)
                    for u13 in ((i13 + 0.5) * L / cnt - 2.075, (i13 + 0.5) * L / cnt + 2.075)
                ]
                + [L]
            )
            for lo13, hi13 in zip(gaps13[::2], gaps13[1::2]):
                count13 = max(1, round((hi13 - lo13) / 5.68))
                pitch13 = (hi13 - lo13) / count13
                for j13 in range(n):
                    yy13 = j13 * unit
                    for dd13 in (-0.129, 0.031):
                        if j13:
                            B(
                                "sc9Pearl",
                                (lo13 + hi13) / 2,
                                0.024,
                                yy13 + dd13,
                                hi13 - lo13,
                                0.131,
                                0.082,
                            )
                    for i13 in range(count13):
                        u13 = lo13 + (i13 + 0.5) * pitch13
                        w13 = min(4.89, pitch13 * 0.817)
                        window(
                            A,
                            a,
                            u13,
                            yy13 + 0.721,
                            w13,
                            unit - 1.25,
                            6 if w13 > 3.7 else 4,
                            False,
                            j13 == 0,
                        )
                        if j13 and (3 * i13 + j13 + int(lo13)) % 6 == 1:
                            ac(A, a, u13 + w13 * 0.284, yy13 + 0.233)
            continue
        count = max(1, round(L / (6.15 if endwhite else 5.56)))
        pitch = L / count
        for j in range(n):
            y = j * unit
            if not iscourt:
                for off in (0.03, 0.192):
                    B("sc9White", L / 2, 0.032, y + off, L, 0.096, 0.083)
            for i in range(count):
                u = (i + 0.5) * pitch
                if eastern and abs(u - ((int(u * cnt / L) + 0.5) * L / cnt)) < pitch * 0.38 + 1.91:
                    continue
                if idx in (2, 3) and north and i == count - 1 and j == 0:
                    continue
                if endwhite and idx == 12 and i == 0:
                    continue
                door = j == 0 and L > 18 and i == count // 2
                wid = min(pitch * 0.825, 4.67) if not door else min(pitch * 0.77, 3.63)
                window(
                    A,
                    a,
                    u,
                    y + (0.37 if door else 0.877),
                    wid,
                    2.994 if door else 2.286,
                    6 if wid >= 3.55 else 4,
                    door,
                    j == 0 and not door,
                )
                if j > 0 and rng.random() < (0.18 if iscourt else 0.09):
                    ac(A, a, u + wid * 0.29, y + 0.176)
                if door:
                    B("sc9Graphite", u, 0.547, 3.565, wid + 0.66, 1.23, 0.16)
                    B("sc9Stone", u, 0.412, -0.43, wid + 0.46, 0.97, 0.705)
            if j and iscourt:
                B("sc9Pearl", L / 2, 0.034, y, L, 0.11, 0.12)
        for i in range(0, count, 3):
            if eastern and i > 0:
                continue
            B("sc9Pearl", i * pitch + 0.129, 0.139, 0.269, 0.102, 0.127, roof + 0.25)
            for f in range(1, n):
                B("sc9Graphite", i * pitch + 0.129, 0.182, f * unit, 0.15, 0.077, 0.094)
        if north and idx in (10, 11, 12) or south and idx in (11, 12, 13):
            B("sc9Graphite", L / 2, 0.042, roof - 0.123, L, 0.276, 0.431)

    if south:
        # Return façade and ground-floor portal. Leave the centre physically open.
        B = local(X13, Z13, ang13, b)
        L = span13
        pale(V13, W13)
        wall("sc9Blue", V13, W13, b + 5.115, b + roof + 0.54)
        wall("sc9Graphite", V13, W13, b - 1.55, b + 2.407)
        for f13 in (2, 3, 4, 5):
            for d13 in (-0.129, 0.031):
                B("sc9Pearl", 0, 0.024, f13 * unit + d13, L, 0.131, 0.082)
        for f13 in (1, 2, 3, 4):
            y13 = unit * f13 + (0.625 if f13 > 1 else 1.362)
            h13 = unit * f13 + 3.922 - y13
            window(V13, ang13, half13, y13, L - 0.248, h13, 4)
            for u13 in (-0.863, 0, 0.863):
                B("sc9Pearl", u13, 0.167, y13 - 0.104, 0.054, 0.12, h13 + 0.237)
            if f13 in (3, 4):
                ac(V13, ang13, half13 + 1.243, y13 - 0.362)
                if f13 == 3:
                    ac(V13, ang13, half13 - 0.137, y13 - 0.365)
        # Stone landing, flared roof, rectangular steel lattice and translucent
        # glazing over it. The final roof cell stops at the angled side walls.
        y13 = 2.41
        depth13 = 6.856
        step13 = 0.312
        n13 = 14
        stairL13, stairR13 = -3.725, 6.475
        centre13 = (stairL13 + stairR13) / 2
        width13 = stairR13 - stairL13
        f13 = fan13(depth13)
        cap("sc9Stone", f13, b + y13)
        cap("sc9Pale", fan13(7.16), b + 5.725)
        cap("sc9Weather", fan13(7.16), b + 5.681)
        for v13 in np.linspace(0.106, 7.084, 9):
            l13, r13 = lr13(v13)
            B("sc9Graphite", (l13 + r13) / 2, v13, 5.423, r13 - l13, 0.153, 0.245)
        for u13 in np.arange(-3.6, 6.74, 1.27):
            v013 = max(0.0, (u13 + half13) / sl13, (u13 - half13) / sr13)
            B("sc9Graphite", u13, (7.12 + v013) / 2, 5.338, 0.104, 7.12 - v013, 0.084)
        l13, r13 = lr13(7.16)
        B("sc9Shadow", (l13 + r13) / 2, 7.175, 5.33, r13 - l13 + 0.122, 0.192, 0.467)
        B("sc9Silver", (l13 + r13) / 2, 7.176, 5.791, r13 - l13 + 0.13, 0.206, 0.049)
        for j13 in (-1, 1):
            u13 = j13 * 1.515
            B("sc9Shadow", u13, -0.038, y13, 0.805, 0.12, 2.69)
            B("sc9Glass", u13, 0.035, y13 + 0.068, 0.624, 0.075, 2.472)
            B("sc9Silver", j13 * 1.145, 0.107, y13, 0.107, 0.182, 2.743)
            B("sc9White", j13 * 1.808, 0.126, y13, 0.209, 0.308, 2.872)
            B("sc9Graphite", j13 * 1.167, -0.237, y13, 0.086, 0.474, 2.672)
            B("sc9White", j13 * half13, -2.975, y13, 0.082, 5.952, 2.914)
            B("sc9Graphite", j13 * (half13 - 0.065), -2.97, y13, 0.073, 5.91, 0.164)
            B("sc9Stone", j13 * (half13 - 0.059), -2.933, 3.48, 0.047, 5.846, 0.088)
            # Protect side lights and jambs without obstructing the actual opening.
            data["blocks"].append(clean(rect(*Q13(j13 * 1.5, -0.09), 0.865, 0.69, ang13)))
        B("sc9White", 0, 0.118, 5.107, L, 0.332, 0.209)
        B("sc9Graphite", 0, -0.168, 5.051, 2.274, 0.313, 0.079)
        # Visible rear vestibule without invented unit plaques.
        B("sc9Tile", 0, -2.991, y13 - 0.164, L, 5.982, 0.164)
        B("sc9Pearl", 0, -2.996, 5.277, L, 5.992, 0.187)
        B("sc9Weather", 0, -7.666, y13 - 0.151, 1.758, 3.368, 0.151)
        B("sc9Stone", 0, -7.667, 5.088, 1.762, 3.424, 0.191)
        B("sc9Graphite", 0, -9.395, y13, 1.761, 0.097, 2.737)
        B("sc9Stone", 0, -9.318, y13 + 0.679, 1.514, 0.046, 1.312)
        B("sc9Shadow", 0, -9.271, y13 + 0.726, 1.406, 0.037, 1.231)
        for sg13 in (-1, 1):
            B("sc9Stone", sg13 * 0.877, -7.662, y13, 0.085, 3.388, 2.709)
            B("sc9Graphite", sg13 * 0.814, -7.703, y13, 0.061, 3.29, 0.151)
            B("sc9Shadow", sg13 * 1.391, -6.024, y13, 1.068, 0.098, 2.875)
            B("sc9Silver", sg13 * 0.812, -6.349, y13, 0.045, 0.806, 2.402)
            B("sc9Graphite", sg13 * 0.797, -6.74, y13, 0.08, 0.09, 2.409)
        for v13 in (-6.741, -8.521):
            B("sc9White", 0, v13, 5.049, 0.39, 0.962, 0.039)
        B("sc9Silver", 0, -5.939, y13 + 2.342, L, 0.092, 0.082)
        for i13 in range(4):
            u13 = (i13 - 1.5) * 0.875
            if i13 in (0, 3):
                B("sc9Ash", u13, -5.958, y13 + 0.038, 0.842, 0.035, 2.35)
            if i13 != 2:
                B("sc9Silver", u13 - 0.438, -5.934, y13, 0.052, 0.078, 2.422)
        B("sc9Silver", 1.751, -5.934, y13, 0.052, 0.078, 2.422)
        B("sc9Stone", 0, -5.94, y13 + 2.399, L, 0.107, 0.479)
        for j13 in (-1, 1):
            B("sc9Pearl", j13 * 0.731, -6.621, y13 + 0.92, 0.096, 0.036, 0.563)
        for v13 in (-0.85, -2.863, -4.876):
            B("sc9Stone", 0, v13, 5.247, 0.61, 1.243, 0.034)
            B("sc9White", 0, v13, 5.222, 0.55, 1.194, 0.031)
        # Front riser and tapered landing cheeks fill the gap beside the stairs.
        l13, r13 = lr13(depth13)
        for x013, x113 in [(l13, stairL13), (stairR13, r13)]:
            wall("sc9Stone", Q13(x013, depth13), Q13(x113, depth13), b - 0.125, b + y13)
        for i13 in range(n13):
            v13 = depth13 + (i13 + 0.5) * step13
            ht13 = 0.152 + (y13 - 0.152) * (n13 - i13 - 1) / n13
            if i13 == 0:
                wall(
                    "sc9Weather", Q13(stairL13, depth13), Q13(stairR13, depth13), b + ht13, b + y13
                )
            B("sc9Weather", centre13, v13, -0.235, width13, step13, ht13 + 0.207)
            B("sc9Stone", centre13, v13, ht13 - 0.028, width13, step13, 0.028)
            B("sc9Pearl", centre13, v13 + 0.102, ht13, width13, 0.028, 0.007)
        for u13 in (stairL13 + 0.119, stairR13 - 0.119):
            v13 = depth13 + n13 * step13 * 0.5
            B("sc9Stone", u13, v13, -0.364, 0.238, n13 * step13, 2.837)
            B("sc9Tile", u13, v13, 2.473, 0.276, n13 * step13 + 0.021, 0.061)
            data["blocks"].append(clean(rect(*Q13(u13, v13), 0.293, n13 * step13 + 0.088, ang13)))
        # Entrance bollards are on the forecourt, outside the road. The tree pit
        # sits beyond the right cheek so neither trunk nor curb enters the stair.
        for j13, (x13, z13) in enumerate(((439.58, 23.64), (439.65, 26.36), (439.71, 29.08))):
            h13 = H(x13, z13) + 0.154
            disk("sc9Graphite", x13, z13, h13, 0.191, 0.076, 16)
            p13 = ring(x13, z13, 0.061, 16)
            last13 = h13 + 0.051
            for angB13 in np.linspace(-1.13, 1.48, 10):
                q13 = ring(x13, z13, 0.226 * math.cos(angB13), 16)
                top13 = h13 + 0.279 + 0.226 * math.sin(angB13)
                for i13 in range(16):
                    face(
                        "sc9Pearl",
                        pt(p13[i13 - 1], last13),
                        pt(p13[i13], last13),
                        pt(q13[i13], top13),
                        pt(q13[i13 - 1], top13),
                    )
                last13 = top13
                p13 = q13
            cap("sc9Pearl", Polygon(p13), last13)
            data["blocks"].append(clean(ring(x13, z13, 0.268, 12)))
        x13, z13 = 435.234, 27.45
        h13 = H(x13, z13) + 0.082
        box("sc9Crown", x13, z13, h13, 0.937, 2.79, 0.421, ang13)
        box("sc9Tile", x13, z13, h13 + 0.42, 0.97, 2.839, 0.059, ang13)
        box("sc9Rubber", x13, z13, h13 + 0.479, 0.804, 2.678, 0.026, ang13)
        data["blocks"].append(clean(rect(x13, z13, 0.991, 2.844, ang13)))
        data["lab13Plant"] = [
            [
                float(px13),
                float(h13 + 0.462),
                float(pz13),
                float(1.19 + 0.146 * math.sin(i13 * 2.24)),
                0,
                float(i13 * 2.66),
            ]
            for i13, (px13, pz13) in enumerate(
                uv(x13, z13, ang13, 0.027 * math.sin(v13), v13)
                for v13 in (-1.025, -0.52, -0.12, 0.37, 0.876)
            )
        ]
        x13, z13 = 438.64, 20.95
        h13 = H(x13, z13) + 0.151
        disk("sc9Stone", x13, z13, h13, 0.743, 0.198, 20)
        disk("sc9Rubber", x13, z13, h13 + 0.198, 0.663, 0.008, 20)
        data["blocks"].append(clean(ring(x13, z13, 0.717, 14)))
        data["lab13"] = [
            X13,
            Z13,
            math.cos(ang13),
            math.sin(ang13),
            half13,
            sl13,
            sr13,
            depth13,
            step13,
            n13,
            stairL13,
            stairR13,
            b,
            y13,
        ]
    if north:
        # Aerial 82–87s, S32. Sign floats at a fixed tangent just outside the rounded face.
        A, Z = c[7:9]
        L, a = fac(A, Z)
        lettering("实验中心", "sc9Red", *uv(*A, a, L / 2, 0.321), a, b + 5.263, 0.88, 1.36)
        lettering(
            "Experiment Center", "sc9Red", *uv(*A, a, L / 2, 0.308), a, b + 4.588, 0.296, 0.313
        )

        # S32, and 84.99 s of BV1ewMrzrEc8. Follow the broken arc continuously,
        # with a recessed ground floor and joined corners on fascia and stair nosings.
        def rc13(d13):
            line13 = LineString(c[5:10])
            ps13 = list(line13.offset_curve(d13, join_style=2).coords)
            assert len(ps13) == 5
            return ps13

        def rail13(d0, d1, y13, h13, m13):
            start13, end13 = rc13(d0), rc13(d1)
            pg13 = Polygon([*start13, *end13[::-1]])
            cap(m13, pg13, b + y13)
            cap(m13, pg13, b + y13 + h13)
            for p13, q13 in zip(pg13.exterior.coords, list(pg13.exterior.coords)[1:]):
                wall(m13, p13, q13, b + y13, b + y13 + h13)

        rail13(-2.954, 2.214, 3.424, 0.221, "sc9Pearl")
        rail13(-0.112, 2.284, 3.647, 0.213, "sc9Shadow")
        rail13(-0.138, 2.306, 3.864, 0.068, "sc9Stone")
        for j13 in range(3):
            rail13(
                -2.929 if j13 == 0 else 0.843 + (j13 - 1) * 0.36,
                0.843 + j13 * 0.36,
                -0.126,
                0.486 - j13 * 0.118,
                "sc9Stone",
            )
        inner13 = rc13(-2.911)
        for i13, (pa13, pb13) in enumerate(zip(inner13, inner13[1:])):
            len13, t13 = fac(pa13, pb13)
            wall("sc9Shadow", pa13, pb13, b - 0.19, b + 3.456)
            window(
                pa13,
                t13,
                len13 / 2,
                0.386,
                len13 - 0.326,
                2.747,
                max(4, round(len13 / 0.911)),
                i13 in (1, 2),
            )
            beam("sc9Stone", pa13, pb13, b + 3.167, 0.213, 0.276)
        for k13, q13 in enumerate(rc13(0.495)):
            if k13 in (0, 4):
                continue
            a13 = fac(c[4 + k13], c[6 + k13])[1]
            box("sc9Pearl", *q13, b + 0.354, 0.532, 0.488, 3.068, a13)
            box("sc9Stone", *q13, b + 0.33, 0.592, 0.564, 0.143, a13)
        for p13, q13 in zip((inner13[0], inner13[-1]), (c[5], c[9])):
            wall("sc9Blue", p13, q13, b - 0.33, b + 3.47)
        # Wall lettering follows the bend nearest to the short southwest return.
        for i12 in (2, 3):
            A12, Z12 = c[i12 : i12 + 2]
            len12, a12 = fac(A12, Z12)
            B12 = local(*A12, a12, b)
            B12("sc9Blue", len12 * 0.5, 0.071, roof + 0.27, len12 + 0.02, 0.52, 1.424)
            B12("sc9White", len12 * 0.5, 0.071, roof + 1.69, len12 + 0.12, 0.56, 0.176)
        for j12 in range(2):
            x12, z12 = ((352.76, -134.54), (360.3, -143.32))[j12]
            if (
                min(
                    LineString(ps).distance(sh.Point(x12, z12)) - ww / 2
                    for ps, ww, _ in data["roads"]
                )
                > 1.83
                and pg.distance(sh.Point(x12, z12)) > 2.28
            ):
                trees.append([x12, H(x12, z12), z12, 6.49, 0, j12 * 1.711])
        # Amber steps meet the surrounding paved plaza. Each narrow band follows the local grade.
        # The compound includes a raised, partially glazed passage above the gap between both wings.
        # The passage centreline runs east to west. Continuous clearance protects a walker below.
        P = (429.32, -65.32)
        a = -pi / 2
        L = 6.52
        B = local(*P, a, b)
        B("sc9Blue", L / 2, -9.73, 4.283, L + 0.62, 19.46, roof - 3.98)
        B("sc9Graphite", L / 2, -9.72, 4.095, L + 0.56, 19.51, 0.204)
        B("sc9Blue", L / 2, 0.137, 4.42, L + 0.16, 0.194, 1.013)
        B("sc9Silver", L / 2, 0.173, 4.346, L + 0.199, 0.192, 0.077)
        B("sc9Stone", L / 2, -9.72, roof + 0.304, L + 0.71, 19.57, 0.212)
        for j in range(1, 5):
            window(P, a, L / 2, j * unit + 1.398, 6.15, 1.828, 8)
            window((409.86, -71.84), pi / 2, L / 2, j * unit + 1.363, 6.13, 1.828, 8)
            for y in [0.355, 0.537]:
                B("sc9White", L / 2, 0.054, j * unit + y, L, 0.134, 0.085)
        lettering("计算机学院", "sc9Gold", *uv(*P, a, L / 2, 0.283), a, b + 4.925, 0.642, 0.858)
        for sg in (-1, 1):
            dx = sg * (L / 2 + 0.784)
            B("sc9Graphite", L / 2 + dx, 0.528, -0.49, 1.98, 2.45, roof + 0.88)
            for j in range(5):
                curtain(
                    uv(*P, a, L / 2 + dx - 0.943, 1.776),
                    uv(*P, a, L / 2 + dx + 0.943, 1.776),
                    j * unit + 0.154,
                    (j + 1) * unit - 0.09,
                    3,
                    True,
                )
                B("sc9Pearl", L / 2 + dx, 1.82, j * unit + 0.031, 1.95, 0.162, 0.101)
            for i in range(11):
                B("steel", L / 2 + sg * (1.518 + 0.15 * i), -0.13, 0.27, 0.032, 0.035, 3.819)
        for u in np.linspace(0.18, L - 0.18, 34):
            B(
                "steel",
                u,
                -0.13,
                3.3 + 0.31 * math.sin(u * pi / L),
                0.024,
                0.027,
                0.86 - 0.31 * math.sin(u * pi / L),
            )
        B("steel", L / 2, -0.13, 3.923, L, 0.062, 0.056)
        # S39 has a lawn and a walk on the courtyard side of the bridge.
        for z12 in (-72.39, -65.23):
            for u12 in (391.36, 399.35, 405.65):
                disk("sc9Stone", u12, z12, H(u12, z12) + 0.094, 0.17, 0.247, 9)
                disk("sc9Silver", u12, z12, H(u12, z12) + 0.14, 0.047, 2.263, 8)
                disk("frame", u12, z12, H(u12, z12) + 2.39, 0.142, 0.22, 10)
        for dy in (-1.96, -1.36, -0.74, -0.16, 0.47, 1.05, 1.65):
            for dx in np.arange(377.6, 432, 0.78):
                z = -68.63 + dy
                box("sc9Stone", dx, z, H(dx, z) + 0.11, 0.779, 0.625, 0.049)
        for z in (-70.55, -66.3):
            yy = H(431.27, z)
            disk("sc9Graphite", 431.27, z, yy + 0.157, 0.212, 0.11, 12)
            for i in range(11):
                disk(
                    "sc9Pearl",
                    431.27,
                    z,
                    yy + 0.256 + i * 0.045,
                    max(0.051, 0.251 * math.sin((i + 0.55) * pi / 11)),
                    0.048,
                    12,
                )
