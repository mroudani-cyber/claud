"""Recolour a CMCPvP messages.yml (MiniMessage) into the CMCPVP red / white / black palette.

  red accents  #E5262B  (highlights, names, numbers, buttons)    was gold, yellow, aqua, purple
  errors       #FF4F4F  (lighter red so it reads on dark chat)   was red
  success      white                                             was green
  body text    #C9C9C9  (soft white)                             was gray
  black        dark_gray (#555555; true black is invisible in chat)
Closing tags are only renamed when this message opened the same tag, so text the plugin
wraps from its code keeps working.  Usage: python3 retheme.py in.yml out.yml
"""
import re, sys

ACCENT, ERROR, BODY = '#e5262b', '#ff4f4f', '#c9c9c9'
MAP = {'gold': ACCENT, 'yellow': ACCENT, 'aqua': ACCENT, 'light_purple': ACCENT, '#55ff55': ACCENT,
       'red': ERROR, 'green': 'white', 'gray': BODY}
GRAD = f'gradient:{ACCENT}:#ffffff'
TAG = re.compile(r'<(/?)([a-zA-Z_#0-9]+)>')

def recolour(s):
    opened = {}
    def sub(m):
        close, name = m.group(1), m.group(2).lower()
        if name not in MAP: return m.group(0)
        if not close:
            opened[name] = opened.get(name, 0) + 1
            return f'<{MAP[name]}>'
        if opened.get(name):
            opened[name] -= 1
            return f'</{MAP[name]}>'
        return m.group(0)  # opened by the plugin's code: leave it alone
    return TAG.sub(sub, s)

# headline treatment: bold titles get a red-to-white gradient
HEADLINES = {
    '<gold><b>MATCH RESULT': f'<{GRAD}><b>MATCH RESULT</b></gradient>',
    '<gold><b>RANK UP!</b></gold>': f'<{GRAD}><b>RANK UP!</b></gradient>',
    '<gold><b>⬆ RANK UP</b></gold>': f'<{GRAD}><b>⬆ RANK UP</b></gradient>',
    '<gold><b>RANKED TIER TEST</b></gold>': f'<{GRAD}><b>RANKED TIER TEST</b></gradient>',
    '<gold><b>RANK UP AVAILABLE</b></gold>': f'<{GRAD}><b>RANK UP AVAILABLE</b></gradient>',
    '<gold><b>Leaderboard</b></gold>': f'<{GRAD}><b>Leaderboard</b></gradient>',
    '<light_purple><b>PARTY</b></light_purple>': f'<{GRAD}><b>PARTY</b></gradient>',
    '<gold><b>Party</b>': f'<{GRAD}><b>Party</b></gradient>',
    '<gold><b>/pvpadmin</b>': f'<{GRAD}><b>/pvpadmin</b></gradient>',
    '<gold><b>/kits</b>': f'<{GRAD}><b>/kits</b></gradient>',
}

out = []
for line in open(sys.argv[1], encoding='utf-8'):
    if line.lstrip().startswith('#') or ':' not in line or '"' not in line:
        out.append(line); continue
    for a, b in HEADLINES.items(): line = line.replace(a, b)
    out.append(recolour(line))
text = ''.join(out).replace('# CMCPVP messages (MiniMessage', '# CMCPVP messages - red / white / black theme (MiniMessage', 1)
open(sys.argv[2], 'w', encoding='utf-8').write(text)
