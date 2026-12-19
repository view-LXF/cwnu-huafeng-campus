terrain7()
flat(-392, 14, 92, 90, 14.08, 36)


# Restore the little ridge between the track and east service side.
def west_ridge10():
    x, z = xx + 342.0, zz - 22.0
    u, v = x * 0.862 + z * 0.507, z * 0.862 - x * 0.507
    g = np.clip(1 - (u / 35.0) ** 2 - (v / 22.0) ** 2, 0, 1)
    return 2.27 * g**2 * (3 - 2 * g)


h = h + west_ridge10()


def _hongbo11():
    # The mapped square stops short of the actual steps. Preserve building-centre datums.
    global _apron11
    _apron11 = Polygon(
        [
            (245.0, -177.0),
            (258.0, -194.5),
            (263.0, -198.0),
            (262.0, -205.0),
            (285.0, -211.0),
            (307.0, -211.0),
            (310.0, -190.0),
            (300.0, -162.0),
            (283.0, -141.0),
            (258.0, -142.0),
            (241.0, -162.0),
        ]
    ).buffer(0)
    mask = (xx >= 226) & (xx <= 330) & (zz >= -226) & (zz <= -125)
    X, Z = xx[mask], zz[mask]
    d = sh.distance(sh.points(X, Z), _apron11)
    # Keep the biological sciences block and the north bridge anchor at their old levels.
    datum = H(*buildings["19323481"][0].centroid.coords[0])
    f = (
        np.clip(1 - d / 13.0, 0, 1)
        * np.clip((Z + 220) / 14.0, 0, 1)
        * np.clip((X - 237) / 14.0, 0, 1)
    )
    f *= np.clip((328 - X) / 32.0, 0, 1)
    f = f * f * (3.0 - 2.0 * f)
    target = datum - 0.011 * np.maximum(0, X - 283.0) - 0.007 * np.maximum(0, -Z - 180.0)
    h[mask] += (target - h[mask]) * f


_hongbo11()


# Bench the games courts. The earlier DEM ramped by almost one metre across a single half court.
for a12, b12, c12, d12 in [(-137, -151, -61, 14), (-289, -141, -181, 48)]:
    md12 = np.maximum(np.maximum(a12 - xx, xx - c12), np.maximum(b12 - zz, zz - d12))
    blend12 = np.clip((md12 - 3.99) / (8.0 if a12 < -200 else 16.0), 0, 1)
    h = 14.0 + (h - 14.0) * blend12 * blend12 * (3.0 - 2.0 * blend12)
# A small cut below the south stand. Limit the rise over each four-metre grid interval.
for ix12 in range(237, 256):
    sl12 = np.s_[353:357, ix12]
    prev12 = h[353:357, ix12 - 1]
    h[sl12] = np.clip(h[sl12], prev12 - 0.20, prev12 + 0.20)

h = np.round(h, 3)
# material buckets with vertex colors and fixed 1 cm resolution in exported buffers
mesh = defaultdict(list)


def tri(m, a, b, c):
    mesh[m].extend((a, b, c))


def face(m, a, b, c, d):
    mesh[m].extend((a, b, c, a, c, d))


def pt(p, y):
    return (p[0], y, p[1])


def wall(m, a, b, y, r):
    face(m, pt(a, y), pt(b, y), pt(b, r), pt(a, r))


def rect(x, z, w, d, a=0):
    return [
        uv(x, z, a, u, v)
        for u, v in ((-w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2))
    ]


def box(m, x, z, b, w, d, ht, a=0, cap=True):
    pts = rect(x, z, w, d, a)
    top = b + ht
    for i in range(4):
        wall(m, pts[i - 1], pts[i], b, top)
    face(m, *[pt(p, top) for p in pts])
    if cap:
        face(m, *[pt(p, b) for p in reversed(pts)])


def beam(m, p, q, b, w, t):
    box(
        m,
        (p[0] + q[0]) / 2,
        (p[1] + q[1]) / 2,
        b,
        math.dist(p, q) + 0.015,
        w,
        t,
        atan2(q[1] - p[1], q[0] - p[0]),
    )


