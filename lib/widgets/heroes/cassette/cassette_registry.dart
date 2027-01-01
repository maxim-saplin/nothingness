import 'package:material_ui/material_ui.dart';

import '../../../models/screen_config.dart';
import 'cassette_image_variant.dart';
import 'cassette_shared.dart';
import 'cassette_skin_variant.dart';

/// Single wiring file: maps each [CassetteVariant] to its builder.
/// v1 recolours one cassette drawing in theme colours, the rest compose their
/// own SVG layers.
final Map<CassetteVariant, Widget Function(CassetteVariantContext)>
cassetteVariantBuilders = {
  CassetteVariant.v1: (ctx) => CassetteImageVariant(ctx),
  CassetteVariant.v7: (ctx) => CassetteSkinVariant(ctx, skin: CassetteSkin.tdk),
  CassetteVariant.v8: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.sonyMetalMaster),
  CassetteVariant.v9: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.tdkD),
  CassetteVariant.v10: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.tdkMaR),
  CassetteVariant.v11: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.sonyChf),
  CassetteVariant.v12: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.basfLh),
  CassetteVariant.v13: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.basfChrome),
  CassetteVariant.v14: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.svema),
  CassetteVariant.v15: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.philipsCd),
  CassetteVariant.v16: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.tdkMaRBare),
  CassetteVariant.v17: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.maxellSx),
  CassetteVariant.v18: (ctx) =>
      CassetteSkinVariant(ctx, skin: CassetteSkin.aiwa),
};
