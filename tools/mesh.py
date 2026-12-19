"""Verify actual rendered triangles along four lanes beneath both bridges, and both entrances."""

import gzip, numpy as np, json, shapely as sh
from pathlib import Path

d = json.loads(Path("build/scene.json").read_text("utf8"))
buf = gzip.decompress(Path("build/scene.gz").read_bytes())
offset = 601 * 551 * 2
chunks = {}
for name, count in d["chunks"]:
    if name in ("street", "sidewalk", "grass", "streettop", "fhdeck", "tnsole", "tnpave"):
        a = np.frombuffer(buf, dtype="<i4", count=count * 3, offset=offset).reshape(-1, 3, 3)
        if name == "grass":
            a = a[
                (a[:, :, 0].max(1) > 340000)
                & (a[:, :, 0].min(1) < 362000)
                & (a[:, :, 2].min(1) < -210000)
                & (a[:, :, 2].max(1) > -326000)
            ]
        chunks.setdefault(name, []).append(a / 1000)
    offset += count * 12
assert offset == len(buf)


def check(name, x, z):
    a = np.concatenate(chunks[name])
    keep = (
        (a[:, :, 0].max(1) >= min(x))
        & (a[:, :, 0].min(1) <= max(x))
        & (a[:, :, 2].max(1) >= min(z))
        & (a[:, :, 2].min(1) <= max(z))
    )
    polygons = sh.polygons(a[keep][:, :, [0, 2]])
    st = sh.STRtree(polygons)
    hits = np.unique(st.query(sh.points(x, z), predicate="intersects")[0])
    return len(x) - len(hits)


failed = []
for p, q, h in d["bridges"]:
    xmid = (p[0] + q[0]) / 2
    x = np.arange(xmid - 24, xmid + 24, 0.1)
    for label, z in [
        ("east", -210.3 - (x + 259.3) * 64.6 / 688.3),
        ("west", -216.1 - (x + 434.1) * 63.6 / 793.7),
    ]:
        for lane in [-1.95, 1.95]:
            k = check("street", x, z + lane)
            print(round(xmid), label, lane, "missing asphalt", k, "/", len(x))
            if k:
                failed.append([xmid, label, lane, k])
    t = np.arange(0.01, 1, 0.01)
    a = np.array(p) + (np.array(q) - np.array(p)) * t[:, None]
    assert check("streettop" if h < 15 else "fhdeck", *a.T) == 0
tx, n, s, l, w, f, b = d["passage"]
for z0, sg in [(n, 1), (s, -1)]:
    z = z0 + sg * np.arange(0.1, l, 0.1)
    for xx in [tx - 3, tx, tx + 3]:
        x = np.full(len(z), xx)
        print(
            "access",
            z0,
            xx,
            "absent paving",
            check("tnpave", x, z),
            "grass inside",
            len(z) - check("grass", x, z),
        )
        assert check("tnpave", x, z) == 0
        assert check("grass", x, z) == len(z)
assert not failed, failed
