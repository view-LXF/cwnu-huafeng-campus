def _yx_plant():
    rng = random.Random(5147631)
    p = _yingxi
    trees[:] = [
        q
        for q in trees
        if p.distance(sh.Point(q[0], q[2])) > 7 or _yx_square.contains(sh.Point(q[0], q[2]))
    ]

    def twig(a, b, w, color="bronze"):
        x, y, z = a
        X, Y, Z = b
        face(color, (x - w, y, z), (X - w * 0.71, Y, Z), (X + w * 0.71, Y, Z), (x + w, y, z))
        face(color, (x, y, z - w), (X, Y, Z - w * 0.71), (X, Y, Z + w * 0.71), (x, y, z + w))

    extra_palette.update(
        wi10a="718437", wi10b="627631", wi10c="889840", wi10d="556731", wi10wood="50412e"
    )

    def willow(x, z, height):
        # independent stream so subsequent mapped trees keep their original coordinates
        r10 = random.Random(round(12069 * x - 137 * z))
        data.setdefault("willow10", []).append([x, z, height])
        y = H(x, z) - 0.06
        disk("bronze", x, z, y, 0.19, height * 0.39, 8)
        for j in range(10):
            a = j * 2.4 + rng.uniform(-0.22, 0.22)
            r = height * rng.uniform(0.17, 0.4)
            b = y + height * rng.uniform(0.65, 0.96)
            X = x + r * cos(a)
            Z = z + r * sin(a)
            elbow = (x + 0.41 * r * cos(a), b - 0.57, z + 0.41 * r * sin(a))
            twig((x, y + height * 0.34, z), elbow, 0.092, "wi10wood")
            twig(elbow, (X, b, Z), 0.065, "wi10wood")
            for i in range(8):
                U = X + rng.uniform(-0.86, 0.86)
                V = Z + rng.uniform(-0.86, 0.86)
                length = rng.uniform(0.25, 0.61) * height
                bend = rng.uniform(0.1, 0.57)
                c = rng.choice(["lawn", "grass", "hills"])
                prev = (X, b, Z)
                for k in range(1, 9):
                    t = k / 8
                    px = U + (X - U) * (1 - t) ** 6 + bend * sin(a + t * 1.34) + 0.11 * cos(t * 6)
                    pz = V + (Z - V) * (1 - t) ** 6 + bend * cos(a + t * 1.34)
                    yy = max(12.13, b - length * t**1.54)
                    q = (px, yy, pz)
                    rad10 = rng.uniform(0.07, 0.147)
                    twig(prev, q, (1.15 - t) * rad10 * 0.19, "wi10wood")
                    # Alternating sprays of tapered lanceolate leaves, suspended below the branch.
                    for side10 in (-1, 1):
                        tint10 = r10.choice(["wi10a", "wi10b", "wi10c", "wi10d"])
                        for n10 in range(3):
                            tau = (n10 + r10.random()) / 3
                            gx, gy, gz = [prev[ii] + tau * (q[ii] - prev[ii]) for ii in range(3)]
                            ang = a + i * 2.4 + k * 0.51 + side10 * 1.39 + r10.uniform(-0.75, 0.75)
                            span = r10.uniform(0.104, 0.358) * (1.1 - 0.53 * t)
                            dx = span * cos(ang)
                            dz = span * sin(ang)
                            w = r10.uniform(0.018, 0.046) * (1.2 - 0.36 * t)
                            drop = r10.uniform(0.141, 0.435)
                            e1 = (
                                gx + dx * 0.52 - w * sin(ang),
                                gy - drop * 0.32,
                                gz + dz * 0.52 + w * cos(ang),
                            )
                            e2 = (
                                gx + dx * 0.52 + w * sin(ang),
                                gy - drop * 0.4,
                                gz + dz * 0.52 - w * cos(ang),
                            )
                            tri(tint10, (gx, gy, gz), e1, e2)
                            tri(tint10, e2, e1, (gx + dx, gy - drop, gz + dz))
                    prev = q

    for side in (-1, 1):
        way = _yx_walk.offset_curve(3.85 * side)
        for dd in np.arange(1, way.length, 5.7):
            q = way.interpolate(dd)
            x, z = q.coords[0]
            if (
                q.distance(p) < 2.3
                or q.distance(_yx_square) < 2
                or q.distance(_yx_walk) < 2.8
                or sh.contains_xy(road_clearance, x, z)
            ):
                continue
            if any((t[0] - x) ** 2 + (t[2] - z) ** 2 < 12 for t in trees if t[3] > 4):
                continue
            if any(q.distance(pg) < 4 for pg, _ in buildings.values()):
                continue
            tree(x, z, 8.4 + 1.78 * sin(dd), 0 if dd % 5 < 3 else 2)
    line = p.buffer(3.45, quad_segs=6).exterior
    spots = 0
    for dis in np.arange(4, line.length, 14.15):
        q = line.interpolate(dis + rng.uniform(-3.2, 3.2))
        x, z = q.coords[0]
        if _yx_walk.distance(q) < 2.18 or _yx_square.distance(q) < 3:
            continue
        if 33 < x < 73 and z > -330:
            continue
        if rng.random() < 0.72:
            willow(x, z, rng.uniform(6.4, 9.8))
            spots += 1
        else:
            tree(x, z, 6 + rng.random() * 4, 0)
    edge = p.buffer(0.23).exterior
    gen = random.Random(4621)
    for d in np.arange(0, edge.length, 0.76):
        q = edge.interpolate(d)
        if q.distance(_yx_square) < 4 or q.distance(_yx_walk) < 0.66 or sin(d * 0.043) < -0.42:
            continue
        r = edge.interpolate(d + 0.45)
        ang = atan2(r.y - q.y, r.x - q.x)
        # Small slumped stones. Offset the summit, break the silhouette, darken the wet foot.
        m = gen.choice(["stonebase", "ash", "stonebase", "ash", "tread"])
        cx = q.x + gen.uniform(-0.18, 0.18)
        cz = q.y + gen.uniform(-0.18, 0.18)
        ang += gen.uniform(-0.48, 0.48)
        rx = gen.uniform(0.4, 0.82)
        rz = gen.uniform(0.32, 0.65)
        dx = gen.uniform(-0.21, 0.21)
        dz = gen.uniform(-0.13, 0.13)
        height = gen.uniform(0.19, 0.43)
        tilt = gen.uniform(-0.12, 0.12)
        rays = [
            (k * 2 * pi / 11 + gen.uniform(-0.101, 0.101), gen.uniform(0.79, 1.14))
            for k in range(11)
        ]
        last = None
        for j, (f, y0) in enumerate(
            [(0.88, -0.38), (1, -0.035), (0.84, 0.49), (0.52, 0.86), (0.25, 0.96)]
        ):
            pts = []
            for t, l in rays:
                r = f * l * gen.uniform(0.93, 1.08)
                pts.append(
                    pt(
                        uv(
                            cx,
                            cz,
                            ang,
                            dx * j * 0.25 + r * rx * cos(t),
                            dz * j * 0.25 + r * rz * sin(t),
                        ),
                        11.888 + height * y0 + tilt * r * cos(t) + gen.uniform(-0.028, 0.028),
                    )
                )
            if last:
                for k in range(len(rays)):
                    face("stonebase" if j == 1 else m, last[k - 1], last[k], pts[k], pts[k - 1])
            last = pts
        for k in range(len(rays)):
            tri(m, last[k - 1], last[k], pt(uv(cx, cz, ang, dx, dz), 11.895 + height))
    line = p.buffer(0.72).exterior
    for d in np.arange(0, line.length, 1.55):
        q = line.interpolate(d)
        x, z = q.coords[0]
        if q.distance(_yx_square) < 4 or z > -320 or rng.random() > 0.41:
            continue
        for k in range(17):
            X = x + rng.uniform(-0.52, 0.52)
            Z = z + rng.uniform(-0.52, 0.52)
            b = 11.94
            w = rng.uniform(0.02, 0.068)
            a = rng.uniform(0, 6.28)
            tri(
                rng.choice(["hills", "lawn", "grass"]),
                (X - w, b, Z - w),
                (X + w, b, Z + w),
                (X + 0.26 * cos(a), b + rng.uniform(0.23, 0.86), Z + 0.26 * sin(a)),
            )
    # Drifts of narrow bent sedge blades sit on the mapped shoreline, away from the stone promenade.
    sedge = random.Random(15332)
    extra_palette.update(sed10="647739", sed10b="999548", sed10c="5b6933")
    counts = 0
    for dist10 in np.arange(0, line.length, 0.55):
        p10 = line.interpolate(dist10)
        if (
            p10.distance(_yx_walk) < 2.1
            or p10.distance(_yx_square) < 3.6
            or sin(dist10 * 0.14) + 0.36 * cos(dist10 * 0.51) < 0.18
        ):
            continue
        for m10 in range(14):
            x = p10.x + sedge.uniform(-0.5, 0.5)
            z = p10.y + sedge.uniform(-0.5, 0.5)
            if p.contains(sh.Point(x, z)):
                continue
            base = max(11.91, H(x, z)) - 0.06
            h10 = sedge.uniform(0.16, 0.43)
            t10 = sedge.random() * 6.283
            if base > 12.73:
                continue
            for j10 in range(4):
                ang = t10 + j10 * 2.4
                dx = cos(ang)
                dz = sin(ang)
                w = sedge.uniform(0.006, 0.019)
                a0 = (x + dz * w, base, z - dx * w)
                a1 = (x - dz * w, base, z + dx * w)
                b0 = (
                    x + 0.052 * dx + dz * w * 0.67,
                    base + h10 * 0.73,
                    z + 0.052 * dz - dx * w * 0.67,
                )
                b1 = (
                    x + 0.052 * dx - dz * w * 0.67,
                    base + h10 * 0.73,
                    z + 0.052 * dz + dx * w * 0.67,
                )
                m = sedge.choice(["sed10", "sed10", "sed10b", "sed10c"])
                face(m, a0, a1, b1, b0)
                tri(m, b0, b1, (x + dx * 0.21, base + h10, z + dz * 0.21))
                counts += 1
    data["sedges10"] = counts
    avenues = 0
    for wid in (550986791, 550986812):
        axis = LineString(oid(wid))
        for d in np.arange(10, axis.length - 2, 6.2):
            q = axis.interpolate(d)
            r = axis.interpolate(d + 1)
            if q.distance(p) > 61:
                continue
            for sign in (-1, 1):
                X = q.x - sign * 7.18 * (r.y - q.y)
                Z = q.y + sign * 7.18 * (r.x - q.x)
                Q = sh.Point(X, Z)
                if Q.distance(p) < 3 or Q.distance(_yx_square) < 0.8 or Q.distance(_yx_walk) < 1.9:
                    continue
                if sh.contains_xy(road_clearance, X, Z) or any(
                    Q.distance(pg) < 3 for pg, _ in buildings.values()
                ):
                    continue
                if any((t[0] - X) ** 2 + (t[2] - Z) ** 2 < 10 for t in trees if t[3] > 4):
                    continue
                tree(X, Z, rng.uniform(8.6, 12.4), 2)
                avenues += 1
    data["yingxi"] = {
        "shoreline": "228941827",
        "walk": "1412377407",
        "square": "1412377405",
        "willowModels": spots,
        "avenues": avenues,
        "walkMetres": round(_yx_walk.length, 2),
    }


