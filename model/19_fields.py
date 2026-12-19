def line(m, x, z, a, path, y, width=0.11):
    strip(m, [uv(x, z, a, u, v) for u, v in path], width, 0, 1000, y)


def field(x, z, a, w, d, b, r, stands=False):
    def P(u, v):
        return uv(x, z, a, u, v)

    def mark(path):
        line("chalk", x, z, a, path, b + 0.101, 0.14)

    def seat(sd, j, k):
        if sd > 0:
            return "seats"
        if k in (0, 7):
            return "seatgreen"
        if k >= 5:
            return "seatblue"
        if k >= 3:
            return "seatpink" if j < 15 else "seatred"
        return "seatcyan" if j > 8 else "seatcream"

    B = local(x, z, a, b)
    l = d / 2
    h0 = w / 2
    if r:
        c = l - r * 0.28
        for i in range(9):
            Rr = r - i * (1.07 if r > 36 else 0.77)
            ps = [(Rr * cos(j * pi / 42), c + Rr * sin(j * pi / 42)) for j in range(43)] + [
                (Rr * cos(j * pi / 42 + pi), -c + Rr * sin(j * pi / 42 + pi)) for j in range(43)
            ]
            if i == 0:
                cap("track", Polygon([P(*p) for p in ps]), b)
            if i == 8:
                cap("turf", Polygon([P(*p) for p in ps]), b + 0.025)
            line("chalk", x, z, a, ps + [ps[0]], b + 0.044, 0.076)
    for i in range(14):
        B("turf" if i % 2 else "lawn", 0, (i - 6.5) * d / 14, 0.031, w + 0.4, d / 14 + 0.01, 0.04)
    mark([(-h0, -l), (h0, -l), (h0, l), (-h0, l), (-h0, -l)])
    mark([(-h0, 0), (h0, 0)])
    circle = ring(0, 0, min(9.15, w * 0.16), 45)
    mark(circle + [circle[0]])
    for s in (-1, 1):
        for size, depth in [(0.295, 0.16), (0.135, 0.056)]:
            u = w * size
            v = s * (l - depth * d)
            mark([(-u, s * l), (-u, v), (u, v), (u, s * l)])
        for g in [-1, 1]:
            B("frame", g * 3.66, s * l, 0.09, 0.14, 0.14, 2.44)
        B("frame", 0, s * l, 2.53, 7.47, 0.14, 0.145)
        if stands:
            for j in range(24):
                u = s * (r + 4 + j * 0.89)
                B("tread", u, 0, -0.5, 0.91, 104, 1 + j * 0.51)
                for k in range(8):
                    B(seat(s, j, k), u, (k - 3.5) * 13, 0.5 + j * 0.51, 0.5, 11.5, 0.33)
            B("rose", s * (r + 25.5), 0, -1, 1, 106, 15.4)
            for k in range(10):
                B("ivory", s * (r + 25.9), k * 11.5 - 52, 0, 0.51, 0.67, 15.3)
                if s == -1:
                    B("steel", s * (r + 22), k * 11.5 - 52, 10, 0.43, 0.43, 7)
            if s == -1:
                B("seatred", s * (r + 14), 0, 17, 25, 108, 0.55)
                B("seatred", s * (r + 2), 0, 16.4, 1, 108, 1.28)
                B("seatred", s * (r + 3.4), 0, 0.1, 0.3, 104, 1.38)
                B("seatred", s * (r + 19), 0, 8.7, 3.16, 26, 1.13)
                B("frame", s * (r + 17.45), 0, 9.82, 0.14, 26, 0.22)
                for rail in range(-53, 54, 2):
                    B("clay", s * (r + 14), rail, 17.55, 25, 0.064, 0.09)
                for rail in range(-52, 53, 6):
                    B("frame", s * (r + 14), rail, 16.18, 24, 0.31, 0.92)
            for u0 in range(-52, 53, 13):
                B("steel", s * (r + 3.6), u0, 0.61, 0.12, 0.14, 1.12)
            B("steel", s * (r + 3.6), 0, 1.68, 0.08, 104, 0.07)
            for v in [-67, 67]:
                B("steel", s * 52, v, 0, 0.62, 0.62, 32)
                B("slate", s * 52, v, 31, 6, 0.54, 3)
                for j in range(6):
                    for l0 in range(3):
                        B("glow", s * 52 + j - 2.5, v - 0.32, 31 + l0, 0.77, 0.21, 0.72)
    if stands:
        for sd in [-1, 1]:
            for i in range(1, 23):
                for j in range(8):
                    for l in range(20):
                        u = sd * (r + 4 + i * 0.89 + 0.21)
                        v = (j - 3.5) * 13 + (l - 9.5) * 0.572
                        panel(
                            seat(sd, i, j), *P(u, v), a + pi / 2, 0.522, b + 0.72 + i * 0.51, 0.42
                        )
        B("dark", 0, 93, 2, 23, 0.85, 10)
        avoid.append(Polygon(rect(x, z, 146, 204, a)))


