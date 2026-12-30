#!/usr/bin/env python3
"""Hand-authored vector TDK CDing II cassette layers (no raster/auto-trace).

All coordinates are authored in the 928x586 reference space. Text is converted
from selected typefaces to outlines and placed manually.
"""
import json, math, random, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
OUT=os.path.join(ROOT,'assets','cassette','tdk')
FONTS='/System/Library/Fonts/Supplemental/'
os.makedirs(os.path.join(OUT,'layers'),exist_ok=True)

# ---------------- geometry ----------------
geometry={
 'viewBox':[0,0,928,586],
 'window':{'x':26,'y':24,'w':876,'h':382,'r':15},
 'hubs':{
   'left':{'cx':268.5,'cy':264.5,'r':79.71},
   'right':{'cx':661.5,'cy':266.5,'r':83.52},
 },
 'pack':{'minRadius':96.0,'maxRadius':195.0},
}
json.dump(geometry,open(os.path.join(OUT,'geometry.json'),'w'),indent=2)

# ---------------- helpers ----------------
_c={}
def text_path(text, font_file, size):
    if font_file not in _c:
        f=TTFont(FONTS+font_file)
        _c[font_file]=(f.getBestCmap(), f.getGlyphSet(), f['hmtx'], f['head'].unitsPerEm)
    cmap,gs,hmtx,upem=_c[font_file]
    sc=size/upem; x=0.0; ds=[]
    for ch in text:
        gn=cmap.get(ord(ch))
        if gn is None:
            x+=size*0.28; continue
        pen=SVGPathPen(gs)
        tpen=TransformPen(pen, Transform().translate(x,0).scale(sc,-sc))
        gs[gn].draw(tpen)
        d=pen.getCommands()
        if d: ds.append(d)
        x+=hmtx[gn][0]*sc
    return ' '.join(ds)
def text_el(text,font,size,x,y,angle,fill,extra='',sx=1.0):
    d=text_path(text,font,size)
    sc=f' scale({sx},1)' if sx!=1.0 else ''
    return f'<g transform="translate({x} {y}) rotate({angle}){sc}"><path d="{d}" fill="{fill}" {extra}/></g>'
def lin(id,stops,x1=0,y1=0,x2=0,y2=1):
    s=''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)
    return f'<linearGradient id="{id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'
def rad(id,stops,cx='0.5',cy='0.5',r='0.5'):
    s=''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)
    return f'<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'

DEFS=(
 lin('shellV',[(0,'#5e6679',1),(0.12,'#363d4e',1),(0.42,'#202531',1),(0.76,'#171a24',1),(1,'#0c0e14',1)],0,0,0.32,1)
 +lin('winV',[(0,'#3d4254',1),(0.45,'#2c2f3b',1),(1,'#181a22',1)],0,0,0.85,1)
 +lin('plateV',[(0,'#383e4c',1),(1,'#1b1f28',1)],0,0,0,1)
 +lin('capV',[(0,'#858a9b',1),(0.5,'#4e5364',1),(1,'#1c1e28',1)],0,0,0.2,1)
 +lin('holeV',[(0,'#090b10',1),(1,'#363c4b',1)],0,0,0,1)
 +lin('gold',[(0,'#f6e8b7',1),(0.45,'#dcc684',1),(1,'#aa9048',1)],0,0,1,1)
 +lin('goldDark',[(0,'#cdb56f',1),(1,'#8f7434',1)],0,0,0,1)
 +lin('edgeHi',[(0,'#ffffff',0.55),(0.25,'#ffffff',0.14),(0.55,'#ffffff',0.02),(1,'#ffffff',0)],0,0,1,0.75)
 +lin('edgeMilky',[(0,'#cfd6e2',0.18),(0.5,'#cfd6e2',0.03),(1,'#cfd6e2',0.12)],0,0,0,1)
 +lin('sheen',[(0,'#dbe3f5',0.22),(0.35,'#dbe3f5',0.03),(0.7,'#ffffff',0.08),(1,'#ffffff',0)],0,0,1,0.55)
 +rad('softW',[(0,'#ffffff',0.20),(0.55,'#ffffff',0.04),(1,'#ffffff',0)])
 +rad('softB',[(0,'#bfcbe8',0.20),(0.5,'#bfcbe8',0.05),(1,'#bfcbe8',0)])
 +rad('softD',[(0,'#000000',0.6),(1,'#000000',0)])
 +'<clipPath id="shellClip"><rect x="0" y="0" width="928" height="586" rx="22"/></clipPath>'
 +'<clipPath id="winClip"><rect x="26" y="24" width="876" height="382" rx="15"/></clipPath>'
)

