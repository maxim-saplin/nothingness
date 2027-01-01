import 'package:material_ui/material_ui.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../../theme/app_palette.dart';
import 'cassette_players.dart';
import 'cassette_shared.dart';

const _cassetteViewBox = Rect.fromLTWH(44, 119, 418, 257);
const _cassetteAspect = 418 / 257;
const _leftHub = Offset(167.1211, 237.9517);
const _rightHub = Offset(337.0508, 237.9517);
const _minPackRadius = 32.0;
const _maxPackRadius = 77.0;
const _titleFontScale = 0.92;
final _window = RRect.fromRectAndRadius(
  Rect.fromLTWH(109.9443, 202.3404, 283.625, 63.942),
  Radius.circular(6.173),
);
const _titleRegion = Rect.fromLTWH(112, 151, 279, 24);

/// The drawn cassette in theme colours, lying flat; the caller turns it.
class CassetteImageVariant extends StatelessWidget {
  const CassetteImageVariant(this.ctx, {super.key});

  final CassetteVariantContext ctx;

  @override
  Widget build(BuildContext context) {
    final palette = _palette(Theme.of(context).extension<AppPalette>()!);
    final progress = tapeProgress(ctx.positionMs, ctx.durationMs);

    return LayoutBuilder(
      builder: (context, box) {
        var width = box.maxWidth;
        if (width / _cassetteAspect > box.maxHeight) {
          width = box.maxHeight * _cassetteAspect;
        }
        final size = Size(width, width / _cassetteAspect);
        final spindle = ctx.config.showPlayer
            ? cassetteSpindle(ctx.config.player)
            : null;
        final unit = width / _cassetteViewBox.width;
        // [spindleRadius] is in 928-wide tape units.
        final spindleR = spindleRadius * width / 928;
        Widget drive(Offset hub, double angle) => Positioned.fromRect(
          rect: Rect.fromCircle(
            center: (hub - _cassetteViewBox.topLeft) * unit,
            radius: spindleR,
          ),
          child: Transform.rotate(angle: angle, child: spindle),
        );
        return Center(
          child: RepaintBoundary(
            child: ReelSpin(
              ctx: ctx,
              rpm: 7,
              speeds: [
                _maxPackRadius / _packRadius(1 - progress),
                _maxPackRadius / _packRadius(progress),
              ],
              builder: (context, angles, shown) => SizedBox.fromSize(
                size: size,
                child: Stack(
                  fit: StackFit.expand,
                  clipBehavior: Clip.none,
                  children: [
                    Opacity(
                      opacity: ctx.config.tapeOpacity,
                      child: Stack(
                        fit: StackFit.expand,
                        children: [
                          _layer('cassette', palette, _CassettePart.composite),
                          CustomPaint(
                            painter: _TitleCoverPainter(color: palette.label),
                          ),
                          CustomPaint(
                            painter: _TapePainter(
                              palette: palette,
                              progress: shown,
                            ),
                          ),
                          _rotatingHub(
                            '05-hub-left',
                            palette,
                            _leftHub,
                            angles[0],
                          ),
                          _rotatingHub(
                            '06-hub-right',
                            palette,
                            _rightHub,
                            angles[1],
                          ),
                        ],
                      ),
                    ),
                    if (spindle != null) ...[
                      drive(_leftHub, angles[0]),
                      drive(_rightHub, angles[1]),
                    ],
                    if (ctx.config.showPlayer && ctx.config.player.hasLid)
                      // This drawing is a little shallower than the bay.
                      cassetteLid(
                        ctx.config.player,
                        width / 928,
                        shift: (586 * width / 928 - size.height) / 2,
                      ),
                    CustomPaint(
                      painter: _TitlePainter(
                        title: (ctx.title ?? '').trim(),
                        artist: (ctx.artist ?? '').trim(),
                        color: palette.ink,
                        textScale: ctx.config.textScale,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        );
      },
    );
  }

  Widget _layer(String name, _CassettePalette palette, _CassettePart part) =>
      SvgPicture.asset(
        name == 'cassette'
            ? 'assets/cassette/cassette.svg'
            : 'assets/cassette/layers/$name.svg',
        fit: BoxFit.fill,
        excludeFromSemantics: true,
        colorMapper: _CassetteColorMapper(palette, part),
      );

  Widget _rotatingHub(
    String name,
    _CassettePalette palette,
    Offset center,
    double angle,
  ) => Transform.rotate(
    angle: angle,
    alignment: _alignmentAt(center),
    child: _layer(name, palette, _CassettePart.hub),
  );

  Alignment _alignmentAt(Offset point) => Alignment(
    (point.dx - _cassetteViewBox.center.dx) / (_cassetteViewBox.width / 2),
    (point.dy - _cassetteViewBox.center.dy) / (_cassetteViewBox.height / 2),
  );

  _CassettePalette _palette(AppPalette p) {
    final shell = Color.lerp(p.background, p.fgPrimary, 0.18)!;
    final label = Color.lerp(p.background, p.fgPrimary, 0.30)!;
    return _CassettePalette(
      background: p.background,
      shell: shell,
      label: label,
      window: Color.lerp(p.background, p.fgPrimary, 0.10)!,
      ink: _contrast(label),
      hub: shell,
      tape: Color.lerp(shell, p.fgPrimary, 0.52)!,
    );
  }
}

enum _CassettePart { hub, composite }

class _CassettePalette {
  const _CassettePalette({
    required this.background,
    required this.shell,
    required this.label,
    required this.window,
    required this.ink,
    required this.hub,
    required this.tape,
  });

  final Color background;
  final Color shell;
  final Color label;
  final Color window;
  final Color ink;
  final Color hub;
  final Color tape;

  @override
  bool operator ==(Object other) =>
      other is _CassettePalette &&
      other.background == background &&
      other.shell == shell &&
      other.label == label &&
      other.window == window &&
      other.ink == ink &&
      other.hub == hub &&
      other.tape == tape;

  @override
  int get hashCode =>
      Object.hash(background, shell, label, window, ink, hub, tape);
}

// Value equality matters: flutter_svg keys its decode cache on the mapper, so
// a new instance per build would re-decode every layer on each rebuild.
class _CassetteColorMapper extends ColorMapper {
  const _CassetteColorMapper(this.palette, this.part);

  final _CassettePalette palette;
  final _CassettePart part;

  @override
  bool operator ==(Object other) =>
      other is _CassetteColorMapper &&
      other.palette == palette &&
      other.part == part;

  @override
  int get hashCode => Object.hash(palette, part);

  @override
  Color substitute(
    String? id,
    String elementName,
    String attributeName,
    Color color,
  ) {
    switch (color.toARGB32()) {
      case 0xfffbfbf8:
        return switch (part) {
          _CassettePart.hub => palette.hub,
          _ => palette.shell,
        };
      case 0xffe8d5b7:
        return palette.label;
      case 0xffdce5e1:
        return palette.window;
      case 0xff262523:
        return palette.ink;
      case 0xff393733:
        return palette.tape;
      default:
        return color;
    }
  }
}

class _TapePainter extends CustomPainter {
  const _TapePainter({required this.palette, required this.progress});

  final _CassettePalette palette;
  final double progress;

  @override
  void paint(Canvas canvas, Size size) {
    final scaleX = size.width / _cassetteViewBox.width;
    final scaleY = size.height / _cassetteViewBox.height;
    canvas
      ..save()
      ..translate(
        -_cassetteViewBox.left * scaleX,
        -_cassetteViewBox.top * scaleY,
      )
      ..scale(scaleX, scaleY)
      // Stop at the inner edge of the 2-unit outline drawn by the composite
      // SVG, so the packs never eat into the window border.
      ..clipRRect(_window.deflate(1.0))
      // Wipe the composite's baked-in reels; the progress-driven packs replace
      // them and must be free to shrink below the baked radii.
      ..drawRRect(_window, Paint()..color = palette.window);

    _drawPack(canvas, _leftHub, 1 - progress);
    _drawPack(canvas, _rightHub, progress);
    canvas.restore();
  }

  void _drawPack(Canvas canvas, Offset center, double fill) {
    final radius = _packRadius(fill);
    canvas.drawCircle(center, radius, Paint()..color = palette.tape);
  }

  @override
  bool shouldRepaint(_TapePainter old) =>
      old.palette != palette || old.progress != progress;
}

double _packRadius(double fill) =>
    _minPackRadius + (_maxPackRadius - _minPackRadius) * fill.clamp(0.0, 1.0);

class _TitlePainter extends CustomPainter {
  const _TitlePainter({
    required this.title,
    required this.artist,
    required this.color,
    required this.textScale,
  });

  final String title;
  final String artist;
  final Color color;
  final double textScale;

  @override
  void paint(Canvas canvas, Size size) {
    final scaleX = size.width / _cassetteViewBox.width;
    final scaleY = size.height / _cassetteViewBox.height;
    final text = formatCassetteLabel(artist: artist, title: title);
    final painter = TextPainter(
      textAlign: TextAlign.center,
      textDirection: TextDirection.ltr,
      maxLines: 1,
      ellipsis: '...',
      text: TextSpan(
        text: text,
        style: TextStyle(
          color: color,
          fontFamily: 'Caveat',
          fontSize: _titleRegion.height * scaleY * _titleFontScale * textScale,
          fontWeight: FontWeight.w700,
          height: 1,
        ),
      ),
    )..layout(maxWidth: _titleRegion.width * scaleX);
    painter.paint(
      canvas,
      Offset(
        (_titleRegion.left - _cassetteViewBox.left) * scaleX,
        (_titleRegion.top - _cassetteViewBox.top) * scaleY,
      ),
    );
  }

  @override
  bool shouldRepaint(_TitlePainter old) =>
      old.title != title ||
      old.artist != artist ||
      old.color != color ||
      old.textScale != textScale;
}

class _TitleCoverPainter extends CustomPainter {
  const _TitleCoverPainter({required this.color});

  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final scaleX = size.width / _cassetteViewBox.width;
    final scaleY = size.height / _cassetteViewBox.height;
    canvas.drawRect(
      Rect.fromLTWH(
        (_titleRegion.left - _cassetteViewBox.left) * scaleX,
        (_titleRegion.top - _cassetteViewBox.top) * scaleY,
        _titleRegion.width * scaleX,
        _titleRegion.height * scaleY,
      ),
      Paint()..color = color,
    );
  }

  @override
  bool shouldRepaint(_TitleCoverPainter old) => old.color != color;
}

Color _contrast(Color color) => color.computeLuminance() > 0.42
    ? const Color(0xff1b1b1b)
    : const Color(0xfff8f7f1);
