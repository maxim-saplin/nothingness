import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:provider/provider.dart';

import '../models/browser_presentation.dart';
import '../l10n/l10n.dart';
import '../l10n/labels.dart';
import '../models/app_language.dart';
import '../models/screen_config.dart';
import '../models/spectrum_settings.dart';
import '../models/theme_variant.dart';
import '../models/transport_position.dart';
import '../services/playback_controller.dart';
import '../screens/help_screen.dart';
import '../screens/webdav_sources_screen.dart';
import '../services/platform_channels.dart';
import '../services/settings_service.dart';
import '../services/update_service.dart';
import '../services/webdav_library_service.dart';
import '../theme/app_geometry.dart';
import '../theme/app_palette.dart';
import '../theme/app_typography.dart';
import 'mono_page.dart';
import 'press_feedback.dart';

/// Themed settings surface for the Void chrome.
///
/// The single settings UI for the app. App-wide groups come first
/// (LOOK / LIBRARY), then the screen-specific cluster
/// (SOUND / DISPLAY) so the two never interleave, with ABOUT as the footer.
/// Groups adapt to the active home-screen so per-visualisation knobs only appear when relevant. A pinned status strip
/// (queue size + shuffle toggle) sits between the header and the first group
/// when the queue is non-empty.
///
/// Rows are data-driven: each is a [_Cycle], [_Toggle] or [_Slider] spec that a
/// single builder renders. The active [AppPalette] / [AppTypography] /
/// [AppGeometry] are captured by the row builders so specs stay declarative.
class VoidSettingsSheet extends HookWidget {
  const VoidSettingsSheet({super.key});

  static Future<void> push(BuildContext context) => Navigator.of(context).push(
        MaterialPageRoute<void>(builder: (_) => const VoidSettingsSheet()),
      );

  /// Next value in [values] after [cur], wrapping around.
  static T _next<T>(List<T> values, T cur) =>
      values[(values.indexOf(cur) + 1) % values.length];

