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

## Install on Android

Android 10 or newer. The app is not on the Play Store, so it is installed from an APK file.

### Option 1: download the APK (no computer needed)

1. On the phone, open the [latest release](https://github.com/GAB1920/home-stash/releases/latest) and tap **HomeStash-v1.0.apk** to download it.
2. Open the downloaded file (from the download notification or the **Files** app).
3. Android asks whether Chrome (or your Files app) may install unknown apps. Tap **Settings**, turn on **Allow from this source**, then go back.
4. Tap **Install**. If **Play Protect** warns that it doesn't recognise the app, that is because it isn't from the Play Store. Continue only if you trust where you got the file: choose **More details → Install anyway**.
5. Open **Home Stash** from your app list. It starts empty; add items, or import a list with **⋯ → Import** or **⋯ → Paste a list as text**.

Afterwards you can turn **Allow from this source** off again.

To check the download, compare its SHA-256 with the one listed on the release page.

### Option 2: build it yourself and install from a computer

You need Java 17+ and the Android SDK command-line tools with `build-tools;35.0.0` and `platforms;android-35`. On a Mac:

```bash
brew install --cask android-commandlinetools android-platform-tools
sdkmanager "build-tools;35.0.0" "platforms;android-35"
android/build.sh
```

This builds `android/HomeStash.apk`. To start the app with your own items, put them in `data/seed.json` (an array of `{id, room, container, name, qty, note}`) before building. `data/` is git-ignored.

Then install it over Wi-Fi with wireless debugging (Android 11+, phone and computer on the same Wi-Fi):

1. On the phone, open **Settings → About phone** and tap **Build number** 7 times to turn on Developer options.
2. Go to **Settings → System → Developer options → Wireless debugging**, turn it on, and open it.
3. Tap **Pair device with pairing code**. **Keep that screen open** and, on the computer, run with the IP address and port it shows:

   ```bash
   adb pair 192.168.1.23:37145
   ```

   Enter the 6-digit code when asked.
4. Back on the main **Wireless debugging** screen, note the **IP address & port**. This port is different from the pairing one. Connect to it:

   ```bash
   adb connect 192.168.1.23:41234
   adb install -r android/HomeStash.apk
   ```

With a USB cable instead: turn on **USB debugging** in Developer options, plug in, tap **Allow** on the phone, and run `adb install -r android/HomeStash.apk`.

Turn wireless or USB debugging off again when you are done.

## Updating, backups and moving phones

- **Updating keeps your items** as long as the new APK is signed with the same key as the installed one. Your list is only filled from `data/seed.json` (or left empty) on a fresh install with no saved data.
- **Keep `android/homestash.keystore` safe** (it is git-ignored). Android refuses to install an update signed with a different key; the only way round that is uninstalling, which deletes your items. Set `HOMESTASH_KS_PASS` to use your own key password.
- **Uninstalling deletes your list.** Before uninstalling or switching phones, use **⋯ → Export backup (JSON)**; the file goes to Downloads. On the new install, use **⋯ → Import** and pick that file.
- Export a backup now and then anyway: the list exists only on the phone.

## Importing items

- **⋯ → Import a CSV file** with columns `room, container, name, qty, note`.
- **⋯ → Paste a list as text**: a line ending in `:` starts a new container; `Rice x2` or `Rice - 2` sets the quantity; `Coffee beans - 550g` becomes a note.

Items already in the same room and container with the same name are skipped, so importing the same file twice does not create duplicates.
