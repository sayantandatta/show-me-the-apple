# Show Me

A tap-the-picture word game for toddlers aged about 2½ to 3. A friendly voice says "Show me the apple", three real photos appear, and the child taps the right one. A right tap earns a chime, a flying star and a cheer; a wrong tap gently names the picture that was tapped and asks again.

| | |
|---|---|
| **Download the Android app** | [ShowMe.apk](https://github.com/sayantandatta/show-me-the-apple/releases/download/latest/ShowMe.apk) |
| **Admin page** (review words, photos and credits; add new words) | [raw.githack.com/sayantandatta/show-me-the-apple/main/admin/index.html](https://raw.githack.com/sayantandatta/show-me-the-apple/main/admin/index.html) |
| **Photo and voice credits** | [CREDITS.md](CREDITS.md) |
| **Notice for parents and guardians** (shown on first open) | [DISCLAIMER.md](DISCLAIMER.md) |
| **Privacy policy** | [PRIVACY.md](PRIVACY.md) |

Open the APK on an Android phone or tablet and allow installing from this source when asked. The app needs no internet once installed, has no ads and no links out of the game.

## Notice for parents and guardians

The first time the app is opened it shows a notice for parents and guardians: who the app is for, that it is a learning aid and not professional advice, screen time and supervision, privacy (no accounts, adverts, purchases or data collection), links, photos and voice, no warranty, and the agreement itself. The game does not open until a grown-up presses and holds **Agree**; **Exit** closes the app. The agreement is remembered on the device and asked again only if the notice text changes (`TERMS_VERSION` in `www/index.html`). It can be read again from the grown-ups panel. The full text is in [DISCLAIMER.md](DISCLAIMER.md).

## What it encourages

- **A sense of achievement.** Every right answer is rewarded straight away with a chime, a star that flies into the star track and a cheer. Five stars fill the track and earn a bigger celebration. Rounds are short and the game ends on an "All done!" screen, so a session finishes on a win.
- **Learning from mistakes, without fear.** A wrong tap is never scolded. The child hears a soft sound and the name of what they tapped ("These are maracas."), then the question again, so every tap teaches a word. After two misses the right picture wiggles as a hint.
- **Curiosity.** Real photos rather than cartoons connect words to the world the child sees. Short facts after right answers ("An apple grows on a tree") invite questions and conversation with a grown-up.
- **A bigger vocabulary.** Hundreds of everyday nouns in categories such as animals, food, home, vehicles and the body. Easy mode shows pictures from the same category, which builds sorting and comparison; Hard mode mixes everything.
- **Listening and attention.** The child must listen to a spoken word and match it to a picture, which builds listening comprehension before reading.
- **Healthy screen habits.** Sessions end after a set number of rounds (10 or 20), and the exit and settings buttons need a press and hold, so the child stays in the game and a grown-up stays in charge.

## How it plays

1. Tap the green **Play** button. The voice asks for one word and shows three real photos in framed cards, stacked in one tall column with the speaker, stars, lock and exit buttons in a rail down the right side (side by side when the phone is turned on its side). Four or six photos can be chosen in the grown-ups panel.
2. A right tap plays a chime, sends a star flying into the star track at the top, and the voice cheers with one of 13 lines, such as "That's right!", "Brilliant!" or "Wow, you are smart!". A fact about the word follows every third right answer by default. Tapping anywhere during the cheer skips ahead to the next picture.
3. A wrong tap plays a soft "boop", the voice names what was tapped ("These are maracas.") and asks for the word again. After two wrong taps the right picture wiggles as a hint.
4. Five stars fill the star track; the fifth gets a celebration ("Five stars! You're a superstar!") and the track starts again.
5. After 20 rounds (changeable) an **All done!** screen appears. Playing again needs a press and hold.
6. The speaker button repeats the question.
7. The red **✕** button needs a press and hold. It says "Thank you for playing", shows the score and closes the app.

### Levels

| Level | How the pictures are chosen |
|---|---|
| Easy | All pictures come from one category, such as fruits or farm animals |
| Hard | Pictures are picked at random from the whole word list |

Words that look alike (duck and duckling, orange and tangerine) are never shown in the same round.

### Grown-ups panel

Press and hold the **lock** button to open it. It shows this session's stars and the **right first time** score (the share of words answered on the first tap), and lets you change:

| Setting | Choices |
|---|---|
| Level | Easy, Hard |
| Pictures | 3 (default), 4, 6 |
| Rounds per go | 10, 20, no limit |
| Facts | every right answer, every third, off |
| Background | cartoon sky, your photos (the seven photos change after every 20 words) |

It also lists the whole word bank with search, and each word's photo credit with a working link.

### Photo credits in the game

Each photo's credit is printed in very small print below the photo, for example "Photo by Jane Doe on Unsplash" or "Wikimedia Commons". In the game the credit is plain text, not a link: the whole card is the answer button, so a tap anywhere on it, including on the credit, only answers the question and can never open a web page. The tappable links are in the grown-ups panel's word bank, behind the press-and-hold lock, and in [CREDITS.md](CREDITS.md).

## The admin page

**https://raw.githack.com/sayantandatta/show-me-the-apple/main/admin/index.html**

The admin page is where the word list is looked after. It works on a phone or a computer and saves straight to this repository. Nothing in the app changes until you build the next version.

1. **Connect.** Paste a fine-grained GitHub token for this repository with Contents and Actions set to read and write. It stays in that browser only.
2. **Keep or delete.** Every word is kept unless you press **Delete** on it (press again to undo). Tap a photo to see it large.
3. **New photo.** Upload a replacement; it is cropped to a 400 × 400 square. The old photo is deleted when the next version is built.
4. **Credits.** **Add credit** takes the credit and its link. Paste it as the photo site gives it (Unsplash's "copy attribution" works and the link is picked out). A filter lists new photos that still need a credit.
5. **Add a word.** **+ Add a word** at the top asks for the word, the line the voice says when it is tapped by mistake (filled in for you), categories picked from the catalogue of existing ones (or a new one typed in), up to three short facts, a photo and its credit. The voice for new words is recorded when the next version is built.
6. **Save.** Commits the review to `next/changes.json`, new photos to `next/img/` and photos for new words to `next/new/`. You can save often and carry on later.
7. **Build next version.** Runs the *Apply next version* workflow: new words are added and their voice recorded, deleted words lose their photo and voice clips, new photos replace old ones, credits are added to the words and to `CREDITS.md`, the commit is tagged `v<date>` and a new APK is built. What was applied is kept in `next/applied/`.

## What is inside

| Item | Count |
|---|---|
| Words, each with a real photo and a credit | about 625 after the December 2026 review |
| Categories per word | 3 to 6, from a catalogue of about 250 |
| Facts per word | up to 3 |
| Voice clips per word | a question, a naming line and one per fact |
| Background photos | 7 (optional) |

The look is a bright cartoon day: sky, sun, drifting clouds and green hills, white photo cards with blue frames and a magenta word banner.

The naming line fits the word: "This is an apple", "These are grapes", "This is rice", "This is the sky". The clips use the Microsoft neural voice "Jenny", a friendly female voice: questions at about 125 words a minute, cheers a little livelier and facts a little slower. If a clip is ever missing, the phone's own text-to-speech voice reads the line instead.

## Project layout

| Path | Contents |
|---|---|
| `www/index.html` | The whole game: layout, styles and logic in one file |
| `www/words.json` | The word list: word, categories, facts, naming line and photo file |
| `www/img/` | One 400 × 400 photo per word |
| `www/audio/` | Voice clips: `p/` questions, `w/` naming lines, `f/` facts, `c/` cheers and prompts |
| `www/bg/` | Background photos |
| `www/fonts/` | Baloo 2 and Nunito, bundled so nothing loads from the internet |
| `android/` | The Android project (Capacitor) |
| `.github/workflows/build-apk.yml` | Builds the APK on every push to `main` |
| `admin/index.html` | The word and photo review page (not part of the app) |
| `next/` | Saved review: `changes.json`, new photos (`img/`) and photos for new words (`new/`) waiting for the next version |
| `tools/apply_next.py` | Applies the saved review; run by `.github/workflows/apply-next.yml` |
| `tools/voice_new.py` | Records voice clips for words that have none (new words) |
| `CREDITS.md` | Voice and photo credits |

### A word entry

```json
{"w": "apple", "c": ["food", "fruits", "red things"],
 "s": ["An apple is a red fruit.", "An apple is crunchy and sweet.", "An apple makes you strong."],
 "a": "This is an apple.", "i": "apple.jpg",
 "cr": {"t": "Photo by Jane Doe on Unsplash", "u": "https://unsplash.com/photos/…"}}
```

## Building

Every push to `main` builds `ShowMe.apk` with GitHub Actions and attaches it to the **latest** release, so the download link above always points to the newest build.

To build by hand you need Node 20, JDK 21 and the Android SDK:

```sh
npm ci
npx cap sync android
cd android && ./gradlew assembleDebug
```

The APK appears at `android/app/build/outputs/apk/debug/app-debug.apk`. It is a debug build, signed with a debug key: fine for installing at home, not for a store.

### Google Play bundle

The app targets Android 16 (API level 36). Once a signing key is stored, every build also produces `ShowMe.aab`, a signed release bundle for Google Play Console, and attaches it to the **latest** release. Each build gets the next version code.

To create the signing key (once):

1. On GitHub, create a fine-grained personal access token for this repository with **Secrets: Read and write**.
2. In the repository, open **Settings → Secrets and variables → Actions** and add it as a secret named `ADMIN_TOKEN`.
3. Open **Actions → Create signing key → Run workflow**. It creates the upload key and stores it as the secrets `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS` and `KEY_PASSWORD`. The key never leaves GitHub.
4. Delete the `ADMIN_TOKEN` secret and the token.
5. Run **Actions → Build Android APK → Run workflow**. The release now includes `ShowMe.aab`.

Google Play App Signing keeps the app's real signing key at Google. If the upload key is ever lost, Play Console support can reset it.

## Changing things

- **Add, delete or change words and photos:** use the admin page.
- **Keep two look-alike words apart:** add them as a group to the `LOOKALIKE` list in `www/index.html`.
- **Change the backgrounds:** replace the files in `www/bg/` and update the `BGS` list in `www/index.html` if the count changes.

## Credits and rights

Photos come from Unsplash, Wikimedia Commons and Wikipedia, iNaturalist, ImageNet sample images, the Fruits-360 set and the owner's own pictures. Each photo's credit is stored with the word and shown below the photo. The voice is a Microsoft Edge neural voice. Details are in [CREDITS.md](CREDITS.md).

The photos are fine for play at home. Check the rights for each image before publishing the app in a store.
