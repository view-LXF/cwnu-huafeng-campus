def xishan_link(pg, b, n):
    # OSM min_level=2. Leave ground and second floor open, including collision.
    a, b1, c = list(pg.exterior.coords)[:3]
    phi = atan2(b1[1] - a[1], b1[0] - a[0])
    D, W = math.dist(a, b1), math.dist(b1, c)
    x, z = pg.centroid.coords[0]
    B = local(x, z, phi, b + 7.7)
    for j in range(n - 2):
        y = j * 3.85
        B("riser", 0, 0, y - 0.45, D + 0.48, W + 0.3, 0.5)
        for s0 in [-1, 1]:
            v = s0 * (W * 0.5 - 0.2)
            B("sand", 0, v, y, D, 0.22, 0.61)
            B("steel", 0, v, y + 1.13, D, 0.072, 0.084)
            for u in np.linspace(-D * 0.5, D * 0.5, max(4, round(D / 0.97))):
                B("steel", u, v, y + 0.59, 0.048, 0.058, 0.55)
            for u in np.linspace(-D * 0.5, D * 0.5, round(D / 4.7) + 1):
                B("ivory", u, v, y, 0.33, 0.34, 3.76)
            B("ivory", 0, v, y + 3.28, D + 0.12, 0.42, 0.49)
    B("roofmetal", 0, 0, 3.85 * (n - 2) - 0.16, D + 0.25, W + 0.76, 0.19)
    for s0 in (-1, 1):
        B("xsky", 0, s0 * W * 0.475, 3.85 * (n - 2) - 0.09, D + 0.2, 0.67, 0.24)


extra_palette.update(
    s12Canopy="eadfca",
    s12Iron="305874",
    s12Navy="467d9d",
    s12Blue="4b82a2",
    s12Apron="518e80",
    s12Peach="b56e75",
    s12Rake="7f786a",
    s12Stair="918979",
    s12Deck="b8b4ac",
    s12Zinc="e3e4df",
    s12Lane="b35d4a",
    s12Clay="c5745d",
    s12Lane2="b56250",
    s12Lime="457247",
    s12Grass="567e47",
    s12Post="b9c1bd",
    s12Flood="494c4b",
)


def stick12(m, p, q, r=0.02, n=5):
    x, y, z = p
    dx, dy, dz = (q[i] - p[i] for i in range(3))
    l = math.hypot(dx, dz)
    d = math.hypot(l, dy)
    if d < 1e-6:
        return
    u, v = (dz / l, -dx / l) if l > 1e-8 else (1, 0)
    last = None
    for i in range(n + 1):
        a = 2 * pi * i / n
        c, s = cos(a) * r, sin(a) * r
        da, db, dc = c * u + s * v * dy / d, s * l / d, c * v - s * u * dy / d
        f = (x + da, y + db, z + dc)
        g = (q[0] + da, q[1] + db, q[2] + dc)
        if last:
            face(m, last[0], last[1], g, f)
        last = (f, g)


def hoop12(x, z, ang, y, height, sd):
    def P(u, v, b):
        return pt(uv(x, z, ang, u, sd * v), y + b)

    def B(m, u, v, b, w, d, h):
        box(m, *uv(x, z, ang, u, sd * v), y + b, w, d, h, ang)

    def R(p, q, r=0.028, m="s12Iron"):
        stick12(m, P(*p), P(*q), r)

    h = height
    B("s12Iron", 0, h + 0.81, 0.018, 1.02, 0.94, 0.207)
    B("s12Iron", 0, h + 0.78, 0.19, 0.194, 0.222, 2.89)
    B("s12Iron", 0, h + 0.78, 0.17, 0.37, 0.427, 1.475)
    B("s12Iron", 0, h - 0.154, 2.951, 0.166, 2.126, 0.168)
    for sg in [-1, 1]:
        R((0, h + 0.78, 2.39), (sg * 0.441, h - 1.10, 3.29), 0.052)
        R((0, h + 0.78, 3.10), (sg * 0.427, h - 1.11, 3.666), 0.04)
        B("frame", sg * 0.877, h - 1.19, 2.91, 0.042, 0.053, 1.054)
        B("frame", sg * 0.288, h - 1.221, 3.07, 0.038, 0.042, 0.434)
    for t in (2.912, 3.956):
        B("frame", 0, h - 1.19, t, 1.80, 0.06, 0.048)
    B("bridgepane", 0, h - 1.183, 2.91, 1.78, 0.027, 1.072)
    for t in (3.079, 3.493):
        B("frame", 0, h - 1.226, t, 0.61, 0.042, 0.038)
    B("s12Clay", 0, h - 1.302, 3.031, 0.118, 0.222, 0.05)
    oval = lambda j, r, b: (r * cos(j * pi / 6), h - 1.572 + r * sin(j * pi / 6), b)
    for j in range(12):
        R(oval(j, 0.225, 3.05), oval(j + 1, 0.225, 3.05), 0.016, "s12Clay")
        if j % 2 == 0:
            R(oval(j, 0.215, 3.037), oval(j + 1, 0.156, 2.719), 0.008, "frame")
        if j % 2 == 0:
            R(oval(j, 0.215, 3.037), oval(j - 1, 0.156, 2.719), 0.008, "frame")
    data["blocks"].append(clean(rect(*uv(x, z, ang, 0, sd * (h + 0.81)), 1.09, 0.99, ang)))


