import 'package:material_ui/material_ui.dart';

import '../../theme/app_palette.dart';

/// Shared outer container for hero visualisations embedded in the Void hero
/// slot. Pulls [AppPalette] from the theme to paint the [palette.background]
/// fill. Per-hero differences (padding, alignment) are passed through verbatim so the
/// extraction is purely structural — no visual change.
class BaseHeroContainer extends StatelessWidget {
  const BaseHeroContainer({
    super.key,
    required this.child,
    this.padding,
    this.alignment,
    this.width,
  });

  final Widget child;

  final EdgeInsetsGeometry? padding;
  final AlignmentGeometry? alignment;
  final double? width;

  @override
  Widget build(BuildContext context) {
    final palette = Theme.of(context).extension<AppPalette>()!;
    return Container(
      width: width,
      padding: padding,
      alignment: alignment,
      color: palette.background,
      child: child,
    );
  }
}
