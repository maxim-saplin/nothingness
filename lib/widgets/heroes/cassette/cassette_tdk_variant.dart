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

    // Real cassette tape path: reel -> guide drum (top/bottom right in the
    // portrait view) -> down through the central head opening -> other guide
    // drum -> other reel.  Drums are the two circular transport wheels.
    const leftDrum = Offset(91, 511);
    const rightDrum = Offset(823, 511);
    const drumR = 39.0;
    final leftAttach = Offset(
      _leftHub.dx - leftRadius * 0.55,
      _leftHub.dy + leftRadius * 0.84,
    );
    final rightAttach = Offset(
      _rightHub.dx + rightRadius * 0.55,
      _rightHub.dy + rightRadius * 0.84,
    );
    final path = Path()
      ..moveTo(leftAttach.dx, leftAttach.dy)
      ..cubicTo(
        leftAttach.dx - 25, leftAttach.dy + 35,
        leftDrum.dx + 25, leftDrum.dy - 78,
        leftDrum.dx, leftDrum.dy - drumR,
      )
      ..arcTo(
        Rect.fromCircle(center: leftDrum, radius: drumR),
        -3.141592653589793 / 2,
        -3.141592653589793,
        false,
      )
      ..cubicTo(
        leftDrum.dx + 70, leftDrum.dy + 58,
        372, 524,
        416, 512,
      )
      ..lineTo(512, 512)
      ..cubicTo(
        556, 524,
        rightDrum.dx - 70, rightDrum.dy + 58,
        rightDrum.dx, rightDrum.dy + drumR,
      )
      ..arcTo(
        Rect.fromCircle(center: rightDrum, radius: drumR),
        3.141592653589793 / 2,
        -3.141592653589793,
        false,
      )
      ..cubicTo(
        rightDrum.dx - 25, rightDrum.dy - 78,
        rightAttach.dx + 25, rightAttach.dy + 35,
        rightAttach.dx, rightAttach.dy,
      );

    final shadow = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 16
      ..strokeCap = StrokeCap.butt
      ..color = const Color(0x55000000);
    canvas.drawPath(path.shift(const Offset(0, 2.4)), shadow);

    final tape = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 11.5
      ..strokeCap = StrokeCap.butt
      ..color = dark ? const Color(0xff6b5a4d) : const Color(0xff3a2c22);
    canvas.drawPath(path, tape);

    final sheen = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.8
      ..strokeCap = StrokeCap.butt
      ..color = dark ? const Color(0x77e2d2ba) : const Color(0x55baa283);
    canvas.drawPath(path.shift(const Offset(0, -3.8)), sheen);

    for (final metric in path.computeMetrics()) {
      const period = 30.0;
      const seg = 12.0;
      final phase = (angle / (2 * 3.141592653589793)) * period;
      final mark = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 6.5
        ..strokeCap = StrokeCap.butt
        ..color = dark ? const Color(0xaa2f241d) : const Color(0x66c7b08f);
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
