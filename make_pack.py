import re, json, os, zipfile, hashlib
from PIL import Image

SRC = 'src/main/java/dev/charms/CharmRegistry.java'
charms = re.findall(r'new Charm\((\w+),"(\w+)","[^"]*",0x([0-9A-Fa-f]{6})', open(SRC).read())
print(len(charms), "charms found")

SHAPE = [
 "......oooo......",
 ".....o....o.....",
 ".....o....o.....",
 "......oooo......",
 "....oddddddo....",
 "..oodmmmmmmdoo..",
 ".oddmmmmmmmmddo.",
 ".odmmmmmmmmmmdo.",
 ".odmmmmmmmmmmdo.",
 ".odmmmmmmmmmmdo.",
 ".odmmmmmmmmmmdo.",
 ".odmmmmmmmmmmdo.",
 ".oddmmmmmmmmddo.",
 "..oodmmmmmmdoo..",
 "....oddddddo....",
 ".....oooooo.....",
]
for r in SHAPE: assert len(r) == 16, r
assert len(SHAPE) == 16


GLYPHS = {
 "ember":["....#...","...##...","..###.#.",".######.",".######.",".######.","..####.."],
 "gale":["..#####.",".#....#.","......#.","########",".....#..",".#..##..","..###..."],
 "pebble":["........","..###...",".#####..",".######.",".######.","..#####.","........"],
 "sprout":[".##..##.","####.###",".######.","..####..","...##...","...##...","...##..."],
 "frost":["...##...","#..##..#",".#.##.#.","########",".#.##.#.","#..##..#","...##..."],
 "spark":["#..#..#.",".#.#.#..","..###...","###.###.","..###...",".#.#.#..","#..#..#."],
 "dusk":["...###..","..##....",".##.....",".##.....",".##.....","..##....","...###.."],
 "tide":["........","..##....",".#..#.##","#....#..","........",".##..##.","#..##..#"],
 "cinder":["#...#..#","..#...#.",".#####..","#######.","#######.",".#####..","........"],
 "zephyr":["......##",".....###","....###.","...###..","..###...",".##.#...","#......."],
 "granite":["########","#..#...#","########","..#...#.","########","#..#...#","########"],
 "bloom":["..#..#..",".#.##.#.","..####..",".#.##.#.","..#..#..","...##...","...##..."],
 "glacier":["...##...","..####..",".######.","########",".######.","..####..","...##..."],
 "volt":["....###.","...###..","..###...",".######.","...###..","..##....",".#......"],
 "inferno":["#..#..#.","##.##.##","########","########",".######.","..####..","...##..."],
 "tempest":["..###...",".#####.#","########","########","...##...","..##....","...#...."],
 "void":["..####..",".#....#.","#.####.#","#.#..#.#","#.####.#",".#....#.","..####.."],
 "titan":["########","########","########","...##...","...##...","...##...","...##..."],
 "venom":["...##...","...##...","..####..",".######.",".######.",".######.","..####.."],
 "phantom":["..####..",".######.",".#.##.#.",".######.",".######.",".######.",".#.##.#."],
 "vampire":["########","########",".##..##.",".##..##.","..#..#..","..#..#..","........"],
 "tectonic":["...##...","..##....","...##...","....##..","...##...","..##....","########"],
 "aurora":["..##....",".#..#...","#....#.#","......#.",".#....#.","..#..#..","...##..."],
 "sunfire":["#..##..#",".#.##.#.","..####..","########","..####..",".#.##.#.","#..##..#"],
 "tidal":["#..##..#","#..##..#","########","...##...","...##...","...##...","...##..."],
 "shadow":["........","..####..",".#....#.","#..##..#",".#....#.","..####..","........"],
 "crystal":["..####..",".#.##.#.","########",".#.##.#.","..#..#..","...##...","........"],
 "magma":[".#.##.#.","..#..#..","...##...","..####..",".######.","########","########"],
 "stormcaller":["########","........",".######.","........","..####..","........","...##..."],
 "abyss":["...##...","..#..#..","...##...",".######.","...##...","#..##..#",".######."],
 "colossus":["#.#..#.#","########",".######.",".######.",".######.",".##..##.",".##..##."],
 "plague":["...##...","...##...","..####..",".######.","########","########",".######."],
 "eclipse":[".#.##.#.","#.####.#",".######.","########",".######.","#.####.#",".#.##.#."],
 "bloodmoon":["..####..",".######.",".######.",".######.","..####..","...##...","...#...."],
 "radiant":["...##...","...##...","..####..","########","..####..","...##...","...##..."],
 "tyrant":["#..##..#","##.##.##","########","########","########","........","########"],
 "cosmic":["...##...","...##...","########",".######.","..####..",".##..##.",".#....#."],
 "clock":["..####..",".#.##.#.","#..##..#","#..###.#","#......#",".#....#.","..####.."],
 "firebird":["#......#","##....##","###..###",".######.","..####..","...##...","...##..."],
 "demon":["#......#","##....##",".#....#.",".######.",".#.##.#.",".######.","..#..#.."],
 "angel":["..####..",".#....#.","..####..","#.####.#","########",".######.","..#..#.."],
 "wither":[".######.","########","##.##.##","########",".######.",".#.##.#.",".######."],
 "invis":["..#.#.#.",".#......","#......#","........","#......#","......#.","..#.#.#."],
}
for k, g in GLYPHS.items():
    assert len(g) == 7 and all(len(r) == 8 for r in g), k
