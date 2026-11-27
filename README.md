# Home Stash

A small home-inventory app: **rooms → containers → items**, with quantities, notes, search, and CSV import/export. No item limits.

It is a single web page (`web/index.html`) that also ships as an Android app: a thin WebView wrapper that runs full-screen and works offline.

## How it's organised

```
web/index.html            The app itself: HTML, CSS and JavaScript in one file
android/                  Android wrapper (no Gradle; built with the SDK tools directly)
  src/.../MainActivity    Full-screen WebView, back button, file picker, export to Downloads
  build-assets.py         Turns web/index.html into the app's offline page
  build.sh                Compiles, packages and signs HomeStash.apk
tools/zenstow-export/     Scripts used to copy data out of another inventory app over adb
data/                     Your own inventory files (git-ignored, never committed)
```

### Data model

Every item is one flat record: `room, container, name, qty, note`. Rooms and containers are not stored separately — the app groups items by those labels on the fly. A small `places` list only remembers empty rooms or containers you created. This is the same shape as the CSV import/export, so files map one-to-one.

### Storage

- **Android app:** the list is kept in the app's private storage on the phone. Uninstalling the app deletes it, so use **⋯ → Export** for backups (saved to Downloads).
- **In a browser:** the page falls back to the browser's `localStorage`.

## Build the Android app

Needs Java 17+ and the Android SDK command-line tools with `build-tools;35.0.0` and `platforms;android-35`.

```bash
android/build.sh                       # builds android/HomeStash.apk
adb install -r android/HomeStash.apk   # installs on a phone with USB or wireless debugging on
```

To start the app with your own items, put them in `data/seed.json` (an array of `{id, room, container, name, qty, note}`) before building. Without it the app starts empty and you add or import items in the app.

The first build creates `android/homestash.keystore`. Keep it: Android only installs an update over the existing app if it is signed with the same key. Set `HOMESTASH_KS_PASS` to use your own key password.

## Importing items

- **⋯ → Import a CSV file** with columns `room, container, name, qty, note`.
- **⋯ → Paste a list as text**: a line ending in `:` starts a new container; `Rice x2` or `Rice - 2` sets the quantity; `Coffee beans - 550g` becomes a note.

Items already in the same room and container with the same name are skipped, so importing the same file twice does not create duplicates.
