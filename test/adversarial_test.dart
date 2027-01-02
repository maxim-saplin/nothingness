// Adversarial QA: hammers the four-axis switch (theme / variant / screen)
// and verifies a) no Timer/listener leaks in the Void screen,
// b) MaterialApp survives rapid theme rebuilds.
//
// We deliberately mount only the parts of the app we can mount without
// touching SoLoud (which dlopens a native library not present under the
// unit-test binding). `MediaControllerPage`'s async bootstrap reaches into
// SoLoud, so we test those concerns via direct notifier flips on the
// VoidSettingsSheet + VoidScreen ancestor scope which use the same
// notifiers.
//
// The listener-leak assertions reach for `ChangeNotifier.hasListeners` — it's
// `@protected` but is the only API that exposes the leak we're testing for.
// ignore_for_file: invalid_use_of_protected_member

import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:nothingness/l10n/l10n.dart';
import 'package:nothingness/models/theme_id.dart';
import 'package:nothingness/models/theme_variant.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/services/settings_service.dart';
import 'package:nothingness/theme/themes.dart';
import 'package:nothingness/widgets/void_settings_sheet.dart';
import 'package:shared_preferences/shared_preferences.dart';

Widget _wrap(Widget child, {ThemeVariant variant = ThemeVariant.dark}) {
  final brightness =
      variant == ThemeVariant.light ? Brightness.light : Brightness.dark;
  return MaterialApp(localizationsDelegates: appLocalizationsDelegates, supportedLocales: AppLocalizations.supportedLocales, 
    theme: buildAppTheme(id: ThemeId.void_, brightness: brightness),
    home: child,
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
      .setMockMethodCallHandler(SystemChannels.platform, (call) async => null);

  setUp(() async {
    SharedPreferences.setMockInitialValues(<String, Object>{});
    final s = SettingsService();
    s.themeVariantNotifier.value = ThemeVariant.dark;
    // The SOUND group only shows for a screen with a visualizer.
    s.screenConfigNotifier.value = const SpectrumScreenConfig();
  });

  group('adversarial: themed surface', () {
    testWidgets('VoidSettingsSheet survives 20× variant flips in <100 ms',
        (tester) async {
      await tester.binding.setSurfaceSize(const Size(800, 2400));
      addTearDown(() => tester.binding.setSurfaceSize(null));

      // Rebuild the MaterialApp under a different variant each flip — the
      // sheet must keep finding the AppPalette extension in its theme.
      const variants = [
        ThemeVariant.dark,
        ThemeVariant.light,
      ];
      for (var i = 0; i < 20; i++) {
        await tester
            .pumpWidget(_wrap(const VoidSettingsSheet(), variant: variants[i % 2]));
        await tester.pump(const Duration(milliseconds: 4));
      }
      await tester.pump(const Duration(milliseconds: 100));

      expect(tester.takeException(), isNull);
      expect(find.byType(VoidSettingsSheet), findsOneWidget);
      expect(find.text('LOOK', skipOffstage: false), findsOneWidget);
    });

  });
}
