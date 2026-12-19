def _clear5():
    blocks5 = sh.union_all([Polygon(shape).buffer(0.09) for shape in data["blocks"]])
    trees[:] = [
        r
        for r in trees
        if not (-408 < r[0] < 401 and abs(r[2] + 242.83 + 0.087 * r[0]) < 4.1)
        and not ((r[0] - 640) ** 2 + (r[2] + 593) ** 2 < 18**2)
    ]
    old = len(trees)
    compact = []
    for tree0 in trees:
        x, y, z, size, kind, _ = tree0
        compact.append((x, z))
    pts = sh.points(compact)
    inner = sh.union_all(
        [
            Polygon(ri)
            for pg, _ in buildings.values()
            if pg.geom_type == "Polygon"
            for ri in pg.interiors
        ]
        + [
            Polygon(rect(*uv(248.66, -543.1, 0.675 - pi, u, -26.44), 13.5, 20, 0.675 - pi))
            for u in (-20.2, 20.2)
        ]
    )
    narrow = blocks5.buffer(0.15)
    wide = blocks5.buffer(1.65)
    sh.prepare(narrow)
    sh.prepare(wide)
    hits = sh.contains(narrow, pts)
    near = sh.contains(wide, pts)
    trees[:] = [
        t
        for i, t in enumerate(trees)
        if (not hits[i] and not (near[i] and t[3] > 4)) or sh.contains_xy(inner, t[0], t[2])
    ]
    print("Tree/building conflicts removed", old - len(trees), flush=True)


_clear5()


def median5():
    for x in np.arange(-182.0, 319.0, 0.93):
        z = -242.83 - 0.087 * x
        if min(abs(x - 158), abs(x + 52)) < 1.85:
            continue
        for sd in (-1, 1):
            tree(
                x, z + sd * (0.86 + 0.09 * sin(x)), 0.82 + 0.09 * cos(x * 3 + sd), 0, H(x, z) + 0.23
            )


median5()


def meal_tree_clearance():
    apron = Polygon([meal_T(u, v) for u, v in [(-42, -27), (-42, 36), (42, 36), (42, -27)]])
    flight = Polygon([meal_F(u, v) for u, v in [(7, 0), (27.4, 0), (27.4, -8.4), (7, -8.4)]])
    trees[:] = [
        t
        for t in trees
        if not sh.contains_xy(flight, t[0], t[2])
        and not (t[3] > 1 and sh.contains_xy(apron, t[0], t[2]))
    ]


meal_tree_clearance()


def _tjb_tree_clearance():
    # Foliage on both sides of a route can otherwise intersect an elevated gallery.
    X, P, Q, L, F = _t8_front()
    shape = sh.union_all(
        [buildings[k][0] for k in (*_tjb_ids, *_xbridges, "1349741914")]
        + [Polygon([P, Q, X(64, 12), X(32, 11)])]
        + _t8_blocks()
    )
    keep = []
    for t in trees:
        x, y, z, size, kind, _ = t
        if 264 < x < 347 and -12 < z < 64:
            dx = x - 321.55
            dz = z - 17.18
            u = math.cos(2.457) * dx + math.sin(2.457) * dz
            v = -math.sin(2.457) * dx + math.cos(2.457) * dz
            if -17.95 < u < 47 and abs(v) < (
                (11.77 if u > 12 else 9.50 if u > -12.8 else 4.08) + size * 0.19
            ):
                continue
        if 156 < x < 453 and -85 < z < 141 and shape.distance(sh.Point(x, z)) < 0.47 + 0.32 * size:
            continue
        keep.append(t)
    trees[:] = keep


_tjb_tree_clearance()