assert len({tuple(g) for g in GLYPHS.values()}) == len(GLYPHS), "duplicate glyph"

def mix(c, t, f): return tuple(int(c[i] + (t[i] - c[i]) * f) for i in range(3))

def palette(hexs):
    c = tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))
    return {'o': mix(c, (0,0,0), 0.72), 'd': mix(c, (0,0,0), 0.38), 'm': c,
            'l': mix(c, (255,255,255), 0.35), 'h': mix(c, (255,255,255), 0.78)}

def tex(hexs, cid):
    pal = palette(hexs)
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(SHAPE):
        for x, ch in enumerate(row):
            if ch != '.': img.putpixel((x, y), pal[ch] + (255,))
    base = tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))
    lum = 0.299 * base[0] + 0.587 * base[1] + 0.114 * base[2]
    ink = (18, 14, 28) if lum > 150 else (255, 255, 255)
    for gy, row in enumerate(GLYPHS[cid]):
        for gx, ch in enumerate(row):
            if ch == '#': img.putpixel((4 + gx, 6 + gy), ink + (255,))
    return img

root = 'pack'
os.makedirs(f'{root}/assets/charms/textures/item', exist_ok=True)
os.makedirs(f'{root}/assets/charms/models/item', exist_ok=True)
os.makedirs(f'{root}/assets/charms/items', exist_ok=True)
json.dump({"pack": {"min_format": [75, 0], "max_format": 75,
                    "description": "Minehut Charms - 16x item textures"}},
          open(f'{root}/pack.mcmeta', 'w'), indent=2)

imgs = []
for rarity, cid, hexs in charms:
    im = tex(hexs, cid); imgs.append(im)
    im.save(f'{root}/assets/charms/textures/item/{cid}.png')
    json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"charms:item/{cid}"}},
              open(f'{root}/assets/charms/models/item/{cid}.json', 'w'))
    json.dump({"model": {"type": "minecraft:model", "model": f"charms:item/{cid}"}},
              open(f'{root}/assets/charms/items/{cid}.json', 'w'))

import weapons_art
wimgs = weapons_art.render_all()
for wid, wim in wimgs.items():
    wim.save(f'{root}/assets/charms/textures/item/{wid}.png')
    json.dump({"parent": "minecraft:item/handheld", "textures": {"layer0": f"charms:item/{wid}"}},
              open(f'{root}/assets/charms/models/item/{wid}.json', 'w'))
    json.dump({"model": {"type": "minecraft:model", "model": f"charms:item/{wid}"}},
              open(f'{root}/assets/charms/items/{wid}.json', 'w'))

os.makedirs('out', exist_ok=True)
zp = 'out/CharmsResourcePack.zip'
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for d, _, fs in os.walk(root):
        for f in fs:
            full = os.path.join(d, f)
            z.write(full, os.path.relpath(full, root))
print("sha1:", hashlib.sha1(open(zp, 'rb').read()).hexdigest())

# preview sheet
S, cols = 8, 9
rows = (len(imgs) + cols - 1) // cols
sheet = Image.new('RGBA', (cols * 16 * S + 8, rows * 16 * S + 8), (40, 40, 48, 255))
for i, im in enumerate(imgs):
    sheet.alpha_composite(im.resize((16 * S, 16 * S), Image.NEAREST), (4 + (i % cols) * 16 * S, 4 + (i // cols) * 16 * S))
sheet.save('out/charm_preview.png')
weapons_art.WEAPONS and None
