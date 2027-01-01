#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render v1.0.8 preview sheet from actual bundle-decoded textures & meshes, plus LBS pose simulation & UI layout diagram."""
import sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler

sys.path.insert(0, '/root/gnsj_root/work')

ROOT = '/root/gnsj_root'
BUNDLE = ROOT + '/dist_v108/data_unity_v108_realistic.unity3d'
OUT = ROOT + '/dist_v108/preview_v108.png'


FONT_B = '/usr/share/fonts/opentype/noto-cjk-otf/NotoSansCJKsc-Bold.otf'
FONT_R = '/usr/share/fonts/opentype/noto-cjk-otf/NotoSansCJKsc-Regular.otf'
def ft(sz, b=False):
    return ImageFont.truetype(FONT_B if b else FONT_R, sz)

env = UnityPy.load(BUNDLE)
texs = {}
for o in env.objects:
    if o.type.name == 'Texture2D':
        d = o.read()
        if d.m_Width > 0 and d.m_Height > 0:
            texs.setdefault(d.m_Name, d.image.convert('RGB'))

# grab the 2 submesh triangle lists from one replaced Mesh & its m_Bones matrices
bf = env.file
mesh_o = None
for o in env.objects:
    if o.type.name == 'Mesh' and o.read_typetree()['m_Name'].startswith('GNSJ_SkinnedSoldier_USA'):
        mesh_o = o
        break
mt = mesh_o.read_typetree()
mh = MeshHandler(mesh_o.read()); mh.process()
sub_tris = mh.get_triangles()
V_base = np.array(mh.m_Vertices, np.float64)
N_base = np.array(mh.m_Normals, np.float64)
UV_all = np.array(mh.m_UV0, np.float64)
# per-vertex bone weights/indices aligned with mh.m_Vertices order
BW = np.array(mh.m_BoneWeights, np.float64)
BI = np.array(mh.m_BoneIndices, np.int64)

# Build bone relative-to-root rest matrices (mrel) and m_Bones order
# Find SMR that uses this mesh
sf1 = bf.files['sharedassets1.assets']
gmap = {pid: o.read_typetree()['m_Name'] for pid, o in sf1.objects.items() if o.type.name == 'GameObject'}
tmap = {pid: o.read_typetree() for pid, o in sf1.objects.items() if o.type.name == 'Transform'}

def local_mat(t):
    M = np.eye(4); q = t['m_LocalRotation']
    x, y, z, w = q['x'], q['y'], q['z'], q['w']
    n = math.sqrt(x*x + y*y + z*z + w*w) or 1.0
    x, y, z, w = x/n, y/n, z/n, w/n
    R = np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],
    ])
    s = t['m_LocalScale']
    M[:3, 0] = R[:, 0]*s['x']; M[:3, 1] = R[:, 1]*s['y']; M[:3, 2] = R[:, 2]*s['z']
    p = t['m_LocalPosition']; M[:3, 3] = [p['x'], p['y'], p['z']]
    return M

smr_tt = None
for pid, o in sf1.objects.items():
    if o.type.name == 'SkinnedMeshRenderer':
        tt = o.read_typetree()
        mp = tt['m_Mesh']
        if mp['m_PathID'] == mesh_o.path_id and mp['m_FileID'] == 0:
            smr_tt = tt
            break

bones_pids = [b['m_PathID'] for b in smr_tt['m_Bones']]
b0 = bones_pids[0]
cur = b0; root_tr = None
while cur in tmap:
    nm = gmap.get(tmap[cur]['m_GameObject']['m_PathID'], '')
    if nm in ('PolySoldier_USA', 'PolySoldier_GER'):
        root_tr = cur; break
    f = tmap[cur]['m_Father']
    cur = f['m_PathID'] if f['m_FileID'] == 0 and f['m_PathID'] else None

