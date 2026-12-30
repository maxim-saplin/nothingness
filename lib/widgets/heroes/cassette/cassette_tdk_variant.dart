import 'dart:math' as math;

import 'package:material_ui/material_ui.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../../theme/app_palette.dart';
import 'cassette_shared.dart';

const _size = Size(928, 586);
const _aspect = 928 / 586;
const _window = Rect.fromLTWH(26, 24, 876, 382);
const _windowRadius = 15.0;

const _leftHub = Offset(268.5, 264.5);
const _leftHubRadius = 79.71;
const _rightHub = Offset(661.5, 266.5);
const _rightHubRadius = 83.52;
const _hubDrawScale = 1.08;
const _leftHubDrawRadius = _leftHubRadius * _hubDrawScale;
const _rightHubDrawRadius = _rightHubRadius * _hubDrawScale;
const _minPackRadius =
    (_leftHubDrawRadius > _rightHubDrawRadius
        ? _leftHubDrawRadius
        : _rightHubDrawRadius) +
    4.0;
const _maxPackRadius = 195.0;

double _packRadius(double fill) =>
    _minPackRadius + (_maxPackRadius - _minPackRadius) * fill.clamp(0.0, 1.0);

/// TDK CDing II cassette: photo-faithful static vector artwork (shell and
/// print) composed with dynamic vector tape packs and concentric rotating
/// hub sprites.
class CassetteTdkVariant extends StatelessWidget {
  const CassetteTdkVariant(
    this.ctx, {
    this.vertical = true,
    this.framed = true,
    super.key,
  });

  final CassetteVariantContext ctx;
  final bool vertical;

  /// When false, paints edge-to-edge (used by the 928x586 QA harness).
  final bool framed;