def local(x, z, a, b=0):
    def block(m, u, v, y, w, d, t, turn=0):
        box(m, *uv(x, z, a, u, v), b + y, w, d, t, a + turn)

    return block


def ring(x, z, r, n=32, d=None, a=0):
    return [uv(x, z, a, r * cos(i * 2 * pi / n), (d or r) * sin(i * 2 * pi / n)) for i in range(n)]


def disk(m, x, z, b, r, t, n=24, d=None, a=0):
    ps = ring(x, z, r, n, d, a)
    for i, p in enumerate(ps):
        wall(m, p, ps[i - 1], b, b + t)
        tri(m, pt(p, b + t), pt(ps[i - 1], b + t), (x, b + t, z))


def cap(m, p, y):
    for t in sh.constrained_delaunay_triangles(p).geoms:
        tri(m, *[pt(v, y) for v in list(t.exterior.coords)[:3]])


def panel(m, x, z, a, w, b, t):
    wall(m, uv(x, z, a, -w / 2, 0), uv(x, z, a, w / 2, 0), b, b + t)


def strip(m, path, width, dy=0.12, step=2.6, floor=None):
    for p, q in zip(path, path[1:]):
        L = math.dist(p, q)
        if L < 0.001:
            continue
        n = max(1, math.ceil(L / step))
        dx = (q[0] - p[0]) / n
        dz = (q[1] - p[1]) / n
        for j in range(n + 1):
            x = p[0] + dx * j
            z = p[1] + dz * j

            def side(k):
                X = x + k * dz * n * width / (2 * L)
                Z = z - k * dx * n * width / (2 * L)
                return (X, (floor if floor != None else H(X, Z)) + dy, Z)

            A, B = side(-1), side(1)
            if j:
                face(m, C, D, B, A)
            C, D = A, B


def ground(m, p, dy):
    for t in sh.constrained_delaunay_triangles(p).geoms:
        tri(m, *[(x, H(x, z) + dy, z) for x, z in list(t.exterior.coords)[:3]])


def drape(m, p, dy):
    a, b, c, d = p.bounds
    for x in np.arange(a, c, 5):
        for z in np.arange(b, d, 5):
            q = p.intersection(sh.box(x, z, x + 5, z + 5))
            if q.area > 0.001:
                ground(m, q, dy)


def _hard11(m, poly, dy):
    # Clip against each of the two real terrain triangles. A 5 m drape grid
    # cuts the site's 4 m diagonals and can leave green triangles through the floor.
    a, b, c, d = poly.bounds
    for x in range(int(a // 4) * 4, int(c) + 4, 4):
        for z in range(int(b // 4) * 4, int(d) + 4, 4):
            for corner in ((x + 4, z), (x, z + 4)):
                p = poly.intersection(Polygon([(x, z), corner, (x + 4, z + 4)]))
                if p.area > 1.0e-5:
                    ground(m, p, dy)


print("relief", flush=True)


def terrain(X, Z, Y):
    a = np.stack([X, Y, Z], axis=-1)
    return np.stack(
        [a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, :-1], a[1:, 1:], a[:-1, 1:]], axis=2
    ).reshape(-1, 3)


farz, farx = np.mgrid[-6000:6001:50, -6000:6001:50]
farh = gaussian_filter(raw(farx, farz), 0.7)
farh -= (
    np.clip(
        np.minimum.reduce([(farx + 1250), (1650 - farx), (farz + 1650), (1050 - farz)]) / 200, 0, 1
    )
    * 100
)
arrays = {"grass": terrain(xx, zz, h), "hills": terrain(farx, farz, farh)}
avoid = list(lakes)
roads = []
trees = data["trees"]


def tree(x, z, s=9, kind=0, y=None):
    trees.append(
        [
            round(x, 2),
            round(H(x, z) if y == None else y, 2),
            round(z, 2),
            round(s, 2),
            kind,
            round(R() * 6.28, 3),
        ]
    )
