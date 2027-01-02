import 'package:flutter_test/flutter_test.dart';
import 'package:nothingness/services/spectrum_source.dart';

import 'mock_audio_transport.dart';

void main() {
  test('bars are silent unless playing', () {
    final source = SpectrumSource(MockAudioTransport());
    var ticks = 0;
    source.addListener(() => ticks++);

    source.playing = true;
    source.playing = false;

    expect(source.data, everyElement(0.0));
    expect(ticks, 1, reason: 'painters repaint once when playback stops');
  });
}
