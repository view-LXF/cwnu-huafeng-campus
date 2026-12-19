def detail(ident, pg, y, n, style, name):
    rng = random.Random(int(ident))
    pitch = 3.15 if n == 7 else 3.85
    top = y + n * pitch
    p = sh.orient_polygons(pg)
    lines = list(zip(p.exterior.coords, p.exterior.coords[1:]))
    if not lines:
        return
    door = max(lines, key=lambda l: math.dist(*l))
    for a, b in lines:
        L = math.dist(a, b)
        if L < 2:
            continue
        phi = atan2(b[1] - a[1], b[0] - a[0])
        X = local(*a, phi, y)
        X("stonebase", L / 2, -0.067, -0.25, L, 0.16, 0.87)
        if L < 7:
            continue
        X("riser", L / 2, -0.12, n * pitch - 0.29, L + 0.1, 0.39, 0.26)
        X("lead", L / 2, -0.074, n * pitch + 0.37, L, 0.17, 0.068)
        for j in range(1, n):
            X("riser", L / 2, -0.062, pitch * j + 0.1, L, 0.22, 0.12)
        for u in np.arange(0.46, L - 0.4, 17.5):
            X("ash", u, -0.204, 0, 0.135, 0.135, n * pitch + 0.32)
            for j in range(n):
                X("jamb", u, -0.21, j * pitch + 0.85, 0.17, 0.16, 0.082)
        if L < 12:
            continue
        nn = max(1, round(L / (4.55 if style == "rose" else 3.7)))
        w = L / nn
        if ident == "1412385686" and (a, b) == door:
            X("sc9Graphite", L / 2, -0.12, 0.09, 5.88, 0.24, 3.05)
            for n11 in (-2, -1, 0, 1, 2):
                X("glass", L / 2 + n11 * 1.08, -0.241, 0.19, 1.02, 0.046, 2.72)
            X("rimwhite", L / 2, -0.149, 3.15, 6.26, 0.309, 0.172)
        elif ident == "1412385711" and (a, b) == door:
            X("sc9Graphite", L / 2, -0.151, 0.018, 5.9, 0.213, 3.17)
            for j in range(-2, 3):
                X("glass", L / 2 + j * 1.08, -0.271, 0.14, 0.99, 0.071, 2.71)
            X("sc9Pearl", L / 2, -0.38, 3.19, 6.18, 0.81, 0.18)
            X("sc9Graphite", L / 2, -0.38, 3.38, 6.16, 0.816, 0.072)
        elif (a, b) == door and n >= 3:
            u = L / 2
            X("lead", u, -0.185, 0.03, 5.9, 0.31, 3.21)
            for j in range(-2, 3):
                X("glass", u + j * 1.08, -0.35, 0.14, 0.99, 0.09, 2.71)
            X("ivory", u, -1.31, 3.25, 7.6, 3.04, 0.38)
            X("slate", u, -1.4, 3.61, 7.52, 2.79, 0.128)
            for side in [-1, 1]:
                X("column", u + side * 3.12, -2.24, -0.2, 0.41, 0.41, 3.5)
            for step in range(3):
                X("tread", u, -3.04 - step * 0.35, -0.48, 7.58, 0.4, 0.93 - step * 0.148)
        for j in range(n):
            if L > 23:
                X("riser", L / 2, -0.095, j * pitch + 0.72, L, 0.33, 0.125)
            if j == 0:
                continue
            if n >= 6 and ("公寓" in name or name == "") and L > 29 and abs(cos(phi)) > 0.48:
                for m in range(0, nn, 2):
                    u = w * (m + 0.54)
                    X("ivory", u, -0.53, j * pitch, w * 0.91, 1.09, 0.18)
                    X("riser", u, -1.03, j * pitch + 0.18, w * 0.9, 0.13, 0.73)
                    X("steel", u, -1.05, j * pitch + 1.06, w * 0.91, 0.075, 0.064)
                    for sg in [-1, 1]:
                        X("ivory", u + sg * w * 0.44, -0.56, j * pitch, 0.13, 1.07, 1.13)
            if L > 26 and n <= 6:
                for m in range(nn):
                    if rng.random() < 0.39:
                        u = (m + 0.5) * w
                        X("jamb", u, -0.21, j * pitch + 2.62, w * 0.768, 0.41, 0.089)
                        panel(
                            "charcoal",
                            *uv(*a, phi, u + 0.21 * w, -0.134),
                            phi,
                            w * 0.212,
                            y + j * pitch + 0.97,
                            1.51,
                        )
    if p.area > 760 and n > 2 and ident not in _xdorm:
        center = p.representative_point()
        x, z = center.x, center.y
        a, b = door
        phi = atan2(b[1] - a[1], b[0] - a[0])
        X = local(x, z, phi, top)
        if p.contains(Polygon(rect(x, z, 6.8, 4.1, phi))):
            X("riser", 0, 0, 0, 6, 3.3, 2.38)
            X("roof", 0, 0, 2.38, 6.4, 3.65, 0.24)
            for j in [-2, -1, 1, 2]:
                X("jamb", j, -1.71, 0.9, 0.8, 0.083, 0.87)
            for side in [-1, 1]:
                X("ash", side * 2, 0, 2.61, 0.55, 0.55, 0.68)
        for q in range(10):
            Xpos, Zpos = (
                p.bounds[0] + rng.random() * (p.bounds[2] - p.bounds[0]),
                p.bounds[1] + rng.random() * (p.bounds[3] - p.bounds[1]),
            )
            if not p.contains(Polygon(rect(Xpos, Zpos, 3.5, 3.5, phi))):
                continue
            X = local(Xpos, Zpos, phi, top)
            X("jamb", 0, 0, 0.02, 1.54, 1.44, 0.59)
            X("AC", 0, 0, 0.62, 1.82, 1.69, 0.15)
            for i in range(4):
                X("lead", 0, i * 0.35 - 0.525, 0.78, 1.6, 0.132, 0.065)


