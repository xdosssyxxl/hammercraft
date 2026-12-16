import sys, os, json, math, zlib
sys.path.insert(0, os.path.dirname(__file__))
from texlib import *
RES = 'src/main/resources/assets/hammercraft/'

# ---------- decal helpers (units relative to a face) ----------
def eyes(c, ex, ey, ew=1.5, eh=.75, brow=True):
    def f(img, box, S, fw, fh):
        for sx in (ex, fw-ex-ew):
            R(img, box, S, sx, ey, ew, eh, c)
            R(img, box, S, sx+ew*.25, ey+eh*.15, ew*.4, eh*.4, (255, 255, 255))
            if brow: R(img, box, S, sx-.25, ey-.5, ew+.5, .5, (18, 18, 18))
    return f
def visor(c, y, h, margin=.5):
    def f(img, box, S, fw, fh):
        R(img, box, S, margin, y, fw-2*margin, h, (14, 14, 16)); R(img, box, S, margin+.5, y+h*.3, fw-2*margin-1, h*.4, c)
    return f
def mouth(y, c=(20, 20, 20), teeth=False):
    def f(img, box, S, fw, fh):
        R(img, box, S, 1, y, fw-2, .5, c)
        if teeth:
            for i in range(int((fw-2)/1.0)): R(img, box, S, 1+i*1.0, y-.5, .5, .5, (235, 228, 200))
    return f
def nostrils(y, c=(30, 40, 20)):
    def f(img, box, S, fw, fh): R(img, box, S, fw/2-1, y, .5, .5, c); R(img, box, S, fw/2+.5, y, .5, .5, c)
    return f
def lines(c, n=3, y0=1.5, step=1.5, margin=1):
    def f(img, box, S, fw, fh):
        for i in range(n): R(img, box, S, margin, y0+i*step, fw-2*margin, .25, c)
    return f
def core(c, x, y, w, h):
    def f(img, box, S, fw, fh):
        R(img, box, S, x, y, w, h, (14, 14, 16)); R(img, box, S, x+.5, y+.5, w-1, h-1, c); R(img, box, S, x+w*.3, y+.5, w*.25, h-1, (255, 255, 255))
    return f
def spots(c, n=4, seed=1):
    def f(img, box, S, fw, fh):
        r = random.Random(seed)
        for _ in range(n):
            x, y, d = r.uniform(.5, max(.6, fw-1.5)), r.uniform(.5, max(.6, fh-1.5)), r.choice((.75, 1, 1.25))
            R(img, box, S, x, y, d, d, c); R(img, box, S, x+.1, y+.1, d*.4, d*.4, (255, 255, 230))
    return f
def stripes(c, step=1.0):
    def f(img, box, S, fw, fh):
        y = .25
        while y < fh-.5: R(img, box, S, 0, y, fw, .25, c); y += step
    return f
def scar(c):
    def f(img, box, S, fw, fh):
        for i in range(int(fh*.6)): R(img, box, S, fw*.3+i*.25, 1+i*.5, .5, .5, c)
    return f

# ---------- builder ----------
def expand(cubes):
    out = []
    for c in cubes:
        o, s = c['o'], c['s']; base = dict(c)
        if c.get('raw'):
            out.append(dict(base, mirror=False)); continue
        if c['bone'] in ('arm', 'leg'):
            rot = c.get('rot'); pv = c.get('pivot')
            out.append(dict(base, bone='left_'+c['bone'], mirror=True))
            r = dict(base, bone='right_'+c['bone'], o=(-(o[0]+s[0]), o[1], o[2]), mirror=False)
            if rot: r['rot'] = (rot[0], -rot[1], -rot[2])
            if pv: r['pivot'] = (-pv[0], pv[1], pv[2])
            out.append(r)
        elif c.get('sym'):
            rot = c.get('rot'); pv = c.get('pivot')
            out.append(dict(base, mirror=True))
            r = dict(base, o=(-(o[0]+s[0]), o[1], o[2]), mirror=False)
            if rot: r['rot'] = (rot[0], -rot[1], -rot[2])
            if pv: r['pivot'] = (-pv[0], pv[1], pv[2])
            out.append(r)
        else: out.append(dict(base, mirror=False))
    return out

