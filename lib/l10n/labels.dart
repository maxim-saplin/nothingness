import '../models/browser_presentation.dart';
import '../models/screen_config.dart';
import '../models/spectrum_settings.dart';
import '../models/theme_variant.dart';
import '../models/transport_position.dart';
import 'app_localizations.dart';

/// Display names of the values the settings sheet cycles through.
extension EnumLabels on AppLocalizations {
  String screenName(ScreenType type) => switch (type) {
        ScreenType.spectrum => screenSpectrum,
        ScreenType.polo => screenPolo,
        ScreenType.dot => screenDot,
        ScreenType.void_ => screenVoid,
        ScreenType.cassette => screenCassette,
      };

  String themeName(ThemeVariant variant) => switch (variant) {
        ThemeVariant.dark => themeDark,
        ThemeVariant.light => themeLight,
        ThemeVariant.system => themeSystem,
      };

  String transportName(TransportPosition position) => switch (position) {
        TransportPosition.bottom => transportBottom,
        TransportPosition.off => off,
      };

  String browserName(BrowserPresentation presentation) =>
      switch (presentation) {
        BrowserPresentation.fixed => browserFixed,
        BrowserPresentation.swipeUp => browserSwipeUp,
      };

  String barStyleName(BarStyle style) => switch (style) {
        BarStyle.segmented => styleSegmented,
        BarStyle.solid => styleSolid,
        BarStyle.glow => styleGlow,
      };

  String decayName(DecaySpeed speed) => switch (speed) {
        DecaySpeed.slow => speedSlow,
        DecaySpeed.medium => speedMedium,
        DecaySpeed.fast => speedFast,
      };

  String colorName(SpectrumColorScheme scheme) => switch (scheme) {
        SpectrumColorScheme.classic => colorClassic,
        SpectrumColorScheme.cyan => colorCyan,
        SpectrumColorScheme.purple => colorPurple,
        SpectrumColorScheme.monochrome => colorMono,
      };
}