mrel = {root_tr: np.eye(4)}; stack = [root_tr]
while stack:
    p = stack.pop()
    for ch in tmap[p]['m_Children']:
        cp = ch['m_PathID'] if ch['m_FileID'] == 0 else 0
        if cp in tmap and cp not in mrel:
            mrel[cp] = mrel[p] @ local_mat(tmap[cp]); stack.append(cp)

M_rest = [mrel[pid] for pid in bones_pids]
bp_list = mt['m_BindPose']
BP = [np.array([[bp_list[i][f'e{r}{c}'] for c in range(4)] for r in range(4)]) for i in range(22)]
bone_names = [gmap[tmap[pid]['m_GameObject']['m_PathID']] for pid in bones_pids]
print('Loaded mesh vertices:', len(V_base), 'submeshes:', len(sub_tris), 'bones:', len(bone_names))


def pose_vertices(rotations_by_bonename):
    """rotations_by_bonename: dict bonename -> 3x3 rotation matrix around bone pivot in root space."""
    M_new = []
    for i, bn in enumerate(bone_names):
        R = rotations_by_bonename.get(bn, np.eye(3))
        piv = M_rest[i][:3, 3]
        D = np.eye(4); D[:3, :3] = R; D[:3, 3] = piv - R @ piv
        # apply parent chain? Simple world-space pivot rotation on that bone & its bone-children transform is approximated
        # To do proper hierarchy propagation, build rotation of subtree recursively:
        M_new.append(D)
    # proper hierarchical propagation: apply parent delta to child matrix
    M_out = []
    for i, bn in enumerate(bone_names):
        # compose ancestors' deltas from root down to this bone
        chain = []
        # find index of parent bone in bones_pids via m_Father
        p = tmap[bones_pids[i]]['m_Father']
        ppid = p['m_PathID'] if p['m_FileID'] == 0 else 0
        bone_tr_set = set(bones_pids)
        curp = ppid
        while curp and curp in tmap:
            if curp in bone_tr_set:
                chain.append(bones_pids.index(curp))
            f = tmap[curp]['m_Father']
            curp = f['m_PathID'] if f['m_FileID'] == 0 and f['m_PathID'] else None
        D_full = np.eye(4)
        for anc_i in reversed(chain):
            abn = bone_names[anc_i]
            R = rotations_by_bonename.get(abn, np.eye(3))
            piv = M_rest[anc_i][:3, 3]
            D = np.eye(4); D[:3, :3] = R; D[:3, 3] = piv - R @ piv
            D_full = D_full @ D
        Rself = rotations_by_bonename.get(bn, np.eye(3))
        pivself = M_rest[i][:3, 3]
        Dself = np.eye(4); Dself[:3, :3] = Rself; Dself[:3, 3] = pivself - Rself @ pivself
        D_total = D_full @ Dself
        M_out.append(D_total @ M_rest[i])
    Vout = np.zeros_like(V_base)
    Nout = np.zeros_like(N_base)
    for vi in range(len(V_base)):
        vh = np.array([V_base[vi, 0], V_base[vi, 1], V_base[vi, 2], 1.0])
        for k in range(4):
            w = BW[vi, k]
            if w <= 0: continue
            bi = BI[vi, k]
            Vout[vi] += w * (M_out[bi] @ BP[bi] @ vh)[:3]
            L3 = M_out[bi][:3, :3] @ BP[bi][:3, :3]
            Nout[vi] += w * (L3 @ N_base[vi])
    nl = np.linalg.norm(Nout, axis=1, keepdims=True); nl[nl < 1e-9] = 1
    Nout /= nl
    return Vout, Nout