def build(name, kind_dir, G, S, bones, cubes, outdir=RES):
    ex = expand(cubes); names = {}
    for c in ex: names.setdefault(c['name'], c)
    rects = [(n, math.ceil(2*(c['s'][2]+c['s'][0])), math.ceil(c['s'][2]+c['s'][1])) for n, c in names.items()]
    uvs = pack(rects, G); img = Image.new('RGBA', (G*S, G*S), (0, 0, 0, 0))
    for i, (n, c) in enumerate(names.items()):
        paint_box(img, uvs[n], c['s'], c['kind'], c['base'], c.get('acc') or c['base'], S, zlib.crc32(n.encode()) % 9973, c.get('decals', ()))
    geo_bones = {}
    for b, bd in bones.items():
        e = {"name": b, "pivot": list(bd['pivot']), "cubes": []}
        if bd.get('parent'): e["parent"] = bd['parent']
        if bd.get('rot'): e["rotation"] = list(bd['rot'])
        geo_bones[b] = e
    for c in ex:
        assert c['bone'] in geo_bones, c['bone']
        u, v = uvs[c['name']]; cube = {"origin": list(c['o']), "size": list(c['s']), "uv": [u, v]}
        if c.get('rot'):
            cube["rotation"] = list(c['rot'])
            cube["pivot"] = list(c.get('pivot') or (c['o'][0]+c['s'][0]/2, c['o'][1]+c['s'][1]/2, c['o'][2]+c['s'][2]/2))
        if c['mirror']: cube["mirror"] = True
        geo_bones[c['bone']]["cubes"].append(cube)
    geo = {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.hammercraft."+name,
           "texture_width": G, "texture_height": G, "visible_bounds_width": 4, "visible_bounds_height": 4, "visible_bounds_offset": [0, 1, 0]},
           "bones": list(geo_bones.values())}]}
    for d, ext in (('geo', 'geo.json'),):
        p = f'{RES}geo/{kind_dir}/{name}.geo.json'; os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(geo, open(p, 'w', encoding='utf-8'), indent=1)
    p = f'{RES}textures/{kind_dir}/{name}.png'; os.makedirs(os.path.dirname(p), exist_ok=True); img.save(p)
    return ex, uvs, img

def check_uv(geo_path, G):
    g = json.load(open(geo_path))['minecraft:geometry'][0]
    for b in g['bones']:
        for c in b['cubes']:
            w, h, d = c['size']; u, v = c['uv']
            assert u+2*(w+d) <= G+1 and v+h+d <= G+1, (b['name'], c)

# ---------- shared humanoid animations ----------
def humanoid_anim(swing=30, arm=25, bob=.6, sway=3, lean=0, atk_up=-110, speed=1.0):
    t = lambda x: f"{x:.2f}"
    idle = {"loop": True, "animation_length": 3.0, "bones": {
        "body": {"position": {"0.0": [0, 0, 0], "1.5": [0, .4, 0], "3.0": [0, 0, 0]}, "rotation": {"0.0": [lean, 0, 0], "1.5": [lean+1.5, 0, 0], "3.0": [lean, 0, 0]}},
        "head": {"rotation": {"0.0": [0, -4, 0], "1.5": [2, 4, 0], "3.0": [0, -4, 0]}},
        "left_arm": {"rotation": {"0.0": [3, 0, -3], "1.5": [-3, 0, -5], "3.0": [3, 0, -3]}},
        "right_arm": {"rotation": {"0.0": [-3, 0, 3], "1.5": [3, 0, 5], "3.0": [-3, 0, 3]}}}}
    L = 1.0/speed
    walk = {"loop": True, "animation_length": L, "bones": {
        "body": {"position": {"0.0": [0, 0, 0], t(L*.25): [0, bob, 0], t(L*.5): [0, 0, 0], t(L*.75): [0, bob, 0], t(L): [0, 0, 0]},
                 "rotation": {"0.0": [lean, 0, -sway], t(L*.5): [lean, 0, sway], t(L): [lean, 0, -sway]}},
        "head": {"rotation": {"0.0": [0, sway, 0], t(L*.5): [0, -sway, 0], t(L): [0, sway, 0]}},
        "left_leg": {"rotation": {"0.0": [swing, 0, 0], t(L*.5): [-swing, 0, 0], t(L): [swing, 0, 0]}},
        "right_leg": {"rotation": {"0.0": [-swing, 0, 0], t(L*.5): [swing, 0, 0], t(L): [-swing, 0, 0]}},
        "left_arm": {"rotation": {"0.0": [-arm, 0, 0], t(L*.5): [arm, 0, 0], t(L): [-arm, 0, 0]}},
        "right_arm": {"rotation": {"0.0": [arm, 0, 0], t(L*.5): [-arm, 0, 0], t(L): [arm, 0, 0]}}}}
    attack = {"loop": "hold_on_last_frame", "animation_length": .7, "bones": {
        "body": {"rotation": {"0.0": [lean, 0, 0], "0.25": [lean-8, 0, 0], "0.45": [lean+12, 0, 0], "0.7": [lean, 0, 0]}},
        "head": {"rotation": {"0.0": [0, 0, 0], "0.25": [-6, 0, 0], "0.45": [10, 0, 0], "0.7": [0, 0, 0]}},
        "right_arm": {"rotation": {"0.0": [0, 0, 0], "0.25": [atk_up, 0, 8], "0.4": [atk_up, 0, 8], "0.5": [25, 0, -6], "0.7": [0, 0, 0]}},
        "left_arm": {"rotation": {"0.0": [0, 0, 0], "0.25": [atk_up*.7, 0, -8], "0.4": [atk_up*.7, 0, -8], "0.5": [20, 0, 6], "0.7": [0, 0, 0]}}}}
    return {"format_version": "1.8.0", "animations": {"idle": idle, "walk": walk, "attack": attack}}

