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
VIOLET, SOFT = '#6A4DC4', '#B4A0F7'
THEMES = dict(dark=dict(bg='#141417', fg='#ECE7DE', mute='#A5A0AD', line='#2D2C34', acc=SOFT, glow=.16),
              light=dict(bg='#F8F5EF', fg='#1A1A1F', mute='#5B5763', line='#E0D9CC', acc=VIOLET, glow=.10))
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
def panel(w, h, bg, line, glow, strength):
    return (f'<defs><radialGradient id="g" cx=".5" cy="0" r=".8"><stop offset="0" stop-color="{glow}" stop-opacity="{strength}"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
            f'<pattern id="p" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.1" fill="{glow}" opacity=".35"/></pattern>'
            f'<radialGradient id="f" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="#fff"/><stop offset=".75" stop-color="#000"/></radialGradient>'
            f'<mask id="k"><rect width="{w}" height="{h}" fill="url(#f)"/></mask></defs>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28" fill="{bg}"/>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28" fill="url(#p)" mask="url(#k)"/>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="28" fill="url(#g)" stroke="{line}" stroke-width="1.5"/>'
            f'<rect x="9" y="9" width="{w-18}" height="{h-18}" rx="21" fill="none" stroke="{line}" stroke-opacity=".55"/>')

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
for mode, c in THEMES.items():
    ring = orbit(400, 150, 362, 128)
    letters = ''.join(f'<g transform="translate({140.5+x} 90)"><path class="l" fill-rule="evenodd" style="animation-delay:{i*.09:.2f}s" fill="{c["fg"]}" d="{d}"/></g>' for i, (x, d) in enumerate(LETTERS))
    bonds = ''.join(f'<rect class="b" x="377.5" y="{y}" width="56" height="9" fill="{c["acc"]}"/>' for y in (135, 156))
    body = (panel(800, 300, c['bg'], c['line'], c['acc'], c['glow'])
            + f'<g transform="rotate(-6 400 150)"><path class="r" d="{ring}" pathLength="1000" fill="none" stroke="{c["line"]}" stroke-width="1.5" stroke-dasharray="1000"/>'
            + electron('e', ring, c['acc'], 13, 390) + electron('f', ring, c['mute'], 6, 890) + '</g>' + letters + bonds)
    css = (f'.l{{animation:in .9s {EASE} backwards}}@keyframes in{{from{{opacity:.25;transform:translateY(14px)}}}}'
           f'.b{{transform-box:fill-box;transform-origin:center;animation:b .7s {EASE} .6s backwards}}@keyframes b{{from{{transform:scaleX(0)}}}}'
           f'.r{{animation:r 2s {EASE} backwards}}@keyframes r{{from{{stroke-dashoffset:1000}}}}'
           + travel('e', 390, 16) + travel('f', 890, 16))
    save(f'header-{mode}.svg', 800, 300, 'Fahim', body, css)

# --- buttons: equal width, centred content ---
def button(name, label, glyph, bg, fg, border, shine=False):
    _, tw = text(label, 17, 0, 0, fg)
    x = (210 - (18 + 10 + tw)) / 2
    body = f'<rect x="1" y="5" width="208" height="44" rx="22" fill="{bg}" stroke="{border}" stroke-width="1.5"/>'
    css = ''
    if shine:
        body += ('<defs><clipPath id="c"><rect x="1" y="5" width="208" height="44" rx="22"/></clipPath>'
                 '<linearGradient id="s"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
                 '<g clip-path="url(#c)"><rect class="s" x="-90" y="5" width="70" height="44" fill="url(#s)"/></g>')
        css = '.s{animation:s 5s ease-in-out infinite}@keyframes s{0%,60%{transform:translateX(0)}100%{transform:translateX(320px)}}'
    body += icon(f'lu/package/icons/{glyph}.svg', round(x, 1), 18, 18, stroke=fg) + text(label, 17, x + 28, 33, fg)[0]
    save(name, 210, 54, label, body, css)
