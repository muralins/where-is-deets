"""Render the guide diagrams with the gemini-diagramming two-step pipeline.

Each diagram is described in specs/<name>.txt. All of them share the
Fry-Spy creative direction in specs/creative_direction_fryspy.md.

  python3 docs/diagrams/guides/render.py --dry-run            # Step 1 only: writes specs/<name>.prompt.txt
  python3 docs/diagrams/guides/render.py                      # all diagrams
  python3 docs/diagrams/guides/render.py 03-game-flow         # just one
  python3 docs/diagrams/guides/render.py --reuse-prompt       # render the reviewed prompts as-is

Needs: gcloud ADC (gcloud auth application-default login), GOOGLE_CLOUD_PROJECT,
google-genai, Pillow, and the gemini-diagramming skill (GEMINI_DIAGRAMMING_DIR,
default ~/.claude/skills/gemini-diagramming).

The full-resolution master goes to masters/ (git-ignored). The committed PNG is
downscaled to DOC_WIDTH so the repo stays lean.
"""
from __future__ import annotations

import argparse
import os
import sys
from io import BytesIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPECS = HERE / "specs"
MASTERS = HERE / "masters"
DOC_WIDTH = 2752

SKILL_DIR = Path(os.environ.get("GEMINI_DIAGRAMMING_DIR", Path.home() / ".claude/skills/gemini-diagramming"))
if not (SKILL_DIR / "tools" / "standalone_pipeline.py").exists():
    sys.exit(f"gemini-diagramming not found at {SKILL_DIR}. Set GEMINI_DIAGRAMMING_DIR to the skill folder.")
sys.path.insert(0, str(SKILL_DIR))

from google import genai  # noqa: E402
from PIL import Image  # noqa: E402
from tools.standalone_pipeline import craft_image_prompt, render_image  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*", help="spec names (default: all)")
    ap.add_argument("--dry-run", action="store_true", help="Step 1 only; write the crafted prompt")
    ap.add_argument("--size", default="4K", choices=["1K", "2K", "4K"])
    ap.add_argument("--reuse-prompt", action="store_true", help="render the reviewed specs/<name>.prompt.txt instead of re-crafting")
    args = ap.parse_args()

    project = os.environ.get("GOOGLE_CLOUD_PROJECT")
    if not project:
        sys.exit("Set GOOGLE_CLOUD_PROJECT (e.g. mattrobn-sandbox).")

    names = args.names or sorted(p.stem for p in SPECS.glob("*.txt") if not p.stem.endswith(".prompt"))
    direction = (SPECS / "creative_direction_fryspy.md").read_text()
    client = genai.Client(vertexai=True, project=project, location="global")

    for name in names:
        description = (SPECS / f"{name}.txt").read_text()
        prompt_file = SPECS / f"{name}.prompt.txt"
        if args.reuse_prompt:
            if not prompt_file.exists():
                sys.exit(f"--reuse-prompt: {prompt_file} missing. Run --dry-run {name} first.")
            prompt = prompt_file.read_text()
        else:
            prompt = craft_image_prompt(client, description, direction)
            prompt_file.write_text(prompt)
        print(f"[{name}] prompt: {len(prompt)} chars")
        if args.dry_run:
            continue
        png = render_image(client, prompt, image_size=args.size)
        MASTERS.mkdir(exist_ok=True)
        (MASTERS / f"{name}.png").write_bytes(png)
        img = Image.open(BytesIO(png)).convert("RGB")
        if img.width > DOC_WIDTH:
            img = img.resize((DOC_WIDTH, round(img.height * DOC_WIDTH / img.width)), Image.LANCZOS)
        out = HERE / f"{name}.png"
        img.save(out, optimize=True)
        print(f"[{name}] wrote {out.relative_to(HERE.parents[2])} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
