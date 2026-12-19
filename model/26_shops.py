def services10():
    # Along R48, between the exterior lane and the next carriageway.
    a = atan2(10.17, 33.43)

    def P(u, v):
        return uv(372.7, 335.23, a, u, v)

    def Q(u, v, h):
        return pt(P(u, v), base + h)

    base = max(H(*P(u, v)) for u in (7, 13, 17, 21, 27) for v in (2.68, 5.94)) + 0.345
    B = local(372.7, 335.23, a, base)

    def F(m, u, v, y, w, t):
        panel(m, *P(u, v), a + pi, w, base + y, t)

    def word(t, m, u, v, y, r, spacing):
        lettering(t, m, *P(u, v), a + pi, base + y, r, spacing)

    def block(u, v, w, d):
        data["blocks"].append(clean(rect(*P(u, v), w, d, a)))

    extra_palette.update(
        kiwi10="257456",
        kiwiGap10="163f31",
        fruit10="c84646",
        berry10="853139",
        vinyl10="c6b998",
        tent10="8197a0",
        tentEdge10="486374",
        milk10="eff0e8",
        melon10="45652a",
        cab10="384047",
    )
    # Six narrow bays. Shop depths use the auctioned areas as a constraint.
    B("riser", 16.9, 4.31, -1.22, 19.84, 3.38, 1.22)
    B("d7Cream", 16.9, 4.691, 0, 19.8, 2.5, 3.37)
    B("lead", 16.9, 4.721, 3.37, 19.94, 2.57, 0.112)
    block(16.9, 4.691, 19.8, 2.5)
    for n in range(6):
        u = 8.65 + 3.3 * n
        # Glazed dispensing shop. Fruit shop and repairs have closed shutters.
        F("s9coal", u, 3.428, 0.03, 3.14, 2.445)
        if n >= 4:
            for j in range(3):
                c = u + (j - 1) * 1.016
                F("reflectglass", c, 3.397, 0.075, 0.973, 2.362)
                F("tjbPearl", c, 3.365, 0.09, 0.956, 0.584)
                F("milk10", c, 3.367, 1.265, 0.957, 0.063)
                if j == 1:
                    F("d7Cream", c + 0.361, 3.327, 0.953, 0.032, 0.584)
                    F("s9pearl", c - 0.11, 3.34, 1.533, 0.34, 0.446)
                    F("fruit10", c - 0.11, 3.327, 1.904, 0.319, 0.042)
        else:
            for j in range(34):
                y = 0.087 + j * 0.069
                F("vinyl10" if n > 1 else "s9tin", u, 3.402, y, 3.052, 0.067)
                F("s9dove", u, 3.381, y + 0.061, 3.06, 0.012)
            F("lead", u, 3.363, 1.008, 0.31, 0.053)
        B("d7Cream", u - 1.56, 3.311, 0.01, 0.173, 0.277, 2.503)
        F("gblue", u - 1.553, 3.153, 2.238, 0.542, 0.217)
        word("ZC-" + str(55 - n), "s9pearl", u - 1.553, 3.123, 2.349, 0.119, 0.091)
        if n in (2, 3):
            B("kiwiGap10", u, 3.108, 2.49, 3.296, 0.66, 0.81)
            for h10 in range(8):
                F("kiwi10", u, 2.769, 2.494 + h10 * 0.099, 3.295, 0.087)
            for j in range(3):
                B("steel", u + (j - 1) * 0.94, 3.09, 2.442, 0.624, 0.046, 0.042)
        else:
            B("berry10" if n >= 4 else "s9ruby", u, 3.228, 2.479, 3.298, 0.472, 0.716)
            if n >= 4:
                F("milk10", u, 2.966, 2.536, 3.29, 0.599)
            else:
                word("缝纫修补", "s9pearl", u, 2.965, 2.835, 0.376, 0.505)
    word("校园水果超市", "s9pearl", 16.889, 2.736, 2.88, 0.618, 0.816)
    word("校园水果超市", "fruit10", 16.908, 2.704, 2.91, 0.594, 0.816)
    word("校园配镜部", "berry10", 23.5, 2.926, 2.845, 0.477, 0.761)
    # Long canopy above passing pedestrians. No support on the asphalt.
    for j in range(19):
        u = 6.97 + j * 1.047
        v = -2.28
        c = "tent10" if j % 4 != 1 else "d7Lintel"
        face(c, Q(u, v, 3.70), Q(u + 1.047, v, 3.70), Q(u + 1.047, 3.56, 3.49), Q(u, 3.56, 3.49))
        B("tentEdge10", u, 0.63, 3.399, 0.041, 5.829, 0.077)
    for v in (-2.28, -1.02, 0.32, 1.68, 2.79):
        y = 3.70 - (v + 2.28) * 0.036
        B("cab10", 16.91, v, y - 0.136, 19.944, 0.069, 0.097)
    for i in range(7):
        u = 7.05 + i * 3.289
        if i not in (2, 3, 4):
            B("steel", u, 2.72, -0.037, 0.077, 0.092, 3.531)
        B("cab10", u, 0.271, 3.304, 0.064, 4.981, 0.091)
    # Display cabinet, freezer, stepped produce bins.
    B("s9ruby", 19, 2.942, 0, 2.764, 0.653, 0.678)
    B("steel", 19, 2.93, 0.678, 2.80, 0.704, 0.079)
    for i in range(22):
        B("s9tin", 19 + (i - 10.5) * 0.118, 2.93, 0.758, 0.078, 0.575, 0.019)
    B("d7Tint", 19, 3.225, 0.758, 2.70, 0.058, 0.573)
    for s10 in (-1, 0, 1):
        B("steel", 19 + s10 * 1.356, 2.649, 0.746, 0.047, 0.053, 0.574)
        B("steel", 19 + s10 * 1.356, 3.20, 0.746, 0.047, 0.057, 0.574)
    B("s9tin", 19, 2.93, 1.32, 2.798, 0.681, 0.052)
    B("s9pearl", 17.014, 2.933, 0.002, 0.738, 0.456, 1.683)
    F("glass", 17.014, 2.679, 0.265, 0.606, 1.301)
    for j in range(4):
        F("frame", 17.014, 2.659, 0.441 + j * 0.275, 0.604, 0.036)
    for n in range(3):
        c = 13.838 + n * 1.054
        B("cab10", c, 2.976, 0.0, 1.029, 0.669, 0.662)
        B("s9amber", c, 2.969, 0.662, 1.04, 0.692, 0.063)
        B("melon10", c, 2.967, 0.725, 1.021, 0.663, 0.071)

        # Artificial turf in the produce bins instead of green solid cylinders.
        rng11 = random.Random(67 + n)
        for j in range(125):
            x = c + rng11.uniform(-0.493, 0.493)
            v = rng11.uniform(2.641, 3.28)
            tri(
                rng11.choice(["melon10", "s9leaf", "s9olive"]),
                Q(x - 0.033, v, 0.794),
                Q(x + 0.033, v, 0.794),
                Q(x + rng11.uniform(-0.07, 0.07), v - 0.063, 0.802 + rng11.random() * 0.067),
            )
        F("s9tin", c, 2.633, 0.496, 0.163, 0.021)
    for k in range(2):
        x = 19 + (k - 0.5) * 1.344
        F("s9red", x, 2.591, 0.066, 1.288, 0.539)
        F("s9tin", x - 0.51, 2.579, 0.237, 0.044, 0.201)
    for j in range(7):
        F("steel", 17.014, 2.691, 0.048 + j * 0.026, 0.433, 0.014)
    F("s9tin", 17.269, 2.651, 0.647, 0.032, 0.538)
    # The foliage below the green fascia is present even when the shutters are closed.
    rng11 = random.Random(202507)
    extra_palette.update(
        s11russet="a7452c",
        s11green="60853c",
        s11moss="375431",
        s11edge="7c8b48",
        s11rust="9c765b",
        s11pink="c59181",
    )
    for k in range(26):
        u = 13.756 + k * 0.245
        length = 4 if k % 7 else 9
        for j in range(length):
            h = 2.506 - j * 0.048
            m = rng11.choice(["s11green", "s11moss", "s11edge"])
            d = 2.896 + rng11.uniform(-0.046, 0.088)
            u += rng11.uniform(-0.065, 0.065)
            x = u + (-1 if j % 2 else 1) * 0.109
            face(
                m,
                Q(u, d, h),
                Q(x, d - 0.018, h - 0.023),
                Q(x, d - 0.068, h - 0.128),
                Q(u, d - 0.024, h - 0.074),
            )
            if rng11.random() < 0.18:
                tri(
                    "s11russet",
                    Q(x - 0.038, d - 0.083, h - 0.056),
                    Q(x + 0.051, d - 0.076, h - 0.082),
                    Q(x, d - 0.087, h - 0.14),
                )
    # Long shallow corrugations visible on both sides of the canopy.
    for i11 in range(19):
        u = 7 + i11 * 1.047
        for j11 in range(4):
            v = -2.249 + j11 * 1.437
            for x in (u + 0.19, u + 0.441, u + 0.713, u + 0.948):
                h = 3.695 - (v + 2.28) * 0.036
                face(
                    "s9tin",
                    Q(x - 0.012, v, h),
                    Q(x + 0.012, v, h - 0.027),
                    Q(x + 0.012, v + 1.437, h - 0.079),
                    Q(x - 0.012, v + 1.437, h - 0.052),
                )
    for i11 in (8.62, 11.9, 22.0, 25.38):
        B("steel", i11, 2.687, 3.271, 0.844, 0.112, 0.052)
        B("glow", i11, 2.678, 3.236, 0.801, 0.096, 0.036)
    block(16.85, 2.998, 7.13, 0.74)
    clearance = Polygon(rect(*P(16.945, 1.933), 22.76, 10.024, a))
    trees[:] = [row for row in trees if not clearance.contains(sh.Point(row[0], row[2]))]
    data["services10"] = {
        "base": round(base, 3),
        "zone": "18公寓外侧·位置估算",
        "numbers": [50, 51, 52, 53, 54, 55],
    }


