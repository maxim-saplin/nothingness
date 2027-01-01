import 'package:flutter/services.dart';

import '../services/settings_service.dart';

// Vibration for touches in the app's own UI. Lock-screen and car controls go
// through the audio handler and stay silent.

void playPauseHaptic() {
  if (SettingsService().playPauseHapticsNotifier.value) {
    HapticFeedback.mediumImpact();
  }
}

void skipHaptic() {
  if (SettingsService().skipHapticsNotifier.value) {
    HapticFeedback.mediumImpact();
  }
}

/// A tick at every 5% crossed while seeking, and a click on release.
class SeekHaptics {
  int? _step;

  void update(double fraction) {
    final step = (fraction * 20).floor();
    if (_step != null && step != _step && _enabled) {
      HapticFeedback.selectionClick();
    }
    _step = step;
  }

  void commit() {
    if (_enabled) HapticFeedback.lightImpact();
    _step = null;
  }

  bool get _enabled => SettingsService().seekHapticsNotifier.value;
}