def pitch12(x, z, a, y, i, w=6.55, d=13.56):
    def P(u, v):
        return uv(x, z, a, u, v)

    def play(path):
        strip("chalk", [uv(x, z, a, u, v) for u, v in path], 0.063, 0, 1000, y + 0.028)

    cap("s12Navy" if i % 3 else "s12Blue", Polygon(rect(x, z, w * 2 + 0.61, d * 2 + 0.63, a)), y)
    play([(-w, -d), (-w, d), (w, d), (w, -d), (-w, -d)])
    play([(-w, 0), (w, 0)])
    disk("s12Peach", x, z, y + 0.004, 1.78, 0.009, 28)
    play(ring(0, 0, 1.79, 36) + [(1.79, 0)])
    for sg in [-1, 1]:
        cap("s12Peach", Polygon(rect(*P(0, sg * (d - 2.84)), 4.77, 5.68, a)), y + 0.012)
        play([(-2.39, sg * d), (-2.39, sg * (d - 5.68)), (2.39, sg * (d - 5.68)), (2.39, sg * d)])
        play(
            [
                (1.71 * cos(j * pi / 13), sg * (d - 5.68 - 1.71 * sin(j * pi / 13)))
                for j in range(14)
            ]
        )
        e = min(6.32, w - 0.46)
        r = 6.52
        da = math.acos(e / r)
        play(
            [(e, sg * d)]
            + [
                (
                    r * cos(da + j * (pi - 2 * da) / 26),
                    sg * (d - 1.57 - r * sin(da + j * (pi - 2 * da) / 26)),
                )
                for j in range(27)
            ]
            + [(-e, sg * d)]
        )
        hoop12(x, z, a, y, d, sg)


def low12(pg, b):
    # B068 is the low rectilinear roof south of Dengta Road. Its function is unresolved.
    cap("s12Rake", pg, b + 3.9)
    for a0, a1 in zip(pg.exterior.coords, list(pg.exterior.coords)[1:]):
        wall("s12Deck", a0, a1, b - 2.6, b + 3.84)
        beam("s12Post", a0, a1, b + 3.83, 0.23, 0.17)
        beam("s12Rake", a0, a1, b - 0.91, 0.18, 1.24)
        L = math.dist(a0, a1)
        rot = atan2(a1[1] - a0[1], a1[0] - a0[0])
        if L < 30:
            continue
        B = local(*a0, rot, b)
        for j in range(11):
            u = (j + 0.5) * L / 11
            B("s12Zinc", u, 0.09, 2.01, 3.65, 0.22, 1.17)
            for k in range(4):
                B("sc9Ash", u + (0.5 * k - 0.75) * 1.75, 0.231, 2.084, 0.81, 0.08, 0.996)
    a = atan2(10.43, 69.03)
    for j in range(77):
        p = uv(-184.0, 93.83, a, 0.56 + j * 0.88, 0.25)
        q = uv(*p, a, 0, 13.81)
        beam("s12Stair", p, q, b + 3.894, 0.055, 0.046)


