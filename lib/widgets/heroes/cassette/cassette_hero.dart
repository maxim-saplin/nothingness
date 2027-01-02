import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../../../models/screen_config.dart';
import '../../../services/playback_controller.dart';
import '../../../theme/app_palette.dart';
import '../base_hero_container.dart';
import 'cassette_players.dart';
import 'cassette_registry.dart';
import 'cassette_shared.dart';

/// Hero slot widget for the cassette screen. Reads [PlaybackController] via
/// Provider, assembles a [CassetteVariantContext], and delegates to the
/// variant builder from [cassetteVariantBuilders].
class CassetteHero extends StatelessWidget {
  const CassetteHero({super.key, required this.config, this.scrubMs});

  final CassetteScreenConfig config;

  /// Where a swipe-seek in progress points; the tape follows it.
  final int? scrubMs;

  @override
  Widget build(BuildContext context) {
    final info = context
        .select<
          PlaybackController,
          ({String? title, String? artist, int positionMs, int durationMs})
        >(
          (playback) => (
            title: playback.songInfo?.title,
            artist: playback.songInfo?.artist,
            positionMs: playback.songInfo?.position ?? 0,
            durationMs: playback.songInfo?.duration ?? 0,
          ),
        );
    final isPlaying = context.select<PlaybackController, bool>(
      (playback) => playback.isPlaying,
    );

    final ctx = CassetteVariantContext(
      config: config,
      title: info.title,
      artist: info.artist,
      isPlaying: isPlaying,
      positionMs: scrubMs ?? info.positionMs,
      durationMs: info.durationMs,
      scrubbing: scrubMs != null,
    );

    final cassette = cassetteVariantBuilders[config.variant]!(ctx);
    // The drawn Mono tape has more air around it in its own art.
    final side = config.showPlayer
        ? 12.0
        : (config.variant == CassetteVariant.v1 ? 14.0 : 24.0);
    final playback = context.read<PlaybackController>();
    // Upright screens keep the tape below the ⋮ button, even in a short slot.
    final top =
        MediaQuery.orientationOf(context) == Orientation.portrait ? 56.0 : 24.0;

    return BaseHeroContainer(
      child: ColoredBox(
        color: Theme.of(context).extension<AppPalette>()!.background,
        child: SafeArea(
          child: LayoutBuilder(
            builder: (context, box) {
              // In a wide slot the tape lies flat; upright it would be tiny.
              final flat = box.maxWidth > box.maxHeight;
              return Padding(
                padding: EdgeInsets.fromLTRB(side, top, side, 14),
                child: config.showPlayer
                    ? CassettePlayerFrame(
                        player: config.player,
                        flat: flat,
                        cassette: cassette,
                        spectrum: playback.spectrumListenable,
                        spectrumData: () => playback.spectrumData,
                      )
                    : RotatedBox(quarterTurns: flat ? 0 : 3, child: cassette),
              );
            },
          ),
        ),
      ),
    );
  }
}