services10()


def tele10():
    base = data["liBase"]
    extra_palette.update(tele10="16437b", tWing10="28679e", tLED10="df4936")

    def store(A, C, tele=False):
        a = atan2(A[1] - C[1], A[0] - C[0])
        W = math.dist(A, C)
        X = local(*C, a, base)

        def P(u, v):
            return uv(*C, a, u, v)

        def label(t, m, u, v, y, r, w):
            lettering(t, m, *P(u, v), a, base + y, r, w)

        X("lytile", W / 2, 0.177, -0.32, W, 0.345, 4.68)
        X("lyCove", W / 2, 0.537, 0.05, W, 0.537, 0.263)
        X("mlgranite", W / 2, 0.708, 0.207, W, 0.584, 0.143)
        if tele:
            # The 2025 walk shows a clipped hedge in front of the left window group.
            X("lyCove", 1.828, 1.627, 0.044, 2.845, 0.669, 0.276)
            rng = random.Random(877)
            X("s11moss", 1.828, 1.627, 0.319, 2.797, 0.612, 0.387)
            for _ in range(380):
                x = rng.uniform(0.377, 3.279)
                v = rng.uniform(1.266, 1.987)
                h = 0.708 + rng.uniform(0, 0.069)
                if _ % 2:
                    v = 1.961 + rng.uniform(-0.024, 0.08)
                    h = rng.uniform(0.376, 0.772)
                tri(
                    rng.choice(["s11edge", "s11green", "s11moss"]),
                    pt(P(x - 0.059, v), base + h - 0.056),
                    pt(P(x + 0.052, v), base + h - 0.009),
                    pt(P(x, v + 0.057), base + h + 0.067),
                )
            data["blocks"].append(clean(rect(*P(1.828, 1.627), 2.845, 0.669, a)))
            # Visible panel joints, kick plates and poster strips along the dark shop.
            for j in range(8):
                u = W / 2 + (j - 3.5) * 1.137
                X("steel", u, 0.581, 0.382, 1.109, 0.077, 0.083)
                if j in (0, 6):
                    for i in range(5):
                        X(
                            "s9tin",
                            u,
                            0.627,
                            1.058 + i * 0.096,
                            0.62 - 0.052 * (i % 3),
                            0.031,
                            0.021,
                        )
                    X("s9sky2", u, 0.633, 0.772, 0.532, 0.028, 0.168)
            for j in range(10):
                X("s9tin", 0.334 + j * (W - 0.677) / 9, 0.974, 4.272, 0.07, 0.04, 0.038)
            X("s9coal", W / 2, 0.427, 0.35, W - 0.56, 0.154, 3.375)
            for j in range(8):
                u = W / 2 + (j - 3.5) * 1.137
                X("d7Tint" if j in (3, 4) else "glass", u, 0.518, 0.401, 1.075, 0.062, 2.612)
                X("s9pearl", u, 0.559, 1.362, 1.076, 0.029, 0.106)
                X("steel", u, 0.568, 2.574, 1.074, 0.04, 0.064)
                if j in (3, 4):
                    X("s9dove", u + (0.41 if j == 3 else -0.41), 0.612, 1.157, 0.048, 0.046, 0.687)
                if j in (0, 6):
                    X("milk10", u, 0.581, 0.628, 0.843, 0.042, 1.509)
                    X("tWing10", u, 0.608, 1.691, 0.833, 0.021, 0.373)
            X("s9ink", W / 2, 0.524, 3.025, W - 0.063, 0.793, 1.252)
            X("tWing10", W / 2, 0.935, 3.036, W - 0.125, 0.041, 1.229)
            # 87.7 s: blue campus service centre, white angled 5G endplate.
            face(
                "milk10",
                pt(P(W * 0.779, 0.979), base + 3.036),
                pt(P(W - 0.068, 0.979), base + 3.036),
                pt(P(W - 0.068, 0.979), base + 4.265),
                pt(P(W * 0.848, 0.979), base + 4.265),
            )
            X("s9ink", W / 2, 0.939, 3.038, W - 0.155, 0.05, 0.057)
            label("中国电信", "milk10", W * 0.146, 0.994, 3.651, 0.379, 0.451)
            label("5G", "s9ruby", W * 0.907, 1.003, 3.647, 0.571, 0.49)
            label("校园服务中心", "milk10", W * 0.523, 0.991, 3.649, 0.546, 0.676)
            X("steel", W / 2, 0.565, 4.278, W, 0.826, 0.066)
            X("milk10", W - 0.649, 0.621, 0.352, 1.191, 0.158, 2.641)
            label("天翼", "tWing10", W - 0.649, 0.729, 1.99, 0.447, 0.497)
        else:
            X("mlshadow", W / 2, 0.412, 0.35, W - 0.97, 0.125, 3.642)
            for j in range(4):
                u = W / 2 + (j - 1.5) * (W - 1.17) / 4
                X("glass", u, 0.488, 0.434, (W - 1.17) / 4 - 0.068, 0.053, 2.517)
                X("frame", u, 0.529, 2.484, (W - 1.17) / 4, 0.037, 0.054)
            X("lytile", W / 2, 0.614, 2.816, W - 0.188, 0.575, 1.385)
            label("招生就业处", "s9ruby", W / 2 + 0.334, 0.939, 3.627, 0.642, 0.713)
            label("四楼", "s9ruby", 1.06, 0.941, 3.538, 0.304, 0.345)
            for sx in (-1, 1):
                X("lead", W * 0.55 + sx * 1.868, 0.201, 4.223, 0.134, 0.432, 1.919)
                for sy in (4.517, 5.847):
                    X("steel", W * 0.55 + sx * 1.868, 0.338, sy, 0.089, 0.545, 0.093)
            X("s9coal", W * 0.55, 0.555, 4.257, 5.035, 0.511, 1.825)
            X("s9ink", W * 0.55, 0.831, 4.343, 4.861, 0.039, 1.662)
        data["blocks"].append(clean(rect(*P(W / 2, 0.427), W - 0.103, 0.782, a)))

    store((542.26, 175.29), (544.06, 167.62))
    store((544.06, 167.62), (550.22, 159.71), True)


