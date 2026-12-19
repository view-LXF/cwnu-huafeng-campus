def meal_third(pg, y):
    T = meal_T
    offset8 = {key: len(arr) for key, arr in mesh.items()}
    top = y + 2.05
    B = local(-394.6, 4.5, meal_angle, top)

    def P(u, v, h):
        return pt(T(u, v), top + h)

    # Tiled apron, three stair flights and cut-back raised planting beds.
    scatter = random.Random(86735)
    B("mlgranite", 0, 2, -2.35, 84, 58, 0.0 + 2.35)
    for i in range(-20, 21):
        B("ash", i * 2, 26.65, 0.013, 0.028, 8.6, 0.018)
    for v in [23, 25, 27, 29]:
        B("ash", 0, v, 0.012, 83.96, 0.031, 0.015)
    for u in [-24, 0, 24]:
        for j in range(12):
            B("mlgranite", u, 31.19 + 0.383 * j, -2.06, 10.8, 0.384, 2.06 - 0.153 * (j + 1))
            B("ash", u, 31.37 + 0.383 * j, -0.153 * (j + 1) - 0.038, 10.8, 0.041, 0.038)
    for u, w in [(-35.7, 12.6), (-12, 13.2), (12, 13.2), (35.7, 12.6)]:
        for j in range(9):
            B("stonebase", u, 31.255 + j * 0.51, -2.08, w, 0.51, 2.03 - 0.188 * j)
            B("lawn", u, 31.255 + j * 0.51, -0.052 - 0.188 * j, w - 0.32, 0.50, 0.155)
            # The slope in the aerial is one dense green strip with exposed
            # concrete stair cheeks. Avoid importing the red-flowering prefab.
            count = round(w / 0.64)
            for i in range(count):
                q = (
                    u
                    + (i + 0.5 - count * 0.5) * (w - 0.82) / count
                    + scatter.uniform(-0.103, 0.103)
                )
                r = 31.255 + j * 0.482 + scatter.uniform(-0.07, 0.07)
                level = top + 0.06 - 0.188 * j
                rad = scatter.uniform(0.38, 0.50)
                m = scatter.choice(["mlLeaf", "mlLeaf", "mlLeaf2", "mlLeaf3"])
                height8 = scatter.uniform(0.34, 0.50)
                phase8 = scatter.random() * 6.28

                def tuft8(k, band):
                    phi = k * pi / 3.0 + phase8
                    dk = (
                        rad
                        * (1.0 + 0.16 * sin(phase8 + k * 5))
                        * (1.0 if band == 0 else 0.78 if band == 1 else 0.33)
                    )
                    dh = (
                        -0.19 if band == 0 else height8 * 0.42 if band == 1 else height8 * 0.91
                    ) + 0.06 * sin(3 * phase8 + k * 4)
                    return pt(T(q + dk * cos(phi), r + 0.84 * dk * sin(phi)), level + dh)

                for k8 in range(6):
                    a8 = tuft8(k8, 0)
                    b8 = tuft8(k8 + 1, 0)
                    c8 = tuft8(k8 + 1, 1)
                    d8 = tuft8(k8, 1)
                    face("mlLeaf3", a8, b8, c8, d8)
                    face(m, d8, c8, tuft8(k8 + 1, 2), tuft8(k8, 2))
                    tri(m, tuft8(k8, 2), tuft8(k8 + 1, 2), pt(T(q, r), level + height8))
                tree(*T(q, r), scatter.uniform(0.74, 0.97), 0, level - 0.04)

    extra_palette.update(
        mltile="e47039",
        mlsoff="eeeae0",
        mlgranite="cfcac0",
        m8Rust="b7562e",
        m8Bronze="302e2d",
        m8Shade="446775",
        m8Sky="5987aa",
        m8Blue="3c6982",
        m8Clear="74949e",
        m8Clay="ad7463",
        m8Walk="cbbda8",
        m8Turf="65773c",
        m8Rock="b2a89d",
        m8DarkRock="86796c",
        m8Trim="ada698",
    )
    # The orange return is about 22% of the width on the first undisturbed frame.
    B("mlsoff", 0, -4.5, 0.01, 67.95, 35.11, 9.54)
    B("mlsoff", -3.2, 15.52, 0.01, 61.52, 5.02, 9.54)
    B("mlshadow", -4.0, 19.64, 0.012, 59.63, 3.2, 9.12)
    B("mltile", -26.85, 17.93, 4.24, 15.21, 12.18, 5.375)
    for k in range(1, 10):
        B("m8Rust", -34.45 + 1.52 * k, 24.027, 4.3, 0.017, 0.02, 5.30)
    for k in range(1, 5):
        B("m8Rust", -26.85, 24.028, 4.25 + k * 1.081, 15.14, 0.023, 0.015)
    B("mllip", -26.85, 24.02, 4.23, 15.22, 0.074, 0.095)
    B("mlsoff", -17.88, 22.55, 4.24, 2.76, 2.86, 5.37)
    # Two rows of glass. Blue panels form groups on the upper floor. Recessed steel
    # lattice is set proud of the windows, with dark vertical fins around the doors.
    for floor in (0, 1):
        h = 0.06 + 4.85 * floor
        n = 30 if floor else 40
        x0 = -16.49 if floor else -33.75
        pitch = (25.86 - x0) / n
        for i in range(n):
            u = x0 + (i + 0.5) * pitch
            B("mlwindow" if floor else "m8Shade", u, 21.29, h, pitch - 0.02, 0.06, 4.13)
            if floor:
                if i in (1, 2, 6, 7, 9, 15, 16, 20, 21, 22, 26, 27, 28):
                    B(
                        ("m8Blue", "m8Sky", "mlTint")[i % 3],
                        u,
                        21.331,
                        h + 0.32,
                        pitch - 0.06,
                        0.017,
                        1.34,
                    )
                if i in (3, 8, 14, 19, 24, 29):
                    B("m8Clear", u, 21.342, h, pitch * 0.82, 0.025, 4.02)
                B("mlsteel", u, 21.36, h + 1.65, pitch, 0.086, 0.063)
            else:
                B("m8Clear", u, 21.326, h + 0.7, pitch - 0.04, 0.008, 0.095)
                B("mlsteel", u, 21.355, h + 0.095, pitch - 0.04, 0.066, 0.094)
                if i % 6 in (0, 1):
                    B(
                        "lyrail",
                        u + (0.51 if i % 6 == 0 else -0.51),
                        21.45,
                        h + 0.83,
                        0.045,
                        0.063,
                        0.86,
                    )
                if i % 9 in (3, 4):
                    B("m8Clear", u, 21.325, h + 2.78, pitch - 0.03, 0.005, 1.26)
            B("mlsteel", u - pitch * 0.5, 21.36, h, 0.061, 0.138, 4.19)
        for hh in (0, 2.74, 4.08):
            B("mlsteel", (25.86 + x0) * 0.5, 21.36, h + hh, 25.86 - x0, 0.12, 0.075)
    for u, w, n in [(-23.65, 2.6, 12), (-10.85, 3.44, 15), (10.31, 3.3, 15), (24.42, 2.15, 10)]:
        for j in range(n):
            B("m8Bronze", u + (j - (n - 1) * 0.5) * w / n, 21.594, 0.06, 0.109, 0.471, 4.16)
    for v in [16.19, 21.59]:
        disk("mlsoff", *T(33.18, v), top, 0.448, 9.24, 24)
        disk("mlgranite", *T(33.18, v), top, 0.468, 0.166, 24)
    B("mlsoff", 3.55, 22.18, 4.28, 45.62, 2.9, 0.45)
    for i in range(12):
        B("mlsteel", -18.9 + i * 3.78, 22.34, 4.262, 0.026, 2.48, 0.025)
        B("mlgranite", -17.2 + i * 3.78, 22.52, 4.248, 0.72, 0.26, 0.036)
        B("glow", -17.2 + i * 3.78, 22.52, 4.241, 0.62, 0.17, 0.012)
    B("mltile", 3.55, 23.65, 4.24, 45.69, 0.12, 0.23)
    B("mlsoff", 3.55, 21.88, 4.52, 45.62, 0.27, 0.85)
    B("mlsoff", 3.55, 22.5, 4.55, 45.61, 2.21, 0.21)
    # Right bay is a columned exterior stair. Side cheeks, landing and back wall.
    B("mlsoff", 27.39, 17.5, 4.31, 3.0, 8.92, 0.54)
    B("mlsoff", 27.35, 13.24, 0.01, 3.12, 0.3, 4.3)
    B("mlshadow", 27.35, 13.44, 0.08, 2.77, 0.093, 2.9)
    meal_ribbon("mlsoff", lambda q, r, t: P(r, q, t), 22, 13.2, 29.38, 0, 4.71, 0.23, 0.88)
    B("riser", 29.38, 17.6, 0, 0.23, 8.8, 0.13)
    B("mlsoff", -32.9, 21.64, 0.03, 1.02, 0.62, 4.21)
    B("mlsoff", -29.92, 21.64, 0.03, 0.84, 0.64, 4.21)
    B("mlsoff", 0, 0.9, 9.23, 68.8, 45.91, 0.42)
    B("mltile", 0, 23.88, 9.59, 68.92, 0.21, 0.5)
    B("mllip", 0, 23.98, 10.08, 68.96, 0.16, 0.064)
    B("roofmetal", 0, 0.55, 9.65, 68.19, 45.85, 0.105)
    for u in range(-32, 33, 4):
        B("ash", u, 0, 9.76, 0.039, 44, 0.03)
    for v in range(-20, 23, 4):
        B("ash", 0, v, 9.76, 68, 0.036, 0.034)
    # Rear service stair heads flank seven open rooftop bays.
    for sg in (-1, 1):
        B("mltile", sg * 29.3, -14.9, 9.75, 9.1, 7.34, 3.79)
        B("mlshadow", sg * 30, -11.21, 9.78, 1.5, 0.059, 2.36)
        B("ash", sg * 29.3, -14.9, 13.54, 9.23, 7.46, 0.14)
        B("mltile", sg * 34.1, 0.58, 9.65, 0.29, 46.24, 0.45)
    B("mltile", 0, -11.42, 12.87, 50, 0.5, 0.68)
    B("mltile", 0, -18.22, 12.87, 50, 0.5, 0.68)
    for i in range(8):
        for v in [-11.42, -18.22]:
            B("mltile", -24.5 + i * 7, v, 9.73, 0.64, 0.49, 3.23)
    for i in range(63):
        B("mlsoff", -24 + i * 0.78, -14.81, 13.36, 0.15, 6.5, 0.2)
    for sg in (-1, 1):
        X = local(*T(34 * sg, 0), meal_angle + sg * pi / 2, top)
        for floor in [0, 1]:
            for j in range(7):
                u = (-17.8 + j * 4.62) * sg
                X("mlwindow", u, -0.033, 0.93 + floor * 4.8, 3.57, 0.095, 2.9)
                for du in [-0.89, 0, 0.89]:
                    X("mlsteel", u + du, -0.104, 0.94 + floor * 4.8, 0.05, 0.066, 2.87)
                X("mlsteel", u, -0.104, 3.14 + floor * 4.8, 3.58, 0.057, 0.055)
        B("mltile", sg * 33.89, -17.4, 4.28, 1.1, 9.87, 5.38)
        for v in [-21.7, -19.5, -17.3, -15.1, -12.9]:
            B("m8Rust", sg * 34.445, v, 4.29, 0.016, 0.014, 5.36)
        if sg == 1:
            B("mlwindow", 31.1, 13.09, 4.81, 3.11, 0.08, 3.58)
        for i in range(29 if sg == 1 else 0):
            B("riser", sg * 31.1, 21.9 - i * 0.31, 0.012, 3.18, 0.315, 0.166 * (i + 1))
        # Side stair and roof handrails
        for u in [29.54, 32.66] if sg == 1 else []:
            meal_ribbon("lyrail", lambda q, r, t: P(sg * r, q, t), 22, 13.2, u, 1, 5.77, 0.07, 0.06)
            for i in range(8):
                B("lyrail", sg * u, 21.9 - i * 1.24, 0.16 + 0.664 * i, 0.055, 0.055, 1.03)
        for i in range(16):
            B("lyrail", sg * 33.77, -20.85 + 2.8 * i, 9.99, 0.046, 0.046, 0.86)
        for h in [10.27, 10.52, 10.8]:
            B("lyrail", sg * 33.77, 0.3, h, 0.052, 42.5, 0.052)
    B("mlsoff", 0, -22.04, 9.7, 68, 0.22, 0.45)
    # Back elevation, not covered in the source flyby.
    for k0 in range(2):
        for i in range(15):
            u = -30.1 + i * 4.3

            h11 = 1.47 + 4.7 * k0
            B(
                ("mlwindow", "w11Blue", "w11Pane", "w10Smoky")[(7 * i + 3 * k0 + i // 3) % 4],
                u,
                -22.071,
                h11,
                3.12,
                0.083,
                2.34,
            )
            for c11 in (-1.56, -0.781, 0, 0.781, 1.56):
                B("frame", u + c11, -22.132, h11, 0.052, 0.051, 2.34)
            B("frame", u, -22.137, h11 + 1.662, 3.16, 0.059, 0.061)
            B("m8Trim", u, -22.208, h11 - 0.076, 3.36, 0.38, 0.102)
            if i in (0, 5, 10, 14):
                B("m8Trim", u - 1.85, -22.177, k0 * 4.7, 0.119, 0.145, 4.81)

    # Triangular landing cheek, tied into each tread.
    for i in range(29):
        B("mlsoff", 29.38, 21.9 - i * 0.31, 0.012, 0.224, 0.315, 0.166 * (i + 1))
    # Refit the lintel and roof to the silhouette, preserving the stair pitch below grade.
    for mat, arr in mesh.items():
        for i in range(offset8.get(mat, 0), len(arr)):
            x, yy, z = arr[i]
            hh = yy - top
            if hh > 0:
                rise = min(hh, 4.24) * 0.17 + max(0.0, min(5.85, hh - 4.24)) * 0.133
                if hh > 10.09:
                    rise -= min(3.45, hh - 10.09) * 0.17
                arr[i] = (x, yy + rise, z)
    # Close the stair cheeks and tie the upper curtain return into the piers.
    B("mlsoff", 27.82, 15.98, 5.641, 3.48, 1.96, 0.102)
    B("mlsoff", 26.03, 17.61, 5.54, 0.25, 8.72, 5.22)
    B("mlsoff", 27.2, 18.62, 10.58, 2.58, 5.59, 0.21)
    B("mlshadow", 27.58, 13.14, 5.63, 2.67, 0.15, 4.33)
    B("mlwindow", 27.58, 13.23, 5.81, 2.35, 0.058, 3.42)
    B("mlsteel", 27.58, 13.28, 5.81, 0.071, 0.07, 3.42)
    # Roof ventilation points and weathering. Avoid mirroring the left-hand tile return onto the roof.
    for u in (-28.0, -20.0, -12.0, -4.0, 4.0, 12.0, 20.0, 28.0):
        for v in (-7.7, 9.1, 21.35):
            x, z = T(u, v)
            disk("lyrail", x, z, top + 11.212, 0.072, 0.61, 10)
            disk("mlsoff", x, z, top + 11.812, 0.109, 0.07, 10)
    for u in range(-31, 33, 3):
        B("m8Trim", u, 0.12, 11.248, 0.037, 43.71, 0.018)
    # Drains and grading marks on the upper apron.
    for u in (-28.5, -10.0, 6.6, 23.8, 35.8):
        for v in (25.55, 29.43):
            B("mlsteel", u, v, 0.028, 0.52, 0.336, 0.016)
            for j in range(8):
                B("ash", u - 0.224 + 0.064 * j, v, 0.044, 0.024, 0.337, 0.009)
    for u in (-12, 12):
        B("m8Trim", u, 26.86, 0.008, 0.092, 7.73, 0.037)
    # Rounded planted island visible in the last 2 seconds. The side apron ends
    # where the walking surface changes height, within the 42 m walkable strip.
    pad = Polygon(
        [
            T(u, v)
            for u, v in [
                (35.04, 13.18),
                (39.22, 12.47),
                (40.3, 17.43),
                (40.07, 27.67),
                (36.64, 27.23),
                (35.1, 24.13),
            ]
        ]
    ).buffer(1.1, quad_segs=5)
    data["blocks"].append(clean(pad.exterior.coords))
    cap("m8Turf", pad, top + 0.143)
    outer = pad.buffer(0.19, quad_segs=4)
    cap("mlsoff", outer.difference(pad), top + 0.197)
    for q in (pad, outer):
        ring8 = list(q.exterior.coords)
        for a, b in zip(ring8, ring8[1:]):
            wall("m8Trim", a, b, top, top + 0.197)
    for u, v, w in [
        (36.12, 24.05, 0.86),
        (37.65, 24.65, 0.51),
        (38.63, 23.31, 0.33),
        (36.24, 18.71, 0.37),
    ]:

        def rock(i, f, h):
            return P(u + w * f * cos(i * pi / 4), v + w * f * 0.74 * sin(i * pi / 4), h)

        for i in range(8):
            a = rock(i, 1, 0.1)
            b = rock(i + 1, 1, 0.1)
            c = rock(i + 1, 0.56, w * 0.78 + 0.12 + 0.07 * sin(i + 1))
            d = rock(i, 0.56, w * 0.78 + 0.12 + 0.07 * sin(i))
            face("m8Rock" if i % 3 else "m8DarkRock", a, b, c, d)
            tri("m8Rock", d, c, P(u, v, 0.12 + w * 0.87))
    for i in range(90):
        u = scatter.uniform(34.81, 40.49)
        v = scatter.uniform(12.0, 28.1)
        if not pad.buffer(-0.44).contains(sh.Point(T(u, v))):
            continue
        disk(
            scatter.choice(["m8Turf", "mlLeaf2", "mlLeaf3"]),
            *T(u, v),
            top + 0.14,
            scatter.uniform(0.2, 0.42),
            scatter.uniform(0.05, 0.24),
            6,
        )

    # The road is buff concrete with a red strip at the bottom of the stairs.
    def pavement(m, u0, u1, v0, v1, r):
        def G(u, v):
            x, z = T(u, v)
            return x, H(x, z) + r, z

        for i in np.arange(u0, u1, 1.4):
            for j in np.arange(v0, v1, 1.3):
                c = min(i + 1.4, u1)
                d = min(j + 1.3, v1)
                face(m, G(i, j), G(c, j), G(c, d), G(i, d))

    pavement("m8Walk", -42.0, 42.0, 35.66, 44.07, 0.193)
    pavement("m8Clay", -42.0, 42.0, 35.76, 36.67, 0.204)
    # Three curved, pale lamp poles on the far side of the road.
    for u in (-16.0, 7.1, 29.0):
        v = 47.05
        x, z = T(u, v)
        h0 = H(x, z)
        disk("mlsoff", x, z, h0 - 0.07, 0.075, 4.49, 12)
        disk("lyrail", x, z, h0, 0.15, 0.37, 12)
        A = local(x, z, meal_angle, h0)
        for i in range(8):
            a = i * pi / 16
            b = (i + 1) * pi / 16
            for j in range(8):

                def point8(t, q):
                    ang = 2 * pi * q / 8
                    rad = 0.82 + 0.059 * cos(ang)
                    return pt(
                        T(u + 0.059 * sin(ang), v - 0.82 + rad * cos(t)), h0 + 4.42 + rad * sin(t)
                    )

                face("mlsoff", point8(a, j), point8(b, j), point8(b, j + 1), point8(a, j + 1))
        A("mlsoff", 0, -1.02, 5.182, 0.235, 0.57, 0.114)
        A("glow", 0, -1.05, 5.177, 0.196, 0.486, 0.023)
        data.setdefault("lamps", []).append(list(pt(T(u, v - 1.05), h0 + 5.17)))
    for u in range(-40, 41, 4):
        pavement("m8Trim", u - 0.018, u + 0.018, 36.68, 44.07, 0.205)

    # The shaded wings front the same road as the dining hall. Keep the
    # main bend buff through to the north side of the sports ground.
    bend = LineString(next(ps for ps, w, n in data["roads"] if n == "灯塔路"))
    from shapely.ops import substring as _arc9

    road9 = _arc9(bend, bend.project(sh.Point(T(42.0, 41))), bend.project(sh.Point(-321.0, 76.0)))
    for w9, key9, dy9 in [(4.09, "m8Walk", 0.192)]:
        slab9 = road9.buffer(w9, quad_segs=7, cap_style=2)
        cap(key9, slab9, y + dy9)
    # Curve the exposed edge inboard. The horizontal belt is visible between
    # the raised garden and the road. End the clay border at the walking link.
    inner9 = road9.offset_curve(-4.51, quad_segs=8)
    cap("m8Clay", inner9.buffer(0.43, quad_segs=6, cap_style=2), y + 0.214)
    inner9a = LineString(
        [
            T(42, 36.4),
            T(50, 36.4),
            (-445.3, 43.3),
            (-445.64, 48.12),
            (-444.8, 52.4),
            (-442.5, 56.57),
            (-439.14, 58.36),
            (-435.7, 59.4),
            (-399.2, 62.96),
            (-379.55, 64.4),
        ]
    )
    poly9 = Polygon([T(42, 31), T(50, 31), T(50, -26.9), *list(inner9a.coords)[::-1]]).buffer(0)
    cap("mlgranite", poly9, y + 0.161)
    # Return pavement down the right side to the corner. This local sloped
    # transition follows the apron, keeping the stairs on the main frontage.
    for j in range(8):

        def Q(u, v):
            return P(u, v, -0.2375 * (u - 42))

        face("mlgranite", Q(42 + j, -27), Q(43 + j, -27), Q(43 + j, 31), Q(42 + j, 31))
        for z9 in (-27.0, 31.0):
            face("m8Trim", Q(42 + j, z9), Q(43 + j, z9), P(43 + j, z9, -2.15), P(42 + j, z9, -2.15))
    for v in range(-26, 31, 2):
        face(
            "m8Trim",
            P(42, v, 0.009),
            P(50, v, -1.891),
            P(50, v + 0.026, -1.891),
            P(42, v + 0.026, 0.009),
        )
    avoid.append(Polygon([T(u, v) for u, v in ((-42, -27), (42, -27), (42, 36), (-42, 36))]))
