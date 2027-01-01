import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/theme/palettes/void_dark.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_registry.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_shared.dart';

void main() {
  testWidgets('reels turn without snapping on wrap and hold while paused', (
    tester,
  ) async {
    var angle = 0.0;
    Widget reel(bool playing) => ReelSpin(
      isPlaying: playing,
      rpm: 60,
      speeds: const [1.6],
      builder: (_, angles) {
        angle = angles.single;
        return const SizedBox();
      },
    );
    Future<double> advance() async {
      final before = angle;
      await tester.pump(const Duration(milliseconds: 100));
      return (angle - before) % (2 * math.pi);
    }

    await tester.pumpWidget(reel(true));
    await tester.pump();
    const step = 0.1 * 1.6 * 2 * math.pi;
    for (var i = 0; i < 25; i++) {
      expect(await advance(), closeTo(step, 1e-6));
    }

    await tester.pumpWidget(reel(false));
    expect(await advance(), 0);
    await tester.pumpWidget(reel(true));
    await tester.pump();
    expect(await advance(), closeTo(step, 1e-6));
  });

  testWidgets('layered skins put the track name on the sticker', (
    tester,
  ) async {
    for (final variant in [CassetteVariant.v6, CassetteVariant.v7]) {
      await tester.pumpWidget(
        MaterialApp(
          theme: ThemeData(extensions: [voidPaletteDark]),
          home: cassetteVariantBuilders[variant]!(
            CassetteVariantContext(
              config: CassetteScreenConfig(variant: variant),
              title: 'A Song',
              artist: 'Test Artist',
              isPlaying: false,
              positionMs: 35000,
              durationMs: 100000,
              onPlayPause: () {},
              onPrevious: () {},
              onNext: () {},
              onSeek: (_) {},
              haptics: const CassetteHaptics(enabled: false),
            ),
          ),
        ),
      );

      expect(
        find.byKey(const ValueKey<String>('cassette-sticker')),
        findsOneWidget,
      );
      expect(find.text('Test Artist - A Song'), findsOneWidget);
      expect(tester.takeException(), isNull);
    }
  });
}
