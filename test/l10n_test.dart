import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:nothingness/l10n/l10n.dart';
import 'package:nothingness/models/app_language.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/models/theme_id.dart';
import 'package:nothingness/screens/help_screen.dart';
import 'package:nothingness/services/settings_service.dart';
import 'package:nothingness/theme/themes.dart';
import 'package:nothingness/widgets/void_settings_sheet.dart';
import 'package:shared_preferences/shared_preferences.dart';

Map<String, String> _messages(String language) =>
    (jsonDecode(File('lib/l10n/app_$language.arb').readAsStringSync())
            as Map<String, dynamic>)
        .entries
        .where((e) => !e.key.startsWith('@'))
        .fold({}, (all, e) => all..[e.key] = e.value as String);

Set<String> _placeholders(String message) => RegExp(
  r'\{(\w+)[,}]',
).allMatches(message).map((m) => m[1]!).toSet()..removeAll(['one', 'other']);

Widget _app(Widget home, {Locale? locale}) => MaterialApp(
  theme: buildAppTheme(id: ThemeId.void_, brightness: Brightness.dark),
  locale: locale,
  localizationsDelegates: appLocalizationsDelegates,
  supportedLocales: AppLocalizations.supportedLocales,
  home: home,
);

Future<void> _phone(WidgetTester tester) async {
  await tester.binding.setSurfaceSize(const Size(360, 4000));
  addTearDown(() => tester.binding.setSurfaceSize(null));
}

void main() {
  setUp(() => SharedPreferences.setMockInitialValues(<String, Object>{}));

  final languages = [
    for (final l in AppLanguage.values)
      if (l.locale != null) l.name,
  ];

  test('every language has the same messages and placeholders as English', () {
    final english = _messages('en');
    for (final language in languages) {
      final messages = _messages(language);
      expect(messages.keys, unorderedEquals(english.keys), reason: language);
      for (final key in english.keys) {
        expect(
          _placeholders(messages[key]!),
          _placeholders(english[key]!),
          reason: '$language $key',
        );
      }
    }
    expect(
      AppLocalizations.supportedLocales.map((l) => l.languageCode),
      unorderedEquals(languages),
    );
  });

  testWidgets('an unsupported system language falls back to English', (
    tester,
  ) async {
    tester.platformDispatcher.localesTestValue = const [Locale('ja')];
    addTearDown(tester.platformDispatcher.clearLocalesTestValue);

    await tester.pumpWidget(_app(const HelpScreen()));

    expect(find.text('help'), findsOneWidget);
  });

  testWidgets('picking a language saves it', (tester) async {
    await _phone(tester);
    final settings = SettingsService();
    addTearDown(() => settings.languageNotifier.value = AppLanguage.system);
    await tester.pumpWidget(_app(const VoidSettingsSheet()));

    await tester.tap(find.byKey(const ValueKey('void-settings-language')));
    await tester.pump();
    await tester.tap(find.byKey(const ValueKey('void-settings-language-de')));
    await tester.pump();

    expect(settings.languageNotifier.value, AppLanguage.de);
    expect(
      (await SharedPreferences.getInstance()).getString('language'),
      'de',
    );
  });

  for (final language in languages) {
    testWidgets('$language fits a narrow phone: settings and help', (
      tester,
    ) async {
      await _phone(tester);
      final locale = Locale(language);
      final settings = SettingsService();
      for (final config in const <ScreenConfig>[
        SpectrumScreenConfig(),
        DotScreenConfig(),
        CassetteScreenConfig(showPlayer: true),
      ]) {
        settings.screenConfigNotifier.value = config;
        await tester.pumpWidget(
          _app(const VoidSettingsSheet(), locale: locale),
        );
        await tester.pump();
        expect(tester.takeException(), isNull, reason: '${config.type}');
      }

      await tester.pumpWidget(_app(const HelpScreen(), locale: locale));
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);
    });
  }
}
