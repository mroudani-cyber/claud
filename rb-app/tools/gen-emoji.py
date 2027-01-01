"""Builds web/emoji: a 3D picture for every emoji in the picker, and the most used ones animated.

usage: gen-emoji.py <unpacked @lobehub/fluent-emoji-3d/assets> <folder with Noto animation webp files> <Noto api.json>
Fluent Emoji is by Microsoft (MIT). Noto Emoji Animation is by Google (CC BY 4.0). See web/emoji/LICENSES.txt.
"""
import json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image

WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web')
SKIP = {'1f595'}


def still(a):
    src, out = a
    Image.open(src).convert('RGBA').resize((104, 104), Image.LANCZOS).save(out, quality=80, method=6)


def moving(a):
    src, out = a
    im, frames, times, wait = Image.open(src), [], [], 0
    for i in range(im.n_frames):
        im.seek(i)
        wait += im.info.get('duration', 33)
        if i == 0 or wait >= 66:
            frames.append(im.convert('RGBA').resize((120, 120), Image.LANCZOS))
            times.append(wait)
            wait = 0
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=times, loop=0, quality=40, alpha_quality=70, method=4)


def key(s):
    return '-'.join(f'{ord(c):x}' for c in s)


if __name__ == '__main__':
    fluent, noto, api = sys.argv[1:4]
    have = {f[:-5] for f in os.listdir(fluent)}
    text = open(f'{WEB}/js/emoji.js', encoding='utf8').read()
    listed = re.findall(r'\["([^"]+)","[^"]*"\]', text)
    os.makedirs(f'{WEB}/emoji/3', exist_ok=True)
    os.makedirs(f'{WEB}/emoji/a', exist_ok=True)
    bare = lambda k: k.replace('-fe0f', '')
    find = {bare(k): k for k in have}
    jobs, ok = [], []
    for e in listed:
        b = bare(key(e))
        if b in find:
            jobs.append((f'{fluent}/{find[b]}.webp', f'{WEB}/emoji/3/{b}.webp'))
            ok.append(b)
    missing = [e for e in listed if bare(key(e)) not in find]
    icons = sorted((x for x in json.load(open(api))['icons'] if not re.search('1f3f[b-f]', x['codepoint'])), key=lambda x: -x['popularity'])[:230]
    names = [(x['codepoint'], x['tags'][0].strip(':').replace('-', ' ')) for x in icons if x['codepoint'] not in SKIP and os.path.exists(f"{noto}/{x['codepoint']}.webp")]
    move = [(f'{noto}/{c}.webp', f'{WEB}/emoji/a/{c}.webp') for c, _ in names]
    with ProcessPoolExecutor(4) as p:
        list(p.map(still, jobs, chunksize=40))
        list(p.map(moving, move, chunksize=4))
    with open(f'{WEB}/js/emoji-art.js', 'w', encoding='utf8') as f:
        f.write('// Made by tools/gen-emoji.py\n/** emoji that have no 3D picture */\nexport const PLAIN = new Set(' + json.dumps(missing, ensure_ascii=False, separators=(',', ':')) + ');\n/** animated emoji: [file, name] */\nexport const MOVING = ' + json.dumps(names, ensure_ascii=False, separators=(',', ':')) + ';\n')
    size = lambda d: sum(os.path.getsize(f'{WEB}/emoji/{d}/{f}') for f in os.listdir(f'{WEB}/emoji/{d}')) // 1024
    print(len(listed), 'listed', len(jobs), '3D', len(missing), 'without', len(move), 'moving;', size('3'), 'KB still', size('a'), 'KB moving')
