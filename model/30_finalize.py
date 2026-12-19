area13 = sh.union_all([Polygon(q["outline"]).buffer(2.0) for q in data["rental13"]])
trees[:] = [t for t in trees if area13.distance(sh.Point(t[0], t[2])) > min(2.68, t[3] * 0.31)]
data["washed"] = [
    i
    for i, (x, y, z, size, kind, r) in enumerate(trees)
    if size > 5 and kind in (0, 2, 3) and sh.contains_xy(_alleys, x, z)
]
data["countsRoads"] = len(data["roads"])
# Reposition branches that reach into side walls. Keep the same per-instance seed.
for i, (x, y, z, size, kind, angle) in enumerate(trees):
    for x0, z0, X, Z in [(402.93, -153.3, 403.61, -154.33), (-41.07, -652.86, -42.77, -656.21)]:
        if abs(x - x0) < 0.02 and abs(z - z0) < 0.02:
            trees[i] = [X, round(H(X, Z), 2), Z, size, kind, angle]
for seq, w, nm in data["roads"]:
    if nm == "图书馆后门步道" and abs(seq[0][0] - 213.92) < 0.02:
        seq[0] = [213.91, -499.68]

print("packing", len(trees), flush=True)
