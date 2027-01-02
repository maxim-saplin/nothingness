import 'package:material_ui/material_ui.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:nothingness/l10n/l10n.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/theme/palettes/void_dark.dart';
import 'package:nothingness/theme/palettes/void_light.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_image_variant.dart';
import 'package:nothingness/widgets/heroes/cassette/cassette_shared.dart';

void main() {
  test('formats the cassette label as artist then song', () {
    expect(
      formatCassetteLabel(artist: 'Test Artist', title: 'A Song'),
      'Test Artist - A Song',
    );
    expect(formatCassetteLabel(title: 'A Song'), 'A Song');
    expect(formatCassetteLabel(artist: 'Test Artist'), 'Test Artist');
    expect(formatCassetteLabel(), 'NO TAPE LOADED');
  });

  testWidgets('renders the drawn cassette from bundled layers in both themes', (
    tester,
  ) async {
    final context = CassetteVariantContext(
      config: const CassetteScreenConfig(),
      title: 'A Carefully Named Mixtape',
      artist: 'Test Artist',
      isPlaying: false,
      positionMs: 35 * 1000,
      durationMs: 100 * 1000,
    );

    for (final palette in [voidPaletteLight, voidPaletteDark]) {
      await tester.pumpWidget(
        MaterialApp(localizationsDelegates: appLocalizationsDelegates, supportedLocales: AppLocalizations.supportedLocales, 
          theme: ThemeData(extensions: [palette]),
          home: Center(
            child: SizedBox(
              width: 418,
              height: 257,
              child: CassetteImageVariant(context),
            ),
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 100));

      expect(find.byType(CassetteImageVariant), findsOneWidget);
      expect(tester.takeException(), isNull);
    }
  });

  testWidgets(
    'identical rebuild keeps layer loaders equal, so SVGs are not re-decoded',
    (tester) async {
      final context = CassetteVariantContext(
        config: const CassetteScreenConfig(),
        title: 'A Carefully Named Mixtape',
        artist: 'Test Artist',
        isPlaying: false,
        positionMs: 35 * 1000,
        durationMs: 100 * 1000,
      );
      Widget app() => MaterialApp(localizationsDelegates: appLocalizationsDelegates, supportedLocales: AppLocalizations.supportedLocales, 
        theme: ThemeData(extensions: [voidPaletteDark]),
        home: Center(
          child: SizedBox(
            width: 418,
            height: 257,
            child: CassetteImageVariant(context),
          ),
        ),
      );
      List<BytesLoader> loaders() => tester
          .widgetList<SvgPicture>(find.byType(SvgPicture))
          .map((w) => w.bytesLoader)
          .toList();

      await tester.pumpWidget(app());
      final first = loaders();
      await tester.pumpWidget(app());
      expect(loaders(), first);
    },
  );
}
