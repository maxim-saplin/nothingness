# Audio Playback & Spectrum Architecture

This document details audio stack choices, data paths, playback state and spectrum visualization. It complements the high-level overview.

## Goals & Rationale
- Clean separation of concerns: `PlaybackController` handles business logic (user intent, queue, error recovery, audio focus / route handling), `AudioTransport` provides thin native player control.
- Single transport: SoLoud (`flutter_soloud` 4.0.7 from `./soloud`) on all platforms. No backend toggle needed. `NothingAudioHandler` (audio_service) owns MediaSession/notification state and delegates playback logic to `PlaybackController`.
- Spectrum comes from SoLoud's built-in FFT.
- User intent tracking via `PlayIntent` enum prevents race conditions between pause and auto-skip.
- Audio focus events (`audio_session`) are subscribed in `PlaybackController` only — the transport stays intent-blind. Phone calls pause and auto-resume; headphones/BT disconnect (becoming noisy) pauses without auto-resume.

## Core Components
- **`PlaybackController`**: A `ChangeNotifier` and the single source of truth for playback logic. The UI watches it directly via `ChangeNotifierProvider<PlaybackController>` (no wrapping provider, no prop drilling). It exposes song info, playing state, queue, and shuffle. Responsibilities include:
  - **User intent tracking**: Maintains `PlayIntent` enum (play/pause) to represent explicit user intent, preventing race conditions between pause and auto-skip.
  - **Queue management**: Owns `PlaylistStore` instance, manages track ordering, shuffle state, and current index.
  - **Deterministic missing-file handling**: Centralized in `PlaybackBloc`'s bounded scan loop (`_drive`) so missing/known-failed tracks are always marked red and skipped consistently across tap/Next/Previous/natural advance.
  - **`isNotFound` tracking**: Backend-agnostic tracking of failed track paths (moved from platform-specific implementations).
  - **SongInfo emission**: Consolidates song info updates from transport position/duration.
  - **Audio focus / route handling**: Subscribes to `AudioSession.interruptionEventStream`, `becomingNoisyEventStream`, and `devicesChangedEventStream`. Pauses on focus loss, auto-resumes on focus regain, and treats becoming-noisy as an explicit user pause (no auto-resume). See [Audio Focus & Interruption](#audio-focus--interruption) below.
  - **Audio-event diagnostics ring buffer**: Bounded 300-entry log of interruption / route / load / end / error events, exposed via `diagnosticsSnapshot()['audioEvents']` and `audioEvents()` for VM-service inspection.
- **`PlaybackTelemetry`**: Extracted from `PlaybackController`. Owns structured/diagnostic logging via `package:logging` (`Logger('nothingness.*')`); the controller delegates to it instead of carrying a bespoke logging service.
- **`PlaybackBloc`** (`lib/services/playback/playback_bloc.dart`): The playback state machine behind the controller. See [Playback state](#playback-state).
- **`SpectrumSource`**: Extracted from `PlaybackController`. Mirrors the transport's FFT stream and exposes the data the UI renders.
- **`SoLoudSpectrumProvider`**: Polls SoLoud's FFT while capture is enabled and passes the samples through `SpectrumAnalyzer`.
- **`NothingAudioHandler` (Android)**: `audio_service` handler that owns MediaSession/notification state. It wraps the **same** `PlaybackController` as a pure observer + command-forwarder — it observes the controller's notifiers to mirror queue/media-item/playback state for the OS and forwards OS media-button commands (play/pause/next/previous/seek) back to the controller. No `customAction` IPC bridge.
- **`AudioTransport` (interface)**: Thin abstraction over platform-specific players. Provides minimal interface:
  - Load a track (`setPlaybackTarget(path)`, then `setAudibleState`). All formats, including **Opus**, take the same path: `SoLoudTransport` tries `loadFile(path)`, then a MediaStore file descriptor, then reads the bytes into `loadMem`; the last two cover Android scoped storage. See `lib/services/android_audio_source.dart`.
  - **Opus uses the native streaming decoder in `./soloud`**. It copies/indexes the compressed file at load time and decodes PCM lazily during playback. The app pins this path dependency because upstream 5.x decodes the whole Ogg/Opus file into PCM before `loadFile` completes.
  - Play/pause/seek control
  - Position and duration queries
  - Event emission (`TransportEvent`: error, ended, loaded, position)
  - Spectrum stream (optional)
  - Does NOT handle: queue management, skip logic, user intent tracking
- **`AudioTransport` implementations**:
  - **`SoLoudTransport`**: Thin wrapper around SoLoud for playback and FFT on all platforms. No queue awareness, no skip logic.
- **Spectrum sourcing** (`SpectrumSource`): SoLoud FFT on every platform. There is no microphone source (see [Background mode](#background-mode-android)).
- **`MediaControllerPage` / UI**: Watches `PlaybackController` directly and enables spectrum capture only in `own` operating mode, in the foreground.

## Required dependency guardrail

**Do not migrate away from `./soloud` as dependency cleanup.**

The fork contains `OpusStream` and the `TYPE_OPUS_STREAM` player path. They are not equivalent to selecting `LoadMode.disk` in upstream 5.x: upstream still falls back to whole-file Ogg/Opus decoding in that mode.

Before removing or updating the fork:

1. Run a release-like Android build on a physical device or emulator with a multi-minute `.opus` file.
2. Measure initial load, Next, pause/resume, and seek separately.
3. Verify that Opus source creation does not decode the complete track before playback.
4. Keep the `keeps native Opus streaming fork pinned` test passing.

Native decode support alone is not sufficient. "Loads Opus without error" passed during the upstream migration while Next and resume still regressed from milliseconds to hundreds of milliseconds.

## Playback state

Correctness lives in the backend, so the UI needs no debounce.

- `PlaybackBloc` holds a sealed state (`PbStopped` / `PbLoading` / `PbActive`). All commands share one `restartable()` handler, so the latest command wins.
- Commands state a target (`SetPlaybackTarget`, `SetAudibleState`, `SeekWithinCurrentTrack`, `SetIntent`) rather than toggling, so repeating one is harmless.
- The transport takes a `generation` with each call and drops work older than the latest one (`cancelGeneration`).
- `SoLoudTransport.setPlaybackTarget` prepares the new source first and swaps only if it is still current; the previous track stays audible until then.
- File loading runs on one long-lived isolate in `./soloud`, not a new isolate per track.

## Playback Pipeline (Transport Spectrum)
```mermaid
flowchart LR
  UI[MediaControllerPage] -->|watch ChangeNotifier| Controller[PlaybackController]
  Handler[NothingAudioHandler] -.->|observes notifiers / forwards commands Android| Controller
  Controller -->|load/play/pause/seek| Transport[SoLoudTransport]
  Transport -->|PCM + FFT| Spectrum[SpectrumSource]
  Spectrum --> Vis[SpectrumVisualizer]
  Controller -->|userIntent error recovery| Transport
```

### Lifecycle Notes
- Transports and controller initialize at bootstrap via `PlaybackController.init()` → `AudioTransport.init()`. SoLoud visualization is enabled only while spectrum capture is requested.
- On play: `PlaybackController` sets `userIntent = PlayIntent.play`, transport stops prior playback/source, loads, plays, and (re)starts spectrum capture (SoLoud FFT).
- When capture is disabled (for example, in background mode), `SoLoudSpectrumProvider` cancels its event subscription and disables SoLoud visualization; enabling capture starts a fresh subscription and re-enables FFT production. Playback pause alone does not change the capture setting. Error recovery respects `userIntent` - if paused, errors don't trigger auto-skip.
- On completion: Transport emits `TransportEndedEvent`; `PlaybackController` checks `userIntent` and advances to next track if `userIntent == play`, otherwise stops.
- On error / missing file: the transport load is the **single source of truth** for a missing/unreadable track — when it fails, the track is marked `isNotFound` and skipped, consistently across tap/Next/Previous/natural advance (the load's catch path drives the skip; `TransportErrorEvent` marks the pending-load failure safely, no second skip chain). A transient load error retries; a definitive one marks not-found. There is **no** `File.exists()` preflight (removed in 3.7.0 — it false-negatived on Android scoped storage, where the playable source is a content URI, not the raw path).
- Song info (title/artist) is emitted **synchronously** from the playback state's track the instant a command lands, so the hero name cycles at 60 fps under rapid Next taps; position/duration refine afterward (3.8.0).

## Audio Focus & Interruption

`PlaybackController.init()` subscribes to three streams from `package:audio_session`. All handling lives in the controller; the transport is intent-blind.

```mermaid
flowchart LR
  OS[Android AudioManager / iOS AVAudioSession] -->|focus change| ASPlugin[audio_session plugin]
  ASPlugin --> InterStream[interruptionEventStream]
  ASPlugin --> NoisyStream[becomingNoisyEventStream]
  ASPlugin --> DevicesStream[devicesChangedEventStream]
  InterStream --> Ctrl[PlaybackController._onInterruption]
  NoisyStream --> Ctrl2[PlaybackController._onBecomingNoisy]
  DevicesStream --> Ctrl3[PlaybackController._onDevicesChanged]
  Ctrl --> Transport[SoLoudTransport.pause / play]
  Ctrl2 --> Transport
  Ctrl3 -.->|log only| Ring[(audioEvents ring buffer)]
```

### Behavior

| Event | Begin/end | Action |
|---|---|---|
| Interruption — `pause` / `unknown` | begin | If playing: pause transport, set `_pausedByInterruption=true`, **preserve** `_userIntent=play` |
| Interruption — `pause` | end | If `_pausedByInterruption` and intent is still play: resume transport |
| Interruption — `unknown` | end | Permanent focus loss ended — do **not** auto-resume |
| Interruption — `duck` | begin/end | No-op (music apps keep playing, OS handles ducking volume) |
| Becoming noisy | — | Pause transport, flip `_userIntent` to **pause** (no auto-resume on later focus regain) |
| Devices added/removed | — | Log to ring buffer only; no playback action |

This implementation fixes the long-standing "phone call doesn't pause playback" bug on Android — previously `audio_session` would publish the event but no code subscribed to it.

### Diagnostics ring buffer

`PlaybackTelemetry` keeps a bounded list (cap 300) of timestamped ISO-8601 lines. Sources:

- `interruption begin=… type=…`
- `becomingNoisy`
- `devicesChanged added=… removed=…`
- `transportLoaded path=…`
- `transportEnded path=…`
- `transportError path=…`

Exposed via:

- `controller.audioEvents()` (Dart)
- `diagnosticsSnapshot()['audioEvents']` (Dart)
- `ext.nothingness.getAudioEvents` / `ext.nothingness.getDiagnostics` (VM service)

(There is no in-app log viewer — the `LogScreen` and the audio-diagnostics settings rows were removed; inspect the ring buffer over the VM service instead.)

The ring buffer is the primary instrument for diagnosing route-change bugs (`devicesChanged`) that only reproduce on real Bluetooth / automotive hardware.

### Test seams

Two debug-only methods drive the handlers directly:

- `controller.debugSimulateInterruption(AudioInterruptionEvent(begin, type))`
- `controller.debugSimulateBecomingNoisy()`

Both are routed through:

- Unit tests (`test/services/playback_controller_interruption_test.dart`)
- Integration tests (`integration_test/audio_interruption_test.dart`, via `TestHarness.simulateInterruption` / `simulateBecomingNoisy`)
- VM service extensions: `ext.nothingness.simulateInterruption?phase=begin|end&kind=pause|duck|unknown`, `ext.nothingness.simulateNoisy`

## Background mode (Android)

`operatingMode: background` pauses own playback, disables spectrum capture and asks for microphone and notification-listener access. The native `AudioCaptureService` and its channels still exist, but nothing in Dart subscribes to them, so visualizers stay flat (see the [backlog](../backlog.md)).

## Settings Impact
- `operatingMode` (`own` / `background`): whether the app plays its own files and captures their spectrum.
- `SpectrumSettings.barCount`, `decaySpeed`, `noiseGateDb`: applied in the spectrum provider; decay also maps to FFT smoothing.
- Settings load after transport/controller init to avoid init races.

## Playlist Management
- Queue state (tracks, play order, current index, shuffle flag) is persisted with Hive via `PlaylistStore`, sized to handle thousands of tracks efficiently.
- Shuffle is toggled from the settings sheet; it keeps the current track first, and turning it off restores sequential order.
- Auto-advance uses the persisted play order; when the queue ends playback stops cleanly while keeping the queue available on next launch.

## Error Handling & Guardrails
- SoLoud init is awaited before visualization calls; UI bootstrap was sequenced to remove `SoLoudNotInitializedException` risk.
- **Missing files / failed tracks (deterministic)**:
  - Missing-file behavior is centralized in `PlaybackBloc._drive`.
  - Invariants:
    - Tap missing track: mark red (`isNotFound`) and continue to the next playable track.
    - Next/Previous/natural end: missing/known-failed tracks are skipped automatically.
    - Known-failed + user tap retries once (so “file restored” can clear red and play).
  - No `File.exists()` preflight; the load failure is authoritative (see the lifecycle note above).
- **Error event handling (safe attribution)**:
  - `TransportErrorEvent` is only used to mark the pending-load track as failed; it does not start an additional skip chain.
  - The load's catch path is responsible for advancing, preventing double-advance races.
- Spectrum events come from SoLoud's engine output while capture is enabled; the provider restores linear magnitudes before analysis so the app's dB noise gate remains effective.
- Source disposal happens before new loads to prevent leaked handles.

## Known Limitations / Future Work
- Spectrum is player-only on every platform.
- SoLoud visualization must remain enabled; spectrum sourcing re-enables on start if needed.
- Release APKs are arm64-only; adding more ABIs would increase APK size.
- Possible enhancement: normalize FFT window size to match bar count more tightly.

## References
- High-level overview: [overview.md](overview.md)
- UI scaling details: [ui-scaling.md](ui-scaling.md)
- Skins/layouts: [skins.md](skins.md)
