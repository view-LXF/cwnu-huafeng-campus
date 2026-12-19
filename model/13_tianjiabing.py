_tjb_ids = {
    "1350180902": "致远楼",
    "1350180901": "宁静楼",
    "1350180900": "修业楼",
    "1350180899": "进德楼",
}
extra_palette.update(
    tjbPearl="e5e3db",
    tjbButter="e3d6b4",
    tjbGrey="859595",
    tjbGrout="c5bca2",
    tjbCoping="ada99d",
    tjbBronze="5f482e",
    tjbGlaze="415657",
    tjbRoof="b9b2a4",
    tjbLink="d3d8d3",
    tjbSill="d3d1c8",
)


def _t8_front():
    # Ends estimated by reprojecting 2026 107 s. Trim the SE end for setback at the stairwell.
    c = ways["1350180899"][0]
    a = atan2(c[8][1] - c[7][1], c[8][0] - c[7][0])

    def X(u, v):
        return uv(*c[0], a, u, v)

    P = X(32.8, 28.25)
    Q = X(63.85, 15.98)
    L = math.dist(P, Q)

    def F(i):
        return (P[0] + (Q[0] - P[0]) * i / 5, P[1] + (Q[1] - P[1]) * i / 5)

    return X, P, Q, L, F


def _t8_blocks():
    X, P, Q, L, F = _t8_front()
    return [
        Polygon([F(2), F(5), X(63.85, 12.84), X(45.1, 12.84), X(45.1, 18.65)]),
        Polygon([X(32.1, 18.6), X(34.25, 18.6), X(34.25, 28.6), X(32.1, 28.6)]),
        Polygon(
            [
                X(22.2, 11.25),
                X(33.84, 11.25),
                X(33.84, 18.9),
                X(28.93, 19),
                X(28.93, 36.23),
                X(22.2, 36.23),
            ]
        ),
    ]


extra_palette.update(
    t8Stone="a8a7a0",
    t8Shade="979187",
    t8Beam="eeeee9",
    t8Slate="565957",
    t8Rubber="46433c",
    t8Glaze="416061",
    t8Tile="9d9894",
    t8Oxide="817969",
)


