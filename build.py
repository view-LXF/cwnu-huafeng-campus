"""Rebuild the offline viewer. No network or earlier project versions required."""

import argparse
import base64
import json
import os
import re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
PHOTOS = ("day", "evening", "grass", "road", "roof", "wall", "stone", "roadN", "bark", "barkN",
          "pavers", "paversN", "rainSky", "sunset", "sprigs", "concrete", "concreteN", "outcrop", "outcropN",
          "bricks", "bricksN")
MAPS = {"bank": ("L", (384, 512)), "crown": ("L", (1024, 1024)), "water": ("RGBA", (256, 256))}


def text(path):
    return Path(path).read_text(encoding="utf-8-sig")


def encoded(data):
    return base64.b64encode(data).decode("ascii")


def photo(name):
    if name == "sprigs":
        return "data:image/webp;base64," + encoded(Path("textures/sprigs.webp").read_bytes())
    return "data:image/jpeg;base64," + encoded(Path(f"textures/{name}.jpg").read_bytes())


def pixels(name):
    with Image.open(f"textures/{name}.png") as im:
        if (im.mode, im.size) != MAPS[name]:
            raise ValueError(f"Wrong format or size for {name}. Expected {MAPS[name]}")
        return "'" + encoded(im.tobytes()) + "'"


def table(name):
    rows = json.loads(text(f"data/{name}.json"))
    sep = (",", ":") if name in ("layout", "pedestrian") else None
    return json.dumps(rows, ensure_ascii=False, allow_nan=False, separators=sep)


def bundle():
    js = text("web/viewer.js")
    for name in ("atmosphere","film","stability","surfaces","glazing","landscape","foliage","coachwork","streetcraft","grounds",
                 "pedestrians","parking","cycles","kiosks","interface","navigation","chassis","studio","gamepad","visibility","pacing"):
        src = Path("web",name+".js")
        marker = f"/* import {name} */"
        if js.count(marker) != 1:
            raise ValueError(f"Cannot locate unique viewer module {name}")
        js = js.replace(marker, text(src))
    js = js.replace("embeddedPhotos()", json.dumps({k: photo(k) for k in PHOTOS}))
    for fn, convert in (
        ("embeddedJSON", table),
        ("rawPixels", pixels),
        ("embeddedPhoto", lambda name: "'" + photo(name) + "'"),
    ):
        js = re.sub(fn + r'\("(\w+)"\)', lambda m: convert(m[1]), js)
    scene = (
        "const META="
        + text(BUILD / "scene.json")
        + ';\nconst PACK="'
        + encoded((BUILD / "scene.gz").read_bytes())
        + '";'
    )
    (BUILD / "campus.js").write_bytes(scene.replace("\n", "\r\n").encode())
    html = text("web/index.template.html")
    if Path("web/hud.css").is_file():
        html = html.replace("/* hud */",text("web/hud.css"))
    html = html.replace("<!-- LICENSE -->", "<!--" + text("LICENSE") + "\n" + text("THIRD_PARTY.md") + "\n-->")
    for tag, code in (("THREE", text("vendor/three.min.js")), ("CAMPUS", scene), ("VIEWER", js)):
        token = "{{" + tag + "}}"
        if html.count(token) != 1:
            raise ValueError(f"Missing or duplicated template token {token}")
        html = html.replace(token, code.replace("</script>", r"<\/script>"))
    # Emit a self-contained viewer for local use.
    return html.replace("\n", "\r\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--web-only", action="store_true", help="Reuse build/scene.json and build/scene.gz"
    )
    parser.add_argument(
        "--refresh-masks",
        action="store_true",
        help="Recompute bank and crown PNGs from scene metadata",
    )
    parser.add_argument(
        "--export-signs", action="store_true", help="Update data/signs.json with newly used labels"
    )
    parser.add_argument("--output", type=Path, default=BUILD / "index.html")
    args = parser.parse_args()
    os.chdir(ROOT)
    if args.web_only:
        names = ("scene.gz", "scene.json")
        present = [(BUILD / name).is_file() for name in names]
        if any(present) and not all(present):
            raise ValueError("Incomplete scene pair in build/. Keep both scene files or start with neither.")
        if not any(present):
            BUILD.mkdir(exist_ok=True, parents=True)
            for name in names:
                (BUILD / name).write_bytes((ROOT / "reference" / name).read_bytes())
    if not args.web_only:
        from geometry import generate

        generate(args.export_signs)
    if args.refresh_masks:
        from masks import refresh

        refresh(json.loads(text(BUILD / "scene.json")))
    raw = bundle()
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_bytes(raw)
    print(f"{args.output} ({len(raw):,} bytes)")


if __name__ == "__main__":
    main()
