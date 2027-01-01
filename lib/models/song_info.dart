import 'audio_track.dart';

class SongInfo {
  final AudioTrack track;
  final bool isPlaying;
  final int position;
  final int duration;

  const SongInfo({
    required this.track,
    required this.isPlaying,
    required this.position,
    required this.duration,
  });

  String get title => track.title;
  String get artist => track.artist;
}