def grove6():
    # Target canopy density, keeping tree centres off the paths and away from galleries.
    import scipy.spatial as sp

    mask6 = sh.union_all(
        [Polygon(r).buffer(0) for r in data["blocks"]] + [buildings[k][0] for k in _xbridges]
    )
    allowed6 = sh.union_all(
        [sh.box(178, -45, 383, 106), sh.box(365, 46, 493, 193), sh.box(492, 146, 550, 219)]
    )
    garden = allowed6.difference(road_clearance.buffer(0.8)).difference(mask6.buffer(1.2))
    pts = np.array([[x, z] for x, y, z, size, k, r in trees if size > 2])
    index = sp.cKDTree(pts)
    rng = random.Random(25862)
    added = []
    protected = [
        (382, 78),
        (303, 99.7),
        (391, 68),
        (258, 76),
        (513, 181),
        (532.2, 181.73),
        (370, 87),
        (513, 129),
        (537, 115),
    ]
    for i in range(3900):
        x = rng.uniform(177, 551)
        z = rng.uniform(-46, 218)
        if x > 485 and z > 180:
            continue
        if not sh.contains_xy(garden, x, z) or index.query([x, z])[0] < 4.6:
            continue
        p = sh.Point(x, z)
        if any(math.dist((x, z), P) < 5.7 for P in protected) or any(
            math.dist((x, z), P) < 5.3 for P in added
        ):
            continue
        size = min(rng.uniform(8.4, 14.1), (mask6.distance(p) - 0.45) / 0.44)
        if size < 6.25:
            continue
        if any(math.hypot(x - x1, z - z1) < 2.45 for x1, _, z1 in data["lamps"]):
            continue
        added.append((x, z))
        trees.append(
            [
                round(x, 2),
                round(H(x, z), 2),
                round(z, 2),
                round(size, 2),
                0,
                round(rng.random() * 6.28, 2),
            ]
        )
    print("Courtyard planting", len(added), flush=True)


grove6()


def tidyGym7():
    x, z, b, a = data["gym7"]

    def keep(row):
        X, y, Z, h0, kind, ang = row
        u = (X - x) * cos(a) + (Z - z) * sin(a)
        v = -(X - x) * sin(a) + (Z - z) * cos(a)
        return not (abs(u) < 22.5 and 37 < abs(v) < 74 or 43 < abs(u) < 65 and abs(v) < 8.8)

    trees[:] = [r for r in trees if keep(r)]
    for s7 in [-1, 1]:
        for j in [-1, 1]:
            X, Z = uv(x, z, a, j * 8.27, s7 * 48.15)
            trees.append([X, b + 0.71, Z, 7.7, 2, 1.3 + j])


def _arbor6():
    # Include tree trunks, overhanging branches, lamp columns and paths.
    solids = sh.union_all([Polygon(r).buffer(0.05) for r in data["blocks"]])
    void = sh.union_all(
        [
            Polygon(ri)
            for pg, _ in buildings.values()
            if pg.geom_type == "Polygon"
            for ri in pg.interiors
        ]
        + [
            Polygon(rect(*uv(248.66, -543.1, 0.675 - pi, u, -26.44), 13.5, 20, 0.675 - pi))
            for u in (-20.2, 20.2)
        ]
    )
    footprints = solids.difference(void)
    extra = sh.union_all([sh.Point(x, z).buffer(0.52) for x, y, z in data["lamps"]])
    queries = sh.STRtree(sh.get_parts(footprints))
    old = len(trees)
    x, y, z, size, kind, angle = np.array(trees).T
    pts = sh.points(x, z)
    idx, ds = queries.query_nearest(pts, return_distance=True, all_matches=False)
    bad = np.zeros(len(trees), bool)
    bad[idx[0]] = ds < np.clip(size[idx[0]] * 0.31, 0.39, 5.95)
    sh.prepare(extra)
    bad |= sh.contains(extra, pts)
    bad |= sh.contains(road_clearance, pts) & (size > 1.25)
    plaza7 = LineString([axispt(0, 248), axispt(0, 64)]).buffer(9.3, cap_style=2)
    bad |= sh.contains(plaza7, pts) & (size > 1.25)
    bad |= sh.contains(_yx_walk.buffer(1.48), pts) & (size > 1.25)
    trees[:] = [v for i, v in enumerate(trees) if not bad[i]]
    data["clippedTrees6"] = old - len(trees)
    print("Tree clearance", old, len(trees), flush=True)


def sgn8(line, lane, x, z):
    return z - lane.interpolate(lane.project(sh.Point(x, z))).y


