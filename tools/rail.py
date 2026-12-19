from pathlib import Path
from shapely.geometry import LineString, Point, Polygon
import json, math

r = Path("build")
d = json.loads((r / "scene.json").read_text("utf8"))
cars, bikes, people = json.loads((Path("data/layout.json")).read_text("utf8"))


def rect(x, y, z, t, *_, a=0.96, b=0.355):
    return Polygon(
        [
            (x + u * math.cos(t) - v * math.sin(t), z + u * math.sin(t) + v * math.cos(t))
            for u, v in [(-a, -b), (a, -b), (a, b), (-a, b)]
        ]
    )


out = ["模型平面净距，单位米。围栏中心向两侧保守预留 0.34 米。步行轨迹按半径 0.46 米计算。"]
for i, pair in enumerate(d["rail11"]):
    l = LineString(pair)
    wall = l.buffer(0.34)
    dist = {
        "道路": min(wall.distance(LineString(q)) - w / 2 for q, w, _ in d["roads"]),
        "树干中心": min(wall.distance(Point(x, z)) for x, y, z, h, *_ in d["trees"] if h > 1.15),
        "灯柱中心": min(wall.distance(Point(x, z)) for x, y, z, *_ in d["lamps"]),
        "建筑": min(wall.distance(Polygon(q)) for q in d["blocks"]),
        "非机动车": min(wall.distance(rect(*row)) for row in bikes),
        "行人": min(
            wall.distance(LineString([(x, z) for x, y, z in path])) - 0.46
            for ix, path, phase in people
        ),
    }
    print(i, dist)
    out.append("第 %d 段  " % (i + 1) + "  ".join(k + " %.2f" % v for k, v in dist.items()))
    assert min(dist.values()) > 0
road = LineString(d["roads"][29][0])
park = [row for row in bikes if row[0] < 0 and 55 < row[2] < 100]
res = min(rect(*row).distance(road) - d["roads"][29][1] / 2 for row in park)
out.append("灯塔路沿线非机动车 %d 辆，与 R030 路缘最小净距 %.3f 米。" % (len(park), res))
print(out[-1])
assert res > 0
(r / "围栏核查.md").write_text("\n\n".join(out), encoding="utf8")
