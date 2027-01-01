#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""清道夫美化版 1.0.7.rc1 —— 4K PBR 写实 + 仿真士兵建模全量升级管线。
输入：gnsj/beauty_dist/data.unity3d（1.0.6 美化成品）
输出：gnsj/beauty_dist/data_hq_rc1.unity3d
"""
import os, sys, json, math, time, copy, struct, ntpath
import numpy as np
from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import UnityPy
from UnityPy.streams.EndianBinaryReader import EndianBinaryReader
from UnityPy.helpers import CompressionHelper
from UnityPy.helpers.CompressionHelper import COMPRESSION_CHUNK_SIZE_MAP, COMPRESSION_MAP
from hdr_io import hdr_to_sky_pil
import hq_assets as HQ
from model_io import load_model_parts, Part

ROOT = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000'
SRC_BUNDLE = ROOT + '/gnsj/beauty_dist/data.unity3d'
OUT_BUNDLE = ROOT + '/gnsj/beauty_dist/data_hq_rc1.unity3d'
OUT_REPORT = ROOT + '/gnsj/beauty_dist/hq_rc1_report.json'

t_start = time.time()
print('Loading 1.0.6 beauty bundle ...', flush=True)
env = UnityPy.load(SRC_BUNDLE)
bf = env.file

# ---------------- .resS buffer & fixed lz4hc ----------------
res_s_buf, res_s_cls, res_s_end, res_s_flags = {}, {}, {}, {}
for k, f in list(bf.files.items()):
    if k.endswith('.resS'):
        b = f.bytes
        res_s_buf[k] = bytearray(b)
        res_s_cls[k] = type(f); res_s_end[k] = getattr(f, 'endian', '>'); res_s_flags[k] = getattr(f, 'flags', 0)

def flush_res_s_buffers():
    for k, buf in res_s_buf.items():
        raw = bytes(buf)
        nr = res_s_cls[k](raw, endian=res_s_end[k]); nr.flags = res_s_flags[k]
        bf.files[k] = nr

def append_res_s(key, data_bytes):
    buf = res_s_buf[key]
    off = (len(buf) + 15) & ~15
    if off > len(buf): buf.extend(b'\x00' * (off - len(buf)))
    buf.extend(data_bytes)
    return off, len(data_bytes)

def write_texture_data_to_stream(d, new_raw, res_key, orig_off=None, orig_slot_size=None, orig_path_str=None):
    if orig_off is not None and orig_slot_size is not None and len(new_raw) <= orig_slot_size and orig_off + orig_slot_size <= len(res_s_buf[res_key]):
        buf = res_s_buf[res_key]
        buf[orig_off : orig_off + len(new_raw)] = new_raw
        used_off = int(orig_off)
    else:
        used_off, _ = append_res_s(res_key, new_raw)
    sd = d.m_StreamData
    sd.path = orig_path_str if orig_path_str else res_key
    sd.offset = int(used_off); sd.size = int(len(new_raw))
    d.image_data = b''

def fixed_chunk_based_compress(data, block_info_flag, version):
    from UnityPy.helpers.CompressionHelper import BlockInfo
    switch = block_info_flag & 0x3F
    if switch == 0:
        return data, [BlockInfo(len(data), len(data), block_info_flag, None if version < 9 else 0)]
    compress_func = COMPRESSION_MAP[switch]; chunk_size = COMPRESSION_CHUNK_SIZE_MAP[switch]
    block_info = []; compressed_data = bytearray()
    for uncompressed_offset in range(0, len(data), chunk_size):
        chunk_flag = block_info_flag
        uncompressed_chunk = data[uncompressed_offset : uncompressed_offset + chunk_size]
        compressed_chunk = compress_func(uncompressed_chunk)
        if len(compressed_chunk) >= len(uncompressed_chunk):
            compressed_chunk = uncompressed_chunk; chunk_flag = block_info_flag ^ switch
        block_info.append(BlockInfo(len(uncompressed_chunk), len(compressed_chunk), chunk_flag,
                                    len(compressed_data) if version >= 9 else None))
        compressed_data.extend(compressed_chunk)
        if version >= 9:
            align = (16 - len(compressed_data) % 16) % 16
            compressed_data.extend(b'\x00' * align)
    return bytes(compressed_data), block_info
CompressionHelper.chunk_based_compress = fixed_chunk_based_compress

sf_of = {o.assets_file.name: o.assets_file for o in env.objects}
tex_by_name, mat_by_name = {}, {}
for o in env.objects:
    if o.type.name == 'Texture2D': tex_by_name.setdefault(o.read().m_Name, []).append(o)
    elif o.type.name == 'Material': mat_by_name.setdefault(o.read().m_Name, []).append(o)
print('Textures:', sum(len(v) for v in tex_by_name.values()), 'Materials:', sum(len(v) for v in mat_by_name.values()), flush=True)

report = {'upgraded_textures': [], 'tuned_materials': [], 'injected_soldiers': [], 'postprocess': []}

def replace_tex(tr, pil_im):
    fn = tr.assets_file.name; d = tr.read()
    orig_fmt = int(d.m_TextureFormat); use_fmt = orig_fmt if orig_fmt in (34, 47) else 34
    orig_sd_path = d.m_StreamData.path if d.m_StreamData else ''
    orig_sd_off = int(d.m_StreamData.offset) if d.m_StreamData else None
    orig_sd_size = int(d.m_StreamData.size) if d.m_StreamData else None
    w0, h0 = int(d.m_Width), int(d.m_Height)
    pil_im = pil_im.convert('RGB') if use_fmt == 34 else pil_im.convert('RGBA')
    if pil_im.size != (w0, h0): pil_im = pil_im.resize((w0, h0), Image.Resampling.LANCZOS)
    mip = int(d.m_MipCount or 1); mip = mip if mip > 1 else 1
    d.set_image(pil_im, use_fmt, mip)
    new_raw = bytes(d.image_data)
    rkey = ntpath.basename(orig_sd_path) if orig_sd_path else (fn + '.resS')
    if rkey not in res_s_buf: rkey = fn + '.resS'
    write_texture_data_to_stream(d, new_raw, rkey, orig_sd_off, orig_sd_size, orig_sd_path or rkey)
    d.save()

def set_tex_size(tr, size):
    d = tr.read()
    d.m_Width, d.m_Height = int(size[0]), int(size[1])
    orig_fmt = int(d.m_TextureFormat); use_fmt = orig_fmt if orig_fmt in (34, 47) else 34
    orig_sd_path = d.m_StreamData.path if d.m_StreamData else ''
    orig_off = int(d.m_StreamData.offset) if d.m_StreamData else None
    orig_size = int(d.m_StreamData.size) if d.m_StreamData else None
    return (tr, d, use_fmt, orig_off, orig_size, orig_sd_path)

def commit_resized_tex(info, pil_im, mip_count=1):
    tr, d, use_fmt, orig_off, orig_size, orig_path = info
    w0, h0 = int(d.m_Width), int(d.m_Height)
    pil_im = pil_im.convert('RGB') if use_fmt == 34 else pil_im.convert('RGBA')
    if pil_im.size != (w0, h0): pil_im = pil_im.resize((w0, h0), Image.Resampling.LANCZOS)
    d.set_image(pil_im, use_fmt, int(mip_count))
    new_raw = bytes(d.image_data)
    fn = tr.assets_file.name
    rkey = ntpath.basename(orig_path) if orig_path else (fn + '.resS')
    if rkey not in res_s_buf: rkey = fn + '.resS'
    write_texture_data_to_stream(d, new_raw, rkey, orig_off, orig_size, orig_path or rkey)
    d.save()

def do_tex(name, fn, target_size=None, label=''):
    trs = tex_by_name.get(name, [])
    if not trs: return
    for tr in trs:
        info = set_tex_size(tr, target_size) if target_size else tr
        im = fn(tr.read().image)
        if target_size: commit_resized_tex(info, im)
        else: replace_tex(tr, im)
        report['upgraded_textures'].append({'name': name, 'size': list(target_size) if target_size else None, 'kind': label})

print('--- 1. 4K HDRI skies ---', flush=True)
sky4 = HQ.HQ + '/sky_4k.hdr'
for sn, exp in [('morning_partly_cloudy', 0.34), ('sunrise_partly_cloudy', 0.42), ('afternoon_overcast', 0.50)]:
    im, _ = hdr_to_sky_pil(sky4, 4096, 2048, exp)
    do_tex(sn, lambda x, im=im: im.convert('RGB'), (4096, 2048), '4K HDRI ACES')

print('--- 2. 4K uniforms / tanks / buildings / guns ---', flush=True)
for un, aid, sz in [
    ('PolySolider_GermanHD_Edited', 'Fabric013', 4096),
    ('PolySolider_GermanHD_Edited 1', 'Fabric013', 4096),
    ('PolySolider_BritishHD_Edited', 'Fabric030', 4096),
    ('PolySolider_BritishHD_Edited 1', 'Fabric030', 4096),
    ('PolySolider_Corpse_British', 'Fabric030', 2048),
]:
    do_tex(un, lambda x, a=aid, s=sz: HQ.upgrade_uniform(x, a, s, 'corpse' in un.lower()), (sz, sz), '4K fabric PBR uniform')
for tn, aid, sz in [
    ('Sherman_Albedo', 'MetalPlates001', 4096),
    ('Sherman_Albedo 1', 'MetalPlates001', 4096),
    ('Sherman_Details', 'Rust006', 2048),
    ('Sherman_Details 1', 'Rust006', 2048),
    ('Jadg_Skin_Default_bright', 'MetalPlates001', 4096),
    ('pantherg_track_diff', 'Metal025', 2048),
    ('HigginsBoat', 'Metal016', 2048),
]:
    do_tex(tn, lambda x, a=aid, s=sz: HQ.upgrade_tank(x, a, s), (sz, sz), '4K armor PBR')
for bn, aid, sz in [
    ('Village1_Texture', 'Concrete034', 4096),
    ('Village1_Texture2', 'Bricks087', 4096),
    ('Village_Desert_Albedo', 'Concrete012', 2048),
]:
    do_tex(bn, lambda x, a=aid, s=sz: HQ.upgrade_building_atlas(x, a, s), (sz, sz), '4K building atlas PBR')
# 建筑法线：用 4K NormalGL 缩 2048（保持法线语义，绝不去色）
for nn, aid in [('GNSJ_Norm_Village1_Texture', 'Concrete034'), ('GNSJ_Norm_Village1_Texture2', 'Bricks087'), ('Village_Desert_Normal', 'Concrete012')]:
    do_tex(nn, lambda x, a=aid: HQ.load_hq(a, 'NormalGL', (2048, 2048)) or x, (2048, 2048), '4K NormalGL building')

# 地形/环境无缝贴图 -> 2048（4K 降采样保留细节密度 + 4K 法线）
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
    do_tex(nm, lambda x, a=aid: HQ.load_hq(a, 'Color', (2048, 2048)) or x, (2048, 2048), '4K PBR environment')
    # 对应法线（同名 _normal 或 GNSJ_Norm_*）
    nname = nm + '_normal'
    if nname in tex_by_name:
        do_tex(nname, lambda x, a=naid: HQ.load_hq(a, 'NormalGL', (2048, 2048)) or x, (2048, 2048), '4K NormalGL')
    gname = 'GNSJ_Norm_' + nm
    if gname in tex_by_name:
        do_tex(gname, lambda x, a=naid: HQ.load_hq(a, 'NormalGL', (2048, 2048)) or x, (2048, 2048), '4K NormalGL')
for nm, aid in [('GNSJ_Bark007_N', 'Bark007'), ('GNSJ_Concrete012_N', 'Concrete012'), ('GNSJ_Fabric013_N', 'Fabric013'),
                ('GNSJ_Planks015_N', 'Planks015'), ('GNSJ_RustSteel_N', 'Rust006'), ('GNSJ_WoodSiding012_N', 'Wood028'),
                ('GNSJ_Higgins_N', 'Metal016'), ('GNSJ_Norm_Fence1', 'Wood028'), ('GNSJ_Norm_Fence2', 'Planks015'),
                ('TexturesCom_Ground_MudWet_1K_normal', 'Ground007'), ('TexturesCom_Ground_Soil3_3x3_1K_normal', 'Ground037')]:
    do_tex(nm, lambda x, a=aid: HQ.load_hq(a, 'NormalGL', (1024, 1024)) or x, (1024, 1024), '4K NormalGL detail')

# CC0 注入枪模贴图 -> 2048（保留原 UV 分区 + 4K 金属/木纹细节）
for nm in list(tex_by_name.keys()):
    if not nm.startswith('GNSJ_'): continue
    if nm.endswith('_Albedo'):
        aid = 'Metal025' if 'steel' in nm.lower() or 'silver' in nm.lower() else ('Metal016' if 'brass' in nm.lower() else 'Metal025')
        wood = 'Wood066'
        do_tex(nm, lambda x, a=aid, w=wood: HQ.upgrade_gun_albedo(x, a, w, 2048), (2048, 2048), '4K PBR gun albedo')
    elif nm.endswith('_Norm'):
        do_tex(nm, lambda x: HQ.load_hq('Metal016', 'NormalGL', (1024, 1024)) or x, (1024, 1024), '4K gun normal')
do_tex('Gun_Normal_Universal', lambda x: HQ.load_hq('Metal025', 'NormalGL', (1024, 1024)) or x, (1024, 1024), '4K universal gun normal')

# 原版武器彩色贴图（仍被部分手部/脚架引用）-> 1024x512 叠 4K 金属木纹细节
gun_names = ['Kar98k','LeeEnfield','LeeEnfieldMkIV','M1 Garand','M1915','M2 Browning','M3GreaseGun','MG34','MG42',
             'MosinNagant','MP40','PPSh41','Sten','STG 44','ThompsonM1A1','BAR1918A2','Bazooka','Panzerfaust','WaltherP38','Welrod','VG1_5']
for gn in gun_names:
    if gn in tex_by_name:
        do_tex(gn, lambda x: HQ.upgrade_gun_albedo(x, 'Metal025', 'Wood066', 1024).resize((512,256), Image.Resampling.LANCZOS), None, '4K detail legacy weapon')

# 战术 UI（彩色深色风格，不做黑白）
ui_names = ['Match_Host_Thumb','Match_Join_Thumb','Match_Online_Thumb','Splash Screen Unity Logo','texture_menu','object_menu',
            'Weather_Panel','MinimapView','round_thic_bar','round Rect','noHud','Background','uienemy']
ui_names += [n for n in tex_by_name.keys() if n.startswith('button-') or n.startswith('button_')]
for un in ui_names:
    if un in tex_by_name:
        do_tex(un, HQ.tactical_ui, None, 'tactical HUD')

# ---------------- 材质 PBR 参数调校 + 后处理 ----------------
print('--- 3. Tuning material PBR floats & postprocessing ---', flush=True)
for mn, mrs in mat_by_name.items():
    low = mn.lower()
    metal = 0.0; gloss = 0.72
    if any(k in low for k in ('gun','weapon','metal','steel','tank','sherman','jadg','track','bazooka','panzerfaust','grenade','brass','silver')):
        metal, gloss = 0.72, 0.38
    elif any(k in low for k in ('wood','plank','fence','crate','bark')):
        metal, gloss = 0.0, 0.58
    elif any(k in low for k in ('uniform','soldier','fabric','cloth','backpack','helmet')):
        metal, gloss = 0.0, 0.86
    elif any(k in low for k in ('concrete','brick','stone','rock','roof','tile','ground','grass','sand','snow','terrain','village','bunker')):
        metal, gloss = 0.0, 0.82
    else:
        continue
    for mr in mrs:
        tt = mr.read_typetree()
        sp = tt.get('m_SavedProperties')
        if not sp: continue
        for fk, fv in [('_Metallic', metal), ('_Glossiness', gloss), ('_Smoothness', gloss), ('_BumpScale', 1.0)]:
            for idx, pair in enumerate(sp.get('m_Floats', [])):
                k = pair[0] if isinstance(pair, tuple) else pair.get('first')
                if k == fk:
                    sp['m_Floats'][idx] = (k, float(fv)) if isinstance(pair, tuple) else {'first': k, 'second': float(fv)}
                    break
        mr.save_typetree(tt)
        report['tuned_materials'].append({'name': mn, 'metallic': metal, 'gloss': gloss})

for mr in mat_by_name.get('CustomPostProcessing', []):
    tt = mr.read_typetree(); sp = tt['m_SavedProperties']
    for fk, fv in [('_GrainIntensity', 0.38), ('_GrainGamma', 0.72), ('_GlobalCamGrayscale', 0.0), ('_GlobalCamExposure', 0.0)]:
        for idx, pair in enumerate(sp['m_Floats']):
            k = pair[0] if isinstance(pair, tuple) else pair.get('first')
            if k == fk:
                sp['m_Floats'][idx] = (k, float(fv)) if isinstance(pair, tuple) else {'first': k, 'second': float(fv)}
                break
    mr.save_typetree(tt)
    report['postprocess'].append('grain 0.25->0.38, gamma 0.80->0.72, color (grayscale=0)')
for mr in mat_by_name.get('Sky_Custom', []):
    tt = mr.read_typetree(); sp = tt['m_SavedProperties']
    for idx, pair in enumerate(sp['m_Floats']):
        k = pair[0] if isinstance(pair, tuple) else pair.get('first')
        if k == '_SkyFogAmount':
            sp['m_Floats'][idx] = (k, 0.024) if isinstance(pair, tuple) else {'first': k, 'second': 0.024}
    mr.save_typetree(tt)

# =====================================================================
# 4. 仿真士兵高模按身体部位挂到原版 Mixamo 骨骼（零蒙皮风险）
# =====================================================================
print('--- 4. Injecting realistic CC0 WW2 soldier meshes onto Mixamo bones ---', flush=True)

def qmul(a, b):
    ax,ay,az,aw = a; bx,by,bz,bw = b
    return (aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz)

def qrot(q, v):
    x,y,z,w = q
    t = [2*(y*v[2]-z*v[1]), 2*(z*v[0]-x*v[2]), 2*(x*v[1]-y*v[0])]
    return [v[0]+w*t[0]+(y*t[2]-z*t[1]), v[1]+w*t[1]+(z*t[0]-x*t[2]), v[2]+w*t[2]+(x*t[1]-y*t[0])]

def qinv(q):
    n = sum(c*c for c in q) ** 0.5
    return (-q[0]/n, -q[1]/n, -q[2]/n, q[3]/n)

def mat_from_qt(q, t):
    R = np.stack([qrot(q, [1,0,0]), qrot(q, [0,1,0]), qrot(q, [0,0,1])], axis=1)
    M = np.eye(4); M[:3,:3] = R; M[:3,3] = t
    return M, R

def q_from_mat(R):
    # Shepperd method
    tr = float(R[0,0]+R[1,1]+R[2,2])
    if tr > 0:
        s = math.sqrt(tr+1.0)*2
        w = 0.25*s; x = (R[2,1]-R[1,2])/s; y = (R[0,2]-R[2,0])/s; z = (R[1,0]-R[0,1])/s
    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        s = math.sqrt(1.0+R[0,0]-R[1,1]-R[2,2])*2
        w = (R[2,1]-R[1,2])/s; x = 0.25*s; y = (R[0,1]+R[1,0])/s; z = (R[0,2]+R[2,0])/s
    elif R[1,1] > R[2,2]:
        s = math.sqrt(1.0+R[1,1]-R[0,0]-R[2,2])*2
        w = (R[0,2]-R[2,0])/s; x = (R[0,1]+R[1,0])/s; y = 0.25*s; z = (R[1,2]+R[2,1])/s
    else:
        s = math.sqrt(1.0+R[2,2]-R[0,0]-R[1,1])*2
        w = (R[1,0]-R[0,1])/s; x = (R[0,2]+R[2,0])/s; y = (R[1,2]+R[2,1])/s; z = 0.25*s
    n = math.sqrt(x*x+y*y+z*z+w*w)
    return (x/n, y/n, z/n, w/n)

class SfAlloc:
    def __init__(self, sf, res_s_buf, write_fn):
        self.sf = sf; self.fn = sf.name; self.res_s_buf = res_s_buf; self.write_fn = write_fn
        self._next = max(sf.objects.keys()) + 1
        self.tex34_t = None
        for pid, o in sf.objects.items():
            if o.type.name == 'Texture2D':
                try:
                    d = o.read()
                    if int(d.m_TextureFormat) == 34 and d.m_Width >= 64:
                        self.tex34_t = o; break
                except: pass
        # level1 has no Texture2D; textures are only allocated in sharedassets1.assets
    def clone(self, tmpl):
        nr = copy.copy(tmpl); nr.path_id = self._next; self._next += 1
        nr.data = None; nr.set_raw_data(tmpl.get_raw_data())
        self.sf.objects[nr.path_id] = nr; self.sf.mark_changed()
        return nr
    def add_texture(self, pil_img, fmt=34, mipmap_count=None, name='GNSJ_Tex', aniso=8):
        tmpl = self.tex34_t
        nr = self.clone(tmpl); d = nr.read()
        im = pil_img.convert('RGB') if fmt == 34 else pil_img.convert('RGBA')
        if mipmap_count is None: mipmap_count = int(math.floor(math.log2(max(im.size)))) + 1
        d.set_image(im, fmt, int(mipmap_count))
        new_raw = bytes(d.image_data); d.m_Name = name
        ts = d.m_TextureSettings; ts.m_FilterMode = 1; ts.m_Aniso = int(aniso); ts.m_MipBias = 0.0
        ts.m_WrapU = 0; ts.m_WrapV = 0; ts.m_WrapW = 0
        orig_tmpl_path = tmpl.read().m_StreamData.path
        rkey = ntpath.basename(orig_tmpl_path) if orig_tmpl_path else (self.fn + '.resS')
        assert rkey in self.res_s_buf, f'resS {rkey} missing'
        self.write_fn(d, new_raw, rkey, None, None, orig_tmpl_path or rkey)
        d.save()
        return nr
    def add_material(self, tmpl_mat, name, tex_pp=None, float_vals=None, color_vals=None):
        nr = self.clone(tmpl_mat); tt = nr.read_typetree(); tt['m_Name'] = name
        sp = tt['m_SavedProperties']
        if tex_pp:
            for prop, val in tex_pp.items():
                tex_r, sc = val[0], (val[1] if len(val) > 1 else (1.0, 1.0))
                pptr = {'m_FileID': 0, 'm_PathID': tex_r.path_id}
                found = False
                for pair in sp['m_TexEnvs']:
                    k = pair[0] if isinstance(pair, tuple) else pair.get('first')
                    v = pair[1] if isinstance(pair, tuple) else pair.get('second')
                    if k == prop:
                        v['m_Texture'] = pptr; v['m_Scale'] = {'x': float(sc[0]), 'y': float(sc[1])}; v['m_Offset'] = {'x': 0.0, 'y': 0.0}
                        found = True; break
                if not found:
                    ent = [prop, {'m_Texture': pptr, 'm_Scale': {'x': float(sc[0]), 'y': float(sc[1])}, 'm_Offset': {'x': 0.0, 'y': 0.0}}]
                    sp['m_TexEnvs'].append(tuple(ent) if (sp['m_TexEnvs'] and isinstance(sp['m_TexEnvs'][0], tuple)) else ent)
        if float_vals:
            for fk, fv in float_vals.items():
                for idx, pair in enumerate(sp.get('m_Floats', [])):
                    k = pair[0] if isinstance(pair, tuple) else pair.get('first')
                    if k == fk:
                        sp['m_Floats'][idx] = (k, float(fv)) if isinstance(pair, tuple) else {'first': k, 'second': float(fv)}
                        break
        if color_vals:
            for ck, cv in color_vals.items():
                cd = {'r': float(cv[0]), 'g': float(cv[1]), 'b': float(cv[2]), 'a': float(cv[3]) if len(cv) > 3 else 1.0}
                for pair in sp['m_Colors']:
                    k = pair[0] if isinstance(pair, tuple) else pair.get('first')
                    if k == ck:
                        v = pair[1] if isinstance(pair, tuple) else pair['second']
                        v.update(cd); break
        nr.save_typetree(tt)
        return nr

def struct_pack_u16(vals):
    arr = np.asarray(vals, dtype='<u2'); return arr.tobytes()

def build_unity_mesh(alloc, m_tmpl, mm_sub_tmpl, mesh_name, parts):
    submeshes, idx_all, voff = [], [], 0
    V_parts, N_parts, UV_parts, T_parts = [], [], [], []
    for p in parts:
        V = np.asarray(p.verts, dtype=np.float64); F = np.asarray(p.faces, dtype=np.int64)
        N = np.asarray(p.normals, dtype=np.float64) if p.normals is not None else np.zeros_like(V)
        nl = np.linalg.norm(N, axis=1, keepdims=True); nl[nl < 1e-12] = 1.0; N /= nl
        UV = np.asarray(p.uvs, dtype=np.float64) if p.uvs is not None else np.zeros((len(V), 2))
        TW = np.tile(np.array([1.0, 0.0, 0.0, 1.0]), (len(V), 1))
        assert len(V) + voff < 65535
        fg = F + voff; flat = fg.reshape(-1).tolist()
        clean = []
        for i in range(0, len(flat), 3):
            a, b, c = flat[i], flat[i+1], flat[i+2]
            if a != b and b != c and a != c: clean.extend((a, b, c))
        fb = len(idx_all) * 2; idx_all.extend(clean)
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
    nr = alloc.clone(m_tmpl); mm = m_tmpl.read_typetree()
    chans = [dict(c) for c in mm['m_VertexData']['m_Channels']]
    dims = {0: 3, 1: 3, 2: 4, 4: 2}; offs = {0: 0, 1: 12, 2: 24, 4: 40}
    for i, c in enumerate(chans):
        c['stream'] = 0; c['format'] = 0; c['dimension'] = dims.get(i, 0); c['offset'] = offs.get(i, 0) if c['dimension'] > 0 else 0
    mm['m_VertexData'] = {'m_VertexCount': int(len(VA)), 'm_Channels': chans, 'm_DataSize': arr48.tobytes()}
    mm['m_IndexFormat'] = 0
    ib = struct_pack_u16(idx_all)
    if len(ib) % 4: ib += b'\x00' * (4 - len(ib) % 4)
    mm['m_IndexBuffer'] = list(ib); mm['m_SubMeshes'] = submeshes
    mn, mx = VA.min(0), VA.max(0); c_all, e_all = (mn+mx)*0.5, (mx-mn)*0.5
    mm['m_LocalAABB'] = {'m_Center': {'x': float(c_all[0]), 'y': float(c_all[1]), 'z': float(c_all[2])},
                         'm_Extent': {'x': max(float(e_all[0]), 1e-5), 'y': max(float(e_all[1]), 1e-5), 'z': max(float(e_all[2]), 1e-5)}}
    mm['m_Name'] = mesh_name; mm['m_MeshCompression'] = 0; mm['m_IsReadable'] = True
    mm['m_KeepVertices'] = True; mm['m_KeepIndices'] = True
    mm['m_StreamData'] = {'offset': 0, 'size': 0, 'path': ''}
    if isinstance(mm.get('m_BakedConvexCollisionMesh'), list): mm['m_BakedConvexCollisionMesh'] = []
    if isinstance(mm.get('m_BakedTriangleCollisionMesh'), list): mm['m_BakedTriangleCollisionMesh'] = []
    nr.save_typetree(mm)
    return nr

# 读取 CC0 高模并切分 6 个身体部位
def extract_parts(glb_path, tag):
    raw = load_model_parts(glb_path)
    assert raw and len(raw) >= 1
    p = raw[0]
    V = np.asarray(p.verts, dtype=np.float64)
    mn, mx = V.min(0), V.max(0)
    scale = 1.80 / (mx[1] - mn[1])
    yoff = 0.0 - mn[1] * scale
    Vw = V * scale + np.array([0.0, yoff, 0.0], dtype=np.float64)
    F = np.asarray(p.faces, dtype=np.int64)
    N = np.asarray(p.normals, dtype=np.float64) if p.normals is not None else np.zeros_like(V)
    UV = np.asarray(p.uvs, dtype=np.float64) if p.uvs is not None else np.zeros((len(V), 2))
    # 部位按三角形三顶点均值分类（保证三角形不撕裂）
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
    for rname in ('Head','Spine2','LeftArm','RightArm','LeftUpLeg','RightUpLeg'):
        sel = [i for i, r in enumerate(region) if r == rname]
        if not sel: continue
        ff = F[sel]
        used = np.unique(ff.reshape(-1))
        remap = {int(old): new for new, old in enumerate(used)}
        nf = np.array([[remap[int(a)], remap[int(b)], remap[int(c)]] for a,b,c in ff], dtype=np.int64)
        out[rname] = Part(rname, Vw[used], nf, uvs=UV[used], normals=N[used])
    # GLB PBR 贴图
    import struct as _st, json as _js
    b = open(glb_path, 'rb').read(); ln = _st.unpack_from('<I', b, 12)[0]
    j = _js.loads(b[20:20+ln]); off = 20 + ln; bufs = []
    while off + 8 <= len(b):
        bl, bt = _st.unpack_from('<I4s', b, off)
        if bt == b'BIN\x00': bufs.append(b[off+8:off+8+bl])
        off += 8 + bl
    imgs = {}
    from io import BytesIO
    for img in j.get('images', []):
        bv = j['bufferViews'][img['bufferView']]
        data = bufs[0][bv.get('byteOffset', 0):bv.get('byteOffset', 0)+bv['byteLength']]
        imgs[img['name']] = Image.open(BytesIO(data)).convert('RGB')
    print(f'  {tag}: {len(V)} verts -> regions ' + ','.join(f'{k}={len(v.verts)}' for k,v in out.items()), flush=True)
    return out, imgs

SOLDIER_DATA = {
    'GER': extract_parts(HERE + '/soldier_src/world-war-ii-soldier.glb', 'GER WW2 soldier'),
    'USA': extract_parts(HERE + '/soldier_src/soldier-in-gas-mask.glb', 'USA gasmask soldier'),
}

# 找每套 Armature 的 22 根骨骼 + 世界矩阵
gos = {o.path_id: o.read() for o in env.objects if o.type.name == 'GameObject'}
trs = {o.assets_file.name: {o.path_id: o.read() for o in env.objects if o.type.name == 'Transform' and o.assets_file.name == o.assets_file.name}}
trans_by_file = {}
for o in env.objects:
    if o.type.name == 'Transform': trans_by_file.setdefault(o.assets_file.name, {})[o.path_id] = (o, o.read())

def bone_world_matrices(sf_name, root_pid):
    """从根 Transform（Hips 的父节点 Armature）向下 DFS 累乘世界矩阵，覆盖全部 22 根骨骼。"""
    tmap = trans_by_file[sf_name]
    def chain(pid):
        ch = []
        while pid and pid in tmap:
            ch.append(pid)
            f = tmap[pid][1].m_Father
            pid = f.path_id if f and f.path_id else None
        return list(reversed(ch))
    path = chain(root_pid)
    # 先算出根路径（含 Hips）的世界矩阵
    M0 = np.eye(4); world = {}
    for pid in path:
        t = tmap[pid][1]
        lp = t.m_LocalPosition; lr = t.m_LocalRotation
        q = (float(lr.x), float(lr.y), float(lr.z), float(lr.w))
        p = [float(lp.x), float(lp.y), float(lp.z)]
        Mloc, _ = mat_from_qt(q, p)
        M0 = M0 @ Mloc
        go = gos.get(t.m_GameObject.path_id) if t.m_GameObject else None
        if go: world[go.m_Name] = M0.copy()
    # 向下遍历子树
    stack = [(root_pid, M0)]
    while stack:
        pid, Mpar = stack.pop()
        t = tmap[pid][1]
        for ch in t.m_Children:
            cpid = ch.path_id if ch and ch.path_id else None
            if cpid not in tmap: continue
            ct = tmap[cpid][1]
            lp = ct.m_LocalPosition; lr = ct.m_LocalRotation
            q = (float(lr.x), float(lr.y), float(lr.z), float(lr.w))
            p = [float(lp.x), float(lp.y), float(lp.z)]
            Mloc, _ = mat_from_qt(q, p)
            Mc = Mpar @ Mloc
            go = gos.get(ct.m_GameObject.path_id) if ct.m_GameObject else None
            if go: world[go.m_Name] = Mc.copy()
            stack.append((cpid, Mc))
    return world

# 找 3 套 Hips，向下遍历收集全部骨骼名及文件
armatures = []
for sf_name, tmap in trans_by_file.items():
    for pid, (o, t) in tmap.items():
        go = gos.get(t.m_GameObject.path_id) if t.m_GameObject else None
        if go and go.m_Name == 'mixamorig:Hips':
            wm = bone_world_matrices(sf_name, pid)
            # 分类 GER/USA：按根 Prefab 名
            root_name = ''
            cur = t
            while cur:
                g = gos.get(cur.m_GameObject.path_id) if cur.m_GameObject else None
                if g and g.m_Name.startswith('PolySoldier_'): root_name = g.m_Name; break
                f = cur.m_Father
                cur = tmap.get(f.path_id, (None, None))[1] if f and f.path_id else None
            variant = 'USA' if 'USA' in root_name else 'GER'
            armatures.append({'file': sf_name, 'hips_pid': pid, 'world': wm, 'variant': variant, 'root': root_name})
print('Armatures:', [(a['file'], a['variant'], a['root'], len(a['world'])) for a in armatures], flush=True)

# 每文件模板与分配器
allocs = {}
templates = {}
for sf_name in set(a['file'] for a in armatures):
    sf = sf_of[sf_name]
    allocs[sf_name] = SfAlloc(sf, res_s_buf, write_texture_data_to_stream)
    tmpl = {}
    for pid, o in sf.objects.items():
        if o.type.name == 'GameObject' and 'GNSJ_TMPL' not in tmpl: tmpl['go'] = o
        if o.type.name == 'Transform' and 'tr' not in tmpl: tmpl['tr'] = o
        if o.type.name == 'MeshFilter' and 'mf' not in tmpl: tmpl['mf'] = o
        if o.type.name == 'MeshRenderer' and 'mr' not in tmpl: tmpl['mr'] = o
        if o.type.name == 'Material' and o.read_typetree().get('m_Name') == 'PolySolider':
            tmpl['mat'] = o
        if o.type.name == 'Mesh' and 'mesh' not in tmpl:
            tt = o.read_typetree()
            if not tt.get('m_BindPose') and len(tt.get('m_SubMeshes', [])) >= 1:
                tmpl['mesh'] = o; tmpl['sub'] = tt['m_SubMeshes'][0]
    assert all(k in tmpl for k in ('go','tr','mf','mr')), f'Missing templates in {sf_name}: {list(tmpl.keys())}'
    templates[sf_name] = tmpl
    print('  templates ready in', sf_name, flush=True)

# 变体材质池（每文件每变体一套）
soldier_mats = {}
al_s1 = allocs['sharedassets1.assets']
tm_s1 = templates['sharedassets1.assets']
for var, (regions, imgs) in SOLDIER_DATA.items():
    t_alb = al_s1.add_texture(imgs['diffuse'].resize((2048, 2048), Image.Resampling.LANCZOS), 34, None, f'GNSJ_Soldier_{var}_Diffuse')
    t_nrm = al_s1.add_texture(imgs['normal'].resize((2048, 2048), Image.Resampling.LANCZOS), 34, None, f'GNSJ_Soldier_{var}_Normal')
    mat = al_s1.add_material(tm_s1['mat'], f'GNSJ_Soldier_{var}_PBRMat',
                             tex_pp={'_MainTex': (t_alb, (1,1)), '_MainTexBump': (t_nrm, (1,1))},
                             float_vals={'_Glossiness': 0.68, '_Smoothness': 0.68, '_Metallic': 0.04, '_BumpScale': 1.0},
                             color_vals={'_Color': (1,1,1,1)})
    soldier_mats[var] = mat

# 部位 Mesh 统一建在 sharedassets1.assets，按 (变体, 部位) 复用，level1 跨文件引用
mesh_pool = {}
al_m = allocs['sharedassets1.assets']; tm_m = templates['sharedassets1.assets']
for var, (regions, _) in SOLDIER_DATA.items():
    for rname, part in regions.items():
        mesh_pool[(var, rname)] = build_unity_mesh(al_m, tm_m['mesh'], tm_m['sub'],
                                                   f'GNSJ_RealSoldier_{var}_{rname}_Mesh', [part])
print('Built', len(mesh_pool), 'reusable soldier part meshes in sharedassets1.assets', flush=True)

# 给每套 Armature 的 6 根骨骼挂高模部位
tmap_file = trans_by_file
injected = 0
for arm in armatures:
    sf_name = arm['file']; al = allocs[sf_name]; tm = templates[sf_name]
    regions, _ = SOLDIER_DATA[arm['variant']]
    mat_file_id = 0 if sf_name == 'sharedassets1.assets' else 3  # level1 externals[2]=sharedassets1.assets
    world = arm['world']
    for rname in ('Head','Spine2','LeftArm','RightArm','LeftUpLeg','RightUpLeg'):
        part = regions.get(rname)
        if part is None: continue
        bname = 'mixamorig:' + rname
        if bname not in world:
            print('  WARN missing bone', bname, 'in', sf_name, flush=True); continue
        B = world[bname]
        B_inv = np.linalg.inv(B)
        R_inv = B_inv[:3, :3]; t_inv = B_inv[:3, 3]
        q_local = q_from_mat(R_inv)
        bone_pid = [pid for pid, (o, t) in tmap_file[sf_name].items()
                    if t.m_GameObject and gos.get(t.m_GameObject.path_id) and gos[t.m_GameObject.path_id].m_Name == bname][0]
        new_go = al.clone(tm['go']); new_tr = al.clone(tm['tr'])
        new_mf = al.clone(tm['mf']); new_mr = al.clone(tm['mr'])
        got = new_go.read_typetree()
        got['m_Name'] = f'GNSJ_RealSoldier_{arm["variant"]}_{rname}'
        got['m_Layer'] = 13; got['m_IsActive'] = True
        got['m_Component'] = [{'component': {'m_FileID': 0, 'm_PathID': r.path_id}} for r in (new_tr, new_mf, new_mr)]
        new_go.save_typetree(got)
        trt = new_tr.read_typetree()
        trt['m_GameObject'] = {'m_FileID': 0, 'm_PathID': new_go.path_id}
        trt['m_LocalPosition'] = {'x': float(t_inv[0]), 'y': float(t_inv[1]), 'z': float(t_inv[2])}
        trt['m_LocalRotation'] = {'x': float(q_local[0]), 'y': float(q_local[1]), 'z': float(q_local[2]), 'w': float(q_local[3])}
        trt['m_LocalScale'] = {'x': 1.0, 'y': 1.0, 'z': 1.0}
        trt['m_Children'] = []; trt['m_Father'] = {'m_FileID': 0, 'm_PathID': bone_pid}
        new_tr.save_typetree(trt)
        mesh = mesh_pool[(arm['variant'], rname)]
        mft = new_mf.read_typetree()
        mft['m_GameObject'] = {'m_FileID': 0, 'm_PathID': new_go.path_id}
        mft['m_Mesh'] = {'m_FileID': int(mat_file_id), 'm_PathID': mesh.path_id}
        new_mf.save_typetree(mft)
        mrt = new_mr.read_typetree()
        mrt['m_GameObject'] = {'m_FileID': 0, 'm_PathID': new_go.path_id}
        mrt['m_Materials'] = [{'m_FileID': int(mat_file_id), 'm_PathID': soldier_mats[arm['variant']].path_id}]
        mrt['m_Enabled'] = True
        new_mr.save_typetree(mrt)
        bt = tmap_file[sf_name][bone_pid][0].read_typetree()
        bt['m_Children'].append({'m_FileID': 0, 'm_PathID': new_tr.path_id})
        tmap_file[sf_name][bone_pid][0].save_typetree(bt)
        injected += 1

# 禁用原版 12 个人形方块小人渲染器（保留全部组件与骨骼）
disabled_smr = 0
for o in env.objects:
    if o.type.name == 'SkinnedMeshRenderer':
        d = o.read()
        bones = []
        for b in d.m_Bones:
            if b and b.read() and b.read().m_GameObject:
                g = gos.get(b.read().m_GameObject.path_id)
                if g: bones.append(g.m_Name)
        if any(x.startswith('mixamorig:') for x in bones):
            tt = o.read_typetree(); tt['m_Enabled'] = False; o.save_typetree(tt)
            disabled_smr += 1
report['injected_soldiers'] = {'parts_injected': injected, 'old_smr_disabled': disabled_smr, 'armatures': len(armatures)}
print(f'Injected {injected} realistic soldier parts; disabled {disabled_smr} old blocky renderers', flush=True)

# ---------------- 保存 ----------------
print('--- 5. Saving 4K PBR bundle with lz4hc ...', flush=True)
flush_res_s_buffers()
saved = bf.save(packer='lz4hc')
open(OUT_BUNDLE, 'wb').write(saved)
report['bundle_size'] = len(saved)
report['elapsed_sec'] = round(time.time() - t_start, 1)
open(OUT_REPORT, 'w', encoding='utf-8').write(json.dumps(report, ensure_ascii=False, indent=1))
print(f'SAVED {OUT_BUNDLE}: {len(saved)/1048576:.2f} MB, upgraded {len(report["upgraded_textures"])} tex, tuned {len(report["tuned_materials"])} mats, took {report["elapsed_sec"]}s', flush=True)
