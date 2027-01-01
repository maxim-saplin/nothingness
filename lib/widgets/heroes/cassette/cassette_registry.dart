import 'package:material_ui/material_ui.dart';

import '../../../models/screen_config.dart';
import 'cassette_image_variant.dart';
import 'cassette_minimal_variant.dart';
import 'cassette_shared.dart';
import 'cassette_skin_variant.dart';

/// Single wiring file: maps each [CassetteVariant] to its builder.
/// v1/v2/v3/v5 recolour one cassette drawing, v4 is painted in theme colours,
/// v6/v7 compose their own SVG layers.
final Map<CassetteVariant, Widget Function(CassetteVariantContext)>
cassetteVariantBuilders = {
  CassetteVariant.v1: (ctx) =>
      CassetteImageVariant(ctx, look: CassetteLook.mono),
  CassetteVariant.v2: (ctx) =>
      CassetteImageVariant(ctx, look: CassetteLook.copper),
  CassetteVariant.v3: (ctx) =>
      CassetteImageVariant(ctx, look: CassetteLook.nightwave),
  CassetteVariant.v4: (ctx) => CassetteMinimalVariant(ctx),
  CassetteVariant.v5: (ctx) =>
      CassetteImageVariant(ctx, look: CassetteLook.poolside),
  CassetteVariant.v6: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.tdkClipArt),
  CassetteVariant.v7: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.tdkPhoto),
};
