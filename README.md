# Show me the apple

A tap-the-picture word game for toddlers aged 2.5 to 3. A voice says "Show me the apple", the child taps the right photo, and the voice cheers. 500 nouns, each with categories and three knowledge sentences.

- `www/` is the game: `index.html`, `words.json`, `img/` (500 photos) and `fonts/`. It needs no internet.
- `android/` is the Android app (Capacitor). It uses the phone's own text-to-speech voice.
- Every push to `main` builds `ShowMeTheApple.apk` with GitHub Actions and attaches it to the "latest" release.

To build by hand: `npm ci && npx cap sync android && cd android && ./gradlew assembleDebug`.

Photos: ImageNet sample images, the Fruits-360 set by Mihai Oltean, Wikimedia Commons, and photos added by the owner. Fine for play at home; check the image rights before putting this in a store.
