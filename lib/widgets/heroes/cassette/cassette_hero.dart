import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../../../models/screen_config.dart';
import '../../../services/playback_controller.dart';
import '../base_hero_container.dart';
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
    final info = context.select<PlaybackController, ({String? title, String? artist, int positionMs, int durationMs})>(
      (playback) => (
        title: playback.songInfo?.title,
        artist: playback.songInfo?.artist,
        positionMs: playback.songInfo?.position ?? 0,
        durationMs: playback.songInfo?.duration ?? 0,
      ),
    );
    final isPlaying =
        context.select<PlaybackController, bool>((playback) => playback.isPlaying);

    final ctx = CassetteVariantContext(
      config: config,
      title: info.title,
      artist: info.artist,
      isPlaying: isPlaying,
      positionMs: scrubMs ?? info.positionMs,
      durationMs: info.durationMs,
      scrubbing: scrubMs != null,
    );

    return BaseHeroContainer(
      alignment: Alignment.center,
      child: cassetteVariantBuilders[config.variant]!(ctx),
    );
  }
}
