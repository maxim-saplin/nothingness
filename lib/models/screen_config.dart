import 'package:material_ui/material_ui.dart';

import 'spectrum_settings.dart';

enum ScreenType { spectrum, polo, dot, void_, cassette }

double _d(Object? v, double fallback) => (v as num?)?.toDouble() ?? fallback;

SpectrumColorScheme _scheme(Object? v) => SpectrumColorScheme.values.firstWhere(
      (c) => c.name == (v as String?),
      orElse: () => SpectrumColorScheme.cyan,
    );

sealed class ScreenConfig {
  final ScreenType type;
  final String name;

  const ScreenConfig({required this.type, required this.name});

  /// Whether this hero participates in the chrome-owned transport row;
  /// bespoke heroes (Polo) opt out and paint their own controls.
  bool get hostsChromeTransport => true;

  /// Whether this hero renders the spectrum visualizer; Dot/Void opt out.
  bool get usesVisualizer => true;

  Map<String, dynamic> toJson();

  static ScreenConfig fromJson(Map<String, dynamic> json) {
    final type = ScreenType.values.firstWhere(
      (e) => e.name == json['type'] as String?,
      orElse: () => ScreenType.spectrum,
    );
    return switch (type) {
      ScreenType.spectrum => SpectrumScreenConfig.fromJson(json),
      ScreenType.polo => PoloScreenConfig.fromJson(json),
      ScreenType.dot => DotScreenConfig.fromJson(json),
      ScreenType.void_ => VoidScreenConfig.fromJson(json),
      ScreenType.cassette => CassetteScreenConfig.fromJson(json),
    };
  }
}

class VoidScreenConfig extends ScreenConfig {
  /// Title + parent-folder typography multiplier. Range 0.5..1.5.
  final double textScale;

  const VoidScreenConfig({this.textScale = 1.0})
      : super(type: ScreenType.void_, name: 'Void');

  @override
  bool get usesVisualizer => false; // Typographic hero, no visualizer

  @override
  Map<String, dynamic> toJson() =>
      {'type': type.name, 'name': name, 'textScale': textScale};

  factory VoidScreenConfig.fromJson(Map<String, dynamic> json) =>
      VoidScreenConfig(textScale: _d(json['textScale'], 1.0));

  VoidScreenConfig copyWith({double? textScale}) =>
      VoidScreenConfig(textScale: textScale ?? this.textScale);
}

class SpectrumScreenConfig extends ScreenConfig {
  final bool showMediaControls;
  final double textScale;
  final double spectrumWidthFactor;
  final double spectrumHeightFactor;
  final double mediaControlScale;
  final double mediaSliderWidthFactor;
  final SpectrumColorScheme mediaControlColorScheme;
  final SpectrumColorScheme textColorScheme;

  const SpectrumScreenConfig({
    this.showMediaControls = true,
    this.textScale = 1.0, // Aligned with Void's default.
    this.spectrumWidthFactor = 1.0,
    this.spectrumHeightFactor = 0.5,
    this.mediaControlScale = 0.6,
    this.mediaSliderWidthFactor = 1.0,
    this.mediaControlColorScheme = SpectrumColorScheme.cyan,
    this.textColorScheme = SpectrumColorScheme.cyan,
  }) : super(type: ScreenType.spectrum, name: 'Spectrum');

  @override
  Map<String, dynamic> toJson() => {
        'type': type.name,
        'name': name,
        'showMediaControls': showMediaControls,
        'textScale': textScale,
        'spectrumWidthFactor': spectrumWidthFactor,
        'spectrumHeightFactor': spectrumHeightFactor,
        'mediaControlScale': mediaControlScale,
        'mediaSliderWidthFactor': mediaSliderWidthFactor,
        'mediaControlColorScheme': mediaControlColorScheme.name,
        'textColorScheme': textColorScheme.name,
      };

  // fromJson defaults MUST match the const constructor defaults.
  factory SpectrumScreenConfig.fromJson(Map<String, dynamic> json) =>
      SpectrumScreenConfig(
        showMediaControls: json['showMediaControls'] as bool? ?? true,
        textScale: _d(json['textScale'], 1.0), // Aligned with Void.
        spectrumWidthFactor: _d(json['spectrumWidthFactor'], 1.0),
        spectrumHeightFactor: _d(json['spectrumHeightFactor'], 0.5),
        mediaControlScale: _d(json['mediaControlScale'], 0.6),
        mediaSliderWidthFactor: _d(json['mediaSliderWidthFactor'], 1.0),
        mediaControlColorScheme: _scheme(json['mediaControlColorScheme']),
        textColorScheme: _scheme(json['textColorScheme']),
      );