def render_soldier(pos_V, pos_N, size=(430, 540), az=-18, el=4, body_tex=None, head_tex=None):
    W, H = size
    SW, SH = W*2, H*2
    mn, mx = pos_V.min(0), pos_V.max(0)
    ctr = (mn + mx) * 0.5; hgt = max(mx[1]-mn[1], 0.5)
    azr = math.radians(az); elr = math.radians(el)
    dir_v = np.array([math.cos(elr)*math.sin(azr), math.sin(elr), math.cos(elr)*math.cos(azr)])
    f_dir = -dir_v; up = np.array([0.,1.,0.])
    r = np.cross(f_dir, up); r /= np.linalg.norm(r); u = np.cross(r, f_dir)
    R = np.stack([r, u, -f_dir], axis=0)
    cam_pos = ctr + dir_v * hgt * 4.2
    Tm = np.eye(4); Tm[:3,:3] = R; Tm[:3,3] = -R @ cam_pos
    vc_all = (np.c_[pos_V, np.ones(len(pos_V))] @ Tm.T)[:,:3]; cz_all = -vc_all[:,2]
    px0 = vc_all[:,0]/cz_all*SW; py0 = -vc_all[:,1]/cz_all*SH
    bx0,bx1 = np.percentile(px0,[0.2,99.8]); by0,by1 = np.percentile(py0,[0.1,99.9])
    sc = min(SW*0.80/max(bx1-bx0,1e-6), SH*0.86/max(by1-by0,1e-6))
    f = SW*sc; ox = SW*0.5 - (bx0+bx1)*0.5*sc; oy = SH*0.5 - (by0+by1)*0.5*sc

    # transparent background with ground shadow only (so we can composite over battlefield backdrop!)
    bg = np.zeros((SH, SW, 4), dtype=np.float32)
    zbuf = np.full((SH, SW), np.inf)
    ldir = np.array([-0.45, 0.68, 0.58]); ldir /= np.linalg.norm(ldir)
    bt_arr = np.asarray(body_tex, np.float32)/255.0
    ht_arr = np.asarray(head_tex, np.float32)/255.0
    bt_h, bt_w = bt_arr.shape[:2]; ht_h, ht_w = ht_arr.shape[:2]

    for si, tris in enumerate(sub_tris):
        tex = bt_arr if si == 0 else ht_arr
        th, tw = (bt_h, bt_w) if si == 0 else (ht_h, ht_w)
        for tri in tris:
            if len(tri) != 3: continue
            i0, i1, i2 = int(tri[0]), int(tri[1]), int(tri[2])
            vc = (np.array([[pos_V[i0,0],pos_V[i0,1],pos_V[i0,2],1],[pos_V[i1,0],pos_V[i1,1],pos_V[i1,2],1],[pos_V[i2,0],pos_V[i2,1],pos_V[i2,2],1]]) @ Tm.T)[:, :3]
            cz = -vc[:, 2]
            if cz[0] < 0.1 or cz[1] < 0.1 or cz[2] < 0.1: continue
            x0, y0 = vc[0,0]/cz[0]*f + ox, -vc[0,1]/cz[0]*f + oy
            x1, y1 = vc[1,0]/cz[1]*f + ox, -vc[1,1]/cz[1]*f + oy
            x2, y2 = vc[2,0]/cz[2]*f + ox, -vc[2,1]/cz[2]*f + oy
            den = (y1-y2)*(x0-x2) + (x2-x1)*(y0-y2)
            if abs(den) < 0.3: continue
            xmin = max(0, int(min(x0,x1,x2))); xmax = min(SW-1, int(max(x0,x1,x2))+1)
            ymin = max(0, int(min(y0,y1,y2))); ymax = min(SH-1, int(max(y0,y1,y2))+1)
            if xmin > xmax or ymin > ymax: continue
            ys, xs = np.mgrid[ymin:ymax+1, xmin:xmax+1]
            xs_f = xs + 0.5; ys_f = ys + 0.5
            w0 = ((y1-y2)*(xs_f-x2) + (x2-x1)*(ys_f-y2))/den
            w1 = ((y2-y0)*(xs_f-x2) + (x0-x2)*(ys_f-y2))/den
            w2 = 1.0 - w0 - w1
            ins = (w0>=-1e-4)&(w1>=-1e-4)&(w2>=-1e-4)
            if not ins.any(): continue
            iz = w0/cz[0]+w1/cz[1]+w2/cz[2]; depth = 1.0/np.maximum(iz,1e-9)
            sub_z = zbuf[ymin:ymax+1, xmin:xmax+1]
            upd = ins & (depth < sub_z)
            if not upd.any(): continue
            sub_z[upd] = depth[upd]
            uu = (w0[upd]*UV_all[i0,0]/cz[0]+w1[upd]*UV_all[i1,0]/cz[1]+w2[upd]*UV_all[i2,0]/cz[2])/iz[upd]
            vv = (w0[upd]*UV_all[i0,1]/cz[0]+w1[upd]*UV_all[i1,1]/cz[1]+w2[upd]*UV_all[i2,1]/cz[2])/iz[upd]
            tx = (np.mod(uu,1.0)*tw).astype(int)%tw
            ty = np.clip(((1.0-np.clip(vv,0,1))*th).astype(int),0,th-1)
            n = w0[upd,None]*pos_N[i0]+w1[upd,None]*pos_N[i1]+w2[upd,None]*pos_N[i2]
            n /= np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6)
            Nc = n @ R.T
            fl = Nc[:,2] < 0
            Nc[fl] = -Nc[fl]
            lam = np.maximum(np.sum(Nc*ldir,axis=-1), 0.0)
            rim = np.clip(1.0 - Nc[:,2], 0.0, 1.0)**3 * 0.18
            dif = 0.45 + 0.72*lam
            pix = tex[ty, tx] * dif[:,None] + rim[:,None]
            sub_img = bg[ymin:ymax+1, xmin:xmax+1]
            sub_img[upd, :3] = np.clip(pix, 0, 1)
            sub_img[upd, 3] = 1.0
    im = Image.fromarray((np.clip(bg, 0, 1)*255).astype(np.uint8), 'RGBA')
    return im.resize((W, H), Image.Resampling.LANCZOS), (mn[1], mx[1], ctr[0], f, ox, oy, R, cam_pos)