def _dorm_borders7():
    global _alleys
    rng = random.Random(7326)
    occupied = sh.union_all(
        [Polygon(pts).buffer(0.08) for pts in data["blocks"]]
        + [sh.Point(x, z).buffer(0.45) for x, y, z in data["lamps"]]
    )
    keep = [(x, z) for x, y, z, h, k, a in trees if 253 < x < 565 and 144 < z < 345 and h > 2.0]
    mainpaths = [
        (LineString(q), w)
        for q, w, nm in data["roads"]
        if min(t[0] for t in q) < 300
        and max(t[0] for t in q) > 515
        and all(165 < t[1] < 321 for t in q)
    ]
    _alleys = sh.union_all([_alleys] + [ln.buffer(13) for ln, w in mainpaths])
    sh.prepare(_alleys)
    n = 0
    for lane, w in mainpaths:
        for side in (-1, 1):
            line = lane.offset_curve(side * (max(w, 4.9) / 2 + 1.32))
            for arc in np.arange(3.0, line.length - 2.0, 5.94):
                q = line.interpolate(arc + rng.uniform(-0.48, 0.48))
                x, z = q.coords[0]
                if 388 < x < 518 and z < 263 and sgn8(line, lane, x, z) < 0:
                    continue
                if (
                    444 < x < 460
                    or x < 278
                    or min(math.hypot(x - xx, z - zz) for xx, zz in [(455, 268), (451, 226)]) < 4.8
                ):
                    continue
                if any(math.hypot(x - xx, z - zz) < 4.3 for xx, zz in keep):
                    continue
                if road_clearance.distance(q) < 0.35:
                    continue
                size = min(rng.uniform(8.8, 11.6), (occupied.distance(q) - 0.76) / 0.43)
                if size < 5.9:
                    continue
                trees.append(
                    [
                        round(x, 2),
                        round(H(x, z), 2),
                        round(z, 2),
                        round(size, 2),
                        0,
                        round(rng.random() * 6.28, 3),
                    ]
                )
                keep.append((x, z))
                n += 1
                if rng.random() < 0.54:
                    for off in [-1.72, -1.14, -0.63, 0.56, 1.08, 1.65]:
                        shrub = line.interpolate(arc + off)
                        X, Z = shrub.coords[0]
                        if (
                            444 < X < 460
                            or occupied.distance(shrub) < 2.5
                            or road_clearance.distance(shrub) < 0.66
                        ):
                            continue
                        trees.append(
                            [
                                round(X, 2),
                                round(H(X, Z), 2),
                                round(Z, 2),
                                round(rng.uniform(0.9, 1.28), 2),
                                0,
                                round(rng.random() * 6.28, 3),
                            ]
                        )
    print("Dorm avenues and added crowns", len(mainpaths), n, flush=True)


_dorm_borders7()

_arbor6()


def avenue7():
    # White painted trees, linear beds and lamps outside 11/12, 14/15, 17/18.
    rng = random.Random(7140)
    walls = sh.union_all([Polygon(p).buffer(0.1) for p in data["blocks"]])
    network = sh.union_all(
        [
            LineString(q).buffer(w / 2 + 0.23)
            for q, w, n in data["roads"]
            if LineString(q).intersects(sh.box(295, 162, 575, 365))
        ]
    )
    sh.prepare(network)
    row = []
    for ps, w, n in data["roads"]:
        if not n.startswith("公寓纵向通道"):
            continue
        ln = LineString(ps)
        for sgn in [-1, 1]:
            line = ln.offset_curve(sgn * (w / 2 + 1.27))
            for t in np.arange(5.9, line.length - 3, 6.45):
                q = line.interpolate(t)
                if network.distance(q) < 0.64 or walls.distance(q) < 2.3:
                    continue
                if not any(math.dist(q.coords[0], p) < 3.7 for p in row):
                    ht = min((walls.distance(q) - 0.35) / 0.394, rng.uniform(9.0, 11.15))
                    if ht > 5.45:
                        trees.append([q.x, H(q.x, q.y), q.y, ht, 0, rng.uniform(0, 6.28)])
                        row.append(q.coords[0])
            for t in np.arange(2, line.length - 2, 1.1):
                q = line.interpolate(t)
                q1 = line.interpolate(t + 0.5)
                if walls.distance(q) < 1.19 or network.distance(q) < 0.58:
                    continue
                if abs(ln.project(q) - 16) < 2.3:
                    continue
                if (t < 16 or t > 26) and q.y > 237:
                    trees.append(
                        [q.x, H(q.x, q.y), q.y, rng.uniform(0.76, 1.28), 0, rng.uniform(0, 6.28)]
                    )
            q = line.interpolate(line.length * 0.52)
            if walls.distance(q) > 1.7 and network.distance(q) > 0.69 and sgn > 0:
                x, z = q.coords[0]
                y = H(x, z)
                disk("gymTube", x, z, y, 0.108, 4.97, 10)
                disk("steel", x, z, y, 0.162, 0.35, 10)
                disk("glow", x, z, y + 4.96, 0.24, 0.33, 12)
                disk("steel", x, z, y + 5.31, 0.293, 0.068, 12)
                data["lamps"].append([x, y + 5.2, z])
    for q, w, n in data["roads"]:
        if n.startswith("公寓纵向通道") or (not n and w == 4.9 and q[0][1] > 169):
            ln = LineString(q)
            for t in np.arange(10, ln.length - 5, 21):
                xy0 = ln.interpolate(t)
                xy1 = ln.interpolate(t + 0.5)
                th = atan2(xy1.y - xy0.y, xy1.x - xy0.x)
                X, Z = uv(xy0.x, xy0.y, th, 0, w / 2 - 0.45)
                yy = H(X, Z)
                B = local(X, Z, th, yy)
                B("gymSeam", 0, 0, 0.126, 0.67, 0.34, 0.024)
                for i in range(10):
                    B("gymAlloy", i * 0.062 - 0.279, 0, 0.151, 0.019, 0.316, 0.009)
                for i in [-1, 1]:
                    B("gymAlloy", 0, i * 0.16, 0.151, 0.66, 0.018, 0.01)