  @override
  Widget build(BuildContext context) {
    final settings = SettingsService();
    final update = UpdateService();

    // Mutating any watched notifier rebuilds the whole sheet, so cycle/slider
    // handlers never need an explicit setState.
    useListenable(Listenable.merge(<Listenable>[
      update.phase,
      update.percent,
      settings.themeIdNotifier,
      settings.themeVariantNotifier,
      settings.languageNotifier,
      settings.screenConfigNotifier,
      settings.immersiveNotifier,
      settings.playPauseHapticsNotifier,
      settings.seekHapticsNotifier,
      settings.skipHapticsNotifier,
      settings.transportPositionNotifier,
      settings.browserPresentationNotifier,
      settings.fullScreenNotifier,
      settings.uiScaleNotifier,
      settings.settingsNotifier,
      settings.useFilenameForMetadataNotifier,
      settings.smartFoldersPresentationNotifier,
      settings.debugLayoutNotifier,
      WebDavLibraryService.instance.sourcesNotifier,
    ]));

    final versionLabel = useState('...');
    final variantsOpen = useState(false);
    final languagesOpen = useState(false);
    final l10n = context.l10n;
    useEffect(() {
      var active = true;
      () async {
        try {
          final info = await PackageInfo.fromPlatform();
          if (active) versionLabel.value = '${info.version}+${info.buildNumber}';
        } catch (_) {
          // Non-fatal — keep the placeholder.
        }
      }();
      return () => active = false;
    }, const []);

    useEffect(() {
      if (PlatformChannels.isAndroid) update.check();
      return null;
    }, const []);

    final theme = Theme.of(context);
    final p = theme.extension<AppPalette>()!;
    final t = theme.extension<AppTypography>()!;
    final g = theme.extension<AppGeometry>()!;

    // -------------------------------------------------------------------------
    // Row handlers (side effects only — notifiers drive the rebuild).
    // -------------------------------------------------------------------------
    void cycleScreen() {
      const order = [
        ScreenType.spectrum,
        ScreenType.polo,
        ScreenType.dot,
        ScreenType.void_,
        ScreenType.cassette,
      ];
      settings.saveScreenConfig(
          switch (_next(order, settings.screenConfigNotifier.value.type)) {
        ScreenType.spectrum => const SpectrumScreenConfig(),
        ScreenType.polo => const PoloScreenConfig(),
        ScreenType.dot => const DotScreenConfig(),
        ScreenType.void_ => const VoidScreenConfig(),
        ScreenType.cassette => const CassetteScreenConfig(),
      });
    }

    void cycleSpectrum<T>(
        List<T> values, T cur, SpectrumScreenConfig Function(T) build) {
      if (settings.screenConfigNotifier.value is! SpectrumScreenConfig) return;
      settings.saveScreenConfig(build(_next(values, cur)));
    }

    String uiScaleLabel() {
      final v = settings.uiScaleNotifier.value;
      return v < 0 ? l10n.auto : '${v.toStringAsFixed(2)}x';
    }

    String languageName(AppLanguage language) => language == AppLanguage.system
        ? l10n.themeSystem
        : language.nativeName;

    double effectiveAutoUiScale() {
      final dpr = View.of(context).devicePixelRatio;
      if (dpr <= 0) return 1.0;
      final logicalWidth = MediaQuery.of(context).size.width;
      if (logicalWidth <= 0) return 1.0;
      return settings.calculateSmartScaleForWidth(logicalWidth,
          devicePixelRatio: dpr);
    }

    // -------------------------------------------------------------------------
    // Visual primitives.
    // -------------------------------------------------------------------------
    TextStyle rowStyle(Color color) =>
        TextStyle(color: color, fontFamily: t.monoFamily, fontSize: t.rowSize);

    final rowBorder = BoxDecoration(
      border: Border(
          bottom: BorderSide(color: p.divider, width: g.dividerThickness)),
    );

    /// Bordered mono chip; [filled] marks the active or actionable state.
    Widget chip(String label, VoidCallback onTap,
            {bool filled = false, Key? key}) =>
        PressFeedback(
          key: key,
          onTap: onTap,
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
            decoration: BoxDecoration(
              color: filled ? p.accent : Colors.transparent,
              borderRadius: BorderRadius.circular(6),
              border: Border.all(color: p.divider, width: 1),
            ),
            child: Text(label,
                style: TextStyle(
                  color: filled ? p.background : p.fgSecondary,
                  fontFamily: t.monoFamily,
                  fontSize: t.hintSize,
                  letterSpacing: 1.5,
                )),
          ),
        );

    /// Version-row action: `GET <version>` when a newer release exists, then
    /// download progress. `start` ignores taps unless an update is available.
    Widget? updateChip() {
      final label = switch (update.phase.value) {
        UpdatePhase.none => null,
        UpdatePhase.available => l10n.getUpdate(update.version),
        UpdatePhase.downloading => '${update.percent.value}%',
        UpdatePhase.installing => '...',
      };
      if (label == null) return null;
      return chip(label, update.start,
          filled: update.phase.value == UpdatePhase.available,
          key: const ValueKey('void-settings-update'));
    }