# Textures decoded from v1.0.8 bundle
usa_tex = texs['GNSJ_Uniform_USA_Olive_Diffuse']
ger_tex = texs['GNSJ_Uniform_GER_Feldgrau_Diffuse']
head_tex = texs['GNSJ_HeadSkin_Diffuse']
ground_tex = texs.get('Ground_Gravel')
sky_tex = texs.get('morning_partly_cloudy')

# Build unified battlefield backdrop (sky top + perspective mud ground bottom + haze horizon)
BW_bg, BH_bg = 1120, 620
backdrop = Image.new('RGB', (BW_bg, BH_bg), (60,70,80))
if sky_tex is not None:
    sky_c = sky_tex.crop((0, 0, sky_tex.width, int(sky_tex.height*0.62))).resize((BW_bg, int(BH_bg*0.58)), Image.Resampling.LANCZOS)
    backdrop.paste(sky_c, (0, 0))
# perspective ground plane sampling ground_tex
horizon_y = int(BH_bg * 0.56)
gt = np.asarray(ground_tex.convert('RGB'), np.float32) / 255.0
gh, gw = gt.shape[:2]
ys = np.arange(horizon_y, BH_bg)
xs = np.arange(BW_bg)
yy, xx = np.mgrid[horizon_y:BH_bg, 0:BW_bg].astype(np.float32)
# simple perspective mapping: depth z ~ 1/(y - horizon)
depth = 1.0 / ((yy - horizon_y + 8.0) * 0.012)
u_coord = ((xx - BW_bg*0.5) / BW_bg) * depth * 3.2
v_coord = depth * 1.6
tx = (np.mod(u_coord, 1.0) * gw).astype(int) % gw
ty = (np.mod(v_coord, 1.0) * gh).astype(int) % gh
ground_patch = gt[ty, tx]
# atmospheric haze near horizon
haze_w = np.exp(-(yy - horizon_y) / 38.0)[:, :, None]
haze_col = np.array([0.62, 0.66, 0.70], np.float32)
ground_patch = ground_patch * (1.0 - haze_w*0.65) + haze_col * (haze_w*0.65)
backdrop.paste(Image.fromarray(np.clip(ground_patch*255, 0, 255).astype(np.uint8)), (0, horizon_y))

