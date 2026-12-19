import os

sign_file = Path("data/signs.json")
signs = json.loads(sign_file.read_text("utf8")) if sign_file.exists() else {}


def _make_sign(txt):
    out = []
    import cv2

    font = ImageFont.truetype(os.environ.get("CWNU_FONT", "simkai.ttf"), 110)
    for idx, ch in enumerate(txt):
        img = Image.new("L", (140, 140))
        dr = ImageDraw.Draw(img)
        dr.text((70, 65), ch, font=font, fill=255, anchor="mm")
        contours, hr = cv2.findContours(np.array(img), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        for j, cs in enumerate(contours):
            if hr[0, j, 3] >= 0:
                continue

            def pts(c):
                return cv2.approxPolyDP(c, 0.85, True).reshape(-1, 2)

            if len(pts(cs)) < 3:
                continue
            poly = Polygon(
                pts(cs),
                [pts(d) for k, d in enumerate(contours) if hr[0, k, 3] == j and len(pts(d)) > 2],
            ).buffer(0)
            for f in sh.constrained_delaunay_triangles(poly).geoms:
                out.append([idx, *[v for pair in list(f.exterior.coords)[:3] for v in pair]])
    return out


def lettering(txt, m, x, z, a, y, size, space, vertical=False):
    # 单块铭牌的平面三角形，按原字距贴到相应立面，无需安装原字体。
    if txt not in signs:
        signs[txt] = _make_sign(txt)
    for idx, i, j, k, l, o, p in signs[txt]:
        s = (idx - (len(txt) - 1) / 2) * space

        def vertex(i, j):
            return pt(
                uv(x, z, a, (i - 70) * size / 110 + (0 if vertical else s), 0),
                y + (70 - j) * size / 110 - (s if vertical else 0),
            )

        tri(m, vertex(i, j), vertex(k, l), vertex(o, p))


extra_palette.update(
    t13Stone="b5b1a6",
    t13Tile="bfbcb4",
    t13Light="f3f4e9",
    t13Wall="f2ede2",
    t13Ceil="f2f2ee",
    tj12Sea="557579",
    tj12Shade="555c5c",
    tj12Dark="363d40",
    tj12Panel="eee6ca",
    tj12Bone="e3e3df",
    tj12Frame="bbbcb8",
    tj12Grey="879391",
    tj12Dust="a79585",
    tj12Blue="70b4d5",
    tj12Slate="65879b",
    tj12Tan="c18d61",
    tj12Zinc="c0c6c3",
    tj12Roof="a39a8d",
    tj12Mud="81786c",
    tj12Vent="414649",
)
