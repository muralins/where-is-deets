"""Emit app/src/data/scenes.json from the Python catalog (single source of truth).

Run after editing catalog.py, and again after detect_fries.py (which merges in the
fryBoxes). Pure Python -- no GCP needed.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from catalog import SCENES  # noqa: E402

DEST = ROOT / "app" / "src" / "data" / "scenes.json"
DETECT_DIR = ROOT / "assets" / "detect"


def main():
    out = []
    for s in SCENES:
        boxes = []
        det = DETECT_DIR / f"{s.id}.json"
        if det.exists():
            try:
                boxes = json.loads(det.read_text()).get("fryBoxes", [])
            except Exception:  # noqa: BLE001
                boxes = []
        out.append({
            "id": s.id,
            "title": s.title,
            "theme": s.theme,
            "fryCount": s.fry_count,
            "image": f"/scenes/{s.id}.webp",
            "fryBoxes": boxes,  # [{x,y} normalized 0..1 centers] filled by detection
        })
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(json.dumps(out, indent=2))
    print(f"wrote {DEST} ({len(out)} scenes, {sum(1 for o in out if o['fryBoxes'])} with boxes)")


if __name__ == "__main__":
    main()
