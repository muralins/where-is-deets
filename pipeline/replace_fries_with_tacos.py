"""Replace baked-in Magic Fries with Magic Tacos in all 22 webp scenes.

1. Patches out each old Magic Fry at its known fryBoxes coordinate using
   local border-interpolated inpainting.
2. Composites the Magic Taco sprite (assets/sprite/magic-taco.png) at new
   scattered positions.
3. Updates assets/detect/<id>.json and app/src/data/scenes.json (including
   taco-themed world titles).
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "app" / "public" / "scenes"
DET = ROOT / "assets" / "detect"
SCENES_JSON = ROOT / "app" / "src" / "data" / "scenes.json"
SPRITE_DIR = ROOT / "assets" / "sprite"
TACO_COLORS = ["gold", "blue", "red", "green", "purple", "pink"]

X_MIN, X_MAX = 0.06, 0.94
Y_MIN, Y_MAX = 0.17, 0.90

TITLE_RENAMES = {
    "Fry-Fest Music Festival": "Taco-Fest Music Festival",
    "Where Fries Are Born Farm": "Where Tacos Are Born Farm",
    "Captain Fry's Pirate Cove": "Captain Taco's Pirate Cove",
    "Grand Central Fry Station": "Grand Central Taco Station",
    "Pharaoh's Fry Oasis": "Pharaoh's Taco Oasis",
    "North Pole Fry Lab": "North Pole Taco Lab",
}


def inpaint_box(arr: np.ndarray, cx: float, cy: float, r_norm: float) -> None:
    """In-place patch out an old Magic Fry or Magic Taco around (cx, cy)."""
    h, w, _ = arr.shape
    rw = max(58, int(r_norm * w * 1.25))
    rh = max(58, int(r_norm * w * 1.35))

    x0 = max(1, int(cx * w) - rw)
    x1 = min(w - 2, int(cx * w) + rw)
    y0 = max(1, int(cy * h) - rh)
    y1 = min(h - 2, int(cy * h) + rh)

    bw = x1 - x0 + 1
    bh = y1 - y0 + 1
    if bw <= 4 or bh <= 4:
        return

    # Sample 4 border strips just outside the box
    top = arr[y0 - 1, x0 : x1 + 1].astype(np.float32)      # (bw, 3)
    bot = arr[y1 + 1, x0 : x1 + 1].astype(np.float32)      # (bw, 3)
    left = arr[y0 : y1 + 1, x0 - 1].astype(np.float32)     # (bh, 3)
    right = arr[y0 : y1 + 1, x1 + 1].astype(np.float32)    # (bh, 3)

    ty = np.linspace(0.0, 1.0, bh, dtype=np.float32)[:, None, None]
    tx = np.linspace(0.0, 1.0, bw, dtype=np.float32)[None, :, None]

    vert = (1.0 - ty) * top[None, :, :] + ty * bot[None, :, :]
    horiz = (1.0 - tx) * left[:, None, :] + tx * right[:, None, :]

    # Distance-to-edge weights so edges match seamlessly
    wy = 1.0 / (np.minimum(ty, 1.0 - ty) + 0.05)
    wx = 1.0 / (np.minimum(tx, 1.0 - tx) + 0.05)
    patch = (wy * vert + wx * horiz) / (wy + wx)

    # Blend softly near the border
    feather = np.minimum(
        np.minimum(tx, 1.0 - tx) * 4.0,
        np.minimum(ty, 1.0 - ty) * 4.0,
    )
    feather = np.clip(feather, 0.0, 1.0)
    orig = arr[y0 : y1 + 1, x0 : x1 + 1].astype(np.float32)
    blended = orig * (1.0 - feather) + patch * feather
    arr[y0 : y1 + 1, x0 : x1 + 1] = np.clip(blended, 0, 255).astype(np.uint8)


def pick_positions(n: int, rng: random.Random):
    pts: list[tuple[float, float]] = []
    min_d = 0.20
    attempts = 0
    while len(pts) < n:
        attempts += 1
        if attempts > 400:
            min_d *= 0.85
            attempts = 0
        x = rng.uniform(X_MIN, X_MAX)
        y = rng.uniform(Y_MIN, Y_MAX)
        if all((x - px) ** 2 + (y - py) ** 2 >= min_d ** 2 for px, py in pts):
            pts.append((x, y))
    return pts


def main():
    sprites = {
        c: Image.open(SPRITE_DIR / f"magic-taco-{c}.png").convert("RGBA")
        for c in TACO_COLORS
    }
    scenes = json.loads(SCENES_JSON.read_text())

    for idx, s in enumerate(scenes):
        sid = s["id"]
        src = PUB / f"{sid}.webp"
        if not src.exists():
            print(f"skip {sid} (missing {src})")
            continue

        # Rename fry-themed world titles
        if s["title"] in TITLE_RENAMES:
            s["title"] = TITLE_RENAMES[s["title"]]

        color = TACO_COLORS[idx % len(TACO_COLORS)]
        s["tacoColor"] = color
        sprite = sprites[color]

        im = Image.open(src).convert("RGB")
        arr = np.array(im)

        # 1. Remove old baked-in sprite
        for b in s.get("fryBoxes", []):
            inpaint_box(arr, b["x"], b["y"], b.get("r", 0.02))

        clean_im = Image.fromarray(arr).convert("RGBA")
        w, h = clean_im.size

        # 2. Composite colored Magic Tacos at fresh scattered positions
        rng = random.Random(hash(f"taco-v2-{sid}") & 0xFFFFFFFF)
        count = s.get("fryCount", len(s.get("fryBoxes", [])))
        new_boxes = []
        for cx, cy in pick_positions(count, rng):
            taco_h = int(rng.uniform(0.044, 0.056) * h)
            scale = taco_h / sprite.height
            tw = max(1, int(sprite.width * scale))
            sp = sprite.resize((tw, taco_h), Image.LANCZOS)
            if rng.random() < 0.5:
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            sp = sp.rotate(rng.uniform(-14, 14), expand=True, resample=Image.BICUBIC)

            px = int(cx * w - sp.width / 2)
            py = int(cy * h - sp.height / 2)

            alpha = sp.split()[3]
            shadow = Image.new("RGBA", sp.size, (0, 0, 0, 0))
            shadow.putalpha(alpha.point(lambda a: int(a * 0.48)))
            shadow = shadow.filter(ImageFilter.GaussianBlur(max(2, taco_h // 20)))
            clean_im.alpha_composite(shadow, (px + max(2, taco_h // 24), py + max(3, taco_h // 18)))
            clean_im.alpha_composite(sp, (px, py))

            new_boxes.append({
                "x": round(cx, 4),
                "y": round(cy, 4),
                "r": round((max(tw, taco_h) * 0.55) / w, 4),
            })

        clean_im.convert("RGB").save(src, "WEBP", quality=86, method=6)
        s["fryBoxes"] = new_boxes

        det_path = DET / f"{sid}.json"
        if det_path.exists():
            det_path.write_text(
                json.dumps({"id": sid, "expected": count, "found": len(new_boxes), "fryBoxes": new_boxes}, indent=2)
            )
        print(f"{sid}: replaced fries with {len(new_boxes)} tacos")

    SCENES_JSON.write_text(json.dumps(scenes, indent=2) + "\n")
    print(f"DONE: updated {len(scenes)} scenes + {SCENES_JSON}")


if __name__ == "__main__":
    main()
