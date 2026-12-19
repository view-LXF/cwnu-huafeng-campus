for k, (p, t) in ways.items():
    if k in ("551178482", "1350867841") or 1412385667 <= int(k) <= 1412385685:
        continue
    if t.get("leisure") not in ["pitch", "swimming_pool"]:
        continue
    poly = Polygon(p).buffer(0)
    if not camp.intersects(poly):
        continue
    avoid.append(poly)
    if t.get("sport") in ["basketball", "tennis", "volleyball", "badminton", "table_tennis"]:
        court(poly, t.get("sport"))
    elif k in ["551178486", "551178487", "551178482", "1349747287", "1350867841"]:
        drape("track" if k == "1349747287" else "pave", poly, 0.2)
    elif t["leisure"] == "swimming_pool":
        drape("azure", poly, 0.19)
avoid.append(sh.Point(axispt(0, 288)).buffer(37))
avoid.append(Polygon(rect(*axispt(0, 261), 72, 30, axis)))
avoid.append(Polygon(rect(*axispt(0, 9), 95, 24, axis)))
print("planting", flush=True)
blocks = sh.union_all(avoid)
sh.prepare(blocks)


def free(x, z, dist=0):
    return not sh.contains_xy(blocks, x, z) and not sh.intersects_xy(paving, x, z)


paving = sh.union_all(roads)
sh.prepare(paving)
sh.prepare(camp)
for pts, w, n in data["roads"]:
    line0 = LineString(pts)
    if w < 4 or n in ["鼎新大道", "通贤桥", "飞虹桥"]:
        continue
    for s in [-1, 1]:
        line1 = line0.offset_curve(s * (w * 0.5 + 3.3))
        for d in np.arange(3, line1.length, 8.9):
            x, z = line1.interpolate(d).coords[0]
            if not -660 < x < 1000 or not -1120 < z < 510:
                continue
            if free(x, z) and R() > 0.13:
                tree(x, z, 7.4 + R() * 5, 0 if R() > 0.09 else 2)
for i in range(24700):
    x = -820 + R() * 1980
    z = -1240 + R() * 1900
    if not free(x, z):
        continue
    inside = sh.contains_xy(camp, x, z)
    hill = H(x, z) > 19 or x < -380 or z < -1000
    if not hill and (not inside or R() < 0.38):
        continue
    tree(
        x,
        z,
        5 + R() * 8 if R() > 0.26 else 1.5 + R() * 3,
        random.choices([0, 1, 2, 3], [71, 12, 15, 2])[0],
    )
# Ground-cover in the wooded slopes around the bell tower
for j in range(1450):
    x = random.gauss(117, 83)
    z = random.gauss(-100, 78)
    if free(x, z) and sh.contains_xy(camp, x, z) and H(x, z) > 18:
        tree(x, z, 4 + R() * 9, random.choice([0, 1, 2]))
for p in lakes:
    for j in range(0, int(p.length), 11):
        x, z = p.buffer(6).exterior.interpolate(j).coords[0]
        if free(x, z):
            tree(x, z, 6 + R() * 5, 2)
# Context: indicative skyline beyond campus, never copied to main building inventory
for j in range(1130):
    x = -1350 + R() * 3190
    z = -1790 + R() * 2780
    if river.distance(sh.Point(x, z)) < 51:
        continue
    if (
        not (x > 815 or z > 490 or (x > 570 and z > -350) or (x > 285 and z < -1190))
        or camp.distance(sh.Point(x, z)) < 135
    ):
        continue
    y = H(x, z)
    w = 21 + R() * 21
    d = 18 + R() * 12
    t = 10 + R() ** 1.7 * 69
    a = R() * 0.49 - 0.25
    B = local(x, z, a, y)
    B(random.choice(["city", "ivory", "sand"]), 0, 0, -24, w, d, t + 24)
    B("slate", 0, 0, t, w * 0.46, d * 0.62, 2)
    for sd in [-1, 1]:
        B("jamb", sd * (w / 2 + 0.08), 0, 0.1, 0.24, d * 0.48, t - 0.32)
        B("city", sd * (w / 2 + 0.38), 0, 0.1, 0.38, d * 0.135, t + 0.16)
        for xx1 in [-0.35, -0.18, 0.18, 0.35]:
            B("city", xx1 * w, sd * (d * 0.5 + 0.38), -0.03, 0.82, 0.88, t + 0.45)
    B("roof", 0, 0, t, w + 0.49, d + 0.51, 0.4)
    for i in range(1, int(t / 3.15)):
        for s in [-1, 1]:
            panel("distant", *uv(x, z, a, 0, s * (d / 2 + 0.1)), a, w * 0.89, y + i * 3.15, 1.56)
trees[:] = [t for t in trees if math.dist((t[0], t[2]), axispt(0, 288)) > 34]
cap("lake", riparian, 2.95)
data["river"] = clean(riparian.exterior.coords)
trees[:] = [t for t in trees if not sh.contains_xy(riparian, t[0], t[2])]
