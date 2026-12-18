# 5 · Runbook: add or replace a world

Follow these steps end to end to add a new world, or to re-roll one you don't
like. Run them from the repo root.

## Add a new world

1. **Write the brief.** Add a `Scene(...)` to `SCENES` in `pipeline/catalog.py`:
   ```python
   Scene("robot-factory", "Robo-Fry Factory", "wacky", 7,
       "A cheerful robot factory... Regions: ... Gags: ..."),
   ```
   The id must be a URL-safe slug. `fry_count` should be 6–8. Name the regions
   and gags concretely.
2. **Check the prompt cheaply:**
   `python3 pipeline/generate.py --scene robot-factory --dry-run`
   Read the crafted prompt. If it drifts, tighten the brief and run it again.
3. **Render 2–3 variants and pick one:**
   `python3 pipeline/generate.py --scene robot-factory --variants 3`
   Look at `assets/scenes/preview/robot-factory*.jpg`. If you prefer a `__vN`
   variant, rename that master to `robot-factory.png`.
4. **Keep a clean copy** (optional, but it saves a re-render later):
   `cp assets/scenes/raw/robot-factory.png assets/scenes/raw-clean/`
5. **Composite the fries.** `composite_fries.py` processes **every** scene that
   has a master, and it overwrites them. Running it over scenes that already
   have fries would add a second set. Either composite only the new scene:
   ```bash
   python3 - <<'PY'
   import random, sys; sys.path.insert(0, "pipeline")
   from PIL import Image
   import composite_fries as cf
   from catalog import scene_by_id
   s = scene_by_id("robot-factory")
   sprite = Image.open(cf.SPRITE).convert("RGBA")
   print(cf.composite(s, sprite, random.Random(hash(s.id) & 0xFFFFFFFF)))
   PY
   ```
   or regenerate every master with `--force` first and then run the full script.
6. **QA:** `python3 pipeline/overlay_check.py robot-factory`. Then open
   `assets/detect/overlay/robot-factory.jpg` and check that every circle sits on
   a fry and no fry is hidden under the frame.
7. **Export:**
   ```bash
   python3 pipeline/optimize.py
   python3 pipeline/build_catalog_json.py
   python3 pipeline/make_reveal_images.py
   ```
8. **Bust the cache:** bump `ASSET_V` in `app/src/game/scenes.ts` and the
   "build N" label in `app/src/App.tsx`.
9. **Try it locally:** run `npm --prefix app run dev` and keep pressing **Next
   World** until the new world comes up.
10. **Deploy:** follow [guide 4](04-firebase-and-deploy.md#ship-a-build).
11. **Docs:** convert `app/public/scenes/<id>.webp` to `docs/worlds/<id>.png`
    (2400 × 1340) and add a row for it in `docs/OVERVIEW.md`.

## Replace an existing world's art

Same steps, but in step 3 use
`python3 pipeline/generate.py --scene <id> --force`. The new master won't have
any fries, so in step 5 composite just that scene.

## Remove a world

Delete its `Scene(...)` from `catalog.py`, then run `build_catalog_json.py`,
build and deploy. The old WebP files in `app/public/scenes/` do no harm, but
delete them to keep the bundle lean. Old scores for that world stay in Firestore
and still count towards the all-time board.
