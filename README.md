# 🌿 Where is Deets? · Costa Rica Rainforest Hunt

A Where's-Waldo-style seek-and-find game set across **22 photorealistic Costa Rica forest scenes** spanning **Arenal**, **La Fortuna**, and **Monteverde**. Players race a count-up timer to spot hidden instances of **Deets** and top the per-world and all-time leaderboards.

## Quick start

```bash
# 1. Run the game locally (Firestore leaderboard is optional; configure app/.env from app/.env.example)
cd app && npm install && npm run dev

# 2. Re-composite Deets & regenerate reveal images (e.g., after swapping assets/sprite/deets.png)
pip install pillow numpy
python3 pipeline/composite_deets.py

# 3. Build & lint
npm --prefix app run build
npm --prefix app run lint
```

## Swapping Deets with a Real Photo

Replace `assets/sprite/deets.png` (and `app/public/deets.png`) with a transparent-background PNG cutout of Deets, then re-run:

```bash
python3 pipeline/composite_deets.py
```

This updates all 22 scenes in `app/public/scenes/` (`*.webp` and `*-reveal.webp`) and `app/src/data/scenes.json`.