tele10()


def tea10():
    # The construction still identifies the shop, a white column on the left
    # and service door on the right. The corner bay faces the stairs by inference.
    A = meal_F(21.8, 0)
    a = 2.5770443325 - pi
    base = data["liBase"]
    B = local(*A, a, base)

    def P(u, v):
        return uv(*A, a, u, v)

    def panel10(m, u, v, h, w, t):
        panel(m, *P(u, v), a, w, base + h, t)

    def word(t, m, u, v, h, size, s):
        lettering(t, m, *P(u, v), a, base + h, size, s)

    def block(u, v, w, d):
        data["blocks"].append(clean(rect(*P(u, v), w, d, a)))

    extra_palette.update(
        tea10="a71e28", teaG10="b69440", teaW10="f2eee5", teaL10="e8c28e", teaB10="704025"
    )
    # Match the arcade where the side street turns into the canteen plaza.
    # The storefront uses the existing gallery slab and supports above it.
    B("lytile", 4.846, 0.197, 0.262, 9.275, 0.309, 4.19)
    B("teaW10", 4.846, 1.476, 4.426, 9.275, 2.745, 0.069)
    B("teaW10", 4.069, 1.103, 3.751, 5.868, 1.094, 0.722)
    for j in range(8):
        B("tjbGrout", 0.635 + j * 1.176, 1.445, 4.409, 0.017, 2.57, 0.022)
    for j in range(4):
        B("glow", 1.82 + j * 1.49, 1.822, 4.399, 0.539, 0.122, 0.026)
    # Slender white corner pier and door jamb reveal, visible in the Douyin still.
    B("teaW10", 0.934, 0.823, 0.259, 0.417, 0.972, 4.162)
    B("ly12Cement", 0.934, 0.823, 0.263, 0.438, 0.994, 0.164)
    B("s9pearl", 7.947, 0.359, 2.697, 1.645, 0.149, 1.73)
    B("teaW10", 4.074, 1.329, 3.699, 5.734, 0.673, 0.137)
    B("ly12Trim", 4.074, 1.673, 3.715, 5.766, 0.043, 0.032)
    C = local(509.42, 213.59, atan2(9.45, 6.92), base)
    C("ly12Tile", 5.868, 1.238, 4.57, 11.761, 2.647, 0.36)
    C("ly12Brick", 5.868, 2.488, 4.83, 11.761, 0.208, 0.781)
    C("ly12Sill", 5.868, 2.488, 5.611, 11.776, 0.273, 0.067)
    for i in (0.714, 6.572, 10.951):
        q = uv(509.42, 213.59, atan2(9.45, 6.92), i, 2.299)
        disk("lytile", *q, base + 0.06, 0.297, 4.51, 24)
        disk("ly12Brick", *q, base + 0.06, 0.308, 0.439, 24)
        data["blocks"].append(clean(ring(*q, 0.332, 16)))
    C("mlgranite", 5.868, 1.367, -0.278, 11.763, 2.73, 0.543)
    C("ly12Cement", 5.868, 2.873, -0.149, 11.763, 0.302, 0.309)
    B("teaW10", 4.069, 0.61, 0.301, 5.721, 0.592, 3.617)
    B("s9ink", 4.069, 0.912, 1.193, 5.331, 0.06, 1.664)
    panel10("teaL10", 4.069, 0.956, 1.256, 5.221, 1.51)
    for u in (2.07, 4.364):
        panel10("s9shadow", u, 0.969, 1.421, 1.14, 1.228)
        panel10("d7Tint", u, 0.988, 1.482, 1.003, 1.101)
    for k in range(3):
        u = 2.808 + 0.261 * k
        B("teaB10", u, 1.073, 1.291, 0.207, 0.225, 0.487)
        B("s9tin", u, 1.073, 1.778, 0.217, 0.246, 0.069)

    for j11 in range(77):
        panel10("s11pink", 0.294 + j11 * 0.14, 2.941, 4.315, 0.011, 0.207)
    for j11 in range(22):
        u = 1.565 + j11 * 0.236
        panel10("s9ruby", u, 1.28, 0.333, 0.016, 0.866)
    B("s9coal", 4.061, 1.283, 0.328, 5.299, 0.046, 0.095)
    B("steel", 4.061, 1.296, 1.143, 5.297, 0.063, 0.038)
    # Backlit menu grids and the stainless work surface.
    for u in (2.07, 4.364):
        panel10("s9pearl", u, 1.025, 2.453, 0.841, 0.081)
        for j in range(6):
            panel10("s9dove", u - 0.099, 1.023, 1.749 + j * 0.105, 0.525 - 0.049 * (j % 3), 0.028)
            panel10("s9oat", u + 0.289, 1.024, 1.745 + j * 0.105, 0.092, 0.035)
    for i in range(3):
        panel10("s9pearl", 2.808 + 0.261 * i, 1.201, 1.49, 0.126, 0.108)
    for j in range(4):
        panel10("tea10", 5.48 + j * 0.228, 1.328, 1.407, 0.083, 0.059)
    for x in (1.675, 6.302):
        B("glow", x, 1.185, 2.722, 0.388, 0.098, 0.032)
    B("tea10", 4.062, 1.031, 0.319, 5.307, 0.486, 0.92)
    B("s9ink", 4.062, 1.073, 1.239, 5.338, 0.643, 0.084)
    for u in [1.478, 3.576, 5.26, 6.597]:
        B("s9ink", u, 1.308, 1.327, 0.066, 0.069, 1.426)
    for j in range(4):
        u = 5.48 + j * 0.228
        disk("teaW10", *P(u, 1.233), base + 1.322, 0.082, 0.204, 18)
        disk("tea10", *P(u, 1.233), base + 1.526, 0.089, 0.028, 18)
    B("s9ink", 4.062, 1.133, 2.747, 5.38, 0.528, 0.091)
    B("teaW10", 4.069, 0.946, 2.851, 5.696, 0.472, 0.849)
    B("tjbCoping", 4.069, 1.169, 2.833, 5.706, 0.045, 0.034)
    B("tjbCoping", 4.069, 1.169, 3.701, 5.706, 0.045, 0.038)

    def T(u, h, d):
        return pt(P(u, d), base + h)

    for i in range(32):

        def R(j):
            return T(1.963 + 0.304 * cos(j * pi / 16), 3.249 + 0.304 * sin(j * pi / 16), 1.234)

        tri("tea10", T(1.963, 3.249, 1.234), R(i), R(i + 1))
    word("书亦", "teaW10", 1.963, 1.263, 3.252, 0.185, 0.215)
    word("书亦烧仙草", "s9tin", 3.851, 1.212, 3.235, 0.501, 0.59)
    word("书亦烧仙草", "s9ink", 3.828, 1.253, 3.256, 0.497, 0.59)
    word("SHUYI", "teaG10", 6.065, 1.247, 3.074, 0.159, 0.152)
    panel10("s9ink", 7.875, 0.403, 0.312, 1.238, 2.324)
    panel10("dark", 7.875, 0.429, 0.363, 1.139, 2.211)
    panel10("steel", 8.303, 0.442, 1.282, 0.037, 0.32)
    block(4.066, 0.72, 5.72, 1.412)
    block(8.235, 0.211, 2.531, 0.404)
    clearance = Polygon(rect(*P(5.645, 1.628), 11.552, 3.713, a))
    trees[:] = [row for row in trees if not clearance.contains(sh.Point(row[0], row[2]))]


