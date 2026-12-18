"""Composite EXACTLY scene.fry_count Magic Fry sprites into each scene.

Guarantees the count is real and records exact positions (for a pixel-perfect
reveal). Fries are small, slightly rotated/flipped, with a soft shadow, scattered
far apart in the central 88% among the AI's decoy fries. Overwrites the master and
writes assets/detect/<id>.json with the true boxes.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from catalog import SCENES  # noqa: E402

RAW = ROOT / "assets" / "scenes" / "raw"
DET = ROOT / "assets" / "detect"
SPRITE = ROOT / "assets" / "sprite" / "magic-taco.png"

X_MIN, X_MAX = 0.06, 0.94
Y_MIN, Y_MAX = 0.17, 0.90


def pick_positions(n: int, rng: random.Random):
    """n spread-out (x,y) centers in the central band, no two too close."""
    pts: list[tuple[float, float]] = []
    min_d = 0.20
    attempts = 0
    while len(pts) < n:
        attempts += 1
        if attempts > 400:
            min_d *= 0.85  # relax if crowded
            attempts = 0
        x = rng.uniform(X_MIN, X_MAX)
        y = rng.uniform(Y_MIN, Y_MAX)
        if all((x - px) ** 2 + (y - py) ** 2 >= min_d ** 2 for px, py in pts):
            pts.append((x, y))
    return pts


def composite(scene, sprite: Image.Image, rng: random.Random) -> dict:
    img = Image.open(RAW / f"{scene.id}.png").convert("RGBA")
    w, h = img.size
    boxes = []
    for (cx, cy) in pick_positions(scene.fry_count, rng):
        fry_h = int(rng.uniform(0.044, 0.056) * h)
        scale = fry_h / sprite.height
        fw = max(1, int(sprite.width * scale))
        s = sprite.resize((fw, fry_h), Image.LANCZOS)
        if rng.random() < 0.5:
            s = s.transpose(Image.FLIP_LEFT_RIGHT)
        s = s.rotate(rng.uniform(-14, 14), expand=True, resample=Image.BICUBIC)

        px = int(cx * w - s.width / 2)
        py = int(cy * h - s.height / 2)

        # soft shadow
        alpha = s.split()[3]
        shadow = Image.new("RGBA", s.size, (0, 0, 0, 0))
        shadow.putalpha(alpha.point(lambda a: int(a * 0.5)))
        shadow = shadow.filter(ImageFilter.GaussianBlur(max(2, fry_h // 24)))
        img.alpha_composite(shadow, (px + max(2, fry_h // 30), py + max(3, fry_h // 22)))
        img.alpha_composite(s, (px, py))

        boxes.append({"x": round(cx, 4), "y": round(cy, 4), "r": round((max(fw, fry_h) * 0.55) / w, 4)})

    img.convert("RGB").save(RAW / f"{scene.id}.png")
    DET.mkdir(parents=True, exist_ok=True)
    (DET / f"{scene.id}.json").write_text(json.dumps(
        {"id": scene.id, "expected": scene.fry_count, "found": len(boxes), "fryBoxes": boxes}, indent=2,
    ))
    return {"id": scene.id, "n": len(boxes)}


def main():
    sprite = Image.open(SPRITE).convert("RGBA")
    total = 0
    for i, scene in enumerate(SCENES):
        if not (RAW / f"{scene.id}.png").exists():
            print(f"skip {scene.id} (no master)")
            continue
        rng = random.Random(hash(scene.id) & 0xFFFFFFFF)  # stable per scene
        r = composite(scene, sprite, rng)
        total += r["n"]
        print(f"{scene.id}: composited {r['n']} fries")
    print(f"DONE: {total} fries across {len(SCENES)} scenes")


if __name__ == "__main__":
    main()