def xishan_stand(pg, b):
    # S22 looks east from the raised promenade into a sunken, three-sided bowl.
    # The later aerial shows an open-front roof, echoed by the three striped shafts in plan.
    x, z = -25.2, -24.5
    a = -0.02
    B = local(x, z, a, b)

    def P(u, v, h):
        return pt(uv(x, z, a, u, v), b + h)

    def block(u, v, w, d):
        data["blocks"].append(clean(rect(*uv(x, z, a, u, v), w, d, a)))

    cap("s12Deck", pg, b + 0.125)
    for p, q in zip(pg.exterior.coords, list(pg.exterior.coords)[1:]):
        wall("s12Stair", p, q, b - 1.48, b + 0.125)

    # 2025-07 sunset photograph from the steps, looking west. No basketball keys on the inner floor.
    B("s12Stair", -8.42, 0, 0.128, 18.86, 37.8, 0.021)
    for i in range(15):
        B("s12Rake", -16.8 + 1.2 * i, 0, 0.149, 0.018, 37.71, 0.004)
    for i in range(31):
        B("s12Rake", -8.42, (i - 15) * 1.2, 0.149, 18.85, 0.015, 0.004)
    B("s12Deck", -21.33, 0, 0.126, 5.10, 15.49, 1.045)
    B("s12Stair", -21.33, 0, 1.171, 5.18, 15.58, 0.095)
    block(-21.33, 0, 5.11, 15.5)
    for k in range(17):
        B("s12Rake", -18.76, (k - 8) * 0.912, 0.148, 0.03, 0.016, 1.008)
    for sg in (-1, 1):
        v = sg * 9.04
        for j in range(7):
            B("s12Rake", -18.89 - j * 0.362, v, 0.144, 0.371, 2.50, (j + 1) * 0.159)
            B("s12Deck", -18.737 - j * 0.362, v, 0.116 + (j + 1) * 0.159, 0.073, 2.52, 0.046)
        B("s12Deck", -22.658, v, 0.128, 2.49, 2.52, 1.135)
        B("s12Stair", -21.34, sg * 10.392, 0.128, 5.22, 0.243, 1.53)
        block(-21.33, v, 5.14, 2.83)
        B("s12Stair", -21.33, sg * 11.35, 0.125, 5.21, 1.59, 1.53)
        block(-21.33, sg * 11.35, 5.22, 1.63)
        for k in range(7):
            B("s12Deck", -22.92, sg * (10.54 + 0.282 * k), 1.436, 0.102, 0.11, 0.757)
    for i in range(4):
        u = -11.92 + i * 6.84
        for j in range(10):
            v = (j - 4.5) * 5.52
            B("s12Post", u, v, 11.852, 0.155, 5.59, 0.142)
            for k in range(6):
                stick12(
                    "s12Post",
                    P(u, v + (k - 3) * 0.92, 11.923 + (k % 2) * 0.948),
                    P(u, v + (k - 2) * 0.92, 12.871 - (k % 2) * 0.948),
                    0.039,
                    5,
                )

    # Eastern bleachers rise behind the two central doors in the old panorama.
    for sd in [-1, 1]:
        for j in range(19):
            u = 1.44 + j * 0.88
            B("s12Rake", u, sd * 12.28, 0.074, 0.886, 16.96, 0.39 + j * 0.416)
            B("s12Stair", u - 0.356, sd * 12.28, 0.45 + j * 0.416, 0.17, 16.96, 0.055)
        for j in range(10):
            B("s12Rake", 9.36 + j * 0.88, 0, 0.074, 0.89, 7.62, 4.13 + j * 0.416)
        # End terraces with short side aisles, leaving space behind each hoop.
        for j in range(14):
            t = sd * (19.54 + j * 0.757)
            B("s12Rake", -9.10, t, 0.07, 20.18, 0.764, 0.424 + j * 0.43)
            B("s12Stair", -9.1, t - sd * 0.28, 0.469 + j * 0.43, 20.18, 0.148, 0.06)
        for j in range(28):
            B("s12Stair", -19.95, sd * (19.31 + j * 0.383), 0.068, 1.48, 0.389, 0.235 + j * 0.215)
        block(-9.9, sd * 24.56, 22.15, 10.86)
        B("s12Deck", -8.86, sd * 28.63, 5.85, 17, 0.47, 0.56)
        for j in range(5):
            B("s12Deck", -16.45 + 3.82 * j, sd * 28.64, 6.05, 0.4, 0.45, 3.56)
        B("s12Rake", -8.81, sd * 28.64, 9.54, 15.73, 0.52, 0.53)
    block(12.71, 0, 23.5, 42.05)
    B("s12Deck", 5.19, 0, 0.083, 8.235, 7.72, 3.975)
    for m in [-1, 1]:
        B("sc9Shadow", 1.015, m * 1.548, 0.147, 0.16, 1.466, 2.74)
        B("sc9Silver", 0.945, m * 1.548, 0.162, 0.08, 1.28, 2.6)
        B("s12Rake", 0.899, m * 1.58, 0.16, 0.062, 1.135, 2.39)
    for j in range(6):
        B("sc9Silver", 1.26, j * 1.44 - 3.6, 4.05, 0.069, 0.06, 1.14)
    for j in range(4):
        B("sc9Silver", 1.26, 0, 4.38 + j * 0.27, 0.069, 7.32, 0.065)
    B("s12Deck", 20, 0, 0.012, 5.06, 42, 8.04)
    # Projecting metal eaves, tubular trusses, suspended lights, three raised roof monitors.
    roof = pg.buffer(-0.17, join_style=2)
    cap("s12Zinc", roof, b + 14.67)
    cap("s12Rake", roof, b + 14.23)
    for p, q in zip(roof.exterior.coords, list(roof.exterior.coords)[1:]):
        wall("s12Canopy", p, q, b + 12.36, b + 14.67)
        beam("s12Deck", p, q, b + 12.225, 0.322, 0.177)
        beam("s12Rake", p, q, b + 13.003, 0.283, 0.042)
        beam("s12Zinc", p, q, b + 14.67, 0.282, 0.085)
    B("s12Deck", -23.92, -0.05, 11.94, 0.62, 56.56, 0.71)
    for j in range(7):
        v = -27.6 + j * 9.2
        for u in [-23.92, 22.95 if j else 14.3]:
            if u < 0 and j in (1, 3, 5):
                continue
            B("s12Deck", u, v, -0.82, 0.652, 0.652, 14.994)
            B("s12Rake", u, v, -0.73, 0.87, 0.87, 1.45)
            block(u, v, 0.98, 0.98)
        u2 = 22.95 if j else 14.3
        B("s12Post", (u2 - 23.92) / 2, v, 13.88, u2 + 24.52, 0.315, 0.355)
        B("s12Post", (u2 - 23.92) / 2, v, 12.481, u2 + 24.3, 0.218, 0.242)
        for i in range(23):
            du = (u2 + 23.92) / 23
            stick12(
                "s12Post",
                P(-23.92 + i * du, v, 12.64 + 1.27 * (i % 2)),
                P(-23.92 + (i + 1) * du, v, 13.91 - 1.27 * (i % 2)),
                0.063,
                5,
            )
    for i in range(3):
        u = -17.71 + 11.58 * i
        B("s12Deck", u, -0.3, 14.66, 6.46, 54.2 - 3.6 * i, 0.71)
        B("s12Zinc", u, -0.3, 15.37, 6.51, 54.29 - 3.6 * i, 0.143)
        if i < 2:
            B("sc9Shadow", u + 5.79, -0.28, 14.677, 5.09, 48.76 - i * 4, 0.078)
            B("bridgepane", u + 5.79, -0.28, 14.761, 4.81, 48.6 - i * 4, 0.048)
            for j in range(22):
                B(
                    "s12Post",
                    u + 5.79,
                    -0.28 + (j - 10.5) * (2.28 - 0.19 * i),
                    14.817,
                    5.13,
                    0.092,
                    0.081,
                )
        for k in range(9):
            B("s12Post", u + (k - 4) * 0.718, -0.3, 15.51, 0.035, 54 - 3.6 * i, 0.044)
    for j in range(6):
        v = (j - 2.5) * 5.64
        stick12("s12Flood", P(-22, v, 11.53), P(19, v, 11.53), 0.035)
        for i in range(5):
            u = -18.4 + 5.14 * i
            disk("s12Flood", *uv(x, z, a, u, v), b + 11.121, 0.31, 0.283, 9)
            disk("frame", *uv(x, z, a, u, v), b + 11.087, 0.253, 0.042, 9)
            B("s12Flood", u, v, 11.3, 0.13, 0.13, 0.23)
        for u in (-22, 19):
            B("s12Post", u, v, 11.46, 0.06, 0.06, 2.78)
    for j12 in range(9):
        for sd12 in (-1, 1):
            u12 = -15.55 + j12 * 3.699
            v12 = sd12 * 32.617
            x12, z12 = uv(x, z, a, u12, v12)
            if pg.contains(sh.Point(x12, z12).buffer(1.025)) and math.dist((x12, z12), (x, z)) > 24:
                for ii12 in range(6):
                    disk(
                        "s12Apron" if ii12 % 2 else "s12Iron",
                        x12,
                        z12,
                        H(x12, z12) + ii12 * 0.243,
                        0.836 - 0.076 * ii12,
                        0.287,
                        9,
                    )
                disk("s12Apron", x12, z12, H(x12, z12) + 0.068, 0.93, 0.57, 11)
    for sd12 in (-1, 1):
        for u12 in (-5.0, 3.5, 11.0):
            v12 = sd12 * 21.52
            B("s12Stair", u12, v12, 0.06, 5.22, 0.307, 4.271)
            B("s12Deck", u12, v12, 4.331, 5.33, 0.351, 0.215)
    print("sports12 canopy", pg.area, flush=True)