def save_anim(kind_dir, name, data):
    p = f'{RES}animations/{kind_dir}/{name}.animation.json'; os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(data, open(p, 'w', encoding='utf-8'), indent=1)

def check_anim(bones, data):
    for a, ad in data['animations'].items():
        for b in ad['bones']: assert b in bones, (a, b)

HB = lambda body=(0, 12, 0), head=(0, 25, -1), arm=9.5, shoulder=25, leg=3.5, hip=12: {
    'body': {'pivot': body}, 'head': {'pivot': head, 'parent': 'body'},
    'right_arm': {'pivot': (-arm, shoulder, 0), 'parent': 'body'}, 'left_arm': {'pivot': (arm, shoulder, 0), 'parent': 'body'},
    'right_leg': {'pivot': (-leg, hip, 0)}, 'left_leg': {'pivot': (leg, hip, 0)}}

def C(bone, name, o, s, kind, base, acc=None, **kw): return dict(bone=bone, name=name, o=o, s=s, kind=kind, base=base, acc=acc, **kw)

# ---------- species ----------
def ork():
    SK, SK2, MT, RU, CL, CL2, BN = (88, 140, 54), (60, 104, 42), (112, 108, 100), (128, 72, 40), (100, 66, 42), (60, 40, 28), (222, 212, 172)
    cubes = [
        C('body', 'chest', (-7, 13, -4), (14, 13, 8), 'skin', SK, SK2, decals=[('front', lines((40, 70, 28), 2, 4, 2.5, 2)), ('front', scar((60, 40, 40)))]),
        C('body', 'pelvis', (-5.5, 9.5, -3.5), (11, 4.5, 7), 'cloth', CL, CL2),
        C('body', 'plate', (-6.5, 15, -4.5), (13, 8, 1), 'metal', MT, RU, decals=[('front', stripes((60, 58, 54), 2.0))]),
        C('body', 'backplate', (-6, 15, 3.5), (12, 8, 1), 'metal', MT, RU),
        C('body', 'belt', (-7.5, 12, -4.5), (15, 2, 9), 'cloth', CL2, CL),
        C('head', 'head', (-3.5, 25, -6), (7, 6, 7), 'skin', SK, SK2, decals=[('front', eyes((255, 70, 30), .75, 2.2, 1.5, .75)), ('front', nostrils(3.8))]),
        C('head', 'jaw', (-4, 23, -7.5), (8, 3, 5.5), 'skin', SK2, SK, decals=[('front', mouth(.5, (30, 24, 20), True))]),
        C('head', 'tusk', (2.5, 24, -8), (1, 3.5, 1), 'bone', BN, CL2, sym=True),
        C('head', 'brow', (-4, 29, -6.5), (8, 1.5, 2), 'skin', SK2, SK),
        C('head', 'ear', (3.5, 27, -3), (2.5, 3.5, 1), 'skin', SK2, SK, sym=True),
        C('head', 'crest', (-.5, 31, -4), (1, 2, 6), 'cloth', RU, CL2),
        C('arm', 'upper', (7, 10, -3), (5.5, 16, 6), 'skin', SK, SK2),
        C('arm', 'fist', (6.5, 6.5, -3.5), (6.5, 4, 7), 'metal', MT, RU),
        C('arm', 'pad', (6.5, 24, -4), (7, 3, 8), 'metal', MT, RU),
        C('arm', 'wrap', (6.5, 16, -3.5), (6.5, 2.5, 7), 'cloth', CL, CL2),
        C('right_arm', 'blade', (-11, .5, -3.5), (1.5, 13, 7), 'metal', (150, 150, 148), RU, raw=True, decals=[('left', stripes((90, 88, 84), 3.0))]),
        C('right_arm', 'handle', (-10.75, 6, -1), (1, 5, 2), 'cloth', CL2, CL, raw=True),
        C('leg', 'thigh', (1, 3.5, -3), (5.5, 9, 6), 'skin', SK, SK2),
        C('leg', 'foot', (.5, 0, -5), (6.5, 3.5, 8.5), 'skin', SK2, SK, decals=[('front', lines((235, 228, 200), 1, 1.5, 1, 1.5))]),
        C('leg', 'wrap', (.5, 6.5, -3.5), (6.5, 2, 7), 'cloth', CL, CL2)]
    return HB(head=(0, 25, -1), arm=9.5, shoulder=25), cubes, humanoid_anim(swing=28, arm=22, bob=.7, sway=4, lean=6, speed=.9)

