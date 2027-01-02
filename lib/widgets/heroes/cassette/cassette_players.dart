import 'dart:math' as math;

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
    CassettePlayer.tomashi => const Size(1095, 777),
  };

  /// Top left of the cassette's place, set by where the spindles are.
  Offset get bay => switch (this) {
    CassettePlayer.wm504 => const Offset(22, 12),
    CassettePlayer.coolgeek => const Offset(84, 154),
    CassettePlayer.cp13 => const Offset(88, 166),
    CassettePlayer.tomashi => const Offset(81, 152),
  };

  /// Quarter turns on screen; the tape head has to face the tape's open edge.
  int get turns => this == CassettePlayer.wm504 ? 0 : 1;

  double get cornerRadius => switch (this) {
    CassettePlayer.wm504 => 40,
    CassettePlayer.coolgeek => 18,
    CassettePlayer.cp13 => 20,
    CassettePlayer.tomashi => 42,
  };

  /// Print on the clear lid, drawn over the cassette.
  bool get hasLid =>
      this == CassettePlayer.wm504 || this == CassettePlayer.tomashi;

  /// A column of LEDs that the app lights with the music.
  bool get hasLeds => this == CassettePlayer.coolgeek;
}

/// Radius of a drive spindle in cassette art units: inside every reel's teeth.
const spindleRadius = 31.0;

/// The player's drive spindle, seen through the bore of a reel.
Widget cassetteSpindle(CassettePlayer player) =>
    SvgPicture.asset('${player._root}/spindle.svg', excludeFromSemantics: true);

/// The print on a player's clear lid, for a tape to put into its own stack
/// just under the track name. [unit] is one tape art unit; [shift] is where the
/// stack starts below the top of the bay.
Widget cassetteLid(CassettePlayer player, double unit, {double shift = 0}) {
  final Size(:width, :height) = player.size;
  final Offset(:dx, :dy) = player.bay;
  // The whole player, seen from the tape lying flat.
  final sideways = player.turns.isOdd;
  final left = sideways ? 928 + dx - width : 928 + dy - height;
  final top = sideways ? 586 + dy - height : -dx;

  return Positioned(
    left: left * unit,
    top: top * unit - shift,
    width: (sideways ? width : height) * unit,
    height: (sideways ? height : width) * unit,
    child: RotatedBox(
      quarterTurns: sideways ? 2 : 1,
      child: _playerLayer(player, 'lid'),
    ),
  );
}

Widget _playerLayer(CassettePlayer player, String name) => SvgPicture.asset(
  '${player._root}/$name.svg',
  fit: BoxFit.fill,
  excludeFromSemantics: true,
  renderingStrategy: RenderingStrategy.raster,
);

/// A player drawn behind [cassette], which arrives unrotated.
class CassettePlayerFrame extends StatelessWidget {
  const CassettePlayerFrame({
    super.key,
    required this.player,
    required this.flat,
    required this.cassette,
    required this.spectrum,
    required this.spectrumData,
  });

  final CassettePlayer player;

  /// Turns the whole assembly so the tape lies flat, for a wide slot.
  final bool flat;
  final Widget cassette;
  final Listenable spectrum;
  final List<double> Function() spectrumData;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, box) {
        final size = player.size;
        final turns = (player.turns + (flat ? 1 : 0)) % 4;
        final screen = turns.isOdd ? size.flipped : size;
        final s = math.min(
          box.maxWidth / screen.width,
          box.maxHeight / screen.height,
        );
        // The tape's edge faces right, or down when flat.
        final tapeTurns = (3 - player.turns) % 4;
        final tape = tapeTurns.isOdd
            ? const Size(586, 928)
            : const Size(928, 586);

        return Center(
          child: RotatedBox(
            quarterTurns: turns,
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
                  _playerLayer(player, 'body'),
                  Positioned.fromRect(
                    rect: player.bay * s & tape * s,
                    child: RotatedBox(quarterTurns: tapeTurns, child: cassette),
                  ),
                  if (player.hasLeds)
                    RepaintBoundary(
                      key: const ValueKey<String>('cassette-player-leds'),
                      child: CustomPaint(
                        painter: _LedBar(repaint: spectrum, data: spectrumData),
                      ),
                    ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}

/// The Coolgeek's LED column as a level bar, filling from LED01.
class _LedBar extends CustomPainter {
  _LedBar({required Listenable repaint, required this.data})
    : super(repaint: repaint);

  final List<double> Function() data;

  // Where the body art has LED01, and the step up to the next.
  static const _first = Offset(1126.5, 723);
  static const _pitch = 14.02;
  static const _count = 25;

  @override
  void paint(Canvas canvas, Size size) {
    final values = data();
    // Between the average and the loudest bucket, so the bar both moves and
    // reaches the top.
    final level = values.isEmpty
        ? 0.0
        : (values.reduce(math.max) +
                  values.reduce((a, b) => a + b) / values.length) /
              2;
    final lit = (level * _count).round();
    canvas.scale(size.width / CassettePlayer.coolgeek.size.width);

    final dim = Paint()..color = const Color(0x99000000);
    final halo = Paint()..color = const Color(0x55ffc04a);
    final core = Paint()..color = const Color(0xfffff0bd);
    for (var i = 0; i < _count; i++) {
      final centre = _first.translate(0, -i * _pitch);
      final pad = RRect.fromRectAndRadius(
        Rect.fromCenter(center: centre, width: 13, height: 9.2),
        const Radius.circular(4),
      );
      if (i < lit) {
        canvas
          ..drawRRect(pad.inflate(4), halo)
          ..drawRRect(pad, core);
      } else {
        canvas.drawRRect(pad, dim);
      }
    }
  }

  @override
  bool shouldRepaint(_LedBar old) => true;
}
