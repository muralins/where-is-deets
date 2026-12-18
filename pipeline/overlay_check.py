"""Draw detected Magic-Fry markers on each scene for quick visual QA.

Reads assets/detect/<id>.json + the master, draws circles at each detected fry,
writes a downscaled assets/detect/overlay/<id>.jpg you can eyeball to confirm the
reveal markers actually sit on fries. Usage: python pipeline/overlay_check.py [id ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets" / "scenes" / "raw"
DET = ROOT / "assets" / "detect"
OUT = DET / "overlay"
PREVIEW_W = 1400


def overlay(scene_id: str) -> str:
    det = DET / f"{scene_id}.json"
    img_path = RAW / f"{scene_id}.png"
    if not det.exists() or not img_path.exists():
        return f"skip {scene_id} (missing)"
    boxes = json.loads(det.read_text()).get("fryBoxes", [])
    img = Image.open(img_path).convert("RGB")
    w, h = img.size
    draw = ImageDraw.Draw(img)
    for b in boxes:
        cx, cy = b["x"] * w, b["y"] * h
        rad = max(b.get("r", 0.03) * w, 26)
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(31, 162, 255), width=8)
        draw.ellipse([cx - rad - 4, cy - rad - 4, cx + rad + 4, cy + rad + 4], outline=(255, 255, 255), width=3)
    OUT.mkdir(parents=True, exist_ok=True)
    if w > PREVIEW_W:
        img = img.resize((PREVIEW_W, round(h * PREVIEW_W / w)), Image.LANCZOS)
    out = OUT / f"{scene_id}.jpg"
    img.save(out, "JPEG", quality=85)
    return f"{scene_id}: {len(boxes)} markers -> {out.name}"


def main():
    ids = sys.argv[1:]
    if not ids:
        ids = [p.stem for p in sorted(DET.glob("*.json"))]
    for sid in ids:
        print(overlay(sid))


if __name__ == "__main__":
    main()