# ============================================================
# 1. STATIC SHELL (no labels, no hubs, no packs)
# ============================================================
s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 928 586"><defs>{DEFS}</defs>',
   '<g clip-path="url(#shellClip)">',
   '<rect x="0" y="0" width="928" height="586" fill="url(#shellV)"/>',
   '<path d="M0 0 H928 V120 C740 56 300 56 0 128 Z" fill="#b0b8ca" opacity="0.12"/>',
   '<path d="M0 586 V430 C280 472 620 472 928 430 V586 Z" fill="#000" opacity="0.32"/>',
   # window recess
   '<g clip-path="url(#winClip)">',
   '<rect x="26" y="24" width="876" height="382" fill="url(#winV)"/>',
   '<ellipse cx="270" cy="92" rx="430" ry="230" fill="url(#softW)" opacity="1.1"/>',
   '<ellipse cx="775" cy="290" rx="310" ry="200" fill="url(#softB)" opacity="0.7"/>',
   '<ellipse cx="500" cy="392" rx="500" ry="90" fill="url(#softD)" opacity="0.45"/>',
   '<path d="M36 360 C190 230 320 120 480 28 L585 28 C385 155 220 305 128 396 Z" fill="#c6d0e8" opacity="0.07"/>',
   '<path d="M620 24 L710 24 C660 130 556 276 448 406 L384 406 C516 264 586 132 620 24 Z" fill="#dfe7f7" opacity="0.04"/>',
   '<rect x="26" y="24" width="876" height="382" fill="url(#sheen)"/>',
   '<ellipse cx="815" cy="112" rx="150" ry="70" fill="url(#softW)" opacity="0.45"/>',
   '<ellipse cx="175" cy="62" rx="160" ry="62" fill="url(#softW)" opacity="0.55"/>',
   # subtle horizontal reflection streaks
   '<path d="M60 356 Q260 290 500 130" stroke="#e0e8f8" stroke-opacity="0.045" stroke-width="36" fill="none" stroke-linecap="round"/>',
   '<ellipse cx="710" cy="78" rx="180" ry="60" fill="#b9c5e2" opacity="0.05"/>',
   '<rect x="26" y="24" width="876" height="382" rx="15" fill="none" stroke="#000" stroke-opacity="0.38" stroke-width="12"/>',
   '</g>',
   # bottom mechanism
   '<rect x="0" y="404" width="928" height="182" fill="#1d202d"/>',
   '<rect x="0" y="404" width="928" height="182" fill="url(#shellV)" opacity="0.35"/>',
   '<path d="M0 403 H928" stroke="#7c8599" stroke-opacity="0.5" stroke-width="1.8"/>',
   '<path d="M0 406.5 H928" stroke="#04060a" stroke-opacity="0.85" stroke-width="2.4"/>',
   '<ellipse cx="464" cy="462" rx="420" ry="34" fill="#6a758c" opacity="0.08"/>',
   # molded trapezoid
   '<path d="M118 586 L148 462 Q152 446 174 446 H754 Q776 446 780 462 L810 586 Z" fill="url(#plateV)" stroke="#6b7388" stroke-opacity="0.5" stroke-width="1.6"/>',
   '<path d="M146 586 L172 478 Q175 464 192 464 H736 Q753 464 756 478 L782 586 Z" fill="#1d212b" stroke="#07090d" stroke-width="2.2"/>',
   # bridge + pressure pad
   '<rect x="250" y="432" width="428" height="26" rx="6" fill="#252b37" stroke="#727c92" stroke-opacity="0.5" stroke-width="1.3"/>',
   '<path d="M262 439 H666" stroke="#d8dfec" stroke-opacity="0.15" stroke-width="1"/>',
   '<rect x="356" y="428" width="216" height="34" rx="6" fill="#10131a" stroke="#5e687d" stroke-opacity="0.65" stroke-width="1.4"/>',
   '<rect x="404" y="450" width="120" height="38" rx="5" fill="#131720" stroke="#737d92" stroke-opacity="0.6" stroke-width="1.5"/>',
   '<rect x="412" y="456" width="104" height="26" rx="3" fill="#0a0c11" stroke="#3a4152" stroke-width="1"/>',
   '<rect x="482" y="460" width="10" height="12" rx="1.5" fill="#d5dce8" opacity="0.55"/>',
   '<rect x="468" y="474" width="9" height="5" rx="1" fill="#b9c1d0" opacity="0.32"/>',
   '<circle cx="393" cy="464" r="5.5" fill="#090b10"/><circle cx="535" cy="464" r="5.5" fill="#090b10"/>',
]
# ribs
for i in range(15):
    y=480+i*6.7
    s.append(f'<path d="M168 {y:.1f} H760" stroke="#cdd5e4" stroke-opacity="{0.12+0.03*(i%3):.2f}" stroke-width="1.1"/>')
    s.append(f'<path d="M168 {y+1.4:.1f} H760" stroke="#000" stroke-opacity="0.30" stroke-width="1.1"/>')
