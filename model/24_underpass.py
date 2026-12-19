def _passage5():
    X = 352.0
    zn = -316.0
    zs = -217.0
    floor = 4.10
    top = 9.21
    run = 18.0
    width = 7.8
    w = width / 2
    extra_palette.update(
        tnglass="58958a",
        tnmetal="294143",
        tnpave="b9b6a8",
        tnwall="d7d6c8",
        tnsign="365656",
        tnlight="fff6ce",
        tnrail="b4bdbc",
        tnsole="858683",
    )
    data["passage"] = [X, zn, zs, run, w, floor, top]
    data["roads"].append(
        [[[X, zn - 6], [X, zn], [X, zs], [X, zs + 6]], 7.8, "朝阳门旁地下通道（推定）"]
    )
    poly = sh.box(X - w - 0.72, zn - 3.6, X + w + 0.72, zs + 3.6)
    trees[:] = [t for t in trees if not poly.contains(sh.Point(t[0], t[2]))]
    drape("stone", sh.box(329, -349, 370, -295), 0.16)
    drape("stone", sh.box(338, -246, 364, -210), 0.162)
    # Clip both entrances on the mesh itself. Keep the asphalt and planted median above the roof.
    cut = sh.union_all(
        [sh.box(X - w, zn, X + w, zn + run + 0.35), sh.box(X - w, zs - run - 0.35, X + w, zs)]
    )

    def clip(raw):
        a = np.array(raw, dtype=float).reshape(-1, 3, 3)
        x, z = a[:, :, 0], a[:, :, 2]
        take = (
            (x.min(1) < X + w)
            & (x.max(1) > X - w)
            & (
                ((z.min(1) < zn + run + 0.36) & (z.max(1) > zn))
                | ((z.min(1) < zs) & (z.max(1) > zs - run - 0.36))
            )
        )
        parts = []
        for f in a[take]:
            q = Polygon(f[:, [0, 2]])
            if q.area < 1e-8:
                if not cut.contains(q.centroid):
                    parts.extend(f)
                continue
            if not q.intersects(cut):
                parts.extend(f)
                continue
            coeff = np.linalg.solve(np.column_stack([f[:, 0], f[:, 2], np.ones(3)]), f[:, 1])
            for tr in sh.get_parts(sh.constrained_delaunay_triangles(q.difference(cut))):
                for x0, z0 in list(tr.exterior.coords)[:3]:
                    parts.append([x0, np.dot(coeff, [x0, z0, 1]), z0])
        return np.concatenate([a[~take].reshape(-1, 3), np.array(parts).reshape(-1, 3)])

    for m in ("grass", "street", "footpath", "sidewalk"):
        if m in arrays:
            arrays[m] = clip(arrays[m])
    for m in ("stone", "curb", "edging", "chalk", "stripe", "road"):
        if m in mesh:
            mesh[m] = clip(mesh[m]).tolist()
    B = local(X, 0, 0)
    n = 32
    rise = (top - floor) / n
    z0 = zn + run
    z1 = zs - run
    length = z1 - z0
    zm = (z0 + z1) / 2
    B("tnsole", 0, zm, floor - 0.4, width + 0.6, length + 0.04, 0.4)
    B("tnwall", 0, zm, floor + 3.64, width + 0.54, length, 0.38)
    for sign in (-1, 1):
        B("tnwall", sign * (w + 0.12), zm, floor - 0.1, 0.32, length, 3.77)
        B("tnmetal", sign * (w - 0.07), zm, floor + 0.04, 0.08, length, 0.29)
        B("tnsign", sign * (w - 0.08), zm, floor + 1.16, 0.06, length, 0.087)
        B("tnrail", sign * (w - 0.14), zm, floor + 0.93, 0.078, length, 0.072)
        for j in range(1, 32):
            z = z0 + j * length / 32
            B("ash", sign * (w - 0.057), z, floor + 0.32, 0.018, 0.024, 3.23)
        for j in range(13):
            z = z0 + 2.5 + j * (length - 5) / 12
            B("tnmetal", sign * 2.41, z, floor + 3.54, 0.32, 2.09, 0.10)
            B("tnlight", sign * 2.41, z, floor + 3.513, 0.249, 1.99, 0.039)
    for u in range(-3, 4):
        B("tread", u, zm, floor, 0.021, length, 0.007)
    for j in range(int(length)):
        B("tread", 0, z0 + j, floor, width, 0.02, 0.009)
    for start, sg in [(zn, 1), (zs, -1)]:
        for j in range(n):
            a, b = j * 0.5 + (2 if j >= 16 else 0), (j + 1) * 0.5 + (2 if j >= 15 else 0)
            z = start + sg * (a + b) / 2
            y = top - (j + 1) * rise
            B("tnpave", 0, z, y - 0.32, width + 0.06, b - a + 0.005, 0.32)
            B("tnsole", 0, start + sg * a, y - 0.023, width, 0.061, 0.03)
            for sd in (-1, 1):
                B("tnwall", sd * (w + 0.085), z, y - 0.38, 0.27, b - a + 0.006, top - y + 1.13)
                if j % 2 == 0:
                    B("tnrail", sd * 3.65, z, y, 0.06, 0.06, 1.05)
                for dy in (0.6, 1.01):

                    def edge(v, y1):
                        return (X + sd * 3.65, y1 + dy, start + sg * v)

                    face(
                        "tnrail",
                        edge(a, y + rise),
                        edge(b, y),
                        edge(b, y + 0.084),
                        edge(a, y + rise + 0.084),
                    )
        B(
            "tnwall",
            0,
            start + sg * (run + 0.25),
            floor + 3.69,
            width + 0.5,
            0.63,
            top - floor - 3.15,
        )

        def roof(t):
            return 3.83 - 2.91 * (t / 18) ** 2.25

        def R(u, t, dh=0):
            return (X + u, top + roof(t) + dh, start + sg * t)

        for sd in (-1, 1):
            B("stonebase", sd * 4.02, start + sg * 9, top + 0.69, 0.51, 18.2, 0.15)
            B("ivory", sd * 4.17, start, top - 0.06, 0.63, 0.74, 0.82)
            for j in range(7):
                t = 0.11 + 2.955 * j
                B("tnmetal", sd * 4.02, start + sg * t, top + 0.71, 0.17, 0.17, roof(t) - 0.62)
        for i in range(9):
            B("tnmetal", 0, start + sg * 2.25 * i, top + roof(i * 2.25) - 0.12, 8.37, 0.14, 0.198)
        for i in range(36):
            t = i * 0.5
            face("tnglass", R(-4.1, t), R(4.1, t), R(4.1, t + 0.5), R(-4.1, t + 0.5))
            for u in (-4.02, -2, 0, 2, 4.02):
                for dh in (-0.135, 0.078):
                    face(
                        "tnmetal",
                        R(u - 0.058, t, dh),
                        R(u + 0.058, t, dh),
                        R(u + 0.058, t + 0.5, dh),
                        R(u - 0.058, t + 0.5, dh),
                    )
                for du in (-0.058, 0.058):
                    face(
                        "tnmetal",
                        R(u + du, t, -0.135),
                        R(u + du, t, 0.078),
                        R(u + du, t + 0.5, 0.078),
                        R(u + du, t + 0.5, -0.135),
                    )
    sq = Polygon(oid(1350866714)).buffer(-0.6)
    for r0 in (7.7, 10.6, 18.3, 27.9, 34.1):
        arc0 = (
            sh.Point(376, -207).buffer(r0, quad_segs=64).exterior.intersection(sq).difference(poly)
        )
        for l in sh.get_parts(arc0):
            if l.length > 0.1:
                strip("column", list(l.coords), 0.49, 0.197, 0.85)
    for px, pz in [
        (339, -220),
        (366, -234),
        (376, -231),
        (382, -229),
        (364, -308),
        (332, -319),
        (336, -338),
    ]:
        y = H(px, pz)
        disk("tnmetal", px, pz, y, 0.13, 4.21, 10)
        disk("slate", px, pz, y, 0.24, 0.63, 10)
        for u in (-0.59, 0, 0.59):
            box("tnmetal", px + u * 0.5, pz, y + 3.98, 0.09 + abs(u), 0.11, 0.11)
            disk("tnmetal", px + u, pz, y + 3.99, 0.068, 0.33 + (0.36 if not u else 0), 10)
            for j in range(-4, 5):
                disk(
                    "glow",
                    px + u,
                    pz,
                    y + 4.54 + 0.061 * j + (0.36 if not u else 0),
                    0.29 * sqrt(1 - (j / 4.55) ** 2),
                    0.064,
                    12,
                )
    # Paint crosswalks on either side of the main intersection.
    for i in range(29):
        z = -292.8 + i * 0.89
        strip("chalk", [(403.25, z), (408.85, z - 0.49)], 0.42, 0.193, 0.5)
    for i in range(22):
        x = 430 + i * 0.89
        strip("chalk", [(x, -262), (x + 0.61, -256.7)], 0.47, 0.183, 0.5)


_passage5()
