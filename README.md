# Show me the apple

A tap-the-picture word game for toddlers aged about 2.5 to 3. A voice says "Show me the apple", the child taps the matching photo, and the voice cheers and shares a fact about the word.

**Download the Android app:** [ShowMeTheApple.apk](https://github.com/sayantandatta/show-me-the-apple/releases/download/latest/ShowMeTheApple.apk)

Open the file on an Android phone or tablet and allow installing from this source when asked. The app needs no internet once installed.

## How it plays

1. Tap the green **Play** button. The voice asks for one word and shows four or six real photos in framed cards.
2. A right tap plays a chime, sends a star flying into the star track at the top, and the voice cheers ("That's right!"). A fact about the word follows every third right answer by default. Tapping anywhere during the cheer skips ahead to the next picture.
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
| Pictures | 4, 6 |
| Rounds per go | 10, 20, no limit |
| Facts | every right answer, every third, off |
| Background | cartoon sky, your photos (the seven photos change after every 20 words) |

It also lists the whole word bank with search. Seven words whose photos are hard to recognise (airport, statue, sea, harmonium, king, hair, head) stay in the word bank but are left out of play until better photos are added.

## Reviewing words and photos

Open the admin page: **https://raw.githack.com/sayantandatta/show-me-the-apple/main/admin/index.html**

1. Paste a fine-grained GitHub token for this repository (Contents and Actions: read and write). It stays in that browser.
2. Every word is kept unless you press **Delete** on it (press again to undo). Tap a photo to see it large.
3. **New photo** uploads a replacement, cropped to a 400 × 400 square. The old photo is deleted when the next version is built.
4. **Add credit** takes the photo credit and link. Paste it as the photo site gives it (Unsplash's "copy attribution" works; the link is picked out). In the next version the credit shows in fine print below the photo, and the word bank in the grown-ups panel shows the full link.
5. **Save** commits everything to `next/changes.json` and new photos to `next/img/`. The app does not change yet, and you can carry on later.
6. **Build next version** runs the *Apply next version* workflow: deleted words lose their photo and voice clips, new photos replace the old ones, credits are added to the words and to `CREDITS.md`, the commit is tagged `v<date>` and a new APK is built. The applied list is kept in `next/applied/`.

## What is inside

| Item | Count |
|---|---|
| Words, each with a photo | 990 (983 in play) |
| Categories per word | 3 to 6 |
| Fact sentences per word | 3 |
| Recorded voice clips | 4,962 |
| Background photos | 7 |

The look is a bright cartoon day: sky, sun, drifting clouds and green hills, white photo cards with blue frames and a magenta word banner.

Each word has five clips: the question, a naming line and three facts. The naming line fits the word: "This is an apple", "These are grapes", "This is rice", "This is the sky". The clips use the Microsoft neural voice "Jenny", a friendly female voice: questions at about 125 words a minute, cheers a little livelier and facts a little slower. If a clip is ever missing, the phone's own text-to-speech voice reads the line instead.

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
| `next/` | Saved review: `changes.json` and new photos waiting for the next version |
| `tools/apply_next.py` | Applies the saved review; run by `.github/workflows/apply-next.yml` |
| `CREDITS.md` | Voice and photo credits |

### A word entry

```json
{"w": "apple", "c": ["food", "fruits", "red things"],
 "s": ["An apple is a red fruit.", "An apple is crunchy and sweet.", "An apple makes you strong."],
 "a": "This is an apple.", "i": "apple.jpg"}
```

## Building

Every push to `main` builds `ShowMeTheApple.apk` with GitHub Actions and attaches it to the **latest** release, so the download link above always points to the newest build.

To build by hand you need Node 20, JDK 21 and the Android SDK:

```sh
npm ci
npx cap sync android
cd android && ./gradlew assembleDebug
```

The APK appears at `android/app/build/outputs/apk/debug/app-debug.apk`. It is a debug build, signed with a debug key: fine for installing at home, not for a store.

## Changing things

- **Add or change a word:** add its entry to `www/words.json`, a photo to `www/img/` and its five clips to `www/audio/`. Without clips the phone's own voice is used.
- **Keep two look-alike words apart:** add them as a group to the `LOOKALIKE` list in `www/index.html`.
- **Change the backgrounds:** replace the files in `www/bg/` and update the `BGS` list in `www/index.html` if the count changes.

## Credits and rights

Photos come from ImageNet sample images, the Fruits-360 set, Wikipedia and Wikimedia Commons, iNaturalist, Unsplash and the owner's own pictures. The voice is a Microsoft Edge neural voice. Details are in [CREDITS.md](CREDITS.md).

The photos are fine for play at home. Check the rights for each image before publishing the app in a store.
