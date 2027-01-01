import 'dart:async';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

import '../models/spectrum_settings.dart';

class PlatformChannels {
  static const _mediaChannel = MethodChannel('com.saplin.nothingness/media');
  static const _mediaStoreChannel = MethodChannel(
    'com.saplin.nothingness/mediastore',
  );
  static const _mediaStoreEvents = EventChannel(
    'com.saplin.nothingness/mediastore/events',
  );

  // Not final: tests flip it to exercise the Android channel paths on the host.
  static bool isAndroid = Platform.isAndroid;

  static final PlatformChannels _instance = PlatformChannels._internal();
  factory PlatformChannels() => _instance;
  PlatformChannels._internal();

  /// Android-only `invokeMethod` wrapper: no-ops off Android and swallows
  /// errors after logging [errorLabel], returning [fallback].
  Future<T> _invoke<T>(
    MethodChannel channel,
    String method,
    String errorLabel,
    T fallback, {
    Object? arguments,
  }) async {
    if (!isAndroid) return fallback;
    try {
      final result = await channel.invokeMethod<T>(method, arguments);
      return result ?? fallback;
    } catch (e) {
      debugPrint('$errorLabel: $e');
      return fallback;
    }
  }

  Future<bool> isNotificationAccessGranted() => _invoke(
    _mediaChannel,
    'isNotificationAccessGranted',
    'Error checking notification access',
    false,
  );

  Future<bool> hasAudioPermission() => _invoke(
    _mediaChannel,
    'hasAudioPermission',
    'Error checking audio permission',
    false,
  );

  Future<void> openNotificationSettings() => _invoke<void>(
    _mediaChannel,
    'openNotificationSettings',
    'Error opening notification settings',
    null,
  );

  /// True if this app may install APKs. Otherwise opens the system "Install
  /// unknown apps" screen for the app and returns false.
  Future<bool> ensureInstallPermission() => _invoke(
    _mediaChannel,
    'ensureInstallPermission',
    'Error checking install permission',
    false,
  );

  /// Commits the APK at [path] to a PackageInstaller session. Returns true once
  /// committed; the user still confirms the install in the system dialog.
  Future<bool> installApk(String path) => _invoke(
    _mediaChannel,
    'installApk',
    'Error committing APK install',
    false,
    arguments: <String, Object?>{'path': path},
  );

  Future<void> abandonInstallSessions() => _invoke<void>(
    _mediaChannel,
    'abandonInstallSessions',
    'Error abandoning install sessions',
    null,
  );

  Future<void> refreshSessions() => _invoke<void>(
    _mediaChannel,
    'refreshSessions',
    'Error refreshing sessions',
    null,
  );

  Future<void> updateSpectrumSettings(SpectrumSettings settings) =>
      _invoke<void>(
        _mediaChannel,
        'updateSpectrumSettings',
        'Error updating spectrum settings',
        null,
        arguments: settings.toJson(),
      );

  /// Android 11+ MediaStore version string. Returns null if unavailable.
  Future<String?> getMediaStoreVersion() async {
    if (!isAndroid) return null;
    try {
      return await _mediaStoreChannel.invokeMethod<String>(
        'getMediaStoreVersion',
      );
    } catch (e) {
      debugPrint('Error getting MediaStore version: $e');
      return null;
    }
  }

  /// Stream that emits when MediaStore reports changes (ContentObserver).
  Stream<void> mediaStoreChanges() {
    if (!isAndroid) return const Stream<void>.empty();
    return _mediaStoreEvents
        .receiveBroadcastStream()
        .map((_) => null)
        .handleError((error) {
          debugPrint('MediaStore stream error: $error');
        });
  }
}