def _tjb_build(key, pg, b):
    unit = 3.85
    name = _tjb_ids.get(key)
    wing = {"致远楼": "A", "宁静楼": "B", "修业楼": "C", "进德楼": "D"}.get(name)
    pg = Polygon(ways[key][0])  # preserve surveyed corner order across winding normalization
    corners = list(pg.exterior.coords)[:-1]
    rng = random.Random(int(key))
    # B and C rooflines differ by about two classroom levels. D's lower plinth is separate in the photo.
    floors12 = {"A": 5, "B": 6, "C": 4, "D": 5}.get(wing, 5)
    unit = {"A": 4.22, "B": 3.85, "C": 3.85, "D": 3.77}.get(wing, unit)
    height = unit * floors12

    def facade(P, Q):
        # Local positive depth faces the viewer. Start/end orientation preserves legible Chinese.
        return math.dist(P, Q), atan2(Q[1] - P[1], Q[0] - P[0])

    def bay(P, a, x, y, w, h, n, door=False):
        def pane(m, u, v, r, width, t):
            panel(m, *uv(*P, a, u, v), a, width, b + r, t)

        pane("charcoal", x, 0.027, y - 0.055, w + 0.17, h + 0.14)
        pane("frame", x, 0.045, y, w + 0.088, h + 0.064)
        s = (w - 0.03) / n
        # One room shares a common glass colour. Only the partly opened panes
        # and small top lights vary independently.
        glazing = rng.choice(("glass", "glass", "tjbGlaze", "skyglass"))
        vent = rng.randrange(n) if n >= 3 and rng.random() < 0.27 else -1
        for i in range(n):
            u = x + (i + 0.5 - n * 0.5) * s
            pane("dark" if i == vent else glazing, u, 0.064, y + 0.04, s - 0.057, h - 0.055)
            pane(
                "skyglass" if rng.random() > 0.72 else glazing,
                u,
                0.077,
                y + h * 0.755,
                s - 0.06,
                h * 0.22,
            )
            if i == vent:
                pane("frame", u + 0.15 * s, 0.093, y + h * 0.222, s * 0.64, h * 0.482)
                pane(glazing, u + 0.15 * s, 0.113, y + h * 0.244, s * 0.64 - 0.07, h * 0.445)
        pane("frame", x, 0.098, y + h * 0.715, w, 0.077)
        B = local(*P, a, b)
        B("tjbCoping", x, 0.132, y + h + 0.073, w + 0.26, 0.296, 0.094)
        for sg in (-1, 1):
            B("tjbSill", x + sg * (w * 0.5 + 0.083), 0.095, y - 0.047, 0.092, 0.20, h + 0.169)
        if door:
            pane("steel", x, 0.105, y + 0.95, w, 0.094)
            for dx in (-0.11, 0.11):
                B("steel", x + dx, 0.17, y + 0.72, 0.036, 0.044, 0.72)
        else:
            B("tjbSill", x, 0.112, y - 0.112, w + 0.26, 0.28, 0.12)
            if n >= 4:
                pane("frame", x, 0.096, y + h * 0.19, w, 0.06)
                pane("t8Shade", x, 0.12, y + h + 0.031, w + 0.07, 0.069)
                pane("t8Stone", x, 0.03, y - 0.192, w + 0.24, 0.065)
                for offset in (-0.31, 0.23):
                    pane("steel", x + w * offset, 0.119, y + h * 0.53, 0.026, 0.133)

    def details(P, a, x, y):
        B = local(*P, a, b)
        B("AC", x, 0.24, y, 0.82, 0.41, 0.51)
        panel("slate", *uv(*P, a, x - 0.063, 0.46), a, 0.55, b + y + 0.065, 0.38)
        for j8 in range(5):
            panel("AC", *uv(*P, a, x - 0.06, 0.468), a, 0.54, b + y + 0.077 + j8 * 0.075, 0.021)
        for l in (-0.26, 0.26):
            B("steel", x + l, 0.25, y - 0.059, 0.068, 0.5, 0.066)
        B("ivory", x + 0.46, 0.068, y + 0.1, 0.049, 0.08, 0.68)

    def roof_finish(y, spacing):
        # Expansion joints follow the long edge, clipped to the true re-entrant roof.
        plane = pg.buffer(-0.21, join_style=2)
        p, q = max(zip(corners, corners[1:] + corners[:1]), key=lambda pair: math.dist(*pair))
        axis = facade(p, q)[1]
        o = pg.centroid.coords[0]
        for direction in (axis, axis + pi * 0.5):
            for v in np.arange(-78, 79, spacing):
                cut = LineString([uv(*o, direction, u, v) for u in (-99, 99)]).intersection(plane)
                for part in sh.get_parts(cut):
                    if part.length > 0.2:
                        beam(
                            "tjbCoping",
                            part.coords[0],
                            part.coords[-1],
                            b + y + 0.004,
                            0.049,
                            0.015,
                        )
        for part in sh.get_parts(plane):
            if part.geom_type != "Polygon":
                continue
            pts = list(part.exterior.coords)
            for p, q in zip(pts, pts[1:]):
                beam("tjbSill", p, q, b + y + 0.019, 0.128, 0.56)
            # Weathered apron along the inner parapet.
            cap("tjbCoping", part.difference(part.buffer(-0.32, join_style=2)), b + y + 0.023)

    def link():
        # True quadrilateral, so each end seats exactly on its two splayed adjoining elevations.
        levels = 3 if key == "1350180903" else 2
        low = unit * (1 if key == "1350180903" else 3 if key == "1350180905" else 2)
        roof = low + levels * unit
        cap("tjbRoof", pg, b + roof)
        roof_finish(roof, 5.0)
        cap("tjbGrey", pg, b + low - 0.32)

        def point10(f, g):
            p, q, r, s = map(np.array, corners)
            return tuple((1 - g) * ((1 - f) * p + f * q) + g * ((1 - f) * s + f * r))

        spans = max(4, round(math.dist(corners[0], corners[1]) / 4.3))
        for section in range(spans + 1):
            t = 0.038 + 0.924 * section / spans
            beam("tjbSill", point10(t, 0.036), point10(t, 0.964), b + low - 0.57, 0.235, 0.25)
            if section == spans:
                continue
            t += 0.462 / spans
            for lane in (0.31, 0.69):
                beam(
                    "t8Slate",
                    point10(t - 0.025, lane),
                    point10(t + 0.025, lane),
                    b + low - 0.41,
                    0.187,
                    0.091,
                )
                beam(
                    "ivory",
                    point10(t - 0.023, lane),
                    point10(t + 0.023, lane),
                    b + low - 0.44,
                    0.108,
                    0.031,
                )
        # Two recessed seams at underside and weather cap, clear of traffic.
        for fraction in (0.12, 0.88):

            def interior(i, j):
                return tuple(
                    np.array(corners[i]) * (1 - fraction) + np.array(corners[j]) * fraction
                )

            beam("t8Slate", interior(0, 3), interior(1, 2), b + low - 0.375, 0.117, 0.065)
        for fraction in (0.24, 0.5, 0.76):
            beam("t8Stone", interior(0, 3), interior(1, 2), b + roof + 0.041, 0.079, 0.047)
        for j, p0 in enumerate(corners):
            q0 = corners[(j + 1) % len(corners)]
            if pg.exterior.is_ccw:
                p0, q0 = q0, p0
            L, a = facade(p0, q0)
            if j % 2:
                continue
            B = local(*p0, a, b)
            wall("tjbLink", p0, q0, b + low - 0.32, b + roof + 0.56)
            B("tj12Grey", L * 0.5, 0.085, low - 0.074, L, 0.29, 0.12)
            for t12 in [0.266, L - 0.266]:
                B("tj12Bone", t12, 0.076, low - 0.255, 0.28, 0.235, roof - low + 0.83)
            B("tjbSill", L * 0.5, 0.02, roof + 0.54, L, 0.34, 0.14)
            B("tjbGrey", L * 0.5, 0.01, low - 0.38, L, 0.18, 0.23)
            B("tjbCoping", L * 0.5, -0.184, low - 0.405, L, 0.125, 0.083)
            count = {"1412385696": 13, "1350180905": 12, "1350180904": 14}.get(key, round(L / 2.05))
            for r in range(levels):
                y = low + unit * r
                for i in range(count):
                    x = (i + 0.5) * L / count
                    if key == "1350180903":
                        bay(p0, a, x, y + 1.04, L / count - 0.3, 1.88, 3)
                    else:
                        bay(p0, a, x, y + 0.85, 0.857, 2.14, 1)
                B("tjbPearl", L * 0.5, 0.05, y - 0.02, L, 0.13, 0.12)

    lab = key == "1349741914"
    if not name and not lab:
        link()
        return
    cap("tjbRoof", pg, b + height)
    roof_finish(height, 4.0)
    if lab:
        p = pg.representative_point()
        theta = facade(corners[0], corners[1])[1]
        R = local(p.x, p.y, theta, b + height)
        R("tjbCoping", 0, 0, 0.035, 2.9, 1.75, 0.16)
        for u in (-0.63, 0.63):
            R("AC", u, 0, 0.2, 1.03, 0.89, 0.84)
            disk("slate", *uv(p.x, p.y, theta, u, 0), b + height + 1.047, 0.367, 0.043, 12)
            for v in np.arange(-0.28, 0.3, 0.08):
                R("steel", u, v, 1.09, 0.53, 0.022, 0.02)
        R("steel", 0, 1.11, 0.14, 1.94, 0.093, 0.098)
    end = -1 if lab else {"A": 2, "B": 6, "C": 4, "D": 8}[wing]
    contact = set() if lab else {"A": {6}, "B": {2, 4, 8}, "C": {2, 6, 8}, "D": {10}}[wing]
    for i, P in enumerate(corners):
        Q = corners[(i + 1) % len(corners)]
        if pg.exterior.is_ccw:
            P, Q = Q, P
        L, a = facade(P, Q)
        B = local(*P, a, b)
        side = i == end
        gray = (
            (lab and i in (8, 9, 10, 12, 13))
            or (wing in ("B", "C") and i == 0)
            or (wing == "A" and i in (12, 13, 14, 15, 16, 17, 18))
        )
        m = "tj12Panel" if side else "tjbGrey" if gray else "tjbPearl"
        wall(m, P, Q, b - 0.85, b + height + 0.62)
        B("tjbCoping", L * 0.5, 0, height + 0.62, L, 0.32, 0.126)
        B("stonebase", L * 0.5, 0.036, -0.12, L, 0.16, 0.58)
        if side:
            # Window stair stack to the viewer's left, vertical title on the unbroken right pier.
            # A has a projecting multi-band stair bay on the right of its lettering.
            stair = L * (0.71 if wing == "A" else 0.195)
            for r in range(1, 5) if wing == "D" else range(5) if wing == "A" else ():
                y = unit * r
                bay(
                    uv(*P, a, 0, 0.141) if wing == "A" else P,
                    a,
                    stair,
                    y + 0.67,
                    3.8 if wing == "A" else 1.61,
                    2.55,
                    5 if wing == "A" else 2,
                )
                if wing == "A":
                    B("tjbGrey", stair, 0.18, y + 0.37, 4.44, 0.41, 0.62)
                    B("frame", stair, 0.28, y + 0.29, 4.61, 0.54, 0.095)
                    B("tjbPearl", stair, 0.16, y + 3.26, 4.45, 0.42, 0.13)
            for y in np.arange(0.67, height, 0.65):
                panel("tjbGrout", *uv(*P, a, L * 0.5, 0.014), a, L, b + y, 0.022)
            for x in np.arange(0.92, L, 0.93):
                panel("tjbGrout", *uv(*P, a, x, 0.011), a, 0.018, b + 0.52, height - 0.05)
            if wing == "D":
                B("tjbGlaze", 0.65, 0.071, 0.47, 1.28, 0.17, height - 0.17)
            if wing == "D":
                for r in range(1, 5):
                    B("steel", 0.65, 0.181, r * unit, 1.28, 0.1, 0.069)
            if wing == "D":
                B("steel", 0.65, 0.19, 0.54, 0.047, 0.06, height - 0.26)
            if wing == "D":
                B("t8Oxide", L * 0.5, -1.61, height + 0.04, L - 0.4, 3.12, 0.055)
                B("t8Stone", L * 0.5, -3.18, height + 0.07, L - 0.21, 0.13, 0.47)
                for pos8 in (0.16, 0.45, 0.68):
                    B("t8Shade", L * pos8, -1.28, height + 0.093, 0.44, 0.47, 0.22)
                    B("t8Slate", L * pos8, -1.28, height + 0.318, 0.51, 0.486, 0.06)
            tx = L * (0.24 if wing == "A" else 0.79)
            if wing == "A":
                for r12 in range(5):
                    B("t8Beam", stair, 0.338, r12 * unit + 0.558, 5.04, 0.785, 0.132)
                    B("t8Beam", stair, 0.374, r12 * unit + 3.16, 4.87, 0.769, 0.162)
                B("tj12Frame", stair, 0.245, height + 0.6, 5.058, 0.704, 0.321)
                B("t8Slate", 0.492, 0.026, 0.53, 0.851, 0.128, height - 0.07)
            for u12 in [0.092, L - 0.12]:
                B("tj12Frame", u12, 0.079, 0.28, 0.091, 0.142, height + 0.347)
            lettering(
                name, "tjbBronze", *uv(*P, a, tx, 0.087), a, b + height - 3.15, 1.87, 2.08, True
            )
            if wing in ("B", "C"):
                # Warm end risalit steps back to a cooler white stair enclosure on its left.
                B("tjbLink", L * 0.205, 0.195, 0.48, L * 0.41, 0.43, height + 0.18)
                for r in range(floors12):
                    bay(uv(*P, a, 0, 0.42), a, L * 0.075, r * unit + 0.77, 1.06, 2.32, 2)
                # Reinstate the narrow vertical stair stack on the edge of the projecting cream pier.
                for r in range(floors12):
                    bay(P, a, L * 0.51, r * unit + 0.77, 1.45, 2.45, 2)
            continue
        if gray and i != 11:
            for r in range(1, floors12 + 1):
                for dy in (-0.16, 0.008):
                    B("frame", L * 0.5, 0.034, r * unit + dy, L, 0.125, 0.083)
        if wing == "D" and i in (4, 6):
            continue
        if i in contact:
            if L > 6:
                bay(P, a, L * 0.5, 0.24, 4.55, 2.81, 6, True)
            continue
        if L < 3.1:
            continue

        if wing and not gray and L > 8:
            if not (wing == "D" and i == 0):
                B("tj12Mud", L * 0.5, 0.052, 0.043, L, 0.235, 0.433)
            B("tj12Shade", L * 0.5, 0.076, height - 0.084, L, 0.133, 0.106)
            for pos in [0.46, L - 0.44] if L > 24 else [0.39]:
                B("tj12Frame", pos, 0.084, 0.26, 0.095, 0.113, height - 0.44)
                for k12 in range(floors12):
                    B("t8Slate", pos, 0.118, 0.48 + k12 * unit, 0.125, 0.148, 0.047)
        # The long elevations of A, C and D have column grids in front of the classroom sashes.
        # Keep openings off the abutments and the raised D auditorium.
        exposed12 = (
            (wing == "A" and i in (3, 9, 11, 12, 23, 24, 25, 27, 31, 35))
            or (wing == "C" and i in (3, 7))
            or (wing == "B" and i in (3, 7))
            or (wing == "D" and i in (3, 7, 9, 11))
        )
        if exposed12:
            aw12 = wing == "A" and i in (11, 12, 23, 24, 25, 27, 31)
            passage = wing == "A" and i in (3, 9)
            mod12 = (
                6.44
                if passage
                else (
                    6.28 if wing == "D" else 7.53 if wing == "C" else 7.86 if wing == "B" else 6.88
                )
            )
            span12 = max(2, round(L / mod12))
            dx12 = (L - 0.72) / span12
            # Shaded floor spandrels and nonuniform service equipment. Low contrast at the upper soffit.
            for k12 in range(floors12):
                y = unit * k12
                if not (wing == "D" and i == 7 and k12 in (0, 1)):
                    B("tj12Grey" if aw12 else "tj12Bone", L * 0.5, 0.081, y + 0.335, L, 0.22, 0.491)
                    B("tjbCoping", L * 0.5, 0.102, y + unit - 0.21, L, 0.293, 0.136)
                    B("tj12Shade", L * 0.5, 0.054, y + unit - 0.298, L, 0.17, 0.076)
                if wing == "D" and i == 7 and k12 <= 1:
                    continue
                for n12 in range(span12):
                    x12 = 0.36 + (n12 + 0.5) * dx12
                    w12 = dx12 * 0.78
                    if wing == "D" and i == 3 and k12 == 2 and n12 >= 2:
                        continue
                    stair12 = (
                        not k12
                        and n12 == span12 // 2
                        and ((wing == "B" and i == 3) or (wing == "C" and i == 7))
                    )
                    if stair12:
                        bay(P, a, x12, 0.24, min(4.51, w12), 2.808, 6, True)
                        B("tjbSill", x12, 0.76, 3.108, w12 + 0.68, 1.72, 0.185)
                        B("tj12Shade", x12, 0.81, 3.035, w12 + 0.65, 1.713, 0.075)
                        for l12 in range(2):
                            B(
                                "t8Tile",
                                x12,
                                0.37 + 0.27 * l12,
                                0.075,
                                min(5.4, w12 + 0.27),
                                0.78 + 0.43 * l12,
                                0.161 - 0.058 * l12,
                            )
                        continue
                    if passage:
                        # Deep open loggias, as seen along A facing B. Vertical piers carry a white slab edge.
                        B("tj12Shade", x12, 0.011, y + 0.71, dx12 - 0.4, 0.09, 2.86)
                        bay(uv(*P, a, 0, 0.048), a, x12, y + 0.79, dx12 * 0.77, 2.539, 6)
                        B("t8Beam", x12, 0.642, y + 0.015, dx12, 1.33, 0.29)
                        B("t8Beam", x12, 0.614, y + unit - 0.19, dx12, 1.32, 0.19)
                        B("tj12Frame", x12, 1.216, y + 1.38, dx12, 0.071, 0.052)
                        for xoff in np.arange(-dx12 * 0.46, dx12 * 0.46, 0.153):
                            B("tj12Frame", x12 + xoff, 1.219, y + 0.29, 0.029, 0.042, 1.096)
                    else:
                        # The C/D rear walls show alternating broader 5-leaf openings and narrower single lights.
                        big = min(3.69, w12 * 0.69)
                        bay(P, a, x12 - w12 * 0.142, y + 0.80, big, 2.34, 5 if big > 3.1 else 4)
                        bay(P, a, x12 + w12 * 0.392, y + 0.80, w12 * 0.193, 2.30, 2)
                        if (
                            k12 > 0
                            and not aw12
                            and (rng.random() < 0.78 if i in (3, 7, 9) else rng.random() < 0.45)
                        ):
                            details(P, a, x12 + dx12 * 0.193, y + 0.138)
                            B(
                                "tj12Frame",
                                x12 + dx12 * 0.332,
                                0.087,
                                y + 0.102,
                                0.052,
                                0.127,
                                unit - 0.18,
                            )
                        if n12 == 0 or n12 + 1 == span12:
                            B("t8Beam", x12, 0.23, y + 0.65, w12 + 0.13, 0.471, 0.107)
            for n12 in range(span12 + 1):
                x12 = 0.36 + n12 * dx12
                B(
                    "t8Beam",
                    x12,
                    0.693 if passage else 0.18,
                    0.343,
                    0.352 if passage else 0.287,
                    1.38 if passage else 0.45,
                    height - 0.29,
                )
                B("tj12Frame", x12, 0.325, height + 0.059, 0.428, 0.81, 0.144)
            if passage:
                B("t8Beam", L * 0.5, 0.565, height - 0.28, L, 1.46, 0.44)
            continue
        count = max(1, round(L / 4.05))
        screen = lab and i == 11
        if screen:
            count = 4
            B("tjbPearl", L * 0.5, 0.18, 0, L, 0.4, height)
            B("tjbPearl", L * 0.5, 0.31, height + 2.25, L + 0.04, 0.7, 0.73)
            B("steel", L * 0.5, 0.22, height + 1.12, L, 0.065, 0.074)
            for r in range(5):
                B("tjbPearl", r * L / 4, 0.27, height - 0.1, 0.58, 0.65, 2.43)
            for r in range(24):
                B("steel", (r + 0.5) * L / 24, 0.22, height + 0.4, 0.046, 0.051, 0.74)
        for r in range(floors12):
            y = r * unit
            if not gray:
                B("tjbSill", L * 0.5, 0.02, y + unit - 0.09, L, 0.145, 0.082)
            for j in range(count):
                if gray and not screen and j != 0:
                    continue
                x = (j + 0.5) * L / count
                door = r == 0 and L >= 14 and j == count // 2
                w = min(3.5, (L / count) * 0.775)
                bay(
                    uv(*P, a, 0, 0.405) if screen else P,
                    a,
                    x,
                    y + (0.27 if door else 0.84),
                    w,
                    2.82 if door else 2.37,
                    5 if w > 2.6 else 3,
                    door,
                )
                if r > 0 and not gray and L > 10 and rng.random() < 0.37:
                    details(P, a, x + w * 0.34, y + 0.145)
                if door:
                    B("tjbGrey", x, 0.84, 3.26, w + 0.92, 1.82, 0.18)
                    B("stone", x, 0.45, 0.085, w + 0.7, 1.08, 0.18)
        if L > 12:
            for j in range(1, count, 3):
                B("tjbCoping", L * j / count, 0.124, 0.51, 0.083, 0.115, height - 0.21)

    if wing == "D":
        X, P, Q, L, F = _t8_front()
        a = facade(P, Q)[1]
        pitch = L / 5
        B = local(*P, a, b)
        # Six piers on a common diagonal, five bays. Two left spans are open cross-ties.
        for j in range(6):
            x = j * pitch
            if j <= 2:
                B("tjbPearl", x, -0.094, -0.45, 1.085, 0.641, 3.918)
                B("t8Shade", x, -0.094, -0.418, 1.157, 0.718, 1.004)
                B("tjbSill", x, -0.094, 0.568, 1.189, 0.752, 0.11)
            B("t8Beam", x, 0.0, 3.46, 1.28, 0.68, height - 2.93)
            B("tjbSill", x, 0.0, 3.31, 1.33, 0.73, 0.18)
            B("tjbSill", x, 0.0, height + 0.43, 1.32, 0.703, 0.13)
            for r in range(1, 5):
                B("tjbCoping", x, 0.343, r * unit + 0.04, 1.26, 0.015, 0.025)
                B("t8Slate", x, 0.354, r * unit - 0.18, 0.12, 0.041, 0.082)
        B("t8Beam", L * 0.5, -0.056, height - 0.21, L + 1.28, 0.53, 0.73)
        for j in range(6):
            B("tj12Frame", pitch * j, -0.316, 3.32, 1.39, 0.115, height - 2.93)
        for i in range(5):
            B("t8Slate", (i + 0.5) * pitch, -0.021, height - 0.303, pitch - 0.25, 0.46, 0.089)
        wall("tjbGlaze", F(5), corners[8], b + 0.38, b + height + 0.36)
        for r in range(1, 5):
            beam("steel", F(5), corners[8], b + unit * r, 0.084, 0.077)
        beam("t8Beam", F(5), corners[8], b + height + 0.315, 0.282, 0.285)
        for t12 in [0.46, 0.97]:
            xx12, zz12 = np.array(F(5)) * (1 - t12) + np.array(corners[8]) * t12
            box("steel", xx12, zz12, b + 0.24, 0.082, 0.084, height + 0.15)
        B("tjbCoping", L * 0.5, -0.064, height + 0.52, L + 1.38, 0.61, 0.107)
        back = [
            X(33.86, 11.25),
            X(39.04, 18.9),
            X(45.56, 18.85),
            X(51.37, 12.93),
            X(57.64, 12.93),
            X(63.84, 12.93),
        ]
        for j in range(1, 5):
            y = j * unit
            B("t8Beam", L * 0.5, -0.04, y - 0.14, L, 0.46, 0.58)
            for i in range(6):
                beam(
                    "t8Beam",
                    F(i),
                    back[i],
                    b + y - (0.583 if j == 2 and i < 2 else 0.093),
                    0.44,
                    0.50,
                )
        # Rear and side walls, opaque floors only under the occupied three bays.
        pad = _t8_blocks()[0]
        for j in (1, 2):
            cap("t8Tile", pad, b + j * unit)
            cap("tjbGrey", pad, b + j * unit - 0.23)
        wall("tjbPearl", F(2), back[2], b - 0.42, b + unit * 2)
        wall("tjbPearl", back[5], F(5), b - 0.42, b + unit * 2)
        B("tj12Shade", pitch * 3.5, -0.21, -0.48, pitch * 3, 0.32, unit + 0.46)
        B("t8Beam", pitch * 3.5, -0.18, unit - 0.06, pitch * 3, 0.27, unit + 0.24)
        for i in range(2, 5):
            x = (i + 0.5) * pitch
            bay(P, a, x, 0.63, pitch - 1.5, 2.32, 6)
            bay(P, a, x, unit + 0.66, pitch - 1.36, 2.64, 6)
            for k in range(1, 6):
                B("frame", x + (k - 3) * (pitch - 1.36) / 6, 0.101, unit + 0.66, 0.048, 0.121, 2.62)
        # Exposed weather strip under the four external condensing units.
        B("t8Oxide", 3.5 * pitch, 0.71, unit - 0.57, 3 * pitch + 1.35, 1.75, 0.19)
        B("t8Stone", 3.5 * pitch, 0.71, unit - 0.38, 3 * pitch + 1.35, 1.75, 0.076)
        for x in [2.93, 3.21, 3.78, 4.54]:
            details(uv(*P, a, 0, 0.454), a, pitch * x, unit - 0.27)
            B("t8Slate", pitch * x, 0.941, unit - 0.26, 0.59, 0.035, 0.37)
            for y in range(5):
                B("AC", pitch * x, 0.969, unit - 0.22 + y * 0.071, 0.56, 0.02, 0.017)
        for x in np.arange(2 * pitch - 0.46, L + 0.6, 0.26):
            B(
                "t8Shade",
                x,
                1.58,
                unit - 0.48 - rng.uniform(0, 0.08),
                rng.uniform(0.04, 0.15),
                0.019,
                rng.uniform(0.11, 0.21),
            )
        # Recessed terrace rail above occupied classrooms. S14 shows daylight behind the first bays.
        B("steel", 3.5 * pitch, -0.182, 2 * unit + 1.11, 3 * pitch, 0.051, 0.054)
        for i in range(2, 5):
            for x in np.linspace(i * pitch + 0.67, (i + 1) * pitch - 0.67, 24):
                B("steel", x, -0.18, unit * 2 + 0.3, 0.03, 0.035, 0.8)
        for p, q in [(F(2), back[2]), (back[5], F(5))]:
            beam("steel", p, q, b + unit * 2 + 1.11, 0.055, 0.065)
            for s in np.linspace(0.06, 0.94, 17):
                xx, zz = np.array(p) + (np.array(q) - p) * s
                box("steel", xx, zz, b + unit * 2, 0.04, 0.04, 1.09)
        for part in _t8_blocks()[:1]:
            data["blocks"].append(clean(part.exterior.coords))
            avoid.append(part)
        data["blocks"].append(clean(sh.Point(*F(1)).buffer(0.73, quad_segs=4).exterior.coords))
        # Above-grade projecting classroom fascia seen behind upper ties.
        U = X(45.68, 12.96)
        V = X(63.8, 12.96)
        T = local(*U, facade(U, V)[1], b)
        T("t8Beam", 9.06, 0.91, height - 2.01, 18.12, 1.91, 2.41)
        T("t8Shade", 9.06, 1.875, height - 2.1, 18.13, 0.105, 0.093)
        for x in [2.73, 8.42, 14.3]:
            T("t8Beam", x, 0.86, height - 4.42, 0.32, 1.82, 2.47)

        # The 111–113 s sequence shows a lower fan of treads, the broader landing
        # at the arc's doors, and a narrower run into the shaded entrance. Rebuild
        # the return, two flights and the occupied level in a single local frame.
        axis = facade(X(0, 0), X(1, 0))[1]
        G = local(*X(0, 0), axis, b)
        low = -0.61
        mid = unit
        top = unit * 2
        stair13 = [
            [22.4, 28.84, 29.30, 36.2, 24, b + low, b + mid],
            [23.39, 27.85, 18.88, 26.56, 24, b + mid, b + top],
        ]
        flat13 = [
            [22.4, 28.84, 26.56, 29.30, b + mid],
            [22.4, 33.23, 11.55, 18.88, b + top],
            [30.35, 45.13, 18.86, 22.18, b + top],
        ]
        data["tian13"] = {
            "axes": [*X(0, 0), math.cos(axis), math.sin(axis)],
            "stairs": stair13,
            "flats": flat13,
        }

        def stop13(u, v, j, k, r=0.218):
            sh13 = LineString([X(u, v), X(j, k)]).buffer(r, quad_segs=3)
            data["blocks"].append(clean(sh13.exterior.coords))

        def steel13(u, v, y, j, k, z, r=0.027, m="steel"):
            A = np.array(pt(X(u, v), b + y))
            C = np.array(pt(X(j, k), b + z))
            W = C - A
            W = W / np.linalg.norm(W)
            R = np.cross(W, [0, 1, 0] if abs(W[1]) < 0.9 else [1, 0, 0])
            R = R / np.linalg.norm(R)
            S = np.cross(W, R)
            ring13 = [r * (R * math.cos(a) + S * math.sin(a)) for a in np.arange(8) * math.pi / 4]
            for i, off in enumerate(ring13):
                prev = ring13[i - 1]
                face(m, A + prev, C + prev, C + off, A + off)
            for k13 in range(1, len(ring13) - 1):
                tri(m, A + ring13[0], A + ring13[k13], A + ring13[k13 + 1])
                tri(m, C + ring13[0], C + ring13[k13 + 1], C + ring13[k13])

        def railing13(u, v, j, k, h):
            stop13(u, v, j, k, 0.245)
            l = math.hypot(u - j, v - k)
            if l < 0.05:
                return
            beam("t13Stone", X(u, v), X(j, k), b + h, 0.155, 0.106)
            n = max(1, math.ceil(l / 1.12))
            for i in range(n * 6 + 1):
                f = i / (6 * n)
                x = u + (j - u) * f
                z = v + (k - v) * f
                G(
                    "steel",
                    x,
                    z,
                    h + 0.099,
                    0.045 if i % 6 == 0 else 0.018,
                    0.045 if i % 6 == 0 else 0.018,
                    1.018,
                )
            for r in [0.24, 0.92, 1.116]:
                steel13(u, v, h + r, j, k, h + r, 0.032 if r > 1 else 0.018)

        for idx13, (left, right, near, far, n, bot, high) in enumerate(stair13):
            base = bot - b
            rise = (high - bot) / n
            tread = (far - near) / n
            span = right - left
            center = (right + left) / 2
            # Continuous cheek walls with a sloping granite coping. The risers do not
            # extend to the ground as individual coplanar boxes.
            for xx, direction in [(left, -1), (right, 1)]:
                stop13(xx, near, xx, far, 0.216)
                for off in (-0.081, 0.081):
                    wall13 = lambda v, y: pt(X(xx + off, v), b + y)
                    face(
                        "tjbSill",
                        wall13(far, -1.13),
                        wall13(near, -1.13),
                        wall13(near, high - b + 0.13),
                        wall13(far, base + rise + 0.13),
                    )
                for slope13 in [0, 0.074]:

                    def edge13(dx, v, y):
                        return pt(X(xx + dx, v), b + y + 0.076 + slope13)

                    face(
                        "t8Shade",
                        edge13(-0.102, far, base + rise),
                        edge13(0.102, far, base + rise),
                        edge13(0.102, near, high - b),
                        edge13(-0.102, near, high - b),
                    )
                for dx in [-0.102, 0.102]:

                    def lip13(v, y):
                        return pt(X(xx + dx, v), b + y)

                    face(
                        "t13Stone",
                        lip13(far, base + rise + 0.076),
                        lip13(near, high - b + 0.076),
                        lip13(near, high - b + 0.15),
                        lip13(far, base + rise + 0.15),
                    )
                for v, y in [(near, high - b), (far, base + rise)]:
                    wall("tjbSill", X(xx - 0.083, v), X(xx + 0.083, v), b - 1.13, b + y + 0.15)
                for dh13 in [0.253, 0.76, 1.075]:
                    steel13(
                        xx,
                        far,
                        base + rise + dh13,
                        xx,
                        near,
                        high - b + dh13,
                        0.033 if dh13 > 1 else 0.018,
                    )
                for i in range(49):
                    v = far - i * tread * 0.5
                    y = base + rise * (1 + i * 23 / 48)
                    if i % 6 == 0:
                        disk("t8Slate", *X(xx, v), b + y + 0.14, 0.063, 0.035, 8)
                        steel13(xx, v, y + 0.15, xx, v, y + 1.075, 0.026)
                    else:
                        G("steel", xx, v, y + 0.25, 0.018, 0.018, 0.51)
            for i in range(n):
                y = base + rise * (i + 1)
                v = far - i * tread
                wall(
                    "t8Shade",
                    X(left + 0.071, v),
                    X(right - 0.071, v),
                    b + y - rise - 0.012,
                    b + y - 0.027,
                )
                G(
                    "t13Stone" if i % 4 else "t13Tile",
                    center,
                    v - tread * 0.5,
                    y - 0.037,
                    span - 0.144,
                    tread,
                    0.037,
                )
                G("tjbSill", center, v - 0.022, y - 0.027, span - 0.141, 0.067, 0.027)
                for d in (0.074, 0.108):
                    G("tj12Mud", center, v - d, y + 0.0015, span - 0.29, 0.014, 0.004)
                for j in range(1, 5):
                    if j >= 4 and idx13:
                        continue
                    G(
                        "t8Shade",
                        left + 0.065 + (span - 0.13) * j / (4 if idx13 else 5),
                        v - tread * 0.5,
                        y + 0.002,
                        0.011,
                        tread - 0.037,
                        0.003,
                    )
            wall("t13Stone", X(left, far), X(right, far), b - 1.12, bot)
        # Raised landing, broad threshold and side returns. No solids span the axes.
        G("tjbSill", 25.62, 27.93, -1.12, 6.44, 2.74, mid + 1.029)
        G("t13Tile", 25.62, 27.93, mid - 0.091, 6.44, 2.74, 0.091)
        for uu in np.arange(22.83, 28.82, 0.72):
            G("t8Shade", uu, 27.93, mid + 0.004, 0.012, 2.72, 0.007)
        for vv in np.arange(26.875, 29.27, 0.705):
            G("t8Shade", 25.62, vv, mid + 0.003, 6.38, 0.012, 0.005)
        railing13(28.84, 29.3, 28.84, 26.56, mid)
        railing13(28.84, 26.56, 27.85, 26.56, mid)
        railing13(22.4, 26.56, 23.39, 26.56, mid)
        # Enclose the narrow strip between the curved wing and the inner string.
        G("tjbPearl", 22.89, 22.72, -0.92, 0.98, 7.68, mid + 0.86)
        G("tjbSill", 22.89, 22.72, mid - 0.06, 0.98, 7.68, 0.06)
        stop13(22.4, 29.3, 22.4, 26.56)
        # Rounded return, straight wall toward the flight. The broad opening by
        # the landing has three stacked groups, followed by narrow pairs of lights.
        arc = [
            X(22.4 - 15.82 * math.cos(t), 11.25 + 18.05 * math.sin(t))
            for t in np.linspace(0, math.pi / 2, 28)
        ]
        wing13 = Polygon([*arc, X(22.4, 11.25)])
        for p13, q13 in zip(arc, arc[1:]):
            wall("tjbButter", p13, q13, b - 1.19, b + unit * 4 + 0.48)
            beam("tjbCoping", p13, q13, b + unit * 4 + 0.48, 0.193, 0.078)
            beam("t8Shade", p13, q13, b - 0.16, 0.16, 0.36)
            beam("tjbGrout", p13, q13, b + unit * 4 + 0.212, 0.041, 0.047)
        wall("tjbPearl", X(22.4, 29.3), X(22.4, 11.25), b - 1.08, b + unit * 4 + 0.48)
        G("tjbSill", 22.4, 20.275, unit * 4 + 0.48, 0.21, 18.05, 0.083)

        # Express the long straight wing in groups of narrow white casements.
        def group13(v, y, n, pitch13, hh, door=False):
            w = n * pitch13
            G("t8Slate", 22.423, v, y - 0.048, 0.092, w + 0.14, hh + 0.117)
            G("tjbSill", 22.475, v, y + hh + 0.049, 0.237, w + 0.255, 0.114)
            if not door:
                G("t13Stone", 22.493, v, y - 0.114, 0.295, w + 0.237, 0.109)
            G("tj12Bone", 22.471, v, y, 0.077, w + 0.043, hh)
            for k in range(n):
                vv = v + (k + 0.5 - n * 0.5) * pitch13
                G(
                    "tjbGlaze" if k % 3 != 1 else "t8Glaze",
                    22.516,
                    vv,
                    y + 0.043,
                    0.023,
                    pitch13 - 0.073,
                    hh - 0.1,
                )
                G("tj12Bone", 22.542, vv, y + hh * 0.74, 0.032, pitch13 - 0.03, 0.049)
                if door:
                    G("tj12Bone", 22.53, vv, y + 0.075, 0.034, pitch13 - 0.054, 0.13)
                    if k in (1, 2):
                        steel13(
                            22.586,
                            vv + (0.29 if k == 1 else -0.29),
                            y + 0.83,
                            22.586,
                            vv + (0.29 if k == 1 else -0.29),
                            y + 1.24,
                            0.014,
                        )

        group13(27.89, mid + 0.01, 4, 0.622, 2.69, True)
        for k in (2, 3):
            group13(27.86, k * unit + 0.75, 4, 0.64, 2.15)
        for k in (1, 2, 3):
            for jj, v in enumerate((25.33, 23.65, 21.92, 20.19, 18.46)):
                if k == 1 and jj > 1:
                    continue
                group13(v, k * unit + 1.07, 2, 0.334, 1.73)
            G("tjbSill", 22.42, 23.53, k * unit + 0.283, 0.109, 11.48, 0.082)
        cap("t13Tile", wing13, b + unit * 4)
        cap("tjbGrey", wing13, b + unit * 4 - 0.21)
        data["blocks"].append(clean(wing13.exterior.coords))
        avoid.append(wing13)
        # Weathering seams on walkable roofs.
        for tile, levels in [(pad, 2), (wing13, 4)]:
            for poly in sh.get_parts(tile.buffer(-0.03)):
                for p0, q0 in zip(poly.exterior.coords, list(poly.exterior.coords)[1:]):
                    beam("t8Oxide", p0, q0, b + unit * levels + 0.004, 0.066, 0.025)
            for x in np.arange(8, 66, 1.55):
                cut = LineString([X(x, 9), X(x, 31)]).intersection(tile.buffer(-0.055))
                for ln in sh.get_parts(cut):
                    if ln.length > 0.15:
                        beam(
                            "t8Shade",
                            ln.coords[0],
                            ln.coords[-1],
                            b + unit * levels + 0.008,
                            0.03,
                            0.022,
                        )
        for u in (7.32, 16.53, 23.12, 31.875):
            foot13 = unit * (3 if u > 22 else 4)
            G("t8Beam", u, 12.79, foot13, 0.265, 3.22, height - 1.761 - foot13)
        G("t8Beam", 20.2, 13.33, height - 1.79, 26.92, 4.1, 0.48)
        G("t8Slate", 20.2, 15.24, height - 1.33, 26.92, 0.096, 0.098)
        G("steel", 20.2, 15.25, height - 0.54, 26.92, 0.068, 0.06)
        for u in np.arange(6.9, 33.5, 0.21):
            G("steel", u, 15.25, height - 1.31, 0.032, 0.036, 0.78)

        # Portico and lobby, clear opening at the head of the flight. The exterior
        # rim is separate from the occupied slab. No full-rectangle door panels.
        G("tjbPearl", 27.815, 15.075, top - 0.39, 10.83, 7.61, 0.296)
        G("t13Tile", 27.815, 15.075, top - 0.094, 10.83, 7.61, 0.094)
        G("t8Shade", 27.815, 15.08, top - 0.414, 10.82, 7.6, 0.024)
        G("tjbPearl", 27.815, 14.635, 3 * unit - 0.365, 10.83, 6.77, 0.365)
        G("t13Ceil", 27.76, 14.497, 3 * unit - 0.373, 10.586, 5.74, 0.014)
        G("t13Stone", 27.815, 14.635, 3 * unit, 10.83, 6.77, 0.083)
        G("tjbSill", 27.815, 17.96, 3 * unit - 0.401, 10.94, 0.302, 0.48)
        G("tj12Shade", 27.815, 18.094, 3 * unit - 0.376, 10.93, 0.054, 0.084)
        for u in [22.66, 28.44, 32.83]:
            G("tjbPearl", u, 17.24, -0.86, 0.456, 0.614, 3 * unit + 0.558)
            G("t8Shade", u, 17.24, top + 0.012, 0.503, 0.638, 0.26)
            G("tjbSill", u, 17.24, top + 0.268, 0.526, 0.668, 0.055)
            G("t8Beam", u, 17.24, 3 * unit - 0.6, 0.647, 0.773, 0.29)
            stop13(u, 16.90, u, 17.57, 0.425)
        # Rail along the landing's edges and the short return by the right pier.
        railing13(22.40, 18.87, 23.39, 18.87, top)
        railing13(27.85, 18.87, 30.35, 18.87, top)
        railing13(33.23, 18.87, 33.23, 17.31, top)
        # The handrail behind the first two front spans turns toward the occupied
        # terrace. Allow walking around the corner all the way to the end rail.
        G("tjbPearl", 37.74, 20.53, top - 0.43, 14.78, 3.30, 0.348)
        G("t13Tile", 37.74, 20.53, top - 0.082, 14.78, 3.30, 0.082)
        G("t8Shade", 37.74, 22.181, top - 0.28, 14.78, 0.054, 0.046)
        G("t8Beam", 37.74, 21.965, top - 0.554, 14.68, 0.297, 0.146)
        for u in (30.64, 39.04, 44.88):
            G("t8Beam", u, 21.84, -0.907, 0.42, 0.482, top + 0.368)
            G("t8Shade", u, 21.84, -0.887, 0.54, 0.557, 1.49)
            G("tjbSill", u, 21.84, 0.582, 0.595, 0.59, 0.113)
        for u in np.arange(30.63, 45.02, 0.743):
            G("t8Shade", u, 20.545, top + 0.002, 0.012, 3.1, 0.006)
        for v in [19.29, 19.99, 20.69, 21.39]:
            G("t8Shade", 37.74, v, top + 0.002, 14.68, 0.013, 0.005)
        railing13(30.35, 18.87, 30.35, 22.18, top)
        railing13(30.35, 22.18, 45.13, 22.18, top)
        railing13(45.13, 22.18, 45.13, 19.05, top)
        stop13(33.23, 19.11, 45.11, 19.11, 0.308)
        stop13(22.4, 18.87, 22.4, 11.31, 0.3)
        stop13(33.15, 17.31, 33.15, 11.31, 0.36)
        stop13(22.4, 11.63, 33.16, 11.63, 0.3)
        G("t13Wall", 27.83, 11.53, top + 0.006, 10.71, 0.32, 3.471)
        G("t13Wall", 33.11, 14.42, top + 0.009, 0.255, 5.54, 3.445)
        G("t13Wall", 22.424, 14.42, top + 0.009, 0.064, 5.54, 3.445)
        G("t8Slate", 27.83, 11.706, top, 10.71, 0.085, 0.134)
        for u in [22.471, 32.935]:
            G("t8Slate", u, 14.40, top, 0.144, 5.51, 0.134)
            G("tj12Dust", u, 14.38, top + 0.148, 0.134, 5.50, 0.758)
            G("tjbSill", u, 14.40, top + 0.904, 0.161, 5.51, 0.049)
        # Wall mounted classroom doors with deep jambs and high transom windows.
        for u in [24.03, 31.49]:
            G("tj12Shade", u, 11.728, top + 0.023, 1.913, 0.189, 2.79)
            G("tj12Frame", u, 11.828, top + 0.023, 1.833, 0.05, 2.763)
            G("tjbGlaze", u, 11.856, top + 2.29, 1.74, 0.018, 0.458)
            for du in [-0.421, 0.421]:
                G("tj12Mud", u + du, 11.861, top + 0.054, 0.819, 0.036, 2.14)
                G("tj12Dust", u + du, 11.884, top + 0.102, 0.783, 0.024, 2.08)
                G("tj12Frame", u + du, 11.904, top + 1.27, 0.506, 0.029, 0.718)
                G("t8Glaze", u + du, 11.922, top + 1.307, 0.445, 0.014, 0.652)
                G("t8Slate", u + 0.25 * du, 11.93, top + 0.85, 0.069, 0.058, 0.189)
                G("steel", u + 0.343 * du, 11.966, top + 0.992, 0.142, 0.048, 0.031)
            G("t13Stone", u, 11.853, top + 0.003, 1.94, 0.488, 0.028)
        # Wainscot, notice case under glazing and simple building lettering.
        G("tj12Dust", 27.735, 11.728, top + 0.135, 5.5, 0.073, 0.761)
        G("tjbSill", 27.735, 11.743, top + 0.896, 5.5, 0.105, 0.062)
        G("t8Slate", 27.735, 11.77, top + 1.106, 3.447, 0.159, 1.127)
        G("tjbGlaze", 27.735, 11.853, top + 1.147, 3.367, 0.03, 1.044)
        for n13 in range(8):
            u = 26.344 + n13 * 0.395
            G("tj12Bone" if n13 % 3 else "tj12Panel", u, 11.874, top + 1.405, 0.333, 0.015, 0.544)
            for row in range(5):
                G(
                    "tj12Grey" if row else "tj12Slate",
                    u,
                    11.887,
                    top + 1.883 - row * 0.067,
                    0.207 if row == 0 else 0.26,
                    0.013,
                    0.02 if row == 0 else 0.008,
                )
        G("tj12Frame", 27.735, 11.897, top + 1.13, 0.038, 0.033, 1.079)
        lettering("进德楼", "tjbBronze", *X(27.735, 11.805), axis, b + top + 2.651, 0.437, 0.499)
        # Light-coloured structural returns and fixed sidelights outside the
        # unobstructed 4.1 m central aperture. Shaded upper clerestory.
        for a13, b13 in [(22.87, 23.47), (27.77, 28.24), (28.63, 32.7)]:
            x13 = (a13 + b13) / 2
            span13 = b13 - a13
            stop13(a13, 17.22, b13, 17.22, 0.218)
            G("tj12Frame", x13, 17.22, top + 0.003, span13, 0.125, 2.879)
            n = max(1, round(span13 / 0.797))
            for i in range(n):
                u = a13 + span13 * (i + 0.5) / n
                G(
                    "tjbGlaze" if i % 2 else "t8Glaze",
                    u,
                    17.22,
                    top + 0.111,
                    span13 / n - 0.054,
                    0.159,
                    2.682,
                )
            for h13 in [0.132, 0.989, 2.29]:
                G("tj12Frame", x13, 17.22, top + h13, span13, 0.183, 0.058)
            G("tjbSill", x13, 17.22, top + 0.036, span13, 0.267, 0.109)
        for u in [23.45, 27.79]:
            G("tj12Frame", u, 17.22, top, 0.106, 0.206, 2.83)
            G("tj12Shade", u, 17.228, top, 0.07, 0.222, 2.816)
        G("tj12Shade", 25.62, 17.22, top + 2.707, 4.288, 0.171, 0.095)
        G("tjbPearl", 27.751, 17.22, top + 2.799, 10.37, 0.334, 0.61)
        G("t8Slate", 25.62, 17.417, top + 2.831, 1.657, 0.067, 0.366)
        lettering("进德楼", "tj12Bone", *X(25.62, 17.465), axis, b + top + 3.018, 0.289, 0.357)
        G("t13Stone", 25.62, 17.22, top + 0.003, 4.21, 0.453, 0.019)
        # Ceiling battens, fluorescent fittings, trim and regularly spaced tiles.
        for u in np.arange(22.87, 33.01, 0.6):
            G("tjbCoping", u, 14.373, 3 * unit - 0.38, 0.016, 5.64, 0.021)
        for v in np.arange(11.83, 17.15, 0.6):
            G("tjbCoping", 27.71, v, 3 * unit - 0.381, 10.6, 0.016, 0.023)
        for u in [24.36, 27.77, 31.21]:
            for v in [13.08, 15.71]:
                G("tj12Shade", u, v, 3 * unit - 0.476, 1.334, 0.411, 0.102)
                G("tjbSill", u, v, 3 * unit - 0.494, 1.314, 0.393, 0.082)
                for d13 in [-0.098, 0.098]:
                    G("t13Light", u, v + d13, 3 * unit - 0.529, 1.216, 0.084, 0.048)
        G("t8Slate", 27.73, 12.119, top + 0.003, 10.44, 0.164, 0.008)
        for u in (22.723, 32.674):
            G("t8Slate", u, 14.648, top + 0.003, 0.146, 5.206, 0.008)
        for v in np.arange(11.729, 18.85, 0.725):
            G("t8Shade", 27.76, v, top + 0.002, 10.493, 0.011, 0.005)
        for u in np.arange(22.78, 33.18, 0.725):
            G("t8Shade", u, 15.32, top + 0.002, 0.011, 7.02, 0.005)
        # Exterior covered end under the hall. Restrict the nonwalkable plinth.
        G("tjbSill", 27.833, 15.355, -0.817, 10.66, 6.987, top + 0.418)
        for u in np.arange(23.6, 33.0, 2.18):
            G("t8Shade", u, 18.896, mid + 0.66, 1.564, 0.087, 1.94)
            G("tjbGlaze", u, 18.948, mid + 0.731, 1.44, 0.042, 1.798)
            G("tjbSill", u, 18.998, mid + 2.124, 1.493, 0.045, 0.046)
            G("tjbSill", u, 18.998, mid + 0.707, 0.046, 0.045, 1.85)
        stop13(32.8, 28.22, 32.8, 28.32, 0.788)
    # Opaque parapet and one off-axis stair headhouse, sited within the roof.
    P, Q = corners[0:2]
    if wing in ("B", "C"):
        a = atan2(Q[1] - P[1], Q[0] - P[0])
        B = local(*P, a, b + height)
        B("tjbLink", 4, -5, 0, 5.7, 4.9, 2.16)
        B("tjbCoping", 4, -5, 2.16, 6.06, 5.24, 0.17)

    if wing == "A":
        # The rear annex seen behind the roof and in the northwestern campus bird's-eye photograph.
        # Low powder-coated metal awnings, split around a central concrete spine.
        ax12 = -0.65
        H12 = local(*corners[3], ax12, b + height)

        def pp12(u, v, h):
            return pt(uv(*corners[3], ax12, u, v), b + height + h)

        def saddle(u, v, w, d, lift, tone, angle):
            # mono-pitch sheet, folded edge and individual 0.6 m standing seams
            def roof12(x, z, dy=0):
                return pp12(u + x, v + z, lift + 0.078 * angle * z + dy)

            colour = "tj12Slate" if tone == "tj12Blue" else "t8Shade"
            for x in [-w * 0.5 + 0.36, 0, w * 0.5 - 0.36]:
                for z in (-d * 0.5 + 0.36, d * 0.5 - 0.36):
                    H12(
                        "t8Slate",
                        u + x,
                        v + z,
                        0.04,
                        0.093,
                        0.093,
                        lift + 0.078 * angle * z - 0.047,
                    )
                face(
                    "tj12Shade",
                    roof12(x, -d * 0.5),
                    roof12(x, d * 0.5),
                    roof12(x, d * 0.5, -0.165),
                    roof12(x, -d * 0.5, -0.165),
                )
            for z in (-d * 0.5, d * 0.5):
                face(
                    colour,
                    roof12(-w * 0.5, z),
                    roof12(w * 0.5, z),
                    roof12(w * 0.5, z, -0.159),
                    roof12(-w * 0.5, z, -0.159),
                )
            for x in (-w * 0.5, w * 0.5):
                face(
                    colour,
                    roof12(x, -d * 0.5),
                    roof12(x, d * 0.5),
                    roof12(x, d * 0.5, -0.152),
                    roof12(x, -d * 0.5, -0.152),
                )
            face(
                tone,
                roof12(-w * 0.5, -d * 0.5),
                roof12(w * 0.5, -d * 0.5),
                roof12(w * 0.5, d * 0.5),
                roof12(-w * 0.5, d * 0.5),
            )
            for x in np.arange(-w * 0.5 + 0.23, w * 0.5, 0.578):
                face(
                    colour,
                    roof12(x, -d * 0.5, 0.019),
                    roof12(x + 0.039, -d * 0.5, 0.019),
                    roof12(x + 0.039, d * 0.5, 0.019),
                    roof12(x, d * 0.5, 0.019),
                )

        for u, w in [(-42.4, 11.5), (-57.5, 15.5), (-75.8, 17.3)]:
            saddle(u, -5.59, w, 10.87, 1.83, "tj12Blue", -1)
        saddle(-43.53, -13.60, 13.8, 4.65, 1.49, "tj12Blue", 1)
        saddle(-59.8, -17.05, 16.13, 9.52, 1.42, "tj12Tan", 1)
        saddle(-78.47, -16.76, 15.42, 9.88, 1.39, "tj12Zinc", 1)
        for u in [-12.53, -23.44]:
            H12("t8Shade", u, -8.11, 0.062, 2.66, 2.07, 0.19)
            for z in [-8.62, -7.6]:
                H12("AC", u, z, 0.265, 1.86, 0.94, 0.547)
                for offset in [-0.39, 0.39]:
                    disk(
                        "tj12Dark",
                        *uv(*corners[3], ax12, u + offset, z),
                        b + height + 0.81,
                        0.324,
                        0.039,
                        16,
                    )
                    for v in [-0.19, -0.09, 0.01, 0.11, 0.21]:
                        H12("tj12Zinc", u + offset, z + v, 0.852, 0.52, 0.028, 0.019)


extra_palette.update(
    v8Rust="bf614d", v8Render="e9e7de", v8Roof="b9634b", v8Cool="85bfc3", v8Ledge="c9c5be"
)