def frost():
    SK, SK2, CR, CR2, CL, MT = (150, 190, 215), (108, 150, 186), (175, 235, 255), (90, 170, 230), (52, 70, 110), (96, 110, 130)
    cubes = [
        C('body', 'torso', (-4.5, 13, -2.5), (9, 12, 5), 'skin', SK, SK2, decals=[('front', lines((70, 110, 150), 4, 2, 2.2, 1))]),
        C('body', 'rib', (-4, 16, -3.5), (8, 7, 1), 'crystal', CR, CR2),
        C('body', 'pelvis', (-4, 10, -2.5), (8, 3.5, 5), 'cloth', CL, (30, 40, 70)),
        C('body', 'spine1', (-1, 19, 2.5), (2, 7, 2), 'crystal', CR, CR2, rot=(-22, 0, 0)),
        C('body', 'spine2', (-4, 17, 2.5), (1.5, 5, 1.5), 'crystal', CR, CR2, rot=(-18, 0, 14), sym=True),
        C('head', 'head', (-3, 24, -3), (6, 6.5, 6), 'skin', SK, SK2, decals=[('front', eyes((90, 220, 255), .5, 2.5, 1.5, 1.0, False)), ('front', mouth(4.8, (40, 70, 100)))]),
        C('head', 'crown', (-1, 30, -1), (2, 5, 2), 'crystal', CR, CR2),
        C('head', 'horn', (1.5, 30, -1), (1.5, 3.5, 1.5), 'crystal', CR, CR2, rot=(0, 0, -16), sym=True),
        C('head', 'scarf', (-3.5, 24, -3.5), (7, 2.5, 7), 'cloth', CL, (30, 40, 70)),
        C('arm', 'arm', (4.5, 10, -1.75), (3.5, 14, 3.5), 'skin', SK, SK2),
        C('arm', 'claw', (4.25, 7, -2), (4, 3.5, 4), 'crystal', CR, CR2),
        C('arm', 'pauldron', (4, 23, -2.5), (5, 3, 5), 'crystal', CR, CR2),
        C('arm', 'shard', (7.5, 14, -.75), (1, 6, 1.5), 'crystal', CR, CR2),
        C('leg', 'leg', (.5, 3, -2), (3.5, 9, 4), 'skin', SK, SK2),
        C('leg', 'boot', (.25, 0, -2.5), (4, 3.5, 5.5), 'cloth', CL, (30, 40, 70)),
        C('leg', 'knee', (.5, 7, -3), (3, 2.5, 1), 'crystal', CR, CR2)]
    return HB(head=(0, 24, 0), arm=6, shoulder=25, leg=2.2, hip=11), cubes, humanoid_anim(swing=32, arm=26, bob=.4, sway=2.5, lean=0)

def automaton():
    MT, RU, DK, ST, GL = (122, 96, 78), (150, 82, 40), (54, 50, 48), (130, 130, 128), (90, 240, 220)
    cubes = [
        C('body', 'chest', (-7, 14, -4.5), (14, 12, 9), 'metal', RU, (96, 50, 26), decals=[('front', stripes((60, 36, 24), 3.0))]),
        C('body', 'window', (-3, 17, -5.5), (6, 6, 1), 'glow', GL, (40, 160, 150), decals=[('front', core(GL, 0, 0, 6, 6))]),
        C('body', 'vent', (-5.5, 22.5, -5.25), (11, 3, .75), 'metal', DK, MT, decals=[('front', stripes((10, 10, 10), 1.0))]),
        C('body', 'pelvis', (-5, 10, -3.5), (10, 4, 7), 'metal', DK, RU),
        C('body', 'pipe', (2.5, 15, 4.5), (2.5, 11, 2.5), 'metal', ST, RU, sym=True),
        C('body', 'plate', (-6, 16, 4.5), (12, 8, .75), 'metal', MT, RU),
        C('head', 'head', (-3.5, 26, -3.5), (7, 6, 7), 'metal', MT, RU, decals=[('front', visor(GL, 2, 2, .75)), ('front', lines((20, 20, 20), 3, 4.2, .5, 2))]),
        C('head', 'neck', (-2, 24.5, -2), (4, 2, 4), 'metal', DK, MT),
        C('head', 'antenna', (1.5, 32, -.5), (1, 5, 1), 'metal', ST, RU),
        C('arm', 'joint', (6.5, 22.5, -3.5), (7, 5, 7), 'metal', DK, MT, decals=[('front', core((250, 170, 60), 2.5, 1.5, 2, 2))]),
        C('arm', 'upper', (7.25, 12, -2.5), (5, 10.5, 5), 'metal', RU, (96, 50, 26)),
        C('arm', 'fore', (6.5, 4, -3.5), (6.5, 8, 7), 'metal', MT, RU, decals=[('front', stripes((50, 44, 40), 2.0))]),
        C('arm', 'finger1', (7, 0, -3.25), (1.5, 4.5, 1.5), 'metal', ST, RU),
        C('arm', 'finger2', (9.5, 0, -3.25), (1.5, 4.5, 1.5), 'metal', ST, RU),
        C('arm', 'finger3', (11.5, 0, -3.25), (1.5, 4.5, 1.5), 'metal', ST, RU),
        C('leg', 'thigh', (1.5, 4, -3), (5, 7, 6), 'metal', RU, (96, 50, 26)),
        C('leg', 'gear', (1, 5.5, -3.75), (1.5, 4, 7.5), 'metal', DK, MT),
        C('leg', 'shin', (1.5, 1.5, -2.75), (4.5, 3, 5.5), 'metal', MT, RU),
        C('leg', 'foot', (.5, 0, -4.5), (6.5, 2.5, 8), 'metal', DK, RU)]
    return HB(head=(0, 25, 0), arm=10, shoulder=25, leg=3.8, hip=11), cubes, humanoid_anim(swing=22, arm=14, bob=.9, sway=2, lean=0, atk_up=-95, speed=.8)

