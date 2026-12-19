def _library_site():
    a = 0.675 - pi

    def T(u, v):
        return uv(248.66, -543.10, a, u, v)

    def G(u, v, w, d):
        return Polygon(rect(*T(u, v), w, d, a))

    p = Polygon(oid(551178499))
    # Retain the OSM returns and rectangular rear. Trim only behind the arced
    # facade. Two light courts are resolved separately in the aerial image.
    p = p.difference(G(0, 2, 62.64, 20.2))
    for u in (-20.2, 20.2):
        p = p.difference(G(u, -26.44, 14.55, 21.25))
    assert p.geom_type == "Polygon" and len(p.interiors) == 2 and p.is_valid
    shell(p, "sand", 12.5, 6, 4.1, "ivory")
    L = local(248.66, -543.10, a, 12.5)
    for u in (-20.2, 20.2):
        L("stone", u, -26.44, -0.1, 14.55, 21.25, 0.28)
        L("lawn", u, -26.44, 0.18, 10.8, 17, 0.05)
        for v in (-31.6, -22.12):
            tree(*T(u, v), 5.2, 0, 12.68)
    for side in (-1, 1):
        # Residual straight bay perpendicular to sidewall. Thin ceramic cladding joints.
        for j in range(6):
            for dy in (0.16, 3.61):
                L("stone", side * 37.87, 0.176, 4.1 * j + dy, 11.63, 0.036, 0.023)
    # Width and plinth height estimated from the two entrances flanking the stair.
    drape("stone", G(0, 11.95, 88.4, 27.4), 0.185)
    for u in range(-39, 40, 3):
        strip("curb", [T(u, 4.68), T(u, 25.41)], 0.022, 0.196)
    for v in (7, 10, 13, 16, 19, 22, 25):
        strip("curb", [T(-43.76, v), T(43.76, v)], 0.023, 0.195)
    if not _lib_road_ready:
        _library_drives()
    for sg in (-1, 1):
        for j in range(14):
            # Mirror the scale of the two rows of greenery along the stone balustrades.
            tree(*T(sg * 6.69, 5.09 + j * 0.906), 1.28, 0, 12.54 + 4.06 - j * 0.284)
        for j in range(7):
            u = sg * (13.1 + j * 4.25)
            for d in (-0.5, 0.5):
                L("stone", u + d, 24.5, -0.21, 0.145, 0.145, 0.76)
        for v in (5.45, 16.2, 23.75):
            L("stone", sg * 41.8, v, 0.19, 3.15, 0.68, 0.39)
    # The paved stair and canopy occupy space not captured by the coarse footprint.
    data["blocks"].append(clean(rect(*T(0, 2.98), 12.9, 6.02, a)))
    for sign in (-1, 1):
        data["blocks"].append(
            clean(
                [
                    T(sign * u, v)
                    for u, v in [(6.39, -1), (6.39, 4.61), (15, 3.35), (26, 0.70), (26, -1)]
                ]
            )
        )
    avoid.append(G(0, 13, 90, 27))


_library_site()
xishan_gym()
