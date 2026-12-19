for k, (p, t) in buildings.items():
    if k == "551178471":
        continue
    x, z = p.centroid.coords[0]
    y = H(x, z)
    nm = t.get("name", "")
    n = int(t.get("building:levels", 7 if "公寓" in nm else 5))
    if k not in ("551178488", "228941785", "1349741928") and k not in _xbridges:
        data["blocks"].append(clean(p.exterior.coords))
    nm = {
        "551178472": "13公寓",
        "1350180878": "二公寓（按校图推定）",
        "1349741911": "20公寓（编号待核）",
        "1349741912": "21公寓（编号待核）",
        "1412377390": "第三学生食堂（新食堂，尺寸推估）",
    }.get(k, nm)
    if k in _tjb_ids:
        nm = _tjb_ids[k]
        n = {"进德楼": 4, "修业楼": 4, "宁静楼": 6, "致远楼": 5}[nm]
        nm += (
            " · 田家炳 " + {"进德楼": "D", "修业楼": "C", "宁静楼": "B", "致远楼": "A"}[nm] + " 栋"
        )
    if k in _sc9:
        nm = _sc9[k]
        n = 3 if k == "1349741915" else 5
    ident10 = {
        "1349741928": "西山灯光球场 · 东侧有顶球场（推定）",
        "1349747268": "办公大楼西南翼",
        "1349747270": "办公大楼东北翼",
        "1349747271": "办公大楼中央高区",
        "1350180903": "宁静楼—修业楼西连廊",
        "1350180904": "修业楼—进德楼连廊",
        "1350180905": "致远楼—宁静楼连廊",
        "1412385696": "宁静楼—修业楼东连廊",
        "1350866725": "文科楼西段高区",
        "1354345691": "音乐楼东南翼",
        "1412377391": "朝阳门西内柱",
        "1412377392": "朝阳门西外侧",
        "1412377393": "朝阳门东内柱",
        "1412377394": "朝阳门东外侧",
        "1412377406": "美术楼与音乐楼连接段",
        "1412385698": "教师公寓西区 · 南排东侧",
        "1412385699": "教师公寓西区 · 南排西侧",
        "1412385700": "教师公寓西区 · 西列中段",
        "1412385701": "教师公寓西区 · 南排东侧偏北",
        "1412385702": "教师公寓西区 · 西列北端",
        "1412385703": "教师公寓西区 · 东列南段",
        "1412385704": "教师公寓西区 · 东列中南段",
        "1412385705": "教师公寓西区 · 东列中北段",
        "1412385706": "教师公寓西区 · 东列北段",
        "1412385707": "教师公寓西区 · 北缘西段",
        "1412385708": "教师公寓西区 · 北缘东段北排",
        "1412385709": "教师公寓西区 · 北缘东段南排",
        "1412385710": "教职工活动中心西侧圆厅",
        "1412385711": "教职工活动中心主体",
        "1412385712": "教职工活动中心南侧弧翼",
        "1412385713": "教师公寓北区 · 东列南端",
        "1412385714": "教师公寓北区 · 东列中南段",
        "1412385715": "教师公寓北区 · 东列中段",
        "1412385716": "教师公寓北区 · 东列中北段",
        "1412385717": "教师公寓北区 · 中列南段",
        "1412385718": "教师公寓北区 · 中列北段",
        "1412385719": "教师公寓北区 · 东列北端",
        "1412385720": "教师公寓北区 · 西列南段",
        "1412385721": "教师公寓北区 · 西列北段",
        "1412385722": "教师公寓北区 · 西端斜列",
    }.get(k, nm)
    ident10 = {
        "1412385690": "宏博广场阶梯旁弧形台座",
        "1412385691": "生物楼南侧连桥楼",
        "1412385692": "宏博广场上层白廊",
    }.get(k, ident10)
    if ident10:
        data["names"].append([ident10, round(x), round(z), n, k])
    if k in skip or k == "1412385697":
        continue
    _limits = {m: len(v) for m, v in mesh.items()}
    style = (
        "rose"
        if x > 317 and z < -505
        else "blue"
        if z > 138 or k in ["551178469", "1349741914", "1412385689", "1350866721", "19323481"]
        else "ivory"
    )
    if p.area < 130:
        style = "stone"
        n = min(n, 2)
    if k in ["18526502", "18526503"]:
        y = 14.4
        style = "rose"
        _prev = {m: len(pts) for m, pts in mesh.items()}
    sm = style
    if k in [
        "1350180899",
        "1350180900",
        "1350180901",
        "1350180902",
        "1350180903",
        "1350180904",
        "1350180905",
        "19323339",
    ]:
        sm = "ecru"
    elif k in ["1412385689", "1350866721", "1412385691", "19323481", "551178469", "1349741914"]:
        sm = "mint"
    elif z > 138 and n >= 6:
        sm = "dorm"
    elif style == "ivory" and int(k) % 2:
        sm = "plaster"
    if k == "551178470":
        sm = "liyuan"
    if k in _tjb_ids or k in _xbridges:
        _tjb_build(k, p, 10.25)
    elif k == "1349741914":
        _tjb_build(k, p, y)
    elif k in ("1412385710", "1412385712"):
        activity10(k, p)
    elif k in ("1412385692", "1412385690"):
        stair11(k, p)
    elif k in _raised10:
        raised10(k, p, style)
    elif k == "1349741928":
        xishan_stand(p, y)
    elif k == "1412363732":
        low12(p, y)
    elif k == "19323481":
        xishan_museum(p, y)
    elif k in ("1412364014", "1412364015"):
        red9(k, p, y)
    elif k == "1412377390":
        meal_third(p, y)
    elif k == "551178470":
        meal_li(p, y)
    elif k == "19323339":
        training_v2(p, y)
    else:
        shell(
            p, sm, y, n, 3.15 if n == 7 else 3.85, style, "zinc" if z > 131 and n >= 6 else "roof"
        )
    if k in ["18526502", "18526503"]:
        for _m, _verts in mesh.items():
            del _verts[_prev.get(_m, 0) :]
    if k == "1412363724":
        for i in range(12):
            disk("frame", x, z, y + 7.7 + i * 0.36, sqrt(4.6**2 - (i * 0.36) ** 2), 0.42)
    if k not in ["18526502", "18526503"]:
        if k == "1412385691":
            stair11(k, p)
        if (
            k not in ("1412385710", "1412385712", "1412385690")
            and k not in _raised10
            and k not in _tjb_ids
            and k not in _xbridges
            and k
            not in (
                "1349741914",
                "551178470",
                "1412377390",
                "1412364014",
                "1412364015",
                "19323339",
                "1349741928",
                "19323481",
                "1412363732",
            )
        ):
            detail(k, p, y, n, style, nm)
        if 1349741923 <= int(k) <= 1349741927:
            for _m, _verts in mesh.items():
                del _verts[_limits.get(_m, 0) :]
            villa8(k, p, y)
        if k in _xdorm:
            for _m, _verts in mesh.items():
                del _verts[_limits.get(_m, 0) :]
            _dorm7(k, p, y, n)

        if k in _sc9:
            for _k9, _v9 in mesh.items():
                del _v9[_limits.get(_k9, 0) :]
            science9(k)
        data.setdefault("parts", {})[k] = [
            ident10 or "建筑",
            {m: [_limits.get(m, 0), len(v)] for m, v in mesh.items() if len(v) > _limits.get(m, 0)},
        ]