for x in range(204,740,46):
    s.append(f'<path d="M{x} 480 V554" stroke="#aeb7c6" stroke-opacity="0.025" stroke-width="1"/>')
# side rails/posts
s+=['<path d="M132 452 V586" stroke="#07090d" stroke-width="3"/>',
    '<path d="M136 452 V586" stroke="#d7deea" stroke-opacity="0.16" stroke-width="1.4"/>',
    '<path d="M796 452 V586" stroke="#07090d" stroke-width="3"/>',
    '<path d="M792 452 V586" stroke="#d7deea" stroke-opacity="0.16" stroke-width="1.4"/>',
    '<rect x="146" y="516" width="18" height="46" rx="3" fill="#11151c" stroke="#5e6779" stroke-width="1.2"/>',
    '<rect x="764" y="516" width="18" height="46" rx="3" fill="#11151c" stroke="#5e6779" stroke-width="1.2"/>',
    '<rect x="0" y="556" width="928" height="30" fill="#0b0d12"/>',
    '<path d="M0 555 H928" stroke="#8b94a7" stroke-opacity="0.42" stroke-width="1.5"/>',
    '<path d="M0 565 H928" stroke="#303644" stroke-width="1"/>']
# bottom slots
for x,y,w,h in [(170,561,50,15),(244,565,26,10),(302,561,40,14),(386,563,22,13),(472,562,44,14),(558,561,28,15),(624,563,46,13),(712,561,38,15)]:
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#0b0e13" stroke="#444c5e" stroke-width="1"/>')
# capstan holes
for cx,cy,r in [(91,511,33),(823,511,34)]:
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r+4}" fill="#161a22" stroke="#06080b" stroke-width="1.8"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#capV)" stroke="#07090d" stroke-width="2"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r-8}" fill="none" stroke="#d6dde9" stroke-opacity="0.2" stroke-width="1.5"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r-14}" fill="none" stroke="#07090d" stroke-opacity="0.5" stroke-width="1.4"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="#07090d"/>')
# irregular pads
for cx,cy,r in [(236,530,15),(318,531,12),(522,530,11),(606,529,14),(684,530,12)]:
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#holeV)" stroke="#4c5568" stroke-width="1.5"/>')
    s.append(f'<path d="M{cx-r*0.75} {cy-r*0.4} A{r*0.8} {r*0.8} 0 0 1 {cx+r*0.6} {cy-r*0.65}" stroke="#dce2ec" stroke-opacity="0.2" stroke-width="1.2" fill="none"/>')
# rim, top lip, window frame
s+=['<rect x="3" y="3" width="922" height="580" rx="20" fill="none" stroke="url(#edgeHi)" stroke-width="3.6"/>',
    '<rect x="8" y="8" width="912" height="570" rx="17" fill="none" stroke="#000" stroke-opacity="0.58" stroke-width="3.6"/>',
    '<rect x="13" y="13" width="902" height="560" rx="14" fill="none" stroke="#a3abb9" stroke-opacity="0.10" stroke-width="1.4"/>',
    '<path d="M26 112 Q32 36 104 27" stroke="#ffffff" stroke-opacity="0.48" stroke-width="3.2" fill="none" stroke-linecap="round"/>',
    '<path d="M910 94 Q906 34 856 26" stroke="#ffffff" stroke-opacity="0.28" stroke-width="2.4" fill="none" stroke-linecap="round"/>',
    '<path d="M20 492 Q30 560 104 571" stroke="#ffffff" stroke-opacity="0.20" stroke-width="2.4" fill="none"/>',
    '<path d="M906 502 Q898 558 848 571" stroke="#ffffff" stroke-opacity="0.18" stroke-width="2" fill="none"/>',
    '<rect x="4" y="22" width="18" height="542" rx="9" fill="url(#edgeMilky)"/>',
    '<rect x="906" y="22" width="18" height="542" rx="9" fill="url(#edgeMilky)"/>',
    '<rect x="30" y="3" width="868" height="10" rx="5" fill="#d8dde8" opacity="0.12"/>',
    '<rect x="0" y="0" width="928" height="15" fill="#0d0f14"/>']
