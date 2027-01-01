#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""清道夫 / 原版美化 1.0.7.rc2 —— 移动端安全 PBR 写实 + 仿真士兵（层级修复版）。
输入：gnsj/beauty_dist/data_beauty106.unity3d（1.0.6 美化成品，100.16 MiB）
输出：gnsj/beauty_dist/data_hq_rc2.unity3d
修复：士兵部件严格挂在同 variant 骨架子树内、m_Father 与 m_Children 一次性同步写入、
      挂在 m_Layer=14 (Body)（主相机 cullingMask 0xdf37 可见，13=Weapon 会被裁剪）、
      贴图预算 <=2K（天空2K / diffuse 1K / normal 512 / 枪甲建 1K）、aniso=4、保留 mip 链。
"""
import os, sys, json, math, time, copy, struct, ntpath
import numpy as np
from PIL import Image
from io import BytesIO

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import UnityPy
from UnityPy.streams import EndianBinaryReader
from UnityPy.helpers import TypeTreeHelper
from hdr_io import hdr_to_sky_pil
import hq_assets as HQ
from model_io import load_model_parts, Part

ROOT = os.environ.get('GNSJ_ROOT', '/root/gnsj_root')
SRC_BUNDLE = ROOT + '/gnsj/beauty_dist/data_beauty106.unity3d'
OUT_BUNDLE = ROOT + '/gnsj/beauty_dist/data_hq_rc2.unity3d'
OUT_REPORT = ROOT + '/gnsj/beauty_dist/hq_rc2_report.json'

t_start = time.time()
print('Loading 1.0.6 beauty bundle ...', flush=True)
env = UnityPy.load(SRC_BUNDLE)
bf = env.file

# ---------- stateless read/save helpers (UnityPy 1.25.2 read_typetree ignores .data!) ----------
def sync_reader(o):
    if o.data is not None:
        raw = o.data if isinstance(o.data, bytes) else bytes(o.data)
        o.data = raw
        o.byte_start = 0
        o.byte_size = len(raw)
        o.reader = EndianBinaryReader(raw, endian=o.reader.endian)

def read_tt(o):
    sync_reader(o)
    if o.data is not None:
        node = o._get_typetree_node(None)
        r = EndianBinaryReader(o.data, endian=o.reader.endian)
        return TypeTreeHelper.read_typetree(node, r, as_dict=True, assetsfile=o.assets_file,
                                            byte_size=len(o.data), check_read=True)
    return o.read_typetree()

def save_tt(o, tree):
    o.save_typetree(tree)
    sync_reader(o)

def wrap_save_and_sync(d):
    d.save()
    sync_reader(d.object_reader)

# ---------- .resS buffers ----------
res_s_buf, res_s_cls, res_s_end, res_s_flags = {}, {}, {}, {}
for k, f in list(bf.files.items()):
    if k.endswith('.resS'):
        b = bytes(f.bytes)
        res_s_buf[k] = bytearray(b)
        res_s_cls[k] = EndianBinaryReader
        res_s_end[k] = '>'
        res_s_flags[k] = getattr(f, 'flags', 0)

def flush_res_s_buffers():
    for k, buf in res_s_buf.items():
        raw = bytes(buf)
        nr = EndianBinaryReader(raw, endian=res_s_end[k])
        assert nr.bytes == raw
        nr.flags = res_s_flags[k]
        bf.files[k] = nr

def append_res_s(key, data_bytes):
    buf = res_s_buf[key]
    off = (len(buf) + 15) & ~15
    if off > len(buf):
        buf.extend(b'\x00' * (off - len(buf)))
    buf.extend(data_bytes)
    return off, len(data_bytes)

def write_texture_data_to_stream(d, new_raw, rkey, orig_off=None, orig_slot_size=None, orig_path_str=None):
    assert rkey in res_s_buf, f'missing resS {rkey}'
    if orig_off is not None and orig_slot_size is not None and len(new_raw) <= orig_slot_size and orig_off + orig_slot_size <= len(res_s_buf[rkey]):
        buf = res_s_buf[rkey]
        buf[orig_off : orig_off + len(new_raw)] = new_raw
        used_off = int(orig_off)
    else:
        used_off, _ = append_res_s(rkey, new_raw)
    sd = d.m_StreamData
    if sd is None:
        raise RuntimeError('texture has no m_StreamData')
    sd.path = orig_path_str if orig_path_str else rkey
    sd.offset = int(used_off)
    sd.size = int(len(new_raw))
    d.image_data = b''

sf_of = {o.assets_file.name: o.assets_file for o in env.objects}
tex_by_name, mat_by_name = {}, {}
for o in env.objects:
    if o.type.name == 'Texture2D':
        tex_by_name.setdefault(read_tt(o)['m_Name'], []).append(o)
    elif o.type.name == 'Material':
        mat_by_name.setdefault(read_tt(o)['m_Name'], []).append(o)
print('Textures:', sum(len(v) for v in tex_by_name.values()), 'Materials:', sum(len(v) for v in mat_by_name.values()), flush=True)

report = {'upgraded_textures': [], 'tuned_materials': [], 'injected_soldiers': {}, 'vram': {}}

def use_fmt_of(orig_fmt):
    return int(orig_fmt) if int(orig_fmt) in (34, 47) else 34

def replace_tex(tr, pil_im, label=''):
    d = tr.read()
    use_fmt = use_fmt_of(d.m_TextureFormat)
    orig_sd = d.m_StreamData
    orig_sd_path = orig_sd.path if orig_sd else ''
    orig_sd_off = int(orig_sd.offset) if orig_sd else None
    orig_sd_size = int(orig_sd.size) if orig_sd else None
    w0, h0 = int(d.m_Width), int(d.m_Height)
    pil_im = pil_im.convert('RGB') if use_fmt == 34 else pil_im.convert('RGBA')
    if pil_im.size != (w0, h0):
        pil_im = pil_im.resize((w0, h0), Image.Resampling.LANCZOS)
    mip = int(d.m_MipCount or 1)
    mip = mip if mip > 1 else 1
    d.set_image(pil_im, use_fmt, mip)
    new_raw = bytes(d.image_data)
    fn = tr.assets_file.name
    rkey = ntpath.basename(orig_sd_path) if orig_sd_path else (fn + '.resS')
    if rkey not in res_s_buf:
        rkey = fn + '.resS'
    write_texture_data_to_stream(d, new_raw, rkey, orig_sd_off, orig_sd_size, orig_sd_path or rkey)
    d.m_TextureSettings.m_Aniso = 4
    d.m_TextureSettings.m_MipBias = 0.0
    wrap_save_and_sync(d)
    report['upgraded_textures'].append({'name': tr and read_tt(tr)['m_Name'], 'size': [w0, h0], 'mip': mip, 'kind': label})

def commit_resized_tex(tr, target_size, pil_im, label='', mipmaps=True):
    d = tr.read()
    orig_fmt = int(d.m_TextureFormat)
    use_fmt = use_fmt_of(orig_fmt)
    orig_sd = d.m_StreamData
    orig_sd_path = orig_sd.path if orig_sd else ''
    orig_sd_off = int(orig_sd.offset) if orig_sd else None
    orig_sd_size = int(orig_sd.size) if orig_sd else None
    im = pil_im.convert('RGB') if use_fmt == 34 else pil_im.convert('RGBA')
    if im.size != tuple(target_size):
        im = im.resize(tuple(target_size), Image.Resampling.LANCZOS)
    if mipmaps:
        mip_count = int(math.floor(math.log2(max(im.size)))) + 1
    else:
        mip_count = 1
    d.set_image(im, use_fmt, int(mip_count))
    new_raw = bytes(d.image_data)
    fn = tr.assets_file.name
    rkey = ntpath.basename(orig_sd_path) if orig_sd_path else (fn + '.resS')
    if rkey not in res_s_buf:
        rkey = fn + '.resS'
    write_texture_data_to_stream(d, new_raw, rkey, orig_sd_off, orig_sd_size, orig_sd_path or rkey)
    d.m_TextureSettings.m_Aniso = 4
    d.m_TextureSettings.m_MipBias = 0.0
    wrap_save_and_sync(d)
    report['upgraded_textures'].append({'name': read_tt(tr)['m_Name'], 'size': list(im.size), 'mip': int(d.m_MipCount), 'kind': label})

def do_tex(name, fn, target_size=None, label='', mipmaps=True):
    for tr in tex_by_name.get(name, []):
        im = fn(tr.read().image)
        if target_size:
            commit_resized_tex(tr, target_size, im, label=label, mipmaps=mipmaps)
        else:
            replace_tex(tr, im, label=label)

def set_float(sp, fk, fv):
    changed = False
    for idx, pair in enumerate(sp.get('m_Floats', [])):
        k = pair[0] if isinstance(pair, (tuple, list)) else pair.get('first')
        if k == fk:
            sp['m_Floats'][idx] = (k, float(fv)) if isinstance(pair, tuple) else ({'first': k, 'second': float(fv)} if isinstance(pair, dict) else [k, float(fv)])
            changed = True
            break
    if not changed:
        ent = (fk, float(fv))
        sp['m_Floats'].append(ent)
        return 'added'
    return 'updated'


if not os.environ.get("DRY_SKIP_TEX"):
    print('--- 1. 2K HDRI skies ---', flush=True)
    sky_hdr = HQ.HQ + '/sky_4k.hdr'
    sky_cache = {}
    for sn, exp in [('morning_partly_cloudy', 0.34), ('sunrise_partly_cloudy', 0.42), ('afternoon_overcast', 0.50)]:
        if exp not in sky_cache:
            sky_cache[exp] = hdr_to_sky_pil(sky_hdr, 2048, 1024, exp)[0]
        im = sky_cache[exp]
        do_tex(sn, lambda x, im=im: im, (2048, 1024), '2K HDRI ACES', mipmaps=False)

    print('--- 2. PBR uniforms / armor / buildings / guns (mobile budget) ---', flush=True)
    for un, aid, sz in [
        ('PolySolider_GermanHD_Edited', 'Fabric013', 1024),
        ('PolySolider_GermanHD_Edited 1', 'Fabric013', 1024),
        ('PolySolider_BritishHD_Edited', 'Fabric030', 1024),
        ('PolySolider_BritishHD_Edited 1', 'Fabric030', 1024),
        ('PolySolider_Corpse_British', 'Fabric030', 1024),
    ]:
        do_tex(un, lambda x, a=aid, s=sz: HQ.upgrade_uniform(x, a, s, 'corpse' in un.lower()), (sz, sz), 'fabric PBR uniform 1K')

    for tn, aid in [
        ('Sherman_Albedo', 'MetalPlates001'),
        ('Sherman_Albedo 1', 'MetalPlates001'),
        ('Sherman_Details', 'Rust006'),
        ('Sherman_Details 1', 'Rust006'),
        ('Jadg_Skin_Default_bright', 'MetalPlates001'),
        ('pantherg_track_diff', 'Metal025'),
        ('HigginsBoat', 'Metal016'),
    ]:
        do_tex(tn, lambda x, a=aid: HQ.upgrade_tank(x, a, 1024), (1024, 1024), 'armor PBR 1K')

    for bn, aid in [
        ('Village1_Texture', 'Concrete034'),
        ('Village1_Texture2', 'Bricks087'),
        ('Village_Desert_Albedo', 'Concrete012'),
    ]:
        do_tex(bn, lambda x, a=aid: HQ.upgrade_building_atlas(x, a, 1024), (1024, 1024), 'building atlas PBR 1K')

    for nn, aid in [('GNSJ_Norm_Village1_Texture', 'Concrete034'), ('GNSJ_Norm_Village1_Texture2', 'Bricks087'), ('Village_Desert_Normal', 'Concrete012')]:
        do_tex(nn, lambda x, a=aid: HQ.load_hq(a, 'NormalGL', (512, 512)) or x, (512, 512), 'NormalGL building 512')

    env_map = [
        ('Ground_Gravel', 'Ground037', 'Ground037'), ('Grass_dark', 'Ground007', 'Ground007'),
        ('Sand_Dry_Soil', 'Ground037', 'Ground037'), ('Terrain_Grass_02_a', 'Ground037', 'Ground037'),
        ('ConcreteBare0440', 'Rock030', 'Rock030'), ('ConcreteBare0356', 'Concrete012', 'Concrete012'),
        ('ConcreteBunker0260', 'Concrete012', 'Concrete012'), ('ConcreteBunkerDamaged0110', 'Concrete012', 'Concrete012'),
        ('ConcreteFloors0058', 'Concrete034', 'Concrete034'), ('ConcreteFloors0131', 'Concrete034', 'Concrete034'),
        ('BrickLargeBlocks0026', 'Bricks087', 'Bricks087'), ('BrickSmallBrown0255', 'Bricks087', 'Bricks087'),
        ('BrickSmallBrown0469', 'Bricks087', 'Bricks087'), ('BrickSmallBrown0471', 'Bricks087', 'Bricks087'),
        ('Wood_PlanksOld', 'Wood028', 'Wood028'), ('WoodPlanksOld0273', 'Planks015', 'Planks015'),
        ('WoodPlanksOld0292', 'Planks015', 'Planks015'), ('WoodPlanksPainted0342', 'Wood028', 'Wood028'),
        ('RoofingPlates0013', 'MetalPlates001', 'MetalPlates001'), ('RooftilesCeramicOld0019', 'RoofingTiles013D', 'RoofingTiles013D'),
        ('RooftilesCeramicOld0099', 'RoofingTiles013D', 'RoofingTiles013D'), ('RooftilesWood0078', 'Wood028', 'Wood028'),
        ('TexturesCom_BarkDecidious0217_1_M', 'Bark007', 'Bark007'),
        ('metal_seamless_rust_by_jojo_ojoj', 'Rust006', 'Rust006'), ('Metal_Rust_Hedgehog', 'Metal025', 'Metal025'),
        ('dirty-steel-sheet-texture', 'Metal016', 'Metal016'), ('Fence1', 'Wood028', 'Wood028'),
        ('Fence2', 'Planks015', 'Planks015'), ('Log_Fence', 'Bark007', 'Bark007'),
        ('StoneGroutless0035', 'Rock030', 'Rock030'), ('StoneMessy0070', 'Rock030', 'Rock030'),
        ('StoneMessy0245', 'Rock030', 'Rock030'), ('StoneRegular0300', 'Rock030', 'Rock030'),
        ('TilesPlain0139', 'Concrete034', 'Concrete034'), ('TilesPlain0260', 'Concrete034', 'Concrete034'),
        ('ConcreteBunker0162', 'Concrete012', 'Concrete012'),
        ('TexturesCom_ConcreteBunker0162_1_seamless_S', 'Concrete012', 'Concrete012'),
        ('TexturesCom_FabricPlain0144_4_Desat', 'Fabric013', 'Fabric013'),
        ('TexturesCom_Snow0160_3_seamless_S', 'Snow007A', 'Snow007A'),
    ]
    for nm, aid, naid in env_map:
        do_tex(nm, lambda x, a=aid: HQ.load_hq(a, 'Color', (1024, 1024)) or x, (1024, 1024), 'env PBR color 1K')
        nname = nm + '_normal'
        if nname in tex_by_name:
            do_tex(nname, lambda x, a=naid: HQ.load_hq(a, 'NormalGL', (512, 512)) or x, (512, 512), 'NormalGL env 512')
        gname = 'GNSJ_Norm_' + nm
        if gname in tex_by_name:
            do_tex(gname, lambda x, a=naid: HQ.load_hq(a, 'NormalGL', (512, 512)) or x, (512, 512), 'NormalGL env 512')

    for nm, aid in [('GNSJ_Bark007_N', 'Bark007'), ('GNSJ_Concrete012_N', 'Concrete012'), ('GNSJ_Fabric013_N', 'Fabric013'),
                    ('GNSJ_Planks015_N', 'Planks015'), ('GNSJ_RustSteel_N', 'Rust006'), ('GNSJ_WoodSiding012_N', 'Wood028'),
                    ('GNSJ_Higgins_N', 'Metal016'), ('GNSJ_Norm_Fence1', 'Wood028'), ('GNSJ_Norm_Fence2', 'Planks015'),
                    ('TexturesCom_Ground_MudWet_1K_normal', 'Ground007'), ('TexturesCom_Ground_Soil3_3x3_1K_normal', 'Ground037')]:
        do_tex(nm, lambda x, a=aid: HQ.load_hq(a, 'NormalGL', (512, 512)) or x, (512, 512), 'NormalGL detail 512')

    for nm in list(tex_by_name.keys()):
        if not nm.startswith('GNSJ_'):
            continue
        if nm.endswith('_Albedo'):
            aid = 'Metal025' if 'steel' in nm.lower() or 'silver' in nm.lower() else ('Metal016' if 'brass' in nm.lower() else 'Metal025')
            do_tex(nm, lambda x, a=aid: HQ.upgrade_gun_albedo(x, a, 'Wood066', 1024), (1024, 1024), 'gun albedo 1K')
        elif nm.endswith('_Norm'):
            do_tex(nm, lambda x: HQ.load_hq('Metal016', 'NormalGL', (512, 512)) or x, (512, 512), 'gun normal 512')
    do_tex('Gun_Normal_Universal', lambda x: HQ.load_hq('Metal025', 'NormalGL', (512, 512)) or x, (512, 512), 'universal gun normal 512')

    gun_names = ['Kar98k', 'LeeEnfield', 'LeeEnfieldMkIV', 'M1 Garand', 'M1915', 'M2 Browning', 'M3GreaseGun', 'MG34', 'MG42',
                 'MosinNagant', 'MP40', 'PPSh41', 'Sten', 'STG 44', 'ThompsonM1A1', 'BAR1918A2', 'Bazooka', 'Panzerfaust', 'WaltherP38', 'Welrod', 'VG1_5']
    for gn in gun_names:
        if gn in tex_by_name:
            do_tex(gn, lambda x: HQ.upgrade_gun_albedo(x, 'Metal025', 'Wood066', 1024), None, 'detail legacy weapon')

    ui_names = ['Match_Host_Thumb', 'Match_Join_Thumb', 'Match_Online_Thumb', 'Splash Screen Unity Logo', 'texture_menu', 'object_menu',
                'Weather_Panel', 'MinimapView', 'round_thic_bar', 'round Rect', 'noHud', 'Background', 'uienemy']
    ui_names += [n for n in tex_by_name.keys() if n.startswith('button-') or n.startswith('button_')]
    ui_names = list(dict.fromkeys(ui_names))
    for un in ui_names:
        if un in tex_by_name:
            do_tex(un, HQ.tactical_ui, None, 'tactical HUD')

    print(f'Upgraded texture objects: {len(report["upgraded_textures"])} (expected 168)', flush=True)

    # ---------------- 3. Material PBR tuning ----------------
    print('--- 3. Tuning material PBR floats & postprocessing ---', flush=True)
    for mn, mrs in mat_by_name.items():
        low = mn.lower()
        if any(k in low for k in ('gun', 'weapon', 'metal', 'steel', 'tank', 'sherman', 'jadg', 'track', 'bazooka', 'panzerfaust', 'grenade', 'brass', 'silver')):
            metal, gloss = 0.72, 0.38
        elif any(k in low for k in ('wood', 'plank', 'fence', 'crate', 'bark')):
            metal, gloss = 0.0, 0.58
        elif any(k in low for k in ('uniform', 'soldier', 'fabric', 'cloth', 'backpack', 'helmet')):
            metal, gloss = 0.0, 0.86
        elif any(k in low for k in ('concrete', 'brick', 'stone', 'rock', 'roof', 'tile', 'ground', 'grass', 'sand', 'snow', 'terrain', 'village', 'bunker')):
            metal, gloss = 0.0, 0.82
        else:
            continue
        for mr in mrs:
            tt = read_tt(mr)
            sp = tt.get('m_SavedProperties')
            if not sp:
                continue
            for fk, fv in [('_Metallic', metal), ('_Glossiness', gloss), ('_Smoothness', gloss), ('_BumpScale', 1.0)]:
                set_float(sp, fk, fv)
            save_tt(mr, tt)
            report['tuned_materials'].append({'name': mn, 'metallic': metal, 'gloss': gloss})

    # Clean color (no noir filter); keep grain subtle so image stays crisp
    for mr in mat_by_name.get('CustomPostProcessing', []):
        tt = read_tt(mr); sp = tt['m_SavedProperties']
        for fk, fv in [('_GrainIntensity', 0.20), ('_GrainGamma', 0.80), ('_GlobalCamGrayscale', 0.0), ('_GlobalCamExposure', 0.0)]:
            set_float(sp, fk, fv)
        save_tt(mr, tt)
        report['postprocess'] = 'grain 0.20, gamma 0.80, grayscale 0.0 (clean color)'

    for mr in mat_by_name.get('Sky_Custom', []):
        tt = read_tt(mr); sp = tt['m_SavedProperties']
        set_float(sp, '_SkyFogAmount', 0.024)
        save_tt(mr, tt)
    print(f'Tuned materials: {len(report["tuned_materials"])} (expected 143)', flush=True)


# ---------------- 4. Soldiers (hierarchy-correct) ----------------
print('--- 4. Injecting realistic CC0 WW2 soldiers (hierarchy-safe) ---', flush=True)

def local_mat(t):
    p = t['m_LocalPosition']; q = t['m_LocalRotation']; s = t['m_LocalScale']
    x, y, z, w = q['x'], q['y'], q['z'], q['w']
    n = math.sqrt(x*x + y*y + z*z + w*w) or 1.0
    x, y, z, w = x/n, y/n, z/n, w/n
    # rotation matrix from unit quaternion
    R = np.array([
        [1 - 2*(y*y + z*z), 2*(x*y - z*w),     2*(x*z + y*w)],
        [2*(x*y + z*w),     1 - 2*(x*x + z*z), 2*(y*z - x*w)],
        [2*(x*z - y*w),     2*(y*z + x*w),     1 - 2*(x*x + y*y)],
    ], dtype=np.float64)
    M = np.eye(4)
    M[:3, 0] = R[:, 0] * s['x']
    M[:3, 1] = R[:, 1] * s['y']
    M[:3, 2] = R[:, 2] * s['z']
    M[:3, 3] = [p['x'], p['y'], p['z']]
    return M

def trs_from_mat(M):
    L = M[:3, :3]
    sx = float(np.linalg.norm(L[:, 0]))
    sy = float(np.linalg.norm(L[:, 1]))
    sz = float(np.linalg.norm(L[:, 2]))
    R = np.column_stack([L[:, 0]/sx, L[:, 1]/sy, L[:, 2]/sz])
    if np.linalg.det(R) < 0:
        R[:, 0] = -R[:, 0]; sx = -sx
    tr = float(R[0,0] + R[1,1] + R[2,2])
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        w = 0.25 * s; x = (R[2,1] - R[1,2])/s; y = (R[0,2] - R[2,0])/s; z = (R[1,0] - R[0,1])/s
    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        s = math.sqrt(1.0 + R[0,0] - R[1,1] - R[2,2]) * 2
        w = (R[2,1] - R[1,2])/s; x = 0.25*s; y = (R[0,1] + R[1,0])/s; z = (R[0,2] + R[2,0])/s
    elif R[1,1] > R[2,2]:
        s = math.sqrt(1.0 + R[1,1] - R[0,0] - R[2,2]) * 2
        w = (R[0,2] - R[2,0])/s; x = (R[0,1] + R[1,0])/s; y = 0.25*s; z = (R[1,2] + R[2,1])/s
    else:
        s = math.sqrt(1.0 + R[2,2] - R[0,0] - R[1,1]) * 2
        w = (R[1,0] - R[0,1])/s; x = (R[0,2] + R[2,0])/s; y = (R[1,2] + R[2,1])/s; z = 0.25*s
    qn = math.sqrt(x*x + y*y + z*z + w*w)
    q = (x/qn, y/qn, z/qn, w/qn)
    t = M[:3, 3]
    return q, t, (sx, sy, sz)

class SfAlloc:
    def __init__(self, sf):
        self.sf = sf
        self.fn = sf.name
        self._next = max(sf.objects.keys()) + 1
        self.tex34_t = None
        for pid, o in sf.objects.items():
            if o.type.name == 'Texture2D':
                tt = read_tt(o)
                sd = tt.get('m_StreamData') or {}
                if int(tt.get('m_TextureFormat', 0)) == 34 and tt.get('m_Width', 0) >= 64 and sd.get('path', '').endswith('.resS'):
                    self.tex34_t = o
                    self.tex34_sd_path = sd['path']
                    break
        self.tex34_sd_path = getattr(self, 'tex34_sd_path', '') or 'sharedassets1.assets.resS'

    def new_pid(self):
        while self._next in self.sf.objects:
            self._next += 1
        pid = self._next
        self._next += 1
        return pid

    def clone(self, tmpl):
        pid = self.new_pid()
        nr = copy.copy(tmpl)
        raw = tmpl.get_raw_data()
        nr.path_id = pid
        nr.set_raw_data(raw)
        nr.byte_start = 0
        nr.byte_size = len(raw)
        nr.reader = EndianBinaryReader(raw, endian=tmpl.reader.endian)
        self.sf.objects[pid] = nr
        self.sf.mark_changed()
        assert nr.path_id == pid and self.sf.objects[pid] is nr
        return pid, nr

    def add_texture(self, pil_img, fmt, mipmap_count, name, aniso=4):
        assert self.tex34_t is not None, f'No stream fmt34 template in {self.fn}'
        tmpl = self.tex34_t
        pid, nr = self.clone(tmpl)
        d = nr.read()
        im = pil_img.convert('RGB') if fmt == 34 else pil_img.convert('RGBA')
        if mipmap_count is None:
            mipmap_count = int(math.floor(math.log2(max(im.size)))) + 1
        d.set_image(im, fmt, int(mipmap_count))
        new_raw = bytes(d.image_data)
        d.m_Name = name
        ts = d.m_TextureSettings
        ts.m_FilterMode = 1; ts.m_Aniso = int(aniso); ts.m_MipBias = 0.0
        ts.m_WrapU = 0; ts.m_WrapV = 0; ts.m_WrapW = 0
        rkey = ntpath.basename(self.tex34_sd_path)
        write_texture_data_to_stream(d, new_raw, rkey, None, None, self.tex34_sd_path)
        wrap_save_and_sync(d)
        return pid

    def add_material(self, tmpl_mat, name, tex_pp=None, float_vals=None, color_vals=None):
        pid, nr = self.clone(tmpl_mat)
        tt = read_tt(nr)
        tt['m_Name'] = name
        sp = tt['m_SavedProperties']
        if tex_pp:
            for prop, val in tex_pp.items():
                tex_pid, sc = val[0], (val[1] if len(val) > 1 else (1.0, 1.0))
                pptr = {'m_FileID': 0, 'm_PathID': int(tex_pid)}
                found = False
                for pair in sp['m_TexEnvs']:
                    k = pair[0] if isinstance(pair, (tuple, list)) else pair.get('first')
                    v = pair[1] if isinstance(pair, (tuple, list)) else pair.get('second')
                    if k == prop:
                        v['m_Texture'] = pptr
                        v['m_Scale'] = {'x': float(sc[0]), 'y': float(sc[1])}
                        v['m_Offset'] = {'x': 0.0, 'y': 0.0}
                        found = True
                        break
                if not found:
                    sp['m_TexEnvs'].append((prop, {'m_Texture': pptr, 'm_Scale': {'x': float(sc[0]), 'y': float(sc[1])}, 'm_Offset': {'x': 0.0, 'y': 0.0}}))
        if float_vals:
            for fk, fv in float_vals.items():
                set_float(sp, fk, fv)
        if color_vals:
            for ck, cv in color_vals.items():
                cd = {'r': float(cv[0]), 'g': float(cv[1]), 'b': float(cv[2]), 'a': float(cv[3]) if len(cv) > 3 else 1.0}
                for pair in sp['m_Colors']:
                    k = pair[0] if isinstance(pair, (tuple, list)) else pair.get('first')
                    if k == ck:
                        v = pair[1] if isinstance(pair, (tuple, list)) else pair.get('second')
                        v.update(cd)
                        break
        save_tt(nr, tt)
        return pid

def build_unity_mesh(alloc, m_tmpl, mm_sub_tmpl, mesh_name, parts):
    submeshes, idx_all, voff = [], [], 0
    V_parts, N_parts, UV_parts, T_parts = [], [], [], []
    for p in parts:
        V = np.asarray(p.verts, dtype=np.float64)
        F = np.asarray(p.faces, dtype=np.int64)
        N = np.asarray(p.normals, dtype=np.float64) if p.normals is not None else np.zeros_like(V)
        nl = np.linalg.norm(N, axis=1, keepdims=True); nl[nl < 1e-12] = 1.0; N /= nl
        UV = np.asarray(p.uvs, dtype=np.float64) if p.uvs is not None else np.zeros((len(V), 2))
        TW = np.tile(np.array([1.0, 0.0, 0.0, 1.0]), (len(V), 1))
        assert len(V) + voff < 65535
        fg = F + voff
        clean = []
        for i in range(0, len(fg.reshape(-1)), 3):
            a, b, c = int(fg.reshape(-1)[i]), int(fg.reshape(-1)[i+1]), int(fg.reshape(-1)[i+2])
            if a != b and b != c and a != c:
                clean.extend((a, b, c))
        fb = len(idx_all) * 2
        idx_all.extend(clean)
        mn, mx = V.min(0), V.max(0); ctr, ext = (mn+mx)*0.5, (mx-mn)*0.5
        sd = dict(mm_sub_tmpl)
        sd.update({'firstByte': int(fb), 'indexCount': int(len(clean)), 'topology': 0, 'baseVertex': 0,
                   'firstVertex': int(voff), 'vertexCount': int(len(V)),
                   'localAABB': {'m_Center': {'x': float(ctr[0]), 'y': float(ctr[1]), 'z': float(ctr[2])},
                                 'm_Extent': {'x': max(float(ext[0]), 1e-6), 'y': max(float(ext[1]), 1e-6), 'z': max(float(ext[2]), 1e-6)}}})
        submeshes.append(sd)
        V_parts.append(V); N_parts.append(N); UV_parts.append(UV); T_parts.append(TW)
        voff += len(V)
    VA, NA, UVA, TA = np.vstack(V_parts), np.vstack(N_parts), np.vstack(UV_parts), np.vstack(T_parts)
    arr48 = np.zeros((len(VA), 12), dtype=np.float32)
    arr48[:, 0:3] = VA; arr48[:, 3:6] = NA; arr48[:, 6:10] = TA; arr48[:, 10:12] = UVA
    pid, nr = alloc.clone(m_tmpl)
    mm = read_tt(m_tmpl)
    chans = [dict(c) for c in mm['m_VertexData']['m_Channels']]
    dims = {0: 3, 1: 3, 2: 4, 4: 2}; offs = {0: 0, 1: 12, 2: 24, 4: 40}
    for i, c in enumerate(chans):
        dim = dims.get(i, 0)
        c['stream'] = 0; c['format'] = 0; c['dimension'] = dim; c['offset'] = offs.get(i, 0) if dim > 0 else 0
    mm['m_VertexData'] = {'m_VertexCount': int(len(VA)), 'm_Channels': chans, 'm_DataSize': arr48.tobytes()}
    mm['m_IndexFormat'] = 0
    ib = np.asarray(idx_all, dtype='<u2').tobytes()
    if len(ib) % 4:
        ib += b'\x00' * (4 - len(ib) % 4)
    mm['m_IndexBuffer'] = list(ib)
    mm['m_SubMeshes'] = submeshes
    mn, mx = VA.min(0), VA.max(0); c_all, e_all = (mn+mx)*0.5, (mx-mn)*0.5
    mm['m_LocalAABB'] = {'m_Center': {'x': float(c_all[0]), 'y': float(c_all[1]), 'z': float(c_all[2])},
                         'm_Extent': {'x': max(float(e_all[0]), 1e-5), 'y': max(float(e_all[1]), 1e-5), 'z': max(float(e_all[2]), 1e-5)}}
    mm['m_Name'] = mesh_name; mm['m_MeshCompression'] = 0; mm['m_IsReadable'] = True
    mm['m_KeepVertices'] = True; mm['m_KeepIndices'] = True
    mm['m_StreamData'] = {'offset': 0, 'size': 0, 'path': ''}
    for k in ('m_BindPose', 'm_BoneNameHashes'):
        if isinstance(mm.get(k), list):
            mm[k] = []
    for k in ('m_BakedConvexCollisionMesh', 'm_BakedTriangleCollisionMesh'):
        if isinstance(mm.get(k), list):
            mm[k] = []
    save_tt(nr, mm)
    return pid

def extract_parts(glb_path, tag):
    raw = load_model_parts(glb_path)
    assert raw and len(raw) >= 1
    # merge all parts if multiple
    V = np.vstack([np.asarray(p.verts, dtype=np.float64) for p in raw])
    F_off = []; off = 0
    N_list = []; UV_list = []
    for p in raw:
        Vp = np.asarray(p.verts, dtype=np.float64)
        F_off.append(np.asarray(p.faces, dtype=np.int64) + off)
        N_list.append(np.asarray(p.normals, dtype=np.float64) if p.normals is not None else np.zeros_like(Vp))
        UV_list.append(np.asarray(p.uvs, dtype=np.float64) if p.uvs is not None else np.zeros((len(Vp), 2)))
        off += len(Vp)
    F = np.vstack(F_off); N = np.vstack(N_list); UV = np.vstack(UV_list)
    mn, mx = V.min(0), V.max(0)
    scale = 1.80 / (mx[1] - mn[1])
    yoff = 0.0 - mn[1] * scale
    Vw = V * scale + np.array([0.0, yoff, 0.0], dtype=np.float64)
    tri_c = Vw[F].mean(axis=1)
    region = []
    for c in tri_c:
        x, y = c[0], c[1]
        if y > 1.48: region.append('Head')
        elif y > 0.92:
            if x < -0.26: region.append('LeftArm')
            elif x > 0.26: region.append('RightArm')
            else: region.append('Spine2')
        else:
            region.append('LeftUpLeg' if x < 0 else 'RightUpLeg')
    out = {}
    for rname in ('Head', 'Spine2', 'LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg'):
        sel = [i for i, r in enumerate(region) if r == rname]
        assert sel, f'empty region {rname} for {tag}'
        ff = F[sel]
        used = np.unique(ff.reshape(-1))
        remap = {int(o): i for i, o in enumerate(used)}
        nf = np.array([[remap[int(a)], remap[int(b)], remap[int(c)]] for a, b, c in ff], dtype=np.int64)
        out[rname] = Part(rname, Vw[used], nf, uvs=UV[used], normals=N[used])
    b = open(glb_path, 'rb').read()
    ln = struct.unpack_from('<I', b, 12)[0]
    j = json.loads(b[20:20+ln]); off = 20 + ln; bufs = []
    while off + 8 <= len(b):
        bl, bt = struct.unpack_from('<I4s', b, off)
        if bt == b'BIN\x00': bufs.append(b[off+8:off+8+bl])
        off += 8 + bl
    imgs = {}
    for img in j.get('images', []):
        bv = j['bufferViews'][img['bufferView']]
        data = bufs[0][bv.get('byteOffset', 0):bv.get('byteOffset', 0)+bv['byteLength']]
        imgs[img['name']] = Image.open(BytesIO(data)).convert('RGB')
    print(f'  {tag}: {len(V)} verts -> regions ' + ','.join(f'{k}={len(v.verts)}' for k, v in out.items()), flush=True)
    return out, imgs

SOLDIER_DATA = {
    'GER': extract_parts(HERE + '/soldier_src/world-war-ii-soldier.glb', 'GER WW2 soldier'),
    'USA': extract_parts(HERE + '/soldier_src/soldier-in-gas-mask.glb', 'USA gasmask soldier'),
}

PARTS_ORDER = ('Head', 'Spine2', 'LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg')

# Templates & allocs per file
allocs = {}
templates = {}
for sf_name in ('sharedassets1.assets', 'level1'):
    sf = bf.files[sf_name]
    allocs[sf_name] = SfAlloc(sf)
    tmpl = {}
    # choose GameObject template = PolySoldier GO (clean non-prefab scene/prefab root, layer 14)
    for pid in sorted(sf.objects.keys()):
        o = sf.objects[pid]
        tn = o.type.name
        if tn == 'GameObject' and read_tt(o).get('m_Name') == 'PolySoldier' and 'go' not in tmpl:
            tmpl['go'] = o
        if tn == 'Transform' and 'tr' not in tmpl:
            tt = read_tt(o)
            if tt.get('m_Father', {}).get('m_PathID') and tt.get('m_Father', {}).get('m_FileID') == 0:
                tmpl['tr'] = o
        if tn == 'MeshFilter' and 'mf' not in tmpl:
            tmpl['mf'] = o
        if tn == 'MeshRenderer' and 'mr' not in tmpl:
            tt = read_tt(o)
            if (tt.get('m_StaticBatchInfo') or {}).get('subMeshCount', 0) == 0:
                tmpl['mr'] = o
        if tn == 'Material' and read_tt(o).get('m_Name') == 'PolySolider' and 'mat' not in tmpl:
            tmpl['mat'] = o
        if tn == 'Mesh' and 'mesh' not in tmpl:
            tt = read_tt(o)
            if not tt.get('m_BindPose') and len(tt.get('m_SubMeshes', [])) >= 1:
                tmpl['mesh'] = o; tmpl['sub'] = tt['m_SubMeshes'][0]
    if 'go' not in tmpl:
        for pid in sorted(sf.objects.keys()):
            if sf.objects[pid].type.name == 'GameObject':
                tmpl['go'] = sf.objects[pid]; break
    if 'mat' not in tmpl:
        tmpl['mat'] = templates['sharedassets1.assets']['mat'] if 'sharedassets1.assets' in templates else None
    need_k = ('go', 'tr', 'mf', 'mr', 'mesh') if sf_name == 'sharedassets1.assets' else ('go', 'tr', 'mf', 'mr')
    for k in need_k:
        assert k in tmpl, f'Missing template {k} in {sf_name}: {list(tmpl.keys())}'
    templates[sf_name] = tmpl
    print('  templates ready in', sf_name, flush=True)

# Meshes & materials created in sharedassets1.assets only
al_s1 = allocs['sharedassets1.assets']
tm_s1 = templates['sharedassets1.assets']
soldier_mat_pid = {}
for var, (regions, imgs) in SOLDIER_DATA.items():
    t_alb = al_s1.add_texture(imgs['diffuse'].resize((1024, 1024), Image.Resampling.LANCZOS), 34, None,
                              f'GNSJ_Soldier_{var}_Diffuse', aniso=4)
    t_nrm = al_s1.add_texture(imgs['normal'].resize((512, 512), Image.Resampling.LANCZOS), 34, None,
                              f'GNSJ_Soldier_{var}_Normal', aniso=4)
    mat_pid = al_s1.add_material(tm_s1['mat'], f'GNSJ_Soldier_{var}_PBRMat',
                                 tex_pp={'_MainTex': (t_alb, (1, 1)), '_MainTexBump': (t_nrm, (1, 1))},
                                 float_vals={'_Glossiness': 0.55, '_Smoothness': 0.45, '_Metallic': 0.04, '_BumpScale': 1.0},
                                 color_vals={'_Color': (1, 1, 1, 1)})
    soldier_mat_pid[var] = mat_pid
    print(f'  soldier {var}: diffuse tex pid={t_alb}, normal tex pid={t_nrm}, mat pid={mat_pid}', flush=True)

mesh_pool = {}
for var, (regions, _) in SOLDIER_DATA.items():
    for rname, part in regions.items():
        mpid = build_unity_mesh(al_s1, tm_s1['mesh'], tm_s1['sub'], f'GNSJ_RealSoldier_{var}_{rname}_Mesh', [part])
        mesh_pool[(var, rname)] = mpid
print('Built 12 reusable soldier part meshes in sharedassets1.assets', flush=True)

# Externals m_FileID for sharedassets1.assets in each file
sf1_pid_in_level1 = None
for idx, e in enumerate(bf.files['level1'].externals):
    ep = getattr(e, 'path', '') or ''
    if ntpath.basename(ep) == 'sharedassets1.assets':
        sf1_pid_in_level1 = idx + 1
        break
assert sf1_pid_in_level1 is not None, 'sharedassets1.assets not in level1 externals!'
print('level1 m_FileID for sharedassets1.assets =', sf1_pid_in_level1, flush=True)

injected_per_file = {}
for sf_name in ('sharedassets1.assets', 'level1'):
    sf = bf.files[sf_name]
    al = allocs[sf_name]; tm = templates[sf_name]
    t_objs = {pid: o for pid, o in sf.objects.items() if o.type.name == 'Transform' and o.path_id == pid}
    tmap = {pid: read_tt(o) for pid, o in t_objs.items()}
    g_objs = {pid: o for pid, o in sf.objects.items() if o.type.name == 'GameObject'}
    gmap_name = {pid: read_tt(o)['m_Name'] for pid, o in g_objs.items()}

    mat_file_id = 0 if sf_name == 'sharedassets1.assets' else sf1_pid_in_level1
    children_add = {}   # bone_tr_pid -> list of child tr PPtr dicts
    bone_variant_owner = {}
    slots_seen = {}     # bone_tr_pid -> list of rnames assigned
    file_injected = 0

    # collect Hips in this file
    hips_list = []
    for pid, t in tmap.items():
        go_pid = t['m_GameObject']['m_PathID'] if t['m_GameObject']['m_FileID'] == 0 else 0
        if gmap_name.get(go_pid) == 'mixamorig:Hips':
            hips_list.append(pid)
    hips_list.sort()
    assert len(hips_list) == 2, f'Expected 2 Hips in {sf_name}, got {len(hips_list)}'

    for hpid in hips_list:
        # walk up to PolySoldier_* root Transform
        cur = hpid; root_pid = None; root_name = ''
        while cur and cur in tmap:
            t = tmap[cur]
            gp = t['m_GameObject']['m_PathID'] if t['m_GameObject']['m_FileID'] == 0 else 0
            nm = gmap_name.get(gp, '')
            if nm.startswith('PolySoldier_'):
                root_pid = cur; root_name = nm; break
            f = t['m_Father']
            cur = f['m_PathID'] if f['m_FileID'] == 0 and f['m_PathID'] else None
        assert root_pid is not None, f'No PolySoldier_* root for Hips {hpid} in {sf_name}'
        variant = 'USA' if 'USA' in root_name else 'GER'

        # subtree relative matrices and bone name map strictly within root_pid subtree
        mrel = {root_pid: np.eye(4, dtype=np.float64)}
        stack = [root_pid]
        while stack:
            p = stack.pop()
            t = tmap[p]
            for ch in t['m_Children']:
                if ch['m_FileID'] != 0:
                    continue
                cp = ch['m_PathID']
                if cp not in t_objs or cp in mrel:
                    continue
                ct = tmap[cp]
                if ct['m_Father']['m_FileID'] != 0 or ct['m_Father']['m_PathID'] != p:
                    continue
                mrel[cp] = mrel[p] @ local_mat(ct)
                stack.append(cp)

        bone_tr_by_name = {}
        for pid in mrel:
            t = tmap[pid]
            gp = t['m_GameObject']['m_PathID'] if t['m_GameObject']['m_FileID'] == 0 else 0
            nm = gmap_name.get(gp)
            if nm and nm.startswith('mixamorig:') and nm not in bone_tr_by_name:
                bone_tr_by_name[nm] = pid

        print(f'  armature root={root_name} variant={variant} hips={hpid} subtree_bones={len(bone_tr_by_name)}', flush=True)
        regions, _ = SOLDIER_DATA[variant]
        for rname in PARTS_ORDER:
            part = regions[rname]
            bname = 'mixamorig:' + rname
            assert bname in bone_tr_by_name, f'Missing bone {bname} inside {root_name} subtree in {sf_name}'
            bone_pid = bone_tr_by_name[bname]
            B = mrel[bone_pid]
            q_local, t_local, s_local = trs_from_mat(np.linalg.inv(B))
            assert max(abs(s - 1.0) for s in s_local) < 1e-3, f'Unexpected scale on L for {bname}: {s_local}'

            # create GO + Transform + MeshFilter + MeshRenderer
            go_pid, new_go = al.clone(tm['go'])
            tr_pid, new_tr = al.clone(tm['tr'])
            mf_pid, new_mf = al.clone(tm['mf'])
            mr_pid, new_mr = al.clone(tm['mr'])

            got = read_tt(new_go)
            got['m_Name'] = f'GNSJ_RealSoldier_{variant}_{rname}'
            got['m_Layer'] = 14
            got['m_IsActive'] = True
            got['m_Component'] = [{'component': {'m_FileID': 0, 'm_PathID': p}} for p in (tr_pid, mf_pid, mr_pid)]
            save_tt(new_go, got)

            trt = read_tt(new_tr)
            trt['m_GameObject'] = {'m_FileID': 0, 'm_PathID': go_pid}
            trt['m_LocalPosition'] = {'x': float(t_local[0]), 'y': float(t_local[1]), 'z': float(t_local[2])}
            trt['m_LocalRotation'] = {'x': float(q_local[0]), 'y': float(q_local[1]), 'z': float(q_local[2]), 'w': float(q_local[3])}
            trt['m_LocalScale'] = {'x': float(s_local[0]), 'y': float(s_local[1]), 'z': float(s_local[2])}
            trt['m_Children'] = []
            trt['m_Father'] = {'m_FileID': 0, 'm_PathID': int(bone_pid)}
            save_tt(new_tr, trt)

            mft = read_tt(new_mf)
            mft['m_GameObject'] = {'m_FileID': 0, 'm_PathID': go_pid}
            mft['m_Mesh'] = {'m_FileID': int(mat_file_id), 'm_PathID': int(mesh_pool[(variant, rname)])}
            save_tt(new_mf, mft)

            mrt = read_tt(new_mr)
            mrt['m_GameObject'] = {'m_FileID': 0, 'm_PathID': go_pid}
            mrt['m_Materials'] = [{'m_FileID': int(mat_file_id), 'm_PathID': int(soldier_mat_pid[variant])}]
            mrt['m_Enabled'] = True
            if 'm_StaticBatchInfo' in mrt:
                mrt['m_StaticBatchInfo'] = {'firstSubMesh': 0, 'subMeshCount': 0}
            save_tt(new_mr, mrt)

            # also ensure the bone's variant matches (sanity)
            prev_var = bone_variant_owner.setdefault(bone_pid, variant)
            assert prev_var == variant, f'Bone {bone_pid} shared across variants?!'
            slots_seen.setdefault(bone_pid, []).append(rname)
            children_add.setdefault(bone_pid, []).append({'m_FileID': 0, 'm_PathID': int(tr_pid)})
            file_injected += 1

    # Apply m_Children updates ONCE per bone using stateless read_tt
    for bone_pid, adds in children_add.items():
        assert len(slots_seen[bone_pid]) == len(set(slots_seen[bone_pid])), f'duplicate part slots on bone {bone_pid}'
        bt_obj = t_objs[bone_pid]
        bt = read_tt(bt_obj)
        existing = bt['m_Children']
        for a in adds:
            if not any(c['m_FileID'] == 0 and c['m_PathID'] == a['m_PathID'] for c in existing):
                existing.append({'m_FileID': int(a['m_FileID']), 'm_PathID': int(a['m_PathID'])})
        bt['m_Children'] = existing
        save_tt(bt_obj, bt)

    # verify immediate bidirectional consistency in memory via stateless read_tt
    for bone_pid, adds in children_add.items():
        bt = read_tt(t_objs[bone_pid])
        cpids = [c['m_PathID'] for c in bt['m_Children'] if c['m_FileID'] == 0]
        for a in adds:
            assert a['m_PathID'] in cpids, f'in-memory check failed: {a["m_PathID"]} missing in children of {bone_pid}'
    injected_per_file[sf_name] = file_injected
    print(f'  {sf_name}: injected {file_injected} parts with verified m_Father<->m_Children', flush=True)

assert injected_per_file == {'sharedassets1.assets': 12, 'level1': 12}, injected_per_file

# Disable original 12 mixamorig SkinnedMeshRenderers
disabled_smr = 0
for o in env.objects:
    if o.type.name == 'SkinnedMeshRenderer':
        tt = read_tt(o)
        is_mix = False
        tmap_f = bf.files[o.assets_file.name]
        for b in tt.get('m_Bones', []):
            if b['m_FileID'] == 0 and b['m_PathID'] in tmap_f.objects:
                bo = tmap_f.objects[b['m_PathID']]
                if bo.type.name == 'Transform':
                    bt = read_tt(bo)
                    gpid = bt['m_GameObject']['m_PathID'] if bt['m_GameObject']['m_FileID'] == 0 else 0
                    if gpid in tmap_f.objects and tmap_f.objects[gpid].type.name == 'GameObject':
                        if read_tt(tmap_f.objects[gpid])['m_Name'].startswith('mixamorig:'):
                            is_mix = True; break
        if is_mix:
            tt['m_Enabled'] = False
            save_tt(o, tt)
            disabled_smr += 1

report['injected_soldiers'] = {'per_file': injected_per_file, 'old_smr_disabled': disabled_smr}
print(f'Disabled old SMRs: {disabled_smr}', flush=True)

# Flush resS and save with lz4hc (UnityPy 1.25.2 chunk_based_compress already per-chunk correct)
print('--- 5. Flushing .resS and saving bundle (lz4hc) ...', flush=True)
flush_res_s_buffers()
DRY = bool(os.environ.get('DRY_SKIP_TEX'))
saved = bf.save(packer='original')  # original = LZ4HC (data_flag=195, block_info_flag=3) in UnityPy 1.25.2
out_path = (OUT_BUNDLE + '.dry_test.unity3d') if DRY else OUT_BUNDLE
open(out_path, 'wb').write(saved)
if DRY:
    print('DRY TEST SAVED', out_path, len(saved), flush=True)
    sys.exit(0)
report['bundle_size'] = len(saved)
report['elapsed_sec'] = round(time.time() - t_start, 1)
open(OUT_REPORT, 'w', encoding='utf-8').write(json.dumps(report, ensure_ascii=False, indent=1))
print(f'SAVED {OUT_BUNDLE}: {len(saved)/1048576:.2f} MiB, tex={len(report["upgraded_textures"])}, mats={len(report["tuned_materials"])}, took {report["elapsed_sec"]}s', flush=True)
