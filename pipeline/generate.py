"""Fry-Spy generator CLI.

Examples:
  # Validate a scene's crafted prompt cheaply (Step 1 only):
  python pipeline/generate.py --scene mcvegas-strip --dry-run

  # Generate one scene / one character:
  python pipeline/generate.py --scene mcvegas-strip
  python pipeline/generate.py --character magic-fry-hero

  # Generate everything (parallel), skipping anything already rendered:
  python pipeline/generate.py --all-characters
  python pipeline/generate.py --all-scenes

  # Force a rebuild, or make N variants to choose the best from:
  python pipeline/generate.py --scene mcvegas-strip --force --variants 2

  # Use the hero fry as a visual reference for hidden-fry consistency:
  python pipeline/generate.py --all-scenes --with-ref
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

from genai_pipeline import (  # noqa: E402
    get_client, generate_to_files, LOGGER, IMAGE_MODEL, TEXT_MODEL,
)
from creative_direction import SCENE_CREATIVE_DIRECTION, CHARACTER_CREATIVE_DIRECTION  # noqa: E402
from catalog import SCENES, CHARACTERS, scene_by_id  # noqa: E402


def scene_brief(s):
    """Scene brief with the exact Magic Taco count injected."""
    return (
        f"{s.brief}\n\n"
        f"NUMBER OF MAGIC TACOS TO HIDE IN THIS SCENE: {s.fry_count} "
        f"(composited afterwards — do not draw sunglasses on any taco)."
    )

SCENE_RAW = ROOT / "assets" / "scenes" / "raw"
SCENE_PREVIEW = ROOT / "assets" / "scenes" / "preview"
CHAR_RAW = ROOT / "assets" / "characters" / "raw"
CHAR_PREVIEW = ROOT / "assets" / "characters" / "preview"
MANIFEST = ROOT / "output" / "manifest.json"
HERO_REF = CHAR_RAW / "magic-fry-hero.png"


def _paths(kind: str, base_id: str, variant: int):
    suffix = "" if variant <= 1 else f"__v{variant}"
    if kind == "scene":
        return SCENE_RAW / f"{base_id}{suffix}.png", SCENE_PREVIEW / f"{base_id}{suffix}.jpg"
    return CHAR_RAW / f"{base_id}{suffix}.png", CHAR_PREVIEW / f"{base_id}{suffix}.jpg"


def _load_ref():
    if HERO_REF.exists():
        return [HERO_REF.read_bytes()]
    return None


def _job(client, kind, item, brief, creative_direction, variant, force, dry_run, with_ref):
    master, preview = _paths(kind, item.id, variant)
    if master.exists() and not force and not dry_run:
        return {"id": item.id, "variant": variant, "status": "skipped", "master": str(master)}
    refs = _load_ref() if (with_ref and kind == "scene") else None
    t0 = time.time()
    try:
        prompt = generate_to_files(
            client, brief, creative_direction, master, preview,
            reference_images=refs, dry_run=dry_run,
        )
        return {
            "id": item.id, "variant": variant,
            "status": "dry-run" if dry_run else "ok",
            "secs": round(time.time() - t0, 1),
            "prompt": prompt, "master": str(master),
        }
    except Exception as exc:  # noqa: BLE001
        LOGGER.error("FAILED %s v%d: %s", item.id, variant, str(exc)[:300])
        return {"id": item.id, "variant": variant, "status": "error", "error": str(exc)[:500]}


def main():
    ap = argparse.ArgumentParser(description="Fry-Spy image generator")
    ap.add_argument("--scene", help="scene id")
    ap.add_argument("--character", help="character id")
    ap.add_argument("--all-scenes", action="store_true")
    ap.add_argument("--all-characters", action="store_true")
    ap.add_argument("--variants", type=int, default=1, help="how many variants to render")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="Step 1 only (no image)")
    ap.add_argument("--with-ref", action="store_true", help="use hero fry as reference for scenes")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list:
        print("SCENES:")
        for s in SCENES:
            print(f"  {s.id:32s} fries={s.fry_count} theme={s.theme}")
        print("CHARACTERS:")
        for c in CHARACTERS:
            print(f"  {c.id}")
        return

    # Build the work list: (kind, item, brief, creative_direction)
    work = []
    if args.scene:
        s = scene_by_id(args.scene)
        work.append(("scene", s, scene_brief(s), SCENE_CREATIVE_DIRECTION))
    if args.character:
        c = next(c for c in CHARACTERS if c.id == args.character)
        work.append(("character", c, c.brief, CHARACTER_CREATIVE_DIRECTION))
    if args.all_scenes:
        work += [("scene", s, scene_brief(s), SCENE_CREATIVE_DIRECTION) for s in SCENES]
    if args.all_characters:
        work += [("character", c, c.brief, CHARACTER_CREATIVE_DIRECTION) for c in CHARACTERS]
    if not work:
        ap.error("nothing to do: pass --scene/--character/--all-scenes/--all-characters/--list")

    # Expand by variants.
    tasks = [(k, it, br, cd, v) for (k, it, br, cd) in work for v in range(1, args.variants + 1)]

    LOGGER.info("models: text=%s image=%s | tasks=%d workers=%d dry_run=%s with_ref=%s",
                TEXT_MODEL, IMAGE_MODEL, len(tasks), args.workers, args.dry_run, args.with_ref)

    client = get_client()
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {
            pool.submit(_job, client, k, it, br, cd, v, args.force, args.dry_run, args.with_ref): (it.id, v)
            for (k, it, br, cd, v) in tasks
        }
        for fut in as_completed(futs):
            res = fut.result()
            results.append(res)
            LOGGER.info("[%d/%d] %s v%s -> %s", len(results), len(tasks),
                        res["id"], res["variant"], res["status"])

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    existing = {}
    if MANIFEST.exists():
        try:
            existing = json.loads(MANIFEST.read_text())
        except Exception:  # noqa: BLE001
            existing = {}
    for r in results:
        existing[f"{r['id']}__v{r['variant']}"] = r
    MANIFEST.write_text(json.dumps(existing, indent=2))

    ok = sum(1 for r in results if r["status"] in ("ok", "dry-run"))
    skip = sum(1 for r in results if r["status"] == "skipped")
    err = [r for r in results if r["status"] == "error"]
    LOGGER.info("DONE: %d ok, %d skipped, %d errors", ok, skip, len(err))
    for e in err:
        LOGGER.error("  error %s: %s", e["id"], e.get("error", "")[:200])


if __name__ == "__main__":
    main()
