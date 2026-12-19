"""Build the campus in its original shared metric coordinate frame."""

from pathlib import Path
import json
import time


def generate(export_signs=False):
    root = Path("build")
    root.mkdir(exist_ok=True)
    scope = {"__name__": "campus"}
    start = time.monotonic()
    for path in sorted(Path("model").glob("[0-9][0-9]_*.py")):
        scope["__file__"] = str(path)
        print(f"[{time.monotonic() - start:6.1f}s] {path}", flush=True)
        exec(compile(path.read_text("utf-8"), str(path), "exec"), scope)
    if export_signs:
        text = json.dumps(scope["signs"], ensure_ascii=False, separators=(",", ":"))
        Path("data/signs.json").write_bytes(text.encode())
    (root / "scene.json").write_bytes(scope["meta"].encode())
    (root / "scene.gz").write_bytes(scope["buf"])


if __name__ == "__main__":
    import sys

    generate("--export-signs" in sys.argv)
