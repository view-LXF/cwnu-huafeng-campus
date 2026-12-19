def _dorm7(k, pg, base, n):
    num = (13, 12, 11, 14, 15, 16, 19, 18, 17)[int(k) - 551178472]
    ends = {13: 7, 12: 4, 11: 4, 14: 5, 15: 5, 16: 7, 19: 5, 18: 5, 17: 6}
    # Exterior is clockwise, +v looks toward pavement. Start on western gable.
    C = list(sh.orient_polygons(pg, exterior_cw=True).exterior.coords)[:-1]
    if num == 19:
        C = C[-1:] + C[:-1]
    C.append(C[0])
    right = ends[num]
    rng = random.Random(100000 + num)
    unit = 3.15
    storey = 3.64
    top = storey + unit * (n - 1)
    south = LineString(C[1 : right + 1])
    north = LineString(list(reversed(C[right + 1 :])))

    # Preserve every break in the ground polygon. Opposite arc segments have unequal lengths.
    def knots(ls):
        return [ls.project(sh.Point(t)) / ls.length for t in ls.coords]

    cuts = sorted(set([0.0, 1.0, *knots(south), *knots(north)]))

    def point6(ls, s):
        return ls.interpolate(s, normalized=True).coords[0]

    def roof(s, v, hi=0):
        A = point6(south, s)
        B = point6(north, s)
        return (
            A[0] + (B[0] - A[0]) * v,
            base + top + 0.08 + 1.93 * (1.0 - abs(v - 0.5) * 2) + hi,
            A[1] + (B[1] - A[1]) * v,
        )

    for t0, t1 in zip(cuts, cuts[1:]):
        if t1 - t0 < 0.0005:
            continue
        N = max(1, round((t1 - t0) * (south.length + north.length) / 1.72))
        for i in range(N):
            a0 = t0 + (t1 - t0) * i / N
            a1 = t0 + (t1 - t0) * (i + 1) / N
            ridge = min(0.001, a1 - a0) * 0.30
            for lo, hi in [(-0.031, 0.5), (0.5, 1.031)]:

                def cell(m, u, v, k0, k1, lift=0):
                    face(
                        m,
                        roof(u, k0, lift),
                        roof(v, k0, lift),
                        roof(v, k1, lift),
                        roof(u, k1, lift),
                    )

                mat = "d7Roof" if rng.random() > 0.065 else "xsky"
                # Visible local bleaching on #13, with denser marks on #16 across the lane.
                bleached = (num == 13 and 0.58 < a0 < 0.84) or (num == 16 and 0.31 < a0 < 0.59)
                if bleached:
                    mat = "d7Wash"
                cell(mat, a0, a1, lo, hi)
                cell("d7Flashing", a0, a0 + ridge, lo, hi, 0.025)
                # Dark specks on some roofs in the anniversary flyover. Extent is estimated.
                if rng.random() < (
                    0.57 if bleached else 0.16 if num in (14, 15, 16, 17, 18, 19) else 0.035
                ):
                    v0 = rng.uniform(lo + 0.035, hi - 0.055)
                    for j in range(4):
                        vk = v0 + rng.uniform(-0.023, 0.021)
                        cell(
                            "d7Patch",
                            a0 + (a1 - a0) * rng.uniform(0.03, 0.51),
                            a0 + (a1 - a0) * rng.uniform(0.55, 0.95),
                            vk,
                            vk + rng.uniform(0.011, 0.031),
                            0.012,
                        )
                v = lo if lo < 0 else hi
                face("frame", roof(a0, v), roof(a1, v), roof(a1, v, -0.21), roof(a0, v, -0.21))
                inn = 0.0 if lo < 0 else 1.0
                face(
                    "d7Cream",
                    roof(a0, v, -0.21),
                    roof(a1, v, -0.21),
                    roof(a1, inn, -0.19),
                    roof(a0, inn, -0.19),
                )
        for lo, hi in [(0.492, 0.5), (0.5, 0.508)]:
            face(
                "d7Flashing",
                roof(t0, lo, 0.045),
                roof(t1, lo, 0.045),
                roof(t1, hi, 0.045),
                roof(t0, hi, 0.045),
            )
    # Woodwork, dual-hung windows and shaded sills are individual planes rather than one texture.
    service = num in (11, 12, 13, 14, 15, 16)
    for idx, (A, Z) in enumerate(zip(C, C[1:])):
        L = math.dist(A, Z)
        phi = atan2(Z[1] - A[1], Z[0] - A[0])
        B = local(*A, phi, base)

        def P(u, d):
            return uv(*A, phi, u, d)

        def surface(m, u, d, w, h, t):
            panel(m, *P(u, d), phi, w, h + base, t)

        def ledge(m, u, d, w, h, v, t):
            # horizontal sheet, exposed fascia
            face(
                m,
                pt(P(u - w / 2, d), base + h),
                pt(P(u + w / 2, d), base + h),
                pt(P(u + w / 2, d + v), base + h),
                pt(P(u - w / 2, d + v), base + h),
            )
            surface(m, u, d + v, w, h - t, t)

        def bay(u, h, w, ht, grade=False, grate=False):
            surface("d7Lintel", u, 0.018, w + 0.16, h - 0.088, ht + 0.16)
            surface("frame", u, 0.046, w + 0.085, h - 0.038, ht + 0.09)
            mat = rng.choice(["glass", "skyglass", "d7Tint", "glass", "dark"])
            surface(mat, u, 0.065, w, h, ht)
            if rng.random() < 0.6:
                s = rng.choice([-1, 1])
                surface(
                    rng.choice(["d7Curtain", "d7Ochre", "xhall", "dark", "tjbGrey"]),
                    u + s * w * 0.337,
                    0.070,
                    w * 0.286,
                    h + 0.05,
                    ht * 0.72,
                )
            for offset in (-1.0 / 6, 1.0 / 6):
                surface("frame", u + w * offset, 0.086, 0.055, h, ht)
            surface("frame", u, 0.086, w, h + ht * 0.775, 0.058)
            ledge("riser", u, 0, w + 0.23, h - 0.04, 0.193, 0.072)
            if grate:
                for j in range(10):
                    surface("lead", u + w * (j - 4.5) * 0.10, 0.125, 0.026, h, ht)
                for j in (1, 2, 3):
                    surface("steel", u, 0.13, w, h + ht * 0.25 * j, 0.033)
            if grade:
                for j in range(9):
                    surface("lead", u + w * (j - 4) * 0.108, 0.194, 0.033, h - 0.05, 0.65)
                surface("lead", u, 0.205, w, h + 0.56, 0.068)

        def conditioner(u, h, ground=False):
            B("AC", u, 0.255, h, 0.76, 0.396, 0.52)
            # Offset grille and sheet vent
            surface("jamb", u - 0.075, 0.46, 0.473, h + 0.064, 0.384)
            surface("d7Cream", u + 0.257, 0.46, 0.135, h + 0.091, 0.34)
            surface("d7Lintel", u + 0.247, 0.469, 0.068, h + 0.354, 0.039)
            if not ground:
                # Wall bracket under the outside unit and narrow conduit return.
                ledge("steel", u, 0.12, 0.8, h - 0.01, 0.28, 0.048)
                for r in range(4):
                    surface("AC", u - 0.075, 0.465, 0.475, h + 0.11 + r * 0.086, 0.019)
            if ground:
                for j in range(7):
                    surface("AC", u - 0.075, 0.466, 0.47, h + 0.088 + 0.053 * j, 0.017)
                for sg in (-1, 1):
                    B("lead", u + 0.255 * sg, 0.216, h - 0.074, 0.057, 0.476, 0.061)

        gable = idx in (0, right)
        tall = idx < right and idx > 0
        low = storey + 4 * unit
        plinth = 1.17
        wall("d7Base", A, Z, base - 3, base + plinth)
        wall("d7Honey", A, Z, base + plinth, base + low)
        wall("d7Cream" if gable else "d7Frost", A, Z, base + low, base + top + 0.08)
        for y0 in (0.07, 0.27, 0.47, 0.67, 0.87, 1.07):
            surface("d7Mortar", L * 0.5, 0.004, L, y0, 0.011)
        for j in range(5):
            for u0 in np.arange(0.39 + 0.23 * (j % 2), L, 0.56):
                surface("d7Mortar", u0, 0.004, 0.01, 0.075 + j * 0.20, 0.19)
        ledge("d7Cream", L * 0.5, 0, L, low, 0.132, 0.11)
        ledge("d7Lintel", L * 0.5, 0, L, top - 0.188, 0.426, 0.08)

        def fascia9(u0, h, w, color, label, sz):
            B(color, u0, 0.32, h, w, 0.578, 0.66)
            B("lead", u0, 0.365, h + 0.654, w + 0.02, 0.744, 0.039)
            B("s9ink", u0, 0.348, h - 0.044, w, 0.587, 0.042)
            if label:
                lettering(label, "s9pearl", *P(u0, 0.639), phi, base + h + 0.34, sz, sz * 1.2)

        def door9(u0, w, roll=0):
            surface("s9coal", u0, 0.025, w, 0.345, 2.47)
            if roll:
                for row in range(31):
                    surface("s9tin", u0, 0.07, w - 0.08, 0.363 + row * 0.078, 0.071)
                surface("lead", u0, 0.09, 0.178, 1.083, 0.055)
                return
            for r0 in range(4):
                uc = u0 + w * (r0 - 1.5) * 0.24
                surface("d7Tint" if r0 in (1, 2) else "glass", uc, 0.087, w * 0.232, 0.413, 2.24)
                surface("d7Cream", uc, 0.099, w * 0.229, 2.13, 0.038)
                if r0 in (1, 2):
                    surface("s9pearl", u0 + (r0 - 1.5) * 0.22, 0.135, 0.034, 1.09, 0.59)

        def folding9(u0, w, color, depth):
            def fp(x, d, h):
                return pt(P(u0 + x, d), base + h)

            face(
                color,
                fp(-w * 0.5, 0.425, 2.935),
                fp(w * 0.5, 0.425, 2.935),
                fp(w * 0.5, depth, 2.544),
                fp(-w * 0.5, depth, 2.544),
            )
            B("steel", u0, depth, 2.507, w, 0.032, 0.051)
            for j9 in range(16):
                u1 = w * (j9 - 8) / 16
                m9 = "s9dove" if color == "d7Base" and j9 % 2 else color
                if color == "d7Base":
                    face(
                        m9,
                        fp(u1, 0.436, 2.944),
                        fp(u1 + w / 16, 0.436, 2.944),
                        fp(u1 + w / 16, depth, 2.553),
                        fp(u1, depth, 2.553),
                    )
                surface(m9, u0 + u1 + w / 32, depth + 0.026, w / 16, 2.405, 0.148)
                tri(
                    m9,
                    fp(u1, depth + 0.028, 2.406),
                    fp(u1 + w / 16, depth + 0.028, 2.406),
                    fp(u1 + w / 32, depth + 0.028, 2.358),
                )
            for sg in (-1.0, 1.0):
                u2 = sg * (w / 2 - 0.098)
                face(
                    "steel",
                    fp(u2 - 0.016, 0.217, 2.242),
                    fp(u2 + 0.016, 0.217, 2.242),
                    fp(u2 + 0.016, depth - 0.04, 2.520),
                    fp(u2 - 0.016, depth - 0.04, 2.520),
                )

        if gable:
            tri(
                "d7Cream",
                pt(A, base + top + 0.079),
                pt(Z, base + top + 0.079),
                pt(P(L * 0.5, 0), base + top + 2.01),
            )
            for v1, v2 in [(-0.031, 0.50), (0.50, 1.031)]:

                def trim7(v, j):
                    return pt(
                        P(v * L, 0.126), base + top + 0.109 + 1.93 * (1 - abs(v - 0.5) * 2) + j
                    )

                face("frame", trim7(v1, 0), trim7(v2, 0), trim7(v2, -0.215), trim7(v1, -0.215))
            for rad, d, m in [(0.43, 0.034, "d7Lintel"), (0.344, 0.061, "charcoal")]:
                for j in range(16):

                    def loop(i):
                        return pt(
                            P(L * 0.5 + rad * cos(i * pi / 8), d),
                            base + top + 0.91 + rad * sin(i * pi / 8),
                        )

                    tri(m, pt(P(L * 0.5, d), base + top + 0.91), loop(j), loop(j + 1))
            B("d7Azure", L / 2, 0.108, 1.17, 5.56, 0.209, top - 1.63)
            ledge("d7Deep", L / 2, 0.212, 5.92, top - 0.296, 0.18, 0.145)
            for j in range(1, n):
                y0 = storey + (j - 1) * unit + 0.82
                surface("frame", L / 2, 0.228, 1.79, y0 - 0.095, 1.31)
                surface("glass" if j % 3 else "dark", L / 2, 0.244, 1.62, y0, 1.15)
                surface("frame", L / 2, 0.253, 0.065, y0, 1.15)
            surface("d7Azure", L / 2, 0.017, 5.57, 0, 1.17)
            if num == 11 and idx == right:
                # Red square seal and umbrella on the dorm end opposite Li Garden.
                c9 = L * 0.67
                for off in (-3.48, 0, 3.48):
                    B("d7Concrete", c9 + off, 0.716, -0.27, 3.48, 1.5, 0.61)
                    surface("s9pearl", c9 + off, 0.258, 3.48, 0.345, 3.72)
                    surface("s9coal", c9 + off, 0.275, 2.93, 0.361, 2.48)
                    for j9 in range(3):
                        cu = c9 + off + (j9 - 1) * 0.94
                        surface("d7Tint" if off == 0 else "glass", cu, 0.295, 0.89, 0.414, 2.29)
                        surface("steel", cu, 0.319, 0.919, 2.254, 0.045)
                    B("s9ink", c9 + off, 0.37, 4.028, 3.48, 0.274, 0.07)
                B("s9red", c9, 0.45, 2.887, 1.09, 0.305, 1.09)
                for row, t in enumerate(["师大", "拾光"]):
                    lettering(
                        t, "s9pearl", *P(c9, 0.625), phi, base + 3.67 - row * 0.486, 0.43, 0.454
                    )
                lettering(
                    "hello", "s9pearl", *P(c9 - 0.75, 0.338), phi, base + 1.5, 0.246, 0.225, True
                )
                a9 = c9 - 1.91
                B("lead", a9, 1.361, 0.343, 0.046, 0.046, 2.1)
                for e9 in range(8):

                    def point9(r, ht):
                        a0 = r * pi / 4
                        return pt(P(a9 + cos(a0) * 0.98, 1.361 + sin(a0) * 0.98), base + ht)

                    tri(
                        "s9pearl" if e9 % 2 else "d7Cream",
                        pt(P(a9, 1.361), base + 2.603),
                        point9(e9, 2.243),
                        point9(e9 + 1, 2.243),
                    )
                    face(
                        "s9dove",
                        point9(e9, 2.243),
                        point9(e9, 2.137),
                        point9(e9 + 1, 2.137),
                        point9(e9 + 1, 2.243),
                    )
                B("s9birch", a9, 1.361, 0.943, 1.06, 0.534, 0.061)
            if (num, idx) in [(11, 0), (12, right)]:
                # Local positive u travels south at no.11, north at no.12.
                shop = num == 12
                dsign = -1 if shop else 1

                def pos(a):
                    return L - a - 1.64 if shop else a

                for i in range(3):
                    c = pos(2.03 + i * 3.74)
                    B("d7Concrete", c, 0.68, -0.42, 3.75, 1.39, 0.74)
                    B("riser", c, 1.49, -0.35, 3.74, 0.23, 0.56)
                    surface("charcoal", c, 0.26, 3.62, 0.32, 2.5)
                    for k0 in range(4):
                        ctr = c + (k0 - 1.5) * 0.837
                        surface(
                            "d7Tint" if k0 in (1, 2) else "glass", ctr, 0.292, 0.783, 0.435, 2.0
                        )
                        surface("lead", ctr, 0.302, 0.785, 2.47, 0.22)
                        if k0 in (1, 2):
                            surface("frame", c + (k0 - 1.5) * 0.22, 0.315, 0.037, 1.11, 0.46)
                    if shop and i == 2:
                        surface("d7Concrete", c, 0.34, 3.33, 0.33, 2.4)
                        for j0 in range(24):
                            surface("d7Lintel", c, 0.354, 3.33, 0.4 + 0.098 * j0, 0.016)
                    if shop and i == 0:

                        def canopy(u, v, h):
                            return pt(P(c + u, v), base + h)

                        for j0 in range(17):
                            l = -1.7 + j0 * 0.2
                            r = l + 0.2
                            face(
                                "p7Green",
                                canopy(l, 0.36, 2.95),
                                canopy(r, 0.36, 2.95),
                                canopy(r, 1.46, 2.61),
                                canopy(l, 1.46, 2.61),
                            )
                            surface("p7Green", c + (l + r) * 0.5, 1.46, 0.201, 2.49, 0.125)
                            tri(
                                "p7Gold",
                                canopy(l, 1.465, 2.522),
                                canopy(r, 1.465, 2.522),
                                canopy((l + r) * 0.5, 1.465, 2.44),
                            )
                    if shop and i == 1:
                        for j0 in range(5):
                            B("d7Ochre", c - 0.27 + j0 * 0.145, 0.63, 0.34, 0.135, 0.36, 0.81)
                            B("d7Pink", c - 0.27 + j0 * 0.145, 0.63, 1.15, 0.135, 0.36, 0.38)
                for j0 in range(4):
                    c = pos(0.25 + 3.74 * j0)
                    B("d7Cream", c, 0.57, 0.26, 0.415, 1.08, 2.74)
                    B("d7Base", c, 0.58, 0.23, 0.43, 1.11, 0.94)
                c = pos(5.87)
                if shop:
                    for k0, clr in enumerate(["p7Green", "p7Ink", "d7Lintel"]):
                        u0 = pos(2.03 + k0 * 3.74)
                        B(clr, u0, 0.48, 2.89, 3.745, 0.96, 0.86)
                        for j0 in range(7):
                            surface("charcoal", u0, 0.965, 3.68, 2.931 + j0 * 0.115, 0.019)
                else:
                    B("p7Ink", c, 0.62, 2.93, 11.73, 1.29, 1.013)
                    B("lead", c, 0.65, 3.945, 11.81, 1.38, 0.045)
                    for j0 in range(38):
                        u0 = pos(0.24 + 0.156 * j0)
                        B("d7Base", u0, 1.86, 0.16, 0.058, 0.057, 0.38)
                        B("frame", u0, 1.86, 0.54, 0.058, 0.057, 0.058)
                    B("d7Base", pos(3.16), 1.86, 0.421, 6.03, 0.044, 0.048)
                    for j0 in range(2):
                        u0 = pos(1.43 + 0.71 * j0)
                        B("p7Green", u0, 2.27, 0.215, 0.595, 0.633, 0.81)
                        B("charcoal", u0, 2.27, 1.025, 0.64, 0.67, 0.059)

            continue
        # Distinguish dormitory windows and services on the ground floor.
        nn = max(1, round(L / 3.54))
        step = L / nn
        east = idx > right
        entry = east and idx == right + 1 + (len(C) - 2 - right) // 2
        grade_clearance = sh.Point(P(L / 2, 0)).distance(road_clearance)
        platform = grade_clearance > 2.21 and not (tall and num >= 17)
        lane8 = num in (11, 12) and tall
        if lane8:
            platform = True
        if platform:
            grasslevel = max(H(*P(0.1, 0.6)), H(*P(L - 0.1, 0.6))) - base
            if grasslevel < 0.25:
                B("d7Concrete", L / 2, 0.66, -0.55, L - 0.07, 1.36, 0.855)
                ledge("curb", L / 2, 0.12, L - 0.068, 0.345, 1.24, 0.061)
        if lane8:
            # Low crumbling edge of stepped concrete sill by S08 and cast string course.
            erosion = random.Random(320 + num * 11 + idx)
            for jj in range(round(L * 6)):
                ax = erosion.uniform(0.15, L - 0.15)
                hh = erosion.uniform(0.014, 0.107)
                surface(
                    erosion.choice(["d8Flake", "d8Dirt", "d8Soffit"]),
                    ax,
                    1.346,
                    erosion.uniform(0.045, 0.22),
                    0.275 - hh,
                    hh,
                )
            B("d8Soffit", L / 2, 0.304, 3.39, L - 0.06, 0.622, 0.24)
            for jj in range(1, nn):
                uc = jj * step
                B("d7Honey", uc, 0.314, 0.37, 0.37, 0.673, 3.02)
                B("d7Base", uc, 0.325, 0.342, 0.39, 0.69, 0.9)
                for row in range(4):
                    surface("d7Mortar", uc, 0.679, 0.39, 0.49 + 0.203 * row, 0.013)
            for kk in (0, 1):
                surface("d7Lintel", L * 0.48, 0.178, 1.082, 0.1 + kk * 0.099, 0.086)
        for i in range(nn):
            u = (i + 0.5) * step
            pitch = step * 0.704
            special = i == nn // 2 and nn >= 3
            if (num == 12 and idx == 5 and i <= 2) or (num == 11 and idx == 7):
                mobile = num == 11 and i < 2
                print("shop", num, i, P(u, 1), P(u, 11), base, step, flush=True)
                B("d7Concrete", u, 0.623, -0.55, step - 0.012, 1.32, 0.88)
                B("riser", u, 1.391, -0.455, step - 0.017, 0.241, 0.637)
                B("s9ink", u, 0.199, 0.319, step - 0.131, 0.352, 2.65)
                for j0 in range(4):
                    cu = u + (j0 - 1.5) * (step - 0.245) * 0.25
                    surface(
                        "d7Tint" if j0 in (1, 2) else "glass",
                        cu,
                        0.404,
                        (step - 0.34) * 0.25,
                        0.389,
                        2.321,
                    )
                    surface("frame", cu, 0.417, (step - 0.32) * 0.25, 2.202, 0.054)
                    if j0 in (1, 2):
                        surface("steel", u + (j0 - 1.5) * 0.239, 0.443, 0.037, 1.225, 0.534)
                B(
                    "cx9" if mobile else "d7Cream",
                    u - step * 0.5 + 0.097,
                    0.386,
                    0.292,
                    0.186,
                    0.845,
                    2.68,
                )
                B("steel", u, 0.999, 2.725, step - 0.11, 0.027, 0.026)
                for j9 in (-1, 1):
                    B("s9pearl", u + j9 * step * 0.31, 0.979, 2.764, 0.29, 0.128, 0.049)
                    B("lead", u + j9 * 0.17, 0.481, 1.161, 0.037, 0.071, 0.541)
                B("cx9b" if mobile else "s9ink", u, 0.592, 2.8, step - 0.002, 1.19, 0.978)
                surface("cx9" if mobile else "pol9", u, 1.201, step - 0.01, 2.834, 0.891)
                surface("lead", u, 1.213, step - 0.01, 3.732, 0.043)
                if mobile:
                    for s9 in (-1, 1):
                        B("s9pearl", u + s9 * 0.54, 0.438, 1.649, 0.537, 0.031, 0.546)
                        surface("cx9", u + s9 * 0.54, 0.46, 0.496, 2.008, 0.155)
                        for n9 in range(4):
                            surface("tread", u + s9 * 0.54, 0.466, 0.428, 1.704 + n9 * 0.061, 0.012)
                    if i == 0:
                        lettering(
                            "中国移动",
                            "s9pearl",
                            *P(u - 0.227, 1.217),
                            phi,
                            base + 3.318,
                            0.337,
                            0.391,
                        )
                        lettering(
                            "5G", "s9pearl", *P(u + 1.022, 1.217), phi, base + 3.34, 0.386, 0.304
                        )
                    else:
                        lettering(
                            "校园网服务中心",
                            "s9pearl",
                            *P(u, 1.224),
                            phi,
                            base + 3.318,
                            0.301,
                            0.375,
                        )
                    surface("cx9", u, 0.445, step - 0.29, 1.41, 0.177)
                    B("s9pearl", u + 0.81, 0.611, 0.35, 0.683, 0.134, 1.611)
                    surface("cx9", u + 0.81, 0.687, 0.637, 1.45, 0.462)
                elif num == 12:
                    if i == 2:
                        lettering("公安", "s9pearl", *P(u, 1.228), phi, base + 3.29, 0.413, 0.443)
                    if i == 0:
                        lettering(
                            "校园警务室", "s9pearl", *P(u, 1.222), phi, base + 3.31, 0.426, 0.443
                        )
                    elif i == 1:
                        lettering(
                            "公安", "s9pearl", *P(u - 0.861, 1.223), phi, base + 3.31, 0.419, 0.452
                        )
                        lettering(
                            "POLICE", "s9pearl", *P(u + 0.684, 1.223), phi, base + 3.31, 0.35, 0.259
                        )
                    surface("s9sky", u, 0.46, step - 0.312, 1.452, 0.144)
                    for e9 in (-1, 1):
                        surface("frame", u + e9 * 1.22, 0.482, 0.593, 1.61, 0.721)
                        surface("ivory", u + e9 * 1.22, 0.491, 0.55, 1.647, 0.672)
                        surface("s9sky", u + e9 * 1.22, 0.502, 0.537, 2.18, 0.123)
                        for h9 in range(6):
                            surface("tread", u + e9 * 1.22, 0.512, 0.47, 1.72 + h9 * 0.072, 0.011)
            elif num == 17 and ((idx == 9 and i <= 4) or (idx == 8 and i >= 1)):
                # Sides are ordered from east to west. Walking east towards the canteen,
                # the retail strip runs from the unit door via supermarket to dispatch.
                if i > 0:
                    B("d7Honey", i * step, 0.235, 0.33, 0.293, 0.51, 3.26)
                    B("d7Base", i * step, 0.241, 0.331, 0.316, 0.525, 0.87)
                w9 = step - 0.287
                if idx == 9 and i == 4:
                    door9(u, step - 0.42)
                    surface("s9sky", u, 0.146, step - 0.54, 1.39, 0.106)
                    surface("s9red", u - 0.28, 0.146, 0.36, 2.247, 0.34)
                    lettering("2", "s9pearl", *P(u - 0.28, 0.17), phi, base + 2.417, 0.26, 0.3)
                    surface("s9sky", u + 0.26, 0.151, 0.48, 2.242, 0.30)
                    lettering(
                        "17公寓", "s9pearl", *P(u + 0.26, 0.176), phi, base + 2.382, 0.127, 0.133
                    )
                    B("riser", u, 1.516, -0.274, w9, 0.324, 0.482)
                elif idx == 9:
                    # V9.2 Green/white convenience store, two steps and lit pastry displays.
                    B("riser", u, 1.466, -0.286, step - 0.008, 0.447, 0.508)
                    B("s9tin", u, 1.449, 0.177, step - 0.008, 0.468, 0.039)
                    B("s9ink", u, 0.772, 2.826, step - 0.003, 1.508, 0.126)
                    B("s9pearl", u, 0.81, 2.795, step - 0.34, 0.067, 0.036)
                    B("glow", u, 0.818, 2.785, step - 0.58, 0.056, 0.026)
                    B("s9teal", u, 1.443, 2.938, step - 0.003, 0.23, 0.616)
                    surface("s9pearl", u, 1.561, step - 0.004, 3.018, 0.477)
                    if i == 2:
                        lettering(
                            "便利店", "s9teal", *P(u - 0.04, 1.584), phi, base + 3.24, 0.436, 0.598
                        )
                    # Shelving and different stock colors are visible through the open part of the facade.
                    surface("s9shadow", u, 0.024, w9, 0.33, 2.494)
                    for j9 in range(6):
                        y9 = 0.51 + j9 * 0.303
                        B("s9dove", u, 0.137, y9, w9 - 0.022, 0.193, 0.047)
                        for g9 in range(15):
                            uc = u + (g9 - 7) * w9 / 15.2
                            cl9 = [
                                "s9olive",
                                "s9russet",
                                "s9sky2",
                                "s9pearl",
                                "s9oat",
                                "s9wax",
                                "s9amber",
                            ][(i + j9 * 2 + g9 // 3) % 7]
                            surface(
                                cl9,
                                uc,
                                0.163,
                                w9 / 16.6,
                                y9 + 0.05,
                                0.153 + ((g9 // 4 + j9) % 3) * 0.03,
                            )
                            surface("s9label", uc, 0.17, w9 / 18.2, y9 + 0.095, 0.045)
                    for g9 in range(3):
                        uc = u + (g9 - 1) * w9 * 0.32
                        surface("s9pearl", uc, 0.058, w9 * 0.287, 2.457, 0.067)
                    for sign in (-1, 1):
                        B("s9dove", u + sign * w9 * 0.481, 0.24, 0.34, 0.075, 0.355, 2.451)
                    if i == 3:
                        # Near unit two, fold the glass leaves towards both sides.
                        for sign in [-1, 1]:
                            uc = u + sign * w9 * 0.407
                            surface("d7Tint", uc, 0.363, w9 * 0.123, 0.36, 2.215)
                            surface("s9dove", uc, 0.38, 0.046, 0.38, 2.244)
                            surface("s9pearl", uc, 0.40, 0.024, 1.20, 0.66)
                        B("s9coal", u - 0.83, 0.694, 0.36, 0.497, 0.576, 1.965)
                        surface("glass", u - 0.83, 0.991, 0.442, 0.773, 1.478)
                        lettering(
                            "COFFEE",
                            "s9pearl",
                            *P(u - 0.83, 1.023),
                            phi,
                            base + 1.51,
                            0.145,
                            0.165,
                            True,
                        )
                    if i == 0:
                        surface("s9olive", u, 0.271, w9 - 0.23, 0.354, 2.23)
                        B("s9oat", u, 0.714, 0.34, 2.26, 0.845, 0.777)
                        B("d7Tint", u, 0.714, 1.117, 2.25, 0.845, 0.056)
                        for k9 in range(2):
                            B("steel", u + (k9 - 0.5) * 1.069, 0.714, 1.174, 1.025, 0.055, 0.026)
                    if i in (1, 2):
                        c9 = u + (0.32 if i == 2 else -0.28)
                        B("s9ruby", c9, 0.833, 0.345, 2.40, 0.81, 0.754)
                        B("s9coal", c9, 0.843, 1.099, 2.47, 0.84, 0.071)
                        B("s9oat", c9, 0.742, 1.172, 2.251, 0.462, 0.711)
                        for j9 in range(2):
                            y9 = 1.18 + j9 * 0.322
                            B("s9tin", c9, 1.069, y9, 2.30, 0.375, 0.04)
                            for g9 in range(9):
                                B(
                                    "s9amber" if (g9 + j9) % 3 else "s9russet",
                                    c9 + (g9 - 4) * 0.235,
                                    1.084,
                                    y9 + 0.046,
                                    0.193,
                                    0.23,
                                    0.118,
                                )
                        for g9 in (-1, 0, 1):
                            B("steel", c9 + g9 * 1.127, 1.243, 1.17, 0.039, 0.052, 0.69)
                        B("s9dove", c9, 0.89, 1.863, 2.409, 0.776, 0.061)
                        B("glow", c9, 1.24, 1.816, 2.245, 0.05, 0.048)
                        surface("s9pearl", c9, 1.241, 1.59, 0.515, 0.349)
                else:
                    sf = i <= 2
                    door9(u, w9, roll=i in (3, 5))
                    if i == 3:
                        fascia9(u, 2.895, step, "s9pearl", "", 0.4)
                        lettering(
                            "妈妈驿站", "s9ruby", *P(u, 0.659), phi, base + 3.242, 0.389, 0.448
                        )
                        surface("s9amber", u, 0.621, step - 0.018, 2.948, 0.058)
                        surface("s9plum", u, 0.622, step - 0.018, 3.015, 0.037)
                    else:
                        fascia9(
                            u,
                            2.895,
                            step,
                            "s9ink" if sf else "s9sky",
                            "顺丰速运" if i == 1 else "菜鸟驿站" if i == 4 else "",
                            0.405,
                        )
                    folding9(u, step - 0.081, "d7Base", 1.48)
                    if i in (2, 4, 5):
                        for j9 in range(3):
                            for r9 in range(1 + j9 % 2):
                                uc = u + (j9 - 1) * 0.549 + r9 * 0.043
                                y9 = 0.351 + r9 * 0.386
                                B("s9mail", uc, 0.722, y9, 0.52, 0.56, 0.377)
                                surface("s9birch", uc, 1.008, 0.083, y9, 0.376)
                                surface("s9label", uc + 0.123, 1.011, 0.119, y9 + 0.158, 0.102)
                    if i == 1:
                        B("s9ink", u, 0.79, 0.455, 1.513, 0.992, 1.191)
                        B("steel", u, 0.79, 1.646, 1.544, 1.037, 0.069)
                        lettering("顺丰", "s9pearl", *P(u, 1.307), phi, base + 1.114, 0.235, 0.242)
                        for sg in (-1, 1):
                            B("s9coal", u + sg * 0.51, 0.78, 0.342, 0.18, 0.814, 0.121)
            elif lane8 and (
                (num == 11 and idx == 1 and i < 2) or (num == 12 and idx == 3 and i >= nn - 2)
            ):
                shade = "p7Green" if num == 11 else "d8Red"
                surface("charcoal", u, 0.065, step - 0.35, 0.336, 3.01)
                if i in (0, nn - 1):
                    for jr in range(29):
                        surface("d8Roll", u, 0.114, step - 0.529, 0.373 + jr * 0.082, 0.07)
                    surface("charcoal", u, 0.127, 0.18, 1.26, 0.042)
                    surface("d7Lintel", u, 0.14, step - 0.53, 0.376, 0.063)
                else:
                    for j8 in range(4):
                        col = u + (j8 - 1.5) * (step - 0.57) / 4
                        surface(
                            "d7Tint" if j8 != 0 else "glass",
                            col,
                            0.116,
                            (step - 0.69) / 4,
                            0.387,
                            2.33,
                        )
                        surface("steel", col, 0.125, (step - 0.69) / 4, 1.91, 0.05)
                    surface("frame", u + 0.081, 0.15, 0.032, 1.26, 0.61)
                B("lead", u, 0.315, 2.798, step - 0.4, 0.611, 0.509)
                surface(shade, u, 0.635, step - 0.43, 2.839, 0.387)
                ledge("charcoal", u, 0.31, step - 0.32, 3.332, 0.55, 0.082)
                for j8 in range(4):
                    surface("steel", u, 0.65, step - 0.49, 2.875 + j8 * 0.098, 0.012)
            elif entry and i == nn // 2:
                surface("d7Deep", u, 0.052, step - 0.18, 0.32, 3.22)
                surface("charcoal", u, 0.073, step - 0.41, 0.33, 2.65)
                surface("steel", u, 0.081, step * 0.632, 0.34, 2.38)
                for s0 in (-1, 1):
                    surface("glass", u + s0 * step * 0.151, 0.098, step * 0.28, 0.4, 2.19)
                    surface("frame", u + s0 * 0.095, 0.128, 0.037, 1.16, 0.54)
                lip = min(1.35, grade_clearance * 0.5)
                if platform:
                    B("riser", u, 1.508, -0.41, step - 0.37, 0.297, 0.619)
                    for sg in (-1, 1):
                        B(
                            "d7Honey",
                            u + sg * (step * 0.5 - 0.062),
                            lip * 0.31,
                            1.2,
                            0.28,
                            lip * 0.61,
                            2.43,
                        )
                        B(
                            "d7Base",
                            u + sg * (step * 0.5 - 0.062),
                            lip * 0.31,
                            0.29,
                            0.28,
                            lip * 0.61,
                            0.91,
                        )
                B("frame", u, lip * 0.5, 2.87, step - 0.11, lip, 0.21)
                surface("d7Deep", u, lip + 0.04, step - 0.12, 3.02, 0.57)
                lettering(
                    str(num) + "公寓", "frame", *P(u, lip + 0.064), phi, base + 3.30, 0.36, 0.377
                )
            elif service and east and idx > right and i < 2 and (idx + num) % 3 == 0:
                surface("d7Lintel", u, 0.039, step - 0.12, 0.35, 3.16)
                if i == 0:
                    for j in range(24):
                        surface("riser", u, 0.09, step - 0.28, 0.37 + 0.109 * j, 0.094)
                else:
                    surface("dark", u, 0.09, step - 0.23, 0.39, 2.56)
                    for j in range(3):
                        surface(
                            "d7Tint" if j == 1 else "glass",
                            u + step * (j - 1) * 0.293,
                            0.12,
                            step * 0.272,
                            0.48,
                            2.14,
                        )
                        surface(
                            "frame", u + step * (j - 1) * 0.293, 0.132, step * 0.268, 1.52, 0.04
                        )
                    surface("ash", u + 0.29, 0.135, 0.031, 1.14, 0.65)
                    surface("steel", u, 0.134, step - 0.23, 2.66, 0.07)
                surface("d7Deep" if num % 2 else "d7Base", u, 0.116, step - 0.11, 3.03, 0.48)
                ledge("lead", u, 0.04, step - 0.075, 3.57, 0.51, 0.09)
            else:
                bay(u, 1.29, pitch * 0.83, 1.55, False, True)
                if platform and i % 2 == 0 and not (entry and abs(i - nn // 2) == 1):
                    conditioner(u - 0.14, 0.44, True)
            if special:
                surface(
                    "d7Pink" if (idx + num) % 2 else "d7Mint",
                    u,
                    0.012,
                    step * 0.864,
                    storey,
                    unit * (n - 1) - 0.1,
                )
            if i > 0:
                B("d7Frost", i * step, 0.12, low, 0.22, 0.28, unit * 2)
            for j in range(1, n):
                h = storey + (j - 1) * unit
                balcony = (i + idx) % 3 == 1
                if j >= 5:
                    # Protruding white window divisions and strip directly below the pitched roof
                    B("d7Cream", u - step * 0.46, 0.176, h + 0.051, 0.143, 0.346, unit - 0.05)
                    ledge("d7Cream", u, 0, step - 0.04, h + unit - 0.051, 0.294, 0.123)
                if balcony:
                    ledge("d7Cream", u, 0, pitch + 0.315, h + 0.574, 0.423, 0.132)
                    surface("lead", u, 0.374, pitch + 0.12, h + 1.393, 0.045)
                    for bal in range(11):
                        surface("lead", u + (bal - 5) * pitch / 10, 0.361, 0.024, h + 0.605, 0.804)
                if (i + idx) % 5 == 2 and j % 2:
                    surface("d8Rust", u + pitch * 0.45, 0.039, 0.039, h + 0.019, 0.604)
                bay(
                    u,
                    h + (0.61 if balcony else 0.87),
                    pitch * (0.96 if balcony else 0.91),
                    2.03 if balcony else 1.72,
                    balcony,
                )
                if j % 2 == 0 or rng.random() < 0.38:
                    conditioner(u + pitch * 0.36, h + (0.044 if balcony else 0.118))
            if i % 4 == 0:
                B("frame", i * step + 0.118, 0.103, 0.18, 0.096, 0.098, top - 0.44)
                for j in range(1, n):
                    surface(
                        "steel",
                        i * step + 0.118,
                        0.17,
                        0.13,
                        storey + unit * (j - 1) + 0.165,
                        0.066,
                    )
    data.setdefault("residences7", {})[k] = [num, round(base, 3), n, round(top + 2.01, 2)]
