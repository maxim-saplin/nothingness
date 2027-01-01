import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:nothingness/controllers/library_controller.dart';
import 'package:nothingness/services/library_browser.dart';
import 'package:nothingness/services/library_service.dart';
import 'package:nothingness/services/media_store_freshness.dart';

class FakeMediaStoreFreshness implements MediaStoreFreshness {
  FakeMediaStoreFreshness({required bool dirty})
    : _dirty = ValueNotifier(dirty);

  final ValueNotifier<bool> _dirty;

  @override
  ValueListenable<bool> get isDirty => _dirty;

  int consumeCalls = 0;

  void markDirty() => _dirty.value = true;

  @override
  Future<bool> consumeIfChanged() async {
    consumeCalls += 1;
    if (_dirty.value) {
      _dirty.value = false;
      return true;
    }
    return false;
  }
}

// Note: LibraryService is a singleton with internal Hive usage; tests in this
// file avoid exercising those methods. We still need an instance to satisfy the
// controller constructor.
LibraryService _libraryServiceForTest() => LibraryService();

class FakeLibraryBrowser extends LibraryBrowser {
  FakeLibraryBrowser() : super(supportedExtensions: const {'mp3'});
}

void main() {
  group('navigation/reshuffle stays fresh (new songs appear)', () {
    test('loadFolder reloads the cached library when MediaStore changed', () async {
      var loads = 0;
      final library = <List<LibrarySong>>[
        const [LibrarySong(path: '/music/a.mp3', title: 'A', artist: 'AArt')],
        const [
          LibrarySong(path: '/music/a.mp3', title: 'A', artist: 'AArt'),
          LibrarySong(path: '/music/b.mp3', title: 'B', artist: 'BArt'), // newly added
        ],
      ];
      final freshness = FakeMediaStoreFreshness(dirty: false);
      final controller = LibraryController(
        libraryBrowser: FakeLibraryBrowser(),
        libraryService: _libraryServiceForTest(),
        mediaStoreFreshness: freshness,
        isAndroidOverride: true,
        androidSongLoader: () async => library[(loads++).clamp(0, library.length - 1)],
      );
      controller.hasPermission = true;

      // First navigation: cold load → sees only A.
      await controller.loadFolder('/music');
      expect(controller.androidSongs.map((s) => s.path), contains('/music/a.mp3'));
      expect(controller.androidSongs.map((s) => s.path), isNot(contains('/music/b.mp3')));

      // A new song is added to MediaStore.
      freshness.markDirty();

      // Re-navigating must reload the cache (not gated on empty) so B appears.
      await controller.loadFolder('/music');
      expect(controller.androidSongs.map((s) => s.path), contains('/music/b.mp3'),
          reason: 'a library update must surface in navigation/reshuffle');
      expect(loads, 2, reason: 'cache reloaded on the freshness change');
    });
  });

  test('Android recursive queue includes direct and nested tracks only', () async {
    final controller = LibraryController(
      libraryBrowser: FakeLibraryBrowser(),
      libraryService: _libraryServiceForTest(),
      mediaStoreFreshness: FakeMediaStoreFreshness(dirty: false),
      isAndroidOverride: true,
      androidSongLoader: () async => const [
        LibrarySong(path: '/music/direct.mp3', title: 'Direct'),
        LibrarySong(path: '/music/sub/nested.mp3', title: 'Nested'),
        LibrarySong(path: '/music-other/wrong.mp3', title: 'Wrong'),
        LibrarySong(path: '/music/sub/note.txt', title: 'Not audio'),
      ],
    );
    controller.hasPermission = true;
    addTearDown(controller.dispose);

    await controller.loadFolder('/music');
    expect(controller.tracks, hasLength(1));
    final result = await controller.androidTracksInTree('/music');
    expect(result.map((track) => track.path).toSet(), {
      '/music/direct.mp3',
      '/music/sub/nested.mp3',
    });
    expect(controller.currentPath, '/music');
  });
}
