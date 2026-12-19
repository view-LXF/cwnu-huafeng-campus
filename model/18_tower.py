# Huafeng · Bell and Drum Tower, in the same local metre frame as the campus.
# Source for the base position and azimuth: OSM way 1350866719.
# Open colonnades, deep eaves and ochre glazed roofs are interpreted from
# the school panorama and the admissions photographs. Dimensions estimated.
def _huafeng_tower():
    plan = buildings["1350866719"][0]
    X, Z = plan.centroid.coords[0]
    line0, line1 = list(plan.exterior.coords)[:2]
    angle = atan2(line1[1] - line0[1], line1[0] - line0[0])
    y0 = max(H(*p) for p in rect(X, Z, 13.3, 13.3, angle)) + 0.23
    base = local(X, Z, angle, y0)
    # Retain the downhill side to grade. The hill rises 3m across this site.
    base("slate", 0, 0, -5.20, 13.05, 13.05, 5.05)
    base("curb", 0, 0, -0.38, 13.40, 13.40, 0.26)
    base("stone", 0, 0, -0.12, 13.56, 13.56, 0.13)
    avoid.append(Polygon(rect(X, Z, 15.8, 15.8, angle)))
    # All four sides share a three-bay rhythm and stepped granite railing.
    floors = [(0.02, 4.52, 4.31, 5.46), (5.29, 9.66, 4.07, 5.22), (10.48, 14.52, 3.86, 4.98)]
    for f, (deck, lintel, c, r) in enumerate(floors):
        base("column", 0, 0, deck - 0.44, 2 * r - 0.14, 2 * r - 0.14, 0.30)
        base("ivory", 0, 0, deck - 0.16, 2 * r + 0.16, 2 * r + 0.16, 0.17)
        if f < 2:
            # Inner concrete return behind the passage. Leave all outer bays open.
            base("sand", 0, 0, deck, 3.70, 3.70, 4.52)
        else:
            # Keep an open view through the upper storey.
            base("bronze", 0, 0, lintel - 0.43, 3.75, 0.26, 0.30)
        for side in range(4):
            a = angle + side * pi / 2
            P = lambda u, v: uv(X, Z, a, u, v)
            B = local(X, Z, a, y0)
            if f < 2:
                B("dark", 0, 1.88, deck + 0.04, 1.12, 0.09, 2.4)
                for dx in (-0.57, 0, 0.57):
                    B("bronze", dx, 1.96, deck, 0.07, 0.10, 2.51)
                B("bronze", 0, 1.95, deck + 2.4, 1.25, 0.10, 0.12)
            # Upper/lower tie beams, soffit and spaced purlins.
            B("bronze", 0, c, lintel - 0.26, 2 * c + 0.52, 0.48, 0.30)
            B("column", 0, c + 0.24, lintel - 0.24, 2 * c + 0.66, 0.16, 0.10)
            B("sand", 0, c, lintel - 0.06, 2 * c + 0.94, 0.57, 0.13)
            B("bronze", 0, c + 0.72, lintel + 0.21, 2 * c + 1.92, 0.21, 0.24)
            B("column", 0, c + 1.27, lintel + 0.13, 2 * c + 2.91, 0.18, 0.18)
            for i in range(20):
                B("bronze", (i - 9.5) * (c + 1.38) / 10, c + 0.91, lintel + 0.28, 0.102, 1.81, 0.17)
            for i in range(3):
                u = -c + i * 2 * c / 3
                x, z = P(u, c)
                for mat_, radius, dy_, ht_ in [
                    ("curb", 0.29, 0.01, 0.13),
                    ("sand", 0.26, 0.14, 0.12),
                    ("column", 0.178, 0.26, lintel - deck - 0.38),
                    ("bronze", 0.223, lintel - deck - 0.57, 0.115),
                    ("gold", 0.188, lintel - deck - 0.66, 0.045),
                ]:
                    disk(mat_, x, z, y0 + deck + dy_, radius, ht_, 10)
                # Bracket corbels beneath each of the four eaves.
                for j in range(3):
                    B(
                        "bronze" if j < 2 else "column",
                        u,
                        c + 0.19 * j,
                        lintel - 0.53 + 0.15 * j,
                        0.47 + 0.28 * j,
                        0.51 + 0.29 * j,
                        0.16,
                    )
            for j in range(7):
                q = -r + 0.13 + (2 * r - 0.26) * j / 6
                if j != 6:
                    B("ivory", q, r, deck, 0.14, 0.14, 0.98)
                    B("sand", q, r, deck + 0.95, 0.20, 0.20, 0.062)
                if j == 6 or (f == 0 and side == 1 and j in [2, 3]):
                    continue
                w = (2 * r - 0.26) / 6
                for dh, dep, th in [(0.07, 0.16, 0.11), (0.68, 0.11, 0.075), (0.88, 0.16, 0.112)]:
                    B("ivory", q + w / 2, r, deck + dh, w, dep, th)
                for v in [1, 2, 3]:
                    B("ivory", q + w * v / 4, r, deck + 0.15, 0.076, 0.09, 0.74)
    # The lower two roofs terminate against the overlying floor. The
    # shallower upper cornice is followed by the four sloping crown faces.
    for k, (edge, radius, core, rise, upturn, steps) in enumerate(
        [
            (4.76, 7.16, 4.87, 0.61, 0.48, 5),
            (9.88, 6.94, 4.60, 0.69, 0.45, 5),
            (14.82, 6.75, 4.36, 0.88, 0.40, 5),
            (16.38, 6.99, 0.17, 3.04, 0.50, 11),
        ]
    ):
        if k == 3:
            base("bronze", 0, 0, 15.31, 8.77, 8.77, 1.48)
            base("column", 0, 0, 15.71, 9.81, 9.81, 0.20)
            base("bronze", 0, 0, 15.94, 10.87, 10.87, 0.25)
        for side in range(4):
            a = angle + side * pi / 2

            def roofpt(u, t, delta=0):
                v = core + (radius - core) * t
                lift = rise * (1 - t) ** 1.45 + upturn * abs(u) ** 4 * t**3
                return pt(uv(X, Z, a, u * v, v), y0 + edge + lift + delta)

            # Ribbed ceramic pan-and-cover tiles and curved line of drip ends.
            bays = round(2 * radius / 0.238)
            for j in range(bays):
                u = -1 + 2 * j / bays
                v = -1 + 2 * (j + 1) / bays
                m = (u + v) * 0.5
                for i in range(steps):
                    t0 = i / steps
                    t1 = (i + 1) / steps
                    # Slightly crowned tile runs catch glancing sunlight.
                    crest0 = 0.05 * min(1.0, (core + (radius - core) * t0) / 3.1)
                    crest1 = 0.05 * min(1.0, (core + (radius - core) * t1) / 3.1)
                    face(
                        "sun",
                        roofpt(u, t0),
                        roofpt(m, t0, crest0),
                        roofpt(m, t1, crest1),
                        roofpt(u, t1),
                    )
                    face(
                        "sun",
                        roofpt(m, t0, crest0),
                        roofpt(v, t0),
                        roofpt(v, t1),
                        roofpt(m, t1, crest1),
                    )
                face("gold", roofpt(u, 1, -0.14), roofpt(v, 1, -0.14), roofpt(v, 1), roofpt(u, 1))
                tri("gold", roofpt(u, 1), roofpt(v, 1), roofpt(m, 1, 0.052))
                face(
                    "bronze",
                    roofpt(u, 1, -0.255),
                    roofpt(v, 1, -0.255),
                    roofpt(v, 1, -0.14),
                    roofpt(u, 1, -0.14),
                )
            for i in range(19):
                u = -1 + 2 * i / 19
                v = -1 + 2 * (i + 1) / 19
                for j in range(steps):
                    t = j / steps
                    t1 = (j + 1) / steps
                    face(
                        "bronze",
                        roofpt(u, t1, -0.25),
                        roofpt(v, t1, -0.25),
                        roofpt(v, t, -0.25),
                        roofpt(u, t, -0.25),
                    )
            # Hip roll and crest, individual mitred ridge runs.
            for i in range(steps):
                t0 = i / steps
                t1 = (i + 1) / steps

                def ridge(t, offset, dy):
                    p = roofpt(1, t, dy)
                    x, z = uv(p[0], p[2], a, offset, -offset)
                    return (x, p[1], z)

                for d in [-1, 1]:
                    face(
                        "gold",
                        ridge(t0, 0.093 * d, 0.017),
                        ridge(t1, 0.093 * d, 0.017),
                        ridge(t1, 0.061 * d, 0.164),
                        ridge(t0, 0.061 * d, 0.164),
                    )
                    face(
                        "sun",
                        ridge(t0, 0.061 * d, 0.164),
                        ridge(t1, 0.061 * d, 0.164),
                        ridge(t1, 0, 0.203),
                        ridge(t0, 0, 0.203),
                    )
            cp = roofpt(1, 1, 0.12)
            disk("gold", cp[0], cp[2], cp[1], 0.134, 0.175, 8)
            disk("bronze", cp[0], cp[2], cp[1] + 0.173, 0.058, 0.12, 8)
    # Short finial with tapering collar above the four hips.
    for dy, rad, ht in [
        (0, 0.37, 0.15),
        (0.15, 0.26, 0.20),
        (0.35, 0.14, 0.41),
        (0.76, 0.21, 0.12),
        (0.88, 0.135, 0.13),
        (1.01, 0.058, 0.49),
    ]:
        disk("gold", X, Z, y0 + 19.42 + dy, rad, ht, 16)


_huafeng_tower()
del _huafeng_tower
