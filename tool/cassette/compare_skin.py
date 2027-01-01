# /// script
# dependencies = ["pillow"]
# ///
"""Compare authored cassette art with its reference image.

Renders an SVG with flutter_svg (the app's renderer) at the reference's size and
writes side_by_side.png, overlay.png and zoomed tile pairs.

    uv run tool/cassette/compare_skin.py --svg PREVIEW.svg --ref PHOTO.png [--out DIR]
    uv run tool/cassette/compare_skin.py --ref PHOTO.png --crop X0 Y0 X1 Y1 SCALE
"""
import argparse
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ZOOM = 4
COLUMNS, ROWS = 3, 2

DART = """
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter_svg/flutter_svg.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('render', (tester) async {
    await tester.runAsync(() async {
      final env = Platform.environment;
      final width = int.parse(env['SKIN_WIDTH']!);
      final height = int.parse(env['SKIN_HEIGHT']!);
      final info = await vg.loadPicture(
        SvgStringLoader(File(env['SKIN_SVG']!).readAsStringSync()),
        null,
      );
      for (final (scale, name) in [(1, 'render.png'), (%d, 'render_zoom.png')]) {
        final recorder = ui.PictureRecorder();
        final canvas = ui.Canvas(recorder)
          ..scale(scale * width / info.size.width);
        canvas.drawColor(const ui.Color(0xffffffff), ui.BlendMode.src);
        canvas.drawPicture(info.picture);
        final image = await recorder.endRecording().toImage(
          width * scale,
          height * scale,
        );
        final png = await image.toByteData(format: ui.ImageByteFormat.png);
        File('${env['SKIN_OUT']}/$name').writeAsBytesSync(png!.buffer.asUint8List());
      }
    });
  });
}
""" % ZOOM


def render(svg, out, size):
    test = os.path.join(ROOT, 'test', 'tmp_skin_render_test.dart')
    with open(test, 'w') as f:
        f.write(DART)
    env = dict(os.environ, SKIN_SVG=svg, SKIN_OUT=out,
               SKIN_WIDTH=str(size[0]), SKIN_HEIGHT=str(size[1]))
    try:
        run = subprocess.run(['flutter', 'test', test], cwd=ROOT, env=env,
                             capture_output=True, text=True)
    finally:
        os.remove(test)
    if run.returncode:
        raise SystemExit(run.stdout + run.stderr)


def pair(ref, out, gap=16, head=46, stacked=False):
    w, h = ref.size
    size = (w + 2 * gap, 2 * (h + head) + gap) if stacked else (2 * w + 3 * gap, h + head + gap)
    canvas = Image.new('RGB', size, '#5b5f66')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=20)
    for i, (img, label) in enumerate(((ref, 'REFERENCE'), (out, 'AUTHORED SVG'))):
        x = gap if stacked else gap + i * (w + gap)
        y = i * (h + head) if stacked else 0
        draw.text((x, y + 13), label, fill='#ffffff', font=font)
        canvas.paste(img, (x, y + head))
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--svg', help='the art as one composed SVG')
    ap.add_argument('--ref', required=True, help='reference image')
    ap.add_argument('--out', help='output folder (default .tmp/compare)')
    ap.add_argument('--crop', nargs=5, type=float, metavar=('X0', 'Y0', 'X1', 'Y1', 'SCALE'))
    args = ap.parse_args()
    folder = os.path.abspath(args.out or os.path.join(ROOT, '.tmp', 'compare'))
    os.makedirs(os.path.join(folder, 'tiles'), exist_ok=True)
    ref = Image.open(args.ref).convert('RGB')

    if args.crop:
        x0, y0, x1, y1, k = args.crop
        box = ref.crop((x0, y0, x1, y1))
        box.resize((int(box.width * k), int(box.height * k)), Image.LANCZOS).save(
            os.path.join(folder, 'crop.png'))
        print(os.path.join(folder, 'crop.png'))
        return
    if not args.svg:
        ap.error('--svg is required unless --crop is given')

    render(os.path.abspath(args.svg), folder, ref.size)
    out = Image.open(os.path.join(folder, 'render.png')).convert('RGB')
    zoomed = Image.open(os.path.join(folder, 'render_zoom.png')).convert('RGB')
    pair(ref, out).save(os.path.join(folder, 'side_by_side.png'))
    big = ref.resize((ref.width * 2, ref.height * 2), Image.LANCZOS)
    pair(big, zoomed.resize(big.size, Image.LANCZOS), stacked=True).save(
        os.path.join(folder, 'side_by_side_2x.png'))
    Image.blend(ref, out, 0.5).save(os.path.join(folder, 'overlay.png'))
    w, h = ref.width // COLUMNS, ref.height // ROWS
    for row in range(ROWS):
        for col in range(COLUMNS):
            x0, y0 = col * w, row * h
            a = ref.crop((x0, y0, x0 + w, y0 + h)).resize((w * ZOOM, h * ZOOM), Image.LANCZOS)
            b = zoomed.crop((x0 * ZOOM, y0 * ZOOM, (x0 + w) * ZOOM, (y0 + h) * ZOOM))
            pair(a, b).save(os.path.join(folder, 'tiles', f'r{row}c{col}.png'))
    print(os.path.join(folder, 'side_by_side.png'))


if __name__ == '__main__':
    main()
