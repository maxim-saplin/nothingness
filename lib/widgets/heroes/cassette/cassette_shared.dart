import 'dart:math' as math;

import 'package:flutter/scheduler.dart';
import 'package:material_ui/material_ui.dart';

import '../../../models/screen_config.dart';

// ---------------------------------------------------------------------------
// ReelSpin
// ---------------------------------------------------------------------------

/// Animates cassette reels: they turn while playing, hold when paused, and
/// wind to the new place after a seek.
///
/// PERF CONTRACT:
/// This widget drives a LOCAL ticker — it NEVER calls
/// PlaybackController.notifyListeners and never triggers a tree-wide rebuild.
/// The [builder] MUST be wrapped in a RepaintBoundary by the caller so reel
/// rotation stays in its own layer and does not invalidate surrounding widgets
/// on every 60fps tick.
class ReelSpin extends StatefulWidget {
  const ReelSpin({
    super.key,
    required this.ctx,
    required this.speeds,
    required this.builder,
    this.rpm = 1.8,
  });

  final CassetteVariantContext ctx;

  /// Turns each reel makes per base revolution.
  final List<double> speeds;

  /// Called with each reel's angle in radians (0 .. 2π), in [speeds] order, and
  /// the tape progress to draw, which trails the real one during a wind.
  final Widget Function(
    BuildContext context,
    List<double> angles,
    double progress,
  )
  builder;

  /// Base revolutions per minute when playing.
  final double rpm;

  @override
  State<ReelSpin> createState() => _ReelSpinState();
}

class _ReelSpinState extends State<ReelSpin>
    with SingleTickerProviderStateMixin {
  /// The position timer steps a few hundred ms; a bigger change is a seek or
  /// a new track.
  static const _jumpMs = 1000;

  /// Base revolutions for winding the whole tape.
  static const _windTurns = 6.0;

  /// Most a reel turns in one frame while winding: a six-tooth hub looks like
  /// it runs backwards as the step nears 30°.
  static const _maxWindStep = 24 * math.pi / 180;

  late final Ticker _ticker = createTicker(_onTick);
  late final List<double> _angles = List.filled(widget.speeds.length, 0);
  late double _shown = _target;
  bool _winding = false;
  Duration _last = Duration.zero;

  double get _target =>
      tapeProgress(widget.ctx.positionMs, widget.ctx.durationMs);

  @override
  void initState() {
    super.initState();
    _run();
  }

  void _run() {
    final needed = widget.ctx.isPlaying || _winding;
    if (needed && !_ticker.isActive) {
      _last = Duration.zero;
      _ticker.start();
    } else if (!needed && _ticker.isActive) {
      _ticker.stop();
    }
  }

  // Integrated per reel: scaling one wrapped angle would snap a reel back on
  // every wrap and jump whenever its speed changes.
  void _onTick(Duration elapsed) {
    final seconds = (elapsed - _last).inMicroseconds / 1e6;
    _last = elapsed;
    setState(() {
      final spin = widget.ctx.isPlaying ? seconds * widget.rpm / 60 : 0.0;
      var wind = 0.0;
      if (_winding) {
        final gap = _target - _shown;
        if (gap.abs() < 0.002) {
          wind = gap;
          _shown = _target;
          _winding = false;
        } else {
          wind = gap * (1 - math.exp(-seconds / 0.12));
          _shown += wind;
        }
      }
      for (var i = 0; i < _angles.length; i++) {
        var step = (spin + wind * _windTurns) * widget.speeds[i] * 2 * math.pi;
        if (wind != 0) step = step.clamp(-_maxWindStep, _maxWindStep);
        _angles[i] = (_angles[i] + step) % (2 * math.pi);
      }
    });
    _run();
  }

  @override
  void didUpdateWidget(ReelSpin old) {
    super.didUpdateWidget(old);
    _winding |=
        widget.ctx.scrubbing ||
        (widget.ctx.positionMs - old.ctx.positionMs).abs() > _jumpMs;
    if (!_winding) _shown = _target;
    _run();
  }

  @override
  void dispose() {
    _ticker.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) =>
      widget.builder(context, _angles, _shown);
}

// ---------------------------------------------------------------------------
// tapeProgress
// ---------------------------------------------------------------------------

/// Maps position/duration to a 0..1 tape-progress fraction.
/// Returns 0 when duration is zero to avoid divide-by-zero.
double tapeProgress(int positionMs, int durationMs) {
  if (durationMs <= 0) return 0;
  return (positionMs / durationMs).clamp(0.0, 1.0);
}

// ---------------------------------------------------------------------------
// formatCassetteLabel
// ---------------------------------------------------------------------------

/// The text written on a tape: "Artist - Title", or whichever half is known.
String formatCassetteLabel({String? artist, String? title}) {
  final cleanArtist = artist?.trim() ?? '';
  final cleanTitle = title?.trim() ?? '';
  if (cleanArtist.isEmpty) {
    return cleanTitle.isEmpty ? 'NO TAPE LOADED' : cleanTitle;
  }
  if (cleanTitle.isEmpty) return cleanArtist;
  return '$cleanArtist - $cleanTitle';
}

// ---------------------------------------------------------------------------
// CassetteVariantContext
// ---------------------------------------------------------------------------

/// Everything a variant widget needs, with NO global imports.
/// Assemble in [CassetteHero] from the live [PlaybackController].
class CassetteVariantContext {
  const CassetteVariantContext({
    required this.config,
    required this.isPlaying,
    required this.positionMs,
    required this.durationMs,
    this.title,
    this.artist,
    this.scrubbing = false,
  });

  final CassetteScreenConfig config;

  /// Track metadata — null when nothing is loaded.
  final String? title;
  final String? artist;

  final bool isPlaying;
  final int positionMs;
  final int durationMs;

  /// A swipe-seek is in progress and [positionMs] is where it points.
  final bool scrubbing;
}
