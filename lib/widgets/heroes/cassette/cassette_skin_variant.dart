import 'dart:math' as math;

import 'package:flutter_svg/flutter_svg.dart';
import 'package:material_ui/material_ui.dart';
import 'package:vector_graphics/vector_graphics_compat.dart'
    show RenderingStrategy;

import '../../../theme/app_palette.dart';
import 'cassette_shared.dart';

const _size = Size(928, 586);

const _stickerFontSize = 38.0;

typedef TapeInk = ({Color tape, Color sheen, Color mark});

/// Artwork and geometry of one cassette skin, in the 928x586 art space.
enum CassetteSkin {
  /// TDK CDing II as layered clip art, with its own dark-theme artwork.
  tdkClipArt(
    root: 'assets/cassette/tdk',
    darkRoot: 'assets/cassette/tdk/dark',
    below: ['layers/shell', 'layers/shell_enh', 'layers/bay_detail'],
    underHubs: ['layers/labels', 'layers/grain'],
    overHubs: [],
    leftHub: Offset(268.5, 264.5),
    rightHub: Offset(661.5, 266.5),
    leftHubRadius: 79.71 * 1.08,
    rightHubRadius: 83.52 * 1.08,
    minPack: 83.52 * 1.08 + 4,
    maxPack: 195,
    window: RRect.fromLTRBXY(26, 24, 902, 406, 15, 15),
    leftDrum: Offset(91, 511),
    rightDrum: Offset(823, 511),
    drumRadius: 44,
    tapeWidth: 7,
    sticker: _writeOnStrip,
    ink: (
      tape: Color(0xff343741),
      sheen: Color(0x66aab1c0),
      mark: Color(0x553a3d48),
    ),
    darkInk: (
      tape: Color(0xff4e525f),
      sheen: Color(0x99aeb5c4),
      mark: Color(0xaa646a78),
    ),
  ),

  /// TDK CDing II, photo-real and identical in both themes.
  tdkPhoto(
    root: 'assets/cassette/tdk_photo',
    darkRoot: 'assets/cassette/tdk_photo',
    below: ['shell'],
    underHubs: [],
    overHubs: ['front'],
    leftHub: Offset(270, 263),
    rightHub: Offset(660, 268),
    leftHubRadius: 101,
    rightHubRadius: 101,
    minPack: 101,
    maxPack: 235,
    window: RRect.fromLTRBXY(12, 10, 920, 424, 0, 0),
    leftDrum: Offset(98.5, 524),
    rightDrum: Offset(834, 523.5),
    drumRadius: 37.5,
    tapeWidth: 5,
    sticker: _writeOnStrip,
    ink: _brownTape,
    darkInk: _brownTape,
  );

  const CassetteSkin({
    required this.root,
    required this.darkRoot,
    required this.below,
    required this.underHubs,
    required this.overHubs,
    required this.leftHub,
    required this.rightHub,
    required this.leftHubRadius,
    required this.rightHubRadius,
    required this.minPack,
    required this.maxPack,
    required this.window,
    required this.leftDrum,
    required this.rightDrum,
    required this.drumRadius,
    required this.tapeWidth,
    required this.sticker,
    required this.ink,
    required this.darkInk,
  });

  final String root, darkRoot;

  /// Static layers: under the tape, then over the packs below and above the
  /// rotating hubs.
  final List<String> below, underHubs, overHubs;
  final Offset leftHub, rightHub, leftDrum, rightDrum;
  final double leftHubRadius, rightHubRadius, minPack, maxPack;
  final double drumRadius, tapeWidth;

  /// Area the tape packs show through.
  final RRect window;

  /// Where the track name label is stuck.
  final Rect sticker;
  final TapeInk ink, darkInk;

  double packRadius(double fill) =>
      minPack + (maxPack - minPack) * fill.clamp(0.0, 1.0);
}

/// The "A:" strip of the TDK shell.
const _writeOnStrip = Rect.fromLTWH(180, 366, 612, 56);

const _brownTape = (
  tape: Color(0xff2a1d1a),
  sheen: Color(0x80c9b2a4),
  mark: Color(0x66705247),
);

/// A cassette composed from SVG layers, with progress-driven tape packs, a
/// moving tape, rotating hubs and a track name sticker.
class CassetteSkinVariant extends StatelessWidget {
  const CassetteSkinVariant(this.ctx, {required this.skin, super.key});

  final CassetteVariantContext ctx;
  final CassetteSkin skin;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final root = isDark ? skin.darkRoot : skin.root;
    final progress = tapeProgress(ctx.positionMs, ctx.durationMs);
    final leftPack = skin.packRadius(1 - progress);
    final rightPack = skin.packRadius(progress);

