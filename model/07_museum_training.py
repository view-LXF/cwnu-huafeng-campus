def stair11(key, pg):
    b = H(*buildings["19323481"][0].centroid.coords[0])
    base = b + 9.12
    if key == "1412385690":
        p = sh.orient_polygons(pg)
        cap("t8Stone", p, base)
        for a, e in zip(p.exterior.coords, p.exterior.coords[1:]):
            L = math.dist(a, e)
            B = local(*a, atan2(e[1] - a[1], e[0] - a[0]), b)
            wall("mint", a, e, b - 1.8, base)
            B("rimwhite", L / 2, 0, 4.72, L, 0.19, 0.19)
            B("rimwhite", L / 2, 0, 8.82, L, 0.22, 0.19)
            B("lead", L / 2, 0, 9.03, L, 0.21, 0.09)
            # The 2026 celebration shot at 82.267 s supersedes S33 for these openings.
            # Its upper band is almost continuous and white-framed, unlike the older slit windows.
            if L < 24 and L > 4:
                B("sc9Pearl", L / 2, 0.03, 9.11, L + 0.06, 0.54, 0.23)
                for h0 in (1.39, 5.82):
                    B("sc9Graphite", L / 2, -0.077, h0, L - 0.17, 0.152, 2.29)
                    B("ivory", L / 2, -0.167, h0 - 0.112, L, 0.343, 0.143)
                    B("ivory", L / 2, -0.134, h0 + 2.26, L, 0.29, 0.134)
                    q = max(3, round(L / 1.17))
                    for j in range(q):
                        x = (j + 0.5) * L / q
                        B(
                            "sc9Moss" if j % 3 == 0 else "glass",
                            x,
                            -0.175,
                            h0 + 0.03,
                            L / q - 0.11,
                            0.059,
                            2.19,
                        )
                        B("frame", x, -0.213, h0 + 1.55, L / q, 0.062, 0.069)
                        B("ivory", x - L * 0.5 / q, -0.206, h0, 0.069, 0.102, 2.25)
                    if h0 > 5.0 and L > 7.5:
                        B("AC", L * 0.315, -0.218, 5.087, 0.841, 0.504, 0.588)
                        B("sc9Shadow", L * 0.315, -0.487, 5.18, 0.49, 0.055, 0.392)
                        for m in range(5):
                            B("frame", L * 0.315, -0.522, 5.18 + 0.082 * m, 0.488, 0.036, 0.027)
                continue
            count = max(1, int(L / 3.1))
            for i in range(count):
                u = (i + 0.5) * L / count
                for j in range(2):
                    w = 0.83 if i % 3 != 2 else 1.47
                    h = 0.81 if i % 3 == 2 else 1.84
                    yp = 3.62 + 4.24 * j - h
                    B("ivory", u, -0.056, yp, w + 0.14, 0.155, h + 0.14)
                    B("sc9Graphite", u, -0.147, yp + 0.073, w, 0.06, h)
                    B("sc9Moss", u, -0.181, yp + 0.093, w - 0.06, 0.024, h - 0.057)
                    B("frame", u, -0.203, yp + h * 0.73, w, 0.033, 0.056)
                    B("ivory", u, -0.135, yp - 0.018, w + 0.22, 0.284, 0.083)
        return
    if key == "1412385692":
        # Place the open canopy on the OSM third-storey strip rather than build a solid storey.
        A = local(265, -144, pi / 4, b)
        for j in range(14):
            u = -40.11 + j * 3.055
            v = 9.58 + 0.036 * (u + 39)
            A("rimwhite", u, v, 13.40, 0.245, 7.4, 0.392)
            if j % 2 == 0 or j == 13:
                for side in (-1, 1):
                    A("rimwhite", u, v + side * 3.16, 9.12, 0.348, 0.388, 4.35)
                    A("stone", u, v + side * 3.16, 9.12, 0.476, 0.496, 0.36)
            if j == 13:
                continue
            for side in (-1, 1):
                A("rimwhite", u + 1.5275, v + 0.055 + side * 3.21, 13.29, 3.067, 0.377, 0.64, 0.036)
            for side in (-1, 0, 1):
                A("steel", u + 1.5275, v + 0.055 + side * 1.5, 13.79, 3.068, 0.063, 0.082, 0.036)
            A("t8Slate", u + 1.5275, v + 0.055, 9.123, 0.044, 6.49, 0.023)
            for dy in (0.54, 1.02):
                A("steel", u + 1.5275, v + 0.055 + 3.13, 9.12 + dy, 3.068, 0.059, 0.068, 0.036)
            for m in range(4):
                A("steel", u + m * 0.762, v + m * 0.027 + 3.13, 9.122, 0.041, 0.048, 1.07)
        A("stone", -41.05, 9.5, 8.86, 3.3, 7.22, 0.26)
        A("stone", -3.19, 10.48, 8.86, 7.81, 7.08, 0.26)
        A("stone", -6.82, 8.0, 8.86, 1.11, 3.3, 0.26)
        return
    # Three short bridges between the south facade of the biological sciences
    # block and the tapering four-storey wing. Width and elevation are estimated.
    south = buildings["1412385689"][0]
    y0 = H(*pg.centroid.coords[0])
    y1 = H(*south.centroid.coords[0])
    for level in range(3):
        e0 = y0 + 3.85 * (1 + level)
        e1 = y1 + 3.85 * (2 + level)

        def points(x):
            path = LineString([(x, -230), (x, -185)])
            return (x, path.intersection(south).bounds[3]), (x, path.intersection(pg).bounds[1])

        a, e = points(232.5)
        for dx in (-1.55, 1.55):
            u, v = points(232.5 + dx)

            def pt11(t, r):
                return (u[0], e1 + (e0 - e1) * t + r, u[1] + (v[1] - u[1]) * t)

            for y0a, y0b, m in (
                (-0.28, 0, "sc9Stone"),
                (0, 0.92, "sc9Moss"),
                (0.92, 1.019, "ivory"),
            ):
                face(m, pt11(0, y0a), pt11(1, y0a), pt11(1, y0b), pt11(0, y0b))
            for t in np.linspace(0.02, 0.98, 10):
                x, y, z = pt11(t, 0)
                box("frame", x, z, y, 0.051, 0.053, 1.02)
        l, r = points(230.95)
        w, q = points(234.05)
        for dy in (0, -0.28):
            face("t8Stone", pt(l, e1 + dy), pt(r, e0 + dy), pt(q, e0 + dy), pt(w, e1 + dy))


