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
                      ClipPath(
                        clipper: _WindowClipper(s),
                        child: Stack(
                          children: [
                            Positioned.fill(
                              child: CustomPaint(
                                painter: _TapeBeltPainter(
                                  angle: angle,
                                  dark: isDark,
                                ),
                              ),
                            ),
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
  const _TapeBeltPainter({required this.angle, required this.dark});

  final double angle;
  final bool dark;

  static final Path _belt = Path()
    ..moveTo(306, 366)
    ..cubicTo(384, 393, 545, 393, 624, 369);

  @override
  void paint(Canvas canvas, Size size) {
    final k = size.width / 928.0;
    canvas.save();
    canvas.scale(k);
    final base = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 14
      ..strokeCap = StrokeCap.round
      ..color = dark ? const Color(0xff5a514b) : const Color(0xff2d2724);
    canvas.drawPath(_belt, base);
    final edge = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.4
      ..strokeCap = StrokeCap.round
      ..color = dark
          ? const Color(0x66d9cfc3)
          : const Color(0x4dbfb2a6);
    canvas.drawPath(_belt.shift(const Offset(0, -4.5)), edge);
    final metrics = _belt.computeMetrics();
    final dash = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3.2
      ..strokeCap = StrokeCap.round
      ..color = dark
          ? const Color(0xcc201b18)
          : const Color(0xff100d0b);
    for (final metric in metrics) {
      const period = 26.0;
      const seg = 9.0;
      final phase = (angle / (2 * 3.141592653589793)) * period;
      for (var x = -period; x < metric.length; x += period) {
        final start = ((x + phase) % period + period) % period - period;
        final a = start.clamp(0.0, metric.length);
        final b = (start + seg).clamp(0.0, metric.length);
        if (b > a) {
          canvas.drawPath(metric.extractPath(a, b), dash);
        }
      }
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(_TapeBeltPainter old) =>
      old.angle != angle || old.dark != dark;
}
