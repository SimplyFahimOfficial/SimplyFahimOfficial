"""Regenerates the profile SVGs. Optional maintenance tool; nothing runs it automatically.

Run from a scratch folder containing: QuantumMPV/ and Fern-wallet/ (clones), lu/ (lucide-static),
si/ (simple-icons), Inter.ttf and Newsreader.ttf (google/fonts, variable). Needs: pip install fonttools pillow
    python path/to/profile/build.py
"""
import base64, io, math, pathlib, re
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image

OUT = pathlib.Path(__file__).parent
VIOLET = '#6A4DC4'
THEMES = dict(dark=dict(ink='#ECE7DE', on='#151518', mute='#9C97A3', acc='#B4A0F7'),
              light=dict(ink='#1A1A1F', on='#F6F2EA', mute='#5B5763', acc=VIOLET))

def load(file, wght, opsz):
    return instantiateVariableFont(TTFont(file), {'wght': wght, 'opsz': opsz})
SERIF = load('Newsreader.ttf', 500, 72)
SANS = {w: load('Inter.ttf', w, 24) for w in (500, 600, 700)}

def text(s, size, x, y, fill, font):
    gs = font.getGlyphSet(); cmap = font.getBestCmap(); k = size / font['head'].unitsPerEm
    pos, paths = 0, []
    for ch in s:
        g = cmap[ord(ch)]; pen = SVGPathPen(gs, lambda v: f'{v:.0f}'); gs[g].draw(pen)
        if pen.getCommands():
            paths.append(f'<path transform="translate({pos} 0)" d="{pen.getCommands()}"/>')
        pos += gs[g].width
    return f'<g fill="{fill}" transform="translate({x} {y}) scale({k:.5f} {-k:.5f})">{"".join(paths)}</g>', pos * k

def save(name, w, h, title, body, css=''):
    if css:
        css = f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>{css}{body}</svg>\n')

def icon(path, x, y, size, fill=None, stroke=None):
    src = pathlib.Path(path).read_text()
    inner = re.sub(r'<title>.*?</title>', '', re.search(r'<svg[^>]*>(.*)</svg>', src, re.S)[1], flags=re.S)
    attr = f'fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"' if stroke else f'fill="{fill}"'
    return f'<g transform="translate({x} {y}) scale({size/24:.4f})" {attr}>{" ".join(inner.split())}</g>'

# Motion rule: only opacity and one-off line drawing. Nothing slides, so nothing can come apart.

# --- header: serif wordmark beside the skeletal formula of caffeine (1,3,7-trimethylxanthine) ---
U, CX, CY = 54, 645, 132
ATOMS = dict(C6=(0, -1), C5=(.866, -.5), C4=(.866, .5), N3=(0, 1), C2=(-.866, .5), N1=(-.866, -.5),
             N7=(1.817, -.809), C8=(2.405, 0), N9=(1.817, .809), O6=(0, -2), O2=(-1.732, 1),
             M1=(-1.732, -1), M3=(0, 2), M7=(2.126, -1.76))
BONDS = 'C6-C5 C5=C4 C4-N3 N3-C2 C2-N1 N1-C6 C5-N7 N7-C8 C8=N9 N9-C4 C6=O6 C2=O2 N1-M1 N3-M3 N7-M7'.split()

def point(name):
    x, y = ATOMS[name]
    return CX + x * U, CY + y * U

def bond(a, b, offset=0.0, inset=0.0):
    (x1, y1), (x2, y2) = point(a), point(b)
    length = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / length, (y2 - y1) / length
    start = (13 if a[0] in 'NO' else 0) + inset; end = (13 if b[0] in 'NO' else 0) + inset
    return (f'M{x1+ux*start-uy*offset:.1f} {y1+uy*start+ux*offset:.1f}'
            f'L{x2-ux*end-uy*offset:.1f} {y2-uy*end+ux*offset:.1f}')