def xishan_museum(pg, b):
    pl = sh.orient_polygons(pg)
    cap("roof", pl, b + 20.2)
    for j in range(4):
        foot = pl.buffer((4 - j) * 0.39)
        cap("stone", foot, b + 0.16 * j + 0.13)
        for a, c in zip(foot.exterior.coords, list(foot.exterior.coords)[1:]):
            wall("tread", a, c, b + (0.16 * j if j else -3), b + 0.16 * j + 0.13)
    for ix, (a, c) in enumerate(zip(pl.exterior.coords, list(pl.exterior.coords)[1:])):
        L = math.dist(a, c)
        ang = atan2(c[1] - a[1], c[0] - a[0])
        B = local(*a, ang, b)
        wall("mglass", a, c, b, b + 20.2)
        n = max(1, round(L / 1.52))
        w = L / n
        for j in range(n):
            u = (j + 0.5) * w
            for i in range(12):
                B(
                    ("mglass", "mglass2", "mglass", "mglass", "mglass3", "mglass", "mglass")[
                        (ix * 19 + j * 5 + i // 3) % 7
                    ],
                    u,
                    -0.044,
                    0.6 + 1.63 * i,
                    w - 0.033,
                    0.072,
                    1.6,
                )
            B("lead", u - w * 0.5, -0.087, 0.55, 0.041, 0.054, 19.6)
        B("ash", L * 0.5, -0.09, 20.14, L + 0.04, 0.18, 0.23)

    def M(u, v):
        return uv(265, -144, pi / 4, u, v)

    A = local(265, -144, pi / 4, b)
    disk("stone", *M(11, 8), b + 20.21, 6.8, 3.06, 48)
    disk("frame", *M(11, 8), b + 23.27, 6.94, 0.26, 48)
    for i in range(-6, 7):
        A("steel", 25 + 1.3 * i, -23.8, 20.18, 0.09, 0.1, 2.11)
    for h0 in [20.7, 21.85]:
        A("steel", 25, -23.8, h0, 15.8, 0.084, 0.09)
    for side in (-1, 1):
        A("rimwhite", 25 + side * 3.51, -29, 0.45, 0.48, 3.52, 3.93)
    A("rimwhite", 25, -29, 4.38, 7.51, 3.52, 0.47)
    A("dark", 25, -29.15, 0.51, 6.55, 0.25, 3.81)
    for j in (-2, -1, 0, 1, 2):
        A("steel", 25 + j * 1.13, -29.31, 0.54, 0.072, 0.12, 3.79)
    # Local u increases toward the museum. Narrow the upper flight to fit the curved walls.
    # Three long skylights and a shorter back strip, 2025 oblique view.
    for vv in (-14.5, -7, 0, 7.5):
        for segment in sh.get_parts(
            LineString([M(-1, vv), M(46, vv)]).intersection(pl.buffer(-3.25))
        ):
            if segment.length < 3:
                continue
            start, stop = segment.coords[0], segment.coords[-1]
            beam("ash", start, stop, b + 20.2, 3.16, 0.24)
            beam("xlite", start, stop, b + 20.44, 2.97, 0.08)
            for f in np.arange(0.25, segment.length, 1.54):
                rr = segment.interpolate(f)
                box("frame", rr.x, rr.y, b + 20.52, 0.07, 3.05, 0.067, pi / 4)
    for j in range(4):
        A("stone", 25, -30 - j * 0.47, -1, 9 + j * 0.86, 1.28, 1.63 - 0.15 * j)
    court0 = Polygon([M(-12, -31), M(45, -41), M(46, -27), M(10, -19), M(-10, -19)])
    _hard11("stone", court0, 0.18)
    for j in range(3):
        rim = pl.buffer(1.4 + 0.48 * (3 - j)).exterior
        for q, r in zip(rim.coords, rim.coords[1:]):
            if (q[0] - 265 - q[1] - 144) * 0.707 > 18:
                beam("ivory", q, r, b - 0.82, 0.52, 1.16 + j * 0.155)
                beam("tread", q, r, b + 0.29 + j * 0.155, 0.54, 0.031)
    for u in range(-9, 44, 4):
        for ln in sh.get_parts(LineString([M(u, -41), M(u, -19)]).intersection(court0)):
            if ln.length > 1:
                strip("tread", list(ln.coords), 0.085, 0.199)
    avoid.append(court0)
    data["museumStairs"] = {"base": b, "steps": []}
    v = -22.7
    for j in range(57):
        length = 2.16 if j in (17, 35, 49) else 0.395
        lo = -8.9 + 2.49 * min(1, max(0, (v + 21) / 14))
        hi = 10.4 - 10.03 * min(1, max(0, (v + 19) / 24))
        y = 0.16 * (j + 1)
        A("stone", 0.5 * (hi + lo), v + length / 2, -2.1, hi - lo, length + 0.002, y + 2.1)
        A("tread", 0.5 * (hi + lo), v, y - 0.077, hi - lo, 0.063, 0.07)
        for u in (lo + 0.15, hi - 0.15):
            if j % 2 == 0 or length > 1:
                A("steel", u, v + 0.06, y, 0.066, 0.066, 1.04)
            for dy in (0.39, 0.72, 1.02):
                A("steel", u, v + length / 2, y + dy, 0.082, length + 0.21, 0.089)
        data["museumStairs"]["steps"].append([v, v + length, lo, hi, y])
        v += length
    A("stone", -2.9, v + 2, -1, 7.3, 4, 10.12)
    avoid.append(Polygon([M(-10, -24), M(12, -24), M(2, 10), M(-7, 10)]))
    # Hongbo Square already has its surface in the base map.
    court = Polygon(oid(1350867842)).buffer(-1)
    for v in range(-26, 33, 6):
        p, q = [uv(300, -177, 0.875, u, v) for u in (-55, 55)]
        for l in sh.get_parts(LineString([p, q]).intersection(court)):
            if l.length > 0.4:
                strip("tread", list(l.coords), 0.29, 0.167, 1.25)
    for sign in (-1, 1):
        for d in (-22, -7, 8, 23):
            x, z = uv(300, -177, 0.875, d, sign * 16.6)
            if not court.contains(sh.Point(x, z)) or -10 < (x - 265 + z + 144) / 1.414 < 10:
                continue
            H0 = H(x, z)
            box("tread", x, z, H0 - 0.45, 4.11, 3.3, 1.03, 0.875)
            box("lawn", x, z, H0 + 0.58, 3.81, 3, 0.043, 0.875)
            tree(x, z, 3.68, 0, H0 + 0.62)


def training_v2(pg, y):
    shape = sh.orient_polygons(pg.simplify(0.06))
    corners = list(shape.exterior.coords)[:-1]
    void = list(shape.interiors[0].coords)[:-1]

    def sortpts(points, match):
        return [min(points, key=lambda p: math.dist(p, q)) for q in match]

    inner = sortpts(void, corners)
    assert len(inner) == len(set(inner)) == 4
    eaves = shape.buffer(1.66, join_style=2)
    outside = sortpts(eaves.exterior.coords, corners)
    inside = sortpts(eaves.interiors[0].coords, corners)

    def lerp(a, b, t):
        return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))

    def pairs(ps):
        return zip(ps, ps[1:] + ps[:1])

    def slope(p, q, r, s, h, H1, rows):
        # A continuous sloping surface with raised horizontal lap joints.
        face("xtile", pt(p, h), pt(s, H1), pt(r, H1), pt(q, h))
        for j in range(1, rows):
            t = j / rows
            u = (j + 0.125) / rows
            a = lerp(p, s, t)
            b = lerp(q, r, t)
            c = lerp(q, r, u)
            d = lerp(p, s, u)
            z = h + (H1 - h) * t + 0.023
            wall("xroll", a, b, z - 0.028, z)
            face("xroll", pt(a, z), pt(d, z + 0.013), pt(c, z + 0.013), pt(b, z))

    ridge = [lerp(p, q, 0.5) for p, q in zip(outside, inside)]
    base = y + 0.45
    head = base + 19.6
    top = head + 2.88
    peak = top + 4.9
    cap("stone", shape, head)
    cap("xcream", eaves, top - 0.38)
    for i, (a, b) in enumerate(pairs(ridge)):
        j = (i + 1) % 4
        slope(outside[i], outside[j], b, a, top, peak, 44)
        slope(inside[j], inside[i], a, b, top, peak, 44)
        beam("xroll", a, b, peak - 0.05, 0.31, 0.225)
        for c in (outside[i], inside[i]):
            angle = atan2(c[1] - a[1], c[0] - a[0])

            def hip(q, h, d):
                return pt(uv(*q, angle, 0, d), h)

            for sd in [-1, 1]:
                face(
                    "xroll",
                    hip(c, top + 0.12, 0),
                    hip(a, peak + 0.12, 0),
                    hip(a, peak - 0.04, 0.174 * sd),
                    hip(c, top - 0.04, 0.174 * sd),
                )
    for loop in [outside, inside]:
        for a, b in pairs(loop):
            beam("xcream", a, b, top - 0.43, 0.28, 0.45)
            beam("steel", a, b, top - 0.075, 0.31, 0.111)
    for court, loop in enumerate((corners, inner[::-1])):
        for p, q in pairs(loop):
            a = atan2(q[1] - p[1], q[0] - p[0])
            length = math.dist(p, q)
            m = lerp(p, q, 0.5)
            B = local(*m, a, base)
            # Positive local v is inside masonry on both rings.
            front = not court and m[1] < 138
            wall("xgranite", p, q, y - 3, base + 0.02)
            wall("xbrick", p, q, base, head)
            B("xgranite", 0, 0, -0.76, length + 0.31, 0.37, 0.93)
            B("xcream", 0, 0, 19.32, length + 0.66, 0.95, 0.55)
            B("xcream", 0, 0, 19.86, length + 0.91, 1.14, 0.15)
            B("dark", 0, 1.29, 19.88, length - 2.21, 0.31, 2.4)
            B("glass", 0, 1.10, 20.09, length - 2.27, 0.095, 1.99)
            for u in np.linspace(-length / 2 + 1.2, length / 2 - 1.2, round(length / 2) + 1):
                B("lead", u, 1, 20, 0.093, 0.13, 2.16)
            for u in np.linspace(-length / 2 + 1.2, length / 2 - 1.2, round(length / 10) + 1):
                B("stone", u, 1, 20, 0.63, 0.63, 2.16)

            def window(u, k, w, door=False):
                b = k * 4.8 + (0.16 if door else 0.95)
                h = 4.02 if door else 3.19
                B("lead", u, -0.08, b, w, 0.18, h)
                panel(
                    "glass" if k % 3 or door else "skyglass",
                    *uv(*m, a, u, -0.19),
                    a,
                    w - 0.18,
                    base + b + 0.11,
                    h - 0.22,
                )
                panes = max(2, round(w / 1.55))
                for r in range(1, panes):
                    B("soot", u + w * (r / panes - 0.5), -0.209, b, 0.086, 0.072, h)
                B("soot", u, -0.213, b + h - 0.81, w, 0.07, 0.088)
                B("stone", u, -0.147, b - 0.113, w + 0.22, 0.49, 0.144)

            if front:
                for sd in (-1, 1):
                    for index in range(3):
                        u = sd * (21.72 + 4.32 * index)
                        B("xcream", u, -0.01, 0.19, 3.25, 0.112, 18.38)
                        for k in range(4):
                            window(u, k, 2.76, k == 0 and index == 1)
                B("lead", 0, 0, 0.16, 34.76, 0.4, 18.4)
                for i in range(-13, 14):
                    u = i * 1.276
                    panel(
                        "reflectpane" if i not in [-10, -4, 5, 11] else "skyglass",
                        *uv(*m, a, u, -0.21),
                        a,
                        1.218,
                        base + 0.2,
                        18.22,
                    )
                    B("jamb", u + 0.62, -0.265, 0.2, 0.078, 0.11, 18.23)
                for k in range(13):
                    B("lead", 0, -0.27, 0.14 + 1.51 * k, 34.64, 0.14, 0.12)
                for sd in (-1, 1):
                    B("xcream", sd * 8.71, -0.32, 0.15, 1.17, 0.75, 18.4)
                for k in range(5):
                    B("stone", 0, -2.5 + 0.29 * k, -0.65 + 0.16 * k, 35, 5 - 0.58 * k, 0.185)
                for u in (-9, -4.5, 0, 4.5, 9):
                    B("lead", u, -0.46, 0.18, 4.44, 0.22, 3.73)
                    for sd in (-1, 1):
                        panel(
                            "glass", *uv(*m, a, u + sd * 1.044, -0.59), a, 1.985, base + 0.29, 3.42
                        )
                        B("steel", u + sd * 0.227, -0.66, 1.03, 0.061, 0.088, 1.24)
                    B("jamb", u, -0.625, 3.17, 4.24, 0.112, 0.096)
            else:
                count = round(length / 8.75)
                span = (length - 5.3) / count
                for i in range(count):
                    u = span * (i + 0.5 - count * 0.5)
                    B("xcream", u, -0.025, 0.22, span - 1.17, 0.112, 18.31)
                    for k in range(4):
                        window(u, k, span - 1.93, k == 0 and court and i == count // 2)
                for i in range(count + 1):
                    u = span * (i - count * 0.5)
                    B("xbrick", u, -0.29, 0.15, 1.29, 0.99, 19.18)
                    B("xcream", u, -0.82, 0.18, 0.17, 0.124, 19.14)
    # Four stone pylons under a low hipped entrance canopy.
    porch = buildings["1412385697"][0]
    x, z = porch.centroid.coords[0]
    a = 0.386
    B = local(x, z, a, base)
    for u in (-16.88, -8.71, 8.71, 16.88):
        B("xgranite", u, -4.36, -1, 1.71, 1.71, 9.38)
        for k in range(10):
            B("stone", u, -4.36, 0.825 * k - 0.31, 1.78, 1.78, 0.802)
        B("jamb", u, -5.27, -0.13, 0.153, 0.097, 8.31)
        B("xgranite", u, -4.36, -0.45, 2.21, 2.21, 0.82)
    B("soot", 0, 0, 8.09, 41.92, 14.75, 0.42)
    B("xcream", 0, 0, 8.49, 42.26, 14.92, 0.88)
    B("steel", 0, 0, 9.33, 42.36, 15.04, 0.14)
    e = rect(x, z, 42.22, 14.97, a)[::-1]
    r = [uv(x, z, a, sd * 13.71, 0) for sd in (1, 1, -1, -1)]
    for (c, d), (s, t) in zip(pairs(e), pairs(r)):
        if t == s:
            tri("xtile", pt(c, base + 9.45), pt(s, base + 11.26), pt(d, base + 9.45))
        else:
            slope(c, d, t, s, base + 9.45, base + 11.26, 22)
    beam("xroll", r[0], r[2], base + 11.21, 0.25, 0.18)