for x,w in [(70,112),(140,46),(680,50),(736,118)]:
    s.append(f'<rect x="{x}" y="3" width="{w}" height="8" rx="2" fill="#2b2e38" stroke="#5d6578" stroke-width="0.8"/>')
for x in list(range(100,200,9))+list(range(744,840,9)):
    s.append(f'<rect x="{x}" y="2" width="4" height="4" rx="1" fill="#c7cfdd" opacity="0.2"/>')
s+=['<rect x="26" y="24" width="876" height="382" rx="15" fill="none" stroke="#07090d" stroke-opacity="0.8" stroke-width="2.8"/>',
    '<rect x="29" y="27" width="870" height="376" rx="13" fill="none" stroke="#c3ccdf" stroke-opacity="0.26" stroke-width="1.2"/>',
    '<path d="M35 200 H893" stroke="#06080c" stroke-opacity="0.5" stroke-width="1.5"/>',
    '<path d="M35 201.5 H893" stroke="#c6cfe0" stroke-opacity="0.12" stroke-width="1"/>']
# corner screws
def screw(cx,cy,r):
    return (f'<g><circle cx="{cx}" cy="{cy}" r="{r+8}" fill="#191d26" stroke="#07090d" stroke-width="1.6"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r+8}" fill="none" stroke="#b7c0d0" stroke-opacity="0.16" stroke-width="1"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0a0c11" stroke="#3e4658" stroke-width="1.6"/>'
            f'<path d="M{cx-r*0.85} {cy-r*0.35} A{r} {r} 0 0 1 {cx-r*0.15} {cy-r*0.85}" stroke="#d6dde8" stroke-opacity="0.22" stroke-width="1.4" fill="none"/>'
            f'<path d="M{cx-r*0.45} {cy} H{cx+r*0.45} M{cx} {cy-r*0.45} V{cy+r*0.45}" stroke="#000" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M{cx-r*0.45} {cy-1} H{cx+r*0.45}" stroke="#8891a2" stroke-opacity="0.28" stroke-width="1"/></g>')
for cx,cy,r in [(44,32,14),(884,32,14),(44,556,15),(884,556,15)]:
    s.append(screw(cx,cy,r))
# subtle edge wear & dust
random.seed(51)
for i in range(40):
    if random.random()<0.6:
        x=random.randint(8,20) if random.random()<0.5 else random.randint(904,918); y=random.randint(18,568)
    else:
        x=random.randint(20,908); y=random.choice([random.randint(8,18),random.randint(568,578)])
    ln=random.uniform(4,24); a=random.uniform(-0.6,0.6)
    s.append(f'<path d="M{x:.1f} {y:.1f} L{x+ln*math.cos(a):.1f} {y+ln*math.sin(a):.1f}" stroke="#e6ecf7" stroke-opacity="{random.uniform(0.03,0.08):.2f}" stroke-width="{random.uniform(0.4,0.9):.1f}"/>')
for i in range(18):
    x=random.uniform(10,918); y=random.choice([random.uniform(10,22),random.uniform(560,578)])
    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{random.uniform(0.3,0.8):.1f}" fill="#fff" opacity="{random.uniform(0.05,0.14):.2f}"/>')
s+=['</g>','</svg>']
open(os.path.join(OUT,'layers','shell.svg'),'w').write('\n'.join(s))

# ============================================================
# 2. LABELS / GLASS OVERLAY
# ============================================================
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 928 586"><defs>{DEFS}'
   +'<radialGradient id="flare" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fff" stop-opacity="0.2"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.04"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>',
   '<g clip-path="url(#winClip)">',
   '<ellipse cx="330" cy="58" rx="320" ry="95" fill="url(#flare)" opacity="0.7"/>',
   '<ellipse cx="820" cy="140" rx="130" ry="95" fill="url(#flare)" opacity="0.4"/>',
   '<ellipse cx="430" cy="170" rx="430" ry="170" fill="#000" opacity="0.07"/>',
   '<path d="M30 110 C240 40 420 30 650 40" stroke="#dfe8ff" stroke-opacity="0.05" stroke-width="22" fill="none"/>',
   '</g>']