def court(p, sport):
    r = p.minimum_rotated_rectangle
    corn = list(r.exterior.coords)
    aa, bb, cc = corn[:3]
    w = math.dist(aa, bb)
    d = math.dist(bb, cc)
    a = atan2(bb[1] - aa[1], bb[0] - aa[0])
    if w > d:
        w, d = d, w
        a += pi / 2
    x, z = p.centroid.coords[0]
    b = H(x, z) + 0.32
    if d < 8 or w < 6:
        return

    def stroke(path):
        strip("chalk", [uv(x, z, a, u, v) for u, v in path], 0.11, 0.42, 2)

    drape("court" if sport == "basketball" else "azure", p, 0.32)
    w *= 0.443
    d *= 0.443
    if sport == "basketball":
        drape("azure", Polygon(rect(x, z, w * 2, d * 2, a)), 0.35)
    stroke([(-w, -d), (-w, d), (w, d), (w, -d), (-w, -d)])
    stroke([(-w, 0), (w, 0)])
    if sport == "basketball":
        path = ring(0, 0, 1.82, 18)
        stroke(path + [path[0]])
        for s in [-1, 1]:
            drape("track", Polygon(rect(*uv(x, z, a, 0, s * (d - 2.8)), 4.8, 5.6, a)), 0.38)
            stroke([(-2.4, s * d), (-2.4, s * (d - 5.6)), (2.4, s * (d - 5.6)), (2.4, s * d)])
            px, pz = uv(x, z, a, 0, s * (d + 0.35))
            y = H(px, pz)
            box("steel", px, pz, y, 0.13, 0.13, 3.6, a)
            box("frame", px, pz, y + 3, 1.72, 0.1, 0.97, a)


field(511, -826, 0.10, 68, 105, 9.63, 45.3, True)
field(602, -712, 0.655, 49, 83, 9.84, 33)