def arena_detail():
    B = local(447, 131, -0.047, 9)
    for i in [-1, 1]:
        B("stonebase", 0, 49.52 * i, -0.28, 91, 0.52, 1.51)
        B("riser", 0, 50 * i, 5.51, 92, 3, 0.62)
        B("dark", 0, 49.27 * i, 1.1, 56, 0.62, 4.11)
        for q in range(-42, 43, 2):
            B("frame", q, i * 49.53, 6.5, 0.087, 0.18, 6.42)
            B("frame", q, i * 49.66, 1.15, 0.095, 0.16, 4.34)
        for h0 in [2.94, 4.51, 8.3, 10.5, 12.6]:
            B("ash", 0, i * 49.52, h0, 81, 0.18, 0.10)
        for j in range(-46, 47, 4):
            B("dark", i * 45.13, j, 4, 0.39, 3.71, 8.1)
            B("ivory", i * 45.37, j, 0, 0.77, 0.52, 13)
        for j in [-36, -12, 12, 36]:
            B("slate", 0, j, 22.96, 19, 1.49, 0.19)
    for j in range(-47, 48):
        B("ash", j, 0, 14 + 9 * (1 - (j / 48) ** 2), 0.071, 104, 0.086)
    B("solar", 0, 0, 23, 7, 58, 0.16)
    for j in range(-29, 30, 2):
        B("ash", 0, j, 23.16, 7.2, 0.103, 0.13)


extra_palette.update(liyuan="ce9082", lyblue="6aaecd")

