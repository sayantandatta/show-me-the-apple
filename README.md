# Show me the apple

A tap-the-picture word game for toddlers aged about 2.5 to 3. A voice says "Show me the apple", the child taps the matching photo, and the voice cheers and shares a fact about the word.

**Download the Android app:** [ShowMeTheApple.apk](https://github.com/sayantandatta/show-me-the-apple/releases/download/latest/ShowMeTheApple.apk)

Open the file on an Android phone or tablet and allow installing from this source when asked. The app needs no internet once installed.

## How it plays

1. Tap **Play**. The voice asks for one word and shows four or six real photos.
2. A right tap earns a star, a cheer ("That's right!") and one fact about the word.
3. A wrong tap gets "That's incorrect. This is a dog. Please try again.", naming the picture that was tapped. After two wrong taps the right picture wiggles as a hint.
4. The speaker button repeats the question.
5. The **✕** button says "Thank you for playing", shows the score and closes the app.

### Levels

| Level | How the pictures are chosen |
|---|---|
| Easy | All pictures come from one category, such as fruits or farm animals |
| Hard | Pictures are picked at random from the whole word list |

Words that look alike (duck and duckling, orange and tangerine) are never shown in the same round.

### Score

- **Stars** count every right answer and carry over between sessions.
- **Right first time** is the percentage of words answered correctly on the first tap. It resets each time the app starts.

### Grown-ups panel

Press and hold **Grown-ups: hold** to change the level, switch between four and six pictures, and browse or search the word list.

## What is inside

| Item | Count |
|---|---|
| Words, each with a photo | 990 |
| Categories per word | 3 to 6 |
| Fact sentences per word | 3 |
| Recorded voice clips | 4,960 |
| Background photos | 7 |

The background is picked at random and changes after every 20 words.

Each word has five clips: the question, a naming line and three facts. The naming line fits the word: "This is an apple", "These are grapes", "This is rice", "This is the sky". The clips use a calm adult male voice at about 108 words a minute. If a clip is ever missing, the phone's own text-to-speech voice reads the line instead.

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
