def roads7_align(wid, pt):
    q = list(pt)
    if wid == "550986788":
        q[2:5] = [
            (-451.0, 46.81),
            (-452.04, 51.04),
            (-452.05, 55.39),
            (-451.06, 59.21),
            (-449.35, 62.01),
            (-445.99, 64.7),
        ]
    if wid == "550986817":
        q[6:11] = [
            (409.8, 255.7),
            (430, 260.1),
            (445, 261.8),
            (456.3, 261.3),
            (464, 261.2),
            (484, 258.1),
            (502, 252.1),
            (512, 247.55),
        ]
    if wid == "228941795":
        q[8] = (523.17, 116.57)
    if wid == "550986836":
        q.insert(1, (-114.23, -635.94))
    if wid == "1412363726":
        q[-1] = (170.6, -650.02)
    if wid == "228941802":
        q = [q[0], (430.2, -133), (436.3, -72.1), (440.2, -27.4), (444.2, 13.4), q[-1]]
    if wid == "550986780":
        q[6] = (388.57, -164.68)
    if wid == "550986795":
        q[3:5] = [(-193.12, -348.23), (-188.64, -377.91)]
    if wid == "550986810" or wid == "550986803":
        for j, (x, z) in enumerate(q):
            if abs(x + 190.45) < 0.2 and abs(z + 377.91) < 0.2:
                q[j] = (-188.64, -377.91)
            if abs(x + 194.52) < 0.2 and abs(z + 348.23) < 0.2:
                q[j] = (-193.12, -348.23)
    if wid == "550986815":
        q[5:] = [
            (406.13, 345.4),
            (435.62, 349.9),
            (461.23, 351.0),
            (493.66, 346.8),
            (518.4, 339.4),
            (541, 331.3),
            q[-1],
        ]
    if wid == "550986841":
        q[5:8] = [(4.86, -613.2), (0.44, -619.5), (-35.3, -649.1)]
    if wid == "550986846":
        q = [q[0], (407.4, -372.5), (410.76, -361.2), (409.35, -357.36), q[-1]]
    if wid == "550986849":
        q[3:5] = [(352.65, -652.55), (385.3, -656.24), (411.1, -659.61)]
    if wid == "551178483":
        q[5] = (-57.56, 7.63)
    if wid == "1376011991":
        q[1] = (-189.56, -496.18)
        q.insert(1, (-106.3, -496.27))
    return q


