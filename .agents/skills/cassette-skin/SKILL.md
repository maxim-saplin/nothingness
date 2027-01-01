---
name: cassette-skin
description: How to add a cassette skin to the Cassette screen - an illustrated (cartoonish) SVG, or a photo-real vector reproduction of a reference photo. Use when creating, changing or reviewing cassette art, its layers, reels, tape, hubs or track label.
---
# Cassette skins

Code: `lib/widgets/heroes/cassette/`. Art: `assets/cassette/`. Tools: `tool/cassette/`.

## 1. Pick a route

| Goal | Route |
|---|---|
| Illustrated tape | Layered SVGs plus a `CassetteSkin` entry in `cassette_skins.dart`. |
| Photo-real tape | Same as illustrated, authored against a reference photo. |

For both routes read [references/art.md](references/art.md) before drawing.

## 2. Layer and coordinate contract

Art space is 928×586. Every static layer uses it as its `viewBox`.

Stacking order, bottom to top:

1. `below`: shell and everything the tape runs over.
2. Tape, painted by the app around the two guide wheels. Do not draw it.
3. `pack.svg` twice, clipped to `window`, radius driven by playback progress.
4. `underHubs`: anything over the packs that hubs sit on.
5. `hub.svg` twice, rotating.
6. `hub_light.svg` twice, static, so highlights do not turn with the hub.
7. `overHubs`: front shell, window glass, screws.
8. Track name, drawn by the app in `sticker`: on its own paper label, or, with `onLabel`, as handwriting straight on a blank line of the printed label. Text is 0.68 of the rect height, sitting near its bottom, so keep the rect within one ruled row.

`pack.svg`, `hub.svg` and `hub_light.svg` use `viewBox="0 0 200 200"` with the outer radius at 100.

A `CassetteSkin` entry gives: `root`, `below`, `underHubs`, `overHubs`, `leftHub`, `rightHub`, `leftHubRadius`, `rightHubRadius`, `leftHubArt`, `rightHubArt` (default `hub.svg`), `minPack`, `maxPack`, `window`, `leftDrum`, `rightDrum`, `drumRadius`, `sticker`, `onLabel`. The layer lists have defaults.

For an opaque shell, put the front shell with holes for the window and hubs in `underHubs`.

## 3. Renderer limits (`flutter_svg`)

- No filters and no blend modes. Build softness from gradients and stacked translucent strokes.
- Avoid `<pattern>` and embedded rasters. Repeat shapes from a generator instead.
- Convert lettering to paths (`tool/cassette/svg_util.py`); system fonts differ per device.
- Static layers are rasterised once. Only packs, hubs and tape repaint per frame, so keep those small.

## 4. Art approval comes first

Finish the art and have the user judge it before touching the app.

```bash
uv run tool/cassette/compare_skin.py --ref PHOTO --corners TLx TLy TRx TRy BRx BRy BLx BLy
uv run tool/cassette/compare_skin.py --svg PREVIEW.svg --ref .tmp/refs/PHOTO.png
```

The first rectifies the photo to the art space; measure from that.

It renders with the app's own renderer and writes side by side, overlay and zoomed tiles to `.tmp/compare`. A preview is all layers composed into one SVG at a mid-progress pack size. For an original design with no reference, show a render instead.

Keep the art in a Python generator under `tool/cassette/`, built on `art.py`: its `build` writes the asset folder, the preview and a `geometry.json` to copy into the `CassetteSkin` entry.

## 5. Integrate

1. `CassetteVariant` value and its `cassetteVariantLabels` entry in `lib/models/screen_config.dart`.
2. Builder in `cassette_registry.dart`.
3. Every new asset folder in `pubspec.yaml`, including subfolders.
4. Expected values in `test/models/screen_config_test.dart`, and the variant in `test/widgets/cassette_skin_variant_test.dart`.

## Players

A player is the machine drawn behind any tape (`cassette_players.dart`). It is authored upright as photographed, in tape units (928 = 100.4 mm), with keys and knobs left off.

- `assets/cassette/players/<name>/`: `body.svg` (the empty player), `spindle.svg` (`viewBox 0 0 200 200`, drawn at radius 31 and rotated), and `lid.svg` only for lettering that sits over the tape.
- `CassettePlayerArt` gives its size, the tape's `bay` (set by the spindle positions) and its turn on screen.
- Generator: `tool/cassette/generate_player_<name>.py`.
- Capture with `CAP_PLAYER=<name>`.

## 6. Verify

- Render states: copy [assets/capture_test.dart](assets/capture_test.dart) into `test/`, run it with `CAP_VARIANTS=v7 flutter test test/capture_test.dart`, look at `.tmp/integration/`, delete the copy.
- `flutter analyze` and `flutter test`.
- Run the real app and check: progress near 0, 50 and 95%; both themes; hubs spin while playing and hold when paused; packs resize on seek; a long and an empty track name; frame timings.
