"""Regenerates the profile SVGs. Optional maintenance tool; nothing runs it automatically.

Run from a scratch folder containing: QuantumMPV/ and Fern-wallet/ (clones), lu/ (lucide-static),
si/ (simple-icons), Inter.ttf (google/fonts, variable). Needs: pip install fonttools pillow
    python path/to/profile/build.py
"""
import base64, io, math, pathlib, re
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image

OUT = pathlib.Path(__file__).parent
VIOLET, SOFT = '#4B2FA6', '#9D84F5'
# One dark palette for both GitHub themes: the artwork is meant to read as dark objects on either page.
C = dict(bg='#08070C', fg='#EEE9E0', mute='#8E8999', line='#24212E', acc=SOFT, glow=.13)
EASE = 'cubic-bezier(.2,.8,.2,1)'

fonts = {w: instantiateVariableFont(TTFont('Inter.ttf'), {'wght': w, 'opsz': 24}) for w in (500, 600, 700)}

def text(s, size, x, y, fill, w=600, anchor='start'):
    f = fonts[w]; gs = f.getGlyphSet(); cmap = f.getBestCmap(); k = size / f['head'].unitsPerEm
    pos, paths = 0, []
    for ch in s:
        g = cmap[ord(ch)]; pen = SVGPathPen(gs, lambda v: f'{v:.0f}'); gs[g].draw(pen)
        if pen.getCommands():
            paths.append(f'<path transform="translate({pos} 0)" d="{pen.getCommands()}"/>')
        pos += gs[g].width
    width = pos * k
    x -= {'start': 0, 'middle': width / 2, 'end': width}[anchor]
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})">{"".join(paths)}</g>', width

def save(name, w, h, title, body, css=''):
    if css:
        css = f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>{css}{body}</svg>\n')

def icon(path, x, y, size, fill=None, stroke=None):
    src = pathlib.Path(path).read_text()
    inner = re.sub(r'<title>.*?</title>', '', re.search(r'<svg[^>]*>(.*)</svg>', src, re.S)[1], flags=re.S)
    attr = f'fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"' if stroke else f'fill="{fill}"'
    return f'<g transform="translate({x} {y}) scale({size/24:.4f})" {attr}>{" ".join(inner.split())}</g>'

# Shared surface: rounded panel, one soft glow from the top, hairline border.
# Shared surface: near-black, one low glow, and a hairline that catches light along the top edge.
def panel(w, h, bg, line, glow, strength):
    return (f'<defs><radialGradient id="g" cx=".5" cy="0" r=".85"><stop offset="0" stop-color="{glow}" stop-opacity="{strength}"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{glow}" stop-opacity=".7"/>'
            f'<stop offset=".45" stop-color="{line}"/><stop offset="1" stop-color="{line}"/></linearGradient></defs>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28" fill="{bg}"/>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28" fill="url(#g)" stroke="url(#e)" stroke-width="1.5"/>')

def orbit(cx, cy, rx, ry):
    return f'M{cx-rx} {cy}a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0'

# A zero-length dash travels along the path: an electron without JavaScript.
def electron(cls, d, colour, size, rest):
    return f'<path class="{cls}" d="{d}" pathLength="1000" fill="none" stroke="{colour}" stroke-width="{size}" stroke-linecap="round" stroke-dasharray="0.1 999.9" stroke-dashoffset="{-rest}"/>'
def travel(cls, rest, seconds):
    return f'.{cls}{{animation:{cls} {seconds}s linear infinite}}@keyframes {cls}{{from{{stroke-dashoffset:{-rest}}}to{{stroke-dashoffset:{-rest-1000}}}}}'

