import random
from PIL import Image, ImageDraw

def clamp(v): return max(0, min(255, int(v)))
def col(c, k=0): return (clamp(c[0]+k), clamp(c[1]+k), clamp(c[2]+k), 255)
def mix(a, b, t):
    t = max(0.0, min(1.0, t)); return tuple(clamp(a[i]*(1-t)+b[i]*t) for i in range(3))

class Noise:
    def __init__(self, cells, seed):
        r = random.Random(seed); self.n = cells
        self.g = [[r.random() for _ in range(cells)] for _ in range(cells)]
    def at(self, u, v):
        n = self.n; x = u*n; y = v*n
        x0, y0 = int(x) % n, int(y) % n; x1, y1 = (x0+1) % n, (y0+1) % n
        fx, fy = x-int(x), y-int(y); fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy)
        g = self.g
        return (g[y0][x0]*(1-fx)+g[y0][x1]*fx)*(1-fy)+(g[y1][x0]*(1-fx)+g[y1][x1]*fx)*fy

def fbm(seed, cells=(2, 4, 8, 16)):
    ns = [Noise(c, seed+i) for i, c in enumerate(cells)]; w = [0.4, 0.3, 0.2, 0.1]
    return lambda u, v: sum(n.at(u, v)*w[i] for i, n in enumerate(ns))

def faces(u, v, w, h, d, S):
    b = lambda x, y, W, H: (int(x*S), int(y*S), int((x+W)*S)-1, int((y+H)*S)-1)
    return {'top': b(u+d, v, w, d), 'bottom': b(u+d+w, v, w, d), 'right': b(u, v+d, d, h),
            'front': b(u+d, v+d, w, h), 'left': b(u+d+w, v+d, d, h), 'back': b(u+2*d+w, v+d, w, h)}

def R(img, box, S, x, y, w, h, c):
    c = c if len(c) == 4 else tuple(c)+(255,)
    x0, y0 = int(box[0]+x*S), int(box[1]+y*S)
    x1, y1 = max(x0, int(box[0]+(x+w)*S)-1), max(y0, int(box[1]+(y+h)*S)-1)
    ImageDraw.Draw(img).rectangle((x0, y0, x1, y1), fill=c)

SHADE = {'top': 26, 'bottom': -40, 'front': 0, 'back': -16, 'right': 8, 'left': -8}

def paint_box(img, uv, size, kind, base, acc, S, seed, decals=()):
    u, v = uv; w, h, d = size
    F = faces(u, v, w, h, d, S); r = random.Random(seed); f = fbm(seed); px = img.load()
    dims = {'front': (w, h), 'back': (w, h), 'left': (d, h), 'right': (d, h), 'top': (w, d), 'bottom': (w, d)}
    for name, (x0, y0, x1, y1) in F.items():
        W, H = x1-x0+1, y1-y0+1
        for x in range(x0, x1+1):
            for y in range(y0, y1+1):
                rx, ry = (x-x0)/max(1, W-1), (y-y0)/max(1, H-1)
                n = f(x/img.width*3 % 1, y/img.height*3 % 1)
                k = SHADE[name]-10*ry+r.randint(-5, 5)
                if kind == 'skin':
                    c = mix(base, acc, n*1.2-.1); k += (n-.5)*18
                    if r.random() < .015: k -= 18
                elif kind == 'metal':
                    c = base; k += ((y//2) % 3-1)*4
                    n2 = f((x*2+50)/img.width*3 % 1, (y*2)/img.height*3 % 1)
                    if n2 > .6: c = mix(base, acc, (n2-.6)*5)
                    if ry < 2/H: k += 22
                    if rx > 1-2/W or ry > 1-2/H: k -= 18
                elif kind == 'cloth':
                    c = mix(base, acc, n*.8); k += 7 if (x//2+y//2) % 2 == 0 else -5
                elif kind == 'bone':
                    c = mix(base, acc, n); k += -9 if x % 5 == 0 else 0
                elif kind == 'crystal':
                    c = mix(base, acc, .5*ry+.25*n); k += (((x+2*y)//(S*3)) % 3-1)*14
                    if r.random() < .01: c = (255, 255, 255)
                elif kind == 'fungus':
                    c = mix(base, acc, n*.9); k += (n-.5)*16
                else:  # glow
                    c = mix(base, acc, rx*.3+ry*.3); k += 12
                if x in (x0, x1) or y in (y0, y1): k -= 22
                px[x, y] = col(c, k)
        if kind == 'metal' and W >= 5*S and H >= 5*S:
            for rx_, ry_ in ((S, S), (W-S-2, S), (S, H-S-2), (W-S-2, H-S-2)):
                for i in range(2):
                    for j in range(2):
                        px[x0+rx_+i, y0+ry_+j] = col((150, 148, 140), 40 if i+j == 0 else (-30 if i+j == 2 else 0))
        if kind in ('metal', 'skin') and W > 5*S and H > 3*S:
            for _ in range(max(1, W*H//(S*S*40))):
                x = r.randint(x0+2, x1-4); y = r.randint(y0+2, y1-2)
                for i in range(r.randint(2, 5)):
                    if x+i <= x1: px[x+i, y] = col(base if kind == 'metal' else acc, 45 if kind == 'metal' else -35)
    for face, fn in decals:
        fw, fh = dims[face]; fn(img, F[face], S, fw, fh)

def pack(rects, G):
    order = sorted(rects, key=lambda r: -r[2]); x = y = rowh = 0; out = {}
    for k, w, h in order:
        if x+w > G: x = 0; y += rowh; rowh = 0
        out[k] = (x, y); x += w; rowh = max(rowh, h)
    assert y+rowh <= G, 'texture too small: need %d' % (y+rowh)
    return out