tea10()


def southDining11():
    # 119–123 s: long glazed wing, shallow steps, brown screened equipment and blue tables.
    A = (545.34, 234.02)
    a = atan2(41.38, 15.14)
    b = data["liBase"]
    B = local(*A, a, b)

    def P(u, v):
        return uv(*A, a, u, v)

    def F(m, u, v, y, w, t):
        panel(m, *P(u, v), a, w, b + y, t)

    def label(t, u, v, y, size, step):
        lettering(t, "s9pearl", *P(u, v), a, b + y, size, step)

    def block(u, v, w, d):
        data["blocks"].append(clean(rect(*P(u, v), w, d, a)))

    extra_palette.update(
        s11ash="695146",
        s11iron="88908f",
        s11seal="af2c38",
        s11seat="498793",
        s11paving="baa89a",
        s11dust="aba097",
        s11rail="e3ddd1",
        s11pale="dccabe",
    )
    B("mlgranite", 20.5, 1.897, -0.4, 39.1, 3.794, 0.943)
    B("riser", 20.5, 3.985, -0.16, 39.1, 0.403, 0.528)
    B("s11paving", 20.5, 3.984, 0.368, 39.1, 0.416, 0.023)
    B("s11pale", 20.5, 3.723, 0.544, 39.1, 0.152, 0.029)
    for j in range(37):
        B("s11dust", 1.716 + j * 1.043, 2.095, 0.544, 0.018, 3.119, 0.012)
    B("lytile", 20.5, 0.171, 0.544, 39.14, 0.301, 4.026)
    B("lyslab", 20.5, 1.265, 4.482, 39.18, 2.542, 0.262)
    B("teaW10", 20.5, 1.34, 4.45, 39.1, 2.396, 0.033)
    B("lytile", 20.5, 2.524, 4.531, 39.19, 0.163, 0.366)
    B("lyCove", 20.5, 2.607, 4.579, 39.174, 0.031, 0.069)
    for j in range(9):
        c = 3.144 + j * 4.339
        enter = j in (1, 3, 4, 6, 7)
        B("lytile", c - 2.111, 0.452, 0.54, 0.323, 0.269, 3.939)
        F("s9ink", c, 0.339, 0.553, 3.928, 3.786)
        for g in range(4):
            u = c + (g - 1.5) * 0.968
            F("d7Tint" if enter else "glass", u, 0.454, 0.626, 0.925, 2.601)
            F("s11iron", u, 0.492, 0.609, 0.946, 0.066)
            F("mlwindow", u, 0.454, 3.376, 0.925, 0.856)
            F("frame", u - 0.465, 0.495, 0.607, 0.045, 3.657)
            if enter and g in (1, 2):
                x = u + (0.367 if g == 1 else -0.367)
                for h in (1.339, 2.189):
                    B("steel", x, 0.503, h, 0.034, 0.17, 0.034)
                B("s11rail", x, 0.587, 1.326, 0.036, 0.038, 0.923)
        B("s11iron", c, 0.465, 3.224, 3.95, 0.153, 0.127)
        if enter:
            F("s11seal", c, 0.512, 1.731, 3.911, 0.211)
            for s in (-1, 1):
                label("李园餐厅", c + s * 0.966, 0.546, 1.837, 0.151, 0.222)
            B("s11iron", c, 0.786, 0.551, 3.966, 0.824, 0.041)
            B("glow", c, 1.591, 4.419, 1.173, 0.185, 0.032)
        else:
            F("s11dust", c, 0.507, 0.561, 3.943, 0.533)
            for i in range(6):
                F("s11paving", c - 1.643 + i * 0.657, 0.545, 0.562, 0.014, 0.527)
    for c in (9.68, 22.74, 35.79):
        B("s9coal", c, 1.137, 0.548, 1.355, 1.253, 2.101)
        B("s11ash", c, 1.138, 2.648, 1.423, 1.325, 0.071)
        for i in range(14):
            B("s11ash", c, 1.772, 0.631 + i * 0.144, 1.398, 0.053, 0.088)
            for s in [-1, 1]:
                B("s11ash", c + s * 0.686, 1.131, 0.631 + i * 0.144, 0.043, 1.268, 0.088)
        block(c, 1.137, 1.399, 1.334)
    for c in (3.144, 11.995, 24.926, 37.89):
        for s in (-1, 1):
            x = c + s * 0.78
            B("s11iron", x, 2.631, 0.554, 0.083, 1.39, 0.081)
            B("s11iron", x, 2.631, 0.626, 0.083, 0.081, 0.722)
            for t in (-1, 1):
                B("steel", x, 2.631 + t * 0.635, 0.627, 0.067, 0.071, 0.351)
        for plus in (-1, 1):
            B("s11seat", c, 2.631 + plus * 0.64, 0.971, 2.084, 0.333, 0.076)
        B("s11iron", c, 2.631, 1.331, 2.096, 0.641, 0.072)
        B("s11rail", c, 2.631, 1.403, 2.116, 0.656, 0.024)
        block(c, 2.631, 2.066, 1.606)
    # Tactile approach and precast grating along the end of a step.
    for j in range(67):
        x = 1.292 + j * 0.576
        B("s11iron", x, 3.536, 0.554, 0.551, 0.192, 0.014)
        for t in range(6):
            B("lead", x + (t - 2.5) * 0.082, 3.536, 0.567, 0.032, 0.137, 0.011)
    strip_front = Polygon(rect(*P(20.5, 2.333), 39.23, 4.6, a))
    trees[:] = [t for t in trees if not strip_front.contains(sh.Point(t[0], t[2]))]

    # S05: low square planters run along the curb and stop short of the escalator.
    # Remove superseded trees, then recreate trunks exactly at tree-pit centres.
    p12 = Polygon(data["liPlaza12"])
    trees[:] = [r for r in trees if not p12.buffer(0.55).contains(sh.Point(r[0], r[2]))]
    for j, (u, vh) in enumerate(
        [
            (44.24, 7.91),
            (53.82, 8.06),
            (62.39, 8.89),
            (70.96, 9.25),
            (79.53, 9.56),
            (88.10, 8.79),
            (96.67, 8.93),
        ]
    ):
        x, z = lyFront12(u, 4.98)
        ring12 = local(x, z, 0.945303649878, b)
        ring12("ly12Dust", 0, 0, 0.247, 1.77, 1.77, 0.128)
        ring12("ly12Brick", 0, 0, 0.375, 1.81, 1.81, 0.066)
        ring12("w10Soil", 0, 0, 0.441, 1.578, 1.578, 0.032)
        if j:
            ring12("w10Bed", 0, 0, 0.474, 1.497, 1.497, 0.017)
        else:
            for row13 in range(-3, 4):
                for col13 in range(-2, 3):
                    if abs(row13) + abs(col13) < 2:
                        continue
                    ring12(
                        "ly12Dust" if (row13 - col13) % 4 else "ly12Cement",
                        col13 * 0.299,
                        row13 * 0.213,
                        0.473,
                        0.285,
                        0.198,
                        0.022,
                    )
            for i13 in range(15):
                u13 = 0.74 * sin(1.73 * i13)
                v13 = 0.718 * cos(2.17 * i13)
                ring12(
                    "ly12Gold" if i13 % 4 == 0 else "ly12Trim",
                    u13,
                    v13,
                    0.496,
                    0.063,
                    0.023,
                    0.008,
                    i13 * 1.657,
                )
        disk("w11Ivory", x, z, b + 0.475, 0.136, 1.21, 16)
        trees.append([round(x, 3), round(b + 0.467, 3), round(z, 3), vh, 0, j * 1.647])
        data["blocks"].append(clean(rect(x, z, 1.81, 1.81, 0.945303649878)))
        for k in range(12):
            ring12("steel", 0.856 - k * 0.147, -1.49, 0.254, 0.084, 0.236, 0.019)
    # Upper platform herb beds and occasional seats belong to the public plaza, off the road.


southDining11()
tidyGym7()