def spore():
    SK, SK2, CL, FG, GL, BN, BK = (104, 86, 140), (70, 58, 104), (40, 86, 70), (48, 160, 140), (255, 214, 70), (200, 196, 180), (60, 44, 48)
    cubes = [
        C('body', 'torso', (-4, 13.5, -2.5), (8, 11.5, 5), 'skin', SK, SK2),
        C('body', 'vest', (-4.5, 16, -3.25), (9, 6, 1), 'cloth', CL, (24, 60, 50), decals=[('front', lines((20, 44, 36), 3, 1, 1.5, 1))]),
        C('body', 'skirt', (-4.5, 9, -3), (9, 5, 6), 'cloth', CL, (24, 60, 50)),
        C('body', 'stem', (-1, 18, 2.5), (2, 3.5, 2), 'fungus', BK, (90, 70, 70)),
        C('body', 'cap1', (-4, 21, .5), (8, 2, 6), 'fungus', FG, (30, 110, 100), decals=[('top', spots(GL, 5, 3))]),
        C('body', 'cap2', (3, 15, 2.5), (4, 1.5, 4), 'fungus', FG, (30, 110, 100), decals=[('top', spots(GL, 2, 4))], sym=True),
        C('head', 'head', (-3, 24.5, -3), (6, 6.5, 6), 'skin', SK, SK2, decals=[('front', eyes(GL, .5, 2.2, 1.75, .75)), ('front', mouth(4.8, (40, 30, 60)))]),
        C('head', 'chin', (-1.5, 23.5, -3.5), (3, 2, 2.5), 'skin', SK2, SK),
        C('head', 'crest', (-6, 31, -5), (12, 2.5, 10), 'fungus', FG, (30, 110, 100), decals=[('top', spots(GL, 9, 7))]),
        C('head', 'antler', (1.5, 33, -.5), (1, 6, 1), 'bone', BN, (140, 130, 110), rot=(0, 0, -20), sym=True),
        C('arm', 'arm', (4, 11, -1.5), (3, 14, 3), 'skin', SK, SK2),
        C('arm', 'brace', (3.75, 11.5, -2), (3.5, 5, 4), 'cloth', CL, (24, 60, 50)),
        C('arm', 'hand', (4, 8.5, -1.75), (3, 3, 3.5), 'skin', SK2, SK),
        C('arm', 'thorn', (5, 2.5, -.5), (1, 6.5, 1), 'bone', BN, (140, 130, 110)),
        C('arm', 'leaf', (3.5, 23, -2.75), (5, 2.5, 5.5), 'fungus', FG, (30, 110, 100)),
        C('leg', 'thigh', (.5, 5.5, -2), (3.5, 6.5, 4), 'skin', SK, SK2),
        C('leg', 'shin', (.25, 1, -1.75), (3.5, 5, 3.5), 'cloth', CL, (24, 60, 50)),
        C('leg', 'foot', (.25, 0, -3.25), (3.5, 1.5, 5.5), 'fungus', BK, (90, 70, 70))]
    return HB(head=(0, 24, 0), arm=5.5, shoulder=24, leg=2, hip=12), cubes, humanoid_anim(swing=36, arm=30, bob=.35, sway=2, lean=-2, speed=1.3)