  @override
  Widget build(BuildContext context) {
    final palette = Theme.of(context).extension<AppPalette>()!;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final base = isDark ? 'assets/cassette/tdk/dark' : 'assets/cassette/tdk';
    final progress = tapeProgress(ctx.positionMs, ctx.durationMs);

    final cassette = LayoutBuilder(
      builder: (context, box) {
        var width = box.maxWidth;
        if (width / _aspect > box.maxHeight) {
          width = box.maxHeight * _aspect;
        }
        final size = Size(width, width / _aspect);
        final s = size.width / _size.width;

        Widget pack(Offset center, double radius) => Positioned(
              left: (center.dx - radius) * s,
              top: (center.dy - radius) * s,
              width: radius * 2 * s,
              height: radius * 2 * s,
              child: SvgPicture.asset(
                '$base/pack.svg',
                fit: BoxFit.fill,
                excludeFromSemantics: true,
              ),
            );

        Widget hub(double angle, Offset center, double radius) {
          final d = radius * 2 * s;
          return Positioned(
            left: center.dx * s - d / 2,
            top: center.dy * s - d / 2,
            width: d,
            height: d,
            child: Transform.rotate(
              angle: angle,
              child: SvgPicture.asset(
                '$base/hub.svg',
                fit: BoxFit.fill,
                excludeFromSemantics: true,
              ),
            ),
          );
        }

        // Light stays fixed while the hub artwork rotates underneath.
        Widget hubLight(Offset center, double radius) {
          final d = radius * 2 * s;
          return Positioned(
            left: center.dx * s - d / 2,
            top: center.dy * s - d / 2,
            width: d,
            height: d,
            child: SvgPicture.asset(
              '$base/hub_light.svg',
              fit: BoxFit.fill,
              excludeFromSemantics: true,
            ),
          );
        }

        final lp = _packRadius(1 - progress);
        final rp = _packRadius(progress);

        return Center(
          child: RepaintBoundary(
            child: ReelSpin(
              isPlaying: ctx.isPlaying,
              rpm: 7,
              builder: (context, angle) => SizedBox.fromSize(
                size: size,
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
                      SvgPicture.asset(
                        '$base/layers/shell.svg',
                        fit: BoxFit.fill,
                        excludeFromSemantics: true,
                      ),
                      SvgPicture.asset(
                        '$base/layers/shell_enh.svg',
                        fit: BoxFit.fill,
                        excludeFromSemantics: true,
                      ),
                      SvgPicture.asset(
                        '$base/layers/bay_detail.svg',
                        fit: BoxFit.fill,
                        excludeFromSemantics: true,
                      ),
                      Positioned.fill(
                        child: CustomPaint(
                          painter: _TapeBeltPainter(
                            angle: angle,
                            dark: isDark,
                            leftRadius: lp,
                            rightRadius: rp,
                          ),
                        ),
                      ),
                      ClipPath(
                        clipper: _WindowClipper(s),
                        child: Stack(
                          children: [
                            pack(_leftHub, lp),
                            pack(_rightHub, rp),
                          ],
                        ),
                      ),
                      SvgPicture.asset(
                        '$base/layers/labels.svg',
                        fit: BoxFit.fill,
                        excludeFromSemantics: true,
                      ),
                      SvgPicture.asset(
                        '$base/layers/grain.svg',
                        fit: BoxFit.fill,
                        excludeFromSemantics: true,
                      ),
                      hub(
                        angle * (_maxPackRadius / lp),
                        _leftHub,
                        _leftHubDrawRadius,
                      ),
                      hub(
                        angle * (_maxPackRadius / rp),
                        _rightHub,
                        _rightHubDrawRadius,
                      ),
                      hubLight(_leftHub, _leftHubDrawRadius),
                      hubLight(_rightHub, _rightHubDrawRadius),
                    ],
                  ),
                ),
              ),
            ),
          ),
        );
      },
    );

    if (!framed) {
      return ColoredBox(
        color: palette.background,
        child: vertical
            ? RotatedBox(quarterTurns: 3, child: cassette)
            : cassette,
      );
    }
    return ColoredBox(
      color: palette.background,
      child: SafeArea(
        child: Stack(
          children: [
            Positioned.fill(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(24, 56, 24, 14),
                child: vertical
                    ? RotatedBox(quarterTurns: 3, child: cassette)
                    : cassette,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _WindowClipper extends CustomClipper<Path> {
  const _WindowClipper(this.scale);

  final double scale;

  @override
  Path getClip(Size size) => Path()
    ..addRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(
          _window.left * scale,
          _window.top * scale,
          _window.width * scale,
          _window.height * scale,
        ),
        Radius.circular(_windowRadius * scale),
      ),
    );

  @override
  bool shouldReclip(_WindowClipper old) => old.scale != scale;
}


class _TapeBeltPainter extends CustomPainter {
  const _TapeBeltPainter({
    required this.angle,
    required this.dark,
    required this.leftRadius,
    required this.rightRadius,
  });

  final double angle;
  final bool dark;
  final double leftRadius;
  final double rightRadius;

  @override
  void paint(Canvas canvas, Size size) {
    final k = size.width / 928.0;
    canvas.save();
    canvas.scale(k);

    // Taut ribbon, tangent to both reels and wrapped around the two guide
    // drums, then straight through the central head opening (vertical in the
    // portrait layout).  Geometry is recomputed for the current pack radii.
    const leftDrum = Offset(91, 511);
    const rightDrum = Offset(823, 511);
    const drumR = 44.0;

    Offset tangentNormal(Offset pack, double packR, Offset drum) {
      final v = drum - pack;
      final d = v.distance;
      final u = v / d;
      final perp = Offset(-u.dy, u.dx);
      final c = ((packR - drumR) / d).clamp(-1.0, 1.0);
      final sn = math.sqrt(1.0 - c * c);
      return pack.dx < drum.dx
          ? u * c - perp * sn
          : u * c + perp * sn;
    }

    final nL = tangentNormal(_leftHub, leftRadius, leftDrum);
    final nR = tangentNormal(_rightHub, rightRadius, rightDrum);
    final attachL = _leftHub + nL * leftRadius;
    final attachR = _rightHub + nR * rightRadius;
    final touchL = leftDrum + nL * drumR;
    final angleL = math.atan2(nL.dy, nL.dx);
    final angleR = math.atan2(nR.dy, nR.dx);
    // Small turns around the guide drums, then the long horizontal run along
    // the front (bottom) edge of the cassette, between drums and shell edge.
    final arcL = math.pi / 2 - angleL;
    final arcR = angleR - math.pi / 2;

    final path = Path()..moveTo(attachL.dx, attachL.dy);
    path.lineTo(touchL.dx, touchL.dy);
    void addArc(Offset center, double radius, double from, double sweep) {
      const steps = 20;
      for (var i = 1; i <= steps; i++) {
        final a = from + sweep * i / steps;
        final p = center + Offset(math.cos(a), math.sin(a)) * radius;
        path.lineTo(p.dx, p.dy);
      }
    }

    addArc(leftDrum, drumR, angleL, arcL);
    path.lineTo(rightDrum.dx, rightDrum.dy + drumR);
    addArc(rightDrum, drumR, math.pi / 2, arcR);
    path.lineTo(attachR.dx, attachR.dy);

    final outline = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 9.0
      ..strokeCap = StrokeCap.butt
      ..strokeJoin = StrokeJoin.round
      ..color = const Color(0x99000000);
    canvas.drawPath(path, outline);

    final tape = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 7.0
      ..strokeCap = StrokeCap.butt
      ..strokeJoin = StrokeJoin.round
      ..color = dark ? const Color(0xff4e525f) : const Color(0xff343741);
    canvas.drawPath(path, tape);

    final sheen = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.0
      ..strokeCap = StrokeCap.butt
      ..strokeJoin = StrokeJoin.round
      ..color = dark ? const Color(0x99aeb5c4) : const Color(0x66aab1c0);
    canvas.drawPath(path.shift(const Offset(0, -1.4)), sheen);

    for (final metric in path.computeMetrics()) {
      const period = 26.0;
      const seg = 9.0;
      final phase = (angle / (2 * 3.141592653589793)) * period;
      final mark = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.6
        ..strokeCap = StrokeCap.butt
        ..color = dark ? const Color(0xaa646a78) : const Color(0x553a3d48);
      for (var x = -period; x < metric.length; x += period) {
        final start = ((x + phase) % period + period) % period - period;
        final a = start.clamp(0.0, metric.length);
        final b = (start + seg).clamp(0.0, metric.length);
        if (b > a) canvas.drawPath(metric.extractPath(a, b), mark);
      }
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(_TapeBeltPainter old) =>
      old.angle != angle ||
      old.dark != dark ||
      old.leftRadius != leftRadius ||
      old.rightRadius != rightRadius;
}
