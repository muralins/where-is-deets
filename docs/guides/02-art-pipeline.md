# 2 · Art pipeline

All scripts are run **from the repo root** with `python3 pipeline/<script>.py`.
They resolve paths relative to the repo, so the current directory doesn't matter
much, but the commands below assume the repo root.

![Art pipeline](../diagrams/guides/02-art-pipeline.png)

## Prerequisites

```bash
gcloud auth application-default login          # ADC; expires, so re-run when you see RefreshError
export GOOGLE_CLOUD_PROJECT=mattrobn-sandbox    # default in code, but be explicit
pip install google-genai pillow
```

Optional overrides: `GOOGLE_CLOUD_LOCATION` (keep `global`), `FRYSPY_TEXT_MODEL`,
`FRYSPY_IMAGE_MODEL`, `FRYSPY_VISION_MODEL`.

## The chain

| # | Command | Reads | Writes | Cloud? |
|---|---|---|---|---|
| 1 | `generate.py --all-scenes [--force]` | `catalog.py`, `creative_direction.py` | `assets/scenes/raw/<id>.png` (2K master), `assets/scenes/preview/<id>.jpg`, `output/manifest.json` | Vertex AI |
| 2 | `make_fry_sprite.py` *(only if the sprite changes)* | | `assets/sprite/magic-fry.png` | |
| 3 | `composite_fries.py` | raw masters, sprite | **overwrites** `assets/scenes/raw/<id>.png`, writes `assets/detect/<id>.json` | |
| 4 | `optimize.py` | raw masters (scenes + characters) | `app/public/scenes/<id>.webp`, `app/public/characters/<id>.webp` | |
| 5 | `build_catalog_json.py` | `catalog.py`, `assets/detect/*.json` | `app/src/data/scenes.json` | |
| 6 | `make_reveal_images.py` | `scenes.json`, `app/public/scenes/<id>.webp` | `app/public/scenes/<id>-reveal.webp` | |

Then bump `ASSET_V` in `app/src/game/scenes.ts`, build and deploy (see [guide 4](04-firebase-and-deploy.md)).

### Step 1: generate (two-step Gemini)

`genai_pipeline.generate_to_files` does three things:

1. **`craft_prompt`** sends the scene brief as the user message, with
   `SCENE_CREATIVE_DIRECTION` as the system instruction, to `gemini-3.1-pro-preview`
   (temperature 0.55). It fails if the reply is under 120 characters.
2. **`render_image`** sends the crafted prompt to `gemini-3.1-flash-image-preview`
   with `response_modalities=["TEXT","IMAGE"]`, `aspect_ratio="16:9"` and
   `image_size="2K"`.
3. It saves the PNG master and a 1400 px JPEG preview.

Calls retry up to 4 times with exponential backoff (5 s, 10 s, 20 s). Auth errors,
404s and invalid-argument errors fail immediately. The HTTP timeout is 180 s.

Useful flags:

```bash
python3 pipeline/generate.py --list                          # scenes, fry counts, themes, characters
python3 pipeline/generate.py --scene pirate-cove --dry-run   # Step 1 only: print the crafted prompt (cheap)
python3 pipeline/generate.py --scene pirate-cove --force     # re-render one scene
python3 pipeline/generate.py --scene pirate-cove --variants 3 --force   # -> pirate-cove.png, __v2, __v3
python3 pipeline/generate.py --all-scenes --workers 3        # skips scenes that already have a master
python3 pipeline/generate.py --all-characters                # the 5 mascots
```

`--variants N` writes `<id>__v2.png` and so on next to `<id>.png`. If you prefer a
variant, rename it to `<id>.png` before compositing, because the later steps only
read `<id>.png`. `--with-ref` passes the hero fry image as a style reference.
It belongs to the old painted-fry approach and is not needed with compositing.

Every run appends to `output/manifest.json`, keyed by `<id>__v<n>`. Each entry
records the crafted prompt, so you can see exactly what produced a given image.

### Step 3: composite (⚠ destructive)

`composite_fries.py` picks `fry_count` centers inside the band
`x ∈ [0.06, 0.94]`, `y ∈ [0.17, 0.90]`. The edges are left clear because the game
frame overlaps them. Centers start at least 0.20 apart, and the minimum gap
relaxes if the scene gets crowded. Each fry is 5.8–7.5% of the image height,
flipped at random, rotated by ±14°, and given a soft drop shadow. The random seed
comes from the scene id, so re-running on the **same clean master** puts the fries
in the same places.

It writes the composited image **back over the master**. If you run it again,
you get a second set of fries. To change fry size or count:

```bash
# edit fry_h range in composite_fries.py, or fry_count in catalog.py
python3 pipeline/generate.py --all-scenes --force   # fresh decoy-only masters (costs a full render)
python3 pipeline/composite_fries.py
```

> Tip: before step 3, copy `assets/scenes/raw/` to `assets/scenes/raw-clean/`
> (git-ignored is fine). You can then re-composite from the copy without paying
> for new renders.

### Steps 4–6: web export

- `optimize.py` caps scenes at 2400 px wide (WebP, quality 82, method 6) and
  characters at 900 px. The app assumes every scene has the aspect ratio
  **2400 × 1340** (`DEFAULT_ASPECT` in `GameScreen.tsx` and `ZoomPanImage.tsx`).
- `build_catalog_json.py` is pure Python and needs no GCP access. Run it after
  **any** edit to `catalog.py`.
- `make_reveal_images.py` draws a white ring plus a blue ring (`#1FA2FF`) around
  each fry, straight into a copy of the WebP. The results screen shows this image,
  so the app never has to line up overlay circles itself.

## QA and diagnostics

| Script | Use |
|---|---|
| `overlay_check.py [id ...]` | Draws the recorded fry positions on the master, writing `assets/detect/overlay/<id>.jpg`. Check visually that every circle sits on a fry. |
| `detect_fries.py` / `detect_fries_tiled.py` | Older approach: find fries with a Gemini vision pass, either whole-image or on a 3×2 overlapping grid. These **overwrite** `assets/detect/*.json`, so don't run them after compositing. |
| `diag.py` | Probes model × location × size combinations to find one that returns images. Use it when renders start failing with 429 or 404. |

## Editing content

- **Scene briefs:** `pipeline/catalog.py`. Keep briefs concrete: name the regions,
  list the gags, and say what the buildings are made of. The creative direction
  adds the style, the decoy-fry rules and the AVOID list.
- **Style rules for every scene:** `SCENE_CREATIVE_DIRECTION` in
  `pipeline/creative_direction.py`.
- **Mascot look:** the `MAGIC_FRY` string, which is shared by the scene and
  character prompts, and `make_fry_sprite.py`, which draws the in-game sprite.
  Keep the two consistent.

## Cost and time

From `output/manifest.json`, one scene takes about 45–55 s end to end. With 3
workers, all 22 scenes take roughly 6–8 minutes. Use `--dry-run` while you work
on a brief: it runs only the text model, which is much cheaper.
