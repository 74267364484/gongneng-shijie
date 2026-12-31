import os, math
from PIL import Image, ImageDraw

ROOT = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000'
SRC_RES = ROOT + '/base076/src/res'
OUT_DIR = ROOT + '/gnsj/beauty_dist/icons'
os.makedirs(OUT_DIR, exist_ok=True)

S = 768  # supersampled canvas
def star_pts(cx, cy, r_out, r_in, rot_deg=-90):
    pts=[]
    for i in range(10):
        r = r_out if i%2==0 else r_in
        a = math.radians(rot_deg + i*36)
        pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return pts

base = Image.new('RGB', (S,S), (40,50,28))
px = base.load()
import math as m
for y in range(S):
    for x in range(S):
        # radial-ish olive bronze metallic gradient
        dx = (x - S*0.36)/(S*0.9); dy = (y - S*0.30)/(S*0.9)
        d = max(0.0, min(1.0, (dx*dx+dy*dy)**0.5))
        # center lighter olive bronze, edges deep dark olive
        r = int(98*(1-d) + 28*d)
        g = int(108*(1-d) + 40*d)
        b = int(56*(1-d) + 22*d)
        px[x,y] = (r,g,b)

# subtle diagonal brushed sheen overlay
ov = Image.new('RGBA', (S,S), (0,0,0,0))
od = ImageDraw.Draw(ov)
od.polygon([(0,0),(S*0.62,0),(0,S*0.62)], fill=(255,240,180,22))
base = Image.alpha_composite(base.convert('RGBA'), ov)
dr = ImageDraw.Draw(base)

# outer gold ring + inner double ring
margin = int(S*0.045)
dr.rounded_rectangle((margin,margin,S-margin,S-margin), radius=int(S*0.2), outline=(222,182,78,255), width=int(S*0.024))
dr.rounded_rectangle((int(S*0.075),int(S*0.075),int(S*0.925),int(S*0.925)), radius=int(S*0.16), outline=(150,120,50,255), width=int(S*0.008))

# crosshair subtle ring behind star
cx, cy = S*0.5, S*0.44
dr.ellipse((cx-S*0.30, cy-S*0.30, cx+S*0.30, cy+S*0.30), outline=(222,182,78,150), width=int(S*0.01))
for ang in (0,90,180,270):
    a = math.radians(ang)
    x0 = cx + S*0.27*math.cos(a); y0 = cy + S*0.27*math.sin(a)
    x1 = cx + S*0.34*math.cos(a); y1 = cy + S*0.34*math.sin(a)
    dr.line([(x0,y0),(x1,y1)], fill=(235,198,90,230), width=int(S*0.014))

# top star badge
dr.polygon(star_pts(cx, S*0.23, S*0.105, S*0.043), fill=(248,210,92,255))

# golden rifle silhouette across lower-middle (horizontal barrel left, stock right)
gold = (236, 194, 84, 255)
gold_hi = (252, 222, 120, 255)
# coordinates on 768 canvas
# barrel & front sight (left = muzzle)
dr.rectangle((150, 352, 445, 366), fill=gold)  # barrel tube
dr.rectangle((168, 336, 180, 354), fill=gold)  # front sight post
# handguard
dr.rounded_rectangle((275, 346, 410, 376), radius=5, fill=gold_hi)
# receiver body
dr.polygon([(395,338),(505,338),(520,376),(400,380)], fill=gold)
# stock (right)
dr.polygon([(512,338),(612,328),(620,392),(518,384)], fill=gold)
# magazine (curved down)
dr.polygon([(430,374),(462,374),(470,424),(446,430)], fill=gold)
# pistol grip & trigger guard
dr.polygon([(398,376),(416,376),(410,414),(392,412)], fill=gold)
dr.rectangle((414,380,436,386), fill=gold)
# scope / rear sight on top
dr.rounded_rectangle((410, 320, 475, 337), radius=5, fill=gold_hi)
dr.rectangle((420,333,428,340), fill=gold)
dr.rectangle((458,333,466,340), fill=gold)

# bottom decorative cyan-gold banner bar (marks beauty edition)
dr.rounded_rectangle((int(S*0.22), int(S*0.70), int(S*0.78), int(S*0.74)), radius=int(S*0.02), fill=(79,195,247,230))
dr.rounded_rectangle((int(S*0.32), int(S*0.775), int(S*0.68), int(S*0.80)), radius=int(S*0.012), fill=(236,194,84,220))

# add subtle diagonal rifle accent for round icon too (same artwork, rounded outer)
for dpath in sorted(os.listdir(SRC_RES)):
    if not dpath.startswith('mipmap-'): continue
    full_dir = os.path.join(SRC_RES, dpath)
    if not os.path.isdir(full_dir): continue
    dst_dir = os.path.join(OUT_DIR, dpath)
    os.makedirs(dst_dir, exist_ok=True)
    for fn in ('app_icon.png', 'app_icon_round.png'):
        src_f = os.path.join(full_dir, fn)
        if not os.path.exists(src_f): continue
        im0 = Image.open(src_f)
        w, h = im0.size
        im_out = base.resize((w,h), Image.Resampling.LANCZOS).convert('RGB')
        im_out.save(os.path.join(dst_dir, fn), format='PNG')
        print('wrote icon', dpath, fn, (w,h))
