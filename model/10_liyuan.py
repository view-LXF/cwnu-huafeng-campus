def meal_li(pg, y):
    F = meal_F
    B = local(*F(0, 0), 2.5770443325, y)

    def P(u, v, h):
        return pt(F(u, v), y + h)

    extra_palette.update(
        ly12Tile="cf9f94",
        ly12Brick="be8f81",
        ly12Cement="8d8575",
        ly12Sill="ebe0d7",
        ly12Trim="655454",
        ly12Alum="a4a9a8",
        ly12Pave="c5bdb1",
        ly12Dark="363d41",
        ly12Leaf="4d662a",
        ly12Glass="557078",
        ly12Gold="bdac6e",
        ly12Red="a43132",
        ly12Dust="987063",
        ly12Ceramic="d5a99a",
    )

    def lyFrontage12(y):
        G = lyNW12
        V = local(*G(0, 0), -0.8681, y)
        # Douyin 38.73 s. Open corner, pink square piers, a charcoal band at the parapet.
        for level, lo, hi in [(0, 0.28, 4.54), (1, 4.84, 8.54), (2, 8.76, 12.16)]:
            for k in range(6):
                x = (k + 0.5) * 5.34
                V("ly12Dark", x, -0.079, lo, 5.21, 0.146, hi - lo)
                if level in [1, 2, 3]:
                    V(
                        "ly12Glass" if (k + level) % 3 else "mlwindow",
                        x,
                        -0.168,
                        lo + 0.47,
                        4.47,
                        0.102,
                        hi - lo - 0.74,
                    )
                    for t in range(5):
                        V(
                            "ly12Alum",
                            x + (t - 2) * 1.1,
                            -0.213,
                            lo + 0.5,
                            0.042,
                            0.064,
                            hi - lo - 0.84,
                        )
                    V("ly12Alum", x, -0.231, hi - 0.95, 4.49, 0.06, 0.055)
                else:
                    for t in range(4):
                        V(
                            ["w11Pane", "mlwindow", "glass", "w10Smoky"][(t + k) % 4],
                            x + (t - 1.5) * 1.123,
                            -0.17,
                            0.52,
                            1.097,
                            0.078,
                            3.2,
                        )
                        V("ly12Alum", x + (t - 1.99) * 1.123, -0.232, 0.46, 0.04, 0.093, 3.31)
                    V("ly12Alum", x, -0.231, 2.93, 4.49, 0.06, 0.055)
            V("ly12Tile", 16, -1.115, hi - 0.13, 32.13, 2.28, 0.374)
            V("ly12Trim", 16, -2.25, hi - 0.064, 32.18, 0.061, 0.097)
            if level:
                V("ly12Tile", 16, -2.03, lo, 32.07, 0.382, 0.86)
                V("ly12Sill", 16, -2.038, lo + 0.859, 32.1, 0.431, 0.086)
            for k in range(7):
                x = min(31.83, 0.23 + 5.274 * k)
                V("ly12Tile", x, -1.83, lo - 0.1, 0.413, 0.553, hi - lo + 0.33)
                V("ly12Brick", x, -2.119, lo - 0.09, 0.358, 0.039, hi - lo + 0.294)
            if level == 2:
                V("ly12Tile", 16, -2.023, 12.265, 32.1, 0.407, 0.572)
                V("ly12Sill", 16, -2.055, 12.822, 32.1, 0.515, 0.096)
                V("ly12Trim", 16, -2.258, 12.568, 32.1, 0.06, 0.146)
                V("mlgranite", 16, -1.084, 12.198, 32.06, 2.21, 0.112)
        # Keep the original public sidewalk elevation and leave the courtyard open.
        V("ly12Pave", 16, -4.715, -0.41, 32.08, 9.54, 0.611)
        for k in range(33):
            V("ly12Cement", k, -4.78, 0.202, 0.014, 9.38, 0.009)
        for k in range(7):
            x = 0.23 + 5.274 * k
            data["blocks"].append(clean(rect(*G(x, -1.82), 0.446, 0.558, -0.8681)))
        for u in [4, 12, 24, 30]:
            V("lyshade", u, -8.1, 0.203, 1.78, 1.84, 0.175)
            V("grass", u, -8.1, 0.378, 1.62, 1.68, 0.023)
            if u in (4, 24, 30):
                tree(*G(u, -8.1), 8.9 + 0.8 * cos(u), 0, y + 0.376)
        avoid.append(Polygon([G(u, v) for u, v in [(-1, 0), (33, 0), (33, -11), (-1, -11)]]))

    # Curved pink-tile perimeter with piers, masonry spandrels, pale sills.
    shell0 = sh.orient_polygons(pg)
    # xhs 2024/7/15, the roof of the service spine sits below the office beam grid.
    cut12 = (
        sorted(shell0.exterior.coords, key=lambda o: math.dist(o, (540.72, 180.9)))[0],
        sorted(shell0.exterior.coords, key=lambda o: math.dist(o, (563.81, 176.82)))[0],
    )
    north12 = Polygon([*cut12, (660.0, 155.0), (650, 75), (470, 95), (470, 115)])
    tower12 = shell0.intersection(north12)
    hall12 = shell0.difference(north12)
    cap("mlgranite", tower12, y + 16.28)
    cap("ly12Pave", hall12, y + 12.31)
    for part in [LineString(cut12)]:
        if part.geom_type == "LineString" and part.length > 0.22:
            wall("lytile", part.coords[0], part.coords[-1], y + 12.26, y + 16.76)
            beam("lyslab", part.coords[0], part.coords[-1], y + 16.73, 0.247, 0.143)
    for a, c in zip(shell0.exterior.coords, shell0.exterior.coords[1:]):
        w = math.dist(a, c)
        ang = atan2(c[1] - a[1], c[0] - a[0])
        X = local(*a, ang, y)
        special = w > 31 and 519 < min(a[0], c[0]) < 521
        high12 = (a[1] + c[1]) * 0.5 < 178.65 and min(a[1], c[1]) < 176.96
        dz12 = 0.0 if high12 else 3.97
        wall("lytile", a, c, y - 1, y + 16.73 - dz12)
        X("lyslab", w / 2, -0.08, 16.68 - dz12, w + 0.1, 0.32, 0.16)
        X("lygrout", w / 2, -0.03, 16.24 - dz12, w + 0.06, 0.14, 0.095)
        X("lyCove", w / 2, -0.046, 0.11, w, 0.12, 0.48)
        if special:
            lyFrontage12(y)
            continue
        if 13.28 < w < 13.44 and 516 < min(a[0], c[0]) < 517:
            continue
        back12 = (
            min(a[0], c[0]) >= 563.8
            and min(a[1], c[1]) > 176.75
            and max(a[1], c[1]) < 284.3
            and w > 6.7
        )
        for j, h0 in enumerate([0.32, 4.96, 8.78, 12.57]):
            if j == 3 and not high12:
                continue
            h = 4.59 if j == 0 else 3.78
            X("lyslab", w / 2, -0.10, h0 + h - 0.35, w + 0.09, 0.28, 0.26)
            X("lygrout", w / 2, -0.04, h0 + h - 0.46, w + 0.06, 0.15, 0.07)
            # Remove the old shell windows behind the added front and sign.
            if (
                j == 0
                and abs(w - 44.065) < 0.22
                and min(a[0], c[0]) > 545
                and max(a[0], c[0]) < 561
            ):
                continue
            if j == 1 and 542 < min(a[0], c[0]) < 543 and 167 < min(a[1], c[1]) < 168:
                continue
            if back12 and j == 2:
                # Tight white casements, dark extraction risers and fan outlets.
                n = max(4, round(w / 0.81))
                for k in range(n):
                    q = (k + 0.5) * w / n
                    X(
                        "ly12Glass" if k % 4 != 3 else "mlwindow",
                        q,
                        -0.077,
                        h0 + 0.448,
                        w / n - 0.014,
                        0.127,
                        2.683,
                    )
                    X("ly12Sill", q - w / n / 2, -0.159, h0 + 0.443, 0.065, 0.083, 2.708)
                    for level in (0.432, 2.229, 3.124):
                        X("ly12Sill", q, -0.153, h0 + level, w / n + 0.006, 0.092, 0.065)
                for k in range(max(1, round(w / 11.71))):
                    q = (k + 0.55) * w / max(1, round(w / 11.71))
                    X("ly12Dark", q, -0.523, 6.13, 0.796, 0.725, 7.755)
                    X("w10Aqua", q, -0.869, 6.22, 0.771, 0.067, 7.655)
                    for h12 in range(7):
                        X("ly12Alum", q, -0.535, 6.33 + h12 * 1.184, 0.832, 0.786, 0.048)
                    X("ly12Alum", q, -0.162, 13.71, 0.881, 1.764, 0.497)
                    X("ly12Dark", q, 0.708, 13.407, 0.798, 0.732, 0.765)
                continue
            if (
                j in (0, 1)
                and min(a[0], c[0]) >= 527.56
                and max(a[0], c[0]) < 545.42
                and 215.8 < min(a[1], c[1]) < 223.45
            ):
                n12 = max(2, round(w / 1.16))
                for k12 in range(n12):
                    u12 = (k12 + 0.5) * w / n12
                    X(
                        "ly12Glass" if (k12 + j) % 3 else "w11Pane",
                        u12,
                        -0.053,
                        h0 + 0.266,
                        w / n12 - 0.018,
                        0.123,
                        h - 0.93,
                    )
                    X("ly12Sill", u12 - w / n12 * 0.5, -0.135, h0 + 0.234, 0.046, 0.065, h - 0.875)
                    X("ly12Sill", u12, -0.132, h0 + h - 1.53, w / n12 + 0.014, 0.063, 0.051)
                    if j == 0 and w > 6.1:
                        X("ly12Red", u12, -0.165, 1.71, w / n12 + 0.004, 0.039, 0.176)
                        if k12 % 2 == 0 and "lettering" in globals():
                            lettering(
                                "李园餐厅",
                                "ly12Sill",
                                *uv(*a, ang, u12, -0.194),
                                ang + pi,
                                y + 1.797,
                                0.119,
                                0.15,
                            )
                if j == 0 and 541.9 < max(a[0], c[0]) < 542.5:
                    X("ly12Trim", w * 0.42, -0.776, 0.27, 1.314, 1.168, 2.04)
                    for shelf12 in range(14):
                        X("ly12Dust", w * 0.42, -1.377, 0.34 + shelf12 * 0.141, 1.37, 0.062, 0.076)
                continue
            bays = max(1, round(w / 4.55))
            for i in range(bays):
                u = w * (i + 0.5) / bays
                W = w / bays * (0.87 if j == 0 else 0.63)
                sill = 0.26 if not j else 0.93
                wh = 3.38 if not j else 1.86
                X(
                    ("mlwindow", "glass", "skyglass", "slate")[(i + 2 * j + int(a[0])) % 4],
                    u,
                    -0.044,
                    h0 + sill,
                    W,
                    0.1,
                    wh,
                )
                X("lyslab", u, -0.1, h0 + sill - 0.1, W + 0.24, 0.24, 0.12)
                X("frame", u, -0.114, h0 + sill + wh * 0.68, W, 0.042, 0.057)
                for m in (-1, 0, 1):
                    X("frame", u + W * 0.495 * m, -0.113, h0 + sill, 0.054, 0.055, wh)
                if high12 and j in (1, 2, 3) and (i + 2 * j + int(a[0])) % 4 != 0:
                    q = u - 0.519 * W
                    X("AC", q, -0.379, h0 + 0.742, 0.833, 0.493, 0.579)
                    for k in range(7):
                        X("ly12Alum", q, -0.637, h0 + 0.816 + 0.061 * k, 0.726, 0.052, 0.028)
                    for sg in (-1, 1):
                        X("ly12Trim", q + 0.287 * sg, -0.318, h0 + 0.694, 0.071, 0.72, 0.08)
        if (a[1] + c[1]) * 0.5 < 168:
            if 543 < a[0] < 552 and c[0] > a[0] and c[1] < a[1]:
                X("w11Sky", w / 2, -0.32, 14.89, w + 0.16, 0.19, 1.81)
                # Read across adjacent canted panels from the pedestrian gate.
                text11 = "理咨询中心" if a[0] < 548 else "大学生心"
                if "lettering" in globals():
                    lettering(
                        text11,
                        "w11White",
                        *uv(*a, ang, w * 0.5, -0.446),
                        ang + pi,
                        y + 15.76,
                        1.13,
                        w / (len(text11) + 0.42),
                    )

    # Southwest return of the cantilevered gallery, adjoining the long dining front.
    for lev, h, ht in [(0, 0.4, 3.95), (1, 4.965, 3.1), (2, 8.92, 2.5)]:
        for g in range(4):
            u = 10.02 + 3.28 * g
            B("ly12Dark", u, -0.133, h, 3.25, 0.179, ht)
            for n in range(3):
                B(
                    ("mlwindow", "glass", "ly12Glass", "w10Smoky")[(lev + g + n) % 4],
                    u + 1.039 * (n - 1),
                    -0.214,
                    h + 0.099,
                    1.001,
                    0.081,
                    ht - 0.278,
                )
                B("ly12Sill", u + 1.039 * (n - 1.5), -0.292, h + 0.073, 0.039, 0.057, ht - 0.16)
            B("ly12Sill", u, -0.285, h + ht * 0.723, 3.18, 0.092, 0.071)
        B("ly12Sill", 14.95, -0.235, h + ht - 0.076, 13.28, 0.577, 0.24)
        if lev == 0:
            B("ly12Tile", 15.06, -1.605, 4.57, 13.36, 3.19, 0.36)
            for u in [10.44, 13.74, 17.25, 20.55]:
                B("ly12Alum", u, -1.52, 4.498, 1.11, 0.323, 0.085)
                B("glow", u, -1.52, 4.489, 0.963, 0.232, 0.013)
        if lev == 1:
            B("ly12Tile", 15.06, -1.601, 8.264, 13.36, 3.18, 0.399)
    for u in (8.93, 12.32, 14.857, 20.698):
        disk("lytile", *F(u, -2.52), y + 4.93, 0.283, 3.334, 24)
        disk("teaW10" if u == 20.698 else "lytile", *F(u, -2.52), y + 0.26, 0.283, 4.31, 24)
        disk("lyslab", *F(u, -2.52), y + 0.26, 0.315, 0.29, 20)
    for u, w in [(8.59, 0.613), (16.81, 9.623)]:
        B("lyslab", u, -2.95, 4.93, w, 0.21, 0.94)
        B("ivory", u, -2.95, 5.87, w, 0.255, 0.081)

    # BV1n2gazqEWn at 153.967 to 167.967. Facing the door across the upper landing.
    def label11(text, m, u, v, h, size, spacing):
        if "lettering" in globals():
            lettering(text, m, *F(u, v), pi + 2.5770443325, y + h, size, spacing)

    B("w11Ink", 10.54, -0.235, 4.94, 4.08, 0.123, 2.86)
    B("w11Blue", 10.54, -0.313, 4.98, 2.58, 0.049, 2.76)
    for u in (9.24, 10.54, 11.84):
        B("lyrail", u, -0.355, 4.99, 0.041, 0.075, 2.79)
    B("w11Notice", 10.54, -0.401, 6.065, 2.55, 0.027, 0.082)
    for u in (9.012, 12.25):
        for j in range(6):
            B(
                "w11Wood" if j % 2 else "w11Slat",
                u + (j - 2.5) * 0.121,
                -0.435,
                4.94,
                0.095,
                0.29 - (j % 2) * 0.077,
                2.87,
            )
    for u in (8.65, 13.38):
        B("w11White", u, -0.28, 4.94, 1.45, 0.13, 2.91)
        B("w11Sand", u, -0.372, 5.27, 1.42, 0.04, 2.25)
    # Low-relief art on the printed light-meal display and adjacent coffee image.
    for u, col in [(8.65, "w11Seal"), (13.38, "w11Leaf")]:

        def round11(u, h, r, mat, v):
            for i in range(18):
                a = i * pi / 9
                b = a + pi / 9
                tri(
                    mat,
                    P(u, v, h),
                    P(u + r * cos(a), v, h + r * sin(a) * 0.76),
                    P(u + r * cos(b), v, h + r * sin(b) * 0.76),
                )

        round11(u, 6.28, 0.575, col, -0.397)
        if u < 10:
            round11(u, 6.28, 0.411, "w11Warm", -0.402)
            round11(u, 6.28, 0.322, "w11Seal", -0.407)
            for a in (-0.13, 0.13):
                round11(u + a * 0.63, 6.26, 0.106, "w11White", -0.415)
        else:
            for i in range(12):
                round11(
                    u + 0.355 * cos(i * pi / 6),
                    6.28 + 0.26 * sin(i * pi / 6),
                    0.123,
                    ("w11White", "w11Red", "w11Notice", "mlLeaf")[i % 4],
                    -0.401 - i * 0.001,
                )
    label11("轻食", "w11Ink", 13.38, -0.422, 7.19, 0.34, 0.393)
    label11("深夜食堂", "w11Ink", 13.38, -0.422, 5.56, 0.202, 0.244)
    B("AC", 14.81, -0.654, 4.945, 1.11, 0.616, 1.51)
    for h in (5.04, 5.74):
        B("w11Ink", 14.92, -0.983, h, 0.755, 0.039, 0.607)
        for i in range(16):
            B("lyrail", 14.57 + i * 0.046, -1.014, h, 0.023, 0.04, 0.604)
    # Portable sign offset from the walking line.
    B("w11Notice", 11.52, -0.91, 5.085, 0.74, 0.065, 1.19)
    for u in (11.13, 11.91):
        B("lyrail", u, -0.91, 4.94, 0.035, 0.065, 1.38)
        B("w11Ink", u, -0.91, 4.932, 0.058, 0.56, 0.045)
    label11("自选炸鸡", "w11Red", 11.52, -0.96, 6.05, 0.145, 0.16)
    label11("9.9", "w11Red", 11.52, -0.96, 5.72, 0.215, 0.194)
    B("w11Warm", 11.52, -0.949, 5.15, 0.66, 0.018, 0.35)
    # 2025 BV1n2gazqEWn, 140.4–151.8 s. The canopy is only over the right run.
    # Projecting slab and edge walls reach the second-floor passage.
    B("lytile", 10.34, -5.737, 4.485, 3.36, 5.074, 0.445)
    B("lyslab", 8.76, -5.65, 4.93, 0.2, 5.27, 0.96)
    B("lyslab", 10.37, -8.19, 4.93, 3.39, 0.18, 0.96)
    B("ly12Sill", 10.37, -8.19, 5.89, 3.48, 0.252, 0.052)
    B("ly12Sill", 8.76, -5.65, 5.89, 0.252, 5.21, 0.052)
    for v in [-7.77, -3.55]:
        disk("lytile", *F(9.25, v), y + 0.26, 0.225, 4.24, 16)
        disk("ly12Brick", *F(9.25, v), y + 0.26, 0.249, 0.359, 16)
    for v, w, num in [(-7.26, 1.49, 32), (-5.04, 2.17, 28)]:
        d = 9.08 / num
        moving = num == 32
        meal_ribbon("steel" if moving else "lytile", P, 12, 21.08, v, 4.36, -0.31, w, 0.47)
        for j in range(num):
            u = 12 + (j + 0.5) * d
            h = 4.93 - 4.67 * j / num
            B("ly12Dark" if moving else "riser", u, v, h - 0.224, d, w, 0.224)
            if moving:
                B("ly12Alum", u + d / 2 - 0.025, v, h - 0.025, 0.047, w, 0.026)
                for edge in (-1, 1):
                    B("ly12Gold", u, v + edge * (w * 0.5 - 0.09), h - 0.011, d, 0.038, 0.015)
                for band in range(19):
                    B("ly12Cement", u, v + (band - 9) * 0.063, h - 0.003, d - 0.069, 0.011, 0.008)
            else:
                B("ly12Sill", u + d / 2 - 0.016, v, h - 0.018, 0.047, w, 0.019)
                for edge in (-1, 1):
                    B(
                        "ly12Dark",
                        u,
                        v + edge * (w * 0.5 - 0.06),
                        h - 0.155,
                        d + 0.002,
                        0.117,
                        0.166,
                    )
                    B("ly12Brick", u, v + edge * (w * 0.5 + 0.021), h - 0.44, d, 0.069, 0.419)
                if j % 2 == 1:
                    B("w11Stair", u + d / 2 + 0.012, v, h - 0.152, 0.014, w - 0.253, 0.123)
                    if "lettering" in globals():
                        lettering(
                            "欢迎光临 注意台阶 小心地滑",
                            "w11Notice",
                            *F(u + d / 2 + 0.021, v),
                            2.5770443325 - pi / 2,
                            y + h - 0.09,
                            0.097,
                            0.125,
                        )
                if j in (3, 5, 11, 15, 19, 20, 23, 26):
                    p13 = v + 0.64 * cos(3.97 * j)
                    tri(
                        "ly12Dust" if j % 3 else "ly12Gold",
                        P(u - 0.045, p13, h + 0.003),
                        P(u + 0.014, p13 + 0.039, h + 0.013),
                        P(u + 0.036, p13 - 0.016, h + 0.005),
                    )
        for sg in [-1, 1]:
            f = v + sg * w / 2
            if moving:
                meal_ribbon("lyglass", P, 12, 21.08, f, 4.89, 0.22, 0.058, 0.925)
                meal_ribbon("w11Teal", P, 12, 21.08, f, 4.94, 0.27, 0.142, 0.173)
            else:
                for j in range(46):
                    u = 12 + 9.08 * j / 45
                    h = 4.93 - 4.67 * j / 45
                    w13 = 0.054 if j % 5 == 0 else 0.021
                    B("steel" if j % 5 else "lyrail", u, f, h - 0.068, w13, w13, 0.997)
                for z in [0.19, 0.73]:
                    meal_ribbon("lyrail", P, 12, 21.08, f, 4.93 + z, 0.26 + z, 0.031, 0.032)
            meal_ribbon("rubber" if moving else "lyrail", P, 12, 21.08, f, 5.84, 1.17, 0.099, 0.081)
            if moving:
                for u, h, left in [(11.58, 5.84, -1), (21.6, 1.17, 1)]:
                    ext13 = 0.42 if left < 0 else 0.52
                    B("rubber", u, f, h, ext13 * 2, 0.099, 0.081)
                    B("lyglass", u, f, h - 0.9, ext13 * 2, 0.07, 0.9)
                    # Curved black return belt and the glazed end cheek.
                    p0 = u + ext13 * left
                    for k13 in range(12):
                        a13 = pi * k13 / 12
                        b13 = a13 + pi / 12

                        def edge13(a13, t13, r13):
                            return P(p0 + left * r13 * sin(a13), f + t13, h - 0.31 + r13 * cos(a13))

                        for t13 in (-0.049, 0.049):
                            face(
                                "rubber",
                                edge13(a13, t13, 0.391),
                                edge13(b13, t13, 0.391),
                                edge13(b13, t13, 0.31),
                                edge13(a13, t13, 0.31),
                            )
                            tri(
                                "lyglass",
                                P(p0, f + t13 * 0.65, h - 0.31),
                                edge13(a13, t13 * 0.65, 0.31),
                                edge13(b13, t13 * 0.65, 0.31),
                            )
                        face(
                            "rubber",
                            edge13(a13, -0.049, 0.391),
                            edge13(a13, 0.049, 0.391),
                            edge13(b13, 0.049, 0.391),
                            edge13(b13, -0.049, 0.391),
                        )
        if moving:
            B("lead", 21.88, v, 0.264, 1.78, w, 0.075)
            for k in range(17):
                B("lyrail", 21.17 + 0.087 * k, v, 0.339, 0.032, w - 0.09, 0.009)
            for sg in (-1, 1):
                f = v + 0.783 * sg
                meal_ribbon("lyrail", P, 12, 21.08, f, 4.43, -0.24, 0.057, 0.616)
                for i in range(15):
                    B("steel", 12 + i * 0.644, f + 0.038 * sg, 4.43 - i * 0.331, 0.019, 0.025, 0.62)
                    B(
                        "lyrail",
                        12 + i * 0.644,
                        f - 0.031 * sg,
                        4.98 - i * 0.331,
                        0.019,
                        0.037,
                        0.857,
                    )
                for dh in (0.14, 0.45):
                    meal_ribbon(
                        "lyrib", P, 12, 21.08, f + 0.041 * sg, 4.43 + dh, -0.24 + dh, 0.018, 0.021
                    )
    # 132.23 s: pink tiled portal under the outer truss, brown foot pieces.
    # The support crossbeam seats against the sloping soffit, below the belt.
    for f13 in (-8.125, -6.396):
        B("ly12Tile", 15.333, f13, 0.262, 0.358, 0.349, 2.015)
        B("ly12Dust", 15.333, f13, 0.262, 0.393, 0.373, 0.189)
        for h13 in (0.766, 1.277, 1.788):
            B("ly12Brick", 15.333, f13, h13, 0.361, 0.353, 0.013)
    B("ly12Tile", 15.333, -7.261, 2.277, 0.44, 2.081, 0.245)
    B("ly12Brick", 15.333, -7.261, 2.517, 0.428, 2.031, 0.012)
    for f13 in (-7.817, -6.737):
        B("steel", 15.333, f13, 2.529, 0.264, 0.321, 0.043)
        meal_ribbon("ly12Dark", P, 15.217, 15.449, f13, 2.637, 2.518, 0.282, 0.071)
    # A recessed blue shutter between the two pillars. End wall closes the
    # underside of the landing, which cannot be accessed from the plaza.
    B("ly12Tile", 9.288, -5.683, 0.262, 0.238, 4.202, 4.223)
    B("ly12Dark", 9.142, -5.011, 0.262, 0.072, 2.469, 2.33)
    B("w10Deck", 9.087, -5.011, 0.264, 0.039, 2.352, 2.217)
    for i13 in range(24):
        B(
            "ly12Alum" if i13 == 0 else "w11Blue",
            9.062,
            -5.011,
            0.271 + i13 * 0.091,
            0.025,
            2.342,
            0.016,
        )
    B("ly12Cement", 9.083, -5.011, 2.521, 0.261, 2.523, 0.241)
    # Green bin and its handles sit in the wedge below the steps, out of the footpath.
    for v13 in (-6.299, -6.861):
        disk("rubber", *F(17.41, v13), y + 0.262, 0.072, 0.122, 12)
    B("ly12Leaf", 17.32, -6.578, 0.339, 0.599, 0.632, 0.858)
    B("w10Bed", 17.32, -6.578, 1.183, 0.681, 0.703, 0.063)
    B("ly12Leaf", 17.605, -6.578, 1.245, 0.059, 0.715, 0.044)
    B("ly12Dark", 17.643, -6.578, 1.075, 0.061, 0.274, 0.077)
    # 154.40 s: open umbrella storage below a white and green name panel.
    B("w11White", 17.205, -0.517, 6.895, 3.966, 0.132, 0.635)
    if "lettering" in globals():
        lettering(
            "雨伞存放处", "ly12Leaf", *F(17.205, -0.592), 2.5770443325 + pi, y + 7.205, 0.289, 0.399
        )
    for u13 in (15.402, 17.208, 19.022):
        B("ly12Dark", u13, -0.752, 4.93, 0.046, 0.043, 0.65)
        B("ly12Dark", u13, -0.703, 4.935, 0.06, 0.582, 0.049)
    B("ly12Alum", 17.206, -0.617, 5.475, 3.749, 0.648, 0.074)
    for u13 in range(20):
        B("w11Sand", 15.393 + 0.191 * u13, -0.67, 5.554, 0.027, 0.542, 1.276)
    for h13 in range(8):
        B("w11Sand", 17.208, -0.67, 5.548 + 0.183 * h13, 3.68, 0.546, 0.026)
    # Thin diagonal tube braces and a short flat canopy extension at each end.
    for v in [-8.25, -6.27]:
        for u0, u1, h0, h1 in [
            (10.16, 12, 4.93, 4.93),
            (12, 21.08, 4.93, 0.26),
            (21.08, 22.78, 0.26, 0.26),
        ]:
            meal_ribbon("lyrib", P, u0, u1, v, h0 + 2.17, h1 + 2.17, 0.079, 0.074)
        for i in range(8):
            u = 12 + 9.08 * i / 7
            h = 4.93 - 4.67 * i / 7
            B("lyrib", u, v, max(0.26, h - 0.34), 0.068, 0.068, h + 2.178 - max(0.26, h - 0.34))
            if i < 7:
                meal_ribbon("lyrib", P, u, u + 1.29, v, h + 1.959, h + 0.21, 0.042, 0.075)
        for u, h in [(9.751, 4.93), (22.68, 0.26)]:
            B("lyrib", u, v, h, 0.059, 0.059, 2.19)
            B("steel", u, v, h, 0.138, 0.124, 0.079)
            if u < 10:
                B("lyrib", 9.97, v, h + 2.17, 0.485, 0.079, 0.074)
    for u0, u1, h0, h1 in [
        (10.16, 12, 4.93, 4.93),
        (12, 21.08, 4.93, 0.26),
        (21.08, 22.78, 0.26, 0.26),
    ]:
        for j in range(12):

            def hood(u, h, t, r=0):
                theta = pi * t / 12
                return P(u, -7.26 - 1.093 * cos(theta), h + 2.18 + (0.62 + r) * sin(theta) + r)

            face(
                "lyhood", hood(u0, h0, j), hood(u0, h0, j + 1), hood(u1, h1, j + 1), hood(u1, h1, j)
            )
            for s in range(7 if u0 == 12 else 2):
                r = s / (7 if u0 == 12 else 2)
                u = u0 + (u1 - u0) * r
                h = h0 + (h1 - h0) * r
                face(
                    "lyrib",
                    hood(u, h, j, 0.018),
                    hood(u, h, j + 1, 0.018),
                    hood(u + 0.058, h, j + 1, 0.018),
                    hood(u + 0.058, h, j, 0.018),
                )
        meal_ribbon("lyrib", P, u0, u1, -7.26, h0 + 2.717, h1 + 2.717, 0.061, 0.076)
    for u in (13.64, 19.23):
        h = 4.93 - (u - 12) * 4.67 / 9.08
        B("lyrail", u, -7.26, h + 2.48, 0.36, 0.71, 0.078)
        B("lyrib", u, -7.26, h + 2.558, 0.049, 0.047, 0.17)
        B("glow", u, -7.26, h + 2.469, 0.31, 0.63, 0.012)
    for v in (-6.515, -8.005):
        meal_ribbon("w11Teal", P, 12, 21.08, v, 5.74, 1.07, 0.126, 0.106)
    for v in (-7.14, -6.69):
        B("steel", 22.145, v, 2.785, 0.018, 0.018, 0.167)
    B("ly12Dark", 22.145, -6.91, 2.453, 0.075, 0.848, 0.344)
    B("w11Red", 22.187, -6.91, 2.687, 0.014, 0.819, 0.084)
    if "lettering" in globals():
        lettering(
            "上行", "ly12Sill", *F(22.192, -6.91), 2.5770443325 - pi / 2, y + 2.562, 0.113, 0.147
        )
    # 143–147 s: the gold sign spans a deep lintel. The upper arcade
    # has recessed windows, with the corner pier supporting the parapet.
    J = local(542.26, 223.29, atan2(10.73, 3.08), y)
    for h13 in (4.499, 8.264):
        J("ly12Tile", 5.58, 1.232, h13, 11.214, 2.498, 0.43)
        J("ly12Ceramic", 5.58, 2.287, h13 + 0.354, 11.224, 0.419, 0.972)
        J("ly12Sill", 5.58, 2.295, h13 + 1.326, 11.278, 0.482, 0.093)
        J("ly12Trim", 5.58, 2.491, h13 + 0.598, 11.222, 0.049, 0.045)
    for i in (1.478, 6.029, 10.834):
        q = uv(542.26, 223.29, atan2(10.73, 3.08), i, 2.192)
        disk("ly12Tile", *q, y + 0.243, 0.302, 8.025, 24)
        disk("ly12Brick", *q, y + 0.243, 0.311, 0.351, 24)
        data["blocks"].append(clean(ring(*q, 0.36, 16)))
    for i, t13 in enumerate("李园餐厅"):
        if "lettering" in globals():
            for dep13, mat13 in [(2.522, "ly12Trim"), (2.54, "ly12Gold")]:
                q = uv(542.26, 223.29, atan2(10.73, 3.08), 3.14 + i * 1.664, dep13)
                lettering(t13, mat13, *q, atan2(10.73, 3.08), y + 5.364, 0.791, 0.877)
    # Paved space between the southwest vestibule and R047. The stair runs inward,
    # toward the corner, with traffic passing its toe and the seated area beyond it.
    L = lyFront12
    floor12 = Polygon(
        [
            L(u, v)
            for u, v in [
                (34.81, 2.69),
                (34.81, 21.68),
                (45, 27.45),
                (50, 29.67),
                (61, 25.66),
                (103.5, 13.8),
                (103.5, 2.75),
            ]
        ]
    ).difference(pg)
    cap("ly12Pave", floor12, y + 0.247)
    for a12, c12 in zip(floor12.exterior.coords, floor12.exterior.coords[1:]):
        wall("ly12Cement", a12, c12, y - 0.071, y + 0.247)
    avoid.append(floor12)
    for u in np.arange(35.5, 103, 1.43):
        cut = LineString([L(u, 2.75), L(u, 28.45)]).intersection(floor12.buffer(-0.09))
        if cut.geom_type == "LineString" and not cut.is_empty and cut.length > 0.7:
            beam("ly12Cement", cut.coords[0], cut.coords[-1], y + 0.247, 0.022, 0.006)
    for u in [3.16, 6.04, 8.92, 11.80, 14.68, 17.56, 20.44, 23.32]:
        cut = LineString([L(35.0, u), L(103.0, u)]).intersection(floor12.buffer(-0.11))
        for cc in sh.get_parts(cut):
            if cc.geom_type == "LineString" and not cc.is_empty and cc.length > 0.6:
                beam("ly12Cement", cc.coords[0], cc.coords[-1], y + 0.247, 0.021, 0.006)
    # Passenger landing, tiled tread nosings, and a continuous return toward the dining doors.
    B("mlgranite", 15.062, -4.53, -0.14, 13.38, 9.075, 0.402)
    # Keep the storefront threshold flush with its service window.
    B("ly12Sill", 17.56, -1.31, 0.263, 5.826, 0.46, 0.038)
    B("ly12Trim", 17.56, -1.554, 0.267, 5.808, 0.04, 0.034)
    for u in np.arange(8.55, 21.5, 0.98):
        B("lead", u, -8.794, 0.264, 0.978, 0.197, 0.027)
        for j in range(10):
            B("lyrail", u - 0.433 + j * 0.098, -8.799, 0.29, 0.032, 0.181, 0.014)
    data["liPlaza12"] = clean(
        [
            L(u, v)
            for u, v in [
                (35, 2.7),
                (35, 21),
                (45, 27),
                (50, 29),
                (61, 25.3),
                (103, 13.6),
                (103, 2.75),
            ]
        ]
    )
    data["liBase"] = y
    # Treads and guardrails have separate collision envelopes. There is a shared
    # landing behind the posts. Do not close it with a ground-level barrier.
    for u0, u1, v0, v1 in [
        (8.66, 9.62, -8.28, -3.12),
        (9.62, 12.05, -8.32, -8.04),
        (12.05, 22.035, -8.35, -7.83),
        (11.99, 22.035, -6.72, -5.89),
        (12, 21.25, -4.164, -3.85),
        (12, 21.61, -3.128, -2.77),
        (11.04, 12.04, -1.24, -0.56),
        (9.59, 9.93, -6.46, -6.07),
        (15.201, 19.236, -1.137, -0.208),
    ]:
        data["blocks"].append(
            clean([F(u, v) for u, v in [(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)]])
        )
    # Folded paired strip covers. Follow the high-resolution aerial trace.
    b = y + 12.31
    path = LineString([(531.6, 206.2), (546, 195.5), (565, 226.8), (588, 260.2), (595.5, 277)])
    for side in [-1, 1]:
        deck = path.offset_curve(side * 3.2, quad_segs=3)
        cover = deck.buffer(1.8, cap_style=2).intersection(pg.buffer(-1))
        cap("w11Tin", cover, b + 2.72)
        for g in sh.get_parts(cover):
            for a, c in zip(g.exterior.coords, g.exterior.coords[1:]):
                beam("lyrib", a, c, b + 2.48, 0.11, 0.24)
        for dist in np.arange(0.75, deck.length, 3.44):
            p = deck.interpolate(dist)
            q = deck.interpolate(dist + 0.1)
            if pg.boundary.distance(p) < 2.05 or not pg.contains(p):
                continue
            X = local(p.x, p.y, atan2(q.y - p.y, q.x - p.x), b)
            X("steel", 0, 0, 2.41, 0.093, 3.56, 0.28)
            for f in [-1.45, 1.45]:
                X("lyrail", 0, f, 0, 0.12, 0.12, 2.45)

    # Douyin 7667135425409314043, 38.73 and 57.086 s. Shaded tables and planters.
    terrace11 = []
    for x, z in [lyNW12(u, 2.43) for u in (-2.2, 3.2, 8.6, 14.0, 19.4, 24.8)] + [
        (550, 188),
        (556, 193),
    ]:
        if path.distance(sh.Point(x, z)) < 6.84 or pg.boundary.distance(sh.Point(x, z)) < 2.02:
            continue
        red11 = x > 548
        terrace11.append(sh.Point(x, z))
        shade = local(x, z, -0.71, b)
        disk("lyrail", x, z, b, 0.051, 2.41, 8)
        disk("w11Sand", x, z, b, 0.325, 0.14, 10)
        disk("lyrail", x, z, b + 0.855, 0.774, 0.077, 12)
        for q in range(4):
            X, Z = uv(x, z, -0.71 + pi * q / 2, 1.14, 0)
            disk("w11Ink", X, Z, b, 0.063, 0.486, 6)
            disk("w11White", X, Z, b + 0.485, 0.278, 0.093, 8)
        for k in range(8):
            A, C = [
                pt(uv(x, z, -0.71 + pi * j / 4, 1.92 if j % 2 == 0 else 2.71, 0), b + 2.37)
                for j in (k, k + 1)
            ]
            tri("w11Canopy" if red11 else "w11Ivory", A, C, (x, b + 2.985, z))
            face(
                "w11Red" if red11 else "w11Sand",
                A,
                C,
                (C[0], b + 2.28, C[2]),
                (A[0], b + 2.28, A[2]),
            )
    rng11 = random.Random(792)
    bed11 = pg.buffer(-1.34).exterior
    for d11 in np.arange(0, bed11.length, 2.12):
        q11 = bed11.interpolate(d11)
        if q11.y < 180 or q11.y > 280 or path.distance(q11) < 6.25 or q11.x > 571:
            continue
        if any(q11.distance(p) < 3.38 for p in terrace11):
            continue
        if q11.distance(sh.Point(527, 209)) < 5.8:
            continue
        x, z = q11.coords[0]
        disk("w11White", x, z, b, 0.4, 0.78, 8)
        disk("w11Sand", x, z, b + 0.74, 0.454, 0.104, 8)
        disk("w11Seal", x, z, b + 0.835, 0.377, 0.035, 8)
        disk("w11Seal", x, z, b + 0.85, 0.046, 0.49, 6)
        # Varied light-catching shoots in individual roof pots, no extra tree records.
        crown13 = rng11.uniform(0.64, 1.27)
        lift13 = rng11.uniform(1.074, 1.251)
        for a13 in range(21):
            phi13 = a13 * 2.399963 + 1.28 * d11
            r13 = math.sqrt((a13 + 0.5) / 21) * 0.501 * crown13
            h13 = lift13 + 0.59 * crown13 - r13 * 0.85 + rng11.uniform(-0.064, 0.071)
            root13 = pt(uv(x, z, phi13, 0.057, 0), b + 0.932)
            mid13 = pt(uv(x, z, phi13, r13 * 0.675, 0.053), b + h13 - 0.129)
            tip13 = pt(uv(x, z, phi13, r13, 0), b + h13)
            tri("w11Leaf" if a13 % 4 else "mlLeaf2", root13, mid13, tip13)
            for s13 in (-1, 1):
                leaf13 = ("w11Leaf", "ly12Leaf", "mlLeaf", "mlLeaf2")[rng11.randrange(4)]
                e13 = pt(
                    uv(x, z, phi13, r13 + 0.121, s13 * 0.084),
                    b + h13 + rng11.uniform(-0.083, 0.081),
                )
                a13b = pt(uv(x, z, phi13, r13 - 0.072, s13 * 0.126), b + h13 - 0.108)
                tri(leaf13, mid13, a13b, e13)
                tri(leaf13, mid13, e13, tip13)
                tri("mlLeaf2" if s13 < 0 else "ly12Leaf", root13, mid13, a13b)
    # xhs 6694c4db00000000030262dc and the drone agree on a continuous sealed
    # rooftop service room under a split metal eave, not two hovering flat strips.
    service = path.buffer(2.69, join_style=2, cap_style=2).intersection(pg.buffer(-2.2))
    cap("ly12Cement", service, b + 2.652)
    for side in sh.get_parts(service):
        if side.geom_type != "Polygon":
            continue
        for a12, c12 in zip(side.exterior.coords, side.exterior.coords[1:]):
            wall("ly12Tile", a12, c12, b, b + 2.64)
            L12 = math.dist(a12, c12)
            if L12 < 3.43:
                continue
            a12b = atan2(c12[1] - a12[1], c12[0] - a12[0])
            D12 = local(*a12, a12b, b)
            sign12 = -1 if side.exterior.is_ccw else 1
            count = max(1, int(L12 / 3.94))
            for k in range(count):
                u = L12 * (k + 0.5) / count
                D12("ly12Glass", u, 0.049 * sign12, 0.822, 2.063, 0.08, 1.31)
                for t12 in range(6):
                    D12(
                        "ly12Sill",
                        u + (t12 - 2.5) * 0.397,
                        0.093 * sign12,
                        0.806,
                        0.027,
                        0.033,
                        1.343,
                    )
                D12("ly12Sill", u, 0.096 * sign12, 1.754, 2.063, 0.047, 0.044)
                if k % 3 != 0:
                    D12("AC", u + 0.38, 0.323 * sign12, 0.086, 0.949, 0.435, 0.546)
                    D12("ly12Alum", u + 0.272, 0.555 * sign12, 0.147, 0.488, 0.043, 0.397)
                    for l in range(7):
                        D12(
                            "ly12Dark",
                            u + 0.272,
                            0.585 * sign12,
                            0.182 + 0.051 * l,
                            0.422,
                            0.012,
                            0.023,
                        )
    # Concrete beam grid and tilted corner air conditioners on the taller north oval.
    high12 = local(555.782, 167.013, -0.9554, y + 16.28)
    for a12 in (-6.07, -1.87, 2.34, 6.55):
        high12("ly12Cement", a12, 0, 1.312, 0.217, 9.13, 0.321)
        for c12 in (-4.415, 4.415):
            high12("ly12Cement", a12, c12, 0, 0.307, 0.323, 1.345)
    for c12 in (-4.415, 0, 4.415):
        high12("ly12Cement", 0.24, c12, 1.376, 12.95, 0.204, 0.309)
    for x12, z12 in [(552.4, 165.9), (559.35, 165.92)]:
        disk("ly12Alum", x12, z12, y + 16.28, 0.097, 4.06, 14)
        disk("ly12Alum", x12, z12, y + 20.34, 0.037, 2.66, 10)
    for x, z, a in [(556, 168, -0.79), (594, 296, -0.52), (520.1, 214.7, -0.6)]:
        b = y + (16.28 if z < 175 else 12.31)
        X = local(x, z, a, b)
        X("lytile", 0, 0, 0, 7.4, 4.08, 3.12)
        X("roofmetal", 0, 0, 3.12, 7.68, 4.32, 0.19)
        X("mlshadow", 1.26, -2.08, 0.1, 1.24, 0.092, 2.24)
        for i in (-1, 1):
            X("jamb", 3.1 * i, 0, 3.28, 0.18, 0.18, 1.17)
        X("jamb", 0, 0, 4.37, 6.42, 0.17, 0.18)
