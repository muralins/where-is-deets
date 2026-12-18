# Fry-Spy kiosk app

React 19 + Vite + TypeScript + Framer Motion. Deployed to Firebase Hosting site
`fry-spy` on `mattrobn-sandbox`.

```bash
npm install
npm run dev       # local dev server (the leaderboard uses the live Firestore)
npm run build     # -> dist/ (served by Firebase Hosting)
npm run lint
```

| Path | What |
|---|---|
| `src/App.tsx` | phase state machine: name → intro → countdown → playing → results → leaderboard |
| `src/screens/` | one component per phase |
| `src/components/` | zoom/pan scene viewer, brand bar, fry sprite, slideshow, floating food |
| `src/game/` | scene picker + `ASSET_V` cache-buster, stopwatch, Firestore leaderboard, sounds, name generator |
| `src/data/scenes.json` | **generated** by `pipeline/build_catalog_json.py`. Don't edit it by hand. |
| `public/scenes/` | **generated** by `pipeline/optimize.py` and `pipeline/make_reveal_images.py` |
| `public/brand/` | official logos (composited as chrome, never AI-drawn) |

For the full write-up, see [docs/guides/03-game-app.md](../docs/guides/03-game-app.md).
For deploying, see [docs/guides/04-firebase-and-deploy.md](../docs/guides/04-firebase-and-deploy.md).