button('button-portfolio.svg', 'Portfolio website', 'globe', VIOLET, '#FFFFFF', '#8B71DC', True)
button('button-support.svg', 'Support my work', 'heart', VIOLET, '#FFFFFF', '#8B71DC', True)
for mode, c in THEMES.items():
    button(f'button-contact-{mode}.svg', 'Contact me', 'mail', c['bg'], c['fg'], c['acc'])

# --- social links: one chip per image, so they wrap as units ---
for slug, label, glyph in (('instagram', 'Instagram', 'si/package/icons/instagram.svg'), ('telegram', 'Telegram', 'si/package/icons/telegram.svg'),
                           ('tuta', 'Tuta Mail', 'si/package/icons/tuta.svg'), ('gmail', 'Gmail', 'si/package/icons/gmail.svg')):
    for mode, c in THEMES.items():
        tw = text(label, 15, 0, 0, c['fg'], 600)[1]
        w = round(tw + 52)
        body = (f'<rect x="1" y="4" width="{w-2}" height="36" rx="18" fill="{c["bg"]}" stroke="{c["line"]}" stroke-width="1.5"/>'
                + icon(glyph, 16, 14, 16, fill=c['acc']) + text(label, 15, 39, 27.5, c['fg'], 600)[0])
        save(f'social-{slug}-{mode}.svg', w, 44, label, body)

# --- project cards: one skeleton (128px icon, name, tagline, motion band) in each app's colours ---
def data_uri(img):
    buf = io.BytesIO(); img.quantize(128, method=Image.Quantize.FASTOCTREE).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def card(name, title, bg, line, accent, strength, mute, lockup, tagline, band, css):
    body = panel(800, 400, bg, line, accent, strength) + lockup + text(tagline, 30, 400, 238, mute, 500, 'middle')[0] + band
    save(name, 800, 400, title, body, css)

logo = data_uri(Image.open('QuantumMPV/docs/quantummpv-logo-rounded.png').convert('RGBA').resize((256, 256), Image.LANCZOS))
for mode, bg, fg, mute, track, violet, edge, glow in (
        ('dark', '#0B0910', '#FFFFFF', '#B9B3C9', '#2C263C', '#8B4DF6', '#262033', .24),
        ('light', '#FFFFFF', '#09070D', '#57506A', '#DDD6EC', '#6D22E6', '#E4DEF2', .09)):
    _, nw = text('QuantumMPV', 62, 0, 0, fg, 700)
    x = (800 - (128 + 28 + nw)) / 2
    lockup = f'<image href="{logo}" x="{x:.0f}" y="56" width="128" height="128"/>' + text('QuantumMPV', 62, x + 156, 142, fg, 700)[0]
    bars = ''
    for i in range(57):  # a waveform that is also the seek bar
        h = 6 + 58 * math.sin(math.pi * (i + .5) / 57) ** .8 * (.45 + .55 * abs(math.sin(i * .55) * math.cos(i * .17)))
        bars += f'<rect class="w" style="animation-delay:{-(i % 9) * .21:.2f}s" x="{64+i*12}" y="{318-h/2:.1f}" width="5" height="{h:.1f}" rx="2.5" fill="{violet if i < 34 else track}"/>'
    bars += f'<path d="M469 278V358" stroke="#FF5F05" stroke-width="3" stroke-linecap="round"/><circle class="o" cx="469" cy="278" r="15" fill="#FF5F05" opacity=".18"/><circle cx="469" cy="278" r="7" fill="#FF5F05"/>'
    css = '.w{transform-box:fill-box;transform-origin:center;animation:w 1.9s ease-in-out infinite}@keyframes w{50%{transform:scaleY(.62)}}.o{animation:o 2.8s ease-in-out infinite}@keyframes o{50%{opacity:.4}}'
    card(f'quantummpv-{mode}.svg', 'QuantumMPV: video and music player', bg, edge, violet, glow, mute, lockup, 'Video and music, your way', bars, css)