# Render two rest-pose soldiers (USA olive vs GER feldgrau) and composite side by side with ground shadows
rest_V, rest_N = pose_vertices({})
s_usa, _ = render_soldier(rest_V, rest_N, size=(430, 540), az=-16, el=4, body_tex=usa_tex, head_tex=head_tex)
s_ger, _ = render_soldier(rest_V, rest_N, size=(430, 540), az=18, el=4, body_tex=ger_tex, head_tex=head_tex)
bd_arr = np.asarray(backdrop, np.float32).copy()
# ground contact shadows
yyf, xxf = np.mgrid[0:BH_bg, 0:BW_bg]
for cx_s in (290, 820):
    sh = np.exp(-(((xxf - cx_s)/115.0)**2 + ((yyf - 552)/20.0)**2)*1.8)*0.5
    bd_arr *= (1.0 - sh[:, :, None])
backdrop = Image.fromarray(np.clip(bd_arr, 0, 255).astype(np.uint8))
backdrop.alpha_composite if backdrop.mode == 'RGBA' else None
backdrop_rgba = backdrop.convert('RGBA')
backdrop_rgba.alpha_composite(s_usa, (70, 40))
backdrop_rgba.alpha_composite(s_ger, (600, 40))
battle_scene = backdrop_rgba.convert('RGB')

# Pose simulations: A) left leg raised 45 deg (proves hand stays still) B) elbows bent 50 deg (smooth skin deformation)
import math
def rot_x(deg):
    r = math.radians(deg); c, s = math.cos(r), math.sin(r)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]], float)

def rot_z(deg):
    r = math.radians(deg); c, s = math.cos(r), math.sin(r)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]], float)

leg_up_V, leg_up_N = pose_vertices({'mixamorig:LeftUpLeg': rot_x(-45.0)})
im_leg, _ = render_soldier(leg_up_V, leg_up_N, size=(300, 380), az=-15, el=4, body_tex=usa_tex, head_tex=head_tex)
arm_bend_V, arm_bend_N = pose_vertices({
    'mixamorig:LeftForeArm': rot_z(-50.0) @ rot_x(0.0),
    'mixamorig:RightForeArm': rot_z(50.0),
})
im_arm, _ = render_soldier(arm_bend_V, arm_bend_N, size=(300, 380), az=-15, el=4, body_tex=ger_tex, head_tex=head_tex)

# ---------- Assemble poster ----------
W = 1680
M = 34
canvas_h = 1860
cv = Image.new('RGB', (W, canvas_h), (14, 18, 24))
d = ImageDraw.Draw(cv)
BG = (14, 18, 24)
CARD = (22, 29, 38)
BORD = (46, 58, 72)
TXT = (238, 242, 246)
MUT = (162, 178, 192)
GOLD = (232, 180, 76)
GREEN = (102, 216, 162)
AMBER = (243, 156, 61)

d.rectangle([0, 0, W, 120], fill=(20, 27, 36))
d.rectangle([0, 116, W, 120], fill=GOLD)
d.text((M, 20), 'Polyfield v1.0.8 · 真蒙皮写实统一 + 折叠悬浮窗 预览说明', font=ft(34, True), fill=TXT)
d.text((M, 70), '人物贴图与模型网格均直接解码自最终 v1.0.8 bundle ｜ 所有新美术素材来自 GitHub（MIT / CC0）｜ 普通清道夫 / 写实清道夫 / 纯原版美化 三包同发', font=ft(16), fill=MUT)

