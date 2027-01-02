import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:nothingness/l10n/l10n.dart';
import 'package:nothingness/models/screen_config.dart';
import 'package:nothingness/models/theme_id.dart';
import 'package:nothingness/services/playback_controller.dart';
import 'package:nothingness/theme/themes.dart';
import 'package:nothingness/widgets/heroes/polo_hero.dart';
import 'package:provider/provider.dart';

import '../services/mock_audio_transport.dart';

Widget _buildPoloHero({required Brightness brightness}) {
  final provider = PlaybackController(transport: MockAudioTransport());
  return ChangeNotifierProvider<PlaybackController>.value(
    value: provider,
    child: MaterialApp(localizationsDelegates: appLocalizationsDelegates, supportedLocales: AppLocalizations.supportedLocales, 
      theme: buildAppTheme(id: ThemeId.void_, brightness: brightness),
      home: const Scaffold(
        body: PoloHero(config: PoloScreenConfig()),
      ),
    ),
  );
}

void main() {
  testWidgets('the head unit keeps its own colours in both themes', (
    tester,
  ) async {
    for (final brightness in Brightness.values) {
      await tester.pumpWidget(_buildPoloHero(brightness: brightness));
      await tester.pump();

      expect(find.byType(ColorFiltered), findsNothing);
    }
  });
}
