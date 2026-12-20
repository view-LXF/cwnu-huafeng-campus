"""Open the rebuilt offline model with an isolated Playwright profile."""

from pathlib import Path
import sys
from playwright.sync_api import sync_playwright


def main():
    model = Path(sys.argv[1] if len(sys.argv) > 1 else "build/index.html").resolve()
    assert model.is_file(), f"Build first: {model}"
    errors, remote = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel=sys.argv[2] if len(sys.argv) > 2 else "chrome",
            args=["--enable-gpu", "--ignore-gpu-blocklist"],
        )
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.context.set_offline(True)
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on(
            "request",
            lambda req: remote.append(req.url) if req.url.startswith(("http:", "https:")) else None,
        )
        page.goto(model.as_uri(), timeout=120000)
        page.wait_for_function("window.ready", timeout=120000)
        results = page.evaluate("""()=>{
            frozen=true;
            const invalid=[];
            for(let n=0;n<D.roads.length;n++) {
                inspectStreet6(n);
                if(feature.street6!==n||!pos.toArray().every(Number.isFinite)||blocked(...feature[3]))invalid.push(n+1)
            }
            const views=shots.filter(s=>blocked(...s[3])||blocked(...s[4])).map(s=>s[0]);
            // Count the world and all effect passes, including the final fullscreen triangle.
            jump(0);renderer.info.autoReset=false;renderer.info.reset();frame(0);
            const triangles=renderer.info.render.triangles;
            renderer.info.autoReset=true;
            return {roads:D.roads.length,views:shots.length,invalid,blockedViews:views,triangles,glError:renderer.getContext().getError()}
        }""")
        print(results, flush=True)
        assert results["roads"] > 0 and not results["invalid"]
        assert results["views"] >= 117 and not results["blockedViews"]
        assert results["triangles"] > 1000 and results["glError"] == 0
        for n in (0, 5, 98, 101, 106, 116):
            page.evaluate("i=>{jump(i);frame(0)}", n)
            page.screenshot(path=f"build/view-{n}.jpg", quality=91)
        browser.close()
        assert not errors, errors
        assert not remote, remote


if __name__ == "__main__":
    main()
