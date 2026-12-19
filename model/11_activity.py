def windows(p, q, y, n, pitch, style):
    dx = q[0] - p[0]
    dz = q[1] - p[1]
    L = hypot(dx, dz)
    if L < 2.25:
        return
    a = atan2(dz, dx)
    num = max(1, round(L / (4.55 if style == "rose" else 3.7)))
    w = L / num

    def pane(m, u, v, b, width, r):
        x, z = uv(*p, a, u, -v)
        panel(m, x, z, a, width, y + b, r)

    for j in range(n):
        b = j * pitch
        ht = pitch * 0.52
        if L > 5:
            pane("ivory", L / 2, 0.038, b + 0.02, L, 0.15)
        for i in range(num):
            u = w * (i + 0.5)
            width = w * (0.78 if style != "blue" else 0.86)
            if style == "rose" and n == 10 and j == 8:
                width *= 0.48
            pane("frame", u, 0.052, b + 0.86, width + 0.15, ht + 0.21)
            pane(
                random.choice(["glass", "glass", "skyglass", "dark", "glass"]),
                u,
                0.075,
                b + 0.95,
                width,
                ht,
            )
            pane("frame", u, 0.09, b + 0.95 + ht * 0.72, width, 0.075)
            for r in [-0.25, 0, 0.25] if style == "rose" else [0]:
                pane("frame", u + w * r * 0.78, 0.094, b + 0.93, 0.064, ht + 0.04)
            if style == "rose" and R() < 0.35:
                pane("dark", u - width * 0.34, 0.11, b + 0.96, width * 0.19, ht * 0.66)
            if style in ["rose", "blue"] and n == 7 and j > 0 and R() < 0.46:
                x, z = uv(*p, a, u + width * 0.31, -0.24)
                box("AC", x, z, y + b + 0.22, 0.81, 0.42, 0.53, a)
                pane("slate", u + width * 0.31, 0.466, b + 0.3, 0.54, 0.35)


_raised10 = {
    "1349747271": ("1349747269", 5),
    "1350866725": ("1350866721", 6),
    "1412385692": ("1412385690", 2),
}
_base10 = {a: k for k, (a, l) in _raised10.items()}


def activity10(k, pg):
    # The rotunda and the curved two-floor wing share the folded building's datum.
    parent = buildings["1412385711"][0]
    b = H(*parent.centroid.coords[0])
    p = sh.orient_polygons(pg)
    o = p.centroid.coords[0]
    rot = k == "1412385710"
    top = b + (12.86 if rot else 7.7)
    cap("sc9Pearl" if rot else "sc9Weather", p, top)
    strip10 = pg.difference(pg.buffer(-0.46))
    cap("sc9Weather" if rot else "sc9Stone", strip10, top + 0.034)
    for i, (u, v) in enumerate(zip(p.exterior.coords, p.exterior.coords[1:])):
        L = math.dist(u, v)
        a = atan2(v[1] - u[1], v[0] - u[0])
        if L < 0.08:
            continue
        if parent.buffer(0.016).covers(LineString([u, v])):
            if rot:
                wall("sc9Stone", u, v, b + 11.55, top)
            continue
        B = local(*u, a, b)
        if not rot:
            wall("sc9Pearl", u, v, b - 2, top + 0.4)
            for j in range(2):
                qty = max(1, round(L / 3.8))
                for f in range(qty):
                    w = L / qty
                    mid = (f + 0.5) * w
                    B("sc9Graphite", mid, -0.046, 1.02 + j * 3.85, w * 0.65, 0.12, 1.83)
                    B("glass", mid, -0.118, 1.1 + j * 3.85, w * 0.65 - 0.15, 0.048, 1.67)
                    B("ivory", mid, -0.141, 0.938 + j * 3.85, w * 0.65 + 0.12, 0.33, 0.095)
                    B("steel", mid, -0.16, 1.06 + j * 3.85, 0.053, 0.058, 1.71)
            B("sc9Stone", L / 2, 0, 8.10, L, 0.31, 0.144)
            continue
        wall("sc9Graphite", u, v, b - 2, b + 0.46)
        wall("sc9Shadow", u, v, b + 0.46, top + 0.44)
        B("sc9Stone", L * 0.5, -0.064, 0.29, L, 0.29, 0.25)
        q = max(1, round(L / 1.44))
        w = L / q
        for j in range(3):
            h = j * 4.15 + 0.45
            B("sc9Pearl", L * 0.5, -0.123, h, L + 0.056, 0.36, 0.43)
            B("ivory", L * 0.5, -0.17, h + 0.01, L + 0.052, 0.38, 0.073)
            B("sc9Moss", L * 0.5, -0.101, h + 0.45, L, 0.18, 0.61)
            for f in range(q):
                x = (f + 0.5) * w
                m = ("sc9Moss", "tjbGlaze", "sc9Blue", "tjbGlaze")[(f + i + 2 * j) % 4]
                panel(m, *uv(*u, a, x, -0.154), a, w - 0.041, b + h + 1.07, 3.041)
                B("frame", x - w / 2, -0.175, h + 0.45, 0.055, 0.104, 3.67)
                B("sc9Graphite", x, -0.173, h + 3.12, w, 0.066, 0.067)
                if (11 * i + f + j) % 7 == 1:
                    B("skyglass", x, -0.179, h + 3.2, w - 0.08, 0.042, 0.86)
        B("sc9Graphite", L * 0.5, -0.076, 12.71, L + 0.055, 0.34, 0.54)
        B("sc9Pearl", L * 0.5, 0, 13.26, L + 0.072, 0.49, 0.22)
    if not rot:
        return

    # Thin steel lattice on a circular three-chord roof crown.
    def at10(i, r):
        t = 2 * pi * i / 64
        return o[0] + r * cos(t), o[1] + r * sin(t)

    for i in range(64):
        for r, h, w in [
            (18.1, 0.41, 0.21),
            (21.43, 0.41, 0.21),
            (18.1, 1.48, 0.125),
            (21.43, 1.48, 0.125),
            (19.7, 1.48, 0.093),
        ]:
            beam("sc9Pearl", at10(i, r), at10(i + 1, r), top + h, w, w)
        for r in (18.1, 21.43):
            box("sc9Stone", *at10(i, r), top, 0.174, 0.174, 1.48)
        beam("ivory", at10(i, 18.1), at10(i, 21.43), top + 1.48, 0.133, 0.132)
        beam("sc9Pearl", at10(i, 18.1), at10(i + 1, 21.43), top + 1.47, 0.122, 0.124)
        if i % 2 == 0:
            beam("sc9Stone", at10(i, 3), at10(i, 17.95), top + 0.014, 0.041, 0.025)
    disk("sc9Stone", *o, top + 0.009, 3.02, 0.034, 36)
    disk("sc9Pearl", *o, top + 0.045, 2.9, 0.031, 36)