# CDing-II
cd=text_path('CDing-II','Arial Bold Italic.ttf',52.3)
o.append(f'<g transform="translate(72 269) rotate(-43)"><path d="{cd}" fill="#0b0c10" opacity="0.45" transform="translate(0.9 1.4)"/><path d="{cd}" fill="#d9dbe1"/></g>')
# gold rope
x1,y1,x2,y2=100,300,358,40
L=math.hypot(x2-x1,y2-y1); ux=(x2-x1)/L; uy=(y2-y1)/L
o.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#2b2310" stroke-opacity="0.85" stroke-width="11.5" stroke-linecap="round"/>')
o.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="url(#goldDark)" stroke-width="8.8" stroke-linecap="round"/>')
n=72; ang=math.degrees(math.atan2(uy,ux))+90
for i in range(n):
    t=(i+0.5)/n; cx=x1+ux*L*t; cy=y1+uy*L*t
    col='#f6e8b7' if i%2==0 else '#c2a45a'
    o.append(f'<path d="M-3.8 -6.8 L0.4 -6.8 L3.8 6.8 L-0.4 6.8 Z" fill="{col}" transform="translate({cx:.1f} {cy:.1f}) rotate({ang:.1f})"/>')
# taglines
o.append(text_el('HIGH POSITION','Arial Narrow Bold.ttf',21,300,150,-38,'#cfd3db','stroke="#0a0b0e" stroke-opacity="0.3" stroke-width="0.5"'))
o.append(text_el('IEC I/TYPE I','Arial Narrow Bold.ttf',21,306,168,-38,'#cfd3db','stroke="#0a0b0e" stroke-opacity="0.3" stroke-width="0.5"'))
# gold bars
for cx in [600,638,676]:
    o.append(f'<g transform="translate({cx} 74) rotate(-38)"><path d="M-7 -34 H7 L5 34 H-9 Z" fill="url(#gold)"/></g>')
# precision tagline
o.append(text_el('HIGH PRECISION','Arial Narrow Bold Italic.ttf',15,703,133,-38,'#cfd3db'))
o.append(text_el('CASSETTE MECHANISM','Arial Narrow Bold Italic.ttf',15,711,153,-38,'#cfd3db'))
# TDK emblem + text
o.append('''<g transform="translate(780 131) rotate(-38)">
 <path d="M0 -20 Q6 -20 10 -15 L15 -7 Q18 -2 15 4 L10 14 Q6 20 0 20 Q-6 20 -10 14 L-15 4 Q-18 -2 -15 -7 L-10 -15 Q-6 -20 0 -20 Z" fill="#d9dbe1"/>
 <path d="M-9 -11 L-4 -14 L-6 -7 Z M3 -16 L9 -11 L5 -8 Z M-2 -3 L5 -1 L-1 2 L-5 -1 Z M6 4 L11 2 L8 7 Z M-7 4 L-3 8 L-8 9 Z" fill="#1c1e25"/>
</g>''')
o.append(text_el('TDK','Arial Bold Italic.ttf',35,798,132,-38,'#d9dbe1','stroke="#0b0c10" stroke-opacity="0.22" stroke-width="0.4"'))
# 90
d90=text_path('90','Georgia Bold Italic.ttf',132)
o.append(f'<g transform="translate(766 303) rotate(-8) scale(0.52,1)"><path d="{d90}" fill="#2a210c" opacity="0.6" transform="translate(2 2)"/><path d="{d90}" fill="url(#gold)"/></g>')
# A:
o.append(text_el('A:','Arial Bold.ttf',40,120,415,0,'#d9dbe1'))
o.append('<path d="M78 410 L110 350" stroke="url(#gold)" stroke-width="6.6" stroke-linecap="round"/>')
# subtle scuffs / grime / dust over window & print
random.seed(41)
for i in range(14):
    x=random.uniform(60,870); y=random.uniform(50,390)
    rx=random.uniform(14,50); ry=random.uniform(4,16)
    o.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#aab6cd" opacity="{random.uniform(0.02,0.055):.3f}" transform="rotate({random.uniform(-35,35):.1f} {x:.1f} {y:.1f})"/>')