extra_palette.update(
    lytile="d9a496",
    lyslab="e9c3ab",
    lygrout="b47c6f",
    lyshade="8c5b54",
    lyhood="40b6c7",
    lyrib="528496",
    lyglass="79a2a6",
    lyrail="b6b9b8",
    mltile="d66731",
    mllip="df7b4c",
    mlsoff="dddcd3",
    mlgranite="c3c0b9",
    mlwindow="304452",
    mlsteel="30363a",
    mlshadow="1a2e36",
    lySeat="2e69a1",
    lyCove="546262",
    lyGold="c9bf84",
    mlLeaf="4c6337",
    mlLeaf2="6e7b44",
    mlLeaf3="394f34",
    mlTint="47758e",
)


def meal_ribbon(m, P, u0, u1, v, y0, y1, w, t):
    # Closed sloping section. Used for stair stringers, glazing and handrails.
    a, b, c, d = [
        P(u, v + sg * w / 2, y)
        for u, sg, y in [(u0, -1, y0), (u0, 1, y0), (u1, 1, y1), (u1, -1, y1)]
    ]
    e, f, g, h = [(x, y + t, z) for x, y, z in (a, b, c, d)]
    face(m, e, f, g, h)
    face(m, d, c, b, a)
    for x, y, z, q in [(a, b, f, e), (b, c, g, f), (c, d, h, g), (d, a, e, h)]:
        face(m, x, y, z, q)


extra_palette.update(
    w10Sill="e4dbcd",
    w10Screen="bc9468",
    w10Cut="d4c19e",
    w10Tint="e26044",
    w10Deck="397eb3",
    w10Crete="b69b7d",
    w10Soil="895941",
    w10Aqua="506767",
    w10Smoky="384a52",
    w10Flower="e8cf42",
    w10Crown="f5de54",
    w10Field="839744",
    w10Leaf="617a34",
    w10Bed="5a712e",
    w10Gate="4b4646",
    w10Bin="418a75",
    w10Terra="9b856b",
)


extra_palette.update(
    w11Tin="a16350",
    w11Ivory="efefe7",
    w11Canopy="bf4249",
    w11Sky="2689bc",
    w11Blue="516371",
    w11Pane="70868c",
    w11Sand="c3b4a1",
    w11Warm="d5b997",
    w11Wood="af593b",
    w11Slat="ce7c51",
    w11Notice="ffc341",
    w11Red="a82a20",
    w11Leaf="426544",
    w11White="ede9da",
    w11Ink="313735",
    w11Stair="b32e27",
    w11Teal="46b3bd",
    w11Seal="704336",
)