print("landmarks", flush=True)
B = local(384.5, -627.6, axis, 14.4)


def slab(m, u, v, y, w, t):
    panel(m, *axispt(u, v), axis, w, 14.4 + y, t)


B("rose", 0, -12.93, -1, 58, 24.34, 35.7)
B("ivory", 0, -12.93, 30.8, 58.1, 24.44, 4.2)
B("slate", 0, -13, 34.8, 56, 20, 2.47)
for side in [-1, 1]:
    _prev = {m: len(pts) for m, pts in mesh.items()}
    for j in range(9):
        b = j * 3.85
        B("ivory", side * 16, 0, b, 26, 0.32, 0.19)
        for i in range(4):
            if j < 4 and i < 2:
                continue
            u = side * (5.98 + i * 6.4)
            w = 5.85
            if j == 8:
                for sg in [-1, 1]:
                    slab("frame", u + sg * 1.43, 0.066, b + 0.67, 1.36, 2.4)
                    slab("glass", u + sg * 1.43, 0.096, b + 0.78, 1.1, 2.15)
            else:
                slab("frame", u, 0.05, b + 0.58, w, 2.55)
                for l in range(6):
                    p = u + (l - 2.5) * 0.945
                    slab(
                        random.choice(["glass", "glass", "skyglass", "dark"]),
                        p,
                        0.07,
                        b + 0.69,
                        0.849,
                        2.31,
                    )
                    if R() < 0.15:
                        slab("dark", p, 0.08, b + 0.7, 0.82, 1.57)
                slab("frame", u, 0.091, b + 2.36, w, 0.09)
                B("ivory", u, 0.14, b + 0.49, w + 0.19, 0.34, 0.12)
    for _m, _verts in mesh.items():
        del _verts[_prev.get(_m, 0) :]
    for a, c in [(0, 6), (6, 30)]:
        p = axispt(side * a, 1.3)
        q = axispt(side * c, 1.3)
        for v in [1.5, -25.8]:
            h1 = 35.7 if a == 0 else 39.2
            h2 = 39.2 if c == 6 else 38.5
            face(
                "ivory",
                pt(axispt(side * a, v), 14.4 + h1),
                pt(axispt(side * c, v), 14.4 + h2),
                pt(axispt(side * c, v), 13.4 + h2),
                pt(axispt(side * a, v), 13.4 + h1),
            )
        face(
            "roof",
            pt(axispt(side * a, 1.5), 14.4 + h1),
            pt(axispt(side * c, 1.5), 14.4 + h2),
            pt(axispt(side * c, -25.8), 14.4 + h2),
            pt(axispt(side * a, -25.8), 14.4 + h1),
        )
    for j in range(5):
        B("ivory", side * (5.7 + j * 5.6), -1, 34.7, 0.65, 1, 3.65)
    windows(
        axispt(side * 29, -12.5 - side * 12.5),
        axispt(side * 29, -12.5 + side * 12.5),
        14.4,
        9,
        3.85,
        "rose",
    )