for i in range(50):
    x=random.uniform(30,900); y=random.uniform(30,402)
    ln=random.uniform(4,28); a=random.uniform(-0.9,0.9)
    o.append(f'<path d="M{x:.1f} {y:.1f} l{ln*math.cos(a):.1f} {ln*math.sin(a):.1f}" stroke="#dfe6f3" stroke-opacity="{random.uniform(0.03,0.09):.2f}" stroke-width="{random.uniform(0.3,0.8):.1f}"/>')
for i in range(34):
    x=random.uniform(30,900); y=random.uniform(30,400)
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{random.uniform(0.3,0.9):.1f}" fill="#fff" opacity="{random.uniform(0.05,0.15):.2f}"/>')
# wear & dust over print
random.seed(77)
for i in range(30):
    x=random.uniform(40,890); y=random.uniform(30,402)
    ln=random.uniform(5,28); a=random.uniform(-0.8,0.8)
    o.append(f'<path d="M{x:.1f} {y:.1f} l{ln*math.cos(a):.1f} {ln*math.sin(a):.1f}" stroke="#e7edf8" stroke-opacity="{random.uniform(0.025,0.07):.2f}" stroke-width="{random.uniform(0.4,0.8):.1f}"/>')
for i in range(22):
    x=random.uniform(40,890); y=random.uniform(30,400)
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{random.uniform(0.35,0.9):.1f}" fill="#fff" opacity="{random.uniform(0.03,0.1):.2f}"/>')
o.append('</svg>')
open(os.path.join(OUT,'layers','labels.svg'),'w').write('\n'.join(o))

# ============================================================
# 3. TAPE PACK SVG
# ============================================================
p=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><defs>',
   rad('packBg',[(0,'#30323d',1),(0.5,'#21232c',1),(1,'#0e0f15',1)],'0.44','0.4','0.75'),
   lin('packSheen',[(0,'#d6def0',0.13),(0.4,'#d6def0',0.02),(1,'#d6def0',0)],0,0,1,1),
   '</defs>',
   '<circle cx="100" cy="100" r="100" fill="url(#packBg)"/>']
random.seed(5)
for i in range(36):
    rr=97-i*2.5
    op=0.045+0.035*random.random()
    col='#ffffff' if i%2 else '#000000'
    p.append(f'<circle cx="100" cy="100" r="{rr:.1f}" fill="none" stroke="{col}" stroke-opacity="{op:.3f}" stroke-width="0.6"/>')
p+=['<circle cx="100" cy="100" r="100" fill="url(#packSheen)"/>',
    '<path d="M14 66 A94 94 0 0 1 76 10" fill="none" stroke="#ffffff" stroke-opacity="0.16" stroke-width="7" stroke-linecap="round"/>',
    '<path d="M188 78 A94 94 0 0 1 144 170" fill="none" stroke="#000000" stroke-opacity="0.34" stroke-width="10" stroke-linecap="round"/>',
    '<path d="M30 190 A96 96 0 0 0 86 197" fill="none" stroke="#ffffff" stroke-opacity="0.05" stroke-width="4" stroke-linecap="round"/>',
    '<circle cx="100" cy="100" r="99.4" fill="none" stroke="#000000" stroke-opacity="0.5" stroke-width="1.2"/>',
    '<circle cx="100" cy="100" r="97.4" fill="none" stroke="#ffffff" stroke-opacity="0.08" stroke-width="0.9"/>',
    '</svg>']
open(os.path.join(OUT,'pack.svg'),'w').write('\n'.join(p))

