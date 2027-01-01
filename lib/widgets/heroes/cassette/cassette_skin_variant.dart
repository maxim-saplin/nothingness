import 'dart:math' as math;

import 'package:flutter_svg/flutter_svg.dart';
import 'package:material_ui/material_ui.dart';
import 'package:vector_graphics/vector_graphics_compat.dart'
    show RenderingStrategy;

import 'cassette_players.dart';
import 'cassette_shared.dart';
import 'cassette_skins.dart';

export 'cassette_skins.dart';

const _size = Size(928, 586);

// The ribbon, in art units.
const _tapeWidth = 3.5;
const _tapeColor = Color(0xff2a1d1a);
const _tapeSheen = Color(0x40c9b2a4);
const _tapeMark = Color(0x66705247);

/// A cassette composed from SVG layers, with progress-driven tape packs, a
/// moving tape, rotating hubs and a track name sticker. Drawn lying flat; the
/// caller turns it.
class CassetteSkinVariant extends StatelessWidget {
  const CassetteSkinVariant(this.ctx, {required this.skin, super.key});

  final CassetteVariantContext ctx;
  final CassetteSkin skin;

  @override
  Widget build(BuildContext context) {
    final progress = tapeProgress(ctx.positionMs, ctx.durationMs);

    return LayoutBuilder(
      builder: (context, box) {
        final width = math.min(box.maxWidth, box.maxHeight * _size.aspectRatio);
        final s = width / _size.width;

        Widget svg(
          String name, {
          RenderingStrategy strategy = RenderingStrategy.picture,
        }) => SvgPicture.asset(
          '${skin.root}/$name.svg',
          fit: BoxFit.fill,
          excludeFromSemantics: true,
          renderingStrategy: strategy,
        );
        // Static art is rasterised once; the reels repaint at 60fps over it.
        Widget still(String name) =>
            svg(name, strategy: RenderingStrategy.raster);
        Widget disc(Offset center, double radius, Widget child) =>
            Positioned.fromRect(
              rect: Rect.fromCircle(center: center * s, radius: radius * s),
              child: child,
            );

        final below = [for (final name in skin.below) still(name)];
        final underHubs = [for (final name in skin.underHubs) still(name)];
        final overHubs = [for (final name in skin.overHubs) still(name)];
        final leftHub = svg(skin.leftHubArt);
        final rightHub = svg(skin.rightHubArt);
        final hubLight = svg('hub_light');
        final spindle = ctx.config.showPlayer
            ? cassetteSpindle(ctx.config.player)
            : null;
        final sticker = Positioned.fromRect(
          rect: Rect.fromPoints(
            skin.sticker.topLeft * s,
            skin.sticker.bottomRight * s,
          ),
          child: _Sticker(
            size: skin.sticker.size,
            onLabel: skin.onLabel,
            label: formatCassetteLabel(artist: ctx.artist, title: ctx.title),
            scale: s,
            textScale: ctx.config.textScale,
          ),
        );

        return Center(
          child: RepaintBoundary(
            child: ReelSpin(
              ctx: ctx,
              rpm: 7,
              // A smaller pack turns faster; the third entry drives the tape.
              speeds: [
                skin.maxPack / skin.packRadius(1 - progress),
                skin.maxPack / skin.packRadius(progress),
                6,
              ],
              builder: (context, angles, shown) => SizedBox(
                width: width,
                height: width / _size.aspectRatio,
                child: DecoratedBox(
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(22 * s),
                    boxShadow: [
                      BoxShadow(
                        // A faded tape would show its own shadow through.
                        color: Color.fromRGBO(
                          0,
                          0,
                          0,
                          ctx.config.tapeOpacity / 3,
                        ),
                        blurRadius: 20 * s,
                        offset: Offset(0, 6 * s),
                      ),
                    ],
                  ),
                  child: Stack(
                    fit: StackFit.expand,
                    // A player's lid print reaches past the tape.
                    clipBehavior: Clip.none,
                    children: [
                      Opacity(
                        opacity: ctx.config.tapeOpacity,
                        child: Stack(
                          fit: StackFit.expand,
                          children: [
                            ...below,
                            CustomPaint(
                              painter: _TapeBeltPainter(
                                skin: skin,
                                phase: angles[2] / (2 * math.pi),
                                leftRadius: skin.packRadius(1 - shown),
                                rightRadius: skin.packRadius(shown),
                              ),
                            ),
                            ClipRRect(
                              clipper: _WindowClipper(skin.window, s),
                              child: Stack(
                                children: [
                                  disc(
                                    skin.leftHub,
                                    skin.packRadius(1 - shown),
                                    svg('pack'),
                                  ),
                                  disc(
                                    skin.rightHub,
                                    skin.packRadius(shown),
                                    svg('pack'),
                                  ),
                                ],
                              ),
                            ),
                            ...underHubs,
                            // Counter-clockwise: tape leaves the left reel along the
                            // bottom and winds onto the right one.
                            disc(
                              skin.leftHub,
                              skin.leftHubRadius,
                              Transform.rotate(
                                angle: -angles[0],
                                child: leftHub,
                              ),
                            ),
                            disc(
                              skin.rightHub,
                              skin.rightHubRadius,
                              Transform.rotate(
                                angle: -angles[1],
                                child: rightHub,
                              ),
                            ),
                            // The light stays put while the hub turns under it.
                            disc(skin.leftHub, skin.leftHubRadius, hubLight),
                            disc(skin.rightHub, skin.rightHubRadius, hubLight),
                            ...overHubs,
                          ],
                        ),
                      ),
                      if (spindle != null) ...[
                        disc(
                          skin.leftHub,
                          spindleRadius,
                          Transform.rotate(angle: -angles[0], child: spindle),
                        ),
                        disc(
                          skin.rightHub,
                          spindleRadius,
                          Transform.rotate(angle: -angles[1], child: spindle),
                        ),
                      ],
                      if (ctx.config.showPlayer && ctx.config.player.hasLid)
                        cassetteLid(ctx.config.player, s),
                      sticker,
                    ],
                  ),
                ),
              ),
            ),
          ),
        );
      },
    );
  }
}