avenue7()


def sill8():
    # Exclude trunks from apron and maintain the sightline to the S08 shutters.
    wallClear8 = sh.union_all(
        [buildings[str(i)][0].buffer(1.92, quad_segs=4) for i in range(551178472, 551178481)]
    )
    sh.prepare(wallClear8)

    def keep8(row):
        x, y, z, size, k, a = row
        if 263 < x < 542 and 140 < z < 356 and sh.contains_xy(wallClear8, x, z):
            return False
        if 444.6 < x < 463 and 236.2 < z < 251.8:
            return False
        if (
            460 < x < 516
            and 240 < z < 262
            and z
            < np.interp(
                x, [460, 464, 484, 502, 512, 516], [261.3, 261.2, 258.1, 252.1, 247.55, 247.55]
            )
        ):
            return False
        return True

    trees[:] = [t for t in trees if keep8(t)]
    # Keep small existing shrubs clear of the raised platform at no.16.
    # Dense low leafy border under the trees opposite the S08 storefronts.
    lane = LineString([(456.3, 261.3), (464, 261.2), (484, 258.1), (502, 252.1), (512, 247.55)])
    border = lane.offset_curve(4.53)
    rng = random.Random(1977)
    walls = sh.union_all([Polygon(p).buffer(0.85) for p in data["blocks"]])
    streets = sh.union_all(
        [
            LineString(ps).buffer(w / 2 + 0.82)
            for ps, w, n in data["roads"]
            if LineString(ps).intersects(sh.box(440, 220, 540, 292))
        ]
    )
    for s in np.arange(5.8, border.length - 3, 0.697):
        if 14 < s < 19 or 32 < s < 36:
            continue
        q = border.interpolate(s)
        if walls.distance(q) < 1.6 or streets.distance(q) < 0.4:
            continue
        for j in (-1, 1):
            x = q.x + rng.uniform(-0.22, 0.22)
            z = q.y + 0.28 * j
            trees.append(
                [
                    round(x, 2),
                    round(H(x, z), 2),
                    round(z, 2),
                    rng.uniform(0.76, 1.194),
                    0,
                    rng.random() * 6.28,
                ]
            )


sill8()


def apronClear9():
    pn = sh.union_all(
        [
            Polygon([(496, 220), (505, 217), (516, 237), (509, 241), (498, 223)]).buffer(0.4),
            Polygon(
                [
                    (502.6, 315.8),
                    (499, 305),
                    (512.8, 301.13),
                    (540.3, 285.5),
                    (546, 297),
                    (518, 311),
                ]
            ).buffer(0.5),
        ]
    )
    sh.prepare(pn)
    trees[:] = [row for row in trees if not sh.contains_xy(pn, row[0], row[2])]


apronClear9()
