def _t13_approach():
    X, P, Q, L, F = _t8_front()

    def ramp13(x, z):
        origin = X(0, 0)
        A = X(0, 1)
        v = (x - origin[0]) * (A[0] - origin[0]) + (z - origin[1]) * (A[1] - origin[1])
        fraction = max(0, min(1, (36.93 - v) / 0.73))
        return pt((x, z), 9.64 * fraction + (H(x, z) + 0.136) * (1 - fraction))

    apron = Polygon([X(21.98, 36.18), X(29.3, 36.18), X(29.3, 37), X(22, 44.52)])
    # Keep this short approach on the building side of the nominal road edge.
    for q, w, n in data["roads"]:
        if Polygon(apron).distance(LineString(q)) < w * 0.5 + 0.2:
            apron = apron.difference(LineString(q).buffer(w * 0.5 + 0.076))
    for ux in np.arange(22.0, 29.3, 0.73):
        for vx in np.arange(36.2, 44.53, 0.73):
            q = Polygon(
                [X(ux, vx), X(ux + 0.73, vx), X(ux + 0.73, vx + 0.73), X(ux, vx + 0.73)]
            ).intersection(apron)
            for t in sh.constrained_delaunay_triangles(q).geoms:
                tri(
                    "t13Tile" if int((ux + vx) * 7) % 6 == 2 else "t13Stone",
                    *[ramp13(x, z) for x, z in list(t.exterior.coords)[:3]],
                )
    mask = sh.union_all(
        [
            apron,
            Polygon([P, Q, X(64, 12), X(32, 11)]),
            *_t8_blocks(),
            Polygon([X(6.35, 11.24), X(10.5, 24), X(22.5, 29.71), X(23.0, 11.25)]),
        ]
    )
    trees[:] = [
        t
        for t in trees
        if not (
            303 < t[0] < 378
            and 60 < t[2] < 147
            and mask.distance(sh.Point(t[0], t[2])) < 0.53 + t[3] * 0.36
        )
    ]


_t13_approach()


def _third_court8():
    T = meal_T
    # The 2025 flyover shows low trees across the road, with an open sightline.
    foreground = Polygon([T(u, v) for u, v in [(-50, 44), (-50, 57), (50, 57), (50, 44)]])
    for q in trees:
        if q[3] > 4.5 and sh.contains_xy(foreground, q[0], q[2]):
            q[3] = round(3.68 + 0.62 * sin(q[0]), 2)
        if math.hypot(q[0] + 433.68, q[2] + 7.89) < 3.25:
            q[3] = min(q[3], 0.48)
    for u, v, ht, spin in (
        (36.55, 15.25, 4.31, 2.61),
        (39.21, 18.6, 4.64, 5.62),
        (38.41, 14.16, 2.65, 0.17),
    ):
        x, z = T(u, v)
        trees.append([x, H(-394.6, 4.5) + 2.195, z, ht, 0, spin])
    # Opposite planting beds in BV1ewMrzrEc8, 131.422 s. Only fill voids clear of walks and lamps.
    roads8 = sh.union_all(
        [
            LineString(q).buffer(w * 0.5 + 0.5)
            for q, w, n in data["roads"]
            if LineString(q).distance(foreground) < 8.0
        ]
    )
    poles8 = sh.union_all(
        [
            sh.Point(xx, zz).buffer(0.88)
            for xx, _, zz in data.get("lamps", [])
            if foreground.distance(sh.Point(xx, zz)) < 8.0
        ]
    )
    rng8 = random.Random(7132)
    for j in range(2):
        for u in np.arange(-33.0, 33.0, 1.27):
            v = 47.51 + j * 2.03 + rng8.uniform(-0.71, 0.71)
            x, z = T(u + rng8.uniform(-0.49, 0.49), v)
            q = sh.Point(x, z)
            height8 = rng8.uniform(1.37, 2.86)
            if q.distance(sh.Point(-433.68, -7.89)) < 4.4 or abs(u) < 4.1:
                continue
            if roads8.distance(q) < height8 * 0.41 or poles8.intersects(q):
                continue
            if any(
                (x - tx) ** 2 + (z - tz) ** 2 < 1.04
                for tx, _, tz, _, _, _ in trees
                if -468 < tx < -406 and -67 < tz < 60
            ):
                continue
            trees.append([x, H(x, z), z, height8, 0, rng8.uniform(0, 6.28)])


_third_court8()


def court9_clear():
    T = meal_T
    right = Polygon([T(u, v) for u, v in [(42, -27), (51, -27), (51, 31), (42, 31)]])
    compounds = sh.union_all([buildings[k][0] for k in ("1412364014", "1412364015")])
    walk9 = sh.union_all(
        [LineString(s).buffer(0.91) for s in data["garden234"]]
        + [sh.Point(-352.5, 22.3).buffer(4.05)]
    )
    trees[:] = [
        t
        for t in trees
        if not (
            -384 < t[0] < -274 and -12 < t[2] < 87 and walk9.distance(sh.Point(t[0], t[2])) < 0.29
        )
    ]
    red9clear = sh.union_all(
        [
            Polygon([ct9xy(i, u, v) for u, v in [(-0.5, -7.6), (w, -7.6), (w, 0), (-0.5, 0)]])
            for i, w in ((0, 112.0), (1, 65.0))
        ]
    )
    ramp9 = Polygon(
        [
            T(42, 31),
            T(50, 31),
            T(50, -26.9),
            (-379.55, 64.4),
            (-435.7, 59.4),
            (-444.8, 52.4),
            (-445.64, 48.12),
            T(50, 36.4),
            T(42, 36.4),
        ]
    ).buffer(0)
    trees[:] = [
        t
        for t in trees
        if not (
            -490 < t[0] < -244
            and -90 < t[2] < 153
            and (
                right.distance(sh.Point(t[0], t[2])) < 0.15 + 0.34 * t[3]
                or compounds.distance(sh.Point(t[0], t[2])) < 1.2 + 0.36 * t[3]
                or red9clear.distance(sh.Point(t[0], t[2])) < 0.38
                or ramp9.distance(sh.Point(t[0], t[2])) < 0.25
            )
        )
    ]
    # A narrow planted row in the 135.82 s view. Keep the entrances open.
    pavement9 = sh.union_all(
        [LineString(q).buffer(w * 0.5 + 0.28) for q, w, n in data["roads"] if n == "灯塔路"]
    )
    rng9 = random.Random(4119)
    for section, width in [(0, 112), (1, 65)]:
        for u in np.arange(2.0, width, 6.1):
            if section == 0 and min(abs(u - x) for x in (14, 56, 98)) < 3.3:
                continue
            x, z = ct9xy(section, u, -4.57)
            q = sh.Point(x, z)
            if pavement9.distance(q) < 0.41 or compounds.distance(q) < 3.1:
                continue
            trees.append([x, H(x, z) + 0.14, z, rng9.uniform(3.5, 5.45), 0, rng9.random() * 6.28])
            disk("ct9Rib", x, z, H(x, z) + 0.02, 0.58, 0.145, 9)
            disk("m8Turf", x, z, H(x, z) + 0.166, 0.51, 0.031, 9)


court9_clear()