def raised10(k, p, style):
    parent, n0 = _raised10[k]
    lower = buildings[parent][0]
    assert lower.buffer(0.02).covers(p)
    base = H(*lower.centroid.coords[0]) + 3.85 * n0
    roof = base + 3.85
    m = {"1349747271": "ivory", "1350866725": "mint", "1412385692": "mint"}[k]
    cap("roof", p, roof)
    ring10 = sh.orient_polygons(p).exterior
    for a0, b0 in zip(ring10.coords, ring10.coords[1:]):
        L = math.dist(a0, b0)
        if L < 0.01:
            continue
        ang = atan2(b0[1] - a0[1], b0[0] - a0[0])
        F = local(*a0, ang, base)
        wall(m, a0, b0, base, roof + 0.47)
        F("ivory", L * 0.5, 0, 4.28, L, 0.29, 0.151)
        F("lead", L * 0.5, -0.105, 4.15, L, 0.13, 0.061)
        if L < 2.4:
            continue
        F("riser", L * 0.5, -0.11, 3.61, L, 0.26, 0.155)
        for i in range(round(L / 3.8)):
            w = L / round(L / 3.8)
            u = (i + 0.5) * w
            F("frame", u, -0.067, 0.861, w * 0.765, 0.146, 2.185)
            panel(
                "skyglass" if i % 5 == 2 else "glass",
                *uv(*a0, ang, u, -0.154),
                ang,
                w * 0.765 - 0.153,
                base + 0.95,
                1.99,
            )
            F("frame", u, -0.167, 2.37, w * 0.765, 0.052, 0.056)
            F("frame", u, -0.163, 0.93, 0.052, 0.049, 2.07)
            F("ivory", u, -0.114, 0.78, w * 0.76 + 0.08, 0.32, 0.096)


def shell(p, m, y, n, pitch, style, roof="roof"):
    p = sh.orient_polygons(p)
    top = y + n * pitch
    upper10 = buildings[_base10[k]][0] if k in _base10 else None
    cap(roof, p if upper10 is None else p.difference(upper10), top)
    for path in [p.exterior, *p.interiors]:
        for a, b in zip(path.coords, path.coords[1:]):
            wall(m, a, b, y - 2, top + 0.48)
            beam("ivory", a, b, top + 0.4, 0.28, 0.16)
            if style:
                windows(a, b, y, n, pitch, style)
    if p.area > 700 and k not in _xdorm:
        for j in range(min(12, int(p.area / 340))):
            a, b, c, d = p.bounds
            x = a + R() * (c - a)
            z = b + R() * (d - b)
            if (
                upper10 is None or not upper10.intersects(sh.box(x - 2, z - 2, x + 2, z + 2))
            ) and p.contains(sh.box(x - 2, z - 2, x + 2, z + 2)):
                box("AC", x, z, top, 2.8, 1.65, 1.3)
                disk("slate", x, z, top + 1.3, 0.58, 0.14, 10)


skip = [
    "1349747311",
    "551178488",
    "1350866719",
    "228941785",
    "551178499",
    "1412377391",
    "1412377392",
    "1412377393",
    "1412377394",
]
