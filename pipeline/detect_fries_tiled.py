"""Higher-recall Magic-Fry detection via image tiling.

The fries are deliberately tiny, so whole-image detection misses many. We split
each scene into an overlapping grid, detect per tile (where each fry is large
relative to the tile), map boxes back to global coords, and dedupe. Writes the
same assets/detect/<id>.json shape consumed by build_catalog_json.py.
"""
from __future__ import annotations

import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

from genai_pipeline import get_client, VISION_MODEL, LOGGER, _retry  # noqa: E402
from creative_direction import DETECTION_INSTRUCTION  # noqa: E402
from catalog import SCENES  # noqa: E402

RAW = ROOT / "assets" / "scenes" / "raw"
DET = ROOT / "assets" / "detect"

COLS, ROWS = 3, 2
OVERLAP = 0.12
DEDUP_DIST = 0.028  # normalized distance to treat two hits as the same fry


def tile_boxes(w: int, h: int):
    tw, th = w / COLS, h / ROWS
    ox, oy = tw * OVERLAP, th * OVERLAP
    for r in range(ROWS):
        for c in range(COLS):
            x0 = max(0, int(c * tw - ox))
            y0 = max(0, int(r * th - oy))
            x1 = min(w, int((c + 1) * tw + ox))
            y1 = min(h, int((r + 1) * th + oy))
            yield x0, y0, x1, y1


def parse(text: str):
    m = re.search(r"\[.*\]", text or "", re.DOTALL)
    if not m:
        return []
    try:
        arr = json.loads(m.group(0))
    except Exception:  # noqa: BLE001
        return []
    out = []
    for it in arr:
        if isinstance(it, dict):
            b = it.get("box_2d") or it.get("box")
            if b and len(b) == 4:
                out.append(b)
    return out


def detect_scene(client, scene):
    from google.genai import types

    img = Image.open(RAW / f"{scene.id}.png").convert("RGB")
    w, h = img.size
    hits = []
    for (x0, y0, x1, y1) in tile_boxes(w, h):
        crop = img.crop((x0, y0, x1, y1))
        tw, th = x1 - x0, y1 - y0
        buf = BytesIO()
        crop.save(buf, "JPEG", quality=90)
        data = buf.getvalue()

        def call():
            return client.models.generate_content(
                model=VISION_MODEL,
                contents=[types.Part.from_bytes(data=data, mime_type="image/jpeg"), DETECTION_INSTRUCTION],
                config=types.GenerateContentConfig(temperature=0.0),
            )

        try:
            resp = _retry(call, op=f"{scene.id}-tile")
        except Exception as exc:  # noqa: BLE001
            LOGGER.warning("tile fail %s: %s", scene.id, str(exc)[:120])
            continue
        for (ymin, xmin, ymax, xmax) in parse(resp.text):
            cx = (x0 + (xmin + xmax) / 2 / 1000 * tw) / w
            cy = (y0 + (ymin + ymax) / 2 / 1000 * th) / h
            rr = max((xmax - xmin) / 1000 * tw, (ymax - ymin) / 1000 * th) / 2 / w
            if 0 <= cx <= 1 and 0 <= cy <= 1:
                hits.append({"x": round(cx, 4), "y": round(cy, 4), "r": round(min(max(rr, 0.018), 0.06), 4)})

    dedup = []
    for b in hits:
        if all((b["x"] - d["x"]) ** 2 + (b["y"] - d["y"]) ** 2 > DEDUP_DIST ** 2 for d in dedup):
            dedup.append(b)
    DET.mkdir(parents=True, exist_ok=True)
    (DET / f"{scene.id}.json").write_text(json.dumps(
        {"id": scene.id, "expected": scene.fry_count, "found": len(dedup), "fryBoxes": dedup}, indent=2,
    ))
    return {"id": scene.id, "found": len(dedup), "expected": scene.fry_count}


def main():
    client = get_client()
    todo = [s for s in SCENES if (RAW / f"{s.id}.png").exists()]
    LOGGER.info("tiled detection on %d scenes (%dx%d tiles)", len(todo), COLS, ROWS)
    results = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(detect_scene, client, s): s.id for s in todo}
        for fut in as_completed(futs):
            r = fut.result()
            results.append(r)
            LOGGER.info("%s -> found %d / expected %d", r["id"], r["found"], r["expected"])
    LOGGER.info("DONE tiled: %d scenes, avg found %.1f",
                len(results), sum(r["found"] for r in results) / max(len(results), 1))


if __name__ == "__main__":
    main()
