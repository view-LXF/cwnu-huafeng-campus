def rental13():
    key = "551178471"
    specs = [(607.8, 334, 1.02), (557, 372, -0.607), (494, 360.66, -0.213)]
    extra_palette.update(
        rcShell="dfded6",
        rcOchre="c59f87",
        rcCoffee="544642",
        rcMetal="666568",
        rcBand="c4bbb0",
        rcBlank="b5aca1",
        rcTile="837973",
        rcRoof="888a86",
    )
    v0 = {m: len(q) for m, q in mesh.items()}
    figures = []
    for I, (x, z, a) in enumerate(specs):
        y = H(x, z) + 0.04
        B = local(x, z, a, y)

        def C(u, v):
            return uv(x, z, a, u, v)

        # Sightline from 13 gongyu. Allow for a partly blind end wall on the eastern tower.
        n = 20
        pitch = 2.968
        top = 3.76 + (n - 1) * pitch
        pg = Polygon(rect(x, z, 33.84, 16.1, a))
        data["blocks"].append(clean(pg.exterior.coords))
        figures.append(
            dict(center=[x, z], outline=clean(pg.exterior.coords), base=y, top=y + top, angle=a)
        )
        avoid.append(pg.buffer(1.25))
        B("rcTile", 0, 0, -3, 33, 14.4, 6.71)
        B("rcShell", 0, 0, 3.71, 32.99, 14.39, top - 3.71)
        B("rcBand", 0, 0, 3.52, 33.53, 15.91, 0.35)
        B("rcShell", 0, 0, top, 33.51, 15.81, 0.69)
        B("rcRoof", 0, 0, top + 0.69, 32.78, 15.09, 0.097)
        for sg in (-1, 1):
            B("rcBlank", sg * 8.16, -0.61, top + 0.71, 6.48, 5.8, 3.04)
            B("rcShell", sg * 8.16, -0.61, top + 3.75, 6.86, 6.18, 0.28)
            for k in range(4):
                B("rcMetal", sg * 8.16, 2.34, top + 1.81 + k * 0.22, 3.55, 0.15, 0.117)
            B("rcCoffee", 0, sg * 7.216, 0.18, 4.62, 0.131, 3.058)
            B("glass", 0, sg * 7.3, 0.21, 3.32, 0.085, 2.703)
            B("rcMetal", 0, sg * 7.39, 0.21, 0.094, 0.089, 2.722)
            B("rcCoffee", 0, sg * 8.39, 3.14, 6.66, 2.65, 0.27)
            for r in (-1, 1):
                B("rcCoffee", r * 2.85, sg * 8.382, -0.35, 0.303, 0.285, 3.55)
                data["blocks"].append(clean(rect(*C(r * 2.85, sg * 8.382), 0.321, 0.31, a)))
            for i in range(10):
                u = (i - 4.5) * 3.221
                bump = i in (0, 3, 6, 9)
                off = 7.64 if bump else 7.21
                if bump:
                    B("rcShell", u, sg * 7.37, 3.871, 3.0, 0.78, top - 3.89)
                else:
                    B("rcOchre", u, sg * 7.22, 3.87, 3.0, 0.11, top - 3.88)
                if i not in (4, 5):
                    B("jamb", u, sg * 7.22, 0.45, 2.37, 0.15, 2.33)
                    B("dark", u, sg * 7.325, 0.565, 2.19, 0.073, 2.11)
                    for j in (-1, 0, 1):
                        B("rcMetal", u + j * 0.613, sg * 7.396, 0.55, 0.059, 0.08, 2.22)
                for j in range(1, n):
                    f = 3.76 + (j - 1) * pitch
                    b = off + (0.141 if bump else 0.092)
                    sel = (j * j * 17 + i * i * 3 + j * i + I * 11 + sg) % 29
                    col = ["glass", "glass", "dark", "skyglass", "dark", "glass", "jamb"][sel % 7]
                    w = 2.17 if bump else 1.79
                    B("rcCoffee", u, sg * b, f + 0.494, w + 0.21, 0.109, 2.12)
                    B(col, u, sg * (b + 0.06), f + 0.582, w, 0.055, 1.947)
                    if sel < 6:
                        B(
                            "rcBand",
                            u + 0.248 * w,
                            sg * (b + 0.10),
                            f + 0.612,
                            0.443 * w,
                            0.029,
                            1.88,
                        )
                    B("rcMetal", u - 0.083 * w, sg * (b + 0.113), f + 0.564, 0.059, 0.061, 1.976)
                    B("rcMetal", u, sg * (b + 0.128), f + 2.059, w, 0.043, 0.046)
                    if bump:
                        B("rcBand", u, sg * (b + 0.043), f + 0.326, w + 0.455, 0.42, 0.167)
                        B("rcCoffee", u, sg * (b + 0.23), f + 1.113, w + 0.152, 0.056, 0.061)
                        for k in range(6):
                            B(
                                "rcCoffee",
                                u + (k - 2.5) * 0.417,
                                sg * (b + 0.23),
                                f + 0.491,
                                0.029,
                                0.029,
                                0.618,
                            )
                    elif sel < 9:
                        B("ash", u + 0.9, sg * (b + 0.084), f + 0.003, 0.81, 0.22, 0.446)
                        B("rcMetal", u + 0.8, sg * (b + 0.199), f + 0.066, 0.486, 0.029, 0.289)
                B("rcShell", u - 1.47, sg * 7.52, 3.883, 0.218, 0.68, top - 3.85)
            for v in (-5.57, 5.57):
                B("rcBand", sg * 16.492, v, 3.867, 0.289, 2.025, top - 3.91)
                for j in range(1, n):
                    f = 3.76 + (j - 1) * pitch
                    B("jamb", sg * 16.653, v, f + 0.841, 0.134, 1.306, 1.714)
                    B(
                        "dark" if (j + I) % 4 else "glass",
                        sg * 16.732,
                        v,
                        f + 0.901,
                        0.046,
                        1.155,
                        1.57,
                    )
                    B("rcShell", sg * 16.713, v, f + 0.722, 0.391, 1.512, 0.12)
            for v in (-2.6, 2.6):
                B("rcBand", sg * 16.521, v, 3.87, 0.163, 0.29, top - 3.889)
            for v in (-0.643, 0.643):
                for j in range(1, n):
                    B("jamb", sg * 16.511, v, 3.76 + (j - 1) * pitch + 1.13, 0.108, 0.726, 1.055)
        print("rental", I, (x, y, z), top, flush=True)
    park = Polygon(
        [
            (468.8, 368.6),
            (470, 366.8),
            (491.5, 372.95),
            (500.11, 375.9),
            (506.28, 376.1),
            (516.8, 377.4),
            (527.25, 389.87),
            (547, 398.97),
            (559.55, 398.21),
            (566.52, 395.35),
            (609.31, 361.14),
            (626.05, 386.22),
            (601.85, 408.71),
            (573.64, 414.12),
            (532.18, 401.65),
            (483.69, 382.84),
        ]
    )
    keep = sh.union_all(
        [
            LineString(row).buffer(w / 2 + 0.32)
            for row, w, _ in data["roads"]
            if LineString(row).distance(park) < 6
        ]
        + [Polygon(q["outline"]).buffer(0.86) for q in figures]
    )
    for part in sh.get_parts(park.difference(keep).buffer(0)):
        if part.area < 18:
            continue
        drape("road", part, 0.095)
        avoid.append(part)
    for i in range(12):
        p = (575.74 + 2.193 * i, 393.25 - 1.723 * i)
        q = (p[0] + 3.035, p[1] + 3.864)
        if park.difference(keep).contains(LineString([p, q]).buffer(0.08)):
            strip("stripe", [p, q], 0.105, 0.111, 1.0)
    data["rental13"] = figures
    data.setdefault("parts", {})[key] = [
        "李园以南 · 公租房片区",
        {m: [v0.get(m, 0), len(q)] for m, q in mesh.items() if len(q) > v0.get(m, 0)},
    ]


rental13()