/// The track name: a paper label stuck on the tape, or handwriting straight on
/// the label the art already has.
class _Sticker extends StatelessWidget {
  const _Sticker({
    required this.size,
    required this.onLabel,
    required this.label,
    required this.scale,
    required this.textScale,
  });

  /// Label size in art units.
  final Size size;
  final bool onLabel;
  final String label;
  final double scale;
  final double textScale;

  @override
  Widget build(BuildContext context) {
    final inset = onLabel ? 8.0 : 20.0;
    final style = TextStyle(
      inherit: false,
      fontFamily: 'Caveat',
      fontWeight: FontWeight.w700,
      fontSize: size.height * 0.68 * textScale * scale,
      height: 1,
      color: const Color(0xff1c2750),
      textBaseline: TextBaseline.alphabetic,
    );
    // Long names shrink, up to a point, before they are cut.
    final measure = TextPainter(
      text: TextSpan(text: label, style: style),
      textDirection: TextDirection.ltr,
      maxLines: 1,
    )..layout();
    final fit = ((size.width - 2 * inset) * scale / measure.width).clamp(
      0.7,
      1.0,
    );
    measure.dispose();

    final text = Padding(
      padding: EdgeInsets.fromLTRB(
        inset * scale,
        onLabel ? 0 : 5 * scale,
        inset * scale,
        0,
      ),
      child: Align(
        alignment: onLabel ? Alignment.bottomLeft : Alignment.centerLeft,
        child: Text(
          label,
          key: const ValueKey<String>('cassette-sticker'),
          maxLines: 1,
          softWrap: false,
          overflow: TextOverflow.ellipsis,
          textScaler: TextScaler.noScaling,
          style: style.copyWith(fontSize: style.fontSize! * fit),
        ),
      ),
    );
    if (onLabel) return text;

    return Transform.rotate(
      angle: -0.006,
      child: DecoratedBox(
        decoration: BoxDecoration(
          // Cream paper with a gold band along the top edge.
          gradient: const LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [
              Color(0xffcdb46c),
              Color(0xffcdb46c),
              Color(0xfff6f0de),
              Color(0xffe6dcc0),
            ],
            stops: [0, 0.13, 0.13, 1],
          ),
          borderRadius: BorderRadius.circular(5 * scale),
          boxShadow: [
            BoxShadow(
              color: const Color(0x80000000),
              blurRadius: 4 * scale,
              offset: Offset(0, 2 * scale),
            ),
          ],
        ),
        child: text,
      ),
    );
  }
}

