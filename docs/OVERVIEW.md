# 🍟 Fry-Spy
### A seek-and-find game for McDonald's Worldwide Convention 2026 · Family Day, Las Vegas

Find the hidden **Magic Fries** — the ones in blue sunglasses — tucked inside richly
detailed McDonald's worlds, race the clock, and climb the leaderboard. Walk up, play in
about a minute, get your name on the board. A joyful, all-ages booth game for the families
at WWC 2026.

Every world is original art created with **Google Gemini (Nano Banana)** — 22 hand-built
scenes, no stock, no clip-art.

Live: **https://fry-spy.web.app**

---

## At a glance

![The Fry-Spy experience, start to finish](diagrams/usecase_fryspy.png)

---

## How it plays

Six beats, start to finish.

**1 · Pick your Fry-Spy name** — "Captain Ketchup," "Fry-der-Man," or hit Surprise Me.
![Name screen](screens/01-name.png)

**2 · Family Day welcome** — the big reveal of the game and how it works.
![Intro screen](screens/02-intro.png)

**3 · 5–4–3–2–1…** — a punchy countdown gets everyone ready.
![Countdown screen](screens/03-countdown.png)

**4 · Spy the fries** — tap to zoom and hunt while the clock counts up.
![Game screen](screens/04-game.png)

**5 · The big reveal** — confetti, your time, and exactly where the fries were hiding.
![Results screen](screens/05-results.png)

**6 · Top the board** — per-world and all-time leaderboards keep the competition going.
![Leaderboard screen](screens/06-leaderboard.png)

---

## A few of the worlds

22 original scenes, each packed with detail and hiding its Magic Fries. A taste:

<table>
  <tr>
    <td align="center"><img src="worlds/mcvegas-strip.png" width="430"><br><b>McVegas Strip</b></td>
    <td align="center"><img src="worlds/galactic-space-station.png" width="430"><br><b>Galactic McSpace Station</b></td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/underwater-reef-drivethru.png" width="430"><br><b>Underwater Reef Drive-Thru</b></td>
    <td align="center"><img src="worlds/dino-discovery-park.png" width="430"><br><b>Dino Discovery Park</b></td>
  </tr>
</table>

---

## Why it works for the booth

- **Instant** — walk up and play in under a minute, no sign-up, no app to install.
- **All ages** — kids and parents both get it on the first try.
- **Brand-safe** — the real McDonald's arches and the official WWC 2026 banner are
  composited as crisp chrome; only the scene art is AI-generated, so branding is always
  pixel-perfect.
- **Sticky** — per-world and all-time leaderboards pull people back to beat their time.
- **Lots to explore** — 22 distinct worlds keep a queue entertained all day.
- **Reusable** — a new event just needs a new set of worlds; the game stays the same.

---

## How it's built

Two simple parts. Ahead of the event, an **offline Gemini pipeline on Vertex AI** creates
the 22 worlds — one model writes a detailed scene prompt, an image model renders it, and
the Magic Fries are then placed in code, so every world has exactly the right number and
the reveal circles land exactly on them. At the booth, the game is just a **static app on
Firebase Hosting**; only the leaderboard touches the cloud, saving and ranking scores in
**Cloud Firestore**.

![How Fry-Spy is built](diagrams/architecture_fryspy.png)

---

## Appendix — all 22 worlds

<table>
  <tr>
    <td align="center"><img src="worlds/mcdonaldland-theme-park.png" width="380"><br><b>McDonaldland Theme Park</b> · 6 fries</td>
    <td align="center"><img src="worlds/mcvegas-strip.png" width="380"><br><b>McVegas Strip</b> · 7 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/tropical-beach-resort.png" width="380"><br><b>Tropical Beach Paradise</b> · 6 fries</td>
    <td align="center"><img src="worlds/galactic-space-station.png" width="380"><br><b>Galactic McSpace Station</b> · 7 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/underwater-reef-drivethru.png" width="380"><br><b>Underwater Reef Drive-Thru</b> · 6 fries</td>
    <td align="center"><img src="worlds/winter-ski-resort.png" width="380"><br><b>Frosty Mountain Ski Resort</b> · 6 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/dino-discovery-park.png" width="380"><br><b>Dino Discovery Park</b> · 7 fries</td>
    <td align="center"><img src="worlds/mega-city-downtown.png" width="380"><br><b>Mega Burger City Downtown</b> · 8 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/championship-stadium.png" width="380"><br><b>Championship Fry Stadium</b> · 7 fries</td>
    <td align="center"><img src="worlds/music-festival.png" width="380"><br><b>Fry-Fest Music Festival</b> · 6 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/potato-origins-farm.png" width="380"><br><b>Where Fries Are Born Farm</b> · 6 fries</td>
    <td align="center"><img src="worlds/world-airport-terminal.png" width="380"><br><b>Worldwide Airport Terminal</b> · 7 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/pirate-cove.png" width="380"><br><b>Captain Fry's Pirate Cove</b> · 7 fries</td>
    <td align="center"><img src="worlds/dessert-candy-world.png" width="380"><br><b>McFlurry Dessert World</b> · 6 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/future-arch-construction.png" width="380"><br><b>Building the Giant Arch</b> · 7 fries</td>
    <td align="center"><img src="worlds/jungle-river-safari.png" width="380"><br><b>Jungle River Safari</b> · 7 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/burger-grand-prix.png" width="380"><br><b>Burger Grand Prix Raceway</b> · 7 fries</td>
    <td align="center"><img src="worlds/friendly-haunted-mansion.png" width="380"><br><b>Not-So-Spooky McMansion</b> · 6 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/county-fair-carnival.png" width="380"><br><b>Golden Arches County Fair</b> · 8 fries</td>
    <td align="center"><img src="worlds/grand-train-station.png" width="380"><br><b>Grand Central Fry Station</b> · 6 fries</td>
  </tr>
  <tr>
    <td align="center"><img src="worlds/egyptian-desert-oasis.png" width="380"><br><b>Pharaoh's Fry Oasis</b> · 6 fries</td>
    <td align="center"><img src="worlds/north-pole-aurora-lab.png" width="380"><br><b>North Pole Fry Lab</b> · 6 fries</td>
  </tr>
</table>
