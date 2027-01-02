
import 'package:material_ui/material_ui.dart';

import '../services/settings_service.dart';

enum BarCount {
  bars8(8),
  bars12(12),
  bars24(24);

  final int count;
  const BarCount(this.count);
}

enum SpectrumColorScheme {
  classic([Color(0xFF00FF88), Color(0xFFFFEB3B), Color(0xFFFF5252)]),
  cyan([Color(0xFF00BCD4), Color(0xFF4DD0E1), Color(0xFF00ACC1)]),
  purple([Color(0xFFE040FB), Color(0xFF7C4DFF), Color(0xFFAA00FF)]),
  monochrome([Color(0xFF4CAF50), Color(0xFF4CAF50), Color(0xFF4CAF50)]);

  final List<Color> colors;
  const SpectrumColorScheme(this.colors);
}

enum BarStyle { segmented, solid, glow }

enum DecaySpeed {
  slow(0.05),
  medium(0.12),
  fast(0.25);

  final double value;
  const DecaySpeed(this.value);
}

class SpectrumSettings {
  final BarCount barCount;
  final SpectrumColorScheme colorScheme;
  final BarStyle barStyle;
  final DecaySpeed decaySpeed;

  const SpectrumSettings({
    this.barCount = SettingsService.defaultBarCount,
    this.colorScheme = SettingsService.defaultColorScheme,
    this.barStyle = SettingsService.defaultBarStyle,
    this.decaySpeed = SettingsService.defaultDecaySpeed,
  });

  SpectrumSettings copyWith({
    BarCount? barCount,
    SpectrumColorScheme? colorScheme,
    BarStyle? barStyle,
    DecaySpeed? decaySpeed,
  }) =>
      SpectrumSettings(
        barCount: barCount ?? this.barCount,
        colorScheme: colorScheme ?? this.colorScheme,
        barStyle: barStyle ?? this.barStyle,
        decaySpeed: decaySpeed ?? this.decaySpeed,
      );

  Map<String, dynamic> toJson() => {
    'barCount': barCount.count,
    'colorScheme': colorScheme.name,
    'barStyle': barStyle.name,
    'decaySpeed': decaySpeed.value,
  };

  factory SpectrumSettings.fromJson(Map<String, dynamic> json) {
    return SpectrumSettings(
      barCount: BarCount.values.firstWhere(
        (b) => b.count == json['barCount'],
        orElse: () => SettingsService.defaultBarCount,
      ),
      colorScheme: SpectrumColorScheme.values.firstWhere(
        (c) => c.name == json['colorScheme'],
        orElse: () => SettingsService.defaultColorScheme,
      ),
      barStyle: BarStyle.values.firstWhere(
        (s) => s.name == json['barStyle'],
        orElse: () => SettingsService.defaultBarStyle,
      ),
      decaySpeed: DecaySpeed.values.firstWhere(
        (d) => d.value == json['decaySpeed'],
        orElse: () => SettingsService.defaultDecaySpeed,
      ),
    );
  }

}
