import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
RES = 'src/main/resources/assets/hammercraft/'
def view(kind, name, G, S, side=False, P=8):
    geo = json.load(open(f'{RES}geo/{kind}/{name}.geo.json'))['minecraft:geometry'][0]; tex = Image.open(f'{RES}textures/{kind}/{name}.png')
    cubes = [(b['name'], c) for b in geo['bones'] for c in b['cubes']]
    W, H = 44*P, 40*P; im = Image.new('RGBA', (W, H), (36, 38, 44, 255))
    key = (lambda c: -c[1]['origin'][0]-c[1]['size'][0]) if side else (lambda c: -c[1]['origin'][2])
    for b, c in sorted(cubes, key=lambda c: c[1]['origin'][2] if not side else -c[1]['origin'][0]):
        pass
    order = sorted(cubes, key=(lambda c: -c[1]['origin'][2]) if not side else (lambda c: c[1]['origin'][0]))
    from texlib import faces
    for b, c in order:
        w, h, d = c['size']; u, v = c['uv']; F = faces(u, v, w, h, d, S)
        if side: box = F['right']; ww = d; ox = c['origin'][2]; 
        else: box = F['front']; ww = w; ox = c['origin'][0]
        f = tex.crop((box[0], box[1], box[2]+1, box[3]+1)).resize((max(1, int(ww*P)), max(1, int(h*P))), 0)
        if (not side and c.get('mirror')) : f = f.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(f, (int(W/2+ox*P), int(H-4*P-(c['origin'][1]+h)*P)))
    return im
if __name__ == '__main__':
    S = '/tmp/claude-0/-home-claude/184ab889-413f-528a-955f-68f77e5beac4/scratchpad/'
    names = ['ork', 'frost_walker', 'rust_automaton', 'spore_hunter', 'ash_born', 'bone_raider', 'tide_stalker']
    sheet = Image.new('RGBA', (7*352, 2*320+10), (36, 38, 44, 255))
    for i, n in enumerate(names):
        sheet.alpha_composite(view('entity', n, 128, 4), (i*352, 0)); sheet.alpha_composite(view('entity', n, 128, 4, True), (i*352, 325))
    sheet.save(S+'mobs.png')
    w = Image.new('RGBA', (2*352, 320), (36, 38, 44, 255))
    for i, n in enumerate(['chainsword', 'bolter']): w.alpha_composite(view('item', n, 64, 8), (i*352, 0))
    w.save(S+'weapons.png')
