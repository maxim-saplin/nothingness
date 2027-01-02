import 'package:material_ui/material_ui.dart';

import '../theme/app_geometry.dart';
import '../theme/app_palette.dart';
import '../theme/app_typography.dart';
import '../widgets/mono_page.dart';

/// Inline cheat-sheet of every gesture / control in the Void chrome. Reached from the ABOUT group of [VoidSettingsSheet].
class HelpScreen extends StatelessWidget {
  const HelpScreen({super.key});

  static Future<void> push(BuildContext context) => Navigator.of(context)
      .push(MaterialPageRoute<void>(builder: (_) => const HelpScreen()));

  @override
  Widget build(BuildContext context) {
    final palette = Theme.of(context).extension<AppPalette>()!;
    final typography = Theme.of(context).extension<AppTypography>()!;
    final geometry = Theme.of(context).extension<AppGeometry>()!;

    return MonoPage(
      title: 'help',
      children: [
        const MonoGroup('VISUAL'),
        _entry('tap middle', 'play / pause the current track', palette, typography, geometry),
        _entry('tap left side', 'previous track', palette, typography, geometry),
        _entry('tap right side', 'next track', palette, typography, geometry),
        _entry('swipe ← →', 'seek', palette, typography, geometry),
        _entry('swipe ↑', 'open the browser', palette, typography, geometry),
        const MonoGroup('BROWSER'),
        _entry('tap folder', 'enter folder', palette, typography, geometry),
        _entry('long-press folder', 'recursively shuffle all tracks', palette, typography, geometry),
        _entry('tap track', 'replace queue with the folder; play this', palette, typography, geometry),
        _entry('long-press track', 'play once, then resume previous queue', palette, typography, geometry),
        _entry('< ..', 'go up one folder (bottom of the list)', palette, typography, geometry),
        _entry('back button', 'go up one folder; exits at root', palette, typography, geometry),
        const MonoGroup('CRUMB'),
        _entry('long-press path', 'in the open browser: search the whole library', palette, typography, geometry),
        _entry('tap a result', 'play it; the rest of the results queue up', palette, typography, geometry),
        _entry('× in search', 'leave search; original queue is restored', palette, typography, geometry),
        const MonoGroup('TRANSPORT'),
        _entry('icons', 'prev / play-pause / next', palette, typography, geometry),
        _entry('bottom hairline', 'tap or drag to seek', palette, typography, geometry),
        const MonoGroup('CHROME'),
        _entry('⋮ top-right', 'open settings', palette, typography, geometry),
        _entry('immersive', 'hide chrome — hero fills the screen', palette, typography, geometry),
        _entry('transport', 'show or hide the prev/play/next strip', palette, typography, geometry),
        _entry('screen', 'cycle visualisation (spectrum / polo / dot / void / cassette)', palette, typography, geometry),
        const SizedBox(height: 24),
      ],
    );
  }

  Widget _entry(
    String trigger,
    String effect,
    AppPalette palette,
    AppTypography typography,
    AppGeometry geometry,
  ) {
    return Container(
      constraints: BoxConstraints(minHeight: geometry.rowHeight),
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
      decoration: BoxDecoration(
        border: Border(
          bottom: BorderSide(color: palette.divider, width: geometry.dividerThickness),
        ),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 152,
            padding: const EdgeInsets.only(right: 12),
            child: Text(
              trigger,
              style: TextStyle(
                color: palette.fgPrimary,
                fontFamily: typography.monoFamily,
                fontSize: typography.rowSize,
              ),
            ),
          ),
          Expanded(
            child: Text(
              effect,
              style: TextStyle(
                color: palette.fgSecondary,
                fontFamily: typography.monoFamily,
                fontSize: typography.rowSize,
                height: 1.35,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
