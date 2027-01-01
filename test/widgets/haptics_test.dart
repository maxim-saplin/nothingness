import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:nothingness/services/settings_service.dart';
import 'package:nothingness/widgets/haptics.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  final buzzes = <String>[];
  final settings = SettingsService();

  setUp(() {
    buzzes.clear();
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(SystemChannels.platform, (call) async {
          if (call.method == 'HapticFeedback.vibrate') {
            buzzes.add((call.arguments as String).split('.').last);
          }
          return null;
        });
  });

  tearDown(() {
    settings.playPauseHapticsNotifier.value = false;
    settings.seekHapticsNotifier.value = false;
    settings.skipHapticsNotifier.value = false;
  });

  test('silent until switched on', () {
    playPauseHaptic();
    skipHaptic();
    SeekHaptics()
      ..update(0)
      ..update(0.5)
      ..commit();
    expect(buzzes, isEmpty);
  });

  test('play/pause buzzes once', () {
    settings.playPauseHapticsNotifier.value = true;
    playPauseHaptic();
    expect(buzzes, ['mediumImpact']);
  });

  test('previous/next buzzes once', () {
    settings.skipHapticsNotifier.value = true;
    skipHaptic();
    expect(buzzes, ['mediumImpact']);
  });

  test('seek ticks per 5% crossed, then clicks on release', () {
    settings.seekHapticsNotifier.value = true;
    SeekHaptics()
      ..update(0.12) // where the drag starts: no tick
      ..update(0.13)
      ..update(0.16)
      ..update(0.34)
      ..update(0.33)
      ..commit();
    expect(buzzes, ['selectionClick', 'selectionClick', 'lightImpact']);
  });
}
