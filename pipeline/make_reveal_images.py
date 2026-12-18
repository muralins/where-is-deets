"""Bake the reveal circles INTO each scene image (pixel-perfect, no app-side
alignment math). Reads boxes from app/src/data/scenes.json, draws rings onto the
web webp, writes app/public/scenes/<id>-reveal.webp for the results screen.
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SCENES_JSON = ROOT / "app" / "src" / "data" / "scenes.json"
PUB = ROOT / "app" / "public" / "scenes"


def main():
    data = json.loads(SCENES_JSON.read_text())
    n = 0
    for s in data:
        src = PUB / f"{s['id']}.webp"
        if not src.exists():
            print(f"skip {s['id']} (no webp)")
            continue
        im = Image.open(src).convert("RGB")
        w, h = im.size
        d = ImageDraw.Draw(im)
        for b in s.get("fryBoxes", []):
            cx, cy = b["x"] * w, b["y"] * h
            r = max(b.get("r", 0.03) * w, 18)
            d.ellipse([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], outline=(255, 255, 255), width=7)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(31, 162, 255), width=8)
        im.save(PUB / f"{s['id']}-reveal.webp", "WEBP", quality=84, method=6)
        n += 1
        print(f"{s['id']}: {len(s.get('fryBoxes', []))} circles")
    print(f"DONE: {n} reveal images")


if __name__ == "__main__":
    main()
