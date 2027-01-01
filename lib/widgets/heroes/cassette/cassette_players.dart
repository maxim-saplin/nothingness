import 'dart:math' as math;
import 'dart:ui' show lerpDouble;

import 'package:flutter_svg/flutter_svg.dart';
import 'package:material_ui/material_ui.dart';
import 'package:vector_graphics/vector_graphics_compat.dart'
    show RenderingStrategy;

import '../../../models/screen_config.dart';

/// Where each player's art holds the cassette. Players are drawn upright, as
/// photographed, in cassette art units (928 = the width of a tape).
extension CassettePlayerArt on CassettePlayer {
  String get _root => 'assets/cassette/players/$name';

  Size get size => switch (this) {
    CassettePlayer.wm504 => const Size(684, 980),
    CassettePlayer.coolgeek => const Size(1251, 791),
    CassettePlayer.cp13 => const Size(1102, 811),
  };

  /// Top left of the cassette's place, set by where the spindles are.
  Offset get bay => switch (this) {
    CassettePlayer.wm504 => const Offset(22, 12),
    CassettePlayer.coolgeek => const Offset(84, 154),
    CassettePlayer.cp13 => const Offset(88, 166),
  };

  /// Quarter turns on screen; the tape head has to face the tape's open edge.
  int get turns => this == CassettePlayer.wm504 ? 0 : 1;

  double get cornerRadius => switch (this) {
    CassettePlayer.wm504 => 40,
    CassettePlayer.coolgeek => 18,
    CassettePlayer.cp13 => 20,
  };

  bool get hasLid => this == CassettePlayer.wm504;

  bool get hasSpectrum => this == CassettePlayer.cp13;
}

/// Radius of a drive spindle in cassette art units: inside every reel's teeth.
const spindleRadius = 31.0;

/// The player's drive spindle, seen through the bore of a reel.
Widget cassetteSpindle(CassettePlayer player) =>
    SvgPicture.asset('${player._root}/spindle.svg', excludeFromSemantics: true);

/// A player drawn behind [cassette], which arrives unrotated.
class CassettePlayerFrame extends StatelessWidget {
  const CassettePlayerFrame({
    super.key,
    required this.player,
    required this.cassette,
    required this.spectrum,
    required this.spectrumData,
  });

  final CassettePlayer player;
  final Widget cassette;
  final Listenable spectrum;
  final List<double> Function() spectrumData;

  /// Room kept above and below a player for its spectrum.
  static const _spectrumRoom = 48.0;

  @override
  Widget build(BuildContext context) {
    Widget art(String name) => SvgPicture.asset(
      '${player._root}/$name.svg',
      fit: BoxFit.fill,
      excludeFromSemantics: true,
      renderingStrategy: RenderingStrategy.raster,
    );

    return LayoutBuilder(
      builder: (context, box) {
        final size = player.size;
        final screen = player.turns.isOdd ? size.flipped : size;
        final room = player.hasSpectrum ? _spectrumRoom : 0.0;
        final s = math.min(
          box.maxWidth / screen.width,
          (box.maxHeight - 2 * room) / screen.height,
        );
        // The cassette sits with its tape edge to the right of the screen.
        final tapeTurns = (3 - player.turns) % 4;
        final tape = tapeTurns.isOdd
            ? const Size(586, 928)
            : const Size(928, 586);

        return Stack(
          alignment: Alignment.center,
          children: [
            if (player.hasSpectrum)
              Positioned.fill(
                child: RepaintBoundary(
                  child: CustomPaint(
                    painter: _SpectrumTails(
                      repaint: spectrum,
                      data: spectrumData,
                      gap: screen.height * s,
                      color: Theme.of(context).colorScheme.onSurface,
                    ),
                  ),
                ),
              ),
            RotatedBox(
              quarterTurns: player.turns,
              child: Container(
                width: size.width * s,
                height: size.height * s,
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(player.cornerRadius * s),
                  boxShadow: [
                    BoxShadow(
                      color: const Color(0x55000000),
                      blurRadius: 30 * s,
                      offset: Offset(0, 8 * s),
                    ),
                  ],
                ),
                child: Stack(
                  fit: StackFit.expand,
                  children: [
                    art('body'),
                    Positioned.fromRect(
                      rect: player.bay * s & tape * s,
                      child: RotatedBox(
                        quarterTurns: tapeTurns,
                        child: cassette,
                      ),
                    ),
                    if (player.hasLid) art('lid'),
                  ],
                ),
              ),
            ),
          ],
        );
      },
    );
  }
}

/// Thin bars running out of both ends of the player, mirrored, loudest low
/// frequencies next to it.
class _SpectrumTails extends CustomPainter {
  _SpectrumTails({
    required Listenable repaint,
    required this.data,
    required this.gap,
    required this.color,
  }) : super(repaint: repaint);

  final List<double> Function() data;

  /// Height the player takes in the middle.
  final double gap;
  final Color color;

  static const _pitch = 4.0;

  @override
  void paint(Canvas canvas, Size size) {
    final values = data();
    if (values.isEmpty) return;
    final reach = (size.height - gap) / 2;
    final paint = Paint()..color = color.withValues(alpha: 0.4);
    final centre = size.width / 2;

    for (var i = 0; (i + 1) * _pitch <= reach; i++) {
      final at = i * _pitch / reach * (values.length - 1);
      final low = at.floor();
      final level = lerpDouble(
        values[low],
        values[math.min(low + 1, values.length - 1)],
        at - low,
      )!;
      // A fixed unevenness, so a few buckets still read as a waveform.
      final uneven = 0.45 + 0.55 * math.sin(i * 12.9898).abs();
      final half = 7 + level * uneven * size.width * 0.16;
      for (final y in [
        reach - (i + 1) * _pitch,
        reach + gap + i * _pitch + 2,
      ]) {
        // Dotted, like the print on the box.
        for (var x = 0.0; x < half; x += 3) {
          canvas
            ..drawRect(Rect.fromLTWH(centre + x, y, 2, 1.5), paint)
            ..drawRect(Rect.fromLTWH(centre - x - 2, y, 2, 1.5), paint);
        }
      }
    }
  }

  @override
  bool shouldRepaint(_SpectrumTails old) =>
      old.gap != gap || old.color != color;
}