# --- header: flat-topped letters on one baseline, spaced by eye; H's crossbar is a double bond ---
LETTERS = [  # (x offset, path), 120 units tall
    (0, 'M0 0H68V17H17V52H58V69H17V120H0Z'),
    (80, 'M0 120L51 0H71L122 120H103.5L91.6 92H30.4L18.5 120ZM61 20L84.8 76H37.2Z'),
    (220, 'M0 0H17V120H0ZM73 0H90V120H73Z'),
    (350, 'M0 0H17V120H0Z'),
    (407, 'M0 0H20L56 58L92 0H112V120H95V28L61 82H51L17 28V120H0Z')]
for c in [C]:
    ring = orbit(400, 130, 362, 110)
    letters = ''.join(f'<g transform="translate({140.5+x} 70)"><path class="l" fill-rule="evenodd" style="animation-delay:{i*.09:.2f}s" fill="url(#i)" d="{d}"/></g>' for i, (x, d) in enumerate(LETTERS))
    bonds = ''.join(f'<rect class="b" x="377.5" y="{y}" width="56" height="9" fill="{c["acc"]}"/>' for y in (115, 136))
    body = (panel(800, 260, c['bg'], c['line'], c['acc'], c['glow'])
            + '<defs><linearGradient id="i" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBF8F2"/><stop offset="1" stop-color="#BDB5A8"/></linearGradient></defs>'
            + f'<g transform="rotate(-6 400 130)"><path class="r" d="{ring}" pathLength="1000" fill="none" stroke="{c["line"]}" stroke-width="1.5" stroke-dasharray="1000"/>'
            + electron('e', ring, c['acc'], 13, 390) + electron('f', ring, c['mute'], 6, 890) + '</g>' + letters + bonds)
    css = (f'.l{{animation:in .9s {EASE} backwards}}@keyframes in{{from{{opacity:.25;transform:translateY(14px)}}}}'
           f'.b{{transform-box:fill-box;transform-origin:center;animation:b .7s {EASE} .6s backwards}}@keyframes b{{from{{transform:scaleX(0)}}}}'
           f'.r{{animation:r 2s {EASE} backwards}}@keyframes r{{from{{stroke-dashoffset:1000}}}}'
           + travel('e', 390, 16) + travel('f', 890, 16))
    save('header.svg', 800, 260, 'Fahim', body, css)

# --- buttons: 2 x 124 and 4 x 60 wide, so each row stays side by side on a 320px phone ---
def button(name, label, short, glyph, bg, fg, border):
    tw = text(short, 14, 0, 0, fg)[1]
    x = (124 - (15 + 7 + tw)) / 2
    body = (f'<rect x="1" y="3" width="122" height="40" rx="20" fill="{bg}" stroke="{border}" stroke-width="1.5"/>'
            + icon(f'lu/package/icons/{glyph}.svg', round(x, 1), 15.5, 15, stroke=fg) + text(short, 14, round(x + 22, 1), 28, fg)[0])
    save(name, 124, 46, label, body)
button('button-portfolio.svg', 'Portfolio website', 'Portfolio', 'globe', VIOLET, '#FFFFFF', '#6F55CC')
button('button-contact.svg', 'Contact me', 'Contact me', 'mail', C['bg'], C['fg'], '#4A3F72')

for slug, label in (('instagram', 'Instagram'), ('telegram', 'Telegram'), ('tuta', 'Tuta Mail'), ('gmail', 'Gmail')):
    tw = text(label, 10.5, 0, 0, C['fg'])[1]
    body = (f'<rect x="1" y="3" width="58" height="52" rx="16" fill="{C["bg"]}" stroke="{C["line"]}" stroke-width="1.5"/>'
            + icon(f'si/package/icons/{slug}.svg', 21, 12, 18, fill=C['acc']) + text(label, 10.5, round(30 - tw / 2, 1), 45, C['fg'])[0])
    save(f'social-{slug}.svg', 60, 58, label, body)