for mode, c in THEMES.items():
    lines = []
    for b in BONDS:
        double = '=' in b
        a, z = re.split('[-=]', b)
        if double and z[0] == 'O':      # exocyclic C=O: two symmetric lines
            lines += [bond(a, z, 4.5), bond(a, z, -4.5)]
        elif double:                    # ring double bond: second line sits inside the ring
            lines += [bond(a, z), bond(a, z, 9, 9)]
        else:
            lines.append(bond(a, z))
    drawing = ''.join(f'<path class="d" style="animation-delay:{i*.05:.2f}s" d="{d}" pathLength="1"/>' for i, d in enumerate(lines))
    labels = ''
    for name in ('N1', 'N3', 'N7', 'N9', 'O6', 'O2'):
        x, y = point(name); letter = name[0]
        width = text(letter, 21, 0, 0, '#000', SANS[600])[1]
        labels += text(letter, 21, f'{x-width/2:.1f}', f'{y+7.6:.1f}', c['acc'] if letter == 'N' else c['ink'], SANS[600])[0]
    name_svg, name_w = text('Fahim', 156, 4, 168, c['ink'], SERIF)
    body = (name_svg + f'<rect x="10" y="204" width="72" height="5" rx="2.5" fill="{c["acc"]}"/>'
            + f'<circle class="p" cx="{point("N7")[0]:.1f}" cy="{point("N7")[1]:.1f}" r="19" fill="{c["acc"]}" opacity=".16"/>'
            + f'<g fill="none" stroke="{c["ink"]}" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="1">{drawing}</g>'
            + f'<g class="a">{labels}</g>')
    css = ('.d{animation:d .7s ease-out backwards}@keyframes d{from{stroke-dashoffset:1;opacity:0}1%{opacity:1}}'
           '.a{animation:a .6s ease-out .8s backwards}@keyframes a{from{opacity:0}}'
           '.p{animation:p 4s ease-in-out infinite}@keyframes p{50%{opacity:.34}}')
    save(f'header-{mode}.svg', 800, 260, 'Fahim, with the structural formula of caffeine', body, css)

# --- buttons: pills; the primary one is solid ink, so it inverts with the theme ---
def button(name, label, glyph, bg, fg, border):
    tw = text(label, 17, 0, 0, fg, SANS[600])[1]
    w = round(tw + 72)
    body = (f'<rect x="1" y="5" width="{w-2}" height="44" rx="22" fill="{bg}" stroke="{border}" stroke-width="1.5"/>'
            + icon(f'lu/package/icons/{glyph}.svg', 24, 18, 18, stroke=fg) + text(label, 17, 50, 33, fg, SANS[600])[0])
    save(name, w, 54, label, body)
for mode, c in THEMES.items():
    button(f'button-portfolio-{mode}.svg', 'Portfolio website', 'arrow-up-right', c['ink'], c['on'], c['ink'])
    button(f'button-contact-{mode}.svg', 'Contact me', 'mail', 'none', c['ink'], c['mute'])
button('button-support.svg', 'Support my work', 'heart', VIOLET, '#FFFFFF', VIOLET)

# --- project banners: one left-aligned skeleton, each app's own colours and motif ---
def data_uri(img):
    buf = io.BytesIO(); img.quantize(128, method=Image.Quantize.FASTOCTREE).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def banner(name, title, bg, edge, mute, accent, lockup, tagline, motif):
    body = (f'<clipPath id="c"><rect x="1" y="1" width="798" height="248" rx="24"/></clipPath>'
            f'<rect x="1" y="1" width="798" height="248" rx="24" fill="{bg}"/><g clip-path="url(#c)">{motif}</g>'
            f'<rect x="1" y="1" width="798" height="248" rx="24" fill="none" stroke="{edge}" stroke-width="1.5"/>{lockup}'
            + text(tagline, 34, 44, 209, mute, SANS[500])[0]
            + icon('lu/package/icons/arrow-up-right.svg', 730, 32, 40, stroke=accent))
    css = '.p{animation:p 5s ease-in-out infinite}@keyframes p{50%{opacity:.45}}'
    save(name, 800, 250, title, body, css)