    /// Cycle/info/toggle row — label, value, tap-to-cycle. `enabled: false`
    /// renders a read-only info row (no press dip) but keeps the ValueKey so QA
    /// can find it.
    Widget row(Key key, String label, String value, VoidCallback onTap,
        {bool enabled = true, Widget? trailing}) {
      final container = Container(
        constraints: BoxConstraints(minHeight: g.rowHeight),
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
        decoration: rowBorder,
        child: Row(
          children: [
            Expanded(
                child: Text(label,
                    style: rowStyle(enabled ? p.fgPrimary : p.fgTertiary))),
            const SizedBox(width: 12),
            // Long translations wrap instead of squeezing out the label.
            ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 160),
              child: Text(value,
                  textAlign: TextAlign.right,
                  style: rowStyle(enabled ? p.fgSecondary : p.fgTertiary)),
            ),
            if (trailing != null) ...[
              const SizedBox(width: 8),
              trailing,
            ],
          ],
        ),
      );
      return enabled
          ? PressFeedback(key: key, onTap: onTap, child: container)
          : KeyedSubtree(key: key, child: container);
    }

    /// Slider row — label + value on top, Slider below, optional trailing chip.
    Widget sliderRow(_Slider s) => Container(
          key: ValueKey(s.id),
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
          decoration: rowBorder,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Row(children: [
                Expanded(child: Text(s.label, style: rowStyle(p.fgPrimary))),
                Text(s.valueText, style: rowStyle(p.fgSecondary)),
              ]),
              Row(children: [
                Expanded(
                  child: SliderTheme(
                    data: SliderThemeData(
                      activeTrackColor: p.fgPrimary,
                      inactiveTrackColor: p.divider,
                      thumbColor: p.fgPrimary,
                      overlayColor: p.fgPrimary.withValues(alpha: 0.12),
                      trackHeight: 2,
                    ),
                    child: Slider(
                      value: s.currentValue.clamp(s.min, s.max).toDouble(),
                      min: s.min,
                      max: s.max,
                      divisions: s.divisions,
                      onChanged: s.onChanged,
                    ),
                  ),
                ),
                if (s.trailing != null) ...[
                  const SizedBox(width: 8),
                  s.trailing!,
                ],
              ]),
            ],
          ),
        );

    Widget buildSpec(Object spec) => switch (spec) {
          _Group(:final text) => MonoGroup(text),
          _Cycle(:final id, :final label, :final value, :final onTap,
                  :final enabled, :final trailing) =>
            row(ValueKey(id), label, value, onTap,
                enabled: enabled, trailing: trailing),
          _Toggle(:final id, :final label, :final value, :final onTap) =>
            row(ValueKey(id), label, value ? l10n.on : l10n.off, onTap),
          _Slider s => sliderRow(s),
          _ => const SizedBox.shrink(),
        };

    // -------------------------------------------------------------------------
    // Spec builders.
    // -------------------------------------------------------------------------
    /// Shared `text size` slider (0.5–1.5, shown as a percent). [build] returns
    /// the updated config to persist.
    _Slider textSize(
            String keyId, double scale, ScreenConfig Function(double) build) =>
        _Slider(keyId, l10n.textSize, '${(scale * 100).round()}%', 0.5, 1.5, 10,
            scale, (v) => settings.saveScreenConfig(build(v)));

    /// A 0..1 slider rendered as a percentage. [min] defaults to 0.
    _Slider percent(String keyId, String label, double value,
            ValueChanged<double> onChanged,
            {double min = 0.0, int divisions = 20}) =>
        _Slider(keyId, label, '${(value * 100).round()}%', min, 1.0, divisions,
            value, onChanged);

    List<Object> displayRows(ScreenConfig cfg) => switch (cfg) {
          SpectrumScreenConfig() => [
              _Cycle('void-settings-spectrum-text-color', l10n.textColor,
                  l10n.colorName(cfg.textColorScheme),
                  () => cycleSpectrum(SpectrumColorScheme.values,
                      cfg.textColorScheme, (v) => cfg.copyWith(textColorScheme: v))),
              _Cycle('void-settings-spectrum-media-color', l10n.mediaControlsColor,
                  l10n.colorName(cfg.mediaControlColorScheme),
                  () => cycleSpectrum(
                      SpectrumColorScheme.values, cfg.mediaControlColorScheme,
                      (v) => cfg.copyWith(mediaControlColorScheme: v))),
              textSize('void-settings-spectrum-text-size', cfg.textScale,
                  (v) => cfg.copyWith(textScale: v)),
              percent('void-settings-spectrum-vis-width', l10n.visualizerWidth,
                  cfg.spectrumWidthFactor,
                  (v) => settings.saveScreenConfig(
                      cfg.copyWith(spectrumWidthFactor: v)),
                  min: 0.2, divisions: 16),
              percent('void-settings-spectrum-vis-height', l10n.visualizerHeight,
                  cfg.spectrumHeightFactor,
                  (v) => settings.saveScreenConfig(
                      cfg.copyWith(spectrumHeightFactor: v)),
                  min: 0.2, divisions: 16),
            ],
          DotScreenConfig() => [
              // opt-in title + parent-folder overlay (default off).
              _Toggle('void-settings-dot-show-song-info', l10n.showSongInfo,
                  cfg.showSongInfo,
                  () => settings.saveScreenConfig(
                      cfg.copyWith(showSongInfo: !cfg.showSongInfo))),
              _Slider('void-settings-dot-sensitivity', l10n.sensitivity,
                  '${cfg.sensitivity.toStringAsFixed(1)}x', 0.5, 5.0, 45,
                  cfg.sensitivity,
                  (v) => settings.saveScreenConfig(cfg.copyWith(sensitivity: v))),
              _Slider('void-settings-dot-max-size', l10n.maxSize,
                  '${cfg.maxDotSize.toStringAsFixed(0)} px', 50.0, 300.0, 50,
                  cfg.maxDotSize,
                  (v) => settings.saveScreenConfig(cfg.copyWith(maxDotSize: v))),
              percent('void-settings-dot-opacity', l10n.dotOpacity, cfg.dotOpacity,
                  (v) => settings.saveScreenConfig(cfg.copyWith(dotOpacity: v))),
              percent('void-settings-dot-text-opacity', l10n.textOpacity,
                  cfg.textOpacity,
                  (v) => settings.saveScreenConfig(cfg.copyWith(textOpacity: v))),
              // per-hero text size, shown always so users can tune before
              // enabling the overlay.
              textSize('void-settings-dot-text-size', cfg.textScale,
                  (v) => cfg.copyWith(textScale: v)),
            ],
          VoidScreenConfig() => [
              textSize('void-settings-void-text-size', cfg.textScale,
                  (v) => cfg.copyWith(textScale: v)),
            ],
          PoloScreenConfig() => [
              textSize('void-settings-polo-text-size', cfg.textScale,
                  (v) => cfg.copyWith(textScale: v)),
            ],
          CassetteScreenConfig() => [
              textSize('void-settings-cassette-text-size', cfg.textScale,
                  (v) => cfg.copyWith(textScale: v)),
            ],
        };

    List<Widget> buildGroups() {
      final cfg = settings.screenConfigNotifier.value;
      final spectrum = settings.settingsNotifier.value;

      final rows = <Object>[
        // LOOK
        _Group(l10n.groupLook),
        _Cycle(
          'void-settings-language',
          l10n.language,
          languageName(settings.languageNotifier.value),
          () => languagesOpen.value = !languagesOpen.value,
        ),
        if (languagesOpen.value)
          for (final language in AppLanguage.values)
            _Cycle(
              'void-settings-language-${language.name}',
              '  ${languageName(language)}',
              language == settings.languageNotifier.value ? '✓' : '',
              () {
                languagesOpen.value = false;
                settings.saveLanguage(language);
              },
            ),
        _Cycle('void-settings-color-scheme', l10n.colorScheme,
            l10n.themeName(settings.themeVariantNotifier.value),
            () => settings.saveThemeVariant(_next(
                const [ThemeVariant.dark, ThemeVariant.light, ThemeVariant.system],
                settings.themeVariantNotifier.value))),
        _Cycle('void-settings-screen', l10n.screen, l10n.screenName(cfg.type), cycleScreen),
        if (cfg case final CassetteScreenConfig cassette) ...[
          _Cycle(
            'void-settings-cassette-variant',
            l10n.variant,
            cassetteVariantLabels[cassette.variant]!,
            () => variantsOpen.value = !variantsOpen.value,
          ),
          if (variantsOpen.value)
            for (final variant in CassetteVariant.values)
              _Cycle(
                'void-settings-cassette-variant-${variant.name}',
                '  ${cassetteVariantLabels[variant]!}',
                variant == cassette.variant ? '✓' : '',
                () {
                  variantsOpen.value = false;
                  settings.saveScreenConfig(
                      cassette.copyWith(variant: variant));
                },
              ),
          _Toggle(
              'void-settings-cassette-show-player',
              l10n.showPlayer,
              cassette.showPlayer,
              () => settings.saveScreenConfig(
                  cassette.copyWith(showPlayer: !cassette.showPlayer))),
          if (cassette.showPlayer) ...[
            _Cycle(
                'void-settings-cassette-player',
                l10n.player,
                cassettePlayerLabels[cassette.player]!,
                () => settings.saveScreenConfig(cassette.copyWith(
                    player: _next(CassettePlayer.values, cassette.player)))),
            _Slider(
                'void-settings-cassette-transparency',
                l10n.cassetteTransparency,
                '${(cassette.transparency * 100).round()}%',
                0.0,
                CassetteScreenConfig.maxTransparency,
                16,
                cassette.transparency,
                (v) => settings.saveScreenConfig(
                    cassette.copyWith(transparency: v))),
          ],
        ],
        _Toggle('void-settings-immersive', l10n.immersive,
            settings.immersiveNotifier.value,
            () => settings.setImmersive(!settings.immersiveNotifier.value)),
        // Transport strip — bottom / top / off. Browser — fixed vs swipe-up.
        _Cycle('void-settings-transport', l10n.transport,
            l10n.transportName(settings.transportPositionNotifier.value),
            () => settings.setTransportPosition(_next(TransportPosition.values,
                settings.transportPositionNotifier.value))),
        _Cycle('void-settings-browser', l10n.browser,
            l10n.browserName(settings.browserPresentationNotifier.value),
            () => settings.setBrowserPresentation(_next(
                BrowserPresentation.values,
                settings.browserPresentationNotifier.value))),
        _Toggle('void-settings-full-screen', l10n.fullScreen,
            settings.fullScreenNotifier.value,
            () => settings.setFullScreen(!settings.fullScreenNotifier.value,
                save: true)),
        _Toggle('void-settings-haptics-play-pause', l10n.hapticsPlayPause,
            settings.playPauseHapticsNotifier.value,
            () => settings.setPlayPauseHaptics(
                !settings.playPauseHapticsNotifier.value)),
        _Toggle('void-settings-haptics-skip', l10n.hapticsSkip,
            settings.skipHapticsNotifier.value,
            () => settings.setSkipHaptics(!settings.skipHapticsNotifier.value)),
        _Toggle('void-settings-haptics-seek', l10n.hapticsSeek,
            settings.seekHapticsNotifier.value,
            () => settings.setSeekHaptics(!settings.seekHapticsNotifier.value)),
        _Slider('void-settings-ui-scale', l10n.uiScale, uiScaleLabel(), 0.75, 3.0, 9,
            settings.uiScaleNotifier.value < 0
                ? effectiveAutoUiScale()
                : settings.uiScaleNotifier.value.clamp(0.75, 3.0),
            settings.saveUiScale,
            trailing: chip(l10n.autoChip, () => settings.saveUiScale(-1.0),
                filled: settings.uiScaleNotifier.value < 0)),

        // LIBRARY — app-wide.
        _Group(l10n.groupLibrary),
        _Cycle(
          'void-settings-webdav',
          'Nextcloud / WebDAV',
          l10n.sourcesCount(WebDavLibraryService.instance.sources.length),
          () => WebDavSourcesScreen.push(context),
        ),
        _Toggle('void-settings-scan-on-startup', l10n.preferFilename,
            settings.useFilenameForMetadataNotifier.value,
            () => settings.setUseFilenameForMetadata(
                !settings.useFilenameForMetadataNotifier.value)),
        _Toggle('void-settings-smart-folders', l10n.smartFolders,
            settings.smartFoldersPresentationNotifier.value,
            () => settings.setSmartFoldersPresentation(
                !settings.smartFoldersPresentationNotifier.value)),

        // ---- Screen-specific cluster: SOUND + DISPLAY grouped at the
        // bottom so per-screen knobs never interleave with the app-wide groups.

        // SOUND: visualizer settings, only for screens that draw a spectrum.
        if (cfg.usesVisualizer) ...[
          _Group(l10n.groupSound),
          _Cycle('void-settings-bar-count', l10n.barCount,
              '${spectrum.barCount.count}',
              () => settings.saveSettings(spectrum.copyWith(
                  barCount: _next(BarCount.values, spectrum.barCount)))),
          _Cycle('void-settings-bar-style', l10n.barStyle, l10n.barStyleName(spectrum.barStyle),
              () => settings.saveSettings(spectrum.copyWith(
                  barStyle: _next(BarStyle.values, spectrum.barStyle)))),
          _Cycle('void-settings-decay-speed', l10n.decaySpeed,
              l10n.decayName(spectrum.decaySpeed),
              () => settings.saveSettings(spectrum.copyWith(
                  decaySpeed: _next(DecaySpeed.values, spectrum.decaySpeed)))),
          _Cycle('void-settings-visualizer-color', l10n.visualizerColor,
              l10n.colorName(spectrum.colorScheme),
              () => settings.saveSettings(spectrum.copyWith(colorScheme:
                  _next(SpectrumColorScheme.values, spectrum.colorScheme)))),
        ],

        // DISPLAY — per-screen knobs.
        _Group(l10n.groupDisplay),
        if (kDebugMode || (!kIsWeb && Platform.isMacOS))
          _Toggle('void-settings-debug-layout', l10n.debugLayout,
              settings.debugLayoutNotifier.value, settings.toggleDebugLayout),
        ...displayRows(cfg),

        // ABOUT
        _Group(l10n.groupAbout),
        _Cycle('void-settings-help', l10n.help, '>', () => HelpScreen.push(context)),
        _Cycle('void-settings-version', l10n.version, versionLabel.value, () {},
            enabled: false, trailing: updateChip()),
      ];

      return rows.map(buildSpec).toList();
    }

    /// Non-scrolling status rows between header and first group: queue size
    /// (read-only) and a live shuffle toggle.
    List<Widget> statusStrip(PlaybackController player) {
      final count = player.queue.length;
      return [
        buildSpec(_Cycle('void-settings-status-queue', l10n.queue,
            l10n.tracksCount(count), () {}, enabled: false)),
        buildSpec(_Toggle('void-settings-status-shuffle', l10n.shuffle,
            player.shuffle,
            () => player.shuffle ? player.disableShuffle() : player.shuffleQueue())),
      ];
    }

    // The provider is nullable so unit tests that don't wrap the sheet in a
    // ChangeNotifierProvider keep working — the strip is omitted.
    final player = context.watch<PlaybackController?>();

    return MonoPage(
      title: l10n.settings,
      pinned: [
        if (player != null && player.queue.isNotEmpty) ...statusStrip(player),
      ],
      children: buildGroups(),
    );
  }
}

// -----------------------------------------------------------------------------
// Row specs — data, not widgets. Rendered by VoidSettingsSheet.build.
// -----------------------------------------------------------------------------

class _Group {
  const _Group(this.text);
  final String text;
}

class _Cycle {
  const _Cycle(this.id, this.label, this.value, this.onTap,
      {this.enabled = true, this.trailing});
  final String id;
  final String label;
  final String value;
  final VoidCallback onTap;
  final bool enabled;
  final Widget? trailing;
}

class _Toggle {
  const _Toggle(this.id, this.label, this.value, this.onTap);
  final String id;
  final String label;
  final bool value;
  final VoidCallback onTap;
}

class _Slider {
  const _Slider(this.id, this.label, this.valueText, this.min, this.max,
      this.divisions, this.currentValue, this.onChanged,
      {this.trailing});
  final String id;
  final String label;
  final String valueText;
  final double min;
  final double max;
  final int divisions;
  final double currentValue;
  final ValueChanged<double> onChanged;
  final Widget? trailing;
}