def ash_born():
    SK, SK2, RK, MG, HN, BR = (44, 38, 40), (30, 26, 28), (72, 66, 76), (255, 120, 30), (70, 60, 70), (96, 44, 30)
    crack = lines((255, 130, 40), 4, 2, 2.6, 1.5)
    cubes = [
        C('body', 'chest', (-6.5, 13, -4), (13, 13, 8), 'skin', SK, SK2, decals=[('front', crack), ('front', core(MG, 4.5, 4.5, 4, 3))]),
        C('body', 'pelvis', (-5, 9.5, -3.5), (10, 4.5, 7), 'metal', RK, BR),
        C('body', 'spine', (-1, 17, 4), (2, 9, 2), 'bone', HN, SK2, rot=(18, 0, 0)),
        C('body', 'spine2', (-4.5, 16, 4), (1.5, 6, 1.5), 'bone', HN, SK2, rot=(16, 0, 12), sym=True),
        C('head', 'head', (-3.5, 25, -5.5), (7, 6.5, 7), 'skin', SK, SK2, decals=[('front', eyes((255, 190, 60), .75, 2.4, 1.75, .75)), ('front', mouth(4.9, (255, 120, 30)))]),
        C('head', 'jaw', (-3.5, 23, -6.5), (7, 2.5, 4.5), 'skin', SK2, SK),
        C('head', 'horn', (2.5, 30, -3), (1.5, 6, 1.5), 'bone', HN, SK2, rot=(0, 0, -25), sym=True),
        C('arm', 'upper', (6.5, 10, -3), (5.5, 16, 6), 'skin', SK, SK2, decals=[('front', crack)]),
        C('arm', 'pad', (6, 23.5, -4), (7, 3.5, 8), 'metal', RK, BR),
        C('arm', 'fist', (6, 5.5, -3.5), (6.5, 5, 7), 'metal', RK, BR, decals=[('front', core(MG, 1.5, 1.5, 3.5, 1.5))]),
        C('arm', 'claw', (6.75, 2, -3), (5, 3.5, 6), 'glow', MG, (255, 200, 80)),
        C('leg', 'thigh', (1, 3.5, -3), (5.5, 9, 6), 'skin', SK, SK2, decals=[('front', crack)]),
        C('leg', 'foot', (.5, 0, -4.5), (6.5, 3.5, 8), 'metal', RK, BR)]
    return HB(head=(0, 25, -1), arm=9.5, shoulder=25), cubes, humanoid_anim(swing=26, arm=20, bob=.8, sway=4, lean=8, speed=.85)

def bone_raider():
    BN, BN2, CL, CL2, SK, DK, GL = (226, 216, 190), (170, 158, 128), (120, 100, 66), (70, 56, 38), (150, 110, 80), (40, 32, 28), (255, 200, 80)
    cubes = [
        C('body', 'torso', (-4.5, 13, -2.75), (9, 12, 5.5), 'cloth', CL, CL2),
        C('body', 'rib', (-4, 15, -3.5), (8, 8, 1), 'bone', BN, BN2, decals=[('front', stripes(DK, 1.5))]),
        C('body', 'pelvis', (-4.5, 9.5, -3), (9, 4, 6), 'cloth', CL2, CL),
        C('body', 'skull', (-1.5, 12, -3.75), (3, 3, 1), 'bone', BN, BN2, decals=[('front', eyes(DK, .4, 1.1, .8, .8, False))]),
        C('head', 'head', (-3.25, 24.5, -3.25), (6.5, 6.5, 6.5), 'skin', SK, (110, 78, 56), decals=[('front', eyes(GL, .75, 2.2, 1.5, .75))]),
        C('head', 'mask', (-3.75, 24.5, -4.25), (7.5, 5, 1.5), 'bone', BN, BN2, decals=[('front', eyes(DK, 1, 1.5, 1.75, 1.5, False))]),
        C('head', 'snout', (-1.5, 24, -6.5), (3, 3, 2.5), 'bone', BN, BN2, decals=[('front', nostrils(.5, DK))]),
        C('head', 'ear', (2, 31, -1.5), (1.5, 5, 1.5), 'bone', BN, BN2, rot=(0, 0, -10), sym=True),
        C('arm', 'arm', (4.5, 11, -1.75), (3.5, 14, 3.5), 'skin', SK, (110, 78, 56)),
        C('arm', 'wrap', (4.25, 16, -2), (4, 6, 4), 'cloth', CL, CL2),
        C('arm', 'hand', (4.5, 8, -2), (3.5, 3.5, 4), 'bone', BN, BN2),
        C('arm', 'pad', (4, 23.5, -2.5), (4, 2.5, 5), 'bone', BN, BN2),
        C('arm', 'spike', (6, 25.5, -.75), (1.5, 4, 1.5), 'bone', BN, BN2),
        C('leg', 'thigh', (.5, 5, -2.25), (4, 7, 4.5), 'cloth', CL, CL2),
        C('leg', 'shin', (.25, 1.5, -2), (4, 4.5, 4), 'bone', BN, BN2),
        C('leg', 'foot', (.25, 0, -3), (4, 2, 6), 'cloth', CL2, CL)]
    return HB(head=(0, 24, 0), arm=6, shoulder=25, leg=2.5, hip=12), cubes, humanoid_anim(swing=34, arm=28, bob=.5, sway=2.5, lean=-1, speed=1.2)

