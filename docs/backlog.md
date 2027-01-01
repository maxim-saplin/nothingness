# Backlog

Single-file issue tracker for in-flight UX/bug work on `main`. Continues the
`B-NNN` numbering from the closed `ui-revamp` arc (last id was B-010).

## Conventions

- One H2 per issue: `## B-0NN (severity): title` — severity is `minor` /
  `major` / `blocker`.
- Body uses these fields (omit any that don't apply):
  - **Symptom** — what the user observes.
  - **Repro** — exact sequence (driver commands welcome) plus the runtime
    evidence we collected (numbers, screenshots, logcat snips).
  - **Desired** — what we want it to do.
  - **Notes** — code pointers (`path/to/file.dart:line`), constraints,
    cross-refs (`see B-0NN`).
  - **Area** — short tag (`chrome`, `search`, `transport`, `permissions`,
    `browser`, `heroes`, `settings`).
- When an item is fixed, **move the entry to `backlog_done.md`** and append
  a `**Closed**: YYYY-MM-DD — one-line summary of the resolution (commit
  hash if useful)` line at the bottom of the moved entry. Keep the trail —
  it's cheap to read and pays off when a regression looks familiar.
- New ids are assigned monotonically across both files. Don't reuse closed
  ids; check `backlog_done.md` too when picking the next id.

---

The next id to assign is **B-057** — check `backlog_done.md` before reusing any
number.

## B-049 (minor): native-first audio load is unverified on the API 37 emulator

**Symptom** — no user-facing bug; a test-coverage / design-decision gap to revisit.

**Repro** — `SoLoudTransport._openSource` (3.8.0+61) tries `loadFile(path)` first
and falls back to a MediaStore content-URI byte read (`readAndroidAudioBytes` →
`loadMem`) only when raw-path access fails. On the **API 37 (Android 17) x86_64
emulator**, scoped storage *always* blocks raw shared-storage paths, so the
emulator only ever exercises the content-URI **fallback** (confirmed working —
25/25 corner-case harness, real position advance). The native `loadFile` success
branch — the fast path that benefits real devices where raw paths work — has **no
live coverage on this host**.

**Status** — the fd-based load now exists (`openFd` in `_openSource`, order: path, fd, bytes). What remains is the live check of the direct-path branch.

**Desired** — verify the native fast path end-to-end (and that it's measurably
faster than 3.7.0's content-URI-always path) on a surface where raw paths work: a
real device, or a lower-API / All-files-access emulator.

**Notes** — `lib/services/soloud_transport.dart` (`_openSource`),
`lib/services/android_audio_source.dart`; `soloud` is the 4.0.7 fork.

**Area** — transport

## B-053 (major): background mode shows silence but still asks for the microphone

**Symptom** — `operating mode: background` pauses playback, asks for microphone and notification access, then shows flat visualizers.

**Notes** — `lib/screens/media_controller_page.dart` (`attachSpectrumSource`). The native `AudioCaptureService` and its channel handlers have no Dart caller. Either wire them up or remove the mode.

**Area** — settings

## B-054 (major): macOS has no way to add a local folder

**Symptom** — the browser lists only WebDAV sources on a fresh macOS install.

**Notes** — `LibraryService.addRoot` has no caller; there is no folder picker.

**Area** — browser

## B-055 (minor): the clip-art TDK generator no longer reproduces the committed art

**Repro** — run `tool/cassette/generate_tdk.py` and `generate_dark_tdk.py`; `git diff assets/cassette/tdk` is not empty. Don't commit regenerated files without comparing them.

**Area** — heroes

## B-056 (minor): no recovery when playback is silent while "playing"

**Symptom** — Android can mute background playback by policy (`AudioHardening` in `dumpsys audio`) while the app and media session still report playing.

**Desired** — a watchdog: playing with no position or audio-energy progress for a while triggers a bounded re-activation of focus and session.

**Area** — transport
