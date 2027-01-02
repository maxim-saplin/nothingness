import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

import '../services/settings_service.dart';

// Vibration for touches in the app's own UI. Lock-screen and car controls go
// through the audio handler and stay silent.

const _channel = MethodChannel('com.saplin.nothingness/media');

// Flutter's HapticFeedback only has stock taps, so MainActivity has the patterns.
void _vibrate(String effect) {
  if (defaultTargetPlatform == TargetPlatform.android) {
    _channel.invokeMethod<void>('haptic', effect);
  }
}

void playPauseHaptic() {
  if (SettingsService().playPauseHapticsNotifier.value) _vibrate('press');
}

void skipHaptic() {
  if (SettingsService().skipHapticsNotifier.value) _vibrate('press');
}

/// A ratchet tooth at every 2.5% crossed while seeking, and a press on release.
class SeekHaptics {
  int? _step;

  void update(double fraction) {
    final step = (fraction * 40).floor();
    if (_step != null && step != _step && _enabled) {
      _vibrate('tooth');
    }
    _step = step;
  }

  void commit() {
    if (_enabled) _vibrate('press');
    _step = null;
  }

  bool get _enabled => SettingsService().seekHapticsNotifier.value;
}
