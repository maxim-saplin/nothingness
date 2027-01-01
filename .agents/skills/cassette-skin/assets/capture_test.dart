// Renders cassette variants to PNG. Copy into test/, then:
//   CAP_VARIANTS=v7,v8 CAP_TITLE='A long title' flutter test test/capture_test.dart
// CAP_PLAYER=wm504 (or coolgeek, cp13) puts that player behind, in a phone-sized view.
// Output: .tmp/integration/<prefix><variant>_<theme>_<progress>.png
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/theme/palettes/void_dark.dart';
import 'package:nothingness/theme/palettes/void_light.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_players.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_registry.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_shared.dart';

void main() {
  testWidgets('capture', (tester) async {
    final env = Platform.environment;
    final prefix = env['CAP_PREFIX'] ?? '';
    final names = (env['CAP_VARIANTS'] ?? 'v7').split(',');
    final title = env['CAP_TITLE'] ?? 'Night Drive';

    await tester.runAsync(() async {
      final font = File('assets/fonts/Caveat.ttf').readAsBytesSync();
      await (FontLoader('Caveat')
            ..addFont(Future.value(ByteData.sublistView(font))))
          .load();
    });
    final player = env['CAP_PLAYER'] == null
        ? null
        : CassettePlayer.values.byName(env['CAP_PLAYER']!);
    tester.view
      ..physicalSize = player == null
          ? const Size(928, 700)
          : const Size(824, 1360)
      ..devicePixelRatio = player == null ? 1 : 2;
    addTearDown(tester.view.reset);
    Directory('.tmp/integration').createSync(recursive: true);

    final boundaryKey = GlobalKey();
    final themes = {
      'light': (Brightness.light, voidPaletteLight),
      'dark': (Brightness.dark, voidPaletteDark),
    };
    for (final name in names) {
      final variant = CassetteVariant.values.byName(name);
      for (final MapEntry(key: theme, value: (brightness, palette))
          in themes.entries) {
        for (final progress in [2, 50, 98]) {
          final cassette = cassetteVariantBuilders[variant]!(
            CassetteVariantContext(
              config: CassetteScreenConfig(
                variant: variant,
                showPlayer: player != null,
                player: player ?? CassettePlayer.wm504,
              ),
              title: title,
              artist: 'Test Artist',
              isPlaying: false,
              positionMs: progress * 1000,
              durationMs: 100000,
            ),
          );
          await tester.pumpWidget(
            MaterialApp(
              debugShowCheckedModeBanner: false,
              theme: ThemeData(brightness: brightness, extensions: [palette]),
              home: RepaintBoundary(
                key: boundaryKey,
                child: ColoredBox(
                  color: palette.background,
                  child: Padding(
                    padding: const EdgeInsets.all(12),
                    child: player == null
                        ? RotatedBox(quarterTurns: 3, child: cassette)
                        : CassettePlayerFrame(
                            player: player,
                            cassette: cassette,
                            spectrum: const AlwaysStoppedAnimation(0),
                            spectrumData: () => const [
                              0.9, 0.7, 0.8, 0.5, 0.6, 0.35, 0.3, 0.2,
                            ],
                          ),
                  ),
                ),
              ),
            ),
          );
          // SVGs load off the fake clock; the theme change is animated.
          for (var i = 0; i < 8; i++) {
            await tester.runAsync(
              () => Future<void>.delayed(const Duration(milliseconds: 150)),
            );
            await tester.pump(const Duration(milliseconds: 300));
          }
          await tester.runAsync(() async {
            final boundary =
                boundaryKey.currentContext!.findRenderObject()!
                    as RenderRepaintBoundary;
            final image = await boundary.toImage(
              pixelRatio: tester.view.devicePixelRatio,
            );
            final png = await image.toByteData(format: ui.ImageByteFormat.png);
            File('.tmp/integration/$prefix${name}_${theme}_$progress.png')
                .writeAsBytesSync(png!.buffer.asUint8List());
            image.dispose();
          });
        }
      }
    }
  });
}
