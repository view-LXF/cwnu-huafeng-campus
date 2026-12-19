def _yx_make():
    # The second lake keeps its original bank.
    p = lakes[1]
    cap("lake", p, 12.01)
    for a, b in zip(p.exterior.coords, p.exterior.coords[1:]):
        beam("curb", a, b, 11.93, 0.48, 0.36)
    strip("sand", list(p.buffer(2.6).exterior.coords), 2.7, 0.14)
    p = _yingxi
    cap("lake", p, 11.91)

    edge = p.exterior
    grid8 = arrays["grass"].reshape(-1, 3, 3)
    a, b, c, d = p.bounds
    use = (
        (grid8[:, :, 0].max(1) > a)
        & (grid8[:, :, 0].min(1) < c)
        & (grid8[:, :, 2].max(1) > b)
        & (grid8[:, :, 2].min(1) < d)
    )
    # Water and terrain round to the same millimetre grid in the packer.
    border8 = sh.set_precision(p, 0.001)
    land8 = sh.polygons(grid8[use][:, :, [0, 2]])
    touched = sh.intersects(land8, border8)
    remove8 = np.flatnonzero(use)[touched]
    arrays["grass"] = np.delete(grid8, remove8, axis=0).reshape(-1, 3)
    for piece in sh.difference(land8[touched], border8):
        if not piece.is_empty and piece.area > 1e-6:
            ground("grass", piece, 0.0)
    # Append clipped terrain to the terrain chunk, separate from any green foliage.
    if mesh["grass"]:
        arrays["grass"] = np.concatenate((arrays["grass"], np.array(mesh.pop("grass"))))
    # Continuous inner slope up to the local terrain, including the raised terrace corner.
    bank8 = list(sh.segmentize(edge, 0.38).coords)
    for A, Z in zip(bank8, bank8[1:]):
        a0, b0 = H(*A), H(*Z)
        face(
            "stonebase",
            pt(A, 11.52),
            pt(Z, 11.52),
            pt(Z, max(12.035, b0 + 0.018)),
            pt(A, max(12.035, a0 + 0.018)),
        )
    data["shoreCut8"] = len(remove8)
    for a, b in zip(edge.coords, edge.coords[1:]):
        wall("stonebase", a, b, 11.55, 12.038)
        if a[0] > 164 and a[1] < -404 or a[1] > -318 or a[0] > 108 and a[1] < -460:
            n = max(1, round(math.dist(a, b) / 1.6))

            def step(i):
                return tuple((1 - i / n) * v + i / n * w for v, w in zip(a, b))

            for j in range(n):
                beam("curb", step(j), step(j + 1), 12.02, 0.36, 0.13)
        else:
            beam("stonebase", a, b, 11.94, 0.19, 0.112)
    # Only one walking loop. The long northeast leg follows Tongde Road.
    path = list(_yx_walk.coords)
    roads.append(_yx_walk.buffer(1.69))
    data["roads"].append([clean(path), 2.42, "迎曦湖步道"])
    avoid.extend([_yx_square, p.buffer(1.4)])
    deck = _yx_walk.buffer(1.21, quad_segs=5)
    drape("stone", deck, 0.119)
    drape("curb", _yx_walk.buffer(1.34, quad_segs=5).difference(deck), 0.137)
    drape("stone", _yx_square, 0.153)
    strip("curb", list(_yx_square.exterior.coords), 0.24, 0.172)

    # H50. Broken alignment, double uprights, roundels and three centre bars.
    y8 = 12.365
    rail = LineString([(172.48, -437.43), (174.54, -433.67), (180.95, -428.12), (188.3, -422.1)])
    reg = []
    for A, Z in zip(rail.coords, rail.coords[1:]):
        n = max(2, round(math.dist(A, Z) / 1.66))
        for i in range(n):
            reg.append(tuple(a + (z - a) * i / n for a, z in zip(A, Z)))
    reg.append(rail.coords[-1])
    for P, Q in zip(reg, reg[1:]):
        l = math.dist(P, Q)
        a = atan2(Q[1] - P[1], Q[0] - P[0])

        def at(t):
            return uv(*P, a, l * t, 0)

        beam("curb", P, Q, y8 - 0.023, 0.298, 0.081)
        for yy, w, th in [(0.18, 0.028, 0.048), (0.976, 0.026, 0.032), (1.18, 0.061, 0.062)]:
            beam("rail8", P, Q, y8 + yy, w, th)
        for t in (0.039, 0.196, 0.347, 0.452, 0.548, 0.653, 0.804, 0.961):
            box("rail8", *at(t), y8 + 0.18, 0.026, 0.034, 0.807, a)
        for yy in (0.373, 0.517, 0.661):
            beam("rail8", at(0.452), at(0.548), y8 + yy, 0.024, 0.024)
    for j, P in enumerate(reg):
        a = atan2(
            reg[min(len(reg) - 1, j + 1)][1] - reg[max(0, j - 1)][1],
            reg[min(len(reg) - 1, j + 1)][0] - reg[max(0, j - 1)][0],
        )
        box("jamb", *P, y8 + 0.059, 0.197, 0.135, 0.036, a)
        for sg in [-1, 1]:
            box("rail8", *uv(*P, a, sg * 0.097, 0), y8 + 0.088, 0.022, 0.045, 1.112, a)
        if j in (0, len(reg) - 1):
            continue

        def turn(t, r, d):
            return pt(uv(*P, a, r * cos(t), d), y8 + 1.094 + r * sin(t))

        for j8 in range(20):
            t = j8 * pi / 10
            u = t + pi / 10
            for r0, z0, r1, z1 in [
                (0.085, -0.011, 0.073, -0.011),
                (0.085, 0.011, 0.073, 0.011),
                (0.085, 0.011, 0.085, -0.011),
                (0.073, 0.011, 0.073, -0.011),
            ]:
                face("rail8", turn(t, r0, z0), turn(u, r0, z0), turn(u, r1, z1), turn(t, r1, z1))
    data["balcony6"] = reg
    extra = []
    for x, z in ((174.48, -435.57), (181.7, -428.11), (188.66, -422.98)):
        base = H(x, z) + 0.15
        disk("stonebase", x, z, base, 0.22, 0.102, 20)
        for k in range(3):
            a = 0.37 + k * 2 * pi / 3
            disk("ivory", x + 0.158 * cos(a), z + 0.158 * sin(a), base + 0.07, 0.025, 2.76, 10)
        disk("yxLamp8", x, z, base + 0.67, 0.124, 1.77, 20)
        for m in range(7):
            disk("frame", x, z, base + 0.66 + m * 0.296, 0.14, 0.027, 20)
        # Cast concrete shallow dish with a small metal seating ring.
        profile = [
            (0.112, 2.74),
            (0.237, 2.76),
            (0.349, 2.79),
            (0.463, 2.851),
            (0.548, 2.929),
            (0.609, 3.046),
            (0.617, 3.083),
            (0.587, 3.09),
            (0.497, 2.966),
            (0.36, 2.909),
            (0.18, 2.891),
            (0.001, 2.891),
        ]
        for q, r in zip(profile, profile[1:]):

            def revolve(k, s):
                return x + cos(k * pi / 18) * s[0], base + s[1], z + sin(k * pi / 18) * s[0]

            for k in range(36):
                face("yxBowl8", revolve(k, q), revolve(k + 1, q), revolve(k + 1, r), revolve(k, r))
        data["lamps"].append([x, base + 2.94, z])
        extra.append(clean(ring(x, z, 0.258, 12)))
    # H50 reverse. Narrow stone beds with individual fan palm leaves.
    rng8 = random.Random(840)
    for x, z in ((182, -439), (200, -427), (194, -442), (206, -434)):
        y = H(x, z)
        a = 0.65
        box("stonebase", x, z, y - 0.04, 3.63, 3.63, 0.56, a)
        box("curb", x, z, y + 0.52, 3.8, 3.8, 0.105, a)
        box("yxSoil8", x, z, y + 0.625, 3.21, 3.21, 0.05, a)
        extra.append(clean(rect(x, z, 3.8, 3.8, a)))
        # Maintain deterministic campus RNG, substituting the palm for a generic tree.
        R()
        for j in range(4):
            angle = j * 2.4
            X = x + 0.78 * cos(angle)
            Z = z + 0.78 * sin(angle)
            height = rng8.uniform(0.42, 1.47)
            disk("bronze", X, Z, y + 0.665, 0.083, height, 9)
            for whorl in np.arange(0.09, height, 0.074):
                disk("yxSoil8", X, Z, y + 0.66 + whorl, 0.097, 0.041, 9)
            for a0 in np.arange(0, 2 * pi, 0.11):
                v0 = a0 + j * 0.4
                u0 = uv(X, Z, v0, 0.28, 0)
                leaf0 = pt(uv(*u0, v0, 0.23, 0.12), y + 0.78 + 0.18 * abs(sin(a0 * 6.0)))
                tri(
                    "yxPalm8",
                    pt(uv(*u0, v0, 0, -0.046), y + 0.67),
                    pt(uv(*u0, v0, 0, 0.046), y + 0.67),
                    leaf0,
                )
            for l in range(13):
                th = l * 2.4 + angle
                w = rng8.uniform(0.54, 0.86)
                slope = 0.98 - l * 0.074

                def fan(u, v):
                    r = 0.16 + u * w
                    d = v * u * 0.54
                    return pt(
                        uv(X, Z, th, r, d),
                        y + 0.63 + height + slope * u - 0.38 * u * u + 0.016 * cos(v * 25),
                    )

                leaf = rng8.choice(["yxPalm8", "yxLeaf8", "yxPalm8"])
                face(
                    "yxPalm8", fan(-0.19, -0.07), fan(-0.19, 0.07), fan(0.5, 0.05), fan(0.5, -0.05)
                )
                for k in range(15):
                    v = (k - 7) / 7
                    u = rng8.uniform(1.14, 1.52) - v * v * 0.3
                    face(
                        leaf,
                        fan(0.34, v - 0.08),
                        fan(0.34, v + 0.08),
                        fan(0.93, v + 0.066),
                        fan(0.93, v - 0.066),
                    )
                    tri(leaf, fan(0.93, v + 0.065), fan(0.93, v - 0.065), fan(u, v))
    data["shoreSolids8"] = extra
    print(
        "Yingxi V3",
        round(p.area, 1),
        round(_yx_walk.length, 1),
        round(_yx_square.area, 1),
        flush=True,
    )


_yx_make()

for k, (p, t) in ways.items():
    if k in ["1412377405", "1412377407"]:
        continue
    if "place" in t and t["place"] == "square":
        shape = Polygon(p).buffer(0)
        avoid.append(shape)
        if k == "1350867842":
            # Do not extend the vegetation rejection mask. Preserve tree sampling order.
            _hard11("stone", shape.union(_apron11), 0.125)
        elif k != "1349747312":
            drape("stone", shape, 0.125)


def _gate_streets():
    line = LineString(oid(851468533))
    end = line.interpolate(line.project(sh.Point(528, 19))).coords[0]
    old, t = ways["550986779"]
    ways["550986779"] = (
        [end, (511, 27.5), (491.1, 37), (485.2, 41.3), old[-1]],
        dict(t, name="栋梁门车行入口"),
    )
    old, t = ways["228941804"]
    ways["228941804"] = (old, dict(t, name="新栋梁门人行入口", highway="footway"))


_gate_streets()