def tide_stalker():
    SK, SK2, BL, FN, GL, CL = (46, 140, 160), (30, 96, 120), (200, 235, 225), (230, 110, 150), (255, 240, 150), (40, 70, 66)
    cubes = [
        C('body', 'torso', (-5, 13, -3), (10, 12, 6), 'skin', SK, SK2),
        C('body', 'belly', (-3.5, 13.5, -3.75), (7, 9, 1), 'skin', BL, (160, 205, 195), decals=[('front', stripes((120, 170, 160), 1.5))]),
        C('body', 'dorsal', (-.5, 14, 3), (1, 11, 4), 'crystal', FN, (255, 190, 200), rot=(14, 0, 0)),
        C('body', 'pelvis', (-4.5, 10, -3), (9, 3.5, 6), 'cloth', CL, (24, 44, 42)),
        C('head', 'head', (-4.5, 24, -4), (9, 6, 7.5), 'skin', SK, SK2, decals=[('front', eyes(GL, .75, 1.6, 2.25, 1.5)), ('front', mouth(4.4, (20, 50, 60), True))]),
        C('head', 'gill', (4.5, 25, -1), (1, 3, 3), 'crystal', FN, (255, 190, 200), sym=True),
        C('head', 'frill', (-.5, 30, -2), (1, 3, 5), 'crystal', FN, (255, 190, 200)),
        C('arm', 'arm', (5, 11, -2), (4, 14, 4), 'skin', SK, SK2),
        C('arm', 'hand', (5, 7.5, -2.5), (4.5, 3.5, 5), 'skin', SK2, SK, decals=[('front', stripes((20, 60, 76), 1.0))]),
        C('arm', 'fin', (9, 12, -.5), (1, 6, 3), 'crystal', FN, (255, 190, 200)),
        C('leg', 'thigh', (.75, 4, -2.5), (4.5, 8, 5), 'skin', SK, SK2),
        C('leg', 'wrap', (.5, 6, -2.75), (5, 2, 5.5), 'cloth', CL, (24, 44, 42)),
        C('leg', 'foot', (.25, 0, -5.5), (5, 2, 8.5), 'skin', SK2, SK, decals=[('top', stripes((20, 60, 76), 1.5))])]
    return HB(head=(0, 24, -1), arm=7.5, shoulder=25, leg=2.8, hip=11), cubes, humanoid_anim(swing=30, arm=22, bob=.6, sway=3.5, lean=3, speed=1.0)

# ---------- weapons ----------
def chainsword():
    GD, DK, ST, LT, RD = (214, 172, 62), (46, 44, 48), (176, 180, 186), (60, 44, 34), (255, 60, 40)
    bones = {'weapon': {'pivot': (0, 8, 0), 'rot': (0, 0, 45)}, 'blade': {'pivot': (0, 8, 0), 'parent': 'weapon'}, 'chain': {'pivot': (0, 15, 0), 'parent': 'weapon'}}
    cubes = [
        C('blade', 'pommel', (-1.5, -5, -1.5), (3, 1.5, 3), 'metal', GD, (150, 110, 40), raw=True),
        C('blade', 'grip', (-1, -3.5, -1.25), (2, 6, 2.5), 'cloth', LT, (30, 22, 18), raw=True),
        C('blade', 'guard', (-3.5, 2.5, -2), (7, 1.5, 4), 'metal', GD, (150, 110, 40), raw=True),
        C('blade', 'engine', (-2, 4, -1.75), (4, 5, 3.5), 'metal', DK, (90, 40, 30), raw=True, decals=[('front', core(RD, 1, 1.5, 2, 1))]),
        C('blade', 'spine', (-1.25, 9, -.75), (2.5, 12, 1.5), 'metal', ST, (110, 114, 120), raw=True),
        C('blade', 'tip', (-1, 21, -.75), (2, 1.5, 1.5), 'metal', ST, (110, 114, 120), raw=True),
        C('chain', 'teethL', (-2.75, 9, -1.25), (1.5, 12, 2.5), 'metal', DK, (110, 114, 120), raw=True, decals=[('front', stripes((190, 194, 200), 1.0)), ('left', stripes((190, 194, 200), 1.0))]),
        C('chain', 'teethR', (1.25, 9, -1.25), (1.5, 12, 2.5), 'metal', DK, (110, 114, 120), raw=True, decals=[('front', stripes((190, 194, 200), 1.0)), ('right', stripes((190, 194, 200), 1.0))])]
    anims = {"format_version": "1.8.0", "animations": {
        "idle": {"loop": True, "animation_length": .3, "bones": {"chain": {"position": {"0.0": [0, 0, 0], "0.15": [0, .6, 0], "0.3": [0, 0, 0]}},
                                                                "blade": {"rotation": {"0.0": [0, 0, 0], "0.075": [.8, 0, .4], "0.225": [-.8, 0, -.4], "0.3": [0, 0, 0]}}}},
        "slash": {"loop": "play_once", "animation_length": .4, "bones": {"weapon": {"rotation": {"0.0": [0, 0, 0], "0.12": [0, 0, -35], "0.3": [0, 0, 25], "0.4": [0, 0, 0]}},
                                                                         "chain": {"position": {"0.0": [0, 0, 0], "0.1": [0, 1.2, 0], "0.2": [0, 0, 0], "0.3": [0, 1.2, 0], "0.4": [0, 0, 0]}}}}}}
    return bones, cubes, anims