  SpectrumScreenConfig copyWith({
    bool? showMediaControls,
    double? textScale,
    double? spectrumWidthFactor,
    double? spectrumHeightFactor,
    double? mediaControlScale,
    double? mediaSliderWidthFactor,
    SpectrumColorScheme? mediaControlColorScheme,
    SpectrumColorScheme? textColorScheme,
  }) =>
      SpectrumScreenConfig(
        showMediaControls: showMediaControls ?? this.showMediaControls,
        textScale: textScale ?? this.textScale,
        spectrumWidthFactor: spectrumWidthFactor ?? this.spectrumWidthFactor,
        spectrumHeightFactor: spectrumHeightFactor ?? this.spectrumHeightFactor,
        mediaControlScale: mediaControlScale ?? this.mediaControlScale,
        mediaSliderWidthFactor:
            mediaSliderWidthFactor ?? this.mediaSliderWidthFactor,
        mediaControlColorScheme:
            mediaControlColorScheme ?? this.mediaControlColorScheme,
        textColorScheme: textColorScheme ?? this.textColorScheme,
      );
}

class DotScreenConfig extends ScreenConfig {
  final double minDotSize;
  final double maxDotSize;
  final double dotOpacity;
  final double textOpacity;
  final double sensitivity;

  /// Overlay track title + parent folder above the pulsing dot; default off.
  final bool showSongInfo;

  /// Song-info typography multiplier, used only when [showSongInfo]. Range 0.5..1.5.
  final double textScale;

  const DotScreenConfig({
    this.minDotSize = 20.0,
    this.maxDotSize = 120.0,
    this.dotOpacity = 1.0,
    this.textOpacity = 1.0,
    this.sensitivity = 1.5,
    this.showSongInfo = false,
    this.textScale = 1.0,
  }) : super(type: ScreenType.dot, name: 'Dot');

  @override
  bool get usesVisualizer => false; // Pulsing circle, no visualizer

  @override
  Map<String, dynamic> toJson() => {
        'type': type.name,
        'name': name,
        'minDotSize': minDotSize,
        'maxDotSize': maxDotSize,
        'dotOpacity': dotOpacity,
        'textOpacity': textOpacity,
        'sensitivity': sensitivity,
        'showSongInfo': showSongInfo,
        'textScale': textScale,
      };

  factory DotScreenConfig.fromJson(Map<String, dynamic> json) =>
      DotScreenConfig(
        minDotSize: _d(json['minDotSize'], 20.0),
        maxDotSize: _d(json['maxDotSize'], 120.0),
        dotOpacity: _d(json['dotOpacity'], 1.0),
        textOpacity: _d(json['textOpacity'], 1.0),
        sensitivity: _d(json['sensitivity'], 1.5),
        showSongInfo: json['showSongInfo'] as bool? ?? false,
        textScale: _d(json['textScale'], 1.0),
      );

  DotScreenConfig copyWith({
    double? minDotSize,
    double? maxDotSize,
    double? dotOpacity,
    double? textOpacity,
    double? sensitivity,
    bool? showSongInfo,
    double? textScale,
  }) =>
      DotScreenConfig(
        minDotSize: minDotSize ?? this.minDotSize,
        maxDotSize: maxDotSize ?? this.maxDotSize,
        dotOpacity: dotOpacity ?? this.dotOpacity,
        textOpacity: textOpacity ?? this.textOpacity,
        sensitivity: sensitivity ?? this.sensitivity,
        showSongInfo: showSongInfo ?? this.showSongInfo,
        textScale: textScale ?? this.textScale,
      );
}

class PoloScreenConfig extends ScreenConfig {
  final String backgroundImagePath;
  final String fontFamily;
  final Rect lcdRect;
  final Rect playPauseRect;
  final Rect prevRect;
  final Rect nextRect;
  final Color textColor;

  /// LCD readout typography multiplier. Range 0.5..1.5.
  final double textScale;

  // Control rects are initial guesses, adjusted in debug mode.
  const PoloScreenConfig({
    this.backgroundImagePath = 'assets/images/polo.webp',
    this.fontFamily = 'Press Start 2P',
    this.textScale = 1.0,
    this.lcdRect = const Rect.fromLTWH(0.251, 0.319, 0.472, 0.233),
    this.playPauseRect = const Rect.fromLTWH(0.047, 0.819, 0.128, 0.167),
    this.prevRect = const Rect.fromLTWH(0.494, 0.785, 0.14, 0.117),
    this.nextRect = const Rect.fromLTWH(0.634, 0.785, 0.14, 0.117),
    this.textColor = const Color(0xFF000000),
  }) : super(type: ScreenType.polo, name: 'Polo');

  // Polo paints its own LCD controls; opts out of chrome transport.
  @override
  bool get hostsChromeTransport => false;

  @override
  Map<String, dynamic> toJson() => {
        'type': type.name,
        'name': name,
        'backgroundImagePath': backgroundImagePath,
        'fontFamily': fontFamily,
        'textScale': textScale,
        // lcdRect is code-driven, not persisted (constructor default is the
        // source of truth so hot-reload tuning works).
        'textColor': textColor.toARGB32(),
      };

