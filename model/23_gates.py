def _entrances5():
    # BV1nnMG6dEp3 @107, 440, 480, 500. BV1n2gazqEWn @18, 21, 34, 44, 58.
    extra_palette.update(
        gstone="bbaa94",
        gash="d9d7cf",
        gsock="49423d",
        gblue="1e69ab",
        gsteel="b7c0c4",
        groof="514442",
        gbronze="694634",
        gwall="bdab91",
        ggreen="42bc91",
        gwalk="a4a29d",
        gstripe="d2b364",
    )

    def site(tag, x, z, a, lane, fore, back, width):
        def T(u, v):
            return uv(x, z, a, u, v)

        b = H(x, z) + 0.218
        B = local(x, z, a, b)

        def V(u, v, h):
            return pt(T(u, v), b + h)

        def block(u, v, w, d):
            data["blocks"].append(clean(rect(*T(u, v), w, d, a)))

        def paved(m, u, v, w, d, dy):
            drape(m, Polygon(rect(*T(u, v), w, d, a)), dy)

        def line(m, u1, v1, u2, v2, w, dy=0.235):
            strip(m, [T(u1, v1), T(u2, v2)], w, dy, 0.53)

        def globe(u, v, r=0.29):
            X, Z = T(u, v)
            y = H(X, Z) + 0.212
            disk("tread", X, Z, y, r * 0.92, 0.085, 16)

            def q(j, i):
                phi = j * pi / 10
                theta = i * pi / 8
                return (
                    X + r * sin(phi) * cos(theta),
                    y + 0.077 + r * (1 - cos(phi)),
                    Z + r * sin(phi) * sin(theta),
                )

            for j in range(10):
                for i in range(16):
                    face("stone", q(j, i), q(j, i + 1), q(j + 1, i + 1), q(j + 1, i))
            block(u, v, r * 1.88, r * 1.88)

        def retract(u, v, n=8):
            for i in range(n):
                u0 = u + i * 0.104
                B("gsteel", u0, v, 0.10, 0.046, 0.45, 1.04)
                B("rubber", u0, v, 0.018, 0.092, 0.49, 0.11)
                for side in (-1, 1):
                    v0 = v + side * 0.225
                    for j in (0, 1):
                        h = 0.17 + 0.45 * j
                        for r in (-1, 1):

                            def edge(a0, h0):
                                return V(
                                    u0 + 0.104 * a0,
                                    v0 + r * 0.02,
                                    h + h0 + 0.409 * (a0 if r > 0 else 1 - a0),
                                )

                            face(
                                "red" if j else "ivory",
                                edge(0, 0),
                                edge(1, 0),
                                edge(1, 0.074),
                                edge(0, 0.074),
                            )
            block(u + 0.052 * n, v, n * 0.104, 0.53)

        def kiosk(u, v, w=3.63, d=3.76, flat=False):
            block(u, v, w, d)
            B("gwall", u, v, -0.4, w, d, 1.42)
            B("gsock", u, v, -0.18, w + 0.04, d + 0.04, 0.48)
            B("glass", u, v, 1, w - 0.09, d - 0.09, 1.64)
            B("ivory", u, v, 2.62, w + 0.14, d + 0.14, 0.31)
            for s0 in (-1, 1):
                for i in range(5):
                    B("frame", u + s0 * w * 0.5, v + d * (i / 4 - 0.5), 1, 0.074, 0.069, 1.67)
                    B("frame", u + w * (i / 4 - 0.5), v + s0 * d * 0.5, 1, 0.073, 0.068, 1.67)
                B("steel", u + s0 * w * 0.5, v, 2.26, 0.09, d, 0.065)
                B("steel", u, v + s0 * d * 0.5, 2.26, w, 0.09, 0.065)
            if flat:
                B("rimwhite", u, v, 2.88, w + 0.71, d + 0.71, 0.26)
                B("glow", u, v + d / 2 + 0.24, 2.82, w + 0.34, 0.085, 0.068)
            else:
                B("gbronze", u, v, 2.9, w + 1.14, d + 1.14, 0.17)
                for j in range(12):
                    B("groof", u, v, 3.06 + j * 0.064, w + 1.1 - j * 0.3, d + 1.1 - j * 0.3, 0.067)

        def apron():
            paved("gwalk", 0, (fore - back) / 2, width, fore + back, 0.192)
            if lane:
                paved("street", 0, (fore - back) / 2, lane, fore + back, 0.207)

        def rail(u, v, n, step):
            for i in range(n):
                u0 = u + i * step
                B("gblue", u0, v, 0, 0.41, 0.52, 0.093)
                B("gblue", u0, v, 0.08, 0.145, 0.17, 0.61)
                B("gstripe", u0, v + 0.095, 0.29, 0.141, 0.021, 0.17)
                if i:
                    for ht in (0.197, 0.49):
                        B("gsteel", u0 - step / 2, v, ht, step, 0.064, 0.052)
            block(u + step * (n - 1) / 2, v, step * (n - 1) + 0.36, 0.45)

        def cone(u, v):
            B("orange", u, v, 0.005, 0.34, 0.34, 0.05)
            for i in range(8):
                disk(
                    "ivory" if i in (3, 5) else "orange",
                    *T(u, v),
                    b + 0.055 + i * 0.072,
                    0.147 - i * 0.015,
                    0.074,
                    12,
                )

        def zebra(v, half):
            for u in np.arange(-half + 0.24, half, 0.85):
                line("chalk", u, v - 1.76, u, v + 1.76, 0.41, 0.259)

        zone = Polygon(rect(*T(0, (fore - back) / 2), width + 3.8, fore + back + 4.6, a))
        trees[:] = [r for r in trees if not sh.contains_xy(zone, r[0], r[2])]
        data.setdefault("entrances", []).append([tag, x, z, round(a, 5)])
        apron()
        for sg in (-1, 1):
            lip = lane / 2 + 0.08 if lane else 1.19
            for j in range(1, int(fore + back)):
                if not lane and j % 2:
                    continue
                line("tread", sg * lip, j - back, sg * (width * 0.5 - 0.1), j - back, 0.022, 0.222)
            if not lane:
                line("steel", sg * lip, -back, sg * lip, fore, 0.054, 0.228)
        if tag == "智达门":
            # BV1nnMG6dEp3 @106. Cuboid crown and stepped central parapet.
            def arch(u, r, h, w, top, d):
                for i in range(36):

                    def o(j, v, up=0):
                        t = j * pi / 36
                        return V(u - r * cos(t), v, top if up else h + r * sin(t))

                    def trim(j, rad):
                        t = j * pi / 36
                        return V(u - (r + rad) * cos(t), d + 0.046, h + (r + rad) * sin(t))

                    for side in (-d, d):
                        face("gash", o(i, side), o(i + 1, side), o(i + 1, side, 1), o(i, side, 1))
                    face("stone", o(i, d), o(i, -d), o(i + 1, -d), o(i + 1, d))
                    face(
                        "stone",
                        trim(i, 0.025),
                        trim(i, 0.208),
                        trim(i + 1, 0.208),
                        trim(i + 1, 0.025),
                    )
                for side in (-1, 1):
                    c = u + side * (r + w * 0.5)
                    B("gash", c, 0, -0.14, w, d * 2, top + 0.14)
                    B("gsock", c, 0, -0.13, w + 0.123, d * 2 + 0.165, 2.13)
                    B("stone", c, 0, 2.0, w + 0.182, d * 2 + 0.23, 0.118)
                    B("stone", c, 0, top - 0.15, w + 0.16, 2 * d + 0.17, 0.18)
                    for j in range(1, 6):
                        B("tread", c, d + 0.012, 1.61 + j * 0.42, w, 0.026, 0.026)
                    block(c, 0, w + 0.09, d * 2 + 0.1)
                B("stone", u, 0, top, 2 * (w + r) + 0.29, 2 * d + 0.28, 0.22)
                B("gash", u, 0, top + 0.21, 2 * (w + r) - 0.12, 2 * d - 0.14, 0.39)
                B("tread", u, 0, top + 0.61, 2 * (w + r) + 0.18, 2 * d + 0.26, 0.079)

            arch(0, 4.1, 4.53, 2.03, 12.45, 1.78)
            B("gash", 0, 0, 13.12, 10.82, 3.4, 0.43)
            B("gash", 0, 0, 13.54, 7.94, 3.39, 0.56)
            for j in range(-6, 7):
                B("stone", j * 0.56, 1.71, 12.79, 0.088, 0.084, 1.25)
            B("tread", 0, 0, 14.1, 8.07, 3.46, 0.076)
            for j in range(1, 13):
                B("stone", 0, 1.788, 8.64 + j * 0.307, 12.15, 0.023, 0.011)
            for sg in (-1, 1):
                arch(sg * 7.81, 1.15, 4.25, 0.53, 9.35, 1.56)
                B("stone", sg * 7.61, 0, 9.984, 2.83, 3.05, 0.42)
                for j in range(5):
                    B("stone", sg * (6.46 + 0.55 * j), 1.57, 8.35, 0.061, 0.115, 1.59)
                for hh in (6.18, 7.94, 8.25):
                    B("stone", sg * 7.82, 1.58, hh, 3.39, 0.178, 0.14)
                for u, d, w in ((5.71, 1.902, 0.41), (9.21, 1.685, 0.38)):
                    B("gblue", sg * u, d, 2.26, w, 0.07, 1.25)
                    B("gstripe", sg * (u + 0.13), d, 2.08, 0.058, 0.084, (10.85 if u < 7 else 6.19))
                B("gstripe", sg * 7.85, 1.68, 8.25, 3.4, 0.06, 0.073)
                for u in [5.08, 6.17]:
                    B("stone", sg * u, 1.78, 2.12, 0.097, 0.113, 10.24)
                retract(3.42 if sg > 0 else -4.035, 0.96, 6)
                for j in range(3):
                    globe(sg * 5.21, 2.5 + j * 1.86)
                for j in range(13):
                    B("gsteel", sg * (9.56 + 0.27 * j), 0, 0, 0.055, 0.082, 1.41)
                B("gsteel", sg * 11.18, 0, 1.33, 3.35, 0.09, 0.068)
                for j in range(9):
                    line("tread", sg * 5.48, -1 - j * 1.28, sg * 10.6, -1 - j * 1.28, 0.036)
            for hh in (10.8, 12.51):
                B("stone", 0, 1.84, hh, 11.49, 0.175, 0.165)
                B("gstripe", 0, 1.94, hh + 0.07, 11.49, 0.043, 0.085)
            lettering("西华师范大学", "red", *T(0, 1.865), a, b + 11.75, 0.796, 0.898)
            for j in range(8):
                line("gstripe", -3.8 + j * 0.98, 8.66, -3 + j * 0.98, 7.81, 0.137, 0.267)
            zebra(-12.25, 4.92)
        elif tag == "栋梁门":
            # July 2026 street footage shows the inscription on a side wall.
            kiosk(-6.92, -1.36, 4.09, 4.04, True)
            # horizontal sentry building and tan wall on both sides of the open throat
            B("gwall", -12.28, -1.93, -0.27, 6.66, 2.82, 3.26)
            block(-12.28, -1.93, 6.66, 2.82)
            B("groof", -12.29, -1.91, 2.99, 6.92, 3.14, 0.16)
            for j in range(6):
                B("glass", -9.63 - j * 1.028, -0.467, 1.01, 0.895, 0.102, 1.36)
                B("gsteel", -9.63 - j * 1.028, -0.388, 1.954, 0.913, 0.048, 0.048)
            # S01 and the photograph of Dongliang gate show a short blue canopy, a divided sentry cabin and a narrow folding gate.
            for i in range(4):
                u = -9.46 + i * 1.42
                B("gsteel", u, 2.07, -0.07, 0.053, 0.055, 2.49)
                B("gsteel", u, 0.99, 2.28, 0.05, 2.31, 0.05)
            for j in range(12):
                v = 0.19 + j * 0.182
                B("gblue", -7.36, v, 2.575 - 0.096 * j / 2, 4.68, 0.219, 0.086)
            B("gblue", -7.36, 2.215, 1.956, 4.67, 0.082, 0.178)
            B("gblue", -6.883, 0.708, 2.63, 3.77, 0.064, 0.276)
            lettering("校园门卫", "ivory", *T(-6.883, 0.756), a, b + 2.702, 0.218, 0.38)
            paved("street", 12.6, 1.8, 16.3, 7.32, 0.195)
            paved("gwalk", 15.9, -0.9, 7.6, 5.6, 0.21)
            kiosk(16.5, -1.53, 5.45, 4.51, True)
            for sg in (-1, 1):
                B("gsteel", sg * 4.94, 2.88, 0, 0.115, 0.12, 3.43)
                B("ggreen", sg * 4.94, 2.88, 2.237, 0.57, 0.199, 0.822)
                for r in range(3):
                    B("frame", sg * 4.94, 2.996, 2.46 + r * 0.079, 0.369, 0.013, 0.029)
            B("gstone", 9.22, 0, -0.28, 9.56, 0.82, 3.24)
            block(9.22, 0, 9.56, 0.88)
            B("stone", 9.22, 0, 2.96, 9.63, 0.86, 0.063)
            for i in range(1, 7):
                B("column", 4.44 + i * 1.36, 0.412, 0.02, 0.018, 0.013, 2.91)
            for i in (0, 1, 2):
                B("slate", 6.42 + i * 2.78, 0.68, 0.017, 0.42, 0.24, 0.151)
            lettering("西华师范大学", "red", *T(9.22, 0.439), a, b + 1.63, 1.27, 1.39)
            retract(3.56, 0.149, 6)
            for j in range(6):
                B("kBase12", 4.52 + j * 1.82, 0.423, 1.007, 0.014, 0.03, 0.867)
            for j in range(1, 5):
                B("kBase12", 9.22, 0.419, 0.49 * j, 9.43, 0.014, 0.012)
            for i in range(3):
                for sg in (-1, 1):
                    line(
                        "gstripe",
                        sg * 4.58,
                        3.42 + 1.57 * i,
                        sg * 10.69,
                        9.53 + 1.57 * i,
                        0.109,
                        0.25,
                    )
                    line(
                        "gstripe",
                        sg * 4.58,
                        6.55 + 1.57 * i,
                        sg * 10.69,
                        0.44 + 1.57 * i,
                        0.109,
                        0.25,
                    )
            rail(5.32, 5.16, 6, 1.53)
            rail(-11.21, 6.22, 5, 1.62)
            for sg in (-1, 1):
                for j in range(2):
                    cone(sg * (4.91 + j * 1.74), 7.24)
            zebra(7.78, 4.02)
            rail(-11.2, 5.06, 5, 1.62)
            for i in (-1, 1):
                cone(i * 3.72, 2.73)
            for j in range(4):
                globe(-10.1 + j * 1.68, 7.75, 0.22)
        else:
            kiosk(-5.58, -0.05, 3.08, 3.38, True)
            for sg in (-1, 1):
                B("gsteel", -5.58 + sg * 1.536, -0.05, 0.83, 0.089, 3.51, 0.083)
                B("gsock", -5.58 + sg * 1.536, -0.05, 0.3, 0.071, 3.484, 0.051)
            B("gsock", -5.58, 1.667, 0.872, 3.13, 0.098, 0.095)
            for j in range(11):
                B("gsteel", -7.037 + j * 0.292, 1.647, 0.32, 0.018, 0.021, 0.558)
            for j in range(7):
                u = (1 if j >= 3 else -1) * (1.34 + (j - 3 if j >= 3 else 2 - j) * 0.956)
                B("gsteel", u, 0.045, 1.106, 0.243, 0.21, 0.08)
            B("lead", -5.58, 1.7, 2.741, 2.977, 0.06, 0.227)
            for j in range(5):
                B("gsteel", -6.72 + j * 0.55, 1.74, 2.837, 0.253, 0.024, 0.025)
            for i in range(-3, 4):
                u = (1 if i >= 0 else -1) * (1.34 + (i if i >= 0 else -i - 1) * 0.956)
                B("gsock", u, 0, 0, 0.333, 1.503, 0.069)
                B("gsteel", u, 0.364, 1.14, 0.055, 0.053, 0.212)
                B("lead", u, 0.364, 1.32, 0.184, 0.055, 0.255)
                B("glass", u, 0.395, 1.34, 0.157, 0.011, 0.213)
                B("ggreen", u, 0.407, 1.351, 0.13, 0.009, 0.014)
                B("gsteel", u, 0, 0.003, 0.25, 1.48, 1.07)
                B("lead", u, 0, 1.07, 0.23, 1.43, 0.032)
                B("ggreen", u, 0.756, 0.68, 0.094, 0.024, 0.235)
                B("dark", u, 0.32, 1.1, 0.14, 0.2, 0.084)
                B("aqua", u + (0.145 if i < 0 else -0.145), -0.21, 0.31, 0.032, 0.69, 0.63)
                block(u, 0, 0.341, 1.51)
            for j in range(-4, 5):
                u = (1 if j >= 0 else -1) * (1.36 + (j if j >= 0 else -j - 1) * 1.18)
                disk("steel", *T(u, 3.78), b - 0.024, 0.119, 0.58, 16)
                for h in (0.29, 0.37, 0.49):
                    disk("frame", *T(u, 3.78), b + h, 0.124, 0.029, 16)
                block(u, 3.78, 0.25, 0.25)
            # Central pedestrian route falls midway between the access pedestals.
            for u in (-4.51, -1.58, 1.58, 4.51):
                globe(u, -19.7, 0.315)
            for sg in (-1, 1):
                for j in range(4):
                    u = sg * (6.06 + 0.115 * j)
                    v = -18.63 - j * 3.17
                    X, Z = T(u, v)
                    y = H(X, Z) + 0.18
                    tree(X, Z, 6.74 + 1.91 * abs(sin(j + sg * 1.78)), 0, y)
                    disk("curb", X, Z, y - 0.06, 0.72, 0.127, 20)
                    disk("lawn", X, Z, y + 0.065, 0.6, 0.05, 20)
                B("gsteel", sg * 5.2, -16.77, 0, 0.126, 0.126, 4.47)
                B("frame", sg * 5.2, -16.77, 3.13, 0.461, 0.288, 0.706)
                B("slate", sg * 5.2, -16.593, 3.276, 0.242, 0.085, 0.315)
            for j in range(-3, 4):
                for sg in (-1, 1):
                    u = j * 1.29
                    line("gstripe", u - sg * 1.69, -15.05, u + sg * 1.69, -11.56, 0.098, 0.276)
            for sg in (-1, 1):
                B("gsteel", sg * 4.86, -2.05, 0, 0.106, 0.106, 2.89)
                B("lead", sg * 4.86, -2.05, 2.66, 0.186, 0.243, 0.187)
                B("glass", sg * 4.86, -1.902, 2.721, 0.11, 0.073, 0.095)
            for v in (-11.56, -15.05):
                line("gstripe", -5.57, v, 5.57, v, 0.107, 0.28)
            for sg in (-1, 1):
                cone(sg * 2.9, -14.56)
            for j in range(12):
                B("gsteel", 4.39 + j * 0.33, 0.01, 0.01, 0.055, 0.066, 1.23)
            B("steel", 6.21, 0.01, 1.21, 3.75, 0.07, 0.09)

    site("智达门", 640, -592.77, -0.924, 8.1, 11.3, 16, 22.6)
    site("栋梁门", 510.9, 27.54, -2.008, 8.86, 11.1, 13.4, 25.1)
    site("新栋梁门", 548.5, 114.09, -1.671, 0, 8.9, 21, 14.1)


_entrances5()

# Local approximation, west of the Chaoyang fountain, to the northwest side of Benniu Square.
