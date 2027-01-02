import 'package:material_ui/material_ui.dart';

import '../theme/app_palette.dart';
import '../theme/app_typography.dart';
import 'press_feedback.dart';

/// Frame shared by settings, help and cloud sources: a `< title` header over a
/// list, in a column that stays readable on a wide screen.
class MonoPage extends StatelessWidget {
  const MonoPage({
    super.key,
    required this.title,
    required this.children,
    this.trailing,
    this.pinned = const [],
  });

  final String title;
  final Widget? trailing;

  /// Rows that stay put between the header and the list.
  final List<Widget> pinned;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    final palette = Theme.of(context).extension<AppPalette>()!;
    final typography = Theme.of(context).extension<AppTypography>()!;
    TextStyle style(Color color) => TextStyle(
          color: color,
          fontFamily: typography.monoFamily,
          fontSize: typography.rowSize,
        );

    return Scaffold(
      backgroundColor: palette.background,
      body: SafeArea(
        child: Align(
          alignment: Alignment.topCenter,
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 600),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Container(
                  height: 44,
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  child: Row(children: [
                    PressFeedback(
                      onTap: () => Navigator.of(context).maybePop(),
                      child: Padding(
                        padding: const EdgeInsets.all(8),
                        child: Text('<', style: style(palette.fgSecondary)),
                      ),
                    ),
                    const SizedBox(width: 4),
                    Expanded(
                        child: Text(title, style: style(palette.fgPrimary))),
                    ?trailing,
                  ]),
                ),
                ...pinned,
                Expanded(
                  child: ListView(padding: EdgeInsets.zero, children: children),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Spaced section caption inside a [MonoPage].
class MonoGroup extends StatelessWidget {
  const MonoGroup(this.text, {super.key});

  final String text;

  @override
  Widget build(BuildContext context) {
    final palette = Theme.of(context).extension<AppPalette>()!;
    final typography = Theme.of(context).extension<AppTypography>()!;
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 24, 20, 8),
      child: Text(text,
          style: TextStyle(
            color: palette.fgTertiary,
            fontFamily: typography.monoFamily,
            fontSize: typography.crumbSize,
            letterSpacing: 2,
          )),
    );
  }
}