windows(axispt(-29, -25.1), axispt(29, -25.1), 14.4, 9, 3.85, "rose")


def curtain(B, u, v, b, w, t, n, rows):
    B("skyglass", u, v, b, w, 0.43, t)
    for j in range(n + 1):
        B("steel", u - w / 2 + w * j / n, v + 0.25, b, 0.066, 0.09, t)
    for j in range(rows + 1):
        B("steel", u, v + 0.25, b + t * j / rows, w, 0.09, 0.064)


for i in range(48):

    def gold(j, r, v):
        return pt(axispt(cos(j * pi / 24) * r, v), 52.45 + sin(j * pi / 24) * r)

    tri("sun", gold(0, 0, 2), gold(i, 3.43, 2), gold(i + 1, 3.43, 2))
    face(
        "gold", gold(i, 3.43, 2), gold(i, 3.43, 0.84), gold(i + 1, 3.43, 0.84), gold(i + 1, 3.43, 2)
    )
    for r in [1.05, 2, 3.39]:
        face(
            "bronze",
            gold(i, r, 2.024),
            gold(i, r + 0.033, 2.024),
            gold(i + 1, r + 0.033, 2.024),
            gold(i + 1, r, 2.024),
        )
    if i % 3 == 0:
        tri("bronze", gold(i, 0.35, 2.03), gold(i, 3.43, 2.03), gold(i + 0.12, 3.43, 2.03))
