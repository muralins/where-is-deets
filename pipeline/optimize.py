"""Compress 4K/2K masters into web-friendly WebP for the app's public/ dir.

Scenes -> app/public/scenes/<id>.webp   (the hero seek-and-find images)
Characters -> app/public/characters/<id>.webp  (optional mascots)
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SCENE_RAW = ROOT / "assets" / "scenes" / "raw"
CHAR_RAW = ROOT / "assets" / "characters" / "raw"
SCENE_OUT = ROOT / "app" / "public" / "scenes"
CHAR_OUT = ROOT / "app" / "public" / "characters"

SCENE_MAX_W = 2400
CHAR_MAX_W = 900
QUALITY = 82


def convert(src: Path, out_dir: Path, max_w: int) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    img = Image.open(src).convert("RGB")
    w, h = img.size
    if w > max_w:
        img = img.resize((max_w, round(h * max_w / w)), Image.LANCZOS)
    out = out_dir / f"{src.stem}.webp"
    img.save(out, "WEBP", quality=QUALITY, method=6)
    return out.stat().st_size


def main():
    total = 0
    for src in sorted(SCENE_RAW.glob("*.png")):
        size = convert(src, SCENE_OUT, SCENE_MAX_W)
        total += size
        print(f"scene  {src.stem:32s} -> {size // 1024} KB")
    for src in sorted(CHAR_RAW.glob("*.png")):
        size = convert(src, CHAR_OUT, CHAR_MAX_W)
        print(f"char   {src.stem:32s} -> {size // 1024} KB")
    print(f"scenes total: {total // 1024} KB")


if __name__ == "__main__":
    main()