def bolter():
    DK, ST, GD, LT, RD, GL = (58, 60, 66), (140, 144, 150), (214, 172, 62), (60, 44, 34), (255, 60, 40), (255, 150, 60)
    bones = {'weapon': {'pivot': (0, 8, 0), 'rot': (0, 0, -45)}, 'gun': {'pivot': (0, 8, 0), 'parent': 'weapon'}, 'flash': {'pivot': (18, 8, 0), 'parent': 'gun'}}
    cubes = [
        C('gun', 'stock', (-11, 6, -1.5), (5, 4.5, 3), 'cloth', LT, (30, 22, 18), raw=True),
        C('gun', 'receiver', (-6, 6, -1.75), (10, 4.5, 3.5), 'metal', DK, (90, 40, 30), raw=True, decals=[('front', stripes((214, 172, 62), 4.5)), ('left', core(RD, 7, 1.7, .75, .75))]),
        C('gun', 'rail', (-3, 10.5, -1.25), (7, 2, 2.5), 'metal', ST, (90, 94, 100), raw=True),
        C('gun', 'lens', (4, 10.75, -.9), (.5, 1.5, 1.8), 'glow', (255, 80, 60), (255, 190, 120), raw=True),
        C('gun', 'shroud', (4, 6.75, -1.5), (7, 3, 3), 'metal', DK, (90, 40, 30), raw=True, decals=[('front', stripes((10, 10, 10), 1.0)), ('top', stripes((10, 10, 10), 1.0))]),
        C('gun', 'barrel', (11, 7.25, -.75), (4, 1.5, 1.5), 'metal', ST, (90, 94, 100), raw=True),
        C('gun', 'muzzle', (14.5, 6.75, -1.25), (2, 2.5, 2.5), 'metal', DK, (90, 40, 30), raw=True),
        C('gun', 'mag', (-2, 1.5, -1.25), (4, 4.5, 2.5), 'metal', (110, 82, 48), (70, 50, 30), raw=True, decals=[('front', core((255, 190, 90), .75, 1.0, 2.5, 1))]),
        C('gun', 'grip', (-5.5, 2.5, -1), (2.5, 4, 2), 'cloth', (30, 30, 34), (20, 20, 24), raw=True),
        C('gun', 'eagle', (-4, 9.9, -1.9), (2.5, .75, 3.8), 'metal', GD, (150, 110, 40), raw=True),
        C('flash', 'flash', (17, 6.5, -1.5), (3, 3, 3), 'glow', GL, (255, 240, 160), raw=True)]
    anims = {"format_version": "1.8.0", "animations": {
        "idle": {"loop": True, "animation_length": 2.0, "bones": {"flash": {"scale": {"0.0": [0, 0, 0]}}, "gun": {"position": {"0.0": [0, 0, 0], "1.0": [0, .15, 0], "2.0": [0, 0, 0]}}}},
        "shoot": {"loop": "play_once", "animation_length": .35, "bones": {
            "flash": {"scale": {"0.0": [1.4, 1.4, 1.4], "0.06": [.6, .6, .6], "0.1": [0, 0, 0]}},
            "gun": {"position": {"0.0": [0, 0, 0], "0.04": [-2.2, 0, 0], "0.35": [0, 0, 0]}, "rotation": {"0.0": [0, 0, 0], "0.04": [0, 0, -7], "0.35": [0, 0, 0]}}}}}}
    return bones, cubes, anims

if __name__ == '__main__':
    for name, fn, dims in (('ork', ork, (128, 4)), ('frost_walker', frost, (128, 4)), ('rust_automaton', automaton, (128, 4)), ('spore_hunter', spore, (128, 4)), ('ash_born', ash_born, (128, 4)), ('bone_raider', bone_raider, (128, 4)), ('tide_stalker', tide_stalker, (128, 4))):
        bones, cubes, anim = fn(); ex, uvs, img = build(name, 'entity', dims[0], dims[1], bones, cubes)
        check_uv(f'{RES}geo/entity/{name}.geo.json', dims[0]); check_anim(bones, anim); save_anim('entity', name, anim)
    for name, fn in (('chainsword', chainsword), ('bolter', bolter)):
        bones, cubes, anim = fn(); build(name, 'item', 64, 8, bones, cubes); check_uv(f'{RES}geo/item/{name}.geo.json', 64)
        check_anim(bones, anim); save_anim('item', name, anim)
    print('geo ok')
