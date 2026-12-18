# 4 · Firebase & deploy

| | |
|---|---|
| Project | `mattrobn-sandbox` (`.firebaserc` default) |
| Hosting site | `fry-spy` → https://fry-spy.web.app |
| Public dir | `app/dist` (SPA rewrite `** → /index.html`) |
| Firestore | `(default)` database, **shared with `wwc-creator-kiosk`** |

![Deploy flow](../diagrams/guides/04-deploy.png)

## Ship a build

```bash
# 0. If art changed: run the pipeline (guide 2), then bump ASSET_V in app/src/game/scenes.ts
# 1. Bump the "build N" label in app/src/App.tsx (lets you confirm what a kiosk is running)
npm --prefix app run build
GOOGLE_CLOUD_QUOTA_PROJECT=mattrobn-sandbox \
  npx firebase-tools deploy --only hosting --project mattrobn-sandbox
```

Deploy `--only hosting` unless you have actually changed the rules or indexes.
Then read the next section before including `firestore`.

### Auth for firebase-tools

firebase-tools keeps **its own** token (`~/.config/configstore/firebase-tools.json`)
and doesn't use gcloud ADC. If a deploy fails with *"credentials no longer
valid"*, either run `npx firebase-tools login --reauth`, or deploy headlessly
with your ADC:

```bash
mv ~/.config/configstore/firebase-tools.json ~/.config/configstore/firebase-tools.json.bak
export GOOGLE_APPLICATION_CREDENTIALS=$HOME/.config/gcloud/application_default_credentials.json
export GOOGLE_CLOUD_QUOTA_PROJECT=mattrobn-sandbox
npx firebase-tools deploy --only hosting --project mattrobn-sandbox
```

## Shared Firestore rules

Firestore allows **one ruleset per database**. The `(default)` database on
`mattrobn-sandbox` is also used by **`wwc-creator-kiosk`**, for its `configs`,
`admins`, `ticker-events`, `heartbeats` and sweepstakes collections. Deploying
the rules **replaces** the live ruleset completely.

- `firestore.rules` in this repo is the **union** of the kiosk's rules and the
  Fry-Spy `scores` rule. Don't trim it.
- Before you deploy `--only firestore`, diff the kiosk block against
  `repos/wwc-creator-kiosk/firestore.rules` and copy across anything that has
  changed there.
- On 2026-06-03, a Fry-Spy deploy that contained only `/scores` locked the kiosk
  out of its data.
- Long-term fix: move Fry-Spy to its own **named** Firestore database. Then
  `firebase.json` can point at a ruleset that belongs to Fry-Spy alone.

```bash
# Only when rules or indexes changed, and only after the diff above:
GOOGLE_CLOUD_QUOTA_PROJECT=mattrobn-sandbox \
  npx firebase-tools deploy --only firestore --project mattrobn-sandbox
```

`firestore.indexes.json` defines the composite index on `scores (sceneId ASC,
timeMs ASC)` that the per-world leaderboard needs.

## Cache headers (why players saw stale art)

By default, Firebase Hosting caches **everything**, including `index.html` and
`/`, for an hour. `firebase.json` sets the headers below. For each header,
Firebase uses the **last** rule that matches, so the order matters:

| Order | Source | Cache-Control | Why |
|---|---|---|---|
| 1 | `**` | `no-cache` | `index.html` and `/` are always revalidated, so a new deploy shows up immediately. (`**/*.html` would miss the bare `/`.) |
| 2 | `**/*.@(js\|css)` | `public, max-age=31536000, immutable` | Vite gives these hashed filenames. |
| 3 | `**/*.@(webp\|png\|jpg\|jpeg\|svg\|woff2\|mp3)` | `public, max-age=3600` | Images keep the same filenames, so new art relies on `?v=ASSET_V`. |

If players still see old images after a deploy, the cause is almost always that
`ASSET_V` wasn't bumped. A kiosk that cached `index.html` before these headers
existed needs one hard refresh.

## Cleaning up scores

Clients can't update or delete scores. To remove a bad entry, use the Firebase
console, or call the Firestore REST API with your own credentials:

```bash
DOC=<document-id>
curl -X DELETE -H "Authorization: Bearer $(gcloud auth application-default print-access-token)" \
  "https://firestore.googleapis.com/v1/projects/mattrobn-sandbox/databases/(default)/documents/scores/$DOC"
```