def red9(key, pg, y):
    extra_palette.update(
        ct9Red="c65948",
        ct9Rib="a44539",
        ct9Cream="ebdcb5",
        ct9Roof="717981",
        x11Flange="dfd7b9",
        x11Shade="423d38",
        x11Trough="a4a4a0",
        x11Pale="dad2bc",
        x11Grill="88705b",
        x11Navy="28374f",
        x11Steel="565654",
        x11Teal="557c82",
        ct9Glass="364958",
        ct9Lint="352d29",
    )
    long = key == "1412364014"

    def build(u, v, w, d):
        X, Z = ct9xy(int(long), u, v)
        B = local(X, Z, _ct9ang, y)

        def P(a, b, c):
            return pt(uv(X, Z, _ct9ang, a, b), y + c)

        roof = 14.36
        B("ct9Red", w / 2, d / 2, -1.5, w, d, 12.48)
        B("ct9Cream", w / 2, d / 2, 10.98, w, d, 3.38)
        B("ct9Rib", w / 2, d / 2, -0.5, w + 0.13, d + 0.13, 1.18)
        B("ct9Cream", w / 2, d / 2, 10.87, w + 0.17, d + 0.17, 0.18)
        B("w10Sill", w / 2, d / 2, roof - 0.25, w + 3.08, d + 3.08, 0.179)
        B("ct9Roof", w / 2, d / 2, roof - 0.071, w + 3.15, d + 3.15, 0.071)
        # Hip planes with the ridge in the long direction.
        K = [
            P(-1.585, -1.585, roof),
            P(w + 1.585, -1.585, roof),
            P(w + 1.585, d + 1.585, roof),
            P(-1.585, d + 1.585, roof),
        ]
        if w > d:
            A, C = P(9, d / 2, roof + 3.38), P(w - 9, d / 2, roof + 3.38)
        else:
            A, C = P(w / 2, 9, roof + 3.38), P(w / 2, d - 9, roof + 3.38)
            K = [K[0], K[3], K[2], K[1]]
        face("ct9Roof", K[0], K[1], C, A)
        face("ct9Roof", K[2], K[3], A, C)
        tri("ct9Roof", K[1], K[2], C)
        tri("ct9Roof", K[3], K[0], A)
        if w > d:
            B("ash", w / 2, d * 0.5, roof + 3.36, w - 17.83, 0.154, 0.1)
        else:
            B("ash", w * 0.5, d / 2, roof + 3.36, 0.154, d - 17.83, 0.1)
        for side, (a, b, angle, L) in enumerate(
            [(0, 0, 0, w), (w, 0, pi / 2, d), (w, d, pi, w), (0, d, -pi / 2, d)]
        ):
            J = local(*uv(X, Z, _ct9ang, a, b), _ct9ang + angle, y)
            end = side % 2 == int(long)

            # Shadow gap beneath the white eaves and rainwater pipe, as visible on image 7.
            J("x11Flange", L * 0.5, -1.525, 14.114, L + 3.07, 0.098, 0.149)
            J("x11Trough", L * 0.5, -1.59, 14.294, L + 3.16, 0.041, 0.073)
            J("x11Shade", L * 0.5, -0.173, 14.018, L, 0.222, 0.105)
            if side in (0, 1):
                drain = 0.33 if side == 1 else L - 0.42
                J("x11Trough", drain, -0.267, 0.37, 0.092, 0.093, 13.757)
                for l11 in range(5):
                    J("x11Steel", drain, -0.193, 0.8 + l11 * 3.2, 0.124, 0.349, 0.058)
            if long and side == 0:
                # Pic 6 shows grouped openings with red structural piers, recessed
                # air-conditioning units, perforated screens and a continuous pale upper band.
                n11 = 13
                pitch11 = (L - 3.6) / n11
                for i11 in range(n11):
                    u11 = (i11 + 0.5) * pitch11
                    for lev in range(4):
                        if lev == 0 and i11 in (6, 7):
                            continue
                        h11 = 0.68 + lev * 3.35
                        mat11 = "ct9Cream" if lev == 3 else "ct9Red"
                        J("x11Shade", u11, -0.104, h11, pitch11 - 0.033, 0.101, 3.31)
                        J(mat11, u11 - pitch11 * 0.5 + 0.157, -0.416, h11, 0.315, 0.832, 3.35)
                        J(mat11, u11, -0.405, h11, pitch11 - 0.013, 0.81, 1.159)
                        J(
                            "ct9Cream" if lev == 3 else "ct9Rib",
                            u11,
                            -0.477,
                            h11 + 1.134,
                            pitch11 - 0.011,
                            0.834,
                            0.071,
                        )
                        J(
                            "x11Flange" if lev == 3 else "ct9Red",
                            u11,
                            -0.408,
                            h11 + 3.04,
                            pitch11 - 0.009,
                            0.815,
                            0.31,
                        )
                        # Split grille and shaded balcony with a protruding machine shelf.
                        J(
                            ("w10Smoky", "w11Pane", "ct9Glass", "w10Aqua")[(i11 * 3 + lev) % 4],
                            u11 + 0.38,
                            -0.222,
                            h11 + 1.23,
                            1.87,
                            0.105,
                            1.773,
                        )
                        J("lyrail", u11 + 0.36, -0.296, h11 + 1.23, 0.046, 0.06, 1.769)
                        J("lyrail", u11 + 0.36, -0.302, h11 + 2.59, 1.87, 0.054, 0.062)
                        for a11 in range(13):
                            J(
                                "x11Grill",
                                u11 - 1.45,
                                -0.792,
                                h11 + 0.29 + a11 * 0.21,
                                1.102,
                                0.103,
                                0.092,
                            )
                        J("x11Shade", u11 - 1.45, -0.773, h11 + 0.155, 1.16, 0.06, 2.783)
                        J("x11Pale", u11 + 1.694, -0.748, h11 + 1.22, 0.993, 0.57, 0.68)
                        J("x11Trough", u11 + 1.706, -1.057, h11 + 1.278, 0.562, 0.054, 0.53)
                        for a11 in range(6):
                            J(
                                "x11Steel",
                                u11 + 1.709,
                                -1.097,
                                h11 + 1.334 + a11 * 0.074,
                                0.507,
                                0.024,
                                0.023,
                            )
                        J(
                            "ct9Rib" if lev != 3 else "x11Flange",
                            u11 + 1.719,
                            -0.654,
                            h11 + 1.098,
                            1.172,
                            0.978,
                            0.096,
                        )
                # Bridge the corner without filling its open side with standard windows.
                J("ct9Cream", L - 1.8, -0.167, 0.656, 3.6, 0.346, 13.536)
                for a11 in (L - 3.462, L - 0.115):
                    J("ct9Cream", a11, -0.623, 0.49, 0.248, 1.061, 13.66)
                for lev in range(4):
                    h11 = 0.67 + lev * 3.35
                    J("x11Shade", L - 1.79, -0.421, h11 + 0.31, 3.074, 0.194, 2.786)
                    J("ct9Cream", L - 1.807, -0.574, h11, 3.605, 1.144, 0.365)
                    J("x11Steel", L - 1.785, -1.01, h11 + 1.331, 3.116, 0.073, 0.063)
                    for t11 in range(16):
                        J(
                            "x11Trough",
                            L - 3.26 + t11 * 0.197,
                            -1.01,
                            h11 + 0.358,
                            0.042,
                            0.049,
                            0.982,
                        )
                J("x11Navy", L - 2.57, -1.161, 7.463, 1.08, 0.071, 0.274)
                if "lettering" in globals():
                    lettering(
                        "23公寓",
                        "w11White",
                        *uv(X, Z, _ct9ang, L - 2.57, -1.206),
                        pi + _ct9ang,
                        y + 7.6,
                        0.149,
                        0.191,
                    )
                continue
            if long and side == 1:
                # Outside gallery faces the approach to the long block from the playing field.
                for a11 in (0.156, 6.79):
                    J("ct9Cream", a11, -0.676, 0.536, 0.337, 1.338, 13.58)
                for lev in range(4):
                    h11 = 0.67 + lev * 3.35
                    J("x11Shade", 3.5, -0.234, h11 + 0.264, 6.717, 0.167, 2.851)
                    for i11 in range(3):
                        J("x11Shade", 1.51 + i11 * 1.84, -0.349, h11 + 0.495, 1.67, 0.075, 2.236)
                        J("x11Trough", 1.51 + i11 * 1.84, -0.42, h11 + 0.51, 0.051, 0.052, 2.223)
                    J("ct9Cream", 3.451, -0.718, h11, 6.906, 1.409, 0.364)
                    J("ct9Cream", 3.451, -0.62, h11 + 3.027, 6.906, 1.182, 0.332)
                    J("x11Steel", 3.44, -1.236, h11 + 1.338, 6.463, 0.084, 0.068)
                    for i11 in range(33):
                        J(
                            "x11Trough",
                            0.343 + i11 * 0.194,
                            -1.236,
                            h11 + 0.349,
                            0.042,
                            0.039,
                            0.978,
                        )
                    for i11 in range(4):
                        x11 = 1.37 + 1.187 * i11 + 0.19 * cos(lev * 3.9 + i11)
                        J(
                            ("w11White", "w11Blue", "w11Sand", "x11Teal")[(i11 + lev) % 4],
                            x11,
                            -1.303,
                            h11 + 0.729,
                            0.488,
                            0.048,
                            0.647 - 0.089 * cos(x11),
                        )
                        J("x11Flange", x11, -1.242, h11 + 1.35, 0.496, 0.17, 0.04)
            count = round(L / 4.12)
            if long and end:
                J("ct9Cream", L * 0.5, -0.053, 0.68, L, 0.15, 13.43)
            for k in range(count):
                c = (k + 0.5) * L / count

                if not end and (not long or side == 2 or k not in (count // 2 - 1, count // 2)):
                    # XHS 2025-07-12, red parapets, dark balconies and stacked honey-colour screens.
                    # Keep alternate windows visible on the street rather than wrapping the end walls.
                    w10 = L / count
                    J("ct9Rib", c - w10 * 0.5, -0.12, 0.7, 0.17, 0.245, 10.16)
                    J("ct9Cream", c - w10 * 0.5, -0.12, 10.87, 0.17, 0.245, 3.27)
                    for level in range(4):
                        y10 = 0.68 + level * 3.35
                        J(
                            ("ct9Lint", "w10Smoky", "w10Aqua", "ct9Lint")[
                                (k + 3 * level + side) % 4
                            ],
                            c,
                            -0.069,
                            y10 + 0.34,
                            w10 - 0.15,
                            0.092,
                            2.93,
                        )
                        J(
                            "w10Sill" if level == 3 else ("ct9Red" if k % 3 else "w10Tint"),
                            c,
                            -0.269,
                            y10,
                            w10 - 0.04,
                            0.444,
                            1.33,
                        )
                        J(
                            "w10Cut" if level == 3 else "ct9Rib",
                            c,
                            -0.26,
                            y10 + 1.31,
                            w10 - 0.03,
                            0.53,
                            0.049,
                        )

                        if (k + level * 3 + side + int(u)) % 5 in (1, 2):
                            frac = 0.43 + 0.38 * sin(2.7 * k + 1.72 * level + side)
                            J(
                                ("w11Sand", "w11Blue", "w11Pane", "w11Warm")[
                                    (k + 7 * level + side) % 4
                                ],
                                c + w10 * (1 - frac) * 0.44,
                                -0.126,
                                y10 + 1.33,
                                w10 * frac * 0.9,
                                0.017,
                                1.821,
                            )
                        if k % 2 == 1:
                            J("ct9Lint", c, -0.294, y10 + 1.33, w10 - 0.34, 0.081, 0.071)
                            for u11 in (-1.45, 1.45):
                                J("w10Cut", c + u11, -0.277, y10 + 1.33, 0.048, 0.084, 1.82)

                        if k % 2 == 0:
                            J("ct9Lint", c, -0.526, y10 + 0.22, 2.32, 0.092, 2.98)
                            for a10 in (-1.14, 1.14):
                                J("w10Cut", c + a10, -0.63, y10 + 0.19, 0.064, 0.17, 3.02)

                            # Visible sloping louver lips and the shadow under each blade.
                            for j10 in range(18):
                                z11 = y10 + 0.23 + 0.167 * j10

                                def u11p(x10, v10, h10):
                                    return pt(
                                        uv(*uv(X, Z, _ct9ang, a, b), _ct9ang + angle, x10, v10),
                                        y + h10,
                                    )

                                key11 = "w10Screen" if (j10 + level) % 4 else "w10Cut"
                                p11, q11 = u11p(c - 1.13, -0.709, z11), u11p(c + 1.13, -0.709, z11)
                                face(
                                    key11,
                                    p11,
                                    q11,
                                    u11p(c + 1.13, -0.569, z11 + 0.062),
                                    u11p(c - 1.13, -0.569, z11 + 0.062),
                                )
                                face(
                                    "w10Cut",
                                    q11,
                                    p11,
                                    u11p(c - 1.13, -0.709, z11 - 0.031),
                                    u11p(c + 1.13, -0.709, z11 - 0.031),
                                )
                                face(
                                    "w11Seal",
                                    u11p(c + 1.13, -0.709, z11 - 0.031),
                                    u11p(c - 1.13, -0.709, z11 - 0.031),
                                    u11p(c - 1.13, -0.569, z11 + 0.038),
                                    u11p(c + 1.13, -0.569, z11 + 0.038),
                                )
                            J("w10Cut", c, -0.666, y10 + 3.19, 2.37, 0.181, 0.046)
                            J("w11Seal", c, -0.666, y10 + 0.173, 2.37, 0.181, 0.046)

                        else:
                            for a10 in (-0.74, 0.0, 0.74):
                                J("ash", c + a10, -0.144, y10 + 1.27, 0.045, 0.055, 2.01)
                            J("ash", c, -0.165, y10 + 2.75, w10 - 0.2, 0.045, 0.048)
                    continue
                if not end:
                    J("ct9Rib", c - 1.66, -0.076, 0.69, 0.22, 0.164, 10.14)
                for level in range(4):
                    if end and not long and side == 0 and k == count // 2:
                        continue
                    if end and long and side == 1 and c < 7.5:
                        continue
                    if end and long and side == 3 and 14 < d - c < 23:
                        continue
                    if end and k not in (1, count // 2, count - 2):
                        continue
                    h = 1.39 + 3.35 * level
                    width = 1.06 if end else 2.34
                    J("ct9Lint", c, -0.174, h, width + 0.23, 0.128, 1.68)
                    J("ct9Glass", c, -0.25, h + 0.082, width, 0.08, 1.49)
                    J("ash", c, -0.299, h + 0.093, 0.062, 0.041, 1.49)
                    J("ash", c, -0.302, h + 1.13, width, 0.05, 0.052)
                    J("ct9Cream", c, -0.236, h - 0.061, width + 0.29, 0.41, 0.104)
                if not end and k % 2 == 0:
                    for h in (3.48, 6.83, 10.18):
                        J("AC", c, -0.242, h, 0.86, 0.421, 0.52)
                        J("steel", c - 0.09, -0.465, h + 0.06, 0.47, 0.027, 0.398)
            if not long and side == 0:
                J("ct9Rib", L * 0.5, -0.26, 0.45, 5.1, 0.66, 10.43)
                J("ct9Glass", L * 0.5, -0.62, 0.42, 3.72, 0.12, 2.79)
                for e in (-1.82, 0, 1.82):
                    J("lyrail", L * 0.5 + e, -0.702, 0.42, 0.092, 0.075, 2.81)

                # Pic 7: the street ends are mostly uninterrupted red render.
                # Small paired white sashes with one dark plaque; no tall stair curtain wall.
                for lev in (1, 2, 3):
                    h11 = 1.437 + 3.35 * lev
                    J("x11Shade", L * 0.5, -0.138, h11, 2.213, 0.221, 1.34)
                    J("w10Smoky", L * 0.5, -0.277, h11 + 0.078, 2.074, 0.09, 1.184)
                    for a11 in (-1.06, 0.0, 1.06):
                        J("w11White", L * 0.5 + a11, -0.347, h11, 0.061, 0.056, 1.345)
                    for hh11 in (0.0, 1.305):
                        J("w11White", L * 0.5, -0.344, h11 + hh11, 2.199, 0.063, 0.055)
                    J("x11Trough", L * 0.5, -0.347, h11 - 0.046, 2.297, 0.291, 0.062)
                J("x11Navy", L * 0.5, -0.21, 9.822, 1.267, 0.131, 0.462)
                if "lettering" in globals():
                    lettering(
                        "24公寓",
                        "w11White",
                        *uv(X, Z, _ct9ang, L * 0.5, -0.291),
                        pi + _ct9ang,
                        y + 10.047,
                        0.205,
                        0.229,
                    )
                J("ct9Cream", L * 0.5, -1.16, 3.22, 5.7, 2.41, 0.24)
                J("ct9Rib", L * 0.5, -2.398, 3.25, 5.78, 0.12, 0.126)
                for c11 in (-1.35, 1.35):
                    J("lyrail", L * 0.5 + c11, -1.59, 3.148, 0.77, 0.206, 0.08)
                    J("glow", L * 0.5 + c11, -1.59, 3.141, 0.66, 0.168, 0.014)
                J("stonebase", L * 0.5, -1.17, -0.28, 5.3, 2.34, 0.72)
                for z0 in range(2):
                    J("riser", L * 0.5, -2.49 - 0.34 * z0, -0.26, 5.32, 0.353, 0.57 - 0.14 * z0)
            for c in (0.42, L - 0.42):
                J("ct9Cream", c, -0.156, 0.54, 0.12, 0.13, 13.71)

    if long:
        build(0, 0, 65.0, 25.0)
    else:
        for i in (0, 42, 84):
            build(i, 0, 28.0, 46.0)
        for i in (35, 77):
            B = local(*ct9xy(0, i, 40), _ct9ang, y)
            B("ct9Cream", 0, 0, -0.4, 14, 4, 4.28)
            B("ct9Roof", 0, 0, 3.88, 14, 4.36, 0.23)
            for u in range(-6, 7, 3):
                B("ct9Glass", u, -2.02, 0.94, 1.92, 0.08, 2.2)
    # Ground apron between the buildings and the road. The stair end of the
    # long block is visibly a cream bay with a stack of four shadowed landings.
    B = local(*ct9xy(int(long), 0, 0), _ct9ang, y)
    if long:
        for j in range(4):
            B("ct9Lint", -0.20, 18.7, 0.76 + 3.36 * j, 0.21, 7.25, 2.72)
            B("ct9Glass", -0.32, 18.7, 1.32 + 3.36 * j, 0.10, 6.61, 2.06)
            for k9 in range(18):
                B("steel", -0.54, 15.25 + k9 * 0.4, 0.76 + 3.36 * j, 0.055, 0.052, 0.87)
            B("lyrail", -0.54, 18.64, 1.62 + 3.36 * j, 0.078, 7.16, 0.056)
            B("ct9Cream", -0.36, 18.64, 0.55 + 3.36 * j, 0.71, 7.5, 0.24)

    if long:
        B("ct9Rib", 32.5, -0.48, 0.48, 6.44, 1.05, 3.38)
        B("ct9Glass", 32.5, -1.07, 0.38, 5.66, 0.17, 2.93)
        for q10 in (-2.8, -1.4, 0, 1.4, 2.8):
            B("w10Sill", 32.5 + q10, -1.181, 0.4, 0.068, 0.124, 2.92)
        B("w10Sill", 32.5, -1.8, 3.29, 7.04, 3.74, 0.236)
        B("ct9Rib", 32.5, -3.71, 3.32, 7.04, 0.12, 0.19)
        B("stonebase", 32.5, -1.84, -0.23, 6.5, 3.69, 0.62)
        B("riser", 32.5, -3.85, -0.24, 6.5, 0.35, 0.497)

    # Paving panels at the street edge. Suppress the generic lawn in the three entry courts.
    for ctr in [32.5] if long else [14.0, 56.0, 98.0]:
        d9 = 7.5 if long else 7.0
        n9 = 20 if long else 7
        for i in range(n9):
            u9 = ctr + (i - (n9 - 1) * 0.5) * 3.08
            x9, z9 = ct9xy(int(long), u9, -d9 * 0.5)
            b9 = H(x9, z9) - y
            B("stone", u9, -d9 * 0.5, b9 - 0.46, 3.072, d9, 0.594)
            B("ash", u9, -d9 * 0.51, b9 + 0.135, 0.022, d9 * 0.98, 0.012)
    avoid.append(pg.buffer(2.8))
