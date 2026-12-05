# Gammonwise: App Store Connect listing

Copy each field into App Store Connect → your app → the page named in each heading.
Character limits are Apple's; every field below fits.

## App Information

| Field | Value |
|---|---|
| Name (30) | Gammonwise |
| Subtitle (30) | Backgammon coach and trainer |
| Primary category | Games |
| Games subcategory | Board |
| Secondary category | Education |
| Content rights | No third-party content that needs rights (the engine's networks are MIT-licensed and credited in the app) |

If the name "Gammonwise" is already taken on the App Store, Apple will say so when you create the app. Pick another name; nothing in the project depends on it.

## Version page (1.0)

**Promotional text (170)**

Play 16 rated bots or build your own, get every move graded by a real engine, and train the positions you get wrong. Free, offline, no ads.

**Description (4000)**

Gammonwise is a backgammon coach in your pocket. Play, get honest feedback on every move from a strong engine, and practise exactly what you get wrong, all on your phone, with no internet needed.

PLAY 16 RATED OPPONENTS, OR BUILD YOUR OWN
From Pip, who learned the rules this morning, to Apex, the full-strength engine. Each bot has its own style and an estimated rating from about 720 to 2200, so you always have someone just above your level.

Or create your own opponents: give them a name and a face, set their strength, and choose how they play: hitting, safe, priming, holding anchors or attacking, and how readily they double and take. Make one that plays like your friend, your rival or your uncle.

You can also play a friend on one phone, or try classic scenarios and Nackgammon.

A COACH ON EVERY MOVE
Every checker play and cube decision is graded, from Best to Blunder. When there is a better move, Gammonwise shows it on the board, flips between your move and the best one, and explains the difference in plain language: the point you could have made, the shot you left, the anchor you gave up.

REVIEW EVERY GAME
After each game, see every decision graded, your error rate, a win-chance chart and how lucky the dice were for both of you.

19 LESSONS, FROM FIRST ROLL TO MATCH PLAY
How the game works, pip counting, openings and replies, priming, blitzing, back games, bearing off against contact, the doubling cube, race doubling with the Keith count and match play. Each lesson ends with practice checked by the engine.

TRAIN WHAT YOU GET WRONG
• Daily mix: ten positions a day
• Nearly 1,000 puzzles sorted by theme
• Opening moves and second rolls
• Should I double? Take or pass? 275 cube positions
• Race doubling and timed pip counting
• A mistake bank built from your own games
• A position analyser for positions from your real games

A PLAN THAT TICKS ITSELF OFF
An eight-stage plan takes you from the rules to expert habits and updates itself from what you actually do.

PRIVATE BY DESIGN
No account, no ads, no tracking. The engine runs on your phone, and your progress stays on your phone. Move it to a new device with a backup code.

The neural networks that evaluate positions come from wildbg by Carsten Wenderdel, used under the MIT licence.

**Keywords (100)**

backgammon,tavla,tavli,narde,board game,coach,tutor,strategy,doubling cube,puzzles,pip count,bots

**Support URL**: https://YOUR-GITHUB-USERNAME.github.io/gammonwise/support.html
**Marketing URL** (optional): https://YOUR-GITHUB-USERNAME.github.io/gammonwise/
**Copyright**: 2026 Tigertail Holdings LLC

Replace YOUR-GITHUB-USERNAME with your GitHub username in lowercase, and gammonwise with the repository name if you called it something else.

**Screenshots**: upload the five files in `store/screenshots/` to the 6.9-inch iPhone display slot (1320 × 2868). App Store Connect scales them for smaller iPhones. They were taken from the web build, which uses fallback fonts, so the app's titles look slightly different. If you want exact screenshots, take new ones from the TestFlight build on an iPhone 16/17 Pro Max (side button + volume up).

## App Privacy

- **Privacy Policy URL**: https://YOUR-GITHUB-USERNAME.github.io/gammonwise/privacy.html
- **Data collection**: answer **"No, we do not collect data from this app."** The label then shows **Data Not Collected**.
  - This is accurate because the iPhone build bundles its fonts, the engine runs on the device, progress is stored on the device, and the app makes no network requests.
  - If you later add analytics, crash reporting, ads, accounts or cloud sync, you must update this answer before shipping that version.

## Age Rating

Answer the questionnaire honestly. For Gammonwise as it is today:
- No violence, sexual content, profanity, horror, drugs, alcohol or tobacco, medical content, or user-generated content.
- No unrestricted web access. Links to the privacy and support pages open outside the app.
- **Gambling**: there is no real-money gambling and no casino-style simulated gambling. Backgammon is scored in points. One lesson ("Winning at home") mentions that people sometimes play "for small stakes" at home. If the questionnaire asks about gambling references or themes, answer "infrequent/mild". Otherwise "none".
- No in-app purchases, no ads, no messaging between users.

The expected result is a low age rating, possibly one step higher because of the stakes mention.

## Pricing and Availability

- **Price**: Free (recommended for a first launch; see the README).
- **Availability**: all countries, or the ones you prefer.

## App Review Information

- **Sign-in required**: No.
- **Contact**: your name, phone and email (only Apple sees these).
- **Notes for the reviewer** (paste as is):

> Gammonwise is a backgammon trainer. It needs no account and works fully offline: the engine (a neural-network evaluator) runs on the device in WebAssembly. To see the main feature, tap Play, choose any opponent, tap "Play …", and make a move by tapping checkers. Each move is graded and the best move is shown with an explanation. Learn has 19 lessons; Train has drills. There are no purchases, ads, accounts or real-money features. The optional daily reminder uses local notifications only.

## Export Compliance

The project sets `ITSAppUsesNonExemptEncryption = NO`, so App Store Connect won't ask about encryption for each build. That's correct: the app uses no encryption of its own.
