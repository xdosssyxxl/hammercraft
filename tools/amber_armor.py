import random
from PIL import Image, ImageDraw, ImageFont
random.seed(12); S=4
M=(138,88,30); T=(22,52,56); U=(36,33,32); G=(112,225,205); BR=(150,122,70); ST=(128,124,116)
def cl(c,k): return tuple(max(0,min(255,int(v+k))) for v in c)+(255,)
def plate(d,x0,y0,x1,y1,c,rivets=True,wear=1.0):
    w,h=x1-x0+1,y1-y0+1
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            d.point((x,y),fill=cl(c,14-30*(y-y0)/max(1,h-1)+random.randint(-7,7)))
    d.line((x0,y0,x1,y0),fill=cl(c,38)); d.line((x0,y0,x0,y1),fill=cl(c,18))
    d.line((x0,y1,x1,y1),fill=cl(c,-55)); d.line((x1,y0,x1,y1),fill=cl(c,-40))
    n=int(w*h*wear)
    for _ in range(n//45):   # scratches
        x,y=random.randint(x0+1,max(x0+1,x1-3)),random.randint(y0+1,max(y0+1,y1-2)); L=random.randint(1,3)
        d.line((x,y,min(x1-1,x+L),min(y1-1,y+random.randint(0,2))),fill=cl(c,48)); d.point((x,min(y1,y+1)),fill=cl(c,-45))
    for _ in range(n//60):   # chips to bare metal, on edges
        x,y=random.choice([(random.randint(x0,x1),random.choice((y0,y1-1))),(random.choice((x0,x1-1)),random.randint(y0,y1))])
        d.point((x,y),fill=cl(ST,random.randint(-20,20))); d.point((min(x1,x+1),y),fill=cl(ST,-50))
    for _ in range(n//35):   # grime, heavier at the bottom
        x=random.randint(x0,x1); y=y1-int(random.random()**2*(h-1))
        d.point((x,y),fill=cl((48,34,24),random.randint(-10,14)))
    if rivets and w>7 and h>7:
        for x,y in ((x0+2,y0+2),(x1-3,y0+2),(x0+2,y1-3),(x1-3,y1-3)):
            d.rectangle((x,y,x+1,y+1),fill=cl(ST,-25)); d.point((x,y),fill=cl(ST,60)); d.line((x,y+2,x+1,y+2),fill=cl(c,-60))
def lamp(d,x,y): d.rectangle((x,y,x+1,y+1),fill=G+(255,)); d.point((x,y),fill=(220,255,245,255))
def panel(w,h):
    im=Image.new('RGBA',(w*S,h*S)); return im,ImageDraw.Draw(im),w*S-1,h*S-1

def helmet(back):
    im,d,X,Y=panel(8,8); plate(d,0,0,X,Y,M)
    plate(d,0,0,X,8,T); plate(d,13,0,18,13,BR,False)
    for k in range(2,12,3): d.line((14,k,17,k),fill=cl(BR,-50))
    if back:
        plate(d,4,12,27,27,M); 
        for k in range(16,26,3): d.line((9,k,22,k),fill=cl(U,0)); d.line((9,k+1,22,k+1),fill=cl(M,30))
        return im
    plate(d,2,9,29,12,T,False)
    d.rectangle((5,14,26,18),fill=cl(U,-18)); d.line((7,16,13,16),fill=G+(255,)); d.line((18,16,24,16),fill=G+(255,)); d.line((8,17,12,17),fill=cl(G,-120)); d.line((19,17,23,17),fill=cl(G,-120))
    plate(d,2,20,11,29,M,False); plate(d,20,20,29,29,M,False); plate(d,13,19,18,31,T,False)
    for k in (22,25,28): d.line((5,k,9,k),fill=cl(U,-10)); d.line((22,k,26,k),fill=cl(U,-10))
    return im
def torso(back):
    im,d,X,Y=panel(8,12); plate(d,0,0,X,Y,U,False)
    plate(d,0,0,X,6,T); plate(d,0,7,15,28,M); plate(d,16,7,X,28,M)
    for k in range(3,30,5): d.point((k,3),fill=cl(BR,40))
    if back:
        plate(d,8,9,23,27,T)
        for k in (13,17,21): d.rectangle((11,k,20,k+1),fill=cl(U,-15))
        lamp(d,10,24); lamp(d,20,24)
    else:
        d.polygon([(16,8),(25,18),(16,28),(7,18)],fill=cl(T,-8),outline=cl(BR,20))
        d.polygon([(16,12),(21,18),(16,24),(11,18)],outline=cl(BR,-20)); lamp(d,15,17)
        for x in (2,27): d.line((x,13,x+2,13),fill=cl(BR,30)); d.line((x,16,x+2,16),fill=cl(BR,30))
    for k in range(3): plate(d,3,30+k*4,28,33+k*4,U,False,0.5)
    plate(d,0,41,X,47,T); plate(d,12,40,19,47,BR,False); 
    if not back: lamp(d,15,43)
    return im
def arm(back):
    im,d,X,Y=panel(4,12); plate(d,0,0,X,Y,M,False)
    plate(d,0,16,X,21,U,False); plate(d,0,23,X,33,M); plate(d,0,34,X,37,T,False); plate(d,1,38,14,Y,U,False)
    for k in (3,7,11): d.line((k,39,k,Y-2),fill=cl(ST,-30))
    d.line((4,26,11,26),fill=cl(BR,0)); d.line((4,29,11,29),fill=cl(BR,0))
    return im
def leg(back):
    im,d,X,Y=panel(4,12); plate(d,0,0,X,Y,M,False)
    plate(d,0,0,X,18,M); plate(d,3,4,12,14,T,False)
    plate(d,0,19,X,27,T); lamp(d,7,22) if not back else d.line((4,23,11,23),fill=cl(U,-10))
    plate(d,0,28,X,39,M); d.line((7,29,7,38),fill=cl(M,35)); d.line((8,29,8,38),fill=cl(M,-55))
    plate(d,0,40,X,Y,U); d.line((0,44,X,44),fill=cl(ST,-40))
    return im
def pauldron():
    im,d,X,Y=panel(7,6); plate(d,0,0,X,Y,T)
    d.line((1,1,X-1,1),fill=cl(BR,30)); plate(d,0,Y-4,X,Y,BR,False)
    plate(d,4,4,X-4,Y-7,T)
    d.polygon([(14,6),(19,11),(14,16),(9,11)],outline=cl(BR,35)); lamp(d,13,10)
    a=Image.new('L',im.size,255); m=ImageDraw.Draw(a)
    for x,y in ((0,0),(X,0)):
        m.polygon([(x,y),(x+(5 if x==0 else -5),y),(x,y+5)],fill=0)
    im.putalpha(a); return im


A='src/main/resources/assets/hammercraft/textures/'
def at(sheet,panelimg,u,v): sheet.paste(panelimg,(u*S,v*S))
def flat(w,h,c=M):
    im,d,X,Y=panel(w,h); plate(d,0,0,X,Y,c); return im
def side_head():
    im=flat(8,8); d=ImageDraw.Draw(im); plate(d,0,0,31,8,T); plate(d,9,13,22,26,T); d.rectangle((13,17,18,22),fill=cl(BR,0)); lamp(d,15,19); return im
def top_head():
    im=flat(8,8,T); d=ImageDraw.Draw(im); plate(d,13,0,18,31,BR,False)
    for k in range(3,31,4): d.line((14,k,17,k),fill=cl(BR,-50))
    return im
def cube(sheet,u,v,w,h,dp,top,bottom,right,front,left,back):
    at(sheet,top,u+dp,v); at(sheet,bottom,u+dp+w,v); at(sheet,right,u,v+dp); at(sheet,front,u+dp,v+dp)
    at(sheet,left,u+dp+w,v+dp); at(sheet,back,u+dp+w+dp,v+dp)
def trim(w,h):
    im,d,X,Y=panel(w,h); plate(d,0,0,X,Y,T); plate(d,0,Y-4,X,Y,BR,False)
    if w>=6 or h>=5:
        cx=X//2; d.polygon([(cx,3),(cx+4,7),(cx,11),(cx-4,7)],outline=cl(BR,35)); lamp(d,cx,6)
    return im
l1=Image.new('RGBA',(64*S,32*S))
cube(l1,0,0,8,8,8,top_head(),flat(8,8,U),side_head(),helmet(False),side_head(),helmet(True))
def body_side():
    im,d,X,Y=panel(4,12); plate(d,0,0,X,6,T); plate(d,0,7,X,28,M)
    for k in range(3): plate(d,1,30+k*4,14,33+k*4,U,False,0.5)
    plate(d,0,41,X,47,T); return im
side=body_side()
cube(l1,16,16,8,12,4,flat(8,4,T),flat(8,4,U),side,torso(False),side,torso(True))
cube(l1,40,16,4,12,4,flat(4,4,T),flat(4,4,U),arm(False),arm(False),arm(False),arm(True))
def boots(p):
    im=Image.new('RGBA',p.size); im.paste(p.crop((0,27,16,48)),(0,27)); return im
empty=Image.new('RGBA',(16,16))
cube(l1,0,16,4,12,4,empty,flat(4,4,U),boots(leg(False)),boots(leg(False)),boots(leg(False)),boots(leg(True)))
# pauldron: 5 x 5 x 6, lives in the unused hat area
cube(l1,32,0,5,5,6,trim(5,6),flat(5,6,U),trim(6,5),trim(5,5),trim(6,5),trim(5,5))
l2=Image.new('RGBA',(64*S,32*S))
cube(l2,0,16,4,12,4,flat(4,4),flat(4,4,U),leg(False),leg(False),leg(False),leg(True))
def waist(p):
    im=Image.new('RGBA',p.size); im.paste(p.crop((0,29,p.width,48)),(0,29)); return im
w4=body_side()
cube(l2,16,16,8,12,4,Image.new('RGBA',(32,16)),flat(8,4,U),waist(w4),waist(torso(False)),waist(w4),waist(torso(True)))
l1.save(A+'models/armor/amber_guard_layer_1.png'); l2.save(A+'models/armor/amber_guard_layer_2.png')

def icon(name):
    return Image.new('RGBA',(32,32))
for name in ['helmet','chestplate','leggings','boots']:
    im=icon(name); d=ImageDraw.Draw(im)
    if name=='helmet':
        plate(d,6,6,25,26,M); plate(d,6,6,25,11,T); plate(d,14,3,17,11,BR,False); d.rectangle((8,14,23,17),fill=cl(U,-15))
        d.line((10,15,13,15),fill=G+(255,)); d.line((18,15,21,15),fill=G+(255,)); plate(d,14,18,17,27,T,False)
    elif name=='chestplate':
        plate(d,8,8,23,23,M); plate(d,9,24,22,28,U,False); plate(d,1,4,10,13,T); plate(d,21,4,30,13,T)
        plate(d,1,12,10,14,BR,False); plate(d,21,12,30,14,BR,False)
        d.polygon([(15,10),(20,15),(15,20),(10,15)],fill=cl(T,-8),outline=cl(BR,25)); lamp(d,15,14)
    elif name=='leggings':
        plate(d,7,3,24,8,T); plate(d,14,3,17,8,BR,False); plate(d,7,9,14,29,M); plate(d,17,9,24,29,M); plate(d,7,17,14,21,T); plate(d,17,17,24,21,T)
    else:
        for x in (4,18): plate(d,x,9,x+9,24,M); plate(d,x,9,x+9,13,T); plate(d,x-1,25,x+10,29,U)
    im.save(A+f'item/amber_guard_{name}.png')