def xishan_gym():
    # Long axis east-west. All trusses and the central lantern share the curve.
    x, z = buildings["228941785"][0].centroid.coords[0]
    b = H(x, z)
    a = -0.047
    B = local(x, z, a, b)

    extra_palette.update(
        gymMirror="537973",
        gymDark="263d3c",
        gymAlloy="8d9b99",
        gymTile="b8b9b1",
        gymGreen="7f967b",
        gymYellow="c7aa68",
        gymSoil="666960",
        gymJoint="787a73",
        gymLED="302f30",
        gymTube="bbc0b8",
        gymSeam="575d5b",
        gymPoster="c8c4ae",
    )

    def arc(v):
        return 14.8 + 9.15 * (1 - (v / 54) ** 2)

    def P(u, v, h):
        return pt(uv(x, z, a, u, v), b + h)

    def xy(u, v):
        return uv(x, z, a, u, v)

    def block7(u, v, w, d):
        data["blocks"].append(clean(rect(*xy(u, v), w, d, a)))

    block7(0, 0, 89.43, 78.56)
    B("gymDark", 0, 0, -0.56, 88.9, 77.94, 16.15)
    B("gymSoil", 0, 0, 0.1, 89.43, 78.56, 0.41)
    data["gym7"] = [x, z, b, a]
    for sd in (-1, 1):
        # Long sides. Three separate forward glazing bays with a deeply recessed backdrop.
        for center, w, depth, ymax, panes in [
            (0, 88.84, 39.1, 17.73, 56),
            (-16.25, 9.35, 45.46, 16.53, 8),
            (0, 9.35, 45.46, 16.53, 8),
            (16.25, 9.35, 45.46, 16.53, 8),
        ]:
            outer = depth > 40
            if outer:
                block7(center, sd * 42.38, w, 6.34)
                B("gymDark", center, sd * 42.2, 0, w - 0.08, 6.27, ymax)
                for sign in (-1, 1):
                    U = center + sign * w / 2
                    B("reflectpane", U, sd * 42.23, 0.15, 0.052, 6.37, ymax - 0.2)
                    for k in range(6):
                        B(
                            "gymAlloy",
                            U + sign * 0.05,
                            sd * (39.1 + k * 1.26),
                            0.16,
                            0.07,
                            0.057,
                            ymax - 0.18,
                        )
                    for k in range(1, 11):
                        B("gymAlloy", U + sign * 0.042, sd * 42.23, k * 1.49, 0.058, 6.39, 0.043)
            B(
                "gymMirror" if outer else "reflectpane",
                center,
                sd * depth,
                0.29,
                w,
                0.076,
                ymax - 0.29,
            )
            for j in range(panes + 1):
                B(
                    "gymAlloy",
                    center - w * 0.5 + j * w / panes,
                    sd * (depth + 0.058),
                    0.28,
                    0.042,
                    0.057,
                    ymax - 0.21,
                )
            for j in range(1, 12):
                B("gymAlloy", center, sd * (depth + 0.059), j * 1.49, w, 0.054, 0.035)
            if outer:
                # Paired egress doors with recessed upper transom, pull bars and jambs.
                for j in range(-2, 2):
                    U = center + (j + 0.5) * 1.09
                    B("gymDark", U, sd * 45.6, 0.24, 1.07, 0.1, 2.07)
                    B("dark", U, sd * 45.67, 0.33, 1.01, 0.04, 1.84)
                    B("gymAlloy", U - 0.536, sd * 45.72, 0.23, 0.053, 0.094, 2.04)
                    B(
                        "steel",
                        U + (0.39 if j % 2 == 0 else -0.39),
                        sd * 45.81,
                        0.73,
                        0.047,
                        0.068,
                        1.05,
                    )
                for U in (center - 2.21, center + 2.21):
                    B("gymTube", U, sd * 45.73, 0.18, 0.13, 0.25, 2.26)
                B("gymTube", center, sd * 45.74, 2.37, 4.53, 0.25, 0.15)
                for v0 in (-2.34, 2.34):
                    B("gymDark", center + v0, sd * 45.54, 7.62, 1.07, 0.085, 0.45)
                    B("gymAlloy", center + v0, sd * 45.62, 8.04, 1.12, 0.18, 0.048)
        B("gymSoil", 0, sd * 45.68, 5.3, 7.43, 0.38, 4.36)
        B("gymLED", 0, sd * 45.93, 5.51, 7.08, 0.15, 3.96)
        for q in (-1, 1):
            B("gymAlloy", 0, sd * 46.02, 7.47 + q * 2.03, 7.25, 0.087, 0.08)
        # Large square tile grid, drains, linear covered noticeboards and recessed planters.
        reach = 73 if sd < 0 else 72
        entry = Polygon(rect(*xy(0, sd * (reach + 39) * 0.5), 44, reach - 39, a))
        avoid.append(entry)
        B("gymTile", 0, sd * (reach + 39) * 0.5, -0.18, 44, reach - 39, 0.378)
        for i in range(-4, 5):
            B("gymGreen", i * 5.35, sd * (reach + 39) * 0.5, 0.201, 0.84, reach - 39, 0.009)
        for v in [43.2, 48.55, 53.9, 59.25, 64.6, 69.95]:
            B("gymGreen", 0, sd * v, 0.211, 43.9, 0.83, 0.009)
            for i in range(-4, 4):
                for j in (-1, 1):
                    B("gymYellow", (i + 0.5) * 5.35 + j * 1.82, sd * v, 0.221, 0.75, 0.32, 0.005)
        for j in [-13, 0, 13]:
            B("gymSeam", j, sd * (reach - 0.43), 0.227, 1.41, 0.41, 0.012)
            for u in range(-7, 8):
                B("gymSoil", j + u * 0.087, sd * (reach - 0.43), 0.24, 0.044, 0.39, 0.021)
        for sign in (-1, 1):
            U = sign * 8.27
            B("stonebase", U, sd * 48.15, 0.2, 2.7, 3.1, 0.46)
            B("lawn", U, sd * 48.15, 0.66, 2.37, 2.77, 0.058)
            block7(U, sd * 48.15, 2.76, 3.14)
            U = sign * 18.9
            B("gymAlloy", U, sd * 61, 0.84, 0.13, 8.42, 1.23)
            block7(U, sd * 61, 0.31, 8.56)
            for j in range(9):
                B("gymPoster", U - sign * 0.079, sd * (57.31 + j * 0.92), 0.92, 0.037, 0.88, 1.02)
            for j in (-4.1, 0, 4.1):
                B("steel", U, sd * (61 + j), 0.18, 0.102, 0.112, 2.02)
            B("steel", U, sd * 61, 2.18, 0.66, 8.54, 0.096)
        # Short sides have a reflecting wall under the curved fascia.
        B("reflectpane", sd * 44.57, 0, 0.47, 0.165, 78.32, 12.04)
        for j in range(-24, 25):
            B("gymAlloy", sd * 44.72, j * 1.62, 0.48, 0.057, 0.047, 12.54)
        for h7 in np.arange(1.78, 12.54, 1.49):
            B("gymAlloy", sd * 44.72, 0, h7, 0.064, 78.32, 0.053)
        for sg in (-1, 1):
            B("gymDark", sd * 44.82, sg * 7.8, 0.47, 0.18, 3.86, 2.41)
            for i in range(5):
                B("steel", sd * 44.98, sg * 7.8 + (i - 2) * 0.94, 0.47, 0.06, 0.064, 2.41)
        entry = Polygon(rect(*xy(sd * 56, 0), 23, 18, a))
        avoid.append(entry)
        drape("stone", entry, 0.165)
    for t0 in range(-54, 54):
        v, w = t0, t0 + 1
        h1, h2 = arc(v), arc(w)
        for sd in [-1, 1]:
            # Arched end fascia and recessed horizontal opening.
            def lens(v, frac, depth):
                return P(sd * (50 + depth), v, 14.8 + frac * max(0, 1 - (v / 54) ** 2))

            for m, lo, hi, depth in [
                ("rimwhite", -6.1, -3.5, 0.09),
                ("rimwhite", 6.67, 9.15, 0.09),
                ("ivory", -3.5, 6.67, -1.13),
            ]:
                face(
                    m,
                    lens(v, lo, depth),
                    lens(w, lo, depth),
                    lens(w, hi, depth),
                    lens(v, hi, depth),
                )
            for f0 in (-3.5, 6.67):
                face(
                    "stone",
                    lens(v, f0, 0.09),
                    lens(w, f0, 0.09),
                    lens(w, f0, -1.13),
                    lens(v, f0, -1.13),
                )
            if -22 <= v < 22:
                face(
                    "xgreen",
                    lens(v, -0.16, -1.06),
                    lens(w, -0.16, -1.06),
                    lens(w, 2.83, -1.06),
                    lens(v, 2.83, -1.06),
                )
                if v % 2 == 0:
                    B("steel", sd * 48.99, v, 14.65, 0.092, 0.064, 2.99 * (1 - (v / 54) ** 2))
                    B("soot", sd * 49.04, v + 0.9, 15.56, 0.145, 1.41, 0.36)
                    B("steel", sd * 49.04, v + 0.9, 15.94, 0.18, 1.48, 0.042)
            if -51 < v < 51:
                if v % 2 == 0:
                    B(
                        "gymJoint",
                        sd * 50.105,
                        v,
                        14.8 - 6.1 * (1 - (v / 54) ** 2),
                        0.022,
                        0.039,
                        2.6 * (1 - (v / 54) ** 2),
                    )
                    B(
                        "gymJoint",
                        sd * 50.105,
                        v,
                        14.8 + 6.67 * (1 - (v / 54) ** 2),
                        0.022,
                        0.039,
                        2.48 * (1 - (v / 54) ** 2),
                    )
                    B(
                        "gymJoint",
                        sd * 48.88,
                        v,
                        14.8 - 3.5 * (1 - (v / 54) ** 2),
                        0.016,
                        0.029,
                        3.3 * (1 - (v / 54) ** 2),
                    )
                face(
                    "gymSoil",
                    lens(v, -6.1, 0.08),
                    lens(w, -6.1, 0.08),
                    lens(w, -6.1, -5.46),
                    lens(v, -6.1, -5.46),
                )
            u = sd * 45.11
            if -40 <= v < 40:
                face("glass", P(u, v, 12.44), P(u, w, 12.44), P(u, w, h2), P(u, v, h1))
            face(
                "xbeam",
                P(sd * 50, v, h1 - 0.83),
                P(sd * 50, w, h2 - 0.83),
                P(sd * 50, w, h2),
                P(sd * 50, v, h1),
            )
            face(
                "xhall",
                P(sd * 47.4, v, h1 - 0.91),
                P(sd * 47.4, w, h2 - 0.91),
                P(sd * 47.4, w, h2 - 0.59),
                P(sd * 47.4, v, h1 - 0.59),
            )
        face("xhall", P(-50, v, h1), P(-50, w, h2), P(50, w, h2), P(50, v, h1))
        face(
            "soot",
            P(-50, v, h1 - 0.83),
            P(50, v, h1 - 0.83),
            P(50, w, h2 - 0.83),
            P(-50, w, h2 - 0.83),
        )
        if v % 2 == 0:
            B("ash", 0, v, h1 - 0.02, 100, 0.078, 0.11)
    for sd in [-1, 1]:
        B("xbeam", 0, 54 * sd, 13.97, 100, 0.22, 0.83)
        B("xhall", 0, sd * 33, arc(33), 100, 1.26, 0.29)

        # Rectangular ventilation inserts and expressed soffit joints.
        for j in range(-25, 26):
            for v in range(39, 54):
                face(
                    "gymJoint",
                    P(j * 1.95 - 0.017, sd * v, arc(v) - 0.856),
                    P(j * 1.95 + 0.017, sd * v, arc(v) - 0.856),
                    P(j * 1.95 + 0.017, sd * (v + 1), arc(v + 1) - 0.856),
                    P(j * 1.95 - 0.017, sd * (v + 1), arc(v + 1) - 0.856),
                )
        for v in range(40, 54, 2):
            B("gymJoint", 0, sd * v, arc(v) - 0.88, 99.92, 0.038, 0.04)
        for u in range(-40, 41, 8):
            for j in (-1, 1):
                for v in [43, 44]:
                    face(
                        "gymSeam",
                        P(u + j * 0.61 - 0.51, sd * v, arc(v) - 0.873),
                        P(u + j * 0.61 + 0.51, sd * v, arc(v) - 0.873),
                        P(u + j * 0.61 + 0.51, sd * (v + 1), arc(v + 1) - 0.873),
                        P(u + j * 0.61 - 0.51, sd * (v + 1), arc(v + 1) - 0.873),
                    )
    # Inset strip and perimeter vents visible at 00:18 in BV1Kn4y1d7T1.
    B("xbeam", 0, 0, 23.72, 78, 14, 0.54)
    B("xlite", 0, 0, 24.26, 77, 13.65, 0.08)
    for i in range(-38, 39, 2):
        B("ash", i, 0, 24.34, 0.108, 13.8, 0.12)
    for j in range(-6, 7, 2):
        B("ash", 0, j, 24.34, 77, 0.1, 0.15)
    for s in (-1, 1):
        for u in (-19, 19):
            B("xbeam", u, s * 38, arc(42) - 0.55, 10.1, 8, 4.02)
            B("xhall", u, s * 38, arc(42) + 3.47, 10.34, 8.14, 0.21)
            for v in range(5):
                B("lead", u, s * 42.04, arc(42) + 0.5 + 0.31 * v, 8, 0.07, 0.12)
        for u in (-38, -30, -10, 10, 30, 38):
            for a0, a1, w, k, dy in [
                (36, 40, 3.85, "frame", 0.19),
                (36.3, 39.7, 3.34, "xlite", 0.27),
            ]:
                face(
                    k,
                    P(u - w / 2, s * a0, arc(a0) + dy),
                    P(u + w / 2, s * a0, arc(a0) + dy),
                    P(u + w / 2, s * a1, arc(a1) + dy),
                    P(u - w / 2, s * a1, arc(a1) + dy),
                )


