import 'dart:ui';

/// UI language: follow the system, or one of the shipped translations, each
/// listed under its own name.
enum AppLanguage {
  system(''),
  en('English'),
  ru('Русский'),
  be('Беларуская'),
  fr('Français'),
  de('Deutsch'),
  zh('简体中文');

  const AppLanguage(this.nativeName);
  final String nativeName;

  String get storageKey => name;

  /// Null follows the system.
  Locale? get locale => this == system ? null : Locale(name);

  static AppLanguage fromStorageKey(String? key) => AppLanguage.values
      .firstWhere((l) => l.name == key, orElse: () => AppLanguage.system);
}
