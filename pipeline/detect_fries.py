"""Locate the hidden Magic Fries in each scene (for the end-of-game reveal).

Runs a Gemini vision pass (gemini-3.1-pro-preview) per scene, parses normalized
boxes, writes assets/detect/<id>.json. Best-effort: the reveal degrades
gracefully if a scene has no boxes. Re-run build_catalog_json.py afterwards.
"""
from __future__ import annotations

import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

from genai_pipeline import get_client, VISION_MODEL, LOGGER, _retry  # noqa: E402
from creative_direction import DETECTION_INSTRUCTION  # noqa: E402
from catalog import SCENES  # noqa: E402

RAW = ROOT / "assets" / "scenes" / "raw"
DET = ROOT / "assets" / "detect"


def parse_boxes(text: str) -> list[dict]:
    if not text:
        return []
    m = re.search(r"\[.*\]", text, re.DOTALL)
    if not m:
        return []
    try:
        arr = json.loads(m.group(0))
    except Exception:  # noqa: BLE001
        return []
    boxes = []
    for it in arr:
        if not isinstance(it, dict):
            continue
        b = it.get("box_2d") or it.get("box")
        if not b or len(b) != 4:
            continue
        ymin, xmin, ymax, xmax = b
        cx = (xmin + xmax) / 2 / 1000.0
        cy = (ymin + ymax) / 2 / 1000.0
        r = max(xmax - xmin, ymax - ymin) / 2 / 1000.0
        boxes.append({
            "x": round(cx, 4), "y": round(cy, 4),
            "r": round(max(r, 0.02), 4),
            "confidence": it.get("confidence", 1),
        })
    return boxes


def detect_one(client, scene) -> dict:
    img = RAW / f"{scene.id}.png"
    if not img.exists():
        return {"id": scene.id, "status": "no-image"}
    from google.genai import types

    data = img.read_bytes()

    def call():
        return client.models.generate_content(
            model=VISION_MODEL,
            contents=[types.Part.from_bytes(data=data, mime_type="image/png"), DETECTION_INSTRUCTION],
            config=types.GenerateContentConfig(temperature=0.0),
        )

    try:
        resp = _retry(call, op=f"detect-{scene.id}")
        boxes = parse_boxes(resp.text or "")
    except Exception as exc:  # noqa: BLE001
        LOGGER.error("detect failed %s: %s", scene.id, str(exc)[:200])
        return {"id": scene.id, "status": "error"}

    DET.mkdir(parents=True, exist_ok=True)
    (DET / f"{scene.id}.json").write_text(json.dumps(
        {"id": scene.id, "expected": scene.fry_count, "found": len(boxes), "fryBoxes": boxes}, indent=2,
    ))
    return {"id": scene.id, "status": "ok", "found": len(boxes), "expected": scene.fry_count}


def main():
    client = get_client()
    todo = [s for s in SCENES if (RAW / f"{s.id}.png").exists()]
    LOGGER.info("detecting fries in %d scenes with model=%s", len(todo), VISION_MODEL)
    results = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(detect_one, client, s): s.id for s in todo}
        for fut in as_completed(futs):
            r = fut.result()
            results.append(r)
            LOGGER.info("%s -> %s (found %s / expected %s)", r["id"], r["status"], r.get("found", "-"), r.get("expected", "-"))
    ok = [r for r in results if r["status"] == "ok"]
    LOGGER.info("DONE detect: %d scenes, %d matched expected count",
                len(ok), sum(1 for r in ok if r.get("found") == r.get("expected")))


if __name__ == "__main__":
    main()