extra_palette.update(
    p7Ink="25283f",
    p7Green="255439",
    p7Gold="bb9b47",
    d7Honey="eedcbe",
    d8Flake="79745f",
    d8Dirt="57615a",
    d8Red="943732",
    d8Roll="b5ba99",
    d8Rust="825c43",
    d8Pale="abb7ac",
    d8Soffit="b6b1a1",
    d7Cream="efe9d9",
    d7Frost="d5dfeb",
    d7Azure="91b1d9",
    d7Deep="527aa6",
    d7Base="7c9292",
    d7Mortar="a9b2a9",
    d7Pink="dbb6b9",
    d7Mint="a5ccc0",
    d7Roof="376991",
    d7Patch="385369",
    d7Wash="5a87aa",
    d7Flashing="658dad",
    d7Concrete="9e9b92",
    d7Tint="4e5f64",
    d7Ochre="a39986",
    d7Curtain="c9c2ae",
    d7Lintel="6f7976",
)
extra_palette.update(
    s9plum="682f61",
    s9teal="207063",
    s9oat="cfab65",
    s9olive="909f5c",
    s9russet="943d24",
    s9amber="d88831",
    s9wax="dec883",
    s9shadow="3f4441",
    s9red="bb212d",
    s9ruby="832029",
    s9flap="e24940",
    s9pearl="f2ece0",
    s9sky="2870a7",
    s9sky2="79aacf",
    s9ink="303337",
    s9coal="24282b",
    s9mail="c29662",
    s9label="ede6cc",
    s9tin="958e84",
    s9leaf="677650",
    s9birch="b99779",
    s9dove="beb8a9",
)
extra_palette.update(cx9="c8552d", cx9b="83412e", pol9="223d72")
