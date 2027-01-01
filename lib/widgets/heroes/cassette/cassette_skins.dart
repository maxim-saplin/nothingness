import 'package:material_ui/material_ui.dart';

typedef TapeInk = ({Color tape, Color sheen, Color mark});

/// Artwork and geometry of one cassette skin, in the 928x586 art space.
enum CassetteSkin {
  /// TDK CDing II as layered clip art, with its own dark-theme artwork.
  tdkClipArt(
    root: 'assets/cassette/tdk',
    darkRoot: 'assets/cassette/tdk/dark',
    below: ['layers/shell', 'layers/shell_enh', 'layers/bay_detail'],
    underHubs: ['layers/labels', 'layers/grain'],
    overHubs: [],
    leftHub: Offset(268.5, 264.5),
    rightHub: Offset(661.5, 266.5),
    leftHubRadius: 79.71 * 1.08,
    rightHubRadius: 83.52 * 1.08,
    minPack: 83.52 * 1.08 + 4,
    maxPack: 195,
    window: RRect.fromLTRBXY(26, 24, 902, 406, 15, 15),
    leftDrum: Offset(91, 511),
    rightDrum: Offset(823, 511),
    drumRadius: 44,
    tapeWidth: 5,
    sticker: _writeOnStrip,
    ink: (
      tape: Color(0xff343741),
      sheen: Color(0x66aab1c0),
      mark: Color(0x553a3d48),
    ),
    darkInk: (
      tape: Color(0xff4e525f),
      sheen: Color(0x99aeb5c4),
      mark: Color(0xaa646a78),
    ),
  ),

  /// TDK CDing II, photo-real.
  tdkPhoto(
    root: 'assets/cassette/tdk_photo',
    leftHub: Offset(270, 263),
    rightHub: Offset(660, 268),
    leftHubRadius: 101,
    rightHubRadius: 101,
    minPack: 101,
    maxPack: 235,
    window: RRect.fromLTRBXY(12, 10, 920, 424, 0, 0),
    leftDrum: Offset(98.5, 524),
    rightDrum: Offset(834, 523.5),
    drumRadius: 37.5,
    sticker: _writeOnStrip,
  ),

  /// Sony Super Metal Master, white shell.
  sonyMetalMaster(
    root: 'assets/cassette/sony_smm',
    underHubs: ['body'],
    leftHub: Offset(270, 273),
    rightHub: Offset(657, 273),
    leftHubRadius: 47,
    rightHubRadius: 47,
    minPack: 95,
    maxPack: 205,
    window: RRect.fromLTRBXY(359, 247.5, 569, 285, 18.7, 18.7),
    leftDrum: Offset(98, 524),
    rightDrum: Offset(830, 524),
    drumRadius: 37.5,
    sticker: Rect.fromLTWH(204, 417, 520, 53),
  ),

  /// TDK D 90, clear shell.
  tdkD(
    root: 'assets/cassette/tdk_d',
    leftHub: Offset(268.5, 266),
    rightHub: Offset(660, 266),
    leftHubRadius: 101,
    rightHubRadius: 101,
    rightHubArt: 'hub_right',
    minPack: 101,
    maxPack: 225,
    window: RRect.fromLTRBXY(14, 66, 914, 426, 0, 0),
    leftDrum: Offset(68, 522),
    rightDrum: Offset(860, 522),
    drumRadius: 43,
    sticker: Rect.fromLTWH(214, 428, 500, 56),
  ),

  /// TDK MA-R, cast metal frame, with its write-on strip.
  tdkMaR(
    root: 'assets/cassette/tdk_mar',
    leftHub: Offset(272, 263),
    rightHub: Offset(660, 263),
    leftHubRadius: 101,
    rightHubRadius: 101,
    rightHubArt: 'hub_notch',
    minPack: 101,
    maxPack: 232,
    window: RRect.fromLTRBXY(10, 10, 918, 520, 0, 0),
    leftDrum: Offset(92, 527),
    rightDrum: Offset(836, 527),
    drumRadius: 37,
    sticker: Rect.fromLTWH(182, 357, 484, 52),
    onLabel: true,
  ),

  /// Sony CHF60, smoked shell.
  sonyChf(
    root: 'assets/cassette/sony_chf',
    underHubs: ['bore'],
    leftHub: Offset(273.5, 257),
    rightHub: Offset(651.2, 260.3),
    leftHubRadius: 100,
    rightHubRadius: 100,
    minPack: 100,
    maxPack: 232,
    window: RRect.fromLTRBXY(0, 52, 928, 438, 0, 0),
    leftDrum: Offset(98.4, 525.8),
    rightDrum: Offset(829.4, 526.2),
    drumRadius: 37,
    sticker: Rect.fromLTWH(84, 95, 762, 42),
    onLabel: true,
  ),