# ============================================================
# 4. HUB SVG (rotation-invariant) + HUB LIGHT (static)
# ============================================================
hub='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
<defs>
<radialGradient id="core" cx="0.5" cy="0.5" r="0.55"><stop offset="0" stop-color="#c4c4c4"/><stop offset="0.7" stop-color="#a6a8ad"/><stop offset="1" stop-color="#858890"/></radialGradient>
<radialGradient id="hole" cx="0.5" cy="0.5" r="0.55"><stop offset="0" stop-color="#b6b4b6"/><stop offset="0.7" stop-color="#999a9f"/><stop offset="1" stop-color="#7c7d84"/></radialGradient>
</defs>
<circle cx="100" cy="100" r="99" fill="#6d7689" fill-opacity="0.6"/>
<circle cx="100" cy="100" r="99" fill="none" stroke="#080a0f" stroke-opacity="0.55" stroke-width="2.2"/>
<circle cx="100" cy="100" r="93" fill="none" stroke="#e7edf7" stroke-opacity="0.18" stroke-width="1.2"/>
'''
for a in [16,136,256]:
    hub+=f'<path d="M100 100 m-89 0 a89 89 0 0 1 25 -68" stroke="#07090d" stroke-opacity="0.45" stroke-width="4.4" fill="none" transform="rotate({a} 100 100)"/>'
    hub+=f'<path d="M100 100 m-84 0 a84 84 0 0 1 23 -63" stroke="#edf1f9" stroke-opacity="0.18" stroke-width="1.3" fill="none" transform="rotate({a} 100 100)"/>'
hub+='''
<circle cx="100" cy="100" r="80" fill="#343943" stroke="#090b10" stroke-width="1.8"/>
<circle cx="100" cy="100" r="78" fill="none" stroke="#9aa1b0" stroke-width="4"/>
<circle cx="100" cy="100" r="75.6" fill="none" stroke="#dee3ec" stroke-opacity="0.18" stroke-width="1"/>
<circle cx="100" cy="100" r="73" fill="#3d4352" stroke="#11131a" stroke-width="1.5"/>
<circle cx="100" cy="100" r="71" fill="url(#core)"/>
<circle cx="100" cy="100" r="71" fill="none" stroke="#4a4d56" stroke-opacity="0.45" stroke-width="1.2"/>
<circle cx="100" cy="100" r="45" fill="#7d808b" stroke="#565a65" stroke-width="1.5"/>
'''
for i in range(6):
    ang=i*60
    hub+=f'<g transform="rotate({ang} 100 100)">'
    hub+='<path d="M88 33 Q100 27 112 33 L111 57 Q100 52 89 57 Z" fill="#bdbcb8" stroke="#83858d" stroke-opacity="0.45" stroke-width="1.1"/>'
    hub+='<path d="M92 98 L100 71 L108 98 L100 94 Z" fill="#a3a4a9" stroke="#80828a" stroke-opacity="0.3" stroke-width="0.9"/>'
    hub+='</g>'
hub+='''
<circle cx="100" cy="100" r="41" fill="url(#hole)" stroke="#45474f" stroke-opacity="0.75" stroke-width="2.1"/>
<circle cx="100" cy="100" r="41" fill="none" stroke="#f4f5f8" stroke-opacity="0.14" stroke-width="1"/>
<circle cx="100" cy="100" r="25" fill="none" stroke="#7a7c84" stroke-opacity="0.26" stroke-width="1"/>
<circle cx="100" cy="100" r="11" fill="none" stroke="#6e7078" stroke-opacity="0.22" stroke-width="1"/>
</svg>'''
open(os.path.join(OUT,'hub.svg'),'w').write(hub)
light='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
<defs>
<radialGradient id="spec" cx="0.34" cy="0.28" r="0.62"><stop offset="0" stop-color="#ffffff" stop-opacity="0.16"/><stop offset="0.4" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
<linearGradient id="shade" x1="0.2" y1="0.1" x2="0.85" y2="0.95"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="0.62" stop-color="#000" stop-opacity="0.04"/><stop offset="1" stop-color="#000" stop-opacity="0.26"/></linearGradient>
</defs>
<circle cx="100" cy="100" r="99" fill="url(#spec)"/>
<circle cx="100" cy="100" r="99" fill="url(#shade)"/>
<path d="M24 146 A89 89 0 0 0 100 192" stroke="#000" stroke-opacity="0.28" stroke-width="6" fill="none" stroke-linecap="round"/>
<path d="M22 82 A86 86 0 0 1 72 18" stroke="#ffffff" stroke-opacity="0.2" stroke-width="3" fill="none" stroke-linecap="round"/>
<path d="M64 56 A72 72 0 0 1 96 34" stroke="#ffffff" stroke-opacity="0.12" stroke-width="2" fill="none" stroke-linecap="round"/>
<circle cx="100" cy="100" r="99" fill="none" stroke="#ffffff" stroke-opacity="0.08" stroke-width="1"/>
</svg>'''
open(os.path.join(OUT,'hub_light.svg'),'w').write(light)
print('authored TDK assets')
