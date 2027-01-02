# Nothingness – Retro Audio Player & Spectrum Visualizer

[![GitHub release (latest by date)](https://img.shields.io/github/v/release/maxim-saplin/nothingness)](https://github.com/maxim-saplin/nothingness/releases/latest)

Nothingness is a **fully-fledged audio player** and **retro spectrum visualizer** for Android and macOS. It plays your local music library while rendering a pixelated, 80s‑style spectrum analyzer driven directly by the audio playback.

Originally inspired by a need for digital minimalism in modern cars (specifically the Zeekr infotainment system), it features a **Global UI Scaling** engine that adapts the interface to any screen DPI, making it perfect for car dashboards, tablets, and desktops.

<img width="300" alt="Cassette screen with a photo-real TDK tape" src="docs/images/cassette-tdk.png" /> <img width="300" alt="image" src="https://github.com/user-attachments/assets/24d3f16d-4a7e-473a-8c77-4b4922c2d404" />

Out of the box it opens on a TDK cassette whose reels follow the track, with the library one swipe up.

## Features

### 🎵 Audio Player
-   **Local Playback**: Plays audio files from your device's storage.
-   **WebDAV Libraries**: Browse Nextcloud libraries and cache upcoming tracks. Settings → Nextcloud / WebDAV lets you preload 1–10 upcoming queue tracks (default 3); pinned tracks can temporarily exceed the audio cache limit.
-   **Library Management**:
    -   **Folder Browsing**: Android browses the MediaStore; tapping a track queues its folder from there.
    -   **Recursive Shuffle**: Long-press a folder to shuffle it with all its subfolders. Long-press a track to play it on its own.
    -   **Shuffle**: Toggle it from the strip at the top of the settings sheet.
    -   **Global Search**: Type-ahead match across the entire library. Tapping a result installs the result list as a temporary sub-queue and restores the original queue when you dismiss search.
    -   **Jump to Now-Playing**: A glyph appears in the path crumb whenever the browser is in a different folder than the playing track; tap to teleport the browser there (opens it first if currently dismissed) and center the row.
-   **Platform Integration**:
    -   **Android**: Full media session support, background playback, lock screen controls, and notification controls. Cached audio-session avoids redundant focus IPC on every play/pause — sub-150 ms transport response in the common case.
    -   **macOS**: Native playback via SoLoud. Libraries are WebDAV only for now; there is no local folder picker yet.
-   **Self-Update (Android)**: The settings sheet offers new GitHub releases and installs them.
-   **Languages**: English, Русский, Беларуская, Français, Deutsch and 简体中文. Follows the system language; **settings → language** overrides it. Skin lettering stays English. To add a string, put it in every `lib/l10n/app_*.arb` file and read it with `context.l10n`.

### 📊 Spectrum Visualizer
-   **Playback-Driven**: Visualizer reacts directly to the music being played; no microphone needed.
-   **Customizable**:
    -   **Bars**: 8, 12, or 24 bars.
    -   **Styles**: Segmented 80s, Solid, Glow.
    -   **Colors**: Classic, Cyan, Purple, Mono.
    -   **Tuning**: Adjustable decay speed.

### 🎨 Skins & UI
-   **Five Distinct Skins**:
    -   **Spectrum**: Clean, modern visualizer focus.
    -   **Polo**: Skeuomorphic retro car dashboard with LCD font.
    -   **Dot**: Minimalist, fluctuating dot interface with an optional song-info overlay (toggle in settings).
    -   **Void**: Text-driven minimalist home with an integrated sliding library browser and full-name recursive search.
    -   **Cassette** (default): A vertical compact cassette with tape packs that grow and shrink as the track plays and spinning hubs that wind to the new place on a seek. Settings → variant lists a monochrome drawing and twelve photo-real tapes (TDK, Sony, BASF, Philips, Svema, Maxell, AIWA) that carry the track name on a sticker or handwritten on their own label. **show player** draws the machine behind the tape: a Sony WM-504, a Coolgeek whose LED bar follows the music, a CP13 or a Tomashi, its spindles turning the reels; a transparency slider lets the machine show through the tape.
-   **Unified Chrome**: All skins are pluggable "heroes" hosted by a single shell (`VoidScreen`); skin switching no longer changes the navigation surface. Each hero declares whether it hosts the chrome transport row (Spectrum / Dot / Void / Cassette) or is bespoke (Polo).
-   **Theming**: Dark / light / auto theme variant, light/dark palettes under `lib/theme/palettes/`.
-   **Configurable Transport**: Prev/play/next row position (top/bottom/off) plus horizontal swipe gestures (distance OR velocity threshold) on the hero.
-   **Haptics**: Optional tape-deck feel: a two-stage key press for play/pause and previous/next, and a ratchet while seeking, each with its own settings toggle (off by default). Phones whose motor cannot vary strength get the stock click and tick.
-   **UI Scaling**: "Smart Scale" automatically adjusts button sizes and text for automotive head units and high-DPI displays.
-   **Full Screen Mode**: Settings-driven immersive mode hiding system bars.
-   **Universal Press Feedback**: Every tappable surface — rows, buttons, glyphs, toggles — responds to touch-down with a perceptible opacity dip (calibrated for real-device visibility, 120 ms in / 200 ms out).
-   **Browser Presentation**: Two modes — *swipe-up* (default, hidden until pulled up) or *fixed* (always visible alongside the hero). In swipe-up mode the open browser sports a drag handle and dismisses on a downward drag of the header band (back button still works). The path strip at the bottom is part of that browser, so a closed one leaves only the hero and transport.
-   **Tail-Preserving Text**: Long folder paths and track titles head-truncate (`…/Music/Russian Rock`, `…ечный ангел`) so the meaningful end stays on-screen at any UI scale; RTL-aware.
-   **At-a-Glance Settings Status**: Settings sheet opens with a pinned strip showing queue size and a live shuffle toggle above the rest of the groups.

## Skins

### Spectrum
<img width="1277" height="745" alt="image" src="https://github.com/user-attachments/assets/4d2c5d21-d509-492c-ad1f-dfe3ba59c980" />

### Polo
<img width="1277" height="745" alt="image" src="https://github.com/user-attachments/assets/af75f2ed-4e70-487b-9f53-1f313363bc6e" />

### Dot
<img width="1125" height="617" alt="image" src="https://github.com/user-attachments/assets/21ae7465-e6da-4a0e-99af-a41119da2644" />

## Architecture Overview

Nothingness uses a unified provider architecture:

-   **Flutter Layer**: Handles UI, Navigation, Settings, and Visualization rendering.
-   **Audio Backend**: **SoLoud** (`flutter_soloud` 4.0.7 from `./soloud`) on both macOS and Android. The local fork implements native lazy Opus streaming; replacing it with upstream 5.x restores whole-file Opus decode delays on track changes. See [Audio Playback & Spectrum](docs/architecture/audio-playback-spectrum.md).
-   **Android session/notification**: `audio_service` (`NothingAudioHandler`) owns the MediaSession, lock-screen controls, and background playback, and delegates playback decisions to `PlaybackController`.
-   **Audio focus / interruptions**: `audio_session` subscriptions in `PlaybackController` pause on phone calls / focus loss and resume on focus regain; "becoming noisy" (headphones/BT unplugged) is treated as an explicit pause.
-   **Playback state**: `PlaybackBloc` serializes commands, so rapid taps converge on the latest one.

See [docs/architecture/overview.md](docs/architecture/overview.md) for a deep dive.

## Permissions

-   **Android** (minimum **Android 10 / API 29**):
    -   `READ_MEDIA_AUDIO` (API 33+) / `READ_EXTERNAL_STORAGE` (API 29–32): Required to access and play local music files. The first-launch gate requests only the audio permission — denying notifications does **not** block library access.
    -   `POST_NOTIFICATIONS`: Requested silently on API 33+ for playback controls in the notification shade.
    -   `INTERNET`: WebDAV libraries and the update check.
    -   `REQUEST_INSTALL_PACKAGES`: Installing an update you asked for.

## Running the App

1.  Ensure you have Flutter installed.
2.  Run:
    ```bash
    flutter pub get
    flutter run
    ```
3.  **Android**: Select an emulator or device.
4.  **macOS**: Run as a desktop app.

## CI/CD

Automated pipelines via GitHub Actions. See [docs/cicd.md](docs/cicd.md).
