import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../../models/screen_config.dart';
import '../../models/song_info.dart';
import '../../services/playback_controller.dart';
import '../haptics.dart';
import '../retro_lcd_display.dart';
import '../skin_layout.dart';
import 'base_hero_container.dart';

/// Polo head unit in the Void hero slot, the same photo in both themes. Polo's transport is part of the image, not the chrome.
class PoloHero extends StatelessWidget {
  const PoloHero({
    super.key,
    required this.config,
    this.debugLayout = false,
  });

  final PoloScreenConfig config;
  final bool debugLayout;

  @override
  Widget build(BuildContext context) {
    final songInfo =
        context.select<PlaybackController, SongInfo?>((player) => player.songInfo);
    final transport = context.read<PlaybackController>();

    return BaseHeroContainer(
      // Upright screens keep the unit below the ⋮ button, even in a short slot.
      padding: EdgeInsets.fromLTRB(
        12,
        MediaQuery.orientationOf(context) == Orientation.portrait ? 48 : 12,
        12,
        12,
      ),
      child: SkinLayout(
        backgroundImagePath: config.backgroundImagePath,
        lcdRect: config.lcdRect,
        debugLayout: debugLayout,
        lcdContent: RetroLcdDisplay(
          songInfo: songInfo,
          fontFamily: config.fontFamily,
          textColor: config.textColor,
          textScale: config.textScale,
        ),
        controlAreas: [
          SkinControlArea(
            rect: config.prevRect,
            shape: SkinControlShape.rectangle,
            onTap: () {
              skipHaptic();
              transport.previous();
            },
            debugLabel: 'Prev',
          ),
          SkinControlArea(
            rect: config.playPauseRect,
            shape: SkinControlShape.circle,
            onTap: () {
              playPauseHaptic();
              transport.playPause();
            },
            debugLabel: 'Play/Pause',
          ),
          SkinControlArea(
            rect: config.nextRect,
            shape: SkinControlShape.rectangle,
            onTap: () {
              skipHaptic();
              transport.next();
            },
            debugLabel: 'Next',
          ),
        ],
      ),
    );
  }
}
