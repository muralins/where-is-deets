"""Composite Deets sprite into all 22 Costa Rica forest scenes, generate reveal images,
and write app/src/data/scenes.json.
"""

from __future__ import annotations

import glob
import json
import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

from catalog import SCENES

ROOT = Path(__file__).resolve().parent.parent
ARTIFACT_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/35d9a013-975f-4a95-b5d7-abe6f9d7b518")
SPRITE_PATH = ROOT / "assets" / "sprite" / "deets.png"
RAW_DIR = ROOT / "assets" / "scenes" / "raw"
PUBLIC_SCENES_DIR = ROOT / "app" / "public" / "scenes"
SCENES_JSON_PATH = ROOT / "app" / "src" / "data" / "scenes.json"

TARGET_W = 2400
TARGET_H = 1340


def find_artifact_image(scene_id: str) -> Path:
    prefix = scene_id.replace("-", "_")
    matches = sorted(ARTIFACT_DIR.glob(f"cartoon_{prefix}_*.jpg"))
    if not matches:
        matches = sorted(ARTIFACT_DIR.glob(f"{prefix}_*.jpg"))
    if not matches:
        raise FileNotFoundError(f"No generated image found for {scene_id} (prefix cartoon_{prefix}_*.jpg)")
    return matches[-1]


def pick_positions(rng: random.Random, count: int) -> list[tuple[float, float, float, float]]:
    """Return list of (nx, ny, height_px, angle_deg) well-spaced across the scene."""
    pts: list[tuple[float, float, float, float]] = []
    min_dist = 0.14
    attempts = 0
    while len(pts) < count and attempts < 2000:
        attempts += 1
        nx = rng.uniform(0.08, 0.92)
        ny = rng.uniform(0.14, 0.88)
        if any(math.hypot(nx - px, (ny - py) / (TARGET_W / TARGET_H)) < min_dist for px, py, _, _ in pts):
            continue
        # Varied height: 48..74 px (blends naturally into busy cartoon jungle)
        h_px = rng.uniform(48, 74)
        angle = rng.uniform(-12, 12)
        pts.append((nx, ny, h_px, angle))
    if len(pts) < count:
        raise RuntimeError(f"Could only place {len(pts)}/{count} sprites")
    return pts


def composite_scene(scene_id: str, title: str, theme: str, count: int, sprite: Image.Image) -> dict:
    src_path = find_artifact_image(scene_id)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_SCENES_DIR.mkdir(parents=True, exist_ok=True)

    bg = Image.open(src_path).convert("RGBA")
    bg = bg.resize((TARGET_W, TARGET_H), Image.LANCZOS)
    bg.convert("RGB").save(RAW_DIR / f"{scene_id}.jpg", quality=92)

    rng = random.Random(scene_id)
    placements = pick_positions(rng, count)

    composited = bg.copy()
    boxes = []

    for nx, ny, h_px, angle in placements:
        scale = h_px / sprite.height
        w_px = max(1, int(round(sprite.width * scale)))
        h_int = max(1, int(round(h_px)))
        sp = sprite.resize((w_px, h_int), Image.LANCZOS).rotate(angle, expand=True, resample=Image.BICUBIC)

        # Subtle drop shadow so Deets sits naturally in the forest
        shadow = Image.new("RGBA", sp.size, (0, 0, 0, 0))
        alpha_ch = sp.split()[3]
        shadow.paste((0, 0, 0, 110), (0, 0), alpha_ch)
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=3))

        cx = int(round(nx * TARGET_W))
        cy = int(round(ny * TARGET_H))
        tl_x = cx - sp.width // 2
        tl_y = cy - sp.height // 2

        composited.alpha_composite(shadow, (tl_x + 2, tl_y + 3))
        composited.alpha_composite(sp, (tl_x, tl_y))

        r_norm = round(max(sp.width, sp.height) / 2 / TARGET_W, 4)
        boxes.append({
            "x": round(nx, 4),
            "y": round(ny, 4),
            "r": max(0.025, r_norm),
        })

    # Save main scene .webp
    out_webp = PUBLIC_SCENES_DIR / f"{scene_id}.webp"
    composited.convert("RGB").save(out_webp, "WEBP", quality=88, method=6)

    # Save reveal .webp with bright highlight rings
    reveal = composited.copy()
    draw = ImageDraw.Draw(reveal)
    for b in boxes:
        cx = int(round(b["x"] * TARGET_W))
        cy = int(round(b["y"] * TARGET_H))
        rad = int(round(max(b["r"] * TARGET_W * 1.45, 44)))
        # Outer dark ring + inner bright yellow ring
        draw.ellipse((cx - rad - 3, cy - rad - 3, cx + rad + 3, cy + rad + 3), outline=(0, 0, 0, 220), width=10)
        draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(255, 215, 0, 255), width=6)

    out_reveal = PUBLIC_SCENES_DIR / f"{scene_id}-reveal.webp"
    reveal.convert("RGB").save(out_reveal, "WEBP", quality=88, method=6)

    return {
        "id": scene_id,
        "title": title,
        "theme": theme,
        "fryCount": count,
        "image": f"/scenes/{scene_id}.webp",
        "fryBoxes": boxes,
    }


def main() -> None:
    # Remove old scenes
    if PUBLIC_SCENES_DIR.exists():
        for old in PUBLIC_SCENES_DIR.glob("*.webp"):
            old.unlink()

    sprite = Image.open(SPRITE_PATH).convert("RGBA")
    catalog = []
    for s in SCENES:
        entry = composite_scene(s.id, s.title, s.theme, s.fry_count, sprite)
        catalog.append(entry)
        print(f"Composited {s.id} ({s.fry_count} Deets)")

    SCENES_JSON_PATH.write_text(json.dumps(catalog, indent=2) + "\n")
    print(f"Wrote {len(catalog)} scenes to {SCENES_JSON_PATH}")


if __name__ == "__main__":
    main()
