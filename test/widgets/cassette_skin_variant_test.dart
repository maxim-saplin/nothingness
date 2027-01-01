import 'dart:math' as math;

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/theme/palettes/void_dark.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_registry.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_shared.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_skins.dart';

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

  testWidgets('layered skins show the track name', (tester) async {
    // v6 onwards compose their own layers.
    for (final variant in CassetteVariant.values.skip(5)) {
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

  test('every layer a skin names is bundled', () async {
    TestWidgetsFlutterBinding.ensureInitialized();
    for (final skin in CassetteSkin.values) {
      final layers = [
        ...skin.below,
        ...skin.underHubs,
        ...skin.overHubs,
        'pack',
        skin.leftHubArt,
        skin.rightHubArt,
        'hub_light',
      ];
      for (final root in {skin.root, skin.darkRoot}) {
        for (final layer in layers) {
          await expectLater(
            rootBundle.load('$root/$layer.svg'),
            completes,
            reason: '${skin.name}: $root/$layer.svg',
          );
        }
      }
    }
  });
}