def streets_v3():
    # Polygonal pavement intersections prevent seams and curb stripes through junctions.
    extra_palette.update(
        safetyline="edbd45",
        fhrim="efe6c9",
        fhdeck="999993",
        bridgepane="91b6ac",
        streettop="6c6b65",
        rail5="c0c4c3",
        joint="44433e",
        hedge5="4f6532",
        hedge6="5f7537",
    )
    region = camp.buffer(12)
    roadbed = []
    paths = []
    extra = []
    spans = []
    major = []
    outboard7 = []

    def put(line, w, nm="", ped=False, extra_path=False):
        if line.length < 0.5:
            return
        coords = clean(line.coords)
        data["roads"].append([coords, w, nm])
        # A doorway landing ends square against the wall. Avoid the default round cap
        # protruding beyond a threshold into a building. Edge trim remains on actual walls.
        squared = nm in (
            "第三食堂台阶引道（推定）",
            "图书馆后侧东段",
            "图书馆后侧西段",
            "图书馆后门步道",
            "体育馆南侧步道",
        ) or (not nm and ped and 169 < coords[-1][0] < 172 and -652 < coords[-1][1] < -645)
        geom = line.buffer(w / 2, quad_segs=4, cap_style=2 if squared else 1)
        roads.append(geom.buffer(1.12, quad_segs=2))
        (paths if ped else roadbed).append(geom)
        if extra_path:
            extra.append([nm, coords, w])
        if not ped and w >= 7.3:
            major.append((line, w, nm))

    for wid, (pts, tag) in ways.items():
        kind = tag.get("highway")
        if wid == "550986846":
            pts = [pts[0], pts[-1]]
        if kind:
            pts = roads7_align(wid, pts)
        if kind and any(math.dist(p, (515.55, 367.41)) < 0.07 for p in pts):

            def reroute13(p):
                for old, new in [
                    ((515.55, 367.41), (515.55, 373.41)),
                    ((501.7, 369.2), (501.7, 375)),
                    ((477.13, 365.19), (477.13, 378)),
                ]:
                    if math.dist(old, p) < 0.08:
                        return new
                return p

            pts = list(map(reroute13, pts))
        if wid == "550986813":
            assert math.dist(pts[-1], (445.94, 214.41)) < 0.25
            pts = pts[:-4] + [(461.23, 351.0)]
        if not kind or wid in ["1412377407", "1537192234", "1537192235", "1537192236"]:
            continue
        nm = tag.get("name", "")
        for line in sh.get_parts(LineString(pts).intersection(sh.box(-970, -1340, 1360, 750))):
            if line.length < 1:
                continue
            rd = list(line.coords)
            if nm in ("通贤桥", "飞虹桥"):
                p, q = rd[0], rd[-1]
                b = 13.85 if nm == "通贤桥" else 16.25
                a = atan2(q[1] - p[1], q[0] - p[0])
                L = line.length
                data.setdefault("bridges", []).append([p, q, b])
                data["roads"].append([clean(rd), 8.8, nm])
                roads.append(line.buffer(6))
                spans.append(line.buffer(4.4, cap_style=2))
                B = local(*p, a, b)
                tx = nm == "通贤桥"
                half = 6.22 if tx else 5.25
                lane = 4.06 if tx else 3.71
                data["roads"][-1][1] = half * 2
                B("stonebase", L / 2, 0, -0.92, L, half * 2, 0.83)
                B("streettop" if tx else "fhdeck", L / 2, 0, -0.09, L, lane * 2, 0.1)
                for u0 in (0.18, L - 0.18):
                    B("joint", u0, 0, 0.01, 0.096, lane * 2, 0.014)
                    for dx0 in (-0.065, 0.065):
                        B("steel", u0 + dx0, 0, 0.01, 0.02, lane * 2, 0.02)
                if not tx:
                    B("joint", L / 2, 0, 0.012, L, 0.026, 0.007)
                    for j in range(1, 10):
                        B("tread", j * L / 10, 0, 0.012, 0.025, lane * 2, 0.012)
                    X, Z = uv(*p, a, -2, 5.25)
                    y0 = H(X, Z)
                    disk("frame", X, Z, y0, 0.11, 7.34, 10)
                    B("frame", -2, 4.33, 7.14, 0.13, 1.93, 0.13)
                    B("lead", -2, 3.19, 7.07, 0.31, 0.87, 0.17)
                    B("glow", -2, 3.19, 7.02, 0.29, 0.7, 0.054)
                    B("xsky", -2, 4.29, 3.61, 0.095, 1.69, 1.16)
                    for vj in (3.91, 4.67):
                        for yj in (3.93, 4.45):

                            def dot5(m, r, du):
                                for k5 in range(24):

                                    def pixel(j):
                                        t = j * pi / 12
                                        return pt(
                                            uv(*p, a, -2 - du, vj + r * cos(t)), b + yj + r * sin(t)
                                        )

                                    tri(
                                        m,
                                        pt(uv(*p, a, -2 - du, vj), b + yj),
                                        pixel(k5),
                                        pixel(k5 + 1),
                                    )

                            dot5("red", 0.213, 0.059)
                            dot5("ivory", 0.155, 0.064)
                            for j in range(4):
                                B(
                                    "lead",
                                    -2.074,
                                    vj + (j - 1.5) * 0.046,
                                    yj - 0.058,
                                    0.009,
                                    0.025,
                                    0.111 if j % 2 else 0.072,
                                )
                for sg in (-1, 1):
                    if tx:
                        B("safetyline", L / 2, sg * 0.145, 0.014, L, 0.115, 0.01)
                    if tx:
                        B("chalk", L / 2, sg * (lane - 0.31), 0.014, L, 0.132, 0.012)
                    B("stone", L / 2, sg * (lane + half) * 0.5, -0.09, L, half - lane, 0.31)
                    B("edging", L / 2, sg * (lane + 0.08), 0.21, L, 0.16, 0.018)
                    for j in range(int(L / 0.83)):
                        B(
                            "tread",
                            j * 0.83,
                            sg * (lane + half) * 0.5,
                            0.22,
                            0.015,
                            half - lane,
                            0.005,
                        )
                    B("stone", L / 2, sg * half, -0.45, L, 0.13, 0.46)
                    v0 = sg * (half - 0.14)
                    for hh, t in [(0.29, 0.056), (0.99, 0.058), (1.34, 0.093)]:
                        B("rail5" if tx else "fhrim", L / 2, v0, hh, L, t, t)
                    n = round(L / 1.65)
                    for j in range(n):
                        a0 = j * L / n
                        B("rail5" if tx else "fhrim", a0, v0, 0.165, 0.087, 0.098, 1.21)
                        if tx and 1 <= j < n - 1:
                            B("bridgepane", a0 + 0.5 * L / n, v0, 0.33, L / n - 0.12, 0.032, 0.65)
                        else:
                            for k0 in range(1, 10):
                                B(
                                    "rail5" if tx else "fhrim",
                                    a0 + k0 * L / n / 10,
                                    v0,
                                    0.27,
                                    0.034 if tx else 0.103,
                                    0.074,
                                    1.05,
                                )
                    B("rail5" if tx else "fhrim", L, v0, 0.165, 0.09, 0.09, 1.21)
                    for j in range(6):
                        B("slate", L / 2, sg * (0.48 + j * 0.87), -1.22, L, 0.24, 0.33)
                for u0 in (2.3, L - 2.3):
                    B("stonebase", u0, 0, -6.42, 1.2, half * 2 + 0.12, 5.51)
                    B("stone", u0, 0, -1.51, 1.56, half * 2 + 0.22, 0.49)
                # Central support in planted divider only.
                mid = LineString([p, q]).intersection(LineString([(-250, -221.1), (350, -273.25)]))
                if not mid.is_empty:
                    u0 = mid.distance(sh.Point(p))
                    for v0 in (-2.86, 2.86):
                        B("stonebase", u0, v0, -6.72, 1.06, 1.24, 5.29)
                    B("stonebase", u0, 0, -1.64, 1.47, 9.45, 0.49)
                continue
            if nm == "鼎新大道":
                data["roads"].append(
                    [clean([axispt(0, 248), axispt(0, 161), axispt(0, 64)]), 18, nm]
                )
                continue
            w = {
                "trunk": 10,
                "primary": 9,
                "secondary": 10,
                "service": 4.3,
                "footway": 2.25,
                "steps": 2.8,
                "tertiary": 8,
            }.get(kind, 6.6)
            if nm in (
                "彩虹大道一段",
                "彩虹大道二段",
                "通贤路",
                "五环大道",
                "同德路",
                "书院路",
                "聚贤路",
                "灯塔路",
            ):
                w = 8.2
            if wid in (
                "550986813",
                "550986815",
                "550986816",
                "551176745",
                "551176744",
                "551176746",
            ):
                w = 5.1
            if wid in ("550986817", "550986819"):
                w = 4.9
            if nm in ("彩虹大道二段", "五环大道", "通贤路") and line.centroid.y > -240:
                w = 10.4
            if wid in ("458676371", "479044903"):
                w = 8.1
            # Service lane between parallel wings of the office block is <= 5 metres clear.
            if wid == "550986849":
                w = 4.18
            if not region.intersects(line) and nm != "西华路四段":
                data["roads"].append([clean(rd), w, nm])
                roads.append(line.buffer(w / 2 + 1))
                if w < 4:
                    strip("stone", rd, w, 0.18, 1.6)
                else:
                    outboard7.append(line.buffer(w / 2, quad_segs=4, cap_style=2))
                if w > 6:
                    for u in np.arange(2, line.length - 3, 7):
                        strip(
                            "stripe",
                            [line.interpolate(u).coords[0], line.interpolate(u + 2.4).coords[0]],
                            0.105,
                            0.226,
                        )
                continue
            put(line, w, nm, kind in ("footway", "steps") and wid not in ("550986817", "550986819"))

    # Connections traced against the 2025 imagery. Labels describe the location.
    def link(n, w, *points):
        put(LineString(points), w, n, w < 4, True)

    def on(wid, x, z):
        ls = LineString(oid(wid))
        return ls.interpolate(ls.project(sh.Point(x, z))).coords[0]

    link(
        "实训中心西侧",
        5.2,
        on(228941805, 99, 37),
        (86, 59),
        (67, 105),
        (44, 164),
        (28, 213),
        (40, 228),
        (125, 259),
        (147, 258),
        (156, 245),
        (191, 155),
        (196, 130),
        on(228941805, 208, 79),
    )
    link("实训中心南侧", 4.5, (28, 213), on(479050338, 19, 242))
    link("实训中心东侧", 4.5, (147, 258), on(479050338, 141, 277))
    link("实训中心入口", 3.8, (67, 105), (83, 77), (110, 88), (151, 104), (196, 130))
    link("实训中心前广场", 3.5, on(228941805, 160, 61), (145, 101), (141, 113))
    link(
        "公寓西侧支路",
        4.4,
        (196, 130),
        (208, 102),
        (240, 112),
        (264, 126),
        (282, 156),
        (268, 210),
        (262, 246),
    )
    link("公寓南侧出口", 4.6, (147, 258), (196, 272), (229, 288), on(479050338, 223, 300))
    link("公寓组团间步道", 2.5, (156, 245), (195, 251), (217, 241), (242, 247), (262, 246))
    link(
        "西山运动场南侧",
        3.1,
        (-177, 58),
        (-236, 54),
        (-267, 43),
        (-291, 15),
        (-293, -101),
        (-279, -134),
        on(550986785, -266, -153),
    )
    # East path already carried by the sports loop.
    link("西山看台南侧", 3.2, (-57.56, 7.63), (-56.45, 13.1), (-54.68, 15.34))
    link(
        "西山看台南侧", 3.2, (-54.68, 15.34), (-49, 16), (-12, 17), (26, 23), on(550986788, 42, 31)
    )
    link("体育馆西门步道", 3.6, on(228941795, 359, 140), (390, 136), (398, 135))
    link("体育馆东门步道", 3.6, on(228941795, 525, 136), (505, 132), (498, 132))
    link("体育馆北侧步道", 3.35, on(228941795, 446, 49), (446, 80))
    link("体育馆南侧步道", 4.1, (446, 214), (445, 183))
    link(
        "博物馆前步道",
        3.3,
        on(550986780, 340, -145),
        (327, -162),
        (301, -177),
        (276, -164),
        (256.9, -141.2),
        (249.2, -132.5),
        on(228941800, 238, -121),
    )
    link(
        "校史馆北侧",
        3.6,
        on(550986781, 320, -214),
        (300, -210),
        (276, -204),
        (273, -185),
        (276, -164),
    )
    link(
        "西河体育场西侧",
        3.8,
        on(550986844, 354, -861),
        (382, -860),
        (400, -844),
        (398, -813),
        (377, -797),
    )
    link(
        "西河体育场南侧",
        3.2,
        on(550986827, 459, -736),
        (488, -727),
        (527, -729),
        (565, -760),
        on(550986829, 595, -786),
    )
    link("西河运动场看台", 2.4, (398, -813), (417, -814), (433, -813))
    link("西河宿舍南端", 2.4, on(551178517, 0, -645), (21, -624), (28.3, -620.25))
    link("西河宿舍南端", 2.4, (28.3, -620.25), (36, -620.6), (46, -623), (91, -639))
    link("图书馆东侧连接线", 2.8, on(550986845, 306, -537), (305, -534), on(550986791, 294, -517))

    # Narrow walk on the east edge of the courts used to overlap the loop.
    # Re-use the loop itself and run a separate inset walk at its stadium end.

    # R030 already follows the full frontage. Trace only the inside footway, not a second carriageway.
    towerwalk = LineString(next(p for p, w, n in data["roads"] if n == "灯塔路"))

    def meet9(x, z):
        return towerwalk.interpolate(towerwalk.project(sh.Point(x, z))).coords[0]

    link(
        "第三食堂西前场（推定）",
        1.54,
        meal_T(-48, 36.41),
        meal_T(0, 36.41),
        meal_T(42, 36.41),
        meal_T(50, 36.41),
        (-445.3, 43.3),
        (-445.64, 48.12),
        (-444.8, 52.4),
        (-442.5, 56.57),
        (-439.14, 58.36),
        (-435.7, 59.4),
        (-399.2, 62.96),
        (-379.55, 64.4),
    )
    for u in (-24, 0, 24):
        end = meet9(*meal_T(u, 41))
        link("第三食堂台阶引道（推定）", 10.55, meal_T(u, 35.4), end)
    link(
        "第三食堂北侧通道（推定）",
        5.4,
        meet9(*meal_T(-48.0, 41)),
        meal_T(-48, 36.41),
        meal_T(-48, 2),
        meal_T(-48, -25.6),
    )
    link(
        "24学生公寓生态园 · 通往运动场（走向推估）",
        2.1,
        meet9(-379.55, 64.4),
        (-379.55, 64.4),
        (-379.0, 58.0),
        (-375.65, 50.35),
        (-365.3, 44.0),
        (-357.5, 43.2),
        (-335.0, 43.8),
        (-328.0, 43.0),
        (-324.5, 40.8),
        (-319.5, 43.65),
        (-312.4, 50.5),
        (-300.3, 59.4),
        (-285.25, 60.5),
        (-282.95, 57.45),
        (-275.85, 50.35),
        (-267.0, 43.0),
    )
    # The narrow paths around the lawn form small circuits and one circular landing.
    # Store separate strips inside R234, so distance along the principal line remains meaningful.
    loops9 = [
        [(-375.65, 50.35), (-352.5, 51.4), (-335.1, 52.3), (-319.7, 55.65), (-312.4, 50.5)],
        [(-335.0, 43.8), (-330.4, 48.9), (-319.7, 55.65)],
        [
            (-282.95, 57.45),
            (-291.66, 52.3),
            (-304.8, 46.3),
            (-313.78, 34.4),
            (-320.8, 15.5),
            (-328.35, 6.8),
            (-340.0, -2.2),
            (-348.6, -2.8),
            (-351.2, 0.6),
            (-341.0, 8.3),
            (-333.8, 16.8),
            (-328.2, 28.5),
            (-324.5, 40.8),
        ],
        [(-324.5, 40.8), (-338.55, 31.3), (-347.92, 23.7), (-352.5, 22.3)],
        [(-285.25, 60.5), meet9(-289.0, 77.0)],
    ]
    park9 = sh.union_all(
        [LineString(q).buffer(0.91, quad_segs=4) for q in loops9]
        + [sh.Point(-352.5, 22.3).buffer(4.05)]
    )
    paths.append(park9)
    roads.append(park9.buffer(0.67))
    data["garden234"] = loops9

    # Existing north sidewalk remains connected to the gym; the escalator runs from R047.
    link("李园前场步道", 4.7, on(228941795, 509, 180), (518.3, 188.3), lyNW12(8.25, -9.62))
    lip = (513.70635635, 233.30133788)
    link("李园扶梯前步道", 1.85, lip, meal_F(27.2, -7.26), meal_F(25.3, -7.26), meal_F(22.9, -7.26))
    data["liStairs"] = [
        clean([meal_F(u, v) for u in (22.9, 21.08, 12, 10.4)]) for v in (-7.26, -5.04)
    ]
    data["liLanding13"] = clean([meal_F(10.4, v) for v in (-5.04, -3, -1.4)])
    link("李园临街步道", 3.25, (492, 206), (504, 199), (518.3, 188.3), (532.4, 171.9), (540, 160))

    # The parking apron reaches Tongxian Road under the east link. The west end remains a pedestrian court.
    def t12p(u, v):
        return uv(321.55, 17.18, 2.457, u, v)

    pocket6 = Polygon(
        [t12p(x, z) for x, z in [(13, -11.6), (46.2, -11.6), (46.2, 11.5), (13, 11.5)]]
    )
    street12 = Polygon(
        [
            t12p(x, z)
            for x, z in [
                (-18, -3.83),
                (-13, -3.83),
                (-11.6, -9.33),
                (17, -9.33),
                (19.5, -3.97),
                (19.5, 3.97),
                (17, 9.33),
                (-11.6, 9.33),
                (-13, 3.83),
                (-18, 3.83),
            ]
        ]
    )
    paths.append(pocket6)
    roads.extend([pocket6, street12])
    roadbed.append(street12)
    for sg in [-1, 1]:
        for j in range(10):
            x12 = -8.05 + j * 2.75
            strip("chalk", [t12p(x12, v * sg) for v in [4.04, 9.10]], 0.081, 0.131, 0.28)
        strip("chalk", [t12p(t, sg * 9.10) for t in [-8.05, 16.70]], 0.078, 0.131, 0.35)
    for j in [0, 1, 2, 3, 4]:
        strip("tjbStripe12", [t12p(-14.42 + 0.31 * j, v) for v in [-3.5, 3.5]], 0.223, 0.13, 0.37)
    extra_palette.update(tjbStripe12="b1a574")
    # Parking pocket on the east side of the inner road.
    lane6 = LineString([(314.06, -27), (244.58, 26.07)])

    def lay6(t, off):
        P = lane6.interpolate(t)
        return uv(P.x, P.y, atan2(53.07, -69.48), 0, off)

    pocket7 = Polygon([lay6(t, k) for t, k in [(11, -2), (41, -2), (41, -7.74), (11, -7.74)]])
    roadbed.append(pocket7)
    roads.append(pocket7)
    for t in np.arange(11.5, 41, 2.63):
        strip("chalk", [lay6(t, k) for k in [-2.96, -7.49]], 0.088, 0.14, 0.51)
    strip("chalk", [lay6(t, -7.49) for t in [11.5, 40.43]], 0.09, 0.14, 0.51)

    link(
        "公寓纵向通道 · 11与12公寓之间",
        6.4,
        on(228941795, 451.5, 214),
        (452.8, 234.6),
        (455.26, 254),
        (456.3, 261.3),
    )
    link(
        "公寓纵向通道 · 14与15公寓之间（推估）",
        5.15,
        (456.3, 261.3),
        (456.8, 285),
        (457.58, 301),
        (459.13, 313.1),
    )
    link(
        "公寓纵向通道 · 17与18公寓之间（推估）",
        4.85,
        (459.13, 313.1),
        (459.5, 325.58),
        (460.37, 338.62),
        (461.23, 351),
    )
    # Campus roadway surfaces share one mesh, clipped exactly to the relief grid.
    if "_library_drives" in globals():
        _library_drives(put)
    surface = sh.union_all(roadbed, grid_size=0.01).simplify(0.045)
    trail = sh.union_all(paths, grid_size=0.01).simplify(0.045)
    blocked_area = sh.union_all(
        [
            pg.buffer(0.04)
            for key, (pg, tag) in buildings.items()
            if key
            not in (
                "551178488",
                "1412385697",
                "1350180903",
                "1350180904",
                "1350180905",
                "1412385696",
            )
        ]
        + lakes
    )
    # Trim collision footprints out of both the rendered pavement and the route list.
    cleaned = []
    for seq, w, nm in data["roads"]:
        trailway = LineString(seq)
        if nm not in ("鼎新大道", "通贤桥", "飞虹桥") and region.intersects(trailway):
            trailway = trailway.difference(blocked_area)
        for g in sh.get_parts(trailway):
            if g.length < 0.15:
                continue
            row = [clean(g.coords), w, nm]
            cleaned.append(row)
    data["roads"] = cleaned
    surface = surface.difference(blocked_area)
    verge = surface.buffer(1.37, quad_segs=2).difference(surface).difference(blocked_area)
    trail = trail.difference(surface).difference(blocked_area)

    def skin(key, g, lift):
        # Clip each surface against a 4 m grid. Use both triangles on steep cells.
        polys = sh.get_parts(g)
        polys = polys[sh.area(polys) > 0.01]
        cells = []
        for poly in polys:
            a, b, c, d = poly.bounds
            x0, z0 = np.meshgrid(
                np.arange(4 * math.floor(a / 4), c, 4), np.arange(4 * math.floor(b / 4), d, 4)
            )
            x0 = x0.ravel()
            z0 = z0.ravel()
            boxes = sh.box(x0, z0, x0 + 4, z0 + 4)
            sh.prepare(poly)
            hit = sh.intersects(poly, boxes)
            if not hit.any():
                continue

            # Terrain diagonal is NW-SE, split each nonplanar road cell identically.
            i0 = ((x0[hit] + 1000) / 4).astype(int)
            j0 = ((z0[hit] + 1400) / 4).astype(int)
            bend = np.abs(h[j0, i0] + h[j0 + 1, i0 + 1] - h[j0 + 1, i0] - h[j0, i0 + 1]) > 0.003
            if (~bend).any():
                cells.append(sh.get_parts(sh.intersection(boxes[hit][~bend], poly)))
            if bend.any():
                A = np.stack((x0[hit][bend], z0[hit][bend]), axis=1)
                for off in [[[0, 0], [0, 4], [4, 4]], [[0, 0], [4, 4], [4, 0]]]:
                    q = sh.polygons(A[:, None, :] + np.asarray(off))
                    cells.append(sh.get_parts(sh.intersection(q, poly)))

        if not cells:
            return
        arr = np.concatenate(cells)
        arr = arr[sh.area(arr) > 0.0001]
        tri = sh.get_parts(sh.constrained_delaunay_triangles(arr))
        xyz = sh.get_coordinates(tri).reshape(-1, 4, 2)[:, :3].reshape(-1, 2)
        X, Z = xyz.T
        u = (X + 1000) / 4
        v = (Z + 1400) / 4
        i = u.astype(int)
        j = v.astype(int)
        u = u - i
        v = v - j
        y = (
            h[j, i] * (1 - u - v)
            + h[j, i + 1] * u
            + h[j + 1, i] * v
            + np.minimum(u, v) * (h[j + 1, i + 1] + h[j, i] - h[j, i + 1] - h[j + 1, i])
        )
        arrays[key] = np.column_stack((X, y + lift, Z)).astype("f")

    extra_palette.update(street="666766", sidewalk="b7b3aa", footpath="b7b2a7", edging="d1cbc0")
    cuts = sh.union_all(
        [
            span.buffer(1.95, quad_segs=2).intersection(
                LineString([tuple(a), tuple(b)]).buffer(7, cap_style=2)
            )
            for span, (a, b, deck) in zip(spans, data["bridges"])
        ]
    )
    through = sh.union_all([LineString(oid(k)).buffer(7.4) for k in (458676371, 479044903)])
    cuts = cuts.difference(through)
    surface = surface.difference(cuts)
    verge = verge.difference(cuts)
    skin("street", surface, 0.115)
    outside7 = (
        sh.union_all(outboard7, grid_size=0.01)
        .difference(surface)
        .difference(verge)
        .difference(blocked_area)
    )
    skin("road", outside7, 0.147)
    # Vertical returns on the outside of raised walks.
    for poly in sh.get_parts(surface.buffer(1.37, quad_segs=2)):
        if poly.geom_type != "Polygon":
            continue
        for ring0 in [poly.exterior, *poly.interiors]:
            seq = list(sh.segmentize(ring0, 3.0).coords)
            for a, b in zip(seq, seq[1:]):
                if math.dist(a, b) < 0.025:
                    continue
                y0 = H(*a)
                y1 = H(*b)
                face(
                    "edging",
                    pt(a, y0 - 0.24),
                    pt(b, y1 - 0.24),
                    pt(b, y1 + 0.169),
                    pt(a, y0 + 0.169),
                )
    # Link the two S09 storefront steps to the sidewalk. Cut at existing walk edge.
    apron8 = sh.union_all(
        [
            Polygon([(445.95, 236.6), (452.8, 236.6), (454, 251.75), (445.5, 251.75)]),
            Polygon([(453, 236.7), (460.9, 236.7), (462.15, 249.8), (453.6, 249.8)]),
            Polygon(
                [
                    (460, 256.85),
                    (482.6, 253.1),
                    (500.3, 247.3),
                    (513, 240.6),
                    (514.2, 247.6),
                    (502, 252.5),
                    (484, 258.7),
                    (464, 261.2),
                    (460, 261.25),
                ]
            ),
        ]
    )
    verge = sh.union_all([verge, apron8.difference(surface).difference(blocked_area)])
    # Slope-safe paved aprons from the two shop clusters to their actual approach.
    apron9 = sh.union_all(
        [
            Polygon([(430, 234.6), (431.5, 219), (447.3, 220), (447, 237.1)]),
            Polygon([(460, 237), (457, 219), (474, 216), (476, 234)]),
            Polygon([(496, 220), (505, 217), (516, 237), (509, 241), (498, 223)]),
            Polygon(
                [
                    (502.6, 315.8),
                    (499, 305),
                    (512.8, 301.13),
                    (540.3, 285.5),
                    (546, 297),
                    (518, 311),
                ]
            ),
        ]
    )
    verge = sh.union_all([verge, apron9.buffer(0).difference(surface).difference(blocked_area)])
    # S04 is paved up to the storefront. Keep the two existing street trees in open pits.
    aprons10 = sh.union_all(
        [
            Polygon(
                [
                    (528.6, 182.3),
                    (537.84, 157.14),
                    (549.7, 153.38),
                    (552.2, 156.7),
                    (550.22, 159.71),
                    (544.06, 167.62),
                    (542.26, 175.29),
                    (540.72, 180.9),
                    (534.66, 187.06),
                ]
            ),
            Polygon(
                [
                    (509.42, 213.59),
                    (516.34, 223.04),
                    (511.26, 226.89),
                    (503.52, 216.42),
                    (506.85, 212.34),
                ]
            ),
        ]
    ).difference(
        sh.union_all([sh.Point(x, z).buffer(0.63, quad_segs=2) for x, z in [(538.38, 176.67)]])
    )
    # Wide pedestrian forecourt and two long rows of pavers in the approach to the dining hall.
    front11 = Polygon([(544, 229), (561, 276), (550, 283.2), (514, 234.6), (519.1, 228.9)])
    guards11 = [
        (522.01, 234.81),
        (527.22, 242.03),
        (532.53, 249.17),
        (543.23, 263.39),
        (548.58, 270.51),
    ]
    front11 = front11.difference(
        sh.union_all([sh.Point(*xy).buffer(0.69, quad_segs=2) for xy in guards11])
    )
    # Pave the triangular gaps between the stair apron, the through path and its kerb.
    landing11 = Polygon(
        [
            (496.85, 202.7),
            (503.4, 196.5),
            (517.25, 185.8),
            (529.5, 171.3),
            (538.2, 162.85),
            (540.4, 165.42),
            (522.7, 202.4),
            (512.05, 214.68),
            (506.6, 214.04),
        ]
    )
    aprons10 = sh.union_all([aprons10, front11, landing11])
    verge = sh.union_all([verge, aprons10.difference(surface).difference(blocked_area)])
    skin("sidewalk", verge.difference(trail), 0.172)
    skin("footpath", trail, 0.153)
    # Close the 19 mm slab reveal on the storefront side of the path.
    for line10 in sh.get_parts(trail.boundary.intersection(aprons10)):
        if line10.geom_type != "LineString" or line10.length < 0.001:
            continue
        vs10 = list(sh.segmentize(line10, 0.48).coords)
        for aa, bb in zip(vs10, vs10[1:]):
            ha = H(*aa)
            hb = H(*bb)
            face(
                "edging",
                pt(aa, ha + 0.134),
                pt(bb, hb + 0.134),
                pt(bb, hb + 0.172),
                pt(aa, ha + 0.172),
            )

    # Keep curb faces out of junctions.
    for p in sh.get_parts(surface):
        if p.geom_type != "Polygon":
            continue
        for r in [p.exterior, *p.interiors]:
            seq = list(sh.segmentize(r, 2.45).coords)
            for a, b in zip(seq, seq[1:]):
                if math.dist(a, b) < 0.035:
                    continue
                y0 = H(*a)
                y1 = H(*b)
                face(
                    "edging", pt(a, y0 + 0.09), pt(b, y1 + 0.09), pt(b, y1 + 0.17), pt(a, y0 + 0.17)
                )

    def zebra(wid, x, z, width=8):
        ls = LineString(oid(wid))
        d = ls.project(sh.Point(x, z))
        p = ls.interpolate(d)
        q = ls.interpolate(d + 1)
        a = atan2(q.y - p.y, q.x - p.x)
        for off in np.arange(-width / 2 + 0.45, width / 2 - 0.25, 0.78):
            strip("chalk", [uv(p.x, p.y, a, u, off) for u in (-1.58, 1.58)], 0.36, 0.149, 0.7)

    for args in [
        (228941800, 295, -51),
        (228941800, 178, -197),
        (228941805, 310, 120),
        (228941805, 96, 37),
        (228941795, 366, 103),
        (228941795, 464, 211),
        (228941795, 427, 51),
        (228941795, 522, 151),
        (550986845, 274, -563, 6),
        (550986791, 219, -416),
        (551178915, 79, -473),
        (550986780, 319, -117),
        (550986779, 492, 48, 6),
    ]:
        zebra(*args)
    for wid in (458676371, 479044903):
        ls = LineString(oid(wid))
        for d in np.arange(1, ls.length - 4, 8):
            p = ls.interpolate(d)
            q = ls.interpolate(d + 3)
            if -940 < p.x < 1250:
                strip("stripe", [p.coords[0], q.coords[0]], 0.14, 0.16, 0.75)

    # Both carriageways carry two lanes with an independent planting strip.
    def cross(x):
        return (
            float(np.interp(x, [-434.1, 359.6, 427.3], [-216.1, -279.7, -285.4])),
            float(np.interp(x, [-448.8, -259.3, 429], [-194.5, -210.3, -274.9])),
        )

    for wid in (228941800, 550986791):
        main = LineString(oid(wid))
        north = wid in (550986791, 551178915)
        for dd in np.arange(0, min(112, main.length - 3), 6):
            pt0, pt1 = [main.interpolate(d if north else main.length - d) for d in (dd, dd + 3.1)]
            dx0, dz0 = (pt1.x - pt0.x) / 3.1, (pt1.y - pt0.y) / 3.1
            for sg in (-1, 1):
                strip(
                    "safetyline",
                    [(pt.x + sg * 0.129 * dz0, pt.y - sg * 0.129 * dx0) for pt in (pt0, pt1)],
                    0.108,
                    0.151,
                    0.47,
                )
    for x0, z0 in [(-29, -199), (140, -213)]:
        main = LineString(oid(550986789))
        dd = main.project(sh.Point(x0, z0))
        pp = main.interpolate(dd)
        pp1 = main.interpolate(dd + 1)
        yaw0 = atan2(pp1.y - pp.y, pp1.x - pp.x)
        for hh in range(-8, 9):
            pos0 = uv(pp.x, pp.y, yaw0, 0, hh * 0.365)
            box(
                "safetyline" if hh % 2 else "rubber",
                *pos0,
                H(*pos0) + 0.112,
                0.31,
                0.36,
                0.078,
                yaw0,
            )
    for a0 in range(-415, 395, 2):
        n0, s0 = cross(a0)
        gap = s0 - n0
        z = (n0 + s0) * 0.5
        b = H(a0, z)
        B = local(a0, z, -0.087, b)
        if -205 < a0 < 301:
            for sign, car in [(-1, n0), (1, s0)]:
                u = car + sign * 6.88
                sy = H(a0, car)
                box("stonebase", a0, u, sy - 0.38, 2.08, 0.27, 1.51, -0.087)
                box("stone", a0, u, sy + 1.13, 2.1, 0.34, 0.12, -0.087)
        if gap < 11.6:
            continue
        B("hills", 0, 0, -0.06, 2.05, gap - 10.69, 0.26)
        for j in (-1, 0, 1):
            w = gap - 11.12
            B(
                "hedge5" if (a0 + j) % 5 else "hedge6",
                j * 0.68,
                0,
                0.15,
                0.74,
                min(2.6, w),
                0.63 + 0.075 * sin(a0 + j),
            )
        if (a0 + 415) % 32 == 0 and min(abs(a0 + 52), abs(a0 - 158)) > 11:
            disk("ash", a0, z, b, 0.117, 9.15, 10)
            disk("slate", a0, z, b, 0.196, 0.78, 12)
            for sg in (-1, 1):
                B("ash", 0, sg * 1.14, 9.04, 0.112, 2.41, 0.147)
                B("stonebase", 0, sg * 2.55, 8.99, 0.31, 1.23, 0.22)
                B("glow", 0, sg * 2.55, 8.925, 0.265, 1.12, 0.071)
        if -390 < a0 < 368:
            for sg, cz in [(-1, n0), (1, s0)]:
                for off in (-3.81, 3.81):
                    box(
                        "stripe",
                        a0,
                        cz + off,
                        H(a0, cz + off) + 0.15,
                        2.036,
                        0.102,
                        0.013,
                        -0.08 if sg == -1 else -0.0935,
                    )
    clear = (
        sh.union_all([surface, trail, *spans])
        .buffer(0.23, quad_segs=2)
        .union(sh.union_all(spans).buffer(4.2))
    )
    sh.prepare(clear)
    for wid in (550986780, 550986791, 551178915, 550986845):
        line = LineString(oid(wid))
        for d in np.arange(15, line.length - 6, 31):
            p = line.interpolate(d)
            q = line.interpolate(d + 1)
            a = atan2(q.y - p.y, q.x - p.x)
            x, z = uv(p.x, p.y, a, 0, 5.31)
            if clear.contains(sh.Point(x, z)) or blocked_area.contains(sh.Point(x, z)):
                continue
            b = H(x, z)
            disk("ash", x, z, b, 0.092, 5.35, 8)
            disk("jamb", x, z, b, 0.17, 0.54, 8)
            B = local(x, z, a, b)
            B("ash", 0, -0.37, 5.28, 0.09, 0.85, 0.08)
            B("glow", 0, -0.86, 5.19, 0.29, 0.58, 0.11)
            data["lamps"].append([x, b + 5.2, z])

    # Markings aligned to the new east entry and the five-ring boulevard.
    # Paint sits on the wearing course, not on the sidewalk.
    area6 = Polygon(rect(524.1, 116.51, 9.45, 9.2, -0.1))
    for side in (-1, 1):
        for e in np.arange(-9.9, 10, 1.91):
            seg = LineString(
                [uv(524.1, 116.51, -0.1, i, i * side + e) for i in (-12, 12)]
            ).intersection(area6)
            if seg.length > 0.4:
                strip("safetyline", list(seg.coords), 0.094, 0.142, 0.48)
    strip("safetyline", list(area6.exterior.coords), 0.118, 0.142, 0.5)

    def marble(x, z, r):
        b = H(x, z) + 0.167
        disk("stonebase", x, z, b, r * 0.73, r * 0.42, 12)
        for j in range(9):
            q = r * (j - 3.6) / 5
            disk("curb", x, z, b + 0.88 * r + q, sqrt(max(0.001, r * r - q * q)), r * 0.207, 14)

    for x, z, a in [
        (381.9, 137.05, 1.524),
        (513.3, 133.70, 1.524),
        (445.2, 67.9, -0.047),
        (445.42, 195.7, -0.047),
    ]:
        for j in [-3, -2, 2, 3] if abs(a) < 0.1 else [-3, -2, -1, 1, 2, 3]:
            marble(*uv(x, z, a, j * 1.58, 0), 0.26)
    for j in [-3, -2, -1, 1, 2, 3]:
        marble(*uv(533.45, 115.61, pi / 2 - 0.1, j * 1.51, 0), 0.235)
    # Ornamental lamps seen along 彩虹大道 and the gym loop.
    for wid in (228941795, 228941805, 228941800):
        ls = LineString(oid(wid))
        for t in np.arange(15, ls.length - 6, 31):
            p = ls.interpolate(t)
            q = ls.interpolate(t + 1)
            a = atan2(q.y - p.y, q.x - p.x)
            x, z = uv(p.x, p.y, a, 0, -7.45)
            if clear.contains(sh.Point(x, z)) or blocked_area.distance(sh.Point(x, z)) < 2.1:
                continue
            b = H(x, z)
            disk("slate", x, z, b, 0.188, 0.57, 12)
            disk("jamb", x, z, b + 0.52, 0.108, 5.12, 10)
            disk("ash", x, z, b + 5.64, 0.071, 1.13, 8)
            for j in range(5):
                theta = a + pi * 0.5 * j
                s = 0.76 if j < 4 else 0
                X, Z = uv(x, z, theta, s, 0)
                y = b + (6.09 if j < 4 else 6.89)
                if j < 4:
                    beam("ash", (x, z), (X, Z), b + 5.46, 0.07, 0.065)
                    disk("ash", X, Z, b + 5.48, 0.05, 0.53, 8)
                disk("jamb", X, Z, y - 0.22, 0.148, 0.127, 8)
                for k, r in enumerate([0.158, 0.217, 0.24, 0.217, 0.158]):
                    disk("glow", X, Z, y - 0.112 + k * 0.088, r, 0.092, 10)
            data["lamps"].append([x, b + 6.25, z])
    # Low planted borders to the teaching garden and the tree-lined cross streets.
    for seq, w, nm in data["roads"]:
        if nm not in ("通贤路", "彩虹大道二段", "五环大道") or seq[0][1] < -260:
            continue
        ls = LineString(seq)
        for sg in (-1, 1):
            ln = ls.offset_curve(sg * (w * 0.5 + 2.72))
            for t in np.arange(1, ln.length - 1, 1.33):
                P = ln.interpolate(t)
                Q = ln.interpolate(t + 1)
                if (
                    P.y < -69
                    or P.x < 103
                    or P.x > 501
                    or clear.distance(P) < 1.2
                    or blocked_area.distance(P) < 2
                ):
                    continue
                if 380 < P.x < 513 and abs(P.x - 446) < 15 or abs(P.y - 133) < 18 and P.x > 329:
                    continue
                a = atan2(Q.y - P.y, Q.x - P.x)
                for j in range(3):
                    X, Z = uv(P.x, P.y, a, j * 0.45 - 0.45, 0.084 * sin(t * 4 + j))
                    disk("hedge5", X, Z, H(X, Z) - 0.11, 0.43, 0.44 + 0.05 * cos(t + j), 7, 0.38, a)
                    trees.append(
                        [
                            round(X, 2),
                            round(H(X, Z), 2),
                            round(Z, 2),
                            round(0.89 + 0.13 * sin(t + j), 2),
                            0,
                            float((j * 2.1 + t) % 6.28),
                        ]
                    )
    for x, z in [(413, 191), (484, 185), (458, 68), (385, 152)]:
        for j in range(-3, 4):
            X = x + j * 1.52
            Y = H(X, z) + 0.12
            if clear.contains(sh.Point(X, z)):
                continue
            for k in range(7):
                disk(
                    "stone",
                    X,
                    z,
                    Y + k * 0.058,
                    sqrt(max(0.01, 0.22**2 - (0.058 * k - 0.174) ** 2)),
                    0.061,
                    9,
                )
    data["traced"] = extra
    print("road surfaces", len(roadbed), len(paths), len(extra), flush=True)
    return clear


extra_palette = globals().get("extra_palette", {})
road_clearance = streets_v3()

for p, t in buildings.values():
    avoid.append(p)
print("roads", len(roads), flush=True)

# 西山实训楼. OSM relation 19323339 and entrance 1412385697.
# 2024 CSCEC photograph cscec5.jpg. Roof rise, widths and unseen bays inferred.
extra_palette = globals().get("extra_palette", {})
extra_palette.update(
    mglass="305c53",
    mglass2="37675b",
    mglass3="2d584f",
    basin="b7c3bc",
    seatblue="3775a5",
    seatgreen="40846c",
    seatcyan="42a8b4",
    seatcream="dbc37e",
    seatpink="c6a197",
    seatred="a73335",
    rimwhite="eeeae0",
)
extra_palette.update(
    xbrick="a94f3d", xcream="e8d9b4", xtile="ab5345", xroll="914437", xgranite="969590"
)


extra_palette.update(xhall="acaeaf", xsky="4987b2", xbeam="798795", xgreen="678e85", xlite="94b4b9")
_xbridges = {"1350180903", "1350180904", "1350180905", "1412385696"}
_xdorm = {str(i) for i in range(551178472, 551178481)}
