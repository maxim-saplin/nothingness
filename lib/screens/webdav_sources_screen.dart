import 'package:material_ui/material_ui.dart';

import '../l10n/l10n.dart';
import '../models/webdav_source.dart';
import '../services/webdav_library_service.dart';
import '../services/webdav_client.dart';
import '../theme/app_palette.dart';
import '../theme/app_typography.dart';
import '../widgets/mono_page.dart';

class WebDavSourcesScreen extends StatefulWidget {
  const WebDavSourcesScreen({super.key, this.service});

  final WebDavLibraryService? service;

  static Future<void> push(BuildContext context) => Navigator.of(
    context,
  ).push(MaterialPageRoute<void>(builder: (_) => const WebDavSourcesScreen()));

  @override
  State<WebDavSourcesScreen> createState() => _WebDavSourcesScreenState();
}

class _WebDavSourcesScreenState extends State<WebDavSourcesScreen> {
  late final WebDavLibraryService _service;
  int _cacheLimitMiB = 512;
  int _preloadCount = WebDavLibraryService.defaultPreloadCount;
  bool _loading = true;
  late Future<(int, int)> _statsFuture;

  @override
  void initState() {
    super.initState();
    _service = widget.service ?? WebDavLibraryService.instance;
    _statsFuture = _readStats();
    _service.snapshotRevisionNotifier.addListener(_refreshStats);
    _service.cacheRevisionNotifier.addListener(_refreshStats);
    _load();
  }

  Future<(int, int)> _readStats() => Future.wait([
    _service.snapshotSizeBytes(),
    _service.audioCacheSizeBytes(),
  ]).then((sizes) => (sizes[0], sizes[1]));

  void _refreshStats() {
    if (mounted) {
      setState(() {
        _statsFuture = _readStats();
      });
    }
  }

  @override
  void dispose() {
    _service.snapshotRevisionNotifier.removeListener(_refreshStats);
    _service.cacheRevisionNotifier.removeListener(_refreshStats);
    super.dispose();
  }

  Future<void> _load() async {
    try {
      await _service.init();
      if (!mounted) return;
      setState(() {
        _cacheLimitMiB = (_service.cacheLimitBytes / (1024 * 1024))
            .round()
            .clamp(64, 4096)
            .toInt();
        _preloadCount = _service.preloadCountNotifier.value;
        _loading = false;
      });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _addSource() async {
    final added = await showDialog<bool>(
      context: context,
      builder: (_) => _AddWebDavSourceDialog(service: _service),
    );
    if (added == true && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(context.l10n.sourceAdded)),
      );
    }
  }