_yx_plant()

for seq, w, nm in data["roads"]:
    if nm != "同德路":
        continue
    path = LineString(seq)
    for sign in (-1, 1):
        curve = path.offset_curve(sign * (w * 0.5 + 1.63))
        for j, dd in enumerate(np.arange(1, curve.length - 1, 1.08)):
            pt0 = curve.interpolate(dd)
            q = curve.interpolate(dd + 0.42)
            x, z = pt0.coords[0]
            if (
                pt0.distance(_yx_walk) < 1.88
                or sh.contains_xy(road_clearance, x, z)
                or any(pt0.distance(pg) < 1.65 for pg, _ in buildings.values())
            ):
                continue
            if (
                abs((x - 248.66) * cos(0.675) + (z + 543.1) * sin(0.675)) < 11.7
                and 76 < -(x - 248.66) * sin(0.675) + (z + 543.1) * cos(0.675) < 94
            ):
                continue
            box(
                "hills",
                x,
                z,
                H(x, z) - 0.08,
                1.18,
                0.83,
                0.83 + 0.07 * sin(dd),
                atan2(q.y - z, q.x - x),
            )
            if j % 7 == 0 and not any(
                (r[0] - x) ** 2 + (r[2] - z) ** 2 < 15 for r in trees if r[3] > 4
            ):
                tree(x, z, 11.4 + 1.36 * sin(dd), 2)
trees[:] = [r for r in trees if not sh.contains_xy(road_clearance, r[0], r[2])]
extra_palette.update(libpane="1b2727", limewash="deded1")
_alleys = sh.union_all(
    [
        LineString(seq).buffer(w / 2 + 6)
        for seq, w, nm in data["roads"]
        if nm
        in (
            "通贤路",
            "同德路",
            "彩虹大道一段",
            "彩虹大道二段",
            "五环大道",
            "迎曦湖步道",
            "公寓西侧支路",
        )
    ]
)
sh.prepare(_alleys)