  /// BASF LH-EI 90, black shell.
  basfLh(
    root: 'assets/cassette/basf_lh',
    underHubs: ['body'],
    leftHub: Offset(268.5, 264.5),
    rightHub: Offset(660.5, 264.5),
    leftHubRadius: 52,
    rightHubRadius: 52,
    minPack: 70,
    maxPack: 270,
    window: RRect.fromLTRBXY(350, 202, 578, 329, 3, 3),
    leftDrum: Offset(96, 522),
    rightDrum: Offset(832, 522),
    drumRadius: 30,
    sticker: Rect.fromLTWH(82, 80.5, 764, 40),
    onLabel: true,
  ),

  /// BASF Chrome Maxima II 90.
  basfChrome(
    root: 'assets/cassette/basf_chrome',
    underHubs: ['glass'],
    leftHub: Offset(272, 269),
    rightHub: Offset(657, 275),
    leftHubRadius: 98,
    rightHubRadius: 98,
    rightHubArt: 'hub_right',
    minPack: 98,
    maxPack: 235,
    window: RRect.fromLTRBXY(44, 72, 884, 466, 0, 0),
    leftDrum: Offset(75, 515),
    rightDrum: Offset(853, 515),
    drumRadius: 37,
    sticker: Rect.fromLTWH(184, 14, 560, 54),
  ),

  /// Svema MK-60-6, 1991.
  svema(
    root: 'assets/cassette/svema',
    below: ['below'],
    underHubs: ['shell'],
    leftHub: Offset(268, 268),
    rightHub: Offset(660, 268),
    leftHubRadius: 51,
    rightHubRadius: 51,
    minPack: 100,
    maxPack: 244,
    window: RRect.fromLTRBXY(362.5, 211, 565.5, 325, 10, 10),
    leftDrum: Offset(92, 520),
    rightDrum: Offset(836, 520),
    drumRadius: 38,
    sticker: Rect.fromLTWH(316, 78.5, 440, 52),
    onLabel: true,
  ),

  /// Philips CD One 90, clear shell.
  philipsCd(
    root: 'assets/cassette/philips_cd',
    underHubs: ['bore'],
    leftHub: Offset(268, 272),
    rightHub: Offset(659, 272),
    leftHubRadius: 103,
    rightHubRadius: 103,
    minPack: 103,
    maxPack: 254,
    window: RRect.fromLTRBXY(19, 18, 910, 440, 6, 6),
    leftDrum: Offset(93, 525.5),
    rightDrum: Offset(831.5, 525.5),
    drumRadius: 39,
    sticker: Rect.fromLTWH(205, 22, 520, 56),
  ),

  /// The MA-R frame without the strip.
  tdkMaRBare(
    root: 'assets/cassette/tdk_mar',
    below: ['shell', 'back_bare'],
    overHubs: ['front_bare'],
    leftHub: Offset(272, 263),
    rightHub: Offset(660, 263),
    leftHubRadius: 101,
    rightHubRadius: 101,
    leftHubArt: 'hub_bare_left',
    rightHubArt: 'hub_bare_right',
    minPack: 101,
    maxPack: 232,
    window: RRect.fromLTRBXY(10, 10, 918, 520, 0, 0),
    leftDrum: Offset(92, 527),
    rightDrum: Offset(836, 527),
    drumRadius: 37,
    sticker: Rect.fromLTWH(222, 370, 484, 54),
  );

  const CassetteSkin({
    required this.root,
    String? darkRoot,
    this.below = const ['shell'],
    this.underHubs = const [],
    this.overHubs = const ['front'],
    required this.leftHub,
    required this.rightHub,
    required this.leftHubRadius,
    required this.rightHubRadius,
    this.leftHubArt = 'hub',
    this.rightHubArt = 'hub',
    required this.minPack,
    required this.maxPack,
    required this.window,
    required this.leftDrum,
    required this.rightDrum,
    required this.drumRadius,
    this.tapeWidth = 3.5,
    required this.sticker,
    this.onLabel = false,
    this.ink = _brownTape,
    TapeInk? darkInk,
  }) : darkRoot = darkRoot ?? root,
       darkInk = darkInk ?? ink;

  /// Asset folder; [darkRoot] differs only when the dark theme has own art.
  final String root, darkRoot;

  /// Sprite of each hub, for tapes whose two hubs do not look alike.
  final String leftHubArt, rightHubArt;

  /// Static layers: under the tape, then over the packs below and above the
  /// rotating hubs.
  final List<String> below, underHubs, overHubs;
  final Offset leftHub, rightHub, leftDrum, rightDrum;
  final double leftHubRadius, rightHubRadius, minPack, maxPack;
  final double drumRadius, tapeWidth;

  /// Area the tape packs show through.
  final RRect window;

  /// Where the track name goes.
  final Rect sticker;

  /// The art has its own write-on label there, so no paper sticker is added.
  final bool onLabel;

  final TapeInk ink, darkInk;

  double packRadius(double fill) =>
      minPack + (maxPack - minPack) * fill.clamp(0.0, 1.0);
}

/// The "A:" strip of the TDK shell.
const _writeOnStrip = Rect.fromLTWH(180, 366, 612, 56);

const _brownTape = (
  tape: Color(0xff2a1d1a),
  sheen: Color(0x80c9b2a4),
  mark: Color(0x66705247),
);