# Wider pills with a label: repository links and support.
def pill(name, label, mark, bg, fg, border):
    tw = text(label, 14, 0, 0, fg)[1]
    w = round(tw + 58)
    body = f'<rect x="1" y="3" width="{w-2}" height="40" rx="20" fill="{bg}" stroke="{border}" stroke-width="1.5"/>' + mark + text(label, 14, 41, 28, fg)[0]
    save(name, w, 46, label, body)
for app in ('QuantumMPV', 'Fern Wallet'):
    pill(f'github-{app.split()[0].lower()}.svg', f'{app} on GitHub', icon('si/package/icons/github.svg', 18, 15, 16, fill=C['fg']), C['bg'], C['fg'], '#3A3650')
pill('button-support.svg', 'Support my work', icon('lu/package/icons/heart.svg', 18, 15, 16, stroke='#FFFFFF'), VIOLET, '#FFFFFF', '#6F55CC')

# --- project cards: one skeleton (128px icon, name, tagline, motion band) in each app's colours ---
def data_uri(img):
    buf = io.BytesIO(); img.quantize(128, method=Image.Quantize.FASTOCTREE).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def card(name, title, bg, line, accent, strength, mute, lockup, tagline, art, css, base=202):
    body = panel(800, 240, bg, line, accent, strength) + f'<clipPath id="c"><rect x="2" y="2" width="796" height="236" rx="27"/></clipPath><g clip-path="url(#c)">{art}</g>' + lockup + text(tagline, 30, 400, base, mute, 500, 'middle')[0]
    save(name, 800, 240, title, body, css)

logo = data_uri(Image.open('QuantumMPV/docs/quantummpv-logo-rounded.png').convert('RGBA').resize((256, 256), Image.LANCZOS))
for bg, fg, mute, track, violet, edge, glow in [('#07050B', '#F4F1FA', '#958DA8', '#201B2D', '#7438E0', '#221D30', '#7438E0')]:
    _, nw = text('QuantumMPV', 62, 0, 0, fg, 700)
    x = (800 - (128 + 28 + nw)) / 2
    lockup = f'<image href="{logo}" x="{x:.0f}" y="22" width="128" height="128"/>' + text('QuantumMPV', 62, x + 156, 108, fg, 700)[0]
    # arcs echoing the logo's ring, one set on each side
    art = ''.join(f'<circle class="o" style="animation-delay:{-i*.8:.1f}s" cx="{cx}" cy="120" r="{r}" fill="none" stroke="{violet}" stroke-width="2" opacity="{o}"/>'
                  for cx in (-20, 820) for i, (r, o) in enumerate(((60, .55), (94, .32), (128, .18))))
    # progress bar: the played line and the dot share one timing, so they stay joined
    art += (f'<rect x="80" y="211" width="640" height="6" rx="3" fill="{track}"/>'
            f'<rect class="f" x="80" y="211" width="640" height="6" rx="3" fill="{violet}"/>'
            '<circle class="k" cx="80" cy="214" r="10" fill="#FF5F05"/>')
    css = ('.o{animation:o 4.8s ease-in-out infinite}@keyframes o{50%{opacity:.08}}'
           '.f{transform-box:fill-box;transform-origin:left;transform:scaleX(.6);animation:f 8s linear infinite}@keyframes f{from{transform:scaleX(0)}to{transform:scaleX(1)}}'
           '.k{transform:translateX(384px);animation:k 8s linear infinite}@keyframes k{from{transform:translateX(0)}to{transform:translateX(640px)}}')
    card(f'quantummpv.svg', 'QuantumMPV: video and music player', bg, edge, violet, .17, mute, lockup, 'Video and music player', art, css, 182)