  Future<void> _removeSource(WebDavSource source) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(context.l10n.removeSourceTitle),
        content: Text(context.l10n.removeSourceBody(source.name)),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: Text(context.l10n.cancel),
          ),
          TextButton(
            onPressed: () => Navigator.pop(context, true),
            child: Text(context.l10n.remove),
          ),
        ],
      ),
    );
    if (confirmed == true) await _service.removeSource(source.id);
  }

  Future<void> _clearCache() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(context.l10n.clearTitle),
        content: Text(context.l10n.clearBody),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: Text(context.l10n.cancel),
          ),
          TextButton(
            onPressed: () => Navigator.pop(context, true),
            child: Text(context.l10n.clear),
          ),
        ],
      ),
    );
    if (confirmed == true) await _service.clearUnusedAudioCache();
  }

  Future<void> _setPreloadCount(int count) async {
    try {
      await _service.setPreloadCount(count);
    } catch (error) {
      if (!mounted) return;
      setState(() => _preloadCount = _service.preloadCountNotifier.value);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(context.l10n.preloadSaveFailed('$error'))),
      );
    }
  }

  String _formatBytes(int bytes) {
    if (bytes < 1024 * 1024) return '${(bytes / 1024).round()} KiB';
    final mebibytes = bytes / (1024 * 1024);
    if (mebibytes < 1024) return '${mebibytes.toStringAsFixed(1)} MiB';
    return '${(mebibytes / 1024).toStringAsFixed(2)} GiB';
  }

  @override
  Widget build(BuildContext context) {
    final base = Theme.of(context);
    final palette = base.extension<AppPalette>()!;
    final mono = base.extension<AppTypography>()!.monoFamily;
    final theme = base.copyWith(
      textTheme: base.textTheme.apply(
        fontFamily: mono,
        bodyColor: palette.fgPrimary,
        displayColor: palette.fgPrimary,
      ),
      sliderTheme: SliderThemeData(
        activeTrackColor: palette.fgPrimary,
        inactiveTrackColor: palette.divider,
        thumbColor: palette.fgPrimary,
        trackHeight: 2,
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(foregroundColor: palette.fgPrimary),
      ),
    );
    return Theme(
      data: theme,
      child: AnimatedBuilder(
        animation: Listenable.merge([
          _service.sourcesNotifier,
          _service.syncProgressNotifier,
          _service.transferProgressNotifier,
          _service.snapshotRevisionNotifier,
          _service.cacheRevisionNotifier,
        ]),
        builder: (context, _) {
          final sources = _service.sources;
          return DefaultTextStyle.merge(
            style: theme.textTheme.bodyMedium,
            child: MonoPage(
              title: 'Nextcloud / WebDAV',
              trailing: IconButton(
                key: const ValueKey('webdav-add-source'),
                onPressed: _loading ? null : _addSource,
                tooltip: context.l10n.addSource,
                color: palette.fgPrimary,
                icon: const Icon(Icons.add),
              ),
              children: _loading
                  ? const []
                  : [
                      _padded(Text(context.l10n.webdavIntro)),
                      if (sources.isEmpty)
                        _padded(Text(context.l10n.noSources)),
                      for (final source in sources) _sourceCard(source, theme),
                      MonoGroup(context.l10n.localStorage),
                      _padded(_storageStats(theme)),
                      _padded(Text(context.l10n.preloadCount(_preloadCount))),
                      Slider(
                        key: const ValueKey('webdav-preload-count'),
                        value: _preloadCount.toDouble(),
                        min: 1,
                        max: 10,
                        divisions: 9,
                        label: '$_preloadCount',
                        onChanged: (value) =>
                            setState(() => _preloadCount = value.round()),
                        onChangeEnd: (value) => _setPreloadCount(value.round()),
                      ),
                      _padded(Text(context.l10n.cacheLimit(_cacheLimitMiB))),
                      Slider(
                        key: const ValueKey('webdav-cache-limit'),
                        value: _cacheLimitMiB.toDouble().clamp(64, 4096),
                        min: 64,
                        max: 4096,
                        divisions: 63,
                        label: '$_cacheLimitMiB MiB',
                        onChanged: (value) => setState(
                          () => _cacheLimitMiB = (value / 64).round() * 64,
                        ),
                        onChangeEnd: (value) => _service
                            .setCacheLimitMiB((value / 64).round() * 64),
                      ),
                      Align(
                        alignment: Alignment.centerRight,
                        child: TextButton.icon(
                          key: const ValueKey('webdav-clear-cache'),
                          onPressed: _clearCache,
                          icon: const Icon(Icons.delete_outline),
                          label: Text(context.l10n.clearCache),
                        ),
                      ),
                      _padded(Text(context.l10n.passwordsNote)),
                    ],
            ),
          );
        },
      ),
    );
  }

  static Widget _padded(Widget child) => Padding(
    padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
    child: child,
  );

  Widget _sourceCard(WebDavSource source, ThemeData theme) {
    final progress = _service.syncProgressNotifier.value[source.id];
    final transfers = _service.transferProgressNotifier.value.entries
        .where((entry) => entry.key.startsWith('webdav://${source.id}/'))
        .map((entry) => entry.value)
        .toList(growable: false);
    final transfer = transfers.isEmpty ? null : transfers.first;
    return DecoratedBox(
      key: ValueKey('webdav-source-${source.id}'),
      decoration: BoxDecoration(
        border: Border(
          bottom: BorderSide(
            color: theme.extension<AppPalette>()!.divider,
          ),
        ),
      ),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(source.name, style: theme.textTheme.titleMedium),
                ),
                IconButton(
                  key: ValueKey('webdav-refresh-${source.id}'),
                  tooltip: context.l10n.refreshIndex,
                  onPressed: progress?.isComplete == false
                      ? null
                      : () => _service
                            .refreshSource(source.id)
                            .catchError((_) {}),
                  icon: const Icon(Icons.refresh),
                ),
                IconButton(
                  key: ValueKey('webdav-remove-${source.id}'),
                  tooltip: context.l10n.removeSource,
                  onPressed: () => _removeSource(source),
                  icon: const Icon(Icons.delete_outline),
                ),
              ],
            ),
            Text(
              '${source.serverUrl} · ${source.folderPath}',
              style: theme.textTheme.bodySmall,
            ),
            if (progress != null) ...[
              const SizedBox(height: 8),
              if (!progress.isComplete) const LinearProgressIndicator(),
              Text(
                progress.error != null
                    ? _describe(context.l10n, progress.error!)
                    : progress.isComplete
                    ? context.l10n.indexReady
                    : context.l10n.indexing(
                        progress.foldersScanned,
                        progress.tracksIndexed,
                      ),
                style: theme.textTheme.bodySmall?.copyWith(
                  color: progress.error == null
                      ? null
                      : theme.colorScheme.error,
                ),
              ),
            ],
            if (transfer != null) ...[
              const SizedBox(height: 8),
              LinearProgressIndicator(value: transfer.fraction),
              Text(
                (transfer.isPreload
                    ? context.l10n.preloading
                    : context.l10n.downloading)(
                  '${_formatBytes(transfer.bytesReceived)}'
                  '${transfer.totalBytes == null ? '' : ' / ${_formatBytes(transfer.totalBytes!)}'}',
                ),
                style: theme.textTheme.bodySmall,
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _storageStats(ThemeData theme) => FutureBuilder<(int, int)>(
    future: _statsFuture,
    builder: (context, snapshot) {
      final sizes = snapshot.data;
      return Column(
        children: [
          ListTile(
            dense: true,
            contentPadding: EdgeInsets.zero,
            title: Text(context.l10n.metadataSnapshot),
            subtitle: Text(context.l10n.metadataSnapshotSub),
            trailing: Text(
              sizes == null ? '—' : _formatBytes(sizes.$1),
              style: theme.textTheme.bodyMedium,
            ),
          ),
          ListTile(
            dense: true,
            contentPadding: EdgeInsets.zero,
            title: Text(context.l10n.downloadedAudio),
            subtitle: Text(context.l10n.downloadedAudioSub),
            trailing: Text(
              sizes == null ? '—' : _formatBytes(sizes.$2),
              style: theme.textTheme.bodyMedium,
            ),
          ),
        ],
      );
    },
  );
}

class _AddWebDavSourceDialog extends StatefulWidget {
  const _AddWebDavSourceDialog({required this.service});

  final WebDavLibraryService service;

  @override
  State<_AddWebDavSourceDialog> createState() => _AddWebDavSourceDialogState();
}

class _AddWebDavSourceDialogState extends State<_AddWebDavSourceDialog> {
  final _formKey = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _server = TextEditingController();
  final _username = TextEditingController();
  final _password = TextEditingController();
  final _folder = TextEditingController();
  bool _saving = false;
  String? _error;

  @override
  void dispose() {
    _name.dispose();
    _server.dispose();
    _username.dispose();
    _password.dispose();
    _folder.dispose();
    super.dispose();
  }

  String? _required(String? value) =>
      value == null || value.trim().isEmpty ? context.l10n.required : null;

  Future<void> _save() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _saving = true;
      _error = null;
    });
    try {
      await widget.service.addSource(
        name: _name.text,
        serverUrl: _server.text,
        username: _username.text,
        appPassword: _password.text,
        folderPath: _folder.text,
      );
      if (mounted) Navigator.pop(context, true);
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _saving = false;
        _error = switch (error) {
          WebDavException() || FormatException() => _describe(
            context.l10n,
            error,
          ),
          _ => context.l10n.errConnect,
        };
      });
    }
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(context.l10n.addSourceTitle),
    content: SizedBox(
      width: 480,
      child: Form(
        key: _formKey,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextFormField(
                key: const ValueKey('webdav-name'),
                controller: _name,
                decoration: InputDecoration(labelText: context.l10n.sourceName),
              ),
              TextFormField(
                key: const ValueKey('webdav-server'),
                controller: _server,
                keyboardType: TextInputType.url,
                decoration: InputDecoration(
                  labelText: context.l10n.serverUrl,
                  hintText: 'https://cloud.example.com',
                ),
                validator: _required,
              ),
              TextFormField(
                key: const ValueKey('webdav-username'),
                controller: _username,
                decoration: InputDecoration(labelText: context.l10n.username),
                validator: _required,
                autocorrect: false,
              ),
              TextFormField(
                key: const ValueKey('webdav-password'),
                controller: _password,
                obscureText: true,
                keyboardType: TextInputType.visiblePassword,
                enableSuggestions: false,
                decoration: InputDecoration(
                  labelText: context.l10n.appPassword,
                ),
                validator: _required,
                autocorrect: false,
              ),
              TextFormField(
                key: const ValueKey('webdav-folder'),
                controller: _folder,
                decoration: InputDecoration(
                  labelText: context.l10n.folderPath,
                  hintText: 'Music',
                ),
                autocorrect: false,
              ),
              if (_error != null) ...[
                const SizedBox(height: 12),
                Text(
                  _error!,
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
                ),
              ],
              const SizedBox(height: 8),
              Text(context.l10n.passwordHelp),
            ],
          ),
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: _saving ? null : () => Navigator.pop(context, false),
        child: Text(context.l10n.cancel),
      ),
      FilledButton(
        key: const ValueKey('webdav-save-source'),
        onPressed: _saving ? null : _save,
        child: _saving
            ? const SizedBox(
                width: 18,
                height: 18,
                child: CircularProgressIndicator(strokeWidth: 2),
              )
            : Text(context.l10n.connect),
      ),
    ],
  );
}

/// Words an indexing or connection failure without echoing its raw text, which
/// may carry the server address.
String _describe(AppLocalizations l10n, Object error) => switch (error) {
  WebDavException(failure: WebDavFailure.notFolder) => l10n.errNotFolder,
  WebDavException(failure: WebDavFailure.missingPassword) =>
    l10n.errMissingPassword,
  WebDavException(:final statusCode?) => l10n.errRequest(statusCode),
  FormatException() => l10n.errBadAddress,
  _ => l10n.errOther('${error.runtimeType}'),
};
