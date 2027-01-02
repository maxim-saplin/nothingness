import 'dart:math' as math;

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:nothingness/l10n/l10n.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/theme/palettes/void_dark.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_registry.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_shared.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_skins.dart';

CassetteVariantContext _context({
  bool isPlaying = false,
  int positionMs = 0,
  bool scrubbing = false,
}) => CassetteVariantContext(
  config: const CassetteScreenConfig(),
  isPlaying: isPlaying,
  positionMs: positionMs,
  durationMs: 100000,
  scrubbing: scrubbing,
);

void main() {
  testWidgets('reels turn without snapping on wrap and hold while paused', (
    tester,
  ) async {
    var angle = 0.0;
    Widget reel(bool playing) => ReelSpin(
      ctx: _context(isPlaying: playing),
      rpm: 60,
      speeds: const [1.6],
      builder: (_, angles, _) {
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

  testWidgets('reels wind to a seek target while paused, then hold', (
    tester,
  ) async {
    var angle = 0.0, progress = 0.0;
    Widget reel(int positionMs, {bool scrubbing = false}) => ReelSpin(
      ctx: _context(positionMs: positionMs, scrubbing: scrubbing),
      speeds: const [1],
      builder: (_, angles, shown) {
        angle = angles.single;
        progress = shown;
        return const SizedBox();
      },
    );

    await tester.pumpWidget(reel(20000));
    expect(progress, 0.2);

    // A tick of normal playback is drawn at once, without winding.
    await tester.pumpWidget(reel(20300));
    expect(progress, closeTo(0.203, 1e-9));
    expect(tester.binding.hasScheduledFrame, isFalse);

    // Forwards.
    await tester.pumpWidget(reel(60000));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 16));
    expect(progress, inExclusiveRange(0.203, 0.6));
    expect(angle, inExclusiveRange(0, math.pi));
    await tester.pumpAndSettle();
    expect(progress, 0.6);

    // Back: the reel turns the other way.
    final forward = angle;
    await tester.pumpWidget(reel(59500, scrubbing: true));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 16));
    expect((angle - forward) % (2 * math.pi), greaterThan(math.pi));
    await tester.pumpAndSettle();
    expect(progress, 0.595);
  });

  testWidgets('layered skins show the track name', (tester) async {
    // All but Mono compose their own layers.
    for (final variant in CassetteVariant.values.skip(1)) {
      await tester.pumpWidget(
        MaterialApp(localizationsDelegates: appLocalizationsDelegates, supportedLocales: AppLocalizations.supportedLocales, 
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
      for (final layer in layers) {
        await expectLater(
          rootBundle.load('${skin.root}/$layer.svg'),
          completes,
          reason: '${skin.name}: ${skin.root}/$layer.svg',
        );
      }
    }
  });
}