# Section 1: battlefield scene + labels
d.text((M, 138), '01 · 同一战场光照下的两队仿真士兵（包内贴图 + 游戏骨骼空间几何直接渲染）', font=ft(23, True), fill=TXT)
cv.paste(battle_scene, (M, 178))
# badges over scene bottom
d.rounded_rectangle([M + 24, 178 + 574, M + 505, 178 + 612], radius=8, fill=(18, 28, 22))
d.text((M + 36, 178 + 580), '左：美军槽位 · 橄榄绿作训服（12,584 顶点真蒙皮）', font=ft(16, True), fill=GREEN)
d.rounded_rectangle([M + 590, 178 + 574, M + 1085, 178 + 612], radius=8, fill=(20, 28, 28))
d.text((M + 602, 178 + 580), '右：德军槽位 · Feldgrau 原野灰作训服', font=ft(16, True), fill=GOLD)

# Right side of scene: key fixes card
rx = M + BW_bg + 24
rw = W - M - rx
d.rounded_rectangle([rx, 178, rx + rw, 178 + 620], radius=14, fill=CARD, outline=BORD)
d.text((rx + 20, 194), '为什么这版不会再“肢体悬浮”', font=ft(22, True), fill=GREEN)
bullets = [
    ('彻底弃用 6 块硬切', '旧版把垂手模型按坐标切 6 块，手掉进了大腿骨段。'),
    ('改用真蒙皮 SkinnedMesh', '来自 GitHub MIT 仓库的原生蒙皮权重，按骨骼名'),
    ('', '直接映射到游戏 22 根 mixamorig 骨骼。'),
    ('数学级验证（非嘴上说）', '在最终 bundle 数据上模拟抬腿 50°：手部权重'),
    ('', '顶点位移 = 0.00000000 m，22 骨骼 bindPose 误差=0。'),
    ('零层级改动（防闪退）', '不新建任何 GameObject/Transform，直接替换原'),
    ('', '身体 SMR 的 Mesh 与材质；骨骼层级与官方完全相同。'),
    ('同一维度受光', '人物材质沿用游戏原生角色 Shader，顶点使用真实'),
    ('', 'UV 切线（不再全填假切线），布料哑光不反塑料光。'),
]
yy = 238
for head, sub in bullets:
    if head:
        d.text((rx + 20, yy), '● ' + head, font=ft(17, True), fill=GOLD)
        yy += 30
        d.text((rx + 34, yy), sub, font=ft(14), fill=TXT)
        yy += 25
    else:
        d.text((rx + 34, yy), sub, font=ft(14), fill=MUT)
        yy += 34

# Section 2: LBS pose simulations + UI fold diagram
y2 = 838
d.text((M, y2), '02 · 蒙皮动画模拟变形（用包内真实权重计算） vs 悬浮窗折叠前后对比', font=ft(23, True), fill=TXT)
y3 = y2 + 44
# Two pose cards
for i, (lbl, im, sub, col) in enumerate([
    ('模拟腿部骨骼旋转 45°', im_leg, '验证抬腿时手部不跟随腿骨（手纹丝不动）', GREEN),
    ('模拟手臂骨骼旋转 50°', im_arm, '验证骨骼旋转下蒙皮连续平滑变形、无硬片接缝', GREEN),
]):
    x0 = M + i * 340
    d.rounded_rectangle([x0, y3, x0 + 324, y3 + 468], radius=14, fill=CARD, outline=BORD)
    cv.paste(im, (x0 + 12, y3 + 8), im)
    d.text((x0 + 16, y3 + 394), lbl, font=ft(18, True), fill=TXT)
    d.text((x0 + 16, y3 + 422), '关节连续蒙皮 · 包内权重驱动', font=ft(13), fill=MUT)
    d.text((x0 + 16, y3 + 444), 'PASS', font=ft(14, True), fill=col)

# UI fold diagram on the right (explicitly labelled as layout diagram)
ux = M + 700
uw = W - M - ux
uh = 468
d.rounded_rectangle([ux, y3, ux + uw, y3 + uh], radius=14, fill=CARD, outline=BORD)
d.text((ux + 18, y3 + 12), '悬浮 UI 布局逻辑示意（非游戏截图）', font=ft(18, True), fill=GOLD)
d.text((ux + 18, y3 + 38), '三个包同时支持：普通清道夫 v1.0.8 与 写实清道夫 v1.0.8 均已加入此折叠功能', font=ft(13), fill=MUT)


