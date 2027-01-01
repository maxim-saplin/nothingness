import 'dart:ui';

import 'package:flutter_test/flutter_test.dart';
import 'package:nothingness/models/screen_config.dart';

import 'package:nothingness/models/spectrum_settings.dart';

void main() {
  group('ScreenConfig', () {
    group('SpectrumScreenConfig', () {
      test('toJson serializes correctly', () {
        const config = SpectrumScreenConfig(
          showMediaControls: false,
          textScale: 1.5,
          spectrumWidthFactor: 0.8,
          spectrumHeightFactor: 0.9,
          mediaControlScale: 1.2,
          mediaControlColorScheme: SpectrumColorScheme.cyan,
          textColorScheme: SpectrumColorScheme.purple,
        );
        final json = config.toJson();

        expect(json['type'], 'spectrum');
        expect(json['name'], 'Spectrum');
        expect(json['showMediaControls'], false);
        expect(json['textScale'], 1.5);
        expect(json['spectrumWidthFactor'], 0.8);
        expect(json['spectrumHeightFactor'], 0.9);
        expect(json['mediaControlScale'], 1.2);
        expect(json['mediaControlColorScheme'], 'cyan');
        expect(json['textColorScheme'], 'purple');
      });

      test('fromJson deserializes correctly', () {
        final json = {
          'type': 'spectrum',
          'name': 'Spectrum',
          'showMediaControls': false,
          'textScale': 1.2,
          'spectrumWidthFactor': 0.7,
          'spectrumHeightFactor': 0.6,
          'mediaControlScale': 0.5,
          'mediaControlColorScheme': 'cyan',
          'textColorScheme': 'purple',
        };
        final config = ScreenConfig.fromJson(json) as SpectrumScreenConfig;

        expect(config.type, ScreenType.spectrum);
        expect(config.showMediaControls, false);
        expect(config.textScale, 1.2);
        expect(config.spectrumWidthFactor, 0.7);
        expect(config.spectrumHeightFactor, 0.6);
        expect(config.mediaControlScale, 0.5);
        expect(config.mediaControlColorScheme, SpectrumColorScheme.cyan);
        expect(config.textColorScheme, SpectrumColorScheme.purple);
      });

      test('fromJson uses defaults when fields are missing', () {
        final json = {'type': 'spectrum'};
        final config = ScreenConfig.fromJson(json) as SpectrumScreenConfig;

        // fromJson defaults must equal the const constructor defaults
        // so a first run and a missing-key reload agree.
        const defaults = SpectrumScreenConfig();
        expect(config.showMediaControls, defaults.showMediaControls);
        expect(config.textScale, defaults.textScale);
        expect(config.spectrumWidthFactor, defaults.spectrumWidthFactor);
        expect(config.spectrumHeightFactor, defaults.spectrumHeightFactor);
        expect(config.mediaControlScale, defaults.mediaControlScale);
        expect(config.mediaControlColorScheme, defaults.mediaControlColorScheme);
        expect(config.textColorScheme, defaults.textColorScheme);
        // Explicit values (these are the const defaults today).
        expect(config.textScale, 1.0); // Aligned with Void.
        expect(config.spectrumHeightFactor, 0.5);
        expect(config.mediaControlScale, 0.6);
        expect(config.mediaControlColorScheme, SpectrumColorScheme.cyan);
        expect(config.textColorScheme, SpectrumColorScheme.cyan);
      });
    });

    group('DotScreenConfig', () {
      test('toJson serializes correctly', () {
        const config = DotScreenConfig(
          minDotSize: 30.0,
          maxDotSize: 150.0,
          dotOpacity: 0.8,
          textOpacity: 0.5,
          sensitivity: 3.0,
        );
        final json = config.toJson();

        expect(json['type'], 'dot');
        expect(json['name'], 'Dot');
        expect(json['minDotSize'], 30.0);
        expect(json['maxDotSize'], 150.0);
        expect(json['dotOpacity'], 0.8);
        expect(json['textOpacity'], 0.5);
        expect(json['sensitivity'], 3.0);
      });

      test('fromJson deserializes correctly', () {
        final json = {
          'type': 'dot',
          'minDotSize': 25.0,
          'maxDotSize': 100.0,
          'dotOpacity': 0.9,
          'textOpacity': 0.7,
          'sensitivity': 1.5,
        };
        final config = ScreenConfig.fromJson(json) as DotScreenConfig;

        expect(config.type, ScreenType.dot);
        expect(config.minDotSize, 25.0);
        expect(config.maxDotSize, 100.0);
        expect(config.dotOpacity, 0.9);
        expect(config.textOpacity, 0.7);
        expect(config.sensitivity, 1.5);
      });

      test('fromJson uses defaults when fields are missing', () {
        final json = {'type': 'dot'};
        final config = ScreenConfig.fromJson(json) as DotScreenConfig;

        expect(config.minDotSize, 20.0);
        expect(config.maxDotSize, 120.0);
        expect(config.dotOpacity, 1.0);
        expect(config.textOpacity, 1.0);
        expect(config.sensitivity, 1.5);
        // showSongInfo defaults to false (minimalist identity).
        expect(config.showSongInfo, isFalse);
      });

      test('showSongInfo round-trips through toJson / fromJson', () {
        const config = DotScreenConfig(showSongInfo: true);
        final json = config.toJson();
        expect(json['showSongInfo'], isTrue);

        final restored = ScreenConfig.fromJson(json) as DotScreenConfig;
        expect(restored.showSongInfo, isTrue);
      });

      test('copyWith preserves and overrides showSongInfo', () {
        const config = DotScreenConfig();
        expect(config.showSongInfo, isFalse);

        final flipped = config.copyWith(showSongInfo: true);
        expect(flipped.showSongInfo, isTrue);
        // Other fields preserved.
        expect(flipped.sensitivity, config.sensitivity);
        expect(flipped.maxDotSize, config.maxDotSize);

        // Passing null in copyWith preserves the existing value.
        final unchanged = flipped.copyWith();
        expect(unchanged.showSongInfo, isTrue);
      });
    });

    group('PoloScreenConfig', () {
      test('toJson serializes but EXCLUDES lcdRect', () {
        final config = PoloScreenConfig(
          backgroundImagePath: 'assets/custom.png',
          fontFamily: 'CustomFont',
          lcdRect: const Rect.fromLTWH(0.1, 0.2, 0.3, 0.4),
          textColor: const Color(0xFF112233),
        );

        final json = config.toJson();

        expect(json['type'], 'polo');
        expect(json['name'], 'Polo');
        expect(json['backgroundImagePath'], 'assets/custom.png');
        expect(json['fontFamily'], 'CustomFont');
        expect(json['textColor'], 0xFF112233);

        // Critical: lcdRect should NOT be in the JSON
        expect(json.containsKey('lcdRect'), isFalse);
      });

      test('fromJson uses code defaults for lcdRect (ignoring any saved data)', () {
        // Even if JSON somehow contains lcdRect (legacy data or manual edit),
        // it should be ignored in favor of the constructor defaults.
        final json = {
          'type': 'polo',
          'name': 'Polo',
          'backgroundImagePath': 'assets/saved.png',
          'fontFamily': 'SavedFont',
          'textColor': 0xFF998877,
          // Fake lcdRect data that should be ignored
          'lcdRect': [0.9, 0.9, 0.1, 0.1],
        };

        final config = ScreenConfig.fromJson(json) as PoloScreenConfig;

        expect(config.type, ScreenType.polo);
        expect(config.backgroundImagePath, 'assets/saved.png');
        expect(config.fontFamily, 'SavedFont');
        expect(config.textColor.toARGB32(), 0xFF998877);

        // Verify it uses the DEFAULT rect from the constructor, not the JSON or empty
        // We can't easily check the exact default values without hardcoding them here
        // or exposing constants, but we can verify it's NOT the 0.9,0.9 rect we passed.
        // And it should match a new instance's default.
        final defaultConfig = PoloScreenConfig();
        expect(config.lcdRect, defaultConfig.lcdRect);

        expect(config.lcdRect.left, isNot(0.9));
      });

      test('fromJson handles missing optional fields', () {
        final json = {'type': 'polo'};

        final config = ScreenConfig.fromJson(json) as PoloScreenConfig;

        expect(config.backgroundImagePath, 'assets/images/polo.webp');
        expect(config.fontFamily, 'Press Start 2P');
        expect(config.textColor, const Color(0xFF000000));
        // Polo gains a text-size control; default 1.0.
        expect(config.textScale, 1.0);
      });

      // Polo participates in the per-screen text-size control.
      test('textScale round-trips through toJson / fromJson and copyWith', () {
        const config = PoloScreenConfig(textScale: 1.3);
        final json = config.toJson();
        expect(json['textScale'], 1.3);

        final restored = ScreenConfig.fromJson(json) as PoloScreenConfig;
        expect(restored.textScale, 1.3);

        // const default is 1.0 and matches the fromJson default (no key).
        expect(const PoloScreenConfig().textScale, 1.0);

        final bumped = const PoloScreenConfig().copyWith(textScale: 0.7);
        expect(bumped.textScale, 0.7);
        // copyWith preserves other fields.
        expect(bumped.fontFamily, const PoloScreenConfig().fontFamily);
      });
    });

    test('ScreenConfig.fromJson defaults to Spectrum for unknown types', () {
      final json = {'type': 'unknown_future_screen'};
      final config = ScreenConfig.fromJson(json);

      expect(config, isA<SpectrumScreenConfig>());
    });

    // -------------------------------------------------------------------------
    // usesVisualizer per-hero gate
    // -------------------------------------------------------------------------
    group('usesVisualizer', () {
      test('SpectrumScreenConfig.usesVisualizer == true', () {
        expect(const SpectrumScreenConfig().usesVisualizer, isTrue);
      });

      test('PoloScreenConfig.usesVisualizer == true', () {
        expect(const PoloScreenConfig().usesVisualizer, isTrue);
      });

      test('DotScreenConfig.usesVisualizer == false', () {
        expect(const DotScreenConfig().usesVisualizer, isFalse);
      });

      test('VoidScreenConfig.usesVisualizer == false', () {
        expect(const VoidScreenConfig().usesVisualizer, isFalse);
      });
    });

    // -------------------------------------------------------------------------
    // per-hero textScale on Dot and Void
    // -------------------------------------------------------------------------
    group('DotScreenConfig textScale', () {
      test('defaults to 1.0', () {
        expect(const DotScreenConfig().textScale, 1.0);
      });

      test('copyWith preserves existing value', () {
        const cfg = DotScreenConfig(textScale: 1.25);
        final copy = cfg.copyWith();
        expect(copy.textScale, 1.25);
      });

      test('copyWith overrides textScale and preserves siblings', () {
        const cfg = DotScreenConfig(sensitivity: 2.0, showSongInfo: true);
        final copy = cfg.copyWith(textScale: 0.75);
        expect(copy.textScale, 0.75);
        expect(copy.sensitivity, 2.0);
        expect(copy.showSongInfo, isTrue);
      });

      test('JSON round-trip preserves textScale', () {
        const cfg = DotScreenConfig(textScale: 1.4);
        final json = cfg.toJson();
        expect(json['textScale'], 1.4);

        final restored = ScreenConfig.fromJson(json) as DotScreenConfig;
        expect(restored.textScale, 1.4);
      });

      test('fromJson uses default 1.0 when textScale missing', () {
        final restored =
            ScreenConfig.fromJson({'type': 'dot'}) as DotScreenConfig;
        expect(restored.textScale, 1.0);
      });
    });

    group('VoidScreenConfig textScale', () {
      test('defaults to 1.0', () {
        expect(const VoidScreenConfig().textScale, 1.0);
      });

      test('copyWith preserves existing value', () {
        const cfg = VoidScreenConfig(textScale: 1.3);
        final copy = cfg.copyWith();
        expect(copy.textScale, 1.3);
      });

      test('copyWith overrides textScale', () {
        const cfg = VoidScreenConfig();
        final copy = cfg.copyWith(textScale: 0.6);
        expect(copy.textScale, 0.6);
      });

      test('JSON round-trip preserves textScale', () {
        const cfg = VoidScreenConfig(textScale: 1.5);
        final json = cfg.toJson();
        expect(json['textScale'], 1.5);

        final restored = ScreenConfig.fromJson(json) as VoidScreenConfig;
        expect(restored.textScale, 1.5);
      });

      test('fromJson uses default 1.0 when textScale missing', () {
        final restored =
            ScreenConfig.fromJson({'type': 'void_'}) as VoidScreenConfig;
        expect(restored.textScale, 1.0);
      });
    });

    group('CassetteScreenConfig', () {
      test('keeps stable variant names and distinct labels', () {
        expect(CassetteVariant.values.map((v) => v.name), [
          'v1',
          for (var i = 7; i <= 18; i++) 'v$i',
        ]);
        expect(CassetteVariant.values.map((v) => cassetteVariantLabels[v]), [
          'Tape · Mono',
          'Tape · TDK',
          'Tape · Sony Metal Master',
          'Tape · TDK D',
          'Tape · TDK MA-R',
          'Tape · Sony CHF',
          'Tape · BASF LH',
          'Tape · BASF Chrome',
          'Tape · Svema',
          'Tape · Philips CD One',
          'Tape · TDK MA-R Bare',
          'Tape · Maxell SX II',
          'Tape · AIWA',
        ]);
      });

      test('round-trips a variant', () {
        const config = CassetteScreenConfig(variant: CassetteVariant.v11);
        final restored =
            ScreenConfig.fromJson(config.toJson()) as CassetteScreenConfig;

        expect(restored.variant, CassetteVariant.v11);
      });

      test('the player is off by default and round-trips', () {
        final unsaved = CassetteScreenConfig.fromJson({});
        expect(unsaved.showPlayer, isFalse);
        expect(unsaved.player, CassettePlayer.wm504);

        const config = CassetteScreenConfig(
          showPlayer: true,
          player: CassettePlayer.cp13,
          transparency: 0.5,
        );
        final restored =
            ScreenConfig.fromJson(config.toJson()) as CassetteScreenConfig;
        expect(restored.showPlayer, isTrue);
        expect(restored.player, CassettePlayer.cp13);
        expect(restored.transparency, 0.5);
      });

      test('a saved variant that was removed opens on TDK', () {
        for (final name in ['v2', 'v3', 'v4', 'v5', 'v6']) {
          expect(
            CassetteScreenConfig.fromJson({'variant': name}).variant,
            CassetteVariant.v7,
          );
        }
      });
    });
  });
}