logo = data_uri(Image.open('QuantumMPV/docs/quantummpv-logo-rounded.png').convert('RGBA').resize((256, 256), Image.LANCZOS))
for mode, bg, fg, mute, violet, edge in (('dark', '#0C0A11', '#FFFFFF', '#B9B3C9', '#8B4DF6', '#2A2438'),
                                         ('light', '#FAF8FF', '#09070D', '#57506A', '#6D22E6', '#E2DCF0')):
    lockup = f'<image href="{logo}" x="44" y="40" width="112" height="112"/>' + text('QuantumMPV', 56, 180, 116, fg, SANS[700])[0]
    rings = ''.join(f'<circle cx="760" cy="250" r="{r}" fill="none" stroke="{violet}" stroke-width="2" opacity="{o}"/>'
                    for r, o in ((62, .5), (100, .32), (138, .2), (176, .11)))
    motif = f'<g class="p">{rings}</g><circle cx="716" cy="206" r="11" fill="#FF5F05"/>'
    banner(f'quantummpv-{mode}.svg', 'QuantumMPV: video and music player', bg, edge, mute, violet, lockup, 'Video and music player', motif)

LEAF = 'M0 0C30-34 30-84 0-118C-30-84-30-34 0 0Z'
for mode, bg, mute, leaf, edge in (('dark', '#072019', '#A9D9C9', '#5DEDA9', '#15473A'),
                                   ('light', '#F4FBF8', '#2F5E50', '#0B6E54', '#D0E9DF')):
    mark = Image.open(f'Fern-wallet/docs/branding/wordmark-{mode}.png').convert('RGBA')
    mark = mark.crop(mark.getbbox())
    mw = round(112 * mark.width / mark.height)
    lockup = f'<image href="{data_uri(mark.resize((mw*2, 224), Image.LANCZOS))}" x="44" y="40" width="{mw}" height="112"/>'
    motif = '<g class="p">' + ''.join(f'<path transform="translate(716 268) rotate({a}) scale({s})" d="{LEAF}" fill="{leaf}" opacity="{o}"/>'
                                     for a, s, o in ((-62, .9, .12), (-31, 1.15, .2), (0, 1.35, .28), (31, 1.15, .2), (62, .9, .12))) + '</g>'
    banner(f'fern-wallet-{mode}.svg', 'Fern Wallet: offline money manager', bg, edge, mute, leaf, lockup, 'Offline money manager', motif)

# --- toolkit: each icon and label is one image, so wrapping never separates them ---
for slug, label in (('kotlin', 'Kotlin'), ('jetpackcompose', 'Jetpack Compose'), ('materialdesign', 'Material Design'),
                    ('android', 'Android'), ('gradle', 'Gradle'), ('git', 'Git')):
    for mode, c in THEMES.items():
        tw = text(label, 15, 0, 0, c['ink'], SANS[500])[1]
        w = round(tw + 42)
        body = (f'<rect x=".75" y="3.75" width="{w-1.5}" height="30.5" rx="15.25" fill="none" stroke="{c["mute"]}" stroke-opacity=".45" stroke-width="1.5"/>'
                + icon(f'si/package/icons/{slug}.svg', 12, 11, 16, fill=c['acc']) + text(label, 15, 33, 24.5, c['ink'], SANS[500])[0])
        save(f'tool-{slug}-{mode}.svg', w, 38, label, body)

# --- support: a flask on a bench line, bubbles rising inside it ---
FLASK = 'M372 30V68L332 132Q326 144 340 144H460Q474 144 468 132L428 68V30'
for mode, c in THEMES.items():
    body = (f'<clipPath id="c"><path d="{FLASK}Z"/></clipPath>'
            f'<path d="M4 145H796" stroke="{c["mute"]}" stroke-width="1.5" opacity=".45"/>'
            f'<g clip-path="url(#c)"><path d="M300 102Q350 92 400 102T500 102V150H300Z" fill="{c["acc"]}" opacity=".35"/>'
            + ''.join(f'<circle class="b" style="animation-delay:{d}s" cx="{x}" cy="{y}" r="{r}" fill="{c["acc"]}"/>'
                      for x, y, r, d in ((378, 126, 5, 0), (405, 118, 3.5, -1.1), (424, 130, 4, -2.2), (394, 80, 4, -.6), (408, 56, 3, -1.7)))
            + f'</g><path d="{FLASK}M362 30H438" fill="none" stroke="{c["ink"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    css = '.b{animation:b 3.2s ease-in-out infinite}@keyframes b{0%,100%{opacity:.15}50%{opacity:1}}'
    save(f'support-{mode}.svg', 800, 160, 'A laboratory flask', body, css)
