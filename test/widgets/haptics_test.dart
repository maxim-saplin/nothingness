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
        .setMockMethodCallHandler(
          const MethodChannel('com.saplin.nothingness/media'),
          (call) async {
            if (call.method == 'haptic') buzzes.add(call.arguments as String);
            return null;
          },
        );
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
    expect(buzzes, ['press']);
  });

  test('previous/next buzzes once', () {
    settings.skipHapticsNotifier.value = true;
    skipHaptic();
    expect(buzzes, ['press']);
  });

  test('seek ratchets per 2.5% crossed, then presses on release', () {
    settings.seekHapticsNotifier.value = true;
    SeekHaptics()
      ..update(0.12) // where the drag starts: no tick
      ..update(0.121) // same tooth
      ..update(0.13)
      ..update(0.34)
      ..update(0.31)
      ..commit();
    expect(buzzes, ['tooth', 'tooth', 'tooth', 'press']);
  });
}