for mode, bg, mute, stroke, bar, edge, glow in [('dark', '#030D0A', '#86AEA1', '#45D897', '#0C2E23', '#10291F', .14)]:
    mark = Image.open(f'Fern-wallet/docs/branding/wordmark-{mode}.png').convert('RGBA')
    mark = mark.crop(mark.getbbox())  # official lockup, scaled so its icon is 128px like the other card
    mw = round(128 * mark.width / mark.height)
    lockup = f'<image href="{data_uri(mark.resize((mw*2, 256), Image.LANCZOS))}" x="{(800-mw)/2:.0f}" y="22" width="{mw}" height="128"/>'
    leaf = 'M0 0C22-26 22-62 0-88C-22-62-22-26 0 0Z'
    art = ''.join(f'<g transform="translate({x} 262) scale({m} 1)"><g class="o">' + ''.join(
                  f'<path transform="rotate({ang})" d="{leaf}" fill="{stroke}" opacity="{o}"/>' for ang, o in ((-8, .12), (24, .22), (56, .12))) + '</g></g>'
                  for x, m in ((24, 1), (776, -1)))
    # balance line: the line and its dot are dashes on one path with one timing, so they stay joined
    curve = 'M80 224C150 224 170 212 240 214S340 228 410 218S500 202 560 209S660 208 720 196'
    ln = f'd="{curve}" pathLength="1000" fill="none" stroke="{stroke}" stroke-linecap="round"'
    art += (f'<path d="{curve}" fill="none" stroke="{bar}" stroke-width="4" stroke-linecap="round"/>'
            f'<path class="f" {ln} stroke-width="4" stroke-dasharray="1000 1001"/>'
            f'<path class="k" {ln} stroke-width="18" stroke-dasharray="0.1 1999.9" stroke-dashoffset="-1000"/>')
    css = ('.o{animation:o 5s ease-in-out infinite}@keyframes o{50%{opacity:.5}}'
           '.f{animation:f 8s linear infinite}@keyframes f{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}'
           '.k{animation:k 8s linear infinite}@keyframes k{from{stroke-dashoffset:0}to{stroke-dashoffset:-1000}}')
    card('fern-wallet.svg', 'Fern Wallet: offline money manager', bg, edge, stroke, glow, mute, lockup, 'Offline money manager', art, css, 180)

# --- toolkit: icon and label centred in each chip ---
tools = [('android', 'Android'), ('kotlin', 'Kotlin'), ('jetpackcompose', 'Jetpack Compose'),
         ('materialdesign', 'Material Design'), ('gradle', 'Gradle'), ('git', 'Git')]
for c in [C]:
    body = ''
    for i, (slug, label) in enumerate(tools):
        x, y = (i % 2) * 218, (i // 2) * 62
        _, tw = text(label, 18, 0, 0, c['fg'], 500)
        left = x + (212 - (20 + 10 + tw)) / 2
        body += (f'<rect x="{x+1}" y="{y+1}" width="210" height="50" rx="25" fill="{c["bg"]}" stroke="{c["line"]}" stroke-width="1.5"/>'
                 + icon(f'si/package/icons/{slug}.svg', round(left, 1), y + 16, 20, fill=c['acc'])
                 + text(label, 18, left + 30, y + 33, c['fg'], 500)[0])
    save('toolkit.svg', 430, 176, 'Android, Kotlin, Jetpack Compose, Material Design, Gradle and Git', body)

# --- support: a heart held in two orbits ---
for c in [C]:
    ring = orbit(400, 70, 120, 34)
    body = panel(800, 140, c['bg'], c['line'], c['acc'], c['glow'])
    css = f'.h{{transform-box:fill-box;transform-origin:center;animation:h 3s ease-in-out infinite}}@keyframes h{{50%{{transform:scale(1.1)}}}}'
    for cls, angle, rest in (('e', -25, 80), ('f', 25, 580)):
        body += f'<g transform="rotate({angle} 400 70)"><path d="{ring}" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>{electron(cls, ring, c["acc"], 12, rest)}</g>'
        css += travel(cls, rest, 12)
    body += f'<g class="h">{icon("lu/package/icons/heart.svg", 378, 48, 44, stroke=c["acc"])}</g>'
    save('support.svg', 800, 140, 'A heart circled by two electron orbits', body, css)
