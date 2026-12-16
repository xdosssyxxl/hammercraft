import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
from texlib import *
A = 'src/main/resources/assets/hammercraft/textures/'
N = 32

def newim(): im = Image.new('RGBA', (N, N)); return im, im.load()
def dot(px, x, y, c): px[x % N, y % N] = c
def pebble(px, x, y, w, h, c):
    for i in range(w):
        for j in range(h):
            dot(px, x+i, y+j, col(c, 24 if (i == 0 or j == 0) else (-34 if (i == w-1 or j == h-1) else 0)))
def crack(px, r, x, y, n, c):
    for _ in range(n):
        dot(px, x, y, col(c, -64)); dot(px, x+1, y+1, col(c, 20))
        x += r.choice((-1, 0, 0, 1)); y += 1 if r.random() < .8 else 0

def ground(top, acc, seed):
    im, px = newim(); r = random.Random(seed); f = fbm(seed)
    for x in range(N):
        for y in range(N):
            t = f(x/N, y/N); px[x, y] = col(mix(top, acc, t*1.1-.1), r.randint(-6, 6)+int((t-.5)*22))
    for _ in range(52):
        x, y = r.randrange(N), r.randrange(N); L = r.randint(2, 4); c = acc if r.random() < .5 else top
        for i in range(L): dot(px, x, y-i, col(c, r.randint(10, 32) if i == L-1 else r.randint(-24, -4)))
    for _ in range(7): pebble(px, r.randrange(N), r.randrange(N), r.choice((2, 3)), 2, mix(top, acc, .5))
    return im

