# Zeekr DHU non-immersive status bar contrast note

## Scope

- Platform: Zeekr DHU (Zeekr OS 6.7)
- App mode: non-immersive (`SystemUiMode.edgeToEdge`)
- Date: 2026-02-13

## Symptom

When immersive mode is disabled, the status bar area can become unreadable (black icons/text on dark background).

## Why this happens

In edge-to-edge mode, app content is drawn under a transparent status bar. On this OEM, `statusBarIconBrightness` is ignored -- the platform always renders dark icons. Combined with the app's dark background, this produces black-on-black.

### Display characteristics

The Zeekr DHU reports `2560x1600 @ 160dpi` (DPR 1.0, logical width 2560). This is wider than typical 1920-pixel IVI displays, so the automotive heuristic covers the full low-DPI, wide-screen range (>= 1600 logical, DPR < 2.0) with no upper bound.

## App-side mitigation

A Flutter scrim in `lib/main.dart`, outside `ScaledLayout` so it uses raw screen coordinates. It is drawn only on automotive displays when not full screen: opaque `0xFFE8E8E8` (light) or `0xFF2C2C2C` (dark), with the height of the top padding. `statusBarColor` itself stays transparent.

## Verification

1. Toggle immersive mode off on DHU: status bar icons should be readable.
2. Switch system theme (light/dark) on DHU: bar color should adapt.
3. On a normal phone: status bar stays transparent with correct icon colors.
