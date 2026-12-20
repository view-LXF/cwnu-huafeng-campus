"""Render stills at matching camera positions and lighting for review."""

import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("views", type=int, nargs="*", help="Camera indices, for example 7 106")
parser.add_argument(
    "--light", choices=(0, 1, 2, 3, 4), default=1, type=int, help="0 sunset, 1 day, 2 twilight, 3 rain, 4 after rain"
)
parser.add_argument("--gallery", action="store_true", help="Use the XIII stills list instead")
parser.add_argument(
    "--width", type=int, choices=(1280, 1920, 2560, 3840), default=2560,
    help="Output width in pixels at 16:9. Set 3840 for UHD.",
)
parser.add_argument("--channel", default="chrome", help="Chrome or msedge")
parser.add_argument("--model", type=Path, default=Path("build/index.html"))
parser.add_argument("--out", type=Path, default=Path("build/stills"))
args = parser.parse_args()
args.out.mkdir(exist_ok=True, parents=True)
if args.gallery:
    import json

    pairs = json.loads(Path("data/gallery.json").read_text("utf-8"))
else:
    pairs = [(n, args.light) for n in (args.views or [0])]

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        channel=args.channel, args=["--enable-gpu", "--ignore-gpu-blocklist"]
    )
    page = browser.new_page(viewport={"width": 1280, "height": 720})
    page.context.set_offline(True)
    page.goto(args.model.resolve().as_uri(), timeout=120000)
    page.wait_for_function("window.ready", timeout=120000)
    page.evaluate("""width=>{
        frozen=true;
        Object.defineProperty(performance,'now',{value:()=>4100});
        $('ui').classList.add('gone');
        if(typeof setQuality==='function'&&quality!==2)setQuality(2);
        const height=width*9/16;
        if(typeof frameLimit==='number'&&width>frameLimit)throw Error('Unsupported render size');
        if(typeof setFrameSize==='function'){
            setFrameSize(width,height);
            shotInProgress=true;
            return;
        }
        renderer.setPixelRatio(1);
        renderer.setSize(width,height,false);
        // Newer viewers render the world to an intermediate HDR target first.
        if(typeof renderWidth!=='undefined'){
            renderWidth=width; renderHeight=height;
            filmFX?.resize(renderWidth,renderHeight);
            shotInProgress=true;
        }
    }""", args.width)
    for n, light in pairs:
        url = page.evaluate(
            """([n,t])=>{
            if(!shots[n])throw Error('Unknown camera '+n);
            if(!moods[t])throw Error('Unsupported lighting '+t);
            jump(n);light(t);frame(.01);render();
            if(renderer.getContext().getError()!==0)throw Error('WebGL error at view '+n);
            return renderer.domElement.toDataURL('image/jpeg',.96);
        }""",
            [n, light],
        )
        file = args.out / f"{n}-{light}.jpg"
        file.write_bytes(base64.b64decode(url.split(",")[1]))
        print(file, flush=True)
    browser.close()
