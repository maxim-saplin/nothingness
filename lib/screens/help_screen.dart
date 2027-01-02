import 'package:material_ui/material_ui.dart';

import '../l10n/l10n.dart';
import '../l10n/labels.dart';
import '../models/screen_config.dart';
import '../services/platform_channels.dart';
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

    final l10n = context.l10n;
    Widget entry(String trigger, String effect) =>
        _entry(trigger, effect, palette, typography, geometry);

    return MonoPage(
      title: l10n.help,
      children: [
        MonoGroup(l10n.helpVisual),
        entry(l10n.tapMiddle, l10n.tapMiddleDo),
        entry(l10n.tapLeft, l10n.previousTrack),
        entry(l10n.tapRight, l10n.nextTrack),
        entry(l10n.swipeSides, l10n.seek),
        entry(l10n.swipeUpGesture, l10n.openBrowser),
        MonoGroup(l10n.helpBrowser),
        entry(l10n.tapFolder, l10n.enterFolder),
        entry(l10n.holdFolder, l10n.shuffleFolder),
        entry(l10n.tapTrack, l10n.tapTrackDo),
        entry(l10n.holdTrack, l10n.playOnce),
        entry('< ..', l10n.upRow),
        // Only Android has a system back button.
        if (PlatformChannels.isAndroid)
          entry(l10n.backButton, l10n.backButtonDo),
        MonoGroup(l10n.helpCrumb),
        entry(l10n.holdPath, l10n.searchLibrary),
        entry(l10n.tapResult, l10n.tapResultDo),
        entry(l10n.closeInSearch, l10n.closeInSearchDo),
        MonoGroup(l10n.helpTransport),
        entry(l10n.icons, l10n.iconsDo),
        entry(l10n.hairline, l10n.hairlineDo),
        MonoGroup(l10n.helpChrome),
        entry(l10n.topRight, l10n.openSettings),
        entry(l10n.immersive, l10n.immersiveDo),
        entry(l10n.transport, l10n.transportDo),
        entry(l10n.screen, l10n.cycleScreens(
            ScreenType.values.map(l10n.screenName).join(' / '))),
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