# Axial plaza, granite terraces, flagpoles and planting
plaza = Polygon(
    [axispt(u, v) for u, v in [(-25, 0), (25, 0), (25, 46), (16, 66), (-16, 66), (-25, 46)]]
)
avoid.append(plaza)
for sg in [-1, 1]:
    for j in range(34):
        v = j * 1.36
        tree(*axispt(sg * (24.6 + R() * 2), v), 1.55 + R(), 0)
    for v in [14, 23, 32]:
        x, z = axispt(sg * 18.9, v)
        baseY = H(x, z)
        disk("steel", x, z, baseY, 0.097, 6.9, 10)
        for i in range(8):
            r = 0.4 + i % 2 * 0.36
            dx = r * sin(i * pi / 4)
            dz = r * cos(i * pi / 4)
            disk("steel", x + dx, z + dz, baseY + 5.2, 0.041, 1.58 - r, 7)
            disk("glow", x + dx, z + dz, baseY + 6.71 - r, 0.124, 0.29, 9)
B("stone", 0, 8.4, -0.9, 50, 17, 0.97)
for i in range(21):
    v = 17 + i * 0.55
    b = 14.47 - i * 0.116
    B("tread", 0, v, -3, 49, 0.57, b - 11.4)
    B("curb", 0, v + 0.245, b - 14.4, 49, 0.06, 0.03)
    if i > 5:
        B("flower", 0, v, b - 14.31, 6 + i * 0.18, 0.62, 0.24)
        for t in range(13):
            tree(
                *axispt((R() - 0.5) * (6 + 0.18 * i), v + R() * 0.4), 0.39 + R() * 0.25, 4, b + 0.18
            )
for v in range(29, 261):
    y = 9 + max(0, min(1, (233 - v) / 169)) * 3
    w = 48 if v < 46 else 31 if v < 64 else 18
    B("stone" if v % 7 else "tread", 0, v, y - 15.5, w, 1.015, 1.36)
    if v % 2 == 0:
        for u in range(-8, 9, 4):
            B("curb", u, v, y - 14.18, 0.055, 2, 0.044)
avoid.append(Polygon(rect(*axispt(0, 151), 23, 238, axis)))
for sign in [-1, 1]:
    for v in range(37, 253, 8):
        u = sign * (27 if v < 65 else 13.9)
        tree(*axispt(u, v), 9 + R() * 4, 1 if v % 3 == 0 else 0)
    for v in range(74, 244, 18):
        x, z = axispt(sign * 9.9, v)
        y = H(x, z)
        disk("steel", x, z, y, 0.088, 5.5, 9)
        disk("glow", x, z, y + 5.5, 0.32, 0.48, 12)
        data["lamps"].append([x, y + 5.6, z])
    for v in range(5, 35, 6):
        tree(*axispt(22 * sign, v), 6 + R() * 4, 1)
B("slate", 0, 15, 0.08, 10, 3, 0.7)
for i in [-1, 0, 1]:
    u = i * 2.5
    x, z = axispt(u, 15)
    disk("steel", x, z, 15, 0.077, 18.8 - 0.6 * abs(i), 12)
    if i == 1:
        continue
    for j in range(36):

        def flag(t, dy):
            return pt(
                axispt(u - 4.7 * t, 15 + 1.72 * t + 0.24 * t * sin(11 * t)),
                33.44 - 0.93 * abs(i) - 0.64 * t + 0.14 * sin(10 * t) + dy,
            )

        face(
            "flag" if not i else "flag2",
            flag(j / 36, 0),
            flag((j + 1) / 36, 0),
            flag((j + 1) / 36, -2.66),
            flag(j / 36, -2.66),
        )
    if not i:

        def starcloth(x, y):
            t = -x / 4.7
            return pt(
                axispt(x, 15.024 + 1.72 * t + 0.24 * t * sin(11 * t)),
                33.44 - y - 0.64 * t + 0.14 * sin(10 * t),
            )

        for dx, dy, r in [
            (0.8, 0.75, 0.39),
            (1.46, 0.26, 0.126),
            (1.74, 0.58, 0.126),
            (1.74, 0.94, 0.126),
            (1.47, 1.23, 0.126),
        ]:

            def star(j):
                a = j * pi / 5
                rr = r * (0.4 if j % 2 else 1)
                return starcloth(-dx + sin(a) * rr, dy - cos(a) * rr)

            for j in range(10):
                tri("star", starcloth(-dx, dy), star(j), star(j + 1))
