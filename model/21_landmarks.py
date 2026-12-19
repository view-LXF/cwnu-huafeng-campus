def _library_front_clearance():
    # Remove stochastic forest instances from the paved approach and narrow
    # central view corridor, leaving the avenue, beds and woods on the sides.
    a = 0.675 - pi

    def keep(t):
        x, y, z, size = t[:4]
        u = (x - 248.66) * cos(a) + (z + 543.10) * sin(a)
        v = -(x - 248.66) * sin(a) + (z + 543.10) * cos(a)
        if v > 27 and v < 86 and abs(u) < 12 and size > 2.9:
            return False
        if 0 < v < 26 and abs(u) < 45 and size > 2:
            return False
        return True

    trees[:] = [t for t in trees if keep(t)]


_library_front_clearance()

"""Reference-derived refinements to the three principal facades. Units in metres."""
extra_palette = globals().get("extra_palette", {})
extra_palette.update(reflectglass="acc4cf", reflectpane="91b1bf", mottogold="f6cc71")


def _huafeng_facades():
    rng = random.Random(1403)
    count = sum(map(len, mesh.values()))
    B = local(384.5, -627.6, axis, 14.4)

    def A(u, v, y):
        return pt(axispt(u, v), y + 14.4)

    def band(m, u, v, y, w, h):
        panel(m, *axispt(u, v), axis, w, 14.4 + y, h)

    def post(m, u, v, y, r, h, n=16):
        disk(m, *axispt(u, v), 14.4 + y, r, h, n)

    def letter(msg, m, u, v, y, w, d, vertical=False):
        lettering(msg, m, *axispt(u, v), axis, y + 14.4, w, d, vertical)

    def rod(m, p, q, r, n=6):
        # Lightweight round sections for inclined handrails and lamp lattices.
        p = np.array(p)
        q = np.array(q)
        d = q - p
        d /= np.linalg.norm(d)
        t = np.cross(d, [0, 1, 0] if abs(d[1]) < 0.95 else [1, 0, 0])
        t /= np.linalg.norm(t)
        s = np.cross(d, t)
        profile = [r * (cos(j * 2 * pi / n) * s + sin(j * 2 * pi / n) * t) for j in range(n)]
        for i, j in enumerate(profile):
            a = profile[i - 1]
            face(m, tuple(p + a), tuple(p + j), tuple(q + j), tuple(q + a))

    def bay(u, v, b, w, h, n):
        # outer jamb return and recessed sash with split fanlight
        B("dark", u, v - 0.14, b, w, 0.04, h)
        for i in (-1, 1):
            B("frame", u + i * (w - 0.085) / 2, v + 0.012, b, 0.085, 0.22, h)
        B("ivory", u, v + 0.084, b - 0.03, w + 0.16, 0.46, 0.107)
        B("frame", u, v + 0.012, b + h - 0.065, w, 0.24, 0.073)
        B("frame", u, v + 0.022, b + 0.708 * h, w, 0.176, 0.074)
        pitch = (w - 0.15) / n
        for j in range(n):
            x = u + (j - (n - 1) * 0.5) * pitch
            if j:
                B("frame", x - pitch * 0.5, v + 0.005, b + 0.04, 0.075, 0.18, h - 0.08)
            k = rng.random()
            shade = (
                "glass"
                if k < 0.22
                else "skyglass"
                if k < 0.84
                else "reflectpane"
                if k < 0.96
                else "dark"
            )
            band(shade, x, v - 0.064, b + h * 0.725, pitch - 0.045, h * 0.25)
            if k < 0.1 and n > 2:
                # One slid-open sash revealing a deep cavity behind the moving glass.
                band("dark", x, v - 0.085, b + 0.074, pitch - 0.04, h * 0.65)
                B("steel", x + 0.23 * pitch, v + 0.045, b + 0.10, 0.043, 0.07, h * 0.65)
                band("glass", x + 0.34 * pitch, v - 0.01, b + 0.095, pitch * 0.24, h * 0.65)
            else:
                band(shade, x, v - 0.055, b + 0.071, pitch - 0.044, h * 0.68)
            if j % 2 and n > 2:
                band("steel", x - pitch * 0.38, v + 0.086, b + 0.66, 0.042, 0.24)

    # Eight pink classroom levels. Narrow high-level row and setback penthouse.
    for sg in [-1, 1]:
        for j in range(9):
            y = j * 3.85
            upper = j == 8
            m = "ivory" if upper else "rose"
            n = 13 if upper else 4
            start = 3.03 if j >= 4 else 15.79
            n = n if j >= 4 else 2
            w = 1.01 if upper else 5.58
            p = (28.98 - start) / n
            h = 1.95 if upper else 2.33
            b = 0.94 if upper else 0.76
            u = sg * (start + 28.98) * 0.5
            B(m, u, -0.275, y, 28.98 - start, 0.75, b)
            B(m, u, -0.275, y + b + h, 28.98 - start, 0.75, 3.85 - b - h)
            for i in range(n + 1):
                edge = i in (0, n)
                x = start + i * p
                if edge:
                    x += (1 if i == 0 else -1) * (p - w) * 0.25
                B(m, sg * x, -0.275, y + b, (p - w) * (0.5 if edge else 1), 0.75, h)
                if i < n:
                    bay(sg * (start + (i + 0.5) * p), -0.027, y + b, w, h, 2 if upper else 6)
            B("ivory", u, 0.132, y + 0.027, 28.98 - start, 0.24, 0.152)
            B("column", u, 0.115, y + 0.18, 28.98 - start, 0.074, 0.042)
            if upper:
                for i in range(7):
                    band("stone", u, 0.113, y + 0.55 * i + 0.18, 28.98 - start, 0.019)
            B("ivory", sg * 28.98, -0.255, y, 0.122, 0.79, 3.85)
        # Roof edge coping and underside close the existing unsealed roof skin.
        for a, b, y1, y2 in [(0, 6, 35.7, 39.2), (6, 30, 39.2, 38.5)]:
            for dy, m in [(-1, "stone"), (0.035, "ivory")]:
                face(
                    m,
                    A(sg * a, 1.42, y1 + dy),
                    A(sg * a, -25.82, y1 + dy),
                    A(sg * b, -25.82, y2 + dy),
                    A(sg * b, 1.42, y2 + dy),
                )
            for i in range(2):
                v = 1.54 + i * 0.047
                d = 0.18 + i * 0.52
                face(
                    "stone",
                    A(sg * a, v, y1 - d),
                    A(sg * b, v, y2 - d),
                    A(sg * b, v, y2 - d - 0.054),
                    A(sg * a, v, y1 - d - 0.054),
                )
        face(
            "ivory",
            A(sg * 30, 1.5, 38.5),
            A(sg * 30, -25.82, 38.5),
            A(sg * 30, -25.82, 37.5),
            A(sg * 30, 1.5, 37.5),
        )
        # Inner roof beam and masonry cap
        B("ivory", sg * 16, -12.55, 34.84, 26, 25.4, 0.31)
        for j in range(19):
            x = sg * (6.1 + j * 1.25)
            B("AC", x, -12, 39.22 - (abs(x) - 6) * 0.7 / 24, 0.055, 27, 0.078)
        for j in range(8):
            B("ivory", sg * (7.5 + j * 2.76), -1.22, 35.12, 0.09, 0.14, 2.07)

    def glazed(u, v, b, w, h, n, rows):
        pitch = w / n
        ht = h / rows
        B("dark", u, v - 0.22, b, w, 0.12, h)
        for j in range(n + 1):
            B("steel", u + j * pitch - w / 2, v + 0.004, b, 0.047, 0.107, h)
        for j in range(rows + 1):
            B("steel", u, v + 0.006, b + j * ht, w, 0.103, 0.044)
        for j in range(n):
            for i in range(rows):
                x = u + (j + 0.5) * pitch - w / 2
                y = b + i * ht
                band(
                    "reflectglass" if rng.random() > 0.129 else "reflectpane",
                    x,
                    v - 0.035,
                    y,
                    pitch - 0.02,
                    ht - 0.018,
                )
                if (i == rows - 1 or i == 1) and j % 3 == 1:
                    band("dark", x, v + 0.024, y + ht - 0.39, pitch - 0.08, 0.29)
                    B("frame", x, v + 0.135, y + ht - 0.18, pitch - 0.074, 0.18, 0.086)

    glazed(0, 0.44, 14.57, 6.09, 20.94, 6, 12)
    glazed(0, 0.47, 3.62, 30.9, 9.14, 30, 6)
    for i in range(6):
        x = 6 * (i - 2.5)
        post("column", x, 2.54, -0.09, 0.629, 13.24, 40)
        for h in [0, 0.18, 12.46]:
            post("tread", x, 2.54, h, 0.69, 0.16, 36)
        for j in range(11):
            post("tread", x, 2.54, 1 + j * 1.045, 0.636, 0.019, 32)
    B("column", 0, 1.44, 12.65, 31.72, 4.52, 1.91)
    B("slate", 0, 1.47, 14.56, 31.91, 4.76, 0.19)
    B("slate", 0, 1.55, 12.58, 31.83, 4.56, 0.13)
    for i in range(19):
        band("tread", (i - 9) * 1.68, 3.722, 12.72, 0.021, 1.8)
    for i in range(2):
        band("tread", 0, 3.722, 13.31 + 0.64 * i, 31.63, 0.021)
    # Eight metal relief characters on the projecting stone lintel. The gap
    # between the inner groups clears the three central poles on the monument axis.
    for x, ch in zip([-12.33, -9.74, -6.7, -4.19, 4.19, 6.7, 9.74, 12.33], "勤奋求实敬业创新"):
        letter(ch, "bronze", x + 0.03, 3.753, 13.539, 1.744, 0.0)
        offset = len(mesh["mottogold"])
        letter(ch, "mottogold", x, 3.852, 13.606, 1.744, 0.0)
        triangles = mesh["mottogold"][offset:]
        edges = set()
        for j in range(0, len(triangles), 3):
            for a, b in ((j, j + 1), (j + 1, j + 2), (j + 2, j)):
                edge = tuple(sorted([triangles[a], triangles[b]]))
                if edge in edges:
                    edges.remove(edge)
                else:
                    edges.add(edge)

        def ret(p):
            return p[0] + sin(axis) * 0.153, p[1], p[2] - cos(axis) * 0.153

        for p, q in sorted(edges):
            face("gold", p, q, ret(q), ret(p))
    for sg in [-1, 1]:
        for j in range(31):
            u = sg * (3.05 + j * 0.848)
            band("stone", u, 0.118, 30.99, 0.012, 3.84)
        # Narrow pale ceramic strips between the classroom floors.
        for j in range(8):
            u = sg * (16.0 if j >= 4 else 22.38)
            w = 25.94 if j >= 4 else 13.18
            B("ivory", u, 0.105, j * 3.85 + 3.681, w, 0.073, 0.069)
            band("ivory", u, 0.111, j * 3.85 + 0.429, w, 0.025)
    # Perimeter joints in the stone treads and slender anti-slip strips
    for i in range(21):
        v = 17 + i * 0.55
        y = 0.07 - i * 0.116
        for dd in [0.118, 0.181]:
            B("tread", 0, v + dd, y + 0.009, 48.84, 0.022, 0.009)
        for sg in [-1, 1]:
            for j in range(1 if i < 6 else 3, 11):
                B("slate", sg * (j * 2.28 - 0.62 * (i % 2)), v, y + 0.004, 0.014, 0.447, 0.009)

    B("dark", 0, -0.09, -0.2, 31.71, 0.59, 3.89)
    for j in range(-5, 6):
        x = j * 2.42
        for sg in [-1, 1]:
            B("steel", x + sg * 1.18, 1.8, 0.08, 0.09, 0.25, 3.38)
            band("dark" if j % 2 else "glass", x + sg * 0.58, 1.765, 0.08, 1.15, 3.38)
            B("steel", x + sg * 0.143, 1.89, 0.77, 0.041, 0.068, 1.1)
        B("steel", x, 1.8, 0.08, 0.059, 0.18, 3.38)
        B("frame", x, 1.818, 2.68, 2.42, 0.17, 0.057)
        band("red", x, 1.824, 1.01, 2.35, 0.038)
    B("column", 0, 3.1, 3.43, 28, 4.8, 0.49)
    B("tread", 0, 3.1, 3.91, 28.23, 5.06, 0.12)
    # Stone rail in front of the three flagpoles.
    B("column", 0, 16.1, 0.11, 10.54, 0.43, 0.65)
    B("ivory", 0, 16.08, 0.95, 10.6, 0.24, 0.21)
    for i in range(6):
        x = 2.05 * (i - 2.5)
        B("ivory", x, 16.06, 0.11, 0.31, 0.38, 1.27)
        B("frame", x, 16.06, 1.31, 0.39, 0.42, 0.11)
        post("ivory", x, 16.06, 1.42, 0.16, 0.14, 12)
    # Open gallery stair towers, cut into the mapped footprint.
    for side, k in [(-1, "18526502"), (1, "18526503")]:
        x0 = 27.4 if side < 0 else 30.4
        shell_orig = buildings[k][0]
        cut = Polygon(
            [
                axispt(side * x, v)
                for x, v in [(x0 - 4, 5.5), (x0 + 7.75, 5.5), (x0 + 7.75, 25), (x0 - 4, 25)]
            ]
        )
        wing = shell_orig.difference(cut).buffer(0)
        rs = random.getstate()
        try:
            random.seed(95 + side)
            for part in sh.get_parts(wing):
                if part.area > 2:
                    shell(part, "rose", 14.4, 4, 3.85, "rose")
        finally:
            random.setstate(rs)
        cx = side * (x0 + 3.7)
        for j in range(5):
            y = j * 3.85
            B("stone", cx, 8.8, y - 0.2, 8.23, 6.68, 0.31)
            B("stone", cx, 18.02, y - 0.2, 8.23, 3.42, 0.31)
            if j in (0, 4):
                B("stone", cx, 14.2, y - 0.2, 8.23, 4.12, 0.31)
            B("ivory", cx, 12.61, y - 0.2, 0.16, 14.4, 0.52)
            for i in [-1, 1]:
                B("rose", cx + 4.01 * i, 12.6, y - 0.2, 0.23, 14.4, 0.62)
            # landing profile with a shallow rounded projection
            pts = [
                axispt(cx + 4.11 * cos(i * pi / 22), 19.61 + 1.52 * sin(i * pi / 22))
                for i in range(23)
            ]
            landing = Polygon(pts)
            cap("stone", landing, 14.4 + y + 0.107)
            cap("ivory", landing, 14.4 + y - 0.36)
            for a, b in zip(pts, pts[1:]):
                wall("ivory", a, b, 14.4 + y - 0.36, 14.4 + y + 0.112)
                if j < 4:
                    beam("frame", a, b, 14.4 + y + 1.11, 0.067, 0.073)
                    for f in (0, 0.25, 0.5, 0.75):
                        disk(
                            "steel",
                            a[0] + f * (b[0] - a[0]),
                            a[1] + f * (b[1] - a[1]),
                            14.4 + y + 0.09,
                            0.023,
                            1.07,
                            5,
                        )
            if j >= 4:
                continue
            for v in (5.94, 10.41, 15.1, 19.54):
                for s in [-1, 1]:
                    B("rose", cx + 3.975 * s, v, y, 0.32, 0.41, 3.85)
            # alternating concrete stair flights, open treads visible at the sides
            for s in [-1, 1]:
                x = cx + 1.78 * s
                for i in range(12):
                    v = 14.18 + s * (i - 5.5) * 0.334
                    h = y + (s + 1) * 0.9625 + (i + 1) * 3.85 / 24
                    B("tread", x, v, h - 0.32, 3.36, 0.35, 0.32)
                    B("stone", x, v, h - 0.064, 3.39, 0.36, 0.074)
                    if i % 2 == 0:
                        post("steel", x + 1.52 * s, v, h, 0.029, 0.87, 6)
                rod(
                    "steel",
                    A(x + 1.52 * s, 14.18 - 1.97 * s, y + (s + 1) * 0.9625 + 0.945),
                    A(x + 1.52 * s, 14.18 + 1.97 * s, y + (s + 1) * 0.9625 + 2.87),
                    0.042,
                )
            B("stone", cx, 17.84, y + 1.62, 7.86, 3.41, 0.34)
            B("skyglass", cx, 5.68, y + 0.37, 6.2, 0.15, 2.94)
            for i in range(8):
                B("steel", cx + (i - 3.5) * 0.86, 5.8, y + 0.35, 0.053, 0.093, 3.03)
            B("rose", cx, 5.83, y + 3.29, 7.95, 0.46, 0.63)
        # Outer coping and guarded access walkway to the central block
        for j in range(4):
            B("rose", side * 29.9, 2.9, j * 3.85 - 0.18, 5.64, 6.48, 0.46)
            B("frame", side * 29.9, 5.92, j * 3.85 + 0.94, 5.61, 0.073, 0.077)
            for i in range(19):
                post("steel", side * (27.2 + i * 0.3), 5.95, j * 3.85 + 0.16, 0.029, 0.84, 6)

    # Main gate. Through openings are built as 48-sided stone rings rebated into a
    # dark inner opening, with an actual stone support under the lettering.
    for sg in [-1, 1]:
        u = sg * 15.8
        B("slate", u, 265, -5.83, 6.85, 6.82, 1.44)
        for s in [-1, 1]:
            B("sand", u + s * 2.07, 265, -4.42, 1.86, 6.04, 7.82)
            B("ivory", u + s * 2.07, 265, 2.81, 2.02, 6.28, 0.52)
            for j in range(12):
                band("stone", u + s * 2.07, 268.045, -4.16 + j * 0.59, 1.83, 0.026)
            B("stone", u + s * 2.58, 268.06, -4.34, 0.45, 0.2, 7.11)
            B("sand", u + s * 2.68, 265, 3.45, 0.58, 5.53, 4.39)
        B("sand", u, 265, 3.21, 6.36, 6.23, 0.72)
        B("ivory", u, 265, 3.68, 6.51, 6.45, 0.22)
        B("sand", u, 265, 8.10, 5.16, 5.99, 0.46)
        B("stone", u, 265, 8.56, 4.77, 5.57, 0.156)
        B("sand", u, 265, 8.71, 4.19, 5.05, 0.26)
        B("slate", u, 265, 8.97, 3.97, 4.81, 0.075)
        # Paired reveals, lower granite plinth and capstone drip course.
        for s in [-1, 1]:
            c = u + 2.07 * s
            for h, w, d, t, m in [
                (-4.48, 2.18, 6.51, 0.19, "tread"),
                (-4.29, 2.1, 6.4, 0.14, "stone"),
                (-4.15, 1.98, 6.30, 0.23, "sand"),
                (2.62, 2.04, 6.29, 0.076, "tread"),
                (2.70, 2.12, 6.35, 0.131, "stone"),
                (3.11, 2.19, 6.39, 0.145, "sand"),
            ]:
                B(m, c, 265, h, w, d, t)
            for off in (-0.58, 0.31):
                B("stone", c + off * s, 268.024, -3.94, 0.051, 0.046, 6.61)
            for j in range(11):
                h = -3.88 + j * 0.59
                B("column", u + 2.584 * s, 268.162, h, 0.464, 0.023, 0.016)
                B("column", u + 2.996 * s, 265, h, 0.033, 5.92, 0.014)
            # Two stepped stone pilasters flanking the circular opening.
            B("sand", u + 2.604 * s, 267.83, 3.89, 0.605, 0.62, 3.32)
            B("ivory", u + 2.604 * s, 267.838, 7.13, 0.661, 0.65, 0.122)
            B("sand", u + 2.522 * s, 267.81, 7.258, 0.486, 0.42, 0.406)
            B("stone", u + 2.337 * s, 268.033, 3.92, 0.056, 0.055, 3.19)
            B("stone", u + 2.248 * s, 268.031, 3.92, 0.029, 0.054, 4.11)
            for j in range(5):
                B("stone", u + 2.615 * s, 268.142, 4.25 + 0.576 * j, 0.581, 0.016, 0.02)
        B("tread", u, 265, 3.292, 6.439, 6.33, 0.097)
        B("sand", u, 265, 3.406, 6.44, 6.37, 0.187)
        B("ivory", u, 265, 3.585, 6.569, 6.491, 0.084)
        B("stone", u, 265, 3.861, 6.582, 6.537, 0.099)
        B("sand", u, 265, 3.959, 6.145, 6.34, 0.117)
        B("ivory", u, 265, 8.433, 5.33, 6.14, 0.118)
        for j in range(8):
            hh = 4.215 + j * 0.551
            dy = hh - 6.07
            dx = max(0, 1.19**2 - dy**2) ** 0.5
            for sign in [-1, 1]:
                band("stone", u + sign * (2.42 + dx) / 2, 268.017, hh, 2.42 - dx, 0.014)
        for j in range(-2, 3):
            xx = 0.811 * j
            dy = max(0, 1.19**2 - xx**2) ** 0.5
            for sign in [-1, 1]:
                band(
                    "stone", u + xx, 268.017, 6.07 + (dy if sign == 1 else -1.97), 0.019, 1.97 - dy
                )
        for j in range(-3, 4):
            band("stone", u + j * 0.884, 268.198, 3.458, 0.029, 0.117)
        # Recessed grille with a slim metal insert following the inner rim.
        for i in range(-6, 7):
            y = i * 0.139
            half = max(0, 0.96**2 - y * y) ** 0.5
            B("slate", u, 266.25, 6.07 + y, 2 * half, 0.126, 0.105)
        # Ogee-free square-to-circle cutout
        cy = 6.07
        for j in range(48):

            def r(i, v, radius=None):
                t = pi * i / 24
                co = cos(t)
                sn = sin(t)
                f = (
                    radius
                    if radius is not None
                    else min(2.53 / (abs(co) + 1e-7), 2.25 / (abs(sn) + 1e-7))
                )
                return A(u + co * f, 265 + v, cy + sn * f)

            for rad, deep in [(1.188, 3.025), (1.045, 2.997), (0.979, 2.922), (0.963, 2.75)]:
                face(
                    "tread" if rad < 1.11 else "stone",
                    r(j, deep, rad),
                    r(j + 1, deep, rad),
                    r(j + 1, deep - 0.031, rad - 0.035),
                    r(j, deep - 0.031, rad - 0.035),
                )
            for sign in [-1, 1]:
                d = sign * 3
                face("sand", r(j, d), r(j + 1, d), r(j + 1, d, 1.079), r(j, d, 1.079))
                face(
                    "stone",
                    r(j, d, 1.08),
                    r(j + 1, d, 1.08),
                    r(j + 1, d - sign * 0.114, 0.97),
                    r(j, d - sign * 0.114, 0.97),
                )
                face(
                    "ivory",
                    r(j, d, 1.16),
                    r(j + 1, d, 1.16),
                    r(j + 1, d + sign * 0.075, 1.085),
                    r(j, d + sign * 0.075, 1.085),
                )
            face(
                "slate",
                r(j, 2.886, 0.97),
                r(j + 1, 2.886, 0.97),
                r(j + 1, -2.886, 0.97),
                r(j, -2.886, 0.97),
            )
        for s in (-1, 1):
            B("sand", u + s * 2.475, 265, 3.89, 0.1, 5.96, 4.34)
        B("slate", u, 265, -5.52, 6.97, 6.97, 1.41)
        B("steel", u, 267.90, 5.11, 0.076, 0.11, 1.92)
        B("steel", u, 267.90, 6.035, 1.93, 0.11, 0.076)
        if sg < 0:
            B("sand", u, 265, -4.4, 2.49, 6.06, 7.7)
            for j in (-1, 0, 1):
                B("dark", u + j * 0.71, 268.06, -3.98, 0.49, 0.09, 6.58)
        for j in range(12):
            X = sg * (12.1 - j * 0.33)
            B("steel", X, 264.1, -5.28, 0.05, 0.23, 1.65)
            for k0 in (-4.9, -4.3, -3.8):
                B("ash", X, 264.1, k0, 0.34, 0.14, 0.06)
        for j in range(3):
            X, Z = axispt(sg * (8 + j * 1.85), 268.48)
            disk("frame", X, Z, 9.05, 0.39, 0.43, 16)
            disk("ivory", X, Z, 9.44, 0.51, 0.15, 16)
            tree(X, Z, 1.14, 4, 9.54)
        # Right post has a continuous solid sign backing and return around the sides.
        if sg > 0:
            B("sand", u, 265, -4.42, 2.49, 6.06, 7.77)
            B("tread", u, 268.08, -3.94, 2.54, 0.19, 7.15)
            B("frame", u, 268.245, -3.83, 2.36, 0.194, 6.95)
            for s in [-1, 1]:
                B("steel", u + s * 1.185, 268.351, -3.83, 0.044, 0.056, 6.94)
            letter("西华师范大学", "red", u, 268.367, -0.347, 1.162, 1.098, True)
        # outer connection with gatehouses and a lower walk-through between them
        cx = sg * 26.7
        B("sand", sg * 20.44, 265, 0.02, 3.62, 4.78, 1.56)
        B("ivory", sg * 20.44, 265, 1.51, 3.64, 4.92, 0.21)
        B("slate", cx, 265, -5.9, 9.51, 7.04, 1.53)
        B("sand", cx, 265, -4.42, 9.36, 6.72, 4.45)
        B("sand", cx, 265, 0.02, 9.62, 6.82, 0.47)
        B("ivory", cx, 265, 0.47, 9.89, 7.01, 0.25)
        B("sand", cx, 265, 0.72, 9.35, 6.41, 1.27)
        B("sand", cx, 265, 1.99, 8.22, 5.52, 0.68)
        B("ivory", cx, 265, 2.63, 8.32, 5.62, 0.142)
        for h in (-3.91, -3.68, 0.97, 1.68):
            band("stone", cx, 268.402, h, 9.39, 0.039)
        for i in (-1, 0, 1):
            xx = cx + i * 0.79
            band("aqua", xx, 268.41, -3.05, 0.77, 2.13)
            B("steel", xx - 0.38, 268.44, -3.05, 0.05, 0.18, 2.13)
            B("steel", xx, 268.44, -1.6, 0.79, 0.18, 0.06)
        B("ivory", cx, 268.57, -0.91, 3.01, 0.58, 0.13)
        B("tread", cx, 268.62, -3.15, 3, 0.58, 0.12)
        for j in range(8):
            band("stone", cx + (j - 3.5) * 1.22, 268.419, 0.06, 0.022, 0.361)
            band("stone", cx + (j - 3.5) * 1.22, 268.223, 0.78, 0.021, 1.18)
        for sg2 in [-1, 1]:
            B("sand", cx + sg2 * 4.128, 268.43, -4.31, 0.62, 0.25, 4.24)
            B("stone", cx + sg2 * 4.128, 268.41, -3.86, 0.74, 0.26, 0.21)
            B("stone", cx + sg2 * 4.128, 268.46, -0.422, 0.76, 0.37, 0.18)
            B("ivory", cx + sg2 * 4.128, 268.46, -0.192, 0.91, 0.49, 0.18)
        # pedestrian openings and a short stone wall
        B("tread", sg * 34, 265, -5.42, 5.42, 3.6, 1.15)
        B("sand", sg * 34, 265, -4.28, 5.42, 3.6, 1.42)
        B("ivory", sg * 34, 265, -2.9, 5.42, 3.7, 0.21)
        for j in range(4):
            x = sg * (12 - j * 0.22)
            v = 259 - j * 4.1
            post("stone", x, v, -5.31, 0.67, 0.87, 16)
            post("tread", x, v, -4.52, 0.57, 0.29)
            post("ivory", x, v, -4.29, 0.632, 0.129)
    # Library. Tangent segments are joined by their shared ends so windows and
    # parapet meet cleanly. Geometry follows the observed lower setback.
    a = 0.675 - pi
    X, Z = uv(248.66, -543.10, a, 0, -9.05)

    def P(u, v, y):
        return pt(uv(X, Z, a, u, v), 12.5 + y)

    L = local(X, Z, a, 12.5)

    def arc(index, r, y):
        t = index * 0.03285
        return P((r + 33) * sin(t), (r + 33) * cos(t) - 76, y)

    def blockarc(m, i, r0, r1, y, h):
        def F(di, r, dy):
            return arc(i + di, r, y + dy)

        for r in (r0, r1):
            face(m, F(0, r, 0), F(1, r, 0), F(1, r, h), F(0, r, h))
        for b in (0, h):
            face(m, F(0, r0, b), F(0, r1, b), F(1, r1, b), F(1, r0, b))
        for di in (0, 1):
            face(m, F(di, r0, 0), F(di, r1, 0), F(di, r1, h), F(di, r0, h))

    for i in range(-11, 11):
        if -2 <= i < 2:
            continue
        ang = (i + 0.5) * 0.03285

        def pl(m, u, d, y, w, depth, h):
            L(
                m,
                (d + 33) * sin(ang) + u * cos(ang),
                (d + 33) * cos(ang) - u * sin(ang) - 76,
                y,
                w,
                depth,
                h,
                -ang,
            )

        blockarc("sand", i, 40, 56.52, 24.52, 0.85)
        for j in range(6):
            y = 4.1 * j
            d = 55.48 if j == 1 else 56.52
            if j == 5:
                bay = abs(i + 0.5)
                blockarc("sand", i, 40, d, y - 0.15, 0.88)
                blockarc("sand", i, 40, d, y + 2.82, 1.3)
                if bay < 8:
                    blockarc("sand", i, 40, d, y + 0.72, 2.15)
                    for u in (-0.735, 0.735):
                        pl("dark", u, d + 0.022, y + 0.76, 0.84, 0.057, 1.98)
                        pl("glass", u, d + 0.059, y + 0.79, 0.74, 0.043, 1.88)
                        for du in (-0.365, 0, 0.365):
                            pl("frame", u + du, d + 0.09, y + 0.79, 0.042, 0.047, 1.91)
                        pl("frame", u, d + 0.09, y + 2.42, 0.78, 0.05, 0.044)
                else:
                    recessed = bay < 10
                    e = d - (1.93 if recessed else 0.16)
                    pl("dark", 0, e - 0.12, y + 0.67, 2.97, 0.17, 2.29)
                    for k in range(4):
                        pl("glass", 0.72 * (k - 1.5), e, y + 0.73, 0.69, 0.06, 2.11)
                        pl("frame", 0.72 * (k - 2), e + 0.07, y + 0.73, 0.062, 0.09, 2.12)
                    if recessed:
                        pl("stonebase", 0, d - 0.12, y + 0.7, 2.96, 0.23, 0.39)
                        pl("steel", 0, d - 0.12, y + 1.54, 2.96, 0.071, 0.069)
                        for k in range(13):
                            pl("steel", (k - 6) * 0.22, d - 0.12, y + 1.05, 0.033, 0.035, 0.51)
                        edge = 1 if bay > 9 else -1
                        pl(
                            "sand",
                            edge * (1 if i > 0 else -1) * 1.4,
                            d - 1.08,
                            y + 0.66,
                            0.16,
                            2.15,
                            2.25,
                        )
                continue
            if j == 0:
                blockarc("sand", i, 40, d, -0.15, 0.52)
                blockarc("sand", i, 40, d, 3.62, 0.52)
                pl("dark", 0, d - 0.31, 0.33, 2.99, 0.19, 3.36)
                for k in range(4):
                    pl(
                        "skyglass" if (i + k) % 3 == 1 else "glass",
                        (k - 1.5) * 0.733,
                        d - 0.148,
                        0.36,
                        0.706,
                        0.08,
                        3.25,
                    )
                    pl("frame", (k - 2) * 0.733, d - 0.055, 0.36, 0.073, 0.106, 3.26)
                for ht in (0.39, 2.58, 3.12, 3.58):
                    pl("frame", 0, d - 0.05, ht, 2.95, 0.078, 0.058)
                if i % 2 == 0:
                    pl("sand", -1.438, d - 0.07, 0, 0.79, 0.69, 4.12)
                continue
            blockarc("sand", i, 40, d, y - 0.15, 1.03)
            blockarc("sand", i, 40, d, y + 3.08, 1.02)
            w = 2.91 if j < 5 else 1.33
            pl("dark", 0, d - 0.35, y + 0.82, 2.94, 0.07, 2.42)
            if j == 5:
                for side in [-1, 1]:
                    pl("sand", 1.046 * side, d - 0.31, y + 0.87, 0.85, 0.6, 2.22)
            pl(
                "glass" if rng.random() > 0.16 else "skyglass",
                0,
                d - 0.171,
                y + 0.86,
                w,
                0.082,
                2.24,
            )
            for k in range(5 if j < 5 else 3):
                xx = w * (k / (4 if j < 5 else 2) - 0.5)
                pl("frame", xx, d - 0.08, y + 0.86, 0.076, 0.164, 2.23)
            pl("frame", 0, d - 0.069, y + 2.69, w, 0.152, 0.07)
            pl("ivory", 0, d + 0.008, y + 0.78, 2.94, 0.154, 0.097)
            pl("column", 0, d + 0.008, y + 3.09, 2.93, 0.083, 0.085)
            if j == 1:
                pl("sand", -1.411, d + 0.073, y, 0.33, 0.52, 4.1)
            for dz in [0.12, 3.67]:
                pl("stone", 0, d + 0.018, y + dz, 2.93, 0.033, 0.029)
            for dx in [-1.43, 0]:
                for y0, h in [(-0.09, 0.86), (3.15, 0.79)]:
                    pl("stone", dx, d + 0.016, y + y0, 0.026, 0.025, h)
    L("sand", 0, 2.55, -0.35, 11.86, 18.3, 25.0)
    L("libpane", 0, 13.56, 7.33, 11.86, 0.18, 17.1)
    # Shallow glazed roof lantern, visible behind the entrance parapet.
    L("stone", 0, 4.9, 24.55, 12, 11.4, 0.87)
    L("xsky", 0, 4.9, 25.42, 11.5, 10.8, 0.39)
    for w in range(-5, 6):
        L("frame", w, 4.9, 25.81, 0.093, 10.83, 0.14)
    for h in (15.4, 19.64):
        for u in (-1.75, 1.75):
            L("xlite", u, 13.72, h, 1.06, 0.075, 0.67)
    for i in range(11):
        L("steel", 1.18 * (i - 5), 13.68, 7.51, 0.034, 0.08, 16.96)
    for j in range(15):
        L("steel", 0, 13.68, 7.7 + j * 1.19, 11.88, 0.085, 0.044)
    L("slate", 0, 13.44, 4.18, 11.77, 0.48, 3.26)
    for j in range(10):
        x = (j - 4.5) * 1.12
        L("reflectpane" if j % 3 else "skyglass", x, 13.81, 4.17, 1.08, 0.12, 3.32)
        L("frame", x - 0.54, 13.945, 4.17, 0.034, 0.066, 3.38)
        L("steel", x, 13.943, 6.67, 1.08, 0.075, 0.079)
        L("steel", x + (0.412 if j % 2 == 0 else -0.412), 13.994, 4.95, 0.038, 0.052, 0.74)
        L("steel", x - 0.54, 13.86, 4.17, 0.044, 0.11, 3.38)
        L("red", x, 13.95, 5.34, 1.07, 0.056, 0.052)
    L("sand", 0, 14.7, 7.44, 16.26, 5.97, 2.68)
    L("stone", 0, 14.7, 7.31, 16.43, 6.12, 0.18)
    L("slate", 0, 17.71, 7.41, 5.79, 0.19, 3.49)
    L("soot", 0, 17.86, 7.52, 5.57, 0.14, 3.29)
    for j in [-1, 0, 1]:
        for sg in [-1, 1]:
            L("steel", j * 4.33 + sg * 0.61, 16.1, 10.05, 0.094, 0.24, 2.38)
        L("steel", j * 4.33, 16.1, 10.56, 2.17, 0.24, 0.082)
    lettering("圖書館", "gold", *uv(X, Z, a, 0, 16.39), a, 24.92, 2.12, 4.33)
    for j in range(9):
        x = (j - 4) * 1.74
        if abs(x) > 2.97:
            L("stone", x, 17.697, 7.49, 0.027, 0.026, 2.55)
    for h in (8.033, 8.727, 9.42):
        for sg in [-1, 1]:
            L("stone", 5.555 * sg, 17.691, h, 5.14, 0.024, 0.021)
    for sign in [-1, 1]:
        L("sand", 31.48 * sign, 3.31, -0.35, 0.65, 9.24, 25.69)
        L("sand", 5.90 * sign, 12.46, -0.35, 0.32, 2.26, 25.69)
        for j in range(3):
            u = (15 + j * 8) * sign
            L("stone", u, 28.05, -1.2, 6.71, 4.36, 1.585)
            L("lawn", u, 28.05, 0.366, 6.41, 4.09, 0.043)
            tree(*uv(X, Z, a, u, 28.05), [5.1, 9.5, 10.3][j], 0, 12.87)
        for k in range(5):
            L("curb", sign * 19.8, 26.7 + 1.8 * k, 0.184, 28, 0.037, 0.014)
    for j in range(28):
        y = 4.167 - j * 0.142
        L("sand", 0, 14 + j * 0.452, -0.44, 12, 0.461, y + 0.44)
        L("tread", 0, 14.197 + j * 0.452, y - 0.06, 12, 0.073, 0.068)
        L("stone", 0, 14.217 + j * 0.452, y - 0.144, 12, 0.032, 0.084)
        for i in [-2, -1, 0, 1, 2]:
            L("stone", i * 2.11 + (j % 2) * 0.78, 14 + j * 0.452, y, 0.015, 0.33, 0.014)
        for sg in [-1, 1]:
            L("stone", sg * 6.21, 14 + j * 0.452, -0.42, 0.46, 0.461, y + 1.25)
            if j % 3 == 1:
                L("slate", sg * 6.47, 14 + j * 0.452, -0.15, 0.19, 0.48, 0.53)

            def rim(dx, dv):
                return P(sg * 6.21 + dx, 14 + j * 0.452 + dv, y + 0.89 - dv * 0.142 / 0.452)

            face(
                "ivory", rim(-0.287, -0.23), rim(0.287, -0.23), rim(0.287, 0.23), rim(-0.287, 0.23)
            )
    for sg in [-1, 1]:
        u = sg * 8.6
        rod("steel", P(u, 26.31, 0.24), P(u, 26.31, 7.82), 0.112, 12)
        for k in range(14):
            t = k * pi / 7
            for y1, r1, y2, r2 in [(7.23, 0.14, 8.91, 0.94), (8.91, 0.94, 9.53, 0.48)]:
                for d in [0, pi / 7]:
                    rod(
                        "steel",
                        P(u + r1 * cos(t), 26.31 + r1 * sin(t), y1),
                        P(u + r2 * cos(t + d), 26.31 + r2 * sin(t + d), y2),
                        0.022,
                        4,
                    )
                rod(
                    "slate",
                    P(u + r2 * cos(t), 26.31 + r2 * sin(t), y2),
                    P(u + r2 * cos(t + pi / 7), 26.31 + r2 * sin(t + pi / 7), y2),
                    0.029,
                    4,
                )
        L("glow", u, 26.31, 8.16, 0.41, 0.41, 0.81)
    for sg in [-1, 1]:
        for j in range(11):
            u = sg * (10.1 + j * 2.3)
            L("stone", u, 18.6, -0.46, 2.32, 0.43, 1.02)
            L("ivory", u, 18.6, 0.56, 2.32, 0.52, 0.11)
            for k in range(3):
                tree(*uv(X, Z, a, u + (k - 1) * 0.698, 15.62), 1.31 + rng.random() * 0.61, 0, 12.57)
        for j in range(4):
            treex = sg * (14.5 + j * 5.5)
            tree(*uv(X, Z, a, treex, 21.38), 1.89 + rng.random(), 0, 12.61)
    print("architecture v2 triangles", (sum(map(len, mesh.values())) - count) // 3, flush=True)


_huafeng_facades()


def plaza():
    x, z = buildings["1412385697"][0].centroid.coords[0]

    def U(u, v):
        return uv(x, z, 0.386, u, v)

    def pg(u, v, w, d):
        return Polygon(rect(*U(u, v), w, d, 0.386))

    drape("stone", pg(0, -22, 67, 57), 0.134)
    for xi in range(-30, 31, 6):
        strip("curb", [U(xi, 6), U(xi, -50)], 0.14, 0.157)
    for zi in range(-49, 6, 5):
        strip("curb", [U(-34, zi), U(34, zi)], 0.11, 0.157)
    mask = pg(0, -22, 73, 59)
    trees[:] = [q for q in trees if not mask.contains(sh.Point(q[0], q[2]))]
    for sign in [-1, 1]:
        for j in range(7):
            px, pz = U(sign * 28, -6 * j - 2)
            drape("lawn", pg(sign * 28, -6 * j - 2, 6.4, 4.7), 0.19)
            tree(px, pz, 4 + j * 0.5, 0)


plaza()