  factory PoloScreenConfig.fromJson(Map<String, dynamic> json) =>
      PoloScreenConfig(
        backgroundImagePath:
            json['backgroundImagePath'] as String? ?? 'assets/images/polo.webp',
        fontFamily: json['fontFamily'] as String? ?? 'Press Start 2P',
        textScale: _d(json['textScale'], 1.0),
        textColor: json['textColor'] != null
            ? Color(json['textColor'] as int)
            : const Color(0xFF000000),
      );

  PoloScreenConfig copyWith({
    Rect? lcdRect,
    Rect? playPauseRect,
    Rect? prevRect,
    Rect? nextRect,
    Color? textColor,
    double? textScale,
  }) =>
      PoloScreenConfig(
        backgroundImagePath: backgroundImagePath,
        fontFamily: fontFamily,
        textScale: textScale ?? this.textScale,
        lcdRect: lcdRect ?? this.lcdRect,
        playPauseRect: playPauseRect ?? this.playPauseRect,
        prevRect: prevRect ?? this.prevRect,
        nextRect: nextRect ?? this.nextRect,
        textColor: textColor ?? this.textColor,
      );
}

// ---------------------------------------------------------------------------
// Cassette screen
// ---------------------------------------------------------------------------

/// Names are persisted, so removed variants leave gaps.
enum CassetteVariant { v1, v7, v8, v9, v10, v11, v12, v13, v14, v15, v16, v17, v18 }

/// Display name of each variant in the settings sheet.
const cassetteVariantLabels = <CassetteVariant, String>{
  CassetteVariant.v1: 'Tape · Mono',
  CassetteVariant.v7: 'Tape · TDK',
  CassetteVariant.v8: 'Tape · Sony Metal Master',
  CassetteVariant.v9: 'Tape · TDK D',
  CassetteVariant.v10: 'Tape · TDK MA-R',
  CassetteVariant.v11: 'Tape · Sony CHF',
  CassetteVariant.v12: 'Tape · BASF LH',
  CassetteVariant.v13: 'Tape · BASF Chrome',
  CassetteVariant.v14: 'Tape · Svema',
  CassetteVariant.v15: 'Tape · Philips CD One',
  CassetteVariant.v16: 'Tape · TDK MA-R Bare',
  CassetteVariant.v17: 'Tape · Maxell SX II',
  CassetteVariant.v18: 'Tape · AIWA',
};

/// The player that can be drawn behind the cassette.
enum CassettePlayer { wm504, coolgeek, cp13, tomashi }

const cassettePlayerLabels = <CassettePlayer, String>{
  CassettePlayer.wm504: 'Sony WM-504',
  CassettePlayer.coolgeek: 'Coolgeek',
  CassettePlayer.cp13: 'CP13',
  CassettePlayer.tomashi: 'Tomashi',
};

class CassetteScreenConfig extends ScreenConfig {
  final CassetteVariant variant;
  final bool showPlayer;
  final CassettePlayer player;

  /// How far the tape fades to show the player through it. Range 0..[maxTransparency].
  final double transparency;
  static const maxTransparency = 0.8;

  double get tapeOpacity => showPlayer ? 1 - transparency : 1;

  /// Typography multiplier for track info. Range 0.5..1.5.
  final double textScale;

  const CassetteScreenConfig({
    this.variant = CassetteVariant.v7,
    this.showPlayer = false,
    this.player = CassettePlayer.wm504,
    this.transparency = 0.0,
    this.textScale = 1.0,
  }) : super(type: ScreenType.cassette, name: 'Cassette');

  @override
  bool get usesVisualizer => false;

  @override
  Map<String, dynamic> toJson() => {
        'type': type.name,
        'name': name,
        'variant': variant.name,
        'showPlayer': showPlayer,
        'player': player.name,
        'transparency': transparency,
        'textScale': textScale,
      };

  // fromJson defaults MUST match the const constructor defaults.
  factory CassetteScreenConfig.fromJson(Map<String, dynamic> json) =>
      CassetteScreenConfig(
        variant: CassetteVariant.values.firstWhere(
          (v) => v.name == (json['variant'] as String?),
          orElse: () => CassetteVariant.v7,
        ),
        showPlayer: json['showPlayer'] as bool? ?? false,
        player: CassettePlayer.values.firstWhere(
          (v) => v.name == (json['player'] as String?),
          orElse: () => CassettePlayer.wm504,
        ),
        transparency: _d(json['transparency'], 0.0),
        textScale: _d(json['textScale'], 1.0),
      );

  CassetteScreenConfig copyWith({
    CassetteVariant? variant,
    bool? showPlayer,
    CassettePlayer? player,
    double? transparency,
    double? textScale,
  }) =>
      CassetteScreenConfig(
        variant: variant ?? this.variant,
        showPlayer: showPlayer ?? this.showPlayer,
        player: player ?? this.player,
        transparency: transparency ?? this.transparency,
        textScale: textScale ?? this.textScale,
      );
}