def soil(a, b, seed):
    im, px = newim(); r = random.Random(seed); f = fbm(seed)
    for x in range(N):
        for y in range(N):
            t = f(x/N, y/N); px[x, y] = col(mix(a, b, t*.8), r.randint(-7, 7)+int((t-.5)*20))
    for _ in range(10): pebble(px, r.randrange(N), r.randrange(N), r.choice((2, 3, 3)), r.choice((2, 3)), mix(a, b, .6))
    for _ in range(36): dot(px, r.randrange(N), r.randrange(N), col(b, r.randint(5, 30)))
    for _ in range(4):
        x, y = r.randrange(N), r.randrange(N)
        for i in range(r.randint(4, 8)): dot(px, x+i, y+(i//3), col(b, -40))
    return im

def rock(base, acc, seed):
    im, px = newim(); r = random.Random(seed); f = fbm(seed)
    for x in range(N):
        for y in range(N):
            t = f(x/N, y/N); band = math.sin((y+t*9)*math.pi/4)*7
            px[x, y] = col(mix(base, acc, t*.7), int(band)+r.randint(-7, 7)+int((t-.5)*26))
    for _ in range(3): crack(px, r, r.randrange(N), r.randrange(N//2), r.randint(8, 14), base)
    for _ in range(30): dot(px, r.randrange(N), r.randrange(N), col(acc, r.randint(0, 26)))
    return im

def brick(base, mortar, seed):
    im, px = newim(); r = random.Random(seed); f = fbm(seed)
    tint = {(i, j): r.randint(-16, 16) for i in range(3) for j in range(4)}
    for x in range(N):
        for y in range(N):
            row, ry = y//8, y % 8; off = 8*(row % 2); bx = (x+off) % 16; bid = (((x+off)//16) % 2, row)
            t = f(x/N, y/N)
            if ry == 7 or bx == 15:
                px[x, y] = col(mortar, r.randint(-8, 8)+(8 if ry == 7 and bx != 15 else 0)); continue
            k = tint[bid]+int((t-.5)*26)+r.randint(-6, 6)
            if ry == 0: k += 24
            if bx == 0: k += 14
            if ry == 6: k -= 26
            if bx == 14: k -= 18
            px[x, y] = col(base, k)
    for _ in range(10):
        x, y = r.randrange(N), r.randrange(N)
        if y % 8 < 7: dot(px, x, y, col(base, -50)); dot(px, x+1, y, col(base, -30))
    return im

def ore(rbase, racc, gem, seed):
    im = rock(rbase, racc, seed); px = im.load(); r = random.Random(seed+7); spots = []
    while len(spots) < 5:
        x, y = r.randrange(4, N-4), r.randrange(4, N-4)
        if all(abs(x-a)+abs(y-b) > 10 for a, b in spots): spots.append((x, y))
    for cx, cy in spots:
        for dx in range(-3, 4):
            for dy in range(-4, 5):
                dist = abs(dx)/2.0+abs(dy)/3.0
                if dist <= 1.0: dot(px, cx+dx, cy+dy, col(gem, -dx*8-dy*4+(24 if dist < .4 else 0)+r.randint(-6, 6)))
                elif dist <= 1.5: dot(px, cx+dx, cy+dy, col(mix(rbase, gem, .28)))
        dot(px, cx-1, cy-1, (255, 255, 255, 255))
    return im

def pillar(a, b, seed, kind):
    im, px = newim(); r = random.Random(seed); f = fbm(seed); st = Noise(16, seed+9)
    drips = [r.randrange(N) for _ in range(5)]; cols = [r.randrange(N) for _ in range(5)]
    for x in range(N):
        for y in range(N):
            t = .7*st.at(x/N, 0)+.3*f(x/N, y/N); k = r.randint(-6, 6)+int((t-.5)*30)
            c = mix(a, b, t*1.1-.05)
            if kind == 'bone':
                if y % 16 in (0, 15): k -= 36
                elif y % 16 in (1, 14): k += 14
            elif kind == 'wreck':
                if y % 8 == 7: k -= 40
                elif y % 8 == 0: k += 20
                if x in drips and (y*3+x) % 11 < 8: c = mix(c, (170, 80, 30), .6)
                if (x % 16 in (2, 13)) and y % 8 in (2, 5): c = (150, 148, 140); k = 30 if y % 8 == 2 else -20
            elif kind == 'trunk':
                if x in cols and (y+x*5) % 9 < 6: k -= 44
                if f(x/N*2 % 1, y/N*2 % 1) > .62: c = mix(c, (96, 150, 110), .6)
            px[x, y] = col(c, k)
    return im

def crystal(a, b, seed):
    im, px = newim(); r = random.Random(seed); f = fbm(seed)
    for x in range(N):
        for y in range(N):
            t = (x+y*.6)/(N*1.6); c = mix(a, b, t+(f(x/N, y/N)-.5)*.3); k = (((x+2*y)//7) % 3-1)*12+r.randint(-4, 4)
            d = math.hypot(x-16, y-16); c = mix(c, (255, 255, 255), max(0, 1-d/15)*.55)
            if (x-y) % 13 == 0: k += 30
            if r.random() < .012: c = (255, 255, 255)
            px[x, y] = col(c, k)
    return im

def cap(a, b, seed):
    im, px = newim(); r = random.Random(seed); f = fbm(seed)
    for x in range(N):
        for y in range(N):
            t = f(x/N, y/N); px[x, y] = col(mix(a, (20, 60, 70), t*.5), r.randint(-6, 6))
    for _ in range(6):
        cx, cy, rad = r.randrange(N), r.randrange(N), r.randint(2, 4)
        for dx in range(-rad, rad+1):
            for dy in range(-rad, rad+1):
                dd = math.hypot(dx, dy)
                if dd <= rad: dot(px, cx+dx, cy+dy, col(mix(b, (255, 255, 200), max(0, 1-dd/rad)*.6), -int(dd*5)))
                elif dd <= rad+1: dot(px, cx+dx, cy+dy, col(mix(a, b, .3), -10))
    return im

def beacon():
    im, px = newim(); r = random.Random(3)
    for x in range(N):
        for y in range(N): px[x, y] = col((58, 58, 66), r.randint(-6, 6)+int(10-20*y/N))
    d = ImageDraw.Draw(im)
    for i, c in enumerate([(30, 30, 34), (140, 112, 50), (86, 86, 94)]): d.rectangle((i, i, N-1-i, N-1-i), outline=col(c, 0))
    for x, y in ((4, 4), (N-6, 4), (4, N-6), (N-6, N-6)):
        d.rectangle((x, y, x+1, y+1), fill=col((170, 168, 160), 20)); px[x, y+2] = col((30, 30, 30))
    for rr, c in ((11, (60, 24, 90)), (8, (130, 50, 180)), (5, (210, 140, 255)), (2, (255, 240, 255))):
        d.polygon([(16, 16-rr), (16+rr, 16), (16, 16+rr), (16-rr, 16)], fill=col(c))
    for _ in range(14): x, y = r.randrange(6, 26), r.randrange(6, 26); px[x, y] = col(mix((140, 60, 200), (255, 255, 255), r.random()*.6))
    return im

# ---------- items ----------
def poly(im, pts, base, hi=30, lo=-45, seed=0):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255); mp = m.load(); px = im.load(); r = random.Random(seed)
    ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
    inside = lambda x, y: 0 <= x < im.width and 0 <= y < im.height and mp[x, y]
    for x in range(im.width):
        for y in range(im.height):
            if not mp[x, y]: continue
            edge = not (inside(x-1, y) and inside(x+1, y) and inside(x, y-1) and inside(x, y+1))
            if edge: px[x, y] = col(base, -75); continue
            k = hi+(lo-hi)*(y-y0)/max(1, y1-y0)+r.randint(-5, 5)
            if not (inside(x-1, y-1) and inside(x-1, y) and inside(x, y-1)) or not (inside(x-2, y) and inside(x, y-2)): k += 22
            px[x, y] = col(base, k)

def rect(im, x0, y0, x1, y1, base, **kw): poly(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], base, **kw)
def glow(im, cx, cy, rad, c):
    px = im.load()
    for x in range(int(cx-rad), int(cx+rad)+1):
        for y in range(int(cy-rad), int(cy+rad)+1):
            d = math.hypot(x-cx, y-cy)
            if d <= rad and 0 <= x < im.width and 0 <= y < im.height and px[x, y][3] == 0 or (d <= rad*.55 and 0 <= x < im.width and 0 <= y < im.height):
                a = max(0, 1-d/rad); old = px[x, y]
                px[x, y] = col(mix(old[:3] if old[3] else c, c, a), 0) if old[3] else (c[0], c[1], c[2], int(120*a))
def item(): return Image.new('RGBA', (N, N))
def gear(cx, cy, ro, ri, teeth):
    pts = []
    for i in range(teeth):
        a = i*2*math.pi/teeth; s = math.pi/teeth
        for ang, rad in ((a-s*.55, ri), (a-s*.3, ro), (a+s*.3, ro), (a+s*.55, ri)): pts.append((cx+rad*math.cos(ang), cy+rad*math.sin(ang)))
    return pts

def i_ceramite():
    im = item(); poly(im, [(6, 9), (16, 4), (26, 9), (26, 22), (16, 28), (6, 22)], (196, 200, 206), seed=1)
    poly(im, [(9, 11), (16, 7), (23, 11), (23, 20), (16, 25), (9, 20)], (168, 172, 180), hi=10, lo=-25, seed=2)
    for x, y in ((8, 11), (23, 11), (8, 20), (23, 20)): im.putpixel((x, y), (70, 70, 74, 255))
    for i in range(7): im.putpixel((12+i, 18-i), (240, 242, 246, 255))
    return im
def i_warp_cell():
    im = item(); rect(im, 12, 6, 20, 26, (110, 36, 160), hi=40, lo=-30, seed=3)
    rect(im, 10, 3, 22, 7, (96, 98, 106), seed=4); rect(im, 10, 25, 22, 29, (96, 98, 106), seed=5)
    px = im.load()
    for y in range(8, 25): px[16, y] = (240, 200, 255, 255); px[15, y] = (200, 120, 250, 255)
    for i in range(8, 24, 3): px[13 + (i % 4), i] = (255, 220, 255, 255)
    return im
def i_bolt():
    im = item(); rect(im, 12, 13, 20, 28, (214, 172, 62), seed=6); poly(im, [(12, 13), (16, 3), (20, 13)], (170, 176, 184), seed=7)
    px = im.load()
    for x in range(13, 20): px[x, 24] = (130, 100, 30, 255); px[x, 17] = (240, 200, 90, 255)
    return im
def i_scrap():
    im = item(); poly(im, [(3, 22), (7, 11), (14, 7), (21, 10), (28, 17), (26, 27), (15, 29), (6, 27)], (126, 120, 112), seed=8)
    poly(im, [(10, 14), (16, 12), (21, 16), (17, 21), (11, 20)], (150, 90, 52), hi=15, lo=-30, seed=9)
    px = im.load(); px[8, 23] = px[24, 22] = (40, 38, 36, 255); px[14, 16] = (210, 150, 90, 255)
    return im
def i_cryo():
    im = item(); poly(im, [(16, 2), (24, 9), (22, 26), (16, 30), (10, 26), (8, 9)], (138, 212, 244), seed=10)
    poly(im, [(16, 2), (24, 9), (22, 26), (16, 30)], (170, 232, 255), hi=20, lo=-20, seed=11)
    px = im.load()
    for y in range(8, 24): px[13, y] = (240, 252, 255, 255)
    return im
def i_mech():
    im = item(); poly(im, gear(16, 16, 14, 10.5, 10), (168, 112, 62), seed=12)
    poly(im, [(16+7*math.cos(i*math.pi/8), 16+7*math.sin(i*math.pi/8)) for i in range(16)], (86, 66, 50), hi=0, lo=-20, seed=13)
    poly(im, [(16+3.6*math.cos(i*math.pi/6), 16+3.6*math.sin(i*math.pi/6)) for i in range(12)], (96, 240, 220), hi=40, lo=0, seed=14)
    return im
def i_amber():
    im = item(); poly(im, [(16, 2), (24, 14), (26, 22), (21, 29), (11, 29), (6, 22), (8, 14)], (236, 160, 46), seed=15)
    px = im.load(); r = random.Random(5)
    for _ in range(9): x, y = r.randint(11, 21), r.randint(14, 26); px[x, y] = (120, 60, 20, 255); px[x+1, y] = (255, 230, 120, 255)
    return im
def i_stim():
    im = item(); rect(im, 9, 10, 23, 24, (204, 226, 232), seed=16); rect(im, 10, 15, 22, 23, (200, 40, 80), hi=30, lo=-40, seed=17)
    rect(im, 12, 3, 20, 10, (60, 62, 70), seed=18); rect(im, 15, 24, 17, 31, (170, 176, 184), hi=10, lo=-10, seed=19)
    rect(im, 7, 9, 25, 11, (80, 82, 90), seed=20)
    return im
def vial(liquid, gold=False):
    im = item(); rect(im, 10, 9, 22, 28, (190, 214, 224), seed=21); rect(im, 11, 14, 21, 27, liquid, hi=35, lo=-35, seed=22)
    rect(im, 12, 3, 20, 9, (212, 176, 70) if gold else (70, 72, 80), seed=23)
    if gold: rect(im, 8, 7, 24, 10, (236, 200, 90), seed=24)
    px = im.load()
    for y in range(16, 26): px[13, y] = col(mix(liquid, (255, 255, 255), .6))
    return im

def i_ember():
    im = item(); poly(im, [(16, 3), (25, 10), (26, 20), (16, 29), (6, 20), (7, 10)], (60, 34, 30), seed=30)
    poly(im, [(16, 8), (21, 13), (21, 20), (16, 25), (11, 20), (11, 13)], (255, 120, 30), hi=40, lo=-10, seed=31)
    px = im.load()
    for x, y in ((14, 12), (17, 15), (15, 19)): px[x, y] = (255, 230, 140, 255)
    return im
def i_relic():
    im = item(); poly(im, [(10, 4), (22, 4), (24, 12), (20, 17), (22, 28), (10, 28), (12, 17), (8, 12)], (226, 220, 196), seed=32)
    px = im.load()
    for x in range(12, 21): px[x, 11] = (60, 54, 44, 255)
    for x, y in ((13, 9), (18, 9)): px[x, y] = (40, 34, 30, 255); px[x+1, y] = (40, 34, 30, 255)
    for y in range(18, 27): px[16, y] = (150, 140, 116, 255)
    return im
def i_pearl():
    im = item(); poly(im, gear(16, 16, 11, 10, 14), (236, 240, 244), hi=40, lo=-30, seed=33)
    poly(im, [(16+7*math.cos(i*math.pi/8), 16+7*math.sin(i*math.pi/8)) for i in range(16)], (170, 236, 232), hi=30, lo=-10, seed=34)
    px = im.load(); px[12, 11] = px[13, 11] = px[12, 12] = (255, 255, 255, 255)
    return im

def build_all():
    sys.path.insert(0, os.path.dirname(__file__))
    import planets
    out = {}
    for i, pl in enumerate(planets.PLANETS):
        for j, (bid, ru, kind, ca, cb, light, hard, drop, fam) in enumerate(planets.block_rows(pl)):
            seed = 100 + i*20 + j
            if kind == 'top': im = ground(ca, cb, seed)
            elif kind == 'soil': im = soil(ca, cb, seed)
            elif kind == 'rock': im = rock(ca, cb, seed)
            elif kind == 'brick': im = brick(ca, cb, seed)
            elif kind == 'ore': im = ore(ca, cb, pl['ore'][2], seed)
            elif kind == 'crystal': im = crystal(ca, cb, seed)
            elif kind == 'cap': im = cap(ca, cb, seed)
            else: im = pillar(ca, cb, seed, kind)
            out['block/'+bid] = im
    out['block/warp_beacon'] = beacon()
    for k, fn in {'ceramite': i_ceramite, 'warp_cell': i_warp_cell, 'bolt': i_bolt, 'scrap': i_scrap, 'cryo_crystal': i_cryo,
                  'old_mechanism': i_mech, 'spore_amber': i_amber, 'stim': i_stim, 'ember_core': i_ember, 'bone_relic': i_relic,
                  'tide_pearl': i_pearl}.items(): out['item/'+k] = fn()
    out['item/gene_seed_1'] = vial((90, 200, 90)); out['item/gene_seed_2'] = vial((80, 160, 220)); out['item/gene_seed_3'] = vial((220, 90, 90))
    out['item/primarch_sample'] = vial((255, 210, 70), True)
    return out

if __name__ == '__main__':
    for k, im in build_all().items():
        os.makedirs(os.path.dirname(A+k), exist_ok=True); im.save(A+k+'.png')
    print('saved')
