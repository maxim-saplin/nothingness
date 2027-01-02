import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import 'package:nothingness/l10n/l10n.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/models/spectrum_settings.dart';
import 'package:nothingness/screens/void_screen.dart';
import 'package:nothingness/services/playback_controller.dart';
import 'package:nothingness/services/playlist_store.dart';
import 'package:nothingness/models/theme_id.dart';
import 'package:nothingness/theme/themes.dart';
import 'test_harness.dart';
import 'test_overlay.dart';

/// Test-only entrypoint for emulator integration tests.
///
/// - No AudioService / platform playback.
/// - Deterministic fake transport (controllable per-path load outcomes).
/// - Always-on test overlay for stable UI selectors + diagnostics.
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  final harness = TestHarness.instance;

  final playlist = PlaylistStore(
    boxOpener: (hive) => hive.openBox<dynamic>(
      'playlistBox_test_${DateTime.now().microsecondsSinceEpoch}',
    ),
  );

  final controller = PlaybackController(
    transport: harness.transport,
    playlist: playlist,
    debugPlaybackLogs: false,
    captureRecentLogs: true,
  );
  await controller.init();
  harness.controller = controller;

  runApp(
    ChangeNotifierProvider<PlaybackController>.value(
      value: controller,
      child: MaterialApp(
        debugShowCheckedModeBanner: false,
        localizationsDelegates: appLocalizationsDelegates,
        supportedLocales: AppLocalizations.supportedLocales,
        theme: buildAppTheme(id: ThemeId.void_, brightness: Brightness.dark),
        home: Stack(
          children: const [
            VoidScreen(
              config: SpectrumScreenConfig(),
              settings: SpectrumSettings(),
            ),
            TestOverlay(),
          ],
        ),
      ),
    ),
  );
}
