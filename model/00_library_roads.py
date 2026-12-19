_lib_road_ready = False


def _library_drives(put=None):
    global _lib_road_ready
    if _lib_road_ready:
        return
    _lib_road_ready = True

    def T(u, v):
        return uv(248.66, -543.10, 0.675 - pi, u, v)

    names = iter(
        [
            "图书馆西北及后侧",
            "图书馆东南支路",
            "图书馆西北步道",
            "图书馆入口步道",
            "图书馆东南步道",
            "图书馆后侧东段",
            "图书馆北侧步道",
            "图书馆后侧西段",
            "图书馆后门步道",
            "图书馆后侧步道",
        ]
    )

    # Side drives connect to Tongxian Rd, whose existing mapped centreline already
    # closes the southeast side. Draw the three missing sides only. Join the
    # mapped roads by linear referencing so the model uses exact tie-in points.
    def connect(key, u, v):
        line = LineString(oid(key))
        return tuple(line.interpolate(line.project(sh.Point(T(u, v)))).coords[0])

    def path(points, width, material):
        road = LineString(points)
        name = next(names)
        if put is not None:
            put(road, width, name, material != "road", True)
            return
        roads.append(road.buffer(width / 2 + 0.45))
        data["roads"].append([clean(points), width, name])
        # Lengthwise segmentation prevents hillside spokes from floating at bends.
        strip(material, points, width, 0.209 if material == "road" else 0.201, 1.0)
        if material == "road":
            for side in (-1, 1):
                edge = road.offset_curve(side * (width / 2 + 0.15), quad_segs=3)
                for curve in sh.get_parts(edge):
                    if curve.length > 0.25:
                        strip("curb", list(curve.coords), 0.33, 0.221, 1.0)

    path(
        [
            connect(550986791, -55, -68.1),
            T(-45, -68.1),
            T(-5, -68.8),
            T(45, -69.7),
            T(49, -69.1),
            T(52, -67),
            T(54, -63),
            T(54.6, -55.4),
            T(55, -35),
            T(54.6, -0.5),
            T(53.9, 3),
            T(51.8, 5.6),
            T(48.5, 6.8),
            T(32, 7.3),
        ],
        4.15,
        "road",
    )
    path([connect(550986791, -52, 7.3), T(-43.5, 7.3), T(-32, 7.3)], 4.15, "road")
    path([T(54.6, -0.5), T(54.8, 7), T(54.2, 22), connect(550986845, 54, 30)], 2.65, "stone")
    path([T(0, 23.9), T(0, 25.65), connect(550986845, 0, 30.45)], 11.1, "stone")
    for side in (-1, 1):
        path([T(side * 35, 24.6), connect(550986845, side * 35, 30.1)], 3.1, "stone")
        path([T(side * 36, -55.3), T(side * 36, -68.8)], 2.7, "stone")
    path([T(0, -55.6), T(0, -68.8)], 5.6, "stone")
    # The surface photograph shows a pedestrian spine passing the rear bays.
    path([T(-42, -60), T(41, -60.2)], 2.2, "stone")