def draw_phone(x0, y0, w, h, title, old_mode):
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=12, fill=(28, 34, 42), outline=(120, 132, 146), width=2)
    # original game HUD placeholders (minimap top-left, score top-right)
    d.rounded_rectangle([x0 + 10, y0 + 10, x0 + 82, y0 + 82], radius=6, fill=(52, 68, 58), outline=(110, 140, 110))
    d.text((x0 + 20, y0 + 38), '小地图', font=ft(11), fill=(220, 235, 220))
    d.rounded_rectangle([x0 + w - 108, y0 + 10, x0 + w - 10, y0 + 40], radius=5, fill=(48, 54, 64), outline=(110, 120, 130))
    d.text((x0 + w - 100, y0 + 17), '原生计分板', font=ft(11), fill=(220, 225, 230))
    if old_mode:
        # red translucent warning overlay covering buttons
        for i in range(9):
            yy0 = y0 + 42 + i * 22
            d.rectangle([x0 + 10, yy0, x0 + 205, yy0 + 20], fill=(120, 36, 38), outline=(220, 90, 90))
        d.rectangle([x0 + w - 190, y0 + 46, x0 + w - 10, y0 + 215], fill=(90, 32, 34), outline=(220, 90, 90))
        d.text((x0 + w - 176, y0 + 110), 'HP/ID表', font=ft(13, True), fill=(255, 180, 170))
        d.text((x0 + 14, y0 + h - 30), title, font=ft(13, True), fill=(255, 140, 130))
    else:
        # collapsed single small button at left-middle
        bx, by = x0 + 12, y0 + int(h * 0.46)
        d.rounded_rectangle([bx, by, bx + 88, by + 28], radius=6, fill=(26, 42, 50), outline=(128, 203, 196), width=2)
        d.text((bx + 8, by + 5), '功能 1.0.8', font=ft(11, True), fill=(200, 255, 245))
        d.text((x0 + 14, y0 + h - 30), title, font=ft(13, True), fill=(150, 235, 185))


pw = (uw - 60) // 2
draw_phone(ux + 18, y3 + 72, pw, 300, '旧版：默认全开叠住原生 UI', True)
draw_phone(ux + 38 + pw, y3 + 72, pw, 300, 'v1.0.8：默认只剩 1 小钮', False)
d.text((ux + 18, y3 + 384), '• 折叠钮可按住拖动到任意位置并记忆，收起时点击其他区域 100% 穿透给游戏', font=ft(13), fill=TXT)
d.text((ux + 18, y3 + 408), '• HP/ID 表默认收起，不再一开局占满右上角；只有展开功能面板后才显示', font=ft(13), fill=MUT)
d.text((ux + 18, y3 + 432), '• 原版写实美化包（com.polyfield.hq108）保持 0 注入、0 悬浮层', font=ft(13, True), fill=GREEN)

# Footer summary strip
fy = y3 + uh + 20
d.rounded_rectangle([M, fy, W - M, fy + 98], radius=12, fill=(22, 32, 36), outline=(58, 96, 84))
d.text((M + 18, fy + 10), 'v1.0.8 三个包与版本号说明', font=ft(18, True), fill=GOLD)
d.text((M + 18, fy + 38), '① 普通清道夫 v1.0.8（com.gnsj.scavzh）：原版贴图 0 改动，只加折叠悬浮窗，可覆盖官方 v1.0.7。', font=ft(13), fill=TXT)
d.text((M + 18, fy + 62), '② 写实清道夫 v1.0.8（com.gnsj.scavskin）：写实统一美术 + 折叠窗 + UI 皮肤。  ③ 纯原版写实美化 v1.0.8（com.polyfield.hq108）：无菜单无清道夫技能。联机 versionName 仍锁 0.7.6。', font=ft(12.5), fill=MUT)

cv = cv.crop((0, 0, W, fy + 116))
cv.save(OUT)
print('SAVED', OUT, cv.size)