    final cassette = LayoutBuilder(
      builder: (context, box) {
        final width = math.min(box.maxWidth, box.maxHeight * _size.aspectRatio);
        final s = width / _size.width;

        Widget svg(
          String name, {
          RenderingStrategy strategy = RenderingStrategy.picture,
        }) => SvgPicture.asset(
          '$root/$name.svg',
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
        final packs = ClipRRect(
          clipper: _WindowClipper(skin.window, s),
          child: Stack(
            children: [
              disc(skin.leftHub, leftPack, svg('pack')),
              disc(skin.rightHub, rightPack, svg('pack')),
            ],
          ),
        );
        final underHubs = [for (final name in skin.underHubs) still(name)];
        final overHubs = [for (final name in skin.overHubs) still(name)];
        final hub = svg('hub');
        final hubLight = svg('hub_light');
        final sticker = Positioned.fromRect(
          rect: Rect.fromPoints(
            skin.sticker.topLeft * s,
            skin.sticker.bottomRight * s,
          ),
          child: _Sticker(
            width: skin.sticker.width,
            label: formatCassetteLabel(artist: ctx.artist, title: ctx.title),
            scale: s,
            textScale: ctx.config.textScale,
          ),
        );

        return Center(
          child: RepaintBoundary(
            child: ReelSpin(
              isPlaying: ctx.isPlaying,
              rpm: 7,
              // A smaller pack turns faster; the third entry drives the tape.
              speeds: [skin.maxPack / leftPack, skin.maxPack / rightPack, 6],
              builder: (context, angles) => SizedBox(
                width: width,
                height: width / _size.aspectRatio,
                child: DecoratedBox(
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(22 * s),
                    boxShadow: [
                      BoxShadow(
                        color: const Color(0x55000000),
                        blurRadius: 20 * s,
                        offset: Offset(0, 6 * s),
                      ),
                    ],
                  ),
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      ...below,
                      CustomPaint(
                        painter: _TapeBeltPainter(
                          skin: skin,
                          ink: isDark ? skin.darkInk : skin.ink,
                          phase: angles[2] / (2 * math.pi),
                          leftRadius: leftPack,
                          rightRadius: rightPack,
                        ),
                      ),
                      packs,
                      ...underHubs,
                      // Counter-clockwise: tape leaves the left reel along the
                      // bottom and winds onto the right one.
                      disc(
                        skin.leftHub,
                        skin.leftHubRadius,
                        Transform.rotate(angle: -angles[0], child: hub),
                      ),
                      disc(
                        skin.rightHub,
                        skin.rightHubRadius,
                        Transform.rotate(angle: -angles[1], child: hub),
                      ),
                      // The light stays put while the hub turns under it.
                      disc(skin.leftHub, skin.leftHubRadius, hubLight),
                      disc(skin.rightHub, skin.rightHubRadius, hubLight),
                      ...overHubs,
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

    return ColoredBox(
      color: theme.extension<AppPalette>()!.background,
      child: SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(24, 56, 24, 14),
          child: RotatedBox(quarterTurns: 3, child: cassette),
        ),
      ),
    );
  }
}

/// Paper label carrying the track name.
class _Sticker extends StatelessWidget {
  const _Sticker({
    required this.width,
    required this.label,
    required this.scale,
    required this.textScale,
  });

  /// Label width in art units.
  final double width;
  final String label;
  final double scale;
  final double textScale;

  @override
  Widget build(BuildContext context) {
    final style = TextStyle(
      inherit: false,
      fontFamily: 'Caveat',
      fontWeight: FontWeight.w700,
      fontSize: _stickerFontSize * textScale * scale,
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
    final fit = ((width - 40) * scale / measure.width).clamp(0.7, 1.0);
    measure.dispose();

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
        child: Padding(
          padding: EdgeInsets.fromLTRB(20 * scale, 5 * scale, 20 * scale, 0),
          child: Align(
            alignment: Alignment.centerLeft,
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
        ),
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
    required this.ink,
    required this.phase,
    required this.leftRadius,
    required this.rightRadius,
  });

  final CassetteSkin skin;
  final TapeInk ink;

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

    final nL = tangentNormal(skin.leftHub, leftRadius, skin.leftDrum);
    final nR = tangentNormal(skin.rightHub, rightRadius, skin.rightDrum);
    final start = skin.leftHub + nL * leftRadius;
    final end = skin.rightHub + nR * rightRadius;
    final touch = skin.leftDrum + nL * drumR;
    // In 0..2π, so the wrap stays the short way when the tape passes 180°.
    final angleL = math.atan2(nL.dy, nL.dx) % (2 * math.pi);
    final angleR = math.atan2(nR.dy, nR.dx);

    final path = Path()
      ..moveTo(start.dx, start.dy)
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
      ..lineTo(end.dx, end.dy);

    Paint stroke(Color color, double width) => Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = width
      ..strokeJoin = StrokeJoin.round
      ..color = color;

    canvas
      ..drawPath(path, stroke(const Color(0x99000000), skin.tapeWidth + 2))
      ..drawPath(path, stroke(ink.tape, skin.tapeWidth))
      ..drawPath(path.shift(const Offset(0, -1.4)), stroke(ink.sheen, 1));

    const period = 26.0;
    const dash = 9.0;
    final mark = stroke(ink.mark, skin.tapeWidth * 0.37);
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
      old.ink != ink ||
      old.phase != phase ||
      old.leftRadius != leftRadius ||
      old.rightRadius != rightRadius;
}
