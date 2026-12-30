#!/usr/bin/env python3
"""Derive the dark-theme TDK cassette assets from the light-theme vectors.

The dark theme lifts and cools the charcoal plastic so the shell silhouette
and bevels read clearly against a black background. Print/gold are untouched.
"""
import os, re, shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'assets', 'cassette', 'tdk')
DST = os.path.join(SRC, 'dark')
os.makedirs(os.path.join(DST, 'layers'), exist_ok=True)

HEX = re.compile(r'#([0-9a-fA-F]{6})')

def lift(match):
    v = match.group(1)
    r, g, b = int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    if lum > 150:
        return match.group(0)
    r = min(255, round(r * 1.12 + 7))
    g = min(255, round(g * 1.14 + 9))
    b = min(255, round(b * 1.20 + 13))
    return f'#{r:02x}{g:02x}{b:02x}'

# Copy print/grain verbatim; recolour plastic, hubs and bay.
for name in ['layers/labels.svg', 'layers/grain.svg']:
    shutil.copyfile(os.path.join(SRC, name), os.path.join(DST, name))

for name in ['layers/shell.svg', 'layers/shell_enh.svg', 'layers/bay_detail.svg',
             'pack.svg', 'hub.svg', 'hub_light.svg']:
    text = open(os.path.join(SRC, name)).read()
    text = HEX.sub(lift, text)
    if name == 'layers/shell_enh.svg':
        # Extra cool rim bloom for black backgrounds.
        rim = ('<rect x="2" y="2" width="924" height="582" rx="21" fill="none" '
               'stroke="#8fa8d8" stroke-opacity="0.28" stroke-width="3"/>'
               '<rect x="6.5" y="6.5" width="915" height="573" rx="17" fill="none" '
               'stroke="#e8f1ff" stroke-opacity="0.16" stroke-width="1.2"/></svg>')
        text = text.replace('</svg>', rim)
    open(os.path.join(DST, name), 'w').write(text)

print('wrote dark TDK assets')
