// The OWN-mode permission gate asks for library access only: a denied mic must
// NOT block it, and Android 10-12 must be able to grant it through storage.
import 'package:flutter_test/flutter_test.dart';
import 'package:nothingness/controllers/library_controller.dart';
import 'package:permission_handler/permission_handler.dart';

void main() {
  group('LibraryController OWN-mode permission gate', () {
    test('requests audio and storage, never the microphone', () {
      expect(LibraryController.ownModePermissionList, [
        Permission.audio,
        Permission.storage,
      ]);
    });

    // permission_handler reports audio as denied below Android 13.
    test('hasPermission is true when only storage is granted', () {
      final hasPermission = LibraryController.computeOwnModeHasPermission({
        Permission.audio: PermissionStatus.denied,
        Permission.storage: PermissionStatus.granted,
      });
      expect(hasPermission, isTrue);
    });

    test('hasPermission is true when audio is granted regardless of mic', () {
      final hasPermission = LibraryController.computeOwnModeHasPermission({
        Permission.audio: PermissionStatus.granted,
        Permission.microphone: PermissionStatus.denied,
      });
      expect(hasPermission, isTrue);
    });

    test('hasPermission is true when audio granted and mic permanently denied',
        () {
      final hasPermission = LibraryController.computeOwnModeHasPermission({
        Permission.audio: PermissionStatus.granted,
        Permission.microphone: PermissionStatus.permanentlyDenied,
      });
      expect(hasPermission, isTrue);
    });

    test('hasPermission is false when audio is denied', () {
      final hasPermission = LibraryController.computeOwnModeHasPermission({
        Permission.audio: PermissionStatus.denied,
      });
      expect(hasPermission, isFalse);
    });

    test('hasPermission is false when audio is permanently denied', () {
      final hasPermission = LibraryController.computeOwnModeHasPermission({
        Permission.audio: PermissionStatus.permanentlyDenied,
      });
      expect(hasPermission, isFalse);
    });

    test('hasPermission is false when audio status is missing from map', () {
      final hasPermission =
          LibraryController.computeOwnModeHasPermission(<Permission,
              PermissionStatus>{});
      expect(hasPermission, isFalse);
    });
  });
}