class _WindowClipper extends CustomClipper<RRect> {
  const _WindowClipper(this.window, this.scale);

  final RRect window;
  final double scale;

  @override
  RRect getClip(Size size) => RRect.fromLTRBR(
    window.left * scale,
    window.top * scale,
    window.right * scale,
    window.bottom * scale,
    Radius.circular(window.tlRadiusX * scale),
  );

  @override
  bool shouldReclip(_WindowClipper old) =>
      old.window != window || old.scale != scale;
}

/// Taut ribbon, tangent to both reels, around the two guide wheels and straight
/// along the front edge past the head openings.
class _TapeBeltPainter extends CustomPainter {
  const _TapeBeltPainter({
    required this.skin,
    required this.phase,
    required this.leftRadius,
    required this.rightRadius,
  });

  final CassetteSkin skin;

  /// Fraction of one dash period the tape has travelled.
  final double phase;
  final double leftRadius;
  final double rightRadius;

  @override
  void paint(Canvas canvas, Size size) {
    canvas
      ..save()
      ..scale(size.width / _size.width);

    final drumR = skin.drumRadius;
    Offset tangentNormal(Offset pack, double packR, Offset drum) {
      final v = drum - pack;
      final d = v.distance;
      final u = v / d;
      final perp = Offset(-u.dy, u.dx);
      final c = ((packR - drumR) / d).clamp(-1.0, 1.0);
      final sn = math.sqrt(1.0 - c * c);
      return pack.dx < drum.dx ? u * c - perp * sn : u * c + perp * sn;
    }

    // The ribbon's outer edge meets the pack's rim, and a short lead around
    // each reel hides its ends under the pack.
    final lapL = leftRadius - _tapeWidth / 2;
    final lapR = rightRadius - _tapeWidth / 2;
    const lead = 0.35;
    final nL = tangentNormal(skin.leftHub, lapL, skin.leftDrum);
    final nR = tangentNormal(skin.rightHub, lapR, skin.rightDrum);
    final start = skin.leftHub + nL * lapL;
    final end = skin.rightHub + nR * lapR;
    final touch = skin.leftDrum + nL * drumR;
    // In 0..2π, so the wrap stays the short way when the tape passes 180°.
    final angleL = math.atan2(nL.dy, nL.dx) % (2 * math.pi);
    final angleR = math.atan2(nR.dy, nR.dx);

    final path = Path()
      ..arcTo(
        Rect.fromCircle(center: skin.leftHub, radius: lapL),
        angleL - lead,
        lead,
        true,
      )
      ..lineTo(start.dx, start.dy)
      ..lineTo(touch.dx, touch.dy)
      ..arcTo(
        Rect.fromCircle(center: skin.leftDrum, radius: drumR),
        angleL,
        math.pi / 2 - angleL,
        false,
      )
      ..lineTo(skin.rightDrum.dx, skin.rightDrum.dy + drumR)
      ..arcTo(
        Rect.fromCircle(center: skin.rightDrum, radius: drumR),
        math.pi / 2,
        angleR - math.pi / 2,
        false,
      )
      ..lineTo(end.dx, end.dy)
      ..arcTo(
        Rect.fromCircle(center: skin.rightHub, radius: lapR),
        angleR,
        -lead,
        false,
      );

    Paint stroke(Color color, double width) => Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = width
      ..strokeJoin = StrokeJoin.round
      ..color = color;

    canvas
      ..drawPath(path, stroke(const Color(0x40000000), _tapeWidth + 0.8))
      ..drawPath(path, stroke(_tapeColor, _tapeWidth))
      // Centred: an offset highlight reads as a second stripe.
      ..drawPath(path, stroke(_tapeSheen, 0.8));

    const period = 26.0;
    const dash = 9.0;
    final mark = stroke(_tapeMark, _tapeWidth * 0.37);
    for (final metric in path.computeMetrics()) {
      for (var x = phase * period - period; x < metric.length; x += period) {
        final a = x.clamp(0.0, metric.length);
        final b = (x + dash).clamp(0.0, metric.length);
        if (b > a) canvas.drawPath(metric.extractPath(a, b), mark);
      }
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(_TapeBeltPainter old) =>
      old.skin != skin ||
      old.phase != phase ||
      old.leftRadius != leftRadius ||
      old.rightRadius != rightRadius;
}
