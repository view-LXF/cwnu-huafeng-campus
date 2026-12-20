palette = dict(
    grass="73804a",
    hills="496849",
    lake="467e79",
    curb="aaa99e",
    sand="d6c3a4",
    stone="c5bfb1",
    road="56595b",
    stripe="e6deba",
    ivory="e3dfd2",
    frame="e7ebe5",
    glass="567886",
    skyglass="8aafbf",
    dark="263e49",
    AC="b9bdbb",
    slate="51565a",
    rose="d28f82",
    blue="67899b",
    zinc="7299b5",
    roof="989992",
    steel="828b8a",
    column="b69e90",
    gold="c9943d",
    sun="ffc351",
    bronze="855431",
    tread="938f85",
    flower="b62236",
    glow="fff0bb",
    red="bc1524",
    foam="cde1df",
    track="a1493c",
    turf="548340",
    lawn="6a913e",
    chalk="e9e7d9",
    seats="e5ad6a",
    orange="c75933",
    court="508e7b",
    azure="3d84a0",
    pave="9a6052",
    city="b4ada2",
    distant="64727b",
)
palette.update(
    dict(
        glow="efdfad",
        roof="848076",
        dark="182730",
        glass="3e555e",
        skyglass="6b8a93",
        grass="718747",
        blue="66878a",
        rose="cd8278",
        stone="b9b2a5",
        lawn="54893f",
        turf="4b843f",
        zinc="5482a7",
        roofmetal="878783",
        riser="bdbbb2",
        jamb="667277",
        lead="3d4545",
        charcoal="293433",
        clay="9f6f5c",
        plaster="dad7c9",
        ecru="e8d59f",
        mint="80a29f",
        soot="474442",
        rubber="1c1c1d",
        flag="c8050b",
        flag2="f4ce57",
        star="f8cb47",
        flagsun="fac535",
        stonebase="878579",
        ash="a7aca7",
        aqua="668480",
        solar="2a435e",
        dorm="e1dac8",
        awn="8d8267",
    )
)
palette.update(globals().get("extra_palette", {}))
data["palette"] = palette
data["counts"] = {
    "footprints": len(buildings),
    "levels": sum("building:levels" in t for p, t in buildings.values()),
    "trees": len(trees),
    "roadSegments": len(data["roads"]),
}
data["chunks"] = []


def pack():
    yield np.round(h * 100).astype("<i2").tobytes()
    for m, ar in list(arrays.items()) + list(mesh.items()):
        if len(ar) == 0:
            continue
        ar = np.asarray(ar, dtype=np.float32).reshape(-1, 3)
        assert np.isfinite(ar).all() and m in palette
        data["chunks"].append([m, len(ar)])
        yield np.round(ar * 1000).astype("<i4").tobytes()


buf = gzip.compress(b"".join(pack()), compresslevel=5, mtime=0)
# Keep the original Windows gzip OS tag across Python releases. Python 3.13
# emits 255 even on Windows. The DEFLATE stream and checksum are unchanged.
buf = buf[:9] + b"\x0a" + buf[10:]
print(data["counts"], sum(x[1] for x in data["chunks"]) // 3, len(buf))
meta = json.dumps(data, ensure_ascii=False, separators=(",", ":"), default=float)
