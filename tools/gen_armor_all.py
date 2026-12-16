import re, os, subprocess, sys
src = open(os.path.join(os.path.dirname(__file__), 'amber_armor.py'), encoding='utf-8').read()
EMB = '''
import math
SHAPE = 'diamond'
def emb(d, cx, cy, r, fill=None, outline=None):
    if SHAPE == 'circle':
        d.ellipse((cx-r*.8, cy-r*.8, cx+r*.8, cy+r*.8), fill=fill, outline=outline); return
    if SHAPE == 'diamond': pts = [(cx, cy-r), (cx+r*.75, cy), (cx, cy+r), (cx-r*.75, cy)]
    elif SHAPE == 'triangle': pts = [(cx, cy-r), (cx+r*.9, cy+r*.7), (cx-r*.9, cy+r*.7)]
    elif SHAPE == 'hex': pts = [(cx+r*math.cos(a*math.pi/3), cy+r*math.sin(a*math.pi/3)) for a in range(6)]
    elif SHAPE == 'chevron': pts = [(cx-r, cy-r*.6), (cx, cy+r*.1), (cx+r, cy-r*.6), (cx+r, cy+r*.1), (cx, cy+r), (cx-r, cy+r*.1)]
    else:
        w = r*.35; pts = [(cx-w, cy-r), (cx+w, cy-r), (cx+w, cy-w), (cx+r, cy-w), (cx+r, cy+w), (cx+w, cy+w), (cx+w, cy+r), (cx-w, cy+r), (cx-w, cy+w), (cx-r, cy+w), (cx-r, cy-w), (cx-w, cy-w)]
    d.polygon(pts, fill=fill, outline=outline)
'''
REPL = [("d.polygon([(16,8),(25,18),(16,28),(7,18)],fill=cl(T,-8),outline=cl(BR,25))", "emb(d,16,18,10,cl(T,-8),cl(BR,25))"),
        ("d.polygon([(16,12),(21,18),(16,24),(11,18)],outline=cl(BR,-20))", "emb(d,16,18,6,None,cl(BR,-20))"),
        ("d.polygon([(cx,3),(cx+4,7),(cx,11),(cx-4,7)],outline=cl(BR,35))", "emb(d,cx,7,4,None,cl(BR,35))"),
        ("d.polygon([(15,10),(20,15),(15,20),(10,15)],fill=cl(T,-8),outline=cl(BR,25))", "emb(d,15,15,5,cl(T,-8),cl(BR,25))")]
LEG = {  # id: (M, T, U, G, BR, ST, shape, seed)
    'amber_guard': ((138, 88, 30), (22, 52, 56), (36, 33, 32), (112, 225, 205), (150, 122, 70), (128, 124, 116), 'diamond', 12),
    'jade_spears': ((44, 98, 62), (34, 38, 46), (30, 32, 34), (255, 200, 90), (176, 120, 60), (128, 124, 116), 'triangle', 21),
    'ash_owls': ((122, 108, 88), (60, 42, 32), (38, 34, 32), (240, 225, 170), (186, 164, 112), (128, 124, 116), 'circle', 22),
    'tide_watch': ((26, 92, 106), (176, 170, 150), (30, 36, 40), (130, 230, 255), (200, 196, 180), (128, 124, 116), 'hex', 23),
    'dawn_herons': ((158, 84, 104), (54, 52, 76), (36, 32, 40), (255, 214, 235), (204, 172, 120), (128, 124, 116), 'chevron', 24),
    'moss_serpents': ((94, 120, 34), (46, 36, 24), (34, 32, 26), (220, 255, 90), (152, 122, 62), (128, 124, 116), 'cross', 25)}
for lid, (M, T, U, G, BR, ST, shape, seed) in LEG.items():
    s = src.replace('from PIL import Image, ImageDraw, ImageFont\n', 'from PIL import Image, ImageDraw, ImageFont\n'+EMB, 1)
    s = s.replace("SHAPE = 'diamond'", "SHAPE = '%s'" % shape, 1)
    s = re.sub(r'random\.seed\(\d+\); S=4', 'random.seed(%d); S=4' % seed, s, count=1)
    s = re.sub(r'M=\(.*?\); T=\(.*?\); U=\(.*?\); G=\(.*?\); BR=\(.*?\); ST=\(.*?\)\n',
               'M=%s; T=%s; U=%s; G=%s; BR=%s; ST=%s\n' % (M, T, U, G, BR, ST), s, count=1)
    for o, n in REPL: s = s.replace(o, n)
    s = s.replace('amber_guard', lid)
    open('/tmp/armor_%s.py' % lid, 'w', encoding='utf-8').write(s)
    subprocess.run([sys.executable, '/tmp/armor_%s.py' % lid], check=True)
    print(lid, 'ok')