for mode, bg, mute, stroke, bar, edge, glow in (
        ('dark', '#061C16', '#A9D9C9', '#5DEDA9', '#124B3A', '#124032', .20),
        ('light', '#F6FCF9', '#2F5E50', '#0B6E54', '#CDEBDD', '#D3EBE0', .12)):
    mark = Image.open(f'Fern-wallet/docs/branding/wordmark-{mode}.png').convert('RGBA')
    mark = mark.crop(mark.getbbox())  # official lockup, scaled so its icon is 128px like the other card
    mw = round(128 * mark.width / mark.height)
    lockup = f'<image href="{data_uri(mark.resize((mw*2, 256), Image.LANCZOS))}" x="{(800-mw)/2:.0f}" y="56" width="{mw}" height="128"/>'
    band, points = '', []
    for i in range(23):
        h = 18 + i * 1.9 + 9 * math.sin(i * .9)
        band += f'<rect class="g" style="animation-delay:{i*.04:.2f}s" x="{64+i*30}" y="{360-h:.1f}" width="12" height="{h:.1f}" rx="4" fill="{bar}"/>'
        points.append(f'{70+i*30} {346-h:.1f}')
    curve = 'M' + 'L'.join(points)
    band += f'<path d="{curve}" fill="none" stroke="{stroke}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>' + electron('d', curve, stroke, 15, 1000)
    css = (f'.g{{transform-box:fill-box;transform-origin:bottom;animation:g 1.1s {EASE} backwards}}@keyframes g{{from{{transform:scaleY(.6)}}}}'
           + travel('d', 1000, 8))
    card(f'fern-wallet-{mode}.svg', 'Fern Wallet: offline money manager', bg, edge, stroke, glow, mute, lockup, 'Your money, on your phone', band, css)

# --- toolkit: icon and label centred in each chip ---
tools = [('android', 'Android'), ('kotlin', 'Kotlin'), ('jetpackcompose', 'Jetpack Compose'),
         ('materialdesign', 'Material Design'), ('gradle', 'Gradle'), ('git', 'Git')]
for mode, c in THEMES.items():
    body = ''
    for i, (slug, label) in enumerate(tools):
        x, y = (i % 2) * 218, (i // 2) * 62
        _, tw = text(label, 18, 0, 0, c['fg'], 500)
        left = x + (212 - (20 + 10 + tw)) / 2
        body += (f'<rect x="{x+1}" y="{y+1}" width="210" height="50" rx="25" fill="{c["bg"]}" stroke="{c["line"]}" stroke-width="1.5"/>'
                 + icon(f'si/package/icons/{slug}.svg', round(left, 1), y + 16, 20, fill=c['acc'])
                 + text(label, 18, left + 30, y + 33, c['fg'], 500)[0])
    save(f'toolkit-{mode}.svg', 430, 176, 'Android, Kotlin, Jetpack Compose, Material Design, Gradle and Git', body)

# --- support: a heart held in two orbits ---
for mode, c in THEMES.items():
    ring = orbit(400, 110, 170, 50)
    body = panel(800, 220, c['bg'], c['line'], c['acc'], c['glow'])
    css = f'.h{{transform-box:fill-box;transform-origin:center;animation:h 3s ease-in-out infinite}}@keyframes h{{50%{{transform:scale(1.1)}}}}'
    for cls, angle, rest in (('e', -25, 80), ('f', 25, 580)):
        body += f'<g transform="rotate({angle} 400 110)"><path d="{ring}" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>{electron(cls, ring, c["acc"], 12, rest)}</g>'
        css += travel(cls, rest, 12)
    body += f'<g class="h">{icon("lu/package/icons/heart.svg", 370, 80, 60, stroke=c["acc"])}</g>'
    save(f'support-{mode}.svg', 800, 220, 'A heart circled by two electron orbits', body, css)