def sport12():
    vicinity = Polygon(oid(551178482)).buffer(0)
    cuts = sh.union_all(
        [
            LineString(ps).buffer(w / 2 + 0.215)
            for ps, w, n in data["roads"]
            if LineString(ps).distance(vicinity) < 8
        ]
    )
    avoid.append(vicinity)
    # Satellite gives a warm red athletics apron all the way to the chamfered west corners.
    # Leave a small setback from the public circulation loop.
    base = max(sh.get_parts(Polygon(oid(1350867841)).difference(cuts)), key=lambda p: p.area)
    _hard11("s12Lane", base, 0.104)
    X, Z = -227.15, -53.84
    a = 0.0104

    def P(u, v):
        return uv(X, Z, a, u, v)

    def L(path, y=0.151, w=0.067, m="chalk"):
        line(m, X, Z, a, path, 14 + y, w)

    def fill(m, path, y):
        cap(m, Polygon([P(*pt) for pt in path]), 14 + y)

    def strip12(r):
        return [(r * cos(j * pi / 60), 43.28 + r * sin(j * pi / 60)) for j in range(61)] + [
            (r * cos(j * pi / 60 + pi), -43.28 + r * sin(j * pi / 60 + pi)) for j in range(61)
        ]

    for i in range(9):
        r = 45.68 - i * 1.187
        loop = strip12(r)
        if i and i % 2 == 1:
            cap(
                "s12Lane2",
                Polygon([P(*q) for q in strip12(r + 1.187)], [[P(*q) for q in loop]]),
                14.126,
            )
        L(loop + [loop[0]])
        if i < 8:
            u = -r
            L([(u, -44.0), (u, 73.55)], 0.15)
            L([(r, -43.28), (r - 1.187, -43.28)])
            L([(r, -43.28 - i * 0.585), (r - 1.187, -43.28 - i * 0.585)])
            for v in [8.5, 38.8, 68.15]:
                L([(u, v), (u + 1.187, v)])
            off = i * 0.151 + 0.036
            L(
                [
                    (math.cos(off) * r, 43.28 + math.sin(off) * r),
                    (math.cos(off) * (r - 1.187), 43.28 + math.sin(off) * (r - 1.187)),
                ],
                0.158,
                0.129,
            )
    # Distinct grass strips across the football pitch, with the two green sectors at the north.
    inner = Polygon([P(*q) for q in strip12(35.97)])
    for i in range(16):
        q = -53.45 + i * 106.90 / 16
        v = [(-35.42, q), (35.42, q), (35.42, q + 106.90 / 16), (-35.42, q + 106.90 / 16)]
        cap(
            "s12Lime" if i % 2 == 0 else "s12Grass",
            Polygon([P(*p) for p in v]).intersection(inner),
            14.147,
        )
    for sd in (-1, 1):
        fill(
            "s12Lime",
            [
                (sd * 3.72, -56.36),
                (sd * 27.4, -55.12),
                (sd * 24.13, -63.78),
                (sd * 15.97, -71.89),
                (sd * 5.84, -76.01),
            ],
            0.129,
        )
        for v in (sd * 56.0,):
            fill("s12Grass", [(-56.5, v), (-47.71, v), (-47.71, v + 8.4), (-56.5, v + 8.4)], 0.162)
    w, d = 33.81, 51.88

    def mark(path):
        L(path, 0.184, 0.103)

    mark([(-w, -d), (w, -d), (w, d), (-w, d), (-w, -d)])
    mark([(-w, 0), (w, 0)])
    mark(ring(0, 0, 9.15, 48) + [(9.15, 0)])
    disk("chalk", X, Z, 14.175, 0.19, 0.014, 9)
    for sd in [-1, 1]:
        for k, depth in [(20.14, 16.5), (9.14, 5.5)]:
            mark([(-k, sd * d), (-k, sd * (d - depth)), (k, sd * (d - depth)), (k, sd * d)])
        da = math.asin(5.5 / 9.15)
        mark(
            [
                (
                    9.15 * cos(da + i / 18 * (pi - 2 * da)),
                    sd * (d - 11.0 - 9.15 * sin(da + i / 18 * (pi - 2 * da))),
                )
                for i in range(19)
            ]
        )
        disk("chalk", *P(0, sd * (d - 11)), 14.175, 0.16, 0.014, 10)
        for ss in [-1, 1]:
            disk("frame", *P(ss * 3.66, sd * d), 14.18, 0.064, 2.44, 8)
            beam("frame", P(ss * 3.66, sd * d), P(ss * 3.66, sd * (d + 1.77)), 14.192, 0.061, 0.079)
            stick12(
                "frame",
                pt(P(ss * 3.66, sd * d), 16.59),
                pt(P(ss * 3.66, sd * (d + 1.77)), 14.23),
                0.035,
            )
        beam("frame", P(-3.73, sd * d), P(3.73, sd * d), 16.581, 0.128, 0.114)
        for i in range(33):
            u = (i - 16) * 0.226
            stick12("s12Zinc", pt(P(u, sd * d), 16.59), pt(P(u, sd * (d + 1.77)), 14.23), 0.009, 3)
        for i in range(13):
            v = sd * (d + 1.77 * i / 12)
            beam("s12Zinc", P(-3.66, v), P(3.66, v), 16.59 - i * 2.36 / 12, 0.016, 0.015)
    # Between the pitches and the track, a long concrete strip with joints, not lawn or running surface.
    apron = Polygon([(-169, -146), (-137, -149), (-132, 49), (-171, 49)])
    _hard11("s12Deck", apron.difference(cuts), 0.11)
    for j in range(29):
        v = -144 + j * 6.83
        beam("sc9Stone", (-168.7, v), (-137.1, v), 14.111, 0.034, 0.012)
    courtbed = Polygon(
        [
            (-134, -150),
            (-82, -150),
            (-79.8, -118.34),
            (-63.5, -117.8),
            (-60.29, 13.42),
            (-130.13, 14.65),
        ]
    )
    cap("s12Apron", courtbed.difference(cuts), 14.129)
    for u, v, hi in [
        (-78.62, 22.15, 2.32),
        (-93.47, 38.5, 2.65),
        (-102.6, 39.84, 2.87),
        (-120.1, 39, 2.56),
    ]:
        B = local(u, v, 0.026, 14.061)
        for j in range(4):
            for k in (-1, 1):
                X, Z = uv(u, v, 0.026, j * 2.35, k * 0.623)
                disk("s12Iron", X, Z, 14.012, 0.107, 0.225, 12)
                disk("gstripe", X, Z, 14.133, 0.058, hi - 0.05, 12)
                data["blocks"].append(clean(ring(X, Z, 0.125, 8)))
            B("s12Post", j * 2.35, 0, hi, 0.082, 1.29, 0.082)
        for k in (-1, 1):
            B("s12Iron", 3.525, k * 0.623, hi - 0.035, 7.05, 0.088, 0.086)
        for j in range(16):
            B("gstripe", 0.367 + j * 0.42, 0, hi - 0.02, 0.045, 1.233, 0.047)
    for i in range(19):
        pg = Polygon(oid(1412385667 + i))
        x, z = pg.centroid.coords[0]
        pitch12(x, z, 0.0194, 14.157, i, 6.59, 13.49)

    # The two ends differ. The northernmost row has only three courts.
    def segment(A, B, net=True):
        ang = atan2(B[1] - A[1], B[0] - A[0])
        l = math.dist(A, B)
        count = int(l / 3.08) + 1
        for j in range(count + 1):
            u = j * l / count
            px, pz = uv(*A, ang, u, 0)
            disk("s12Iron", px, pz, H(px, pz) + 0.104, 0.058, 3.74 if net else 1.86, 6)
        for h in [0.2, 1.98, 3.87] if net else [0.23, 1.931]:
            beam("s12Iron", A, B, 14 + h, 0.072, 0.062)
        if not net:
            beam("s12Apron", A, B, 14.15, 0.09, 1.79)
        else:
            for i in range(1, 16):
                beam("s12Iron", A, B, 14.149 + i * 0.226, 0.013, 0.012)
            for j in range(1, int(l / 0.198)):
                p = uv(*A, ang, j * 0.198, 0)
                panel("s12Iron", *p, ang, 0.014, 14.23, 3.65)
        data["blocks"].append(clean(rect(*uv(*A, ang, l / 2, 0), l + 0.16, 0.21, ang)))

    segment((-133.58, -148.7), (-131.34, -82.4))
    segment((-131.12, -77.8), (-129.5, -19.45))
    segment((-129.4, -14.51), (-128.47, 13.47))
    segment((-133.56, -149.9), (-82.72, -149.9))
    for j in range(5):
        for x in [-134.12, -61.77] if j != 0 else [-134.3, -78.74]:
            z = -132.86 + j * 32.21
            if cuts.contains(sh.Point(x, z).buffer(0.53)) or not cuts.disjoint(
                sh.Point(x, z).buffer(0.48)
            ):
                continue
            y = H(x, z)
            ang = 1.572
            disk("s12Rake", x, z, y + 0.022, 0.233, 0.52, 8)
            disk("s12Stair", x, z, y + 0.362, 0.105, 9.18, 8)
            box("s12Rake", x, z, y + 9.42, 3.17, 0.169, 0.156, ang)
            for k in (-1.25, 0, 1.25):
                box("s12Flood", x, z + k, y + 9.56, 0.262, 0.59, 0.75)
                box(
                    "s12Post",
                    x + (0.148 if x < -100 else -0.148),
                    z + k,
                    y + 9.61,
                    0.038,
                    0.516,
                    0.642,
                )
            data["blocks"].append(clean(rect(x, z, 0.56, 0.56)))
    # West edge saplings, leaving two breaks at the gate openings.
    for i in range(26):
        x, z = -135.14 + i * 0.146, -144 + i * 6.03
        if min(abs(z + 80), abs(z + 17)) < 3:
            continue
        if not cuts.disjoint(sh.Point(x, z).buffer(0.3)):
            continue
        if (
            min(
                math.hypot(x - u, z - v)
                for u, v in [(-134.12, -132.86 + j * 32.21) for j in range(5)]
            )
            < 1.46
        ):
            continue
        disk("s12Rake", x, z, H(x, z) + 0.113, 0.65, 0.1, 10)
        trees.append([x, H(x, z) + 0.187, z, 4.26 + 1.15 * abs(sin(z * 4)), 0, (i * 0.76) % 6.28])
    # BV1ewMrzrEc8, 136.522 s. Mesh and clipped planter hedge at the eastern service walk.
    extra_palette.update(s12Wire="305c4c", s12Hedge="506837", s12Shade="364933")

    def edge12(A, B):
        if not cuts.disjoint(LineString([A, B]).buffer(0.19)):
            return
        a = atan2(B[1] - A[1], B[0] - A[0])
        l = math.dist(A, B)
        n = math.ceil(l / 3.08)
        for i in range(n + 1):
            v = i * l / n
            box("s12Wire", *uv(*A, a, v, 0), 14.12, 0.071, 0.089, 3.47, a)
        for i in range(15):
            beam("s12Wire", A, B, 14.169 + i * 0.24, 0.036, 0.036 if i % 7 else 0.071)
        for i in range(1, round(l / 0.285)):
            panel("s12Wire", *uv(*A, a, i * 0.285, 0), a, 0.018, 14.149, 3.42)
        data["blocks"].append(clean(rect(*uv(*A, a, l / 2.0, 0), l + 0.12, 0.185, a)))

    for f, g in [(-145, -108), (-102, -57), (-51, -4), (3, 44)]:
        edge12((-182.03 - 0.006 * f, f), (-182.03 - 0.006 * g, g))
    for A, B in [
        ((-184, 46), (-219, 42)),
        ((-220, 42), (-249, 39)),
        ((-250, 39), (-260, 37)),
        ((-181.4, -146), (-222, -143)),
        ((-225, -142), (-260, -139)),
    ]:
        edge12(A, B)
    for j in range(16):
        z = -139 + j * 11.92
        x = -169.69 - 0.0159 * z
        if not cuts.disjoint(LineString([(x, z - 4.79), (x, z + 4.79)]).buffer(1.08)):
            continue
        box("sc9Stone", x, z, 14.097, 1.88, 9.94, 0.311, 0.0159)
        box("s12Shade", x, z, 14.396, 1.65, 9.75, 0.442, 0.0159)
        for m in range(11):
            v = (m - 5) * 0.837
            xx0 = x - 0.0159 * v + 0.08 * cos(m * 13 + j * 3)
            disk(
                "s12Hedge" if (j + m) % 3 else "s12Shade",
                xx0,
                z + v,
                14.621,
                0.926,
                0.379 + 0.12 * sin(j * 13 + m * 9),
                8,
                0.699,
                0.016,
            )
            trees.append([xx0, 14.45, z + v, 1.043 + 0.13 * sin(j * 13 + m * 3), 0, m * 0.867])
        data["blocks"].append(clean(rect(x, z, 1.91, 10.0, 0.0159)))
    print("sport12 courts", 19, flush=True)


sport12()