# entrance
for side in [-1, 1]:
    u = side * 15.8
    gx, gz = axispt(u, 265)
    data["blocks"].append(clean(rect(gx, gz, 6, 6, axis)))
x, z = axispt(0, 288)
forecourt = Polygon(
    [axispt(u, v) for u, v in [(-39, 258), (-39, 298), (-25, 310), (25, 310), (39, 298), (39, 258)]]
)
drape("stone", forecourt, 0.135)
for i in range(-36, 37, 3):
    strip("curb", [axispt(i, 260), axispt(i, 298)], 0.023, 0.153)
for i in range(261, 299, 3):
    strip("curb", [axispt(-38, i), axispt(38, i)], 0.024, 0.155)
for sign in (-1, 1):
    for j in range(22):
        tx, tz = axispt(sign * (13 + 0.43 * sin(j)), 250 - 6.7 * j)
        tree(tx, tz, 14.8 + 2.5 * sin(j * 0.73), 1)
        for kq in range(5):
            tx, tz = axispt(sign * 11.7, 250 - 6.7 * j - kq * 1.34)
            box("hills", tx, tz, H(tx, tz), 1.12, 1.39, 1.07 + 0.04 * cos(j), axis)

for m, rad, y0, th in [
    ("stone", 27, 8.55, 0.73),
    ("tread", 26.3, 9.28, 0.15),
    ("ivory", 25.7, 9.43, 0.17),
    ("slate", 25.2, 9.6, 0.022),
    ("basin", 24.88, 9.61, 0.041),
]:
    disk(m, x, z, y0, rad, th, 112, rad - 14, axis)
rim = ring(x, z, 25, 112, 11, axis)
for k, q in enumerate(rim):
    beam("slate", rim[k - 1], q, 9.61, 0.32, 0.126)
for rr in (2, 5.6, 9.6, 15.8, 22.7):
    path = ring(x, z, rr, 88, rr * 0.423, axis)
    for i, q in enumerate(path):
        beam("stone" if i % 7 else "tread", path[i - 1], q, 9.65, 0.17, 0.028)
for x, z in ring(x, z, 20, 32, 7.8, axis):
    ht = 0.68 + R() * 1.1
    mist = random.Random(round(x * 1000))
    for j in range(7):
        a0 = j * 2.399
        lift = ht * (0.76 + 0.24 * mist.random())
        reach = 0.043 + 0.3 * mist.random()

        def jet(t, w):
            return (
                x + cos(a0) * reach * t + w,
                9.686 + lift * t * (2 - t),
                z + sin(a0) * reach * t + sin(t * 11 + a0) * 0.015 + w * 0.36,
            )

        for m0 in range(14):
            t = m0 / 14
            d = 0.008 + t * 0.009
            face("foam", jet(t, -d), jet(t, d), jet(t + 1 / 14, d), jet(t + 1 / 14, -d))
    for i in range(360):
        t = mist.random()
        theta = i * 2.399
        r = 0.058 + (0.12 + 0.56 * t) * mist.random()
        X = x + r * sin(theta)
        Z = z + r * cos(theta)
        Y = 9.7 + ht * (1 - t * t) * (0.68 + 0.39 * mist.random())
        w = 0.004 + 0.012 * mist.random()
        h0 = w * (1.25 + 3.6 * t)
        face("foam", (X - w, Y, Z), (X, Y + h0, Z), (X + w, Y, Z), (X, Y - h0, Z))
    for r in (0.38, 0.64, 0.98):
        path = ring(x, z, r, 34)
        for u, v in zip(path, path[1:] + path[:1]):
            if mist.random() < 0.68:
                beam("foam", u, v, 9.68, 0.018, 0.015)
