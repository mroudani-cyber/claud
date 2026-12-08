"""Recolour the plugin's web pages into red / white / black.
Warm colours (orange, amber, gold, pink) become CMCPVP red at the same lightness; navy and other
cool tints become neutral greys/black; greens become white. Usage: python3 retheme_web.py in.html out.html"""
import colorsys, re, sys

RED_H = 358 / 360

def remap(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if s < .12: return r, g, b
    deg = h * 360
    if deg < 70 or deg > 290:                       # warm -> brand red, keep lightness
        nr, ng, nb = colorsys.hls_to_rgb(RED_H, min(max(l, .38), .72), max(s, .78))
    elif 70 <= deg < 170 and l > .35:               # green success -> soft white
        nr, ng, nb = colorsys.hls_to_rgb(0, max(l, .9), 0)
    else:                                           # navy / blue / purple -> neutral grey of the same lightness
        l2 = l * .85 if l < .3 else l
        nr, ng, nb = colorsys.hls_to_rgb(0, l2, 0)
    return round(nr * 255), round(ng * 255), round(nb * 255)

def hexsub(m):
    v = m.group(1)
    if len(v) == 3: v = ''.join(c * 2 for c in v)
    r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4))
    return '#%02X%02X%02X' % remap(r, g, b)

def rgbsub(m):
    r, g, b = (int(float(x)) for x in m.group(2, 3, 4))
    nr, ng, nb = remap(r, g, b)
    return f'{m.group(1)}({nr}, {ng}, {nb}{m.group(5)}'

s = open(sys.argv[1], encoding='utf-8').read()
s = re.sub(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b(?![0-9a-fA-F])', hexsub, s)
s = re.sub(r'(rgba?)\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(\s*[,)])', rgbsub, s)
open(sys.argv[2], 'w', encoding='utf-8').write(s)
