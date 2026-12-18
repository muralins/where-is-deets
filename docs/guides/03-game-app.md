# 3 · Game app

`app/` is a React 19 + Vite + TypeScript single-page app, animated with Framer
Motion. It has no router. One `phase` value in `App.tsx` decides which screen is
shown, and `AnimatePresence` cross-fades between screens.

```bash
cd app
npm install
npm run dev       # http://localhost:5173 (hot reload). The leaderboard reads/writes the LIVE Firestore.
npm run build     # tsc -b && vite build -> app/dist
npm run lint
```

![Game flow](../diagrams/guides/03-game-flow.png)

## Screens and phases

`Phase = 'name' | 'intro' | 'countdown' | 'playing' | 'results' | 'leaderboard'`
(`src/game/types.ts`)

| Phase | Screen | What happens | Next |
|---|---|---|---|
| `name` | `NameScreen.tsx` | Player types a name or presses **Surprise Me** (`game/nameGen.ts`, wholesome McDonald's-themed names). Food floats in the background and a slideshow of the worlds plays. | `intro` |
| `intro` | `IntroScreen.tsx` | Family Day welcome screen with the WWC banner and how-to-play. | `countdown` (Play) or `name` (Start over) |
| `countdown` | `CountdownScreen.tsx` | 5-4-3-2-1 at 850 ms per beat. `App.tsx` preloads the next scene image during this phase. | `playing` |
| `playing` | `GameScreen.tsx` | Random scene inside the branded frame. The count-up stopwatch starts once the image has loaded. Tap to find, zoom with ＋/－, drag to pan. | `results` |
| `results` | `ResultsScreen.tsx` | Confetti and the time, plus the `-reveal.webp` image with every fry circled. **Save** writes the score. | `leaderboard` (save) or `countdown` (play again) |
| `leaderboard` | `LeaderboardScreen.tsx` | Top 8 for this world and top 8 overall. The player's own row is highlighted. | `countdown` (Next World) or `name` (Start over) |

Every screen has a home button that goes back to `name`. "Play again" and
"Next World" call `pickRandomScene(prevId)`, which never repeats the scene that
was just played.

## Gameplay rules (`GameScreen.tsx`)

- **Target** is `scene.fryBoxes.length`. These positions come from `scenes.json`,
  which the pipeline generates.
- **Tap-to-find:** `ZoomPanImage` reports each tap as image-normalized `(nx, ny)`.
  The game looks for the nearest fry that hasn't been found yet within
  `HIT = 0.05` of the image width. Before measuring, it divides the y-distance by
  `DEFAULT_ASPECT` (2400/1340) so the hit zone is round. On a hit, a circle is
  drawn where the player tapped and a pop sound plays.
- **Auto-finish:** when every fry is found, the round ends 800 ms later with the
  win sound.
- **Give up / done:** pressing **I'm Done!** or **Space** ends the round straight
  away.
- **Timer:** `useStopwatch` returns a count-up time in milliseconds.
  `formatTime` displays it as `s.d` under a minute and `m:ss.d` above.

## Scene data and cache-busting

`src/game/scenes.ts` imports `src/data/scenes.json` and adds `?v=ASSET_V` to
every image URL. Hosting caches images for an hour, and the filenames never
change, so **bump `ASSET_V` whenever the art changes**. The results screen
derives its image URL from the scene image (`<id>.webp` → `<id>-reveal.webp`),
so the reveal image carries the same version.

## Leaderboard (`src/game/leaderboard.ts`)

| Function | Query | Index |
|---|---|---|
| `saveScore` | `addDoc(scores, {name≤24, sceneId, sceneTitle, timeMs, fryCount, createdAt: serverTimestamp()})` | |
| `sceneLeaderboard(id, 8)` | `where sceneId == id` · `orderBy timeMs asc` · `limit 8` | composite `sceneId ASC, timeMs ASC` (`firestore.indexes.json`) |
| `overallLeaderboard(8)` | `orderBy timeMs asc` · `limit 8` | single-field (automatic) |

The players aren't signed in. Firestore rules (see [guide 4](04-firebase-and-deploy.md))
check the shape of each new score and block updates and deletes.

## Branding and chrome

- `components/BrandBar.tsx`, `Logos.tsx` and `PoweredBy.tsx` show the official
  McDonald's, Google and WWC artwork from `public/brand/`. **Never** ask the AI
  to draw these.
- `components/FrySprite.tsx` is the in-game Magic Fry badge. It matches the
  composited sprite.
- `theme.css` and `index.css` hold the colours and fonts (McDonald's red
  `#DA291C`, golden yellow `#FFC72C`).
- `game/sound.ts` is a small WebAudio sound kit with no audio files. It does
  nothing if audio isn't available.
- The "build N" label in the bottom-right corner (`App.tsx`) is there so you can
  confirm at a glance which build a kiosk is running. Bump it when you deploy.

## Known limitations

These are recorded here deliberately. They are fine for a supervised booth but
worth fixing before any unsupervised or public reuse.

1. **The leaderboard doesn't check that the player actually found the fries.**
   **I'm Done!** or **Space** ends the round right away, and **Save** stores
   that time whatever the number of fries found. A 0.3-second "win" can go
   straight to the top of both boards. To fix this, pass the found count from
   `GameScreen` through `App` to `ResultsScreen`, and only offer Save when
   `found == fryCount`, or rank by fries found first and time second. Also
   enforce it in `firestore.rules`, for example a minimum plausible `timeMs`
   and a `found` field that must equal `fryCount`. Rules alone can't stop a
   client that fakes its data. Real enforcement would need App Check or a
   server-side check.
2. **Failed saves fail silently.** If `saveScore` throws (offline, or a rules
   rejection), `ResultsScreen` logs the error to the console and still moves on
   to the leaderboard. If the leaderboard query fails, the table shows up empty.
   Watch the browser console at the booth if scores seem to be missing.
3. **Names aren't moderated.** The only check is length (1–24 characters). Clean
   up bad entries by hand (see [guide 4](04-firebase-and-deploy.md#cleaning-up-scores)).
