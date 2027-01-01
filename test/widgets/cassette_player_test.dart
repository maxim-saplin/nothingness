import 'package:flutter/services.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_hero.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_players.dart';

import 'heroes/_test_helpers.dart';

void main() {
  Future<List<String>> pumpAssets(
    WidgetTester tester,
    CassetteScreenConfig config,
  ) async {
    await tester.pumpWidget(
      wrapWithProvider(FakeAudioPlayerProvider(), CassetteHero(config: config)),
    );
    expect(tester.takeException(), isNull);
    return [
      for (final svg in tester.widgetList<SvgPicture>(find.byType(SvgPicture)))
        (svg.bytesLoader as SvgAssetLoader).assetName,
    ];
  }

  // Mono and a layered tape draw their reels differently.
  for (final variant in [CassetteVariant.v1, CassetteVariant.v7]) {
    testWidgets('${variant.name}: a player brings a spindle for each reel', (
      tester,
    ) async {
      for (final player in CassettePlayer.values) {
        final assets = await pumpAssets(
          tester,
          CassetteScreenConfig(
            variant: variant,
            showPlayer: true,
            player: player,
          ),
        );
        final root = 'assets/cassette/players/${player.name}';
        expect(assets, contains('$root/body.svg'));
        expect(assets.where((a) => a == '$root/spindle.svg'), hasLength(2));
        expect(assets.contains('$root/lid.svg'), player.hasLid);
        expect(
          find.byKey(const ValueKey<String>('cassette-player-leds')),
          player == CassettePlayer.coolgeek ? findsOneWidget : findsNothing,
        );
      }
    });

    testWidgets(
      '${variant.name}: transparency fades the tape, not the player',
      (tester) async {
        await pumpAssets(
          tester,
          CassetteScreenConfig(
            variant: variant,
            showPlayer: true,
            transparency: 0.5,
          ),
        );
        final faded = find.byWidgetPredicate(
          (w) => w is Opacity && w.opacity == 0.5,
        );
        Finder art(String name) => find.byWidgetPredicate(
          (w) =>
              w is SvgPicture &&
              (w.bytesLoader as SvgAssetLoader).assetName ==
                  'assets/cassette/players/wm504/$name.svg',
        );
        expect(faded, findsOneWidget);
        for (final name in ['body', 'spindle', 'lid']) {
          expect(find.descendant(of: faded, matching: art(name)), findsNothing);
        }
      },
    );

    testWidgets('${variant.name}: no player art unless asked for', (
      tester,
    ) async {
      final assets = await pumpAssets(
        tester,
        CassetteScreenConfig(variant: variant),
      );
      expect(assets.where((a) => a.contains('/players/')), isEmpty);
    });
  }

  test('every layer a player draws is bundled', () async {
    TestWidgetsFlutterBinding.ensureInitialized();
    for (final player in CassettePlayer.values) {
      for (final layer in ['body', 'spindle', if (player.hasLid) 'lid']) {
        final path = 'assets/cassette/players/${player.name}/$layer.svg';
        await expectLater(rootBundle.load(path), completes, reason: path);
      }
    }
  });
}
