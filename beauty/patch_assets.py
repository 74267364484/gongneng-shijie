#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清道夫美化版 (v1.0.6-beauty) Unity data.unity3d 美术资源替换与精修管线
- 仅从干净原版 data.unity3d 读取（幂等）
- 新增对象均写在 sharedassets1.assets（武器模型相关）或对应材质所在的 SerializedFile（材质贴图绑定），全部 m_FileID=0 内部引用
- 所有原 GameObject/Transform/碰撞体/脚本组件完整保留：新增视觉子物体挂 GNSJ_BeautyVisual，原非手部渲染器仅 m_Enabled=false
"""
import os, sys, json, math, copy, time
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler

from model_io import Part
from gun_fit import make_tinted_tex, finalize_part_geometry
from fit_plan import FAMILY_PLAN, build_candidate_cache, fit_parts_to_root_gun, fit_grenade_y
from hdr_io import hdr_to_sky_pil

ROOT = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000'
DATA = ROOT + '/base076/src/assets/bin/Data/data.unity3d'
TEX_PBR = HERE + '/tex_pbr'
TEX_OUT_DIR = ROOT + '/gnsj/beauty_dist'
os.makedirs(TEX_OUT_DIR, exist_ok=True)
OUT_BUNDLE = ROOT + '/gnsj/beauty_dist/data.unity3d'
os.makedirs(os.path.dirname(OUT_BUNDLE), exist_ok=True)

t_start = time.time()
print('Loading clean data.unity3d ...', flush=True)
env = UnityPy.load(DATA)
bf = env.file

# .resS 像素流缓冲（原位覆盖旧槽位，新贴图对齐追加，最后统一写回 bf.files）
import ntpath
from UnityPy.streams.EndianBinaryReader import EndianBinaryReader
from UnityPy.helpers import CompressionHelper

res_s_buf = {}
res_s_reader_cls = {}
res_s_endian = {}
res_s_flags = {}
for k, f in list(bf.files.items()):
    if k.endswith('.resS'):
        b = f.bytes
        res_s_buf[k] = bytearray(b)
        res_s_reader_cls[k] = type(f)
        res_s_endian[k] = getattr(f, 'endian', '>')
        res_s_flags[k] = getattr(f, 'flags', 0)

def flush_res_s_buffers():
    for k, buf in res_s_buf.items():
        raw = bytes(buf)
        nr = res_s_reader_cls[k](raw, endian=res_s_endian[k])
        nr.flags = res_s_flags[k]
        bf.files[k] = nr

def append_res_s(key, data_bytes):
    assert key in res_s_buf, f'resS inner key {key} not found in bundle'
    buf = res_s_buf[key]
    off = (len(buf) + 15) & ~15
    if off > len(buf):
        buf.extend(b'\x00' * (off - len(buf)))
    buf.extend(data_bytes)
    return off, len(data_bytes)

def write_texture_data_to_stream(d, new_raw, res_key, orig_off=None, orig_slot_size=None, orig_path_str=None):
    """把编码后的像素字节写入 .resS，清空内联 image_data 并设置 m_StreamData。"""
    if orig_off is not None and orig_slot_size is not None and len(new_raw) <= orig_slot_size and orig_off + orig_slot_size <= len(res_s_buf[res_key]):
        # 原位覆盖旧槽位（槽内剩余字节闲置即可，size 精确更新为新字节长度）
        buf = res_s_buf[res_key]
        buf[orig_off : orig_off + len(new_raw)] = new_raw
        used_off = int(orig_off)
    else:
        used_off, _ = append_res_s(res_key, new_raw)
    sd = d.m_StreamData
    sd.path = orig_path_str if orig_path_str else res_key
    sd.offset = int(used_off)
    sd.size = int(len(new_raw))
    d.image_data = b''

# 修复 UnityPy chunk_based_compress 的累计长度比较 bug：正确逐块判断是否回退为未压缩

from UnityPy.helpers.CompressionHelper import COMPRESSION_CHUNK_SIZE_MAP, COMPRESSION_MAP

def fixed_chunk_based_compress(data, block_info_flag, version):
    from UnityPy.helpers.CompressionHelper import BlockInfo
    switch = block_info_flag & 0x3F
    if switch == 0:
        return data, [BlockInfo(len(data), len(data), block_info_flag, None if version < 9 else 0)]
    compress_func = COMPRESSION_MAP[switch]
    chunk_size = COMPRESSION_CHUNK_SIZE_MAP[switch]
    block_info = []
    compressed_data = bytearray()
    for uncompressed_offset in range(0, len(data), chunk_size):
        chunk_flag = block_info_flag
        uncompressed_chunk = data[uncompressed_offset : uncompressed_offset + chunk_size]
        compressed_chunk = compress_func(uncompressed_chunk)
        if len(compressed_chunk) >= len(uncompressed_chunk):
            compressed_chunk = uncompressed_chunk
            chunk_flag = block_info_flag ^ switch
        block_info.append(BlockInfo(len(uncompressed_chunk), len(compressed_chunk), chunk_flag,
                                    len(compressed_data) if version >= 9 else None))
        compressed_data.extend(compressed_chunk)
        if version >= 9:
            alignment = 16
            align = (alignment - len(compressed_data) % alignment) % alignment
            compressed_data.extend(b'\x00' * align)
    return bytes(compressed_data), block_info

CompressionHelper.chunk_based_compress = fixed_chunk_based_compress
# save_fs 内部以模块内引用调用 chunk_based_compress 还是 CompressionHelper 属性？save_fs 用 CompressionHelper.chunk_based_compress（已验证源码）

# ---------------- File & object index ----------------
sf_of = {}
for o in env.objects:
    fn = o.assets_file.name
    if fn not in sf_of:
        sf_of[fn] = o.assets_file

objs_by_file = {}
tex_readers = {}
mat_readers = {}
for o in env.objects:
    fn = o.assets_file.name
    objs_by_file.setdefault(fn, {})[o.path_id] = o
    if o.type.name == 'Texture2D':
        tex_readers[(fn, o.path_id)] = o
    elif o.type.name == 'Material':
        mat_readers[(fn, o.path_id)] = o

def find_tex(name=None, prefix=None, file=None):
    hits = []
    for (fn, pid), o in tex_readers.items():
        if file and fn != file: continue
        nm = o.read().m_Name
        if name is not None and nm == name: hits.append(o)
        elif prefix is not None and nm.startswith(prefix): hits.append(o)
    assert len(hits) == 1, f'find_tex name={name} prefix={prefix} file={file} matched {len(hits)}: {[h.read().m_Name for h in hits]}'
    return hits[0]

def find_mat(name, file=None):
    hits = []
    for (fn, pid), o in mat_readers.items():
        if file and fn != file: continue
        if o.read_typetree().get('m_Name') == name:
            hits.append(o)
    assert len(hits) >= 1, f'find_mat {name} in {file} not found'
    if len(hits) > 1 and file:
        raise RuntimeError(f'find_mat {name} ambiguous in {file}')
    return hits[0]

def get_tree(obj_reader):
    return obj_reader.read_typetree()

def save_tree(obj_reader, tree):
    obj_reader.save_typetree(tree)

# ---------------- SerializedFile object allocator ----------------
class SfAlloc:
    def __init__(self, sf):
        self.sf = sf
        self.fn = sf.name
        self._next = max(sf.objects.keys()) + 1
        # texture templates
        self.tex34_t = None; self.tex47_t = None
        for pid, o in sf.objects.items():
            if o.type.name == 'Texture2D':
                try:
                    d = o.read()
                    if int(d.m_TextureFormat) == 34 and d.m_Width >= 64 and self.tex34_t is None:
                        self.tex34_t = o
                    if int(d.m_TextureFormat) == 47 and d.m_Width >= 64 and self.tex47_t is None:
                        self.tex47_t = o
                except Exception:
                    pass
        assert self.tex34_t is not None, f'No fmt34 texture template in {self.fn}'

    def clone(self, tmpl_obj):
        nr = copy.copy(tmpl_obj)
        nr.path_id = self._next
        self._next += 1
        nr.data = None
        nr.set_raw_data(tmpl_obj.get_raw_data())
        self.sf.objects[nr.path_id] = nr
        self.sf.mark_changed()
        return nr

    def add_texture(self, pil_img, fmt=34, mipmap_count=None, name='GNSJ_Tex', aniso=4):
        tmpl = self.tex34_t if fmt == 34 else (self.tex47_t or self.tex34_t)
        if tmpl is None or (fmt == 47 and tmpl is self.tex34_t):
            # fmt 47 needs a fmt47 template for correct m_TextureFormat/stream fields; set_image updates m_TextureFormat anyway
            tmpl = self.tex34_t
        assert tmpl is not None
        nr = self.clone(tmpl)
        d = nr.read()
        im = pil_img
        if fmt == 34 and im.mode != 'RGB':
            im = im.convert('RGB')
        elif fmt == 47 and im.mode != 'RGBA':
            im = im.convert('RGBA')
        if mipmap_count is None:
            w0, h0 = im.size
            # full chain until 4x4 handled by set_image; pass generous upper count
            mipmap_count = int(math.floor(math.log2(max(w0, h0)))) + 1
        d.set_image(im, fmt, int(mipmap_count))
        new_raw = bytes(d.image_data)
        d.m_Name = name
        ts = d.m_TextureSettings
        ts.m_FilterMode = 1   # Bilinear
        ts.m_Aniso = int(aniso)
        ts.m_MipBias = 0.0
        ts.m_WrapU = 0; ts.m_WrapV = 0; ts.m_WrapW = 0  # Repeat
        # 存放到该文件对应的 .resS 流中（保持 m_StreamData.path 与原版风格一致）
        tmpl_sd_path = d.m_StreamData.path  # set_image 已清为空，从模板读取原始 path
        orig_tmpl_path = tmpl.read().m_StreamData.path
        rkey = ntpath.basename(orig_tmpl_path) if orig_tmpl_path else (self.fn + '.resS')
        assert rkey in res_s_buf, f'resS {rkey} not found for {self.fn}'
        write_texture_data_to_stream(d, new_raw, rkey, None, None, orig_tmpl_path or rkey)
        d.save()
        assert int(d.m_TextureFormat) == fmt, f'Expected fmt {fmt}, got {d.m_TextureFormat} for {name}'
        return nr

    def add_material(self, tmpl_mat, name, tex_pp=None, float_vals=None, color_vals=None):
        nr = self.clone(tmpl_mat)
        tt = nr.read_typetree()
        tt['m_Name'] = name
        sp = tt['m_SavedProperties']
        if tex_pp:
            for prop, val in tex_pp.items():
                # val = (tex_reader, scale_xy)
                tex_r = val[0]
                sc = val[1] if len(val) > 1 and val[1] is not None else (1.0, 1.0)
                pptr = {'m_FileID': 0, 'm_PathID': tex_r.path_id}
                found = False
                for pair in sp['m_TexEnvs']:
                    is_tup = isinstance(pair, tuple)
                    k = pair[0] if is_tup else pair.get('first')
                    v = pair[1] if is_tup else pair.get('second')
                    if k == prop:
                        v['m_Texture'] = pptr
                        v['m_Scale'] = {'x': float(sc[0]), 'y': float(sc[1])}
                        v['m_Offset'] = {'x': 0.0, 'y': 0.0}
                        found = True
                        break
                if not found:
                    entry = [prop, {'m_Texture': pptr, 'm_Scale': {'x': float(sc[0]), 'y': float(sc[1])}, 'm_Offset': {'x': 0.0, 'y': 0.0}}]
                    sp['m_TexEnvs'].append(tuple(entry) if (sp['m_TexEnvs'] and isinstance(sp['m_TexEnvs'][0], tuple)) else entry)
        if float_vals:
            for fk, fv in float_vals.items():
                for idx, pair in enumerate(sp['m_Floats']):
                    is_tup = isinstance(pair, tuple)
                    k = pair[0] if is_tup else pair.get('first')
                    if k == fk:
                        sp['m_Floats'][idx] = (k, float(fv)) if is_tup else {'first': k, 'second': float(fv)}
                        break
                else:
                    # append new float prop
                    pair0 = sp['m_Floats'][0] if sp['m_Floats'] else ('x', 1.0)
                    ent = (fk, float(fv)) if isinstance(pair0, tuple) else [fk, float(fv)]
                    sp['m_Floats'].append(ent)
        if color_vals:
            for ck, cv in color_vals.items():
                cdict = {'r': float(cv[0]), 'g': float(cv[1]), 'b': float(cv[2]), 'a': float(cv[3]) if len(cv) > 3 else 1.0}
                found = False
                for pair in sp['m_Colors']:
                    is_tup = isinstance(pair, tuple)
                    k = pair[0] if is_tup else pair.get('first')
                    if k == ck:
                        v = pair[1] if is_tup else pair['second']
                        v['r'] = cdict['r']; v['g'] = cdict['g']; v['b'] = cdict['b']; v['a'] = cdict['a']
                        found = True
                        break
                if not found:
                    pair0 = sp['m_Colors'][0]
                    ent = (ck, cdict) if isinstance(pair0, tuple) else [ck, cdict]
                    sp['m_Colors'].append(ent)
        nr.save_typetree(tt)
        return nr

allocs = {fn: SfAlloc(sf_of[fn]) for fn in ('resources.assets', 'sharedassets1.assets')}

# ---------------- Image & normal map utilities ----------------
def unsharp(im, radius=1.6, percent=115, threshold=2):
    return im.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold))

def normal_from_luminance(im_rgb, strength=4.0, size=1024):
    im = im_rgb.convert('L')
    if im.size != (size, size):
        im = im.resize((size, size), Image.Resampling.LANCZOS)
    a = np.asarray(im, dtype=np.float32) / 255.0
    # wrap-around Sobel for seamless tiling
    gx = (np.roll(a, -1, axis=1) - np.roll(a, 1, axis=1)) * 0.5
    gy = (np.roll(a, -1, axis=0) - np.roll(a, 1, axis=0)) * 0.5
    # note PIL row 0 = top -> +gy down; Unity OpenGL normal +G up -> flip sign of gy
    nx = -gx * strength
    ny = gy * strength
    nz = np.ones_like(nx)
    ln = np.sqrt(nx*nx + ny*ny + nz*nz)
    nx /= ln; ny /= ln; nz /= ln
    out = np.stack([(nx*0.5+0.5)*255.0, (ny*0.5+0.5)*255.0, (nz*0.5+0.5)*255.0], axis=-1)
    return Image.fromarray(np.clip(out+0.5, 0, 255).astype(np.uint8), 'RGB')

def blend_normal_maps(orig_im, detail_im, detail_weight=0.4, size=None):
    a = orig_im.convert('RGB')
    b = detail_im.convert('RGB').resize(a.size, Image.Resampling.LANCZOS)
    if size: a = a.resize(size, Image.Resampling.LANCZOS); b = b.resize(size, Image.Resampling.LANCZOS)
    na = (np.asarray(a, dtype=np.float32)/127.5 - 1.0)
    nb = (np.asarray(b, dtype=np.float32)/127.5 - 1.0)
    # detail_weight controls perturbation of xy while keeping original normal
    w = detail_weight
    x = na[:,:,0] + nb[:,:,0]*w
    y = na[:,:,1] + nb[:,:,1]*w
    z = np.sqrt(np.maximum(1.0 - np.clip(x*x+y*y, 0.0, 0.99), 0.001)) * (na[:,:,2]*0.5 + nb[:,:,2]*w*0.0 + 0.5)
    ln = np.sqrt(x*x+y*y+z*z + 1e-9)
    x/=ln; y/=ln; z/=ln
    out = np.stack([(x*0.5+0.5)*255.0,(y*0.5+0.5)*255.0,(z*0.5+0.5)*255.0],axis=-1)
    return Image.fromarray(np.clip(out+0.5,0,255).astype(np.uint8),'RGB')

def replace_tex_pixels(tex_reader, pil_im, fmt=None, mip_count=None, name_suffix=None, resize_to=None):
    fn = tex_reader.assets_file.name
    d = tex_reader.read()
    orig_fmt = int(d.m_TextureFormat)
    use_fmt = int(fmt if fmt is not None else orig_fmt)
    if use_fmt not in (34, 47):
        use_fmt = 34
    orig_sd_path = d.m_StreamData.path if d.m_StreamData else ''
    orig_sd_off = int(d.m_StreamData.offset) if d.m_StreamData else None
    orig_sd_size = int(d.m_StreamData.size) if d.m_StreamData else None
    w0, h0 = (resize_to if resize_to else (int(d.m_Width), int(d.m_Height)))
    if pil_im.size != (w0, h0):
        pil_im = pil_im.resize((w0, h0), Image.Resampling.LANCZOS)
    if use_fmt == 34 and pil_im.mode != 'RGB': pil_im = pil_im.convert('RGB')
    if use_fmt == 47 and pil_im.mode != 'RGBA': pil_im = pil_im.convert('RGBA')
    if mip_count is None:
        om = int(d.m_MipCount or 1)
        mip_count = om if om > 1 else 1
    d.set_image(pil_im, use_fmt, int(mip_count))
    new_raw = bytes(d.image_data)
    if name_suffix: d.m_Name = d.m_Name + name_suffix
    rkey = ntpath.basename(orig_sd_path) if orig_sd_path else (fn + '.resS')
    if rkey not in res_s_buf:
        rkey = fn + '.resS'
    assert rkey in res_s_buf, f'resS {rkey} missing'
    write_texture_data_to_stream(d, new_raw, rkey, orig_sd_off, orig_sd_size, orig_sd_path or rkey)
    d.save()
    assert int(d.m_TextureFormat) == use_fmt
    return tex_reader

report = {'replaced_textures': [], 'modified_materials': [], 'injected_models': [], 'new_texture_count': 0, 'new_material_count': 0, 'new_mesh_count': 0, 'new_go_count': 0}
alloc_log = []

# =====================================================================
# 1. 天空全景图替换 (CC0 Poly Haven HDRI -> ACES LDR 2048x1024)
# =====================================================================
print('--- 1. Replacing sky panoramas ---', flush=True)
sky_specs = [
    ('morning_partly_cloudy', 'kloofendal_48d_partly_cloudy_puresky.hdr', 0.30),
    ('sunrise_partly_cloudy', 'qwantani_sunrise_puresky.hdr', 0.45),
    ('afternoon_overcast', 'kloofendal_overcast_puresky.hdr', 0.50),
]
for tname, hdr_fn, expm in sky_specs:
    tr = find_tex(name=tname, file='resources.assets')
    im, s = hdr_to_sky_pil(os.path.join(HERE, 'sky_src', hdr_fn), 2048, 1024, expm)
    replace_tex_pixels(tr, im.convert('RGB'), fmt=34, mip_count=1, resize_to=(2048,1024))
    report['replaced_textures'].append({'name': tname, 'file': 'resources.assets', 'kind': 'CC0 HDRI sky ' + hdr_fn})

# =====================================================================
# 2. 地形、沙袋、混凝土、木材、树皮、铁锈、水体等无缝材质替换 + 法线绑定
# =====================================================================
print('--- 2. Terrain / environment textures ---', flush=True)

def load_pbr(dname, suf='_Color.jpg'):
    return Image.open(os.path.join(TEX_PBR, f'{dname}{suf}'))

# 地形层直接替换原 Texture2D（保持 m_TextureSettings 和原贴图 UV 不变；ETC 压缩到 fmt 34）
terrain_map = [
    (('Grass_dark', None, 'sharedassets2.assets'), 'Grass003', (1024,1024)),
    (('Ground_Gravel', None, 'sharedassets1.assets'), 'Gravel012', (1024,1024)),
    (('Sand_Dry_Soil', None, 'sharedassets1.assets'), 'Ground007', (1024,1024)),
    (('toon_rock', None, 'sharedassets2.assets'), 'Rock001', (1024,1024)),
    (('TexturesCom_Snow0160', 'prefix', 'sharedassets2.assets'), 'Snow007A', (1024,1024)),
    (('TexturesCom_ConcreteBunker', 'prefix', 'resources.assets'), 'Concrete012', (1024,512)),
    (('TexturesCom_FabricPlain0144', 'prefix', 'resources.assets'), 'Fabric013', (1024,512)),
]
for (key, mode, fn), pid_name, target_sz in terrain_map:
    tr = find_tex(name=key, file=fn) if mode is None else find_tex(prefix=key, file=fn)
    im = load_pbr(pid_name, '_Color.jpg')
    im = im.resize(target_sz, Image.Resampling.LANCZOS)
    # Sand_Dry_Soil 用于土地/沙地：略微调暖让它在沙漠图与泥土路都自然
    if pid_name == 'Ground007':
        arr = np.asarray(im, dtype=np.float32)
        arr[:,:,0] = np.clip(arr[:,:,0]*1.07, 0, 255)
        arr[:,:,2] = np.clip(arr[:,:,2]*0.88, 0, 255)
        im = Image.fromarray(arr.astype(np.uint8), 'RGB')
    im = unsharp(im, 1.2, 100)
    replace_tex_pixels(tr, im, fmt=34)
    report['replaced_textures'].append({'name': tr.read().m_Name, 'file': fn, 'source': f'ambientCG {pid_name}_Color'})

# 法线贴图直接替换已有法线 Texture2D 像素（同名已在材质里挂好或随后绑定）
normal_map_inplace = [
    ('TexturesCom_Ground_Soil3', 'sharedassets2.assets', 'Gravel012', (1024,1024)), # _MainTex1Bump 对应砂砾
    ('TexturesCom_Ground_MudWet', 'sharedassets1.assets', 'Ground007', (1024,1024)), # Sand_Black._MainTexBump 泥土法线
    ('metal_seamless_rust', 'resources.assets', 'Rust006', None), # 下面的普通/法线分开处理
]
# 锈迹颜色与法线精确区分
rust_col = find_tex(prefix='metal_seamless_rust_by_jojo', file='resources.assets') if False else None
# 找出名字含 normal 和不含 normal 的两张
all_rust = [o for (fn,pid),o in tex_readers.items() if fn=='resources.assets' and o.read().m_Name.startswith('metal_seamless_rust')]
assert len(all_rust) == 2
for r in all_rust:
    nm = r.read().m_Name
    if 'normal' in nm.lower():
        replace_tex_pixels(r, load_pbr('Rust006','_NormalGL.jpg'), fmt=34)
        report['replaced_textures'].append({'name': nm, 'file': 'resources.assets', 'source': 'ambientCG Rust006_NormalGL'})
    else:
        replace_tex_pixels(r, load_pbr('Rust006','_Color.jpg'), fmt=34)
        report['replaced_textures'].append({'name': nm, 'file': 'resources.assets', 'source': 'ambientCG Rust006_Color'})

for prefix, fn, src_id, sz in normal_map_inplace[:2]:
    tr = find_tex(prefix=prefix, file=fn)
    # 确保是法线图（均值蓝通道>200）
    im_test = tr.read().image.convert('RGB').resize((32,32))
    assert np.asarray(im_test)[:,:,2].mean() > 180, f'{tr.read().m_Name} not blue normal map'
    replace_tex_pixels(tr, load_pbr(src_id,'_NormalGL.jpg'), fmt=34)
    report['replaced_textures'].append({'name': tr.read().m_Name, 'file': fn, 'source': f'ambientCG {src_id}_NormalGL'})

# 刺猬铁丝网锈铁改为暗锈+钢混合（避免太橙）
hedgehog_tr = find_tex(name='Metal_Rust_Hedgehog', file='resources.assets')
r_col = load_pbr('Rust006','_Color.jpg').resize((1024,1024))
s_col = load_pbr('Metal016','_Color.jpg').resize((1024,1024))
mix_r = Image.blend(s_col, r_col, 0.45)
replace_tex_pixels(hedgehog_tr, unsharp(mix_r, 1.2, 100), fmt=34)
report['replaced_textures'].append({'name': 'Metal_Rust_Hedgehog', 'file': 'resources.assets', 'source': 'ambientCG Rust006 + Metal016 blend'})

# 木材/屋顶/树皮等独立无缝贴图替换与法线
wood_repls = [
    ('WoodPlanksOld0292', 'Planks015', None),
    ('WoodPlanksOld0273', 'Planks015', None),
    ('Wood_PlanksOld', 'Planks015', None),
    ('WoodPlanksPainted0342', 'WoodSiding010', None),
    ('RooftilesWood0078', 'RoofingTiles013D', None),
]
for exact_nm, src_id, _ in wood_repls:
    col_tr = find_tex(name=exact_nm)
    # 找同名加 _normal 的贴图（若无则不碰）
    norm_name = exact_nm + '_normal'
    norm_trs = [o for o in tex_readers.values() if o.read().m_Name == norm_name]
    im_c = load_pbr(src_id, '_Color.jpg').resize(col_tr.read().image.size, Image.Resampling.LANCZOS)
    replace_tex_pixels(col_tr, unsharp(im_c, 1.2, 95), fmt=34)
    report['replaced_textures'].append({'name': exact_nm, 'source': f'ambientCG {src_id}_Color'})
    if norm_trs:
        im_n = load_pbr(src_id, '_NormalGL.jpg').resize(norm_trs[0].read().image.size, Image.Resampling.LANCZOS)
        replace_tex_pixels(norm_trs[0], im_n, fmt=34)
        report['replaced_textures'].append({'name': norm_name, 'source': f'ambientCG {src_id}_NormalGL'})

# 树皮（竖向纹理）替换并绑定法线到 Tree_Body1
bark_tr = find_tex(prefix='TexturesCom_BarkDecidious')
bark_c = load_pbr('Bark007','_Color.jpg')
bark_n = load_pbr('Bark007','_NormalGL.jpg')
# 保证沟壑沿竖直方向
def vertical_grooves(im):
    g = np.asarray(im.convert('L').resize((256,256)), dtype=np.float32)
    gx = float(np.mean(np.abs(np.diff(g, axis=1))))
    gy = float(np.mean(np.abs(np.diff(g, axis=0))))
    return im.rotate(90, expand=True) if gy < gx else im
bark_c = vertical_grooves(bark_c).resize(bark_tr.read().image.size, Image.Resampling.LANCZOS)
replace_tex_pixels(bark_tr, bark_c, fmt=34)
report['replaced_textures'].append({'name': bark_tr.read().m_Name, 'source': 'ambientCG Bark007_Color'})

# =====================================================================
# 3. 贴图增强 + 法线挂接（建筑图集保持 UV 精确不动像素布局，只锐化+生成凹凸法线）
# =====================================================================
print('--- 3. Building atlas & materials PBR binding ---', flush=True)
res_alloc = allocs['resources.assets']
s1_alloc = allocs['sharedassets1.assets']

# 预先制作共享法线 Texture2D 对象（resources.assets 内部）
tex_cache_res = {}
def res_tex_reader(im, fmt=34, name='GNSJ_ResTex', mip=None):
    # 缓存同内容对象 key 由调用方保证不复用不同内容同 key
    return res_alloc.add_texture(im, fmt=fmt, mipmap_count=mip, name=name)

# 按材质名在指定文件中做绑定（全部同文件 m_FileID=0）
def bind_existing_mat(mat_name, file, tex_bindings=None, floats=None, colors=None, mat_tmpl_name=None):
    m = find_mat(mat_name, file=file)
    mt = m.read_typetree()
    sp = mt['m_SavedProperties']
    if tex_bindings:
        for prop, val in tex_bindings.items():
            tex_r, sc = val[0], (val[1] if len(val) > 1 else (1.0,1.0))
            pptr = {'m_FileID': 0, 'm_PathID': tex_r.path_id}
            found = False
            for pair in sp['m_TexEnvs']:
                is_tup = isinstance(pair, tuple)
                k = pair[0] if is_tup else pair['first']
                v = pair[1] if is_tup else pair['second']
                if k == prop:
                    v['m_Texture'] = pptr
                    if sc is not None:
                        v['m_Scale'] = {'x': float(sc[0]), 'y': float(sc[1])}
                        v['m_Offset'] = {'x': 0.0, 'y': 0.0}
                    found = True
                    break
            assert found, f'{mat_name} missing tex prop {prop}'
    if floats:
        for fk, fv in floats.items():
            found = False
            for idx, pair in enumerate(sp['m_Floats']):
                k = pair[0] if isinstance(pair, tuple) else pair['first']
                if k == fk:
                    sp['m_Floats'][idx] = (k, float(fv)) if isinstance(pair, tuple) else [k, float(fv)]
                    found = True; break
            # 不存在则跳过（不同自定义 Shader 属性略有差异，绝不强行乱加无用属性）
    if colors:
        for ck, cv in colors.items():
            for pair in sp['m_Colors']:
                is_tup = isinstance(pair, tuple)
                k = pair[0] if is_tup else pair['first']
                if k == ck:
                    v = pair[1] if is_tup else pair['second']
                    v['r'], v['g'], v['b'] = float(cv[0]), float(cv[1]), float(cv[2])
                    if len(cv) > 3: v['a'] = float(cv[3])
                    break
    m.save_typetree(mt) if hasattr(m, 'save_typetree') else save_tree(m, mt)
    report['modified_materials'].append({'name': mat_name, 'file': file})
    return m

# 注意 ObjectReader.save_typetree 存在（m.save_typetree 可用）
# 建筑三件套图集：锐化保留布局 + 新挂法线图
for mat_nm, tex_nm, norm_sz in [
    ('Village1_House_A', 'Village1_Texture', (1024,1024)),
    ('Village1_House_C', 'Village1_Texture2', (1024,1024)),
]:
    a_tr = find_tex(name=tex_nm, file='resources.assets')
    a_im = unsharp(a_tr.read().image.convert('RGB'), 1.4, 125)
    a_im = ImageEnhance.Contrast(a_im).enhance(1.06)
    replace_tex_pixels(a_tr, a_im, fmt=34)
    n_im = normal_from_luminance(a_im, strength=4.5, size=1024)
    n_tr = res_tex_reader(n_im, 34, f'GNSJ_Norm_{tex_nm}')
    bind_existing_mat(mat_nm, 'resources.assets', {'_MainTexBump': (n_tr, (1.0,1.0))}, {'_BumpScale': 1.25})
    report['replaced_textures'].append({'name': tex_nm, 'kind': 'unsharp enhance + generated normal map'})

# 沙漠房屋已有法线图：锐化原图并保留绑定，提升 _BumpScale
des_tr = find_tex(name='Village_Desert_Albedo', file='resources.assets')
replace_tex_pixels(des_tr, ImageEnhance.Contrast(unsharp(des_tr.read().image.convert('RGB'), 1.3, 110)).enhance(1.05), fmt=34)
bind_existing_mat('Desert_Village', 'resources.assets', None, {'_BumpScale': 1.3})

# 碉堡、沙袋、战壕木板、栅栏、树干法线绑定
bunker_n = res_tex_reader(load_pbr('Concrete012','_NormalGL.jpg').resize((1024,512), Image.Resampling.LANCZOS), 34, 'GNSJ_Concrete012_N')
bind_existing_mat('Bunker1', 'resources.assets', {'_MainTexBump': (bunker_n, (1.0,1.0))}, {'_BumpScale': 1.25})

sandbag_n = res_tex_reader(load_pbr('Fabric013','_NormalGL.jpg').resize((1024,512), Image.Resampling.LANCZOS), 34, 'GNSJ_Fabric013_N')
bind_existing_mat('Trench_SandBag', 'resources.assets', {'_MainTexBump': (sandbag_n, (1.0,1.0))}, {'_BumpScale': 1.2})

# Trench_Fence 材质所在的 resources.assets 直接绑定刚替换的 WoodPlanksOld0292 贴图与法线
trench_planks_col = find_tex(name='WoodPlanksOld0292', file='resources.assets')
# 为该材质在 resources.assets 注入 Planks015 法线（与刚替换的木板颜色对应）
planks_n_res = res_tex_reader(load_pbr('Planks015','_NormalGL.jpg'), 34, 'GNSJ_Planks015_N')
bind_existing_mat('Trench_Fence', 'resources.assets', {'_MainTexBump': (planks_n_res, (1.0,1.0))}, {'_BumpScale': 1.15})

# Log_Fence 直接替换为风化护墙板贴图并挂法线
log_tr = find_tex(name='Log_Fence', file='resources.assets')
ws12_c = load_pbr('WoodSiding012','_Color.jpg').resize(log_tr.read().image.size, Image.Resampling.LANCZOS)
replace_tex_pixels(log_tr, ws12_c, fmt=34)
ws12_n = res_tex_reader(load_pbr('WoodSiding012','_NormalGL.jpg').resize(log_tr.read().image.size, Image.Resampling.LANCZOS), 34, 'GNSJ_WoodSiding012_N')
bind_existing_mat('Fence_Wooden', 'resources.assets', {'_MainTexBump': (ws12_n, (1.0,1.0))}, {'_BumpScale': 1.15})

# 树干法线（竖纹法线一起旋转）
bark_n_rot = vertical_grooves(load_pbr('Bark007','_NormalGL.jpg')).resize(bark_tr.read().image.size, Image.Resampling.LANCZOS)
bark_n_res = res_tex_reader(bark_n_rot, 34, 'GNSJ_Bark007_N')
bind_existing_mat('Tree_Body1', 'resources.assets', {'_MainTexBump': (bark_n_res, (1.0,1.0))}, {'_BumpScale': 1.3})

# 栅栏 Fence1 / Fence2 保持原图，锐化并生成本身法线（防 UV 错位）
for fmat, ftex in [('Village1_Fence_A','Fence1'), ('Village1_Fence_B','Fence2')]:
    ftr = find_tex(name=ftex, file='resources.assets')
    fim = unsharp(ftr.read().image.convert('RGB'), 1.4, 110)
    replace_tex_pixels(ftr, fim, fmt=34)
    fn_im = normal_from_luminance(fim, strength=3.0, size=1024)
    fn_tr = res_tex_reader(fn_im, 34, f'GNSJ_Norm_{ftex}')
    bind_existing_mat(fmat, 'resources.assets', {'_MainTexBump': (fn_tr, (1.0,1.0))}, {'_BumpScale': 1.0})

# Higgins 登陆艇船体增强 + 法线
hib_tr = find_tex(name='HigginsBoat', file='resources.assets')
hib_im = unsharp(hib_tr.read().image.convert('RGB'), 1.5, 110)
replace_tex_pixels(hib_tr, hib_im, fmt=34)
hib_n = res_tex_reader(normal_from_luminance(hib_im, strength=3.0, size=1024), 34, 'GNSJ_Higgins_N')
bind_existing_mat('Higgins_Boat', 'resources.assets', {'_MainTexBump': (hib_n, (1.0,1.0))}, {'_BumpScale': 1.1})

# 刺猬铁丝网材质也挂锈蚀法线
hedge_n_res = res_tex_reader(load_pbr('Metal016','_NormalGL.jpg'), 34, 'GNSJ_RustSteel_N')
bind_existing_mat('Hedghog', 'resources.assets', {'_MainTexBump': (hedge_n_res, (1.0,1.0))}, {'_BumpScale': 1.1})
# 坦克残骸材质（在 resources.assets）绑定刚换的锈法线
bind_existing_mat('Tank_Jadg_Wrecked', 'resources.assets', None, {'_BumpScale': 1.2, '_Glossiness': 0.35})

# =====================================================================
# 4. 坦克涂装与材质（保留炮塔/炮管/履带动画结构）
# =====================================================================
print('--- 4. Tank camo & materials ---', flush=True)
sh_alb = find_tex(name='Sherman_Albedo', file='sharedassets1.assets')
s_im = sh_alb.read().image.convert('RGB')
# 添加细微金属铸造颗粒感与轻微旧化，保留全部铆钉/标识布局
m016_small = load_pbr('Metal016','_Color.jpg').resize((1024,1024), Image.Resampling.BILINEAR)
m016_arr = np.asarray(m016_small, dtype=np.float32).mean(axis=2) / 255.0
s_arr = np.asarray(s_im, dtype=np.float32)
# 上下平铺到 2048
m_tile = np.tile(m016_arr, (2,2))[:, :, None]
s_enh = np.clip(s_arr * (0.90 + 0.20*m_tile), 0, 255).astype(np.uint8)
s_enh_im = unsharp(Image.fromarray(s_enh, 'RGB'), 1.4, 105)
replace_tex_pixels(sh_alb, s_enh_im, fmt=34)
report['replaced_textures'].append({'name': 'Sherman_Albedo', 'kind': 'grain detail + unsharp, markings preserved'})

# Sherman_Details fmt 47 保留 alpha
sh_det = find_tex(name='Sherman_Details', file='sharedassets1.assets')
sd_rgba = np.array(sh_det.read().image.convert('RGBA'))
sd_rgb_im = unsharp(Image.fromarray(sd_rgba[:,:,:3], 'RGB'), 1.4, 110)
sd_new = np.dstack([np.asarray(sd_rgb_im), sd_rgba[:,:,3]]).astype(np.uint8)
replace_tex_pixels(sh_det, Image.fromarray(sd_new, 'RGBA'), fmt=47)
report['replaced_textures'].append({'name': 'Sherman_Details', 'kind': 'sharpness boost, alpha preserved'})

# 猎虎 _SecTex 迷彩重配色（按原色域掩码：去黄描边，改自然绿棕有机迷彩，加漆面磨损颗粒）
jadg_sk = find_tex(name='Jadg_Skin_Default_bright', file='sharedassets1.assets')
j_im = jadg_sk.read().image.convert('RGB')
ja = np.asarray(j_im, dtype=np.float32)
r_c, g_c, b_c = ja[:,:,0], ja[:,:,1], ja[:,:,2]
# 原色域：黄边框 R高G高B低 -> yellowish = (r>110)&(g>100)&(b<80)&(r>b*1.6)
yellowish = (r_c > 105) & (g_c > 95) & (b_c < 85) & (r_c > b_c*1.5)
# 红褐斑块内部 = 非黄且 R 明显高于 G/B
brown_blob = (~yellowish) & (r_c > b_c + 22) & (r_c > g_c + 12)
# 用形态学柔化掩码边缘：小模糊
def soft_mask(m_bool, blur_r=4.0):
    im = Image.fromarray((m_bool*255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(blur_r))
    return np.asarray(im, dtype=np.float32)[:, :, None] / 255.0
m_brown = soft_mask(brown_blob, 3.5)
m_yel = soft_mask(yellowish, 3.0)
# 底色橄榄绿 (72,80,44)，斑块用深绿 (44,58,33) + 少量红棕保留由 brown 混合比例决定，去掉亮黄边
base_olive = np.array([112, 110, 64], dtype=np.float32)[None,None,:]
dark_green = np.array([46, 66, 38], dtype=np.float32)[None,None,:]
red_brown  = np.array([112, 62, 40], dtype=np.float32)[None,None,:]
# 混合：原 brown_blob 核心一部分变深绿一部分变红棕，边缘用柔和深色过渡
camo = base_olive*(1.0 - m_brown*0.9) + (dark_green*0.5 + red_brown*0.5)*(m_brown*0.9)
# 黄色边改成自然深橄榄/暗褐过渡而非亮黄
camo = camo*(1.0 - m_yel*0.85) + (dark_green*0.6 + base_olive*0.4)*(m_yel*0.85)
# 叠加金属漆面微纹
m025 = np.asarray(load_pbr('Metal025','_Color.jpg').resize((1024,1024)), dtype=np.float32).mean(axis=2)/255.0
camo = np.clip(camo * (0.93 + 0.14*m025[:,:,None]), 0, 255).astype(np.uint8)
replace_tex_pixels(jadg_sk, unsharp(Image.fromarray(camo,'RGB'),1.1,60), fmt=34)
report['replaced_textures'].append({'name': 'Jadg_Skin_Default_bright', 'kind': 'authentic olive/dark-green/red-brown organic camo (yellow outline removed)'})

# 履带/负重轮贴图精修
trk_tr = find_tex(name='pantherg_track_diff', file='sharedassets1.assets')
replace_tex_pixels(trk_tr, ImageEnhance.Contrast(unsharp(trk_tr.read().image.convert('RGB'), 1.4, 120)).enhance(1.12), fmt=34)

# 材质参数优化（Custom/Vehicle）
bind_existing_mat('Tank_Jadg', 'sharedassets1.assets', None, {'_Smoothness': 0.34, '_Glossiness': 0.34, '_BumpScale': 1.15, '_SecBlend': 0.65})
bind_existing_mat('Sherman_Body', 'sharedassets1.assets', None, {'_Glossiness': 0.42, '_Smoothness': 0.42, '_BumpScale': 1.25})

# =====================================================================
# 5. 角色军服 UV 精修（保留面部/手部皮肤像素不受迷彩污染，法线叠布料织纹）
# =====================================================================
print('--- 5. Soldier uniform textures & normals ---', flush=True)

def enhance_uniform(albedo_reader, normal_reader, is_german):
    im = albedo_reader.read().image.convert('RGB')
    w, h = im.size
    arr = np.asarray(im, dtype=np.float32)
    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
    # 皮肤色掩码：暖棕肤色 R>G>B 且色饱和温暖 (皮肤岛/手) 排除
    skin = (r > b + 28) & (r > g + 8) & (r > 55) & (r < 215)
    skin_im = Image.fromarray((skin*255).astype(np.uint8),'L').filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
    skin_w = np.asarray(skin_im, dtype=np.float32)[:,:,None] / 255.0
    # 生成柔和有机迷彩/布料色差贴图（确定性随机平滑斑块）
    rng = np.random.default_rng(20270101 if is_german else 20270102)
    noise_small = rng.random((32,32)).astype(np.float32)
    noise_im = Image.fromarray((noise_small*255).astype(np.uint8),'L').resize((w,h), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(6))
    ns = (np.asarray(noise_im, dtype=np.float32)/255.0 - 0.5) * 2.0  # -1..1
    # 织物细密斜纹
    yy, xx = np.mgrid[0:h, 0:w]
    twill = (np.sin((xx + yy)*0.9) * 0.5 + np.cos((xx - yy)*0.7)*0.5)  # ~[-1,1]
    if is_german:
        # 德军原野灰/裂片迷彩柔和叠色：橄榄绿、浅灰绿、微黄绿自然混合（不盖住原口袋/背带）
        tint_olive = np.array([0.94, 1.03, 0.86], dtype=np.float32)[None,None,:]
        tint_tan   = np.array([1.08, 1.03, 0.90], dtype=np.float32)[None,None,:]
        blend_f = (ns > 0.15).astype(np.float32)
        tint = np.where(blend_f[:,:,None] > 0.5, tint_olive, tint_tan)
        factor = 1.0 + (tint - 1.0) * (0.42 + 0.10*ns[:,:,None]) * (1.0 - skin_w) + (twill[:,:,None]*0.022*(1.0-skin_w))
    else:
        # 美军/英军橄榄卡其布料色泽加深饱满 + 微斑驳
        tint = np.array([0.96, 1.02, 0.92], dtype=np.float32)[None,None,:]
        factor = 1.0 + (tint - 1.0)*(0.6 + 0.2*ns[:,:,None])*(1.0 - skin_w) + (twill[:,:,None]*0.022*(1.0-skin_w))
    out = np.clip(arr * factor, 0, 255).astype(np.uint8)
    out_im = unsharp(Image.fromarray(out, 'RGB'), 1.3, 105)
    replace_tex_pixels(albedo_reader, out_im, fmt=34)
    # 法线叠加布料织纹：构造织纹法线微扰
    nx_d = np.cos((xx + yy)*0.9)*0.14 + np.sin(xx*1.3)*0.06
    ny_d = np.cos((xx + yy)*0.9)*0.14 + np.cos(yy*1.1)*0.06
    nx_d *= (1.0 - skin_w[:,:,0]*0.8)
    ny_d *= (1.0 - skin_w[:,:,0]*0.8)
    # 原法线解码
    n_orig = np.asarray(normal_reader.read().image.convert('RGB').resize((w,h), Image.Resampling.BILINEAR), dtype=np.float32)/127.5 - 1.0
    vx = n_orig[:,:,0] + nx_d
    vy = n_orig[:,:,1] + ny_d
    vz = np.sqrt(np.maximum(1.0 - np.clip(vx*vx+vy*vy,0,0.995), 0.005))
    ln = np.sqrt(vx*vx+vy*vy+vz*vz+1e-9)
    vn = np.stack([vx/ln, vy/ln, vz/ln], axis=-1)
    n_out = Image.fromarray(np.clip((vn*0.5+0.5)*255.0+0.5,0,255).astype(np.uint8),'RGB')
    replace_tex_pixels(normal_reader, n_out, fmt=34)
    report['replaced_textures'].append({'name': albedo_reader.read().m_Name, 'kind': 'camo/fabric weave enhancement (skin masked) + normal weave detail'})

enhance_uniform(find_tex(name='PolySolider_GermanHD_Edited', file='sharedassets1.assets'),
                find_tex(name='PolySolider_GermanHD_Edited 1', file='sharedassets1.assets'), True)
enhance_uniform(find_tex(name='PolySolider_BritishHD_Edited', file='sharedassets1.assets'),
                find_tex(name='PolySolider_BritishHD_Edited 1', file='sharedassets1.assets'), False)
bind_existing_mat('PolySolider_Germany', 'sharedassets1.assets', None, {'_BumpScale': 1.2})
bind_existing_mat('PolySolider_USA', 'sharedassets1.assets', None, {'_BumpScale': 1.2})
bind_existing_mat('PolySolider_Helmet_Germany', 'sharedassets1.assets', None, {'_Glossiness': 0.38, '_Smoothness': 0.32, '_BumpScale': 1.15})
bind_existing_mat('PolySolider_Helmet_USA', 'sharedassets1.assets', None, {'_Glossiness': 0.4, '_BumpScale': 1.15})

# 通用枪械钢法线升级：Gun_Normal_Universal 混入精细钢材微法线
gun_n = find_tex(name='Gun_Normal_Universal', file='sharedassets1.assets')
gn_orig = gun_n.read().image.convert('RGB')
gn_steel = load_pbr('Metal016','_NormalGL.jpg').resize(gn_orig.size, Image.Resampling.LANCZOS)
gn_mix = blend_normal_maps(gn_orig, gn_steel, detail_weight=0.55)
replace_tex_pixels(gun_n, gn_mix, fmt=34)
report['replaced_textures'].append({'name': 'Gun_Normal_Universal', 'kind': 'machined steel micro-normal blended into all gun materials'})

# =====================================================================
# 6. 原有武器材质全面 PBR 贴图化（胡桃木木纹/发蓝钢/精钢/橄榄涂装；MG42、Welrod 形状保持原样但材质大幅升级）
# =====================================================================
print('--- 6. Original gun materials PBR upgrade ---', flush=True)
wood_albedo = make_tinted_tex(load_pbr('Wood007','_Color.jpg'), (0.40,0.23,0.12), contrast=0.65, size=512, grain_horizontal=True)
wood_norm = load_pbr('Wood007','_NormalGL.jpg').resize((512,512), Image.Resampling.LANCZOS)
# 法线跟随木纹旋转方向
wood_norm_g = load_pbr('Wood007','_Color.jpg').convert('L')
gx = float(np.mean(np.abs(np.diff(np.asarray(wood_norm_g),axis=1))))
gy = float(np.mean(np.abs(np.diff(np.asarray(wood_norm_g),axis=0))))
if gy < gx: wood_norm = wood_norm.rotate(90, expand=True)

steel_albedo = make_tinted_tex(load_pbr('Metal016','_Color.jpg'), (0.21,0.22,0.24), contrast=0.45, size=512)
steel_norm = load_pbr('Metal016','_NormalGL.jpg').resize((512,512), Image.Resampling.LANCZOS)
silver_albedo = make_tinted_tex(load_pbr('Metal011','_Color.jpg'), (0.48,0.49,0.51), contrast=0.38, size=512)
silver_norm = load_pbr('Metal011','_NormalGL.jpg').resize((512,512), Image.Resampling.LANCZOS)
olive_albedo = make_tinted_tex(load_pbr('Metal025','_Color.jpg'), (0.24,0.28,0.17), contrast=0.4, size=512)
olive_norm = load_pbr('Metal025','_NormalGL.jpg').resize((512,512), Image.Resampling.LANCZOS)

# 创建共享材质贴图对象在 sharedassets1.assets
s1_wood_tex = s1_alloc.add_texture(wood_albedo, 34, 9, 'GNSJ_Wood007_Albedo')
s1_wood_norm = s1_alloc.add_texture(wood_norm, 34, 9, 'GNSJ_Wood007_Norm')
s1_steel_tex = s1_alloc.add_texture(steel_albedo, 34, 9, 'GNSJ_Steel_Albedo')
s1_steel_norm = s1_alloc.add_texture(steel_norm, 34, 9, 'GNSJ_Steel_Norm')
s1_silver_tex = s1_alloc.add_texture(silver_albedo, 34, 9, 'GNSJ_Silver_Albedo')
s1_silver_norm = s1_alloc.add_texture(silver_norm, 34, 9, 'GNSJ_Silver_Norm')
s1_olive_tex = s1_alloc.add_texture(olive_albedo, 34, 9, 'GNSJ_Olive_Albedo')
s1_olive_norm = s1_alloc.add_texture(olive_norm, 34, 9, 'GNSJ_Olive_Norm')

def s1_bind(mat_name, tex_r, norm_r, color=(1,1,1), gloss=0.45, spec=None, bump_scale=1.0):
    cols = {'_Color': (color[0],color[1],color[2],1.0)} if color is not None else None
    if spec is not None: cols['_SpecColor'] = (spec[0],spec[1],spec[2],1.0)
    fl = {'_BumpScale': bump_scale}
    if gloss is not None:
        fl['_Glossiness'] = gloss; fl['_Smoothness'] = gloss
    return bind_existing_mat(mat_name, 'sharedassets1.assets', {'_MainTex': (tex_r,(1,1)), '_MainTexBump': (norm_r,(1,1))}, fl, cols)

for mname in ['Kar98k_Wood','LeeEnfield_Wood','MosinNagant_Wood','MP40_Wood','STG44_Wood','MG34_Wood','M1915_Wood',
              'Bazooka_Wood','ThompsonM1A1_Wood','Weapon_M1_Wooden','M2_Brown_Wood','M24Grenade_Stick']:
    s1_bind(mname, s1_wood_tex, s1_wood_norm, (1,1,1), None, None, 1.0)

for mname in ['Kar98k_Black','LeeEnfield_Black','MosinNagant_Black','MP40_Black','STG44_Black','MG42_Dark','MG34_Metal_Dark',
              'M1915_Metal','Welrod_Black','Welrod_Metal','Weapon_M1_Metal','Weapon_M1_Metal_Diff','Weapon_M1_Mag_Case',
              'Sten_Body','Sten_Details','Bazooka_Black','Kar98k_Scope','LeeEnfield_Scope','MosinNagant_Scope']:
    s1_bind(mname, s1_steel_tex, s1_steel_norm, (1,1,1), 0.46, (0.38,0.39,0.40), 1.0)

for mname in ['Kar98k_Silver','LeeEnfield_Silver','MosinNagant_Silver','MP40_Silver','MP40_Black_Light','MG42_Light',
              'STG44_Silver','STEN_Handle','M1915_Metal_Bright','M1915_Metal_Bright_Diff','Welrod_Silver']:
    s1_bind(mname, s1_silver_tex, s1_silver_norm, (1,1,1), 0.56, (0.50,0.51,0.53), 1.0)

s1_bind('Bazooka_SteelGreen', s1_olive_tex, s1_olive_norm, (1,1,1), 0.38, (0.32,0.34,0.30), 1.0)
s1_bind('Bazooka_SteelGray', s1_steel_tex, s1_steel_norm, (1.15,1.18,1.18), 0.45, (0.38,0.39,0.4), 1.0)

# 铁拳涂装（沙色军绿）
pf_albedo = make_tinted_tex(load_pbr('Metal025','_Color.jpg'), (0.44,0.38,0.25), contrast=0.4, size=512)
pf_tex = s1_alloc.add_texture(pf_albedo, 34, 9, 'GNSJ_Panzerfaust_Albedo')
s1_bind('Panzerfaust', pf_tex, s1_olive_norm, (1,1,1), 0.4, (0.3,0.3,0.28), 1.0)
# 手雷旧材质也挂军绿涂装（新模型用新材质，旧部位保底一致）
for gm in ('Grenade_Top','Grenade_Bottom'):
    s1_bind(gm, s1_olive_tex, s1_olive_norm, (1,1,1), 0.36, (0.3,0.32,0.28), 1.0)

# 后处理胶片噪点降低，画面更干净通透（不改曝光、不改 FOV、不改雾距）
bind_existing_mat('CustomPostProcessing', 'sharedassets1.assets', None, {'_GrainIntensity': 0.25})

# 场景环境补光微调（仅提亮暗部死黑到自然漫反射，不改雾浓度/能见度/曝光）
for lvl in ('level2','level3'):
    for pid, o in sf_of[lvl].objects.items():
        if o.type.name == 'RenderSettings':
            tt = o.read_typetree()
            tt['m_AmbientEquatorColor'] = {'r': 0.20, 'g': 0.21, 'b': 0.225, 'a': 1.0}
            tt['m_AmbientGroundColor'] = {'r': 0.10, 'g': 0.095, 'b': 0.085, 'a': 1.0}
            tt['m_AmbientSkyColor'] = {'r': 0.64, 'g': 0.68, 'b': 0.74, 'a': 1.0}
            save_tree(o, tt)
            print(f'Updated RenderSettings ambient fill in {lvl}', flush=True)

# =====================================================================
# 7. 武器与手榴弹新 3D 模型注入（挂 GNSJ_BeautyVisual 新子物体，禁用旧非手部渲染器）
# =====================================================================
print('--- 7. Injecting new weapon & grenade 3D models ---', flush=True)

# 从 PrefabInspector 获取各 prefab 精确根局部空间部件数据（L 不含根自身变换，故新子物体 identity 下顶点即根局部坐标）
from prefab_meshes import PrefabInspector, trs_mat
pi = PrefabInspector(env)
roots = pi.root_gameobjects()

# 找一个 sharedassets1.assets 中标准三组件 GameObject 作为克隆模板（Transform, MeshFilter, MeshRenderer）
tmpl_go = tmpl_tr = tmpl_mf = tmpl_mr = None
s1_sf = sf_of['sharedassets1.assets']
for pid, o in s1_sf.objects.items():
    if o.type.name != 'GameObject': continue
    tt = o.read_typetree()
    tr_c = mf_c = mr_c = None; other = 0
    for cp in tt['m_Component']:
        ptr = cp['component'] if isinstance(cp, dict) else cp['component']
        co = s1_sf.objects.get(ptr['m_PathID'])
        if co is None: continue
        if co.type.name == 'Transform': tr_c = co
        elif co.type.name == 'MeshFilter': mf_c = co
        elif co.type.name == 'MeshRenderer': mr_c = co
        else: other += 1
    if tr_c is not None and mf_c is not None and mr_c is not None and other == 0 and len(tt['m_Component']) == 3:
        tmpl_go, tmpl_tr, tmpl_mf, tmpl_mr = o, tr_c, mf_c, mr_c
        print(f'Component template GO: {tt["m_Name"]} pid={pid} layer={tt.get("m_Layer")}', flush=True)
        break
assert tmpl_go is not None, 'No clean (Transform,MeshFilter,MeshRenderer) template GameObject found'

# 材质模板（都在 sharedassets1.assets）
tmpl_mat_wood = find_mat('Kar98k_Wood', file='sharedassets1.assets')   # Custom/Diffuse/Diffuse-Bumped
tmpl_mat_metal = find_mat('Kar98k_Black', file='sharedassets1.assets') # Custom/Specular/Specular-Bumped，含 _MainTex/_MainTexBump

# 候选模型缓存（各 Part 已 finalize，带 arch/tex/norm_tex/tangents/uv_mode）
cand_cache = build_candidate_cache()

# 材质组 -> 在 sharedassets1.assets 中共享的新 Material（按 (候选键, 组下标) 缓存）
mat_pool = {}

def make_material_for_group(cand_key, gi, part):
    pk = (cand_key, gi)
    if pk in mat_pool: return mat_pool[pk]
    ar = part.arch
    if ar == 'rawtex':
        # Poly Haven 真实漫反射纹理（1024 足够手持第一人称近景清晰）+ 对应法线
        d_im = part.tex.convert('RGB').resize((1024,1024), Image.Resampling.LANCZOS) if part.tex is not None else s1_steel_tex.read().image
        d_tr = s1_alloc.add_texture(d_im, 34, 11, f'GNSJ_{cand_key}_{gi}_Albedo')
        if part.norm_tex is not None:
            n_im = part.norm_tex.convert('RGB').resize((1024,1024), Image.Resampling.LANCZOS)
            n_tr = s1_alloc.add_texture(n_im, 34, 11, f'GNSJ_{cand_key}_{gi}_Norm')
        else:
            n_tr = s1_steel_norm
        mr = s1_alloc.add_material(tmpl_mat_metal, f'GNSJ_{cand_key}_{gi}_Mat',
                                   tex_pp={'_MainTex': (d_tr, (1.0,1.0)), '_MainTexBump': (n_tr, (1.0,1.0))},
                                   float_vals={'_Glossiness': 0.45, '_Smoothness': 0.45, '_BumpScale': 1.0},
                                   color_vals={'_Color': (1,1,1,1), '_SpecColor': (0.38,0.39,0.4,1)})
    elif ar == 'wood':
        # 材质共享已建好的 wood Texture2D
        mr = s1_alloc.add_material(tmpl_mat_wood, f'GNSJ_{cand_key}_{gi}_WoodMat',
                                   tex_pp={'_MainTex': (s1_wood_tex, (1.0,1.0)), '_MainTexBump': (s1_wood_norm, (1.0,1.0))},
                                   float_vals={'_BumpScale': 1.0},
                                   color_vals={'_Color': (1,1,1,1)})
    elif ar == 'silver':
        mr = s1_alloc.add_material(tmpl_mat_metal, f'GNSJ_{cand_key}_{gi}_SilverMat',
                                   tex_pp={'_MainTex': (s1_silver_tex, (1.0,1.0)), '_MainTexBump': (s1_silver_norm, (1.0,1.0))},
                                   float_vals={'_Glossiness': 0.58, '_Smoothness': 0.58, '_BumpScale': 1.0},
                                   color_vals={'_Color': (1,1,1,1), '_SpecColor': (0.52,0.53,0.55,1)})
    elif ar == 'brass':
        b_alb = make_tinted_tex(load_pbr('Metal011','_Color.jpg'), (0.70,0.50,0.17), contrast=0.3, size=512)
        b_tr = s1_alloc.add_texture(b_alb, 34, 9, f'GNSJ_Brass_Albedo')
        mr = s1_alloc.add_material(tmpl_mat_metal, f'GNSJ_{cand_key}_{gi}_BrassMat',
                                   tex_pp={'_MainTex': (b_tr, (1.0,1.0)), '_MainTexBump': (s1_silver_norm, (1.0,1.0))},
                                   float_vals={'_Glossiness': 0.55, '_Smoothness': 0.55, '_BumpScale': 1.0},
                                   color_vals={'_Color': (1,1,1,1), '_SpecColor': (0.5,0.45,0.3,1)})
    elif ar in ('olive','olive_dark'):
        mr = s1_alloc.add_material(tmpl_mat_metal, f'GNSJ_{cand_key}_{gi}_{ar}Mat',
                                   tex_pp={'_MainTex': (s1_olive_tex, (1.0,1.0)), '_MainTexBump': (s1_olive_norm, (1.0,1.0))},
                                   float_vals={'_Glossiness': 0.36, '_Smoothness': 0.36, '_BumpScale': 1.0},
                                   color_vals={'_Color': (1,1,1,1) if ar=='olive' else (0.78,0.80,0.76,1), '_SpecColor': (0.32,0.34,0.30,1)})
    elif ar == 'glass':
        mr = s1_alloc.add_material(tmpl_mat_metal, f'GNSJ_{cand_key}_{gi}_GlassMat',
                                   tex_pp={'_MainTexBump': (s1_silver_norm, (1.0,1.0))},
                                   float_vals={'_Glossiness': 0.75, '_Smoothness': 0.75, '_BumpScale': 0.5},
                                   color_vals={'_Color': (0.06,0.10,0.16,1), '_SpecColor': (0.6,0.7,0.8,1)})
    else:
        # darksteel / steel 等默认钢材
        mr = s1_alloc.add_material(tmpl_mat_metal, f'GNSJ_{cand_key}_{gi}_{ar}Mat',
                                   tex_pp={'_MainTex': (s1_steel_tex, (1.0,1.0)), '_MainTexBump': (s1_steel_norm, (1.0,1.0))},
                                   float_vals={'_Glossiness': 0.46, '_Smoothness': 0.46, '_BumpScale': 1.0},
                                   color_vals={'_Color': (1,1,1,1) if ar!='steel' else (1.18,1.18,1.2,1), '_SpecColor': (0.38,0.39,0.40,1)})
    mat_pool[pk] = mr
    return mr

MESH_T_REF = [None]
def build_unity_mesh_from_parts(mesh_name, fitted_parts):
    if MESH_T_REF[0] is None:
        for pid, o in s1_sf.objects.items():
            if o.type.name == 'Mesh' and o.read().m_Name == 'Holder':
                tt0 = o.read_typetree()
                if not tt0.get('m_BindPose') and len(tt0.get('m_SubMeshes',[])) >= 1:
                    MESH_T_REF[0] = (o, tt0['m_SubMeshes'][0]); break
    assert MESH_T_REF[0] is not None, 'Mesh template Holder not found'
    m_tmpl, mm_sub_tmpl = MESH_T_REF[0]
    """fitted_parts: list of finalized Part (self-contained verts/faces), length = submesh count G. Returns new Mesh ObjectReader."""
    submesh_dicts = []
    idx_all = []
    first_vertex = 0
    total_indices = 0
    V_parts = []; N_parts = []; UV_parts = []; T_parts = []
    voff = 0
    for p in fitted_parts:
        V = np.asarray(p.verts, dtype=np.float64)
        F = np.asarray(p.faces, dtype=np.int64)
        assert len(V) > 0 and len(F) > 0
        N = np.asarray(p.normals, dtype=np.float64) if p.normals is not None else np.zeros_like(V)
        # 确保法线单位化
        nl = np.linalg.norm(N, axis=1, keepdims=True); nl[nl<1e-12] = 1.0; N = N/nl
        UV = np.asarray(p.uvs, dtype=np.float64) if p.uvs is not None else np.zeros((len(V),2))
        TW = getattr(p, 'tangents', None)
        if TW is None or len(TW) != len(V):
            # 简单切线兜底
            TW = np.tile(np.array([0.0,0.0,1.0,1.0]), (len(V),1))
        TW = np.asarray(TW, dtype=np.float64)
        assert len(V) + voff < 65535, f'Mesh vertex count exceeds 16-bit index limit ({len(V)+voff})'

        fg = F + voff
        flat_idx = fg.reshape(-1).tolist()
        # 过滤重复顶点退化三角形
        f_clean = []
        for i in range(0, len(flat_idx), 3):
            a,b,c = flat_idx[i],flat_idx[i+1],flat_idx[i+2]
            if a!=b and b!=c and a!=c:
                f_clean.extend((a,b,c))
        first_byte = len(idx_all) * 2
        idx_all.extend(f_clean)
        index_count = len(f_clean)

        mn = V.min(0); mx = V.max(0)
        ctr = (mn+mx)*0.5; ext = (mx-mn)*0.5
        sub_d = dict(mm_sub_tmpl)
        sub_d.update({
            'firstByte': int(first_byte), 'indexCount': int(index_count), 'topology': 0,
            'baseVertex': 0, 'firstVertex': int(voff), 'vertexCount': int(len(V)),
            'localAABB': {'m_Center': {'x': float(ctr[0]), 'y': float(ctr[1]), 'z': float(ctr[2])},
                          'm_Extent': {'x': max(float(ext[0]),1e-6), 'y': max(float(ext[1]),1e-6), 'z': max(float(ext[2]),1e-6)}}
        })
        submesh_dicts.append(sub_d)
        V_parts.append(V); N_parts.append(N); UV_parts.append(UV); T_parts.append(TW)
        voff += len(V)

    VA = np.vstack(V_parts); NA = np.vstack(N_parts); UVA = np.vstack(UV_parts); TA = np.vstack(T_parts)
    # 打包 stride=48: pos(3f) norm(3f) tan(4f) uv0(2f)
    n_v = len(VA)
    arr48 = np.zeros((n_v, 12), dtype=np.float32)
    arr48[:,0:3] = VA; arr48[:,3:6] = NA; arr48[:,6:10] = TA; arr48[:,10:12] = UVA
    data_bytes = arr48.tobytes()
    assert len(data_bytes) == n_v * 48

    nr = s1_alloc.clone(m_tmpl)
    mm = m_tmpl.read_typetree()
    chans = [dict(c) for c in mm['m_VertexData']['m_Channels']]
    dims = {0:3, 1:3, 2:4, 4:2}
    offs = {0:0, 1:12, 2:24, 4:40}
    for i, c in enumerate(chans):
        c['stream'] = 0; c['format'] = 0
        c['dimension'] = dims.get(i, 0)
        c['offset'] = offs.get(i, 0) if c['dimension'] > 0 else 0
    mm['m_VertexData'] = {'m_VertexCount': int(n_v), 'm_Channels': chans, 'm_DataSize': data_bytes}
    mm['m_IndexFormat'] = 0
    ib = struct_pack_u16(idx_all)
    if len(ib) % 4 != 0:
        ib += b'\x00' * (4 - len(ib) % 4)
    mm['m_IndexBuffer'] = list(ib)
    mm['m_SubMeshes'] = submesh_dicts
    mn_all = VA.min(0); mx_all = VA.max(0)
    c_all = (mn_all+mx_all)*0.5; e_all = (mx_all-mn_all)*0.5
    mm['m_LocalAABB'] = {'m_Center': {'x': float(c_all[0]),'y': float(c_all[1]),'z': float(c_all[2])},
                         'm_Extent': {'x': max(float(e_all[0]),1e-5),'y': max(float(e_all[1]),1e-5),'z': max(float(e_all[2]),1e-5)}}
    mm['m_Name'] = mesh_name
    mm['m_MeshCompression'] = 0
    mm['m_IsReadable'] = True
    mm['m_KeepVertices'] = True
    mm['m_KeepIndices'] = True
    mm['m_StreamData'] = {'offset': 0, 'size': 0, 'path': ''}
    mm['m_BakedConvexCollisionMesh'] = [] if isinstance(mm.get('m_BakedConvexCollisionMesh'), list) else b''
    mm['m_BakedTriangleCollisionMesh'] = [] if isinstance(mm.get('m_BakedTriangleCollisionMesh'), list) else b''
    nr.save_typetree(mm)
    report['new_mesh_count'] += 1
    return nr, [len(f) for f in (np.vstack([p.faces for p in [fp]]) for fp in [])]  # dummy 2nd not used

def struct_pack_u16(vals):
    import struct as _st
    return _st.pack('<' + 'H'*len(vals), *vals)

# 遍历 prefab 子树收集非蒙皮 MeshRenderer（含其父链 TRS 用于算 rootMin/rootMax 局部空间位置）
from prefab_meshes import quat_mat
def collect_prefab_renderers(root_go_key):
    fn, gp = root_go_key
    root_tk = pi.tr_of_go[(fn, gp)]
    stack = [root_tk]
    items = []
    while stack:
        cur = stack.pop()
        stack.extend(pi.children.get(cur, []))
        d = pi.tr_tt[cur]
        cgp = d['m_GameObject']['m_PathID']
        go = pi.by_file[cur[0]].get(cgp)
        if go is None: continue
        gtt = go.read_typetree()
        # 不碰根自身已有组件（若有）？根上通常只有 Transform+脚本；若根有 MeshRenderer 也列入非手部判断
        mf_c = mr_c = None; has_smr = False
        for cp in gtt['m_Component']:
            ptr = cp['component'] if isinstance(cp, dict) else cp['component']
            co = pi.resolve(cur[0], ptr['m_FileID'], ptr['m_PathID'])
            if co is None: continue
            if co.type.name == 'MeshFilter': mf_c = co
            elif co.type.name == 'MeshRenderer': mr_c = co
            elif co.type.name == 'SkinnedMeshRenderer': has_smr = True
        if mf_c is not None and mr_c is not None and not has_smr:
            # 计算 local-to-root (不含根 TRS) 以把局部 AABB 变换到根空间
            chain = []; c2 = cur
            while c2 is not None and c2 != root_tk:
                chain.append(c2)
                dd = pi.tr_tt[c2]
                fo = pi.resolve(c2[0], dd['m_Father']['m_FileID'], dd['m_Father']['m_PathID']) if dd['m_Father']['m_PathID'] else None
                c2 = (fo.assets_file.name, fo.path_id) if fo is not None and fo.type.name == 'Transform' else None
            L = np.eye(4)
            for k in reversed(chain):
                dd = pi.tr_tt[k]
                L = L @ trs_mat(dd['m_LocalPosition'], dd['m_LocalScale'], dd['m_LocalRotation'])
            mft = mf_c.read_typetree()
            mo = pi.resolve(cur[0], mft['m_Mesh']['m_FileID'], mft['m_Mesh']['m_PathID'])
            if mo is None: continue
            md = mo.read()
            aabb = md.m_LocalAABB
            lo = np.array([aabb.m_Center.x-aabb.m_Extent.x, aabb.m_Center.y-aabb.m_Extent.y, aabb.m_Center.z-aabb.m_Extent.z, 1.0])
            hi = np.array([aabb.m_Center.x+aabb.m_Extent.x, aabb.m_Center.y+aabb.m_Extent.y, aabb.m_Center.z+aabb.m_Extent.z, 1.0])
            corners = np.array([[x,y,z,1.0] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
            tc = (L @ corners.T).T[:,:3]
            rmn = tc.min(0); rmx = tc.max(0)
            mats = []
            for mrp in mr_c.read_typetree().get('m_Materials',[]):
                mm_obj = pi.resolve(cur[0], mrp['m_FileID'], mrp['m_PathID'])
                mats.append(mm_obj.read().m_Name if mm_obj else '')
            gname = gtt['m_Name']
            is_hand = ('hand' in gname.lower()) or any('poly solider' in m.lower() for m in mats)
            # 只处理与根在同一个 SerializedFile（sharedassets1.assets）的渲染器
            in_s1 = (cur[0] == 'sharedassets1.assets' and go.assets_file.name == 'sharedassets1.assets' and mr_c.assets_file.name == 'sharedassets1.assets')
            items.append({
                'go_name': gname, 'is_hand': is_hand, 'rmn': rmn, 'rmx': rmx,
                'size': rmx - rmn, 'mats': mats,
                'mr_key': (mr_c.assets_file.name, mr_c.path_id), 'mr_obj': mr_c,
                'in_s1': in_s1, 'layer': gtt.get('m_Layer', 0),
                'go_key': (cur[0], cgp),
            })
    return root_tk, items

def add_visual_child_and_disable_old(root_tk, root_go_key, items, mesh_name, fitted_parts, cand_key, keep_bipod=False):
    fn_root, go_pid_root = root_go_key
    # 1) 生成共享材质（按组下标与顺序一一对应）
    mat_pp_list = []
    for gi, p in enumerate(fitted_parts):
        mr = make_material_for_group(cand_key, gi, p)
        mat_pp_list.append({'m_FileID': 0, 'm_PathID': mr.path_id})

    # 2) 构建合并网格
    new_mesh_r, _ = build_unity_mesh_from_parts(mesh_name + '_Mesh', fitted_parts)

    # 3) 新建子 GameObject + Transform + MeshFilter + MeshRenderer，挂到 root Transform 下
    main_layer = max(items, key=lambda it: float(np.max(it['size'])))['layer'] if items else 13
    for it in items:
        if not it['is_hand'] and it['go_name'].lower() in ('body','kar98','weaponbody','panzerfaust body'):
            main_layer = it['layer']; break

    new_go = s1_alloc.clone(tmpl_go)
    new_tr = s1_alloc.clone(tmpl_tr)
    new_mf = s1_alloc.clone(tmpl_mf)
    new_mr = s1_alloc.clone(tmpl_mr)

    got = new_go.read_typetree()
    got['m_Name'] = 'GNSJ_BeautyVisual'
    got['m_Layer'] = int(main_layer)
    got['m_IsActive'] = True
    got['m_Component'] = [{'component': {'m_FileID':0, 'm_PathID': r.path_id}} for r in (new_tr, new_mf, new_mr)]
    save_tree(new_go, got)

    trt = new_tr.read_typetree()
    trt['m_GameObject'] = {'m_FileID':0, 'm_PathID': new_go.path_id}
    trt['m_LocalPosition'] = {'x':0.0,'y':0.0,'z':0.0}
    trt['m_LocalScale'] = {'x':1.0,'y':1.0,'z':1.0}
    trt['m_LocalRotation'] = {'x':0.0,'y':0.0,'z':0.0,'w':1.0}
    trt['m_Children'] = []
    trt['m_Father'] = {'m_FileID':0, 'm_PathID': root_tk[1] if isinstance(root_tk, tuple) else 0}
    # root_tk from collect_prefab_renderers is key tuple (file, pid); ensure father same file s1
    root_tr_pid = root_tk[1] if isinstance(root_tk, tuple) else root_tk
    trt['m_Father'] = {'m_FileID':0, 'm_PathID': root_tr_pid}
    save_tree(new_tr, trt)

    mft = new_mf.read_typetree()
    mft['m_GameObject'] = {'m_FileID':0, 'm_PathID': new_go.path_id}
    mft['m_Mesh'] = {'m_FileID':0, 'm_PathID': new_mesh_r.path_id}
    save_tree(new_mf, mft)

    mrt = new_mr.read_typetree()
    mrt['m_GameObject'] = {'m_FileID':0, 'm_PathID': new_go.path_id}
    mrt['m_Materials'] = mat_pp_list
    mrt['m_Enabled'] = True
    save_tree(new_mr, mrt)

    # 将新 Transform 加入根 Transform 的 m_Children（根 Transform 在 sharedassets1.assets，m_FileID=0）
    root_tr_obj = s1_sf.objects[root_tr_pid]
    rtt = root_tr_obj.read_typetree()
    # 避免重复添加（管线幂等从干净底包读取，此处只加一次）
    rtt['m_Children'].append({'m_FileID':0, 'm_PathID': new_tr.path_id})
    save_tree(root_tr_obj, rtt)

    # 4) 禁用原非手部渲染器（保留手部和可选两脚架），绝不改 GameObject 激活状态或删组件！
    disabled = 0
    for it in items:
        if it['is_hand']: continue
        if keep_bipod and ('bipod' in it['go_name'].lower()): continue
        if not it['in_s1']: continue
        mro = it['mr_obj']
        mrt_old = mro.read_typetree()
        mrt_old['m_Enabled'] = False
        save_tree(mro, mrt_old)
        disabled += 1

    report['new_go_count'] += 1
    report['injected_models'].append({
        'prefab': mesh_name, 'root_go_key': [fn_root, go_pid_root],
        'visual_go_key': ['sharedassets1.assets', new_go.path_id],
        'visual_mesh_key': ['sharedassets1.assets', new_mesh_r.path_id],
        'submesh_count': len(mat_pp_list), 'material_pids': [x['m_PathID'] for x in mat_pp_list],
        'disabled_old_renderers': disabled, 'kept_hands': sum(1 for x in items if x['is_hand']),
    })

FAMILY_PLAN_FINAL = dict(FAMILY_PLAN)
FAMILY_PLAN_FINAL['BAR_1918A2'] = {'cand': 'lpw_stg44', 'keep_bipod': True}

def original_muzzle_tip_center(root_tk, items, rmx_z):
    """Collect root-space vertices from non-hand MeshFilters in the front 3% Z slice and return mean (x,y)."""
    Lz_hint = 1.0
    pts_list = []
    # build map go_key -> L
    for it in items:
        if it['is_hand']: continue
        fn, gp = it['go_key']
        cur_tr = pi.tr_of_go.get((fn, gp))
        chain = []; c2 = cur_tr
        while c2 is not None and c2 != root_tk:
            chain.append(c2)
            dd = pi.tr_tt[c2]
            fo = pi.resolve(c2[0], dd['m_Father']['m_FileID'], dd['m_Father']['m_PathID']) if dd['m_Father']['m_PathID'] else None
            c2 = (fo.assets_file.name, fo.path_id) if fo is not None and fo.type.name == 'Transform' else None
        L = np.eye(4)
        for k in reversed(chain):
            dd = pi.tr_tt[k]
            L = L @ trs_mat(dd['m_LocalPosition'], dd['m_LocalScale'], dd['m_LocalRotation'])
        go = pi.by_file[fn][gp].read_typetree()
        for cp in go['m_Component']:
            ptr = cp['component']
            co = pi.resolve(fn, ptr['m_FileID'], ptr['m_PathID'])
            if co is not None and co.type.name == 'MeshFilter':
                mft = co.read_typetree()
                mo = pi.resolve(fn, mft['m_Mesh']['m_FileID'], mft['m_Mesh']['m_PathID'])
                mh = MeshHandler(mo.read()); mh.process()
                V = np.array(mh.m_Vertices, dtype=np.float64)
                Vw = (np.c_[V, np.ones(len(V))] @ L.T)[:,:3]
                pts_list.append(Vw)
    allV = np.vstack(pts_list)
    zmin_all, zmax_all = allV[:,2].min(), allV[:,2].max()
    Lz = max(zmax_all - zmin_all, 1e-9)
    sl = allV[allV[:,2] >= zmax_all - 0.03*Lz]
    if len(sl) == 0: sl = allV
    return float(np.mean(sl[:,0])), float(np.mean(sl[:,1]))

print('Applying gun family visual swaps ...', flush=True)
for fam, cfg in FAMILY_PLAN_FINAL.items():
    ck = cfg['cand']
    fp = cand_cache[ck][0]
    for suffix in ('_Prefab','_Prop'):
        pname = fam + suffix
        if pname not in roots:
            print(f'  skip {pname} (not root prefab)', flush=True)
            continue
        fn, gp, tk = roots[pname][0]
        root_tk, items = collect_prefab_renderers((fn, gp))
        nh = [it for it in items if not it['is_hand']]
        maxsz = max(float(np.max(it['size'])) for it in nh)
        big = [it for it in nh if float(np.max(it['size'])) >= 0.2*maxsz]
        rmn = np.min([it['rmn'] for it in big], axis=0)
        rmx = np.max([it['rmx'] for it in big], axis=0)
        bx, by = original_muzzle_tip_center(root_tk, items, float(rmx[2]))
        fitted = fit_parts_to_root_gun(fp, float(rmn[2]), float(rmx[2]), bx, by)
        add_visual_child_and_disable_old(root_tk, (fn, gp), items, f'GNSJ_{fam}{suffix}', fitted, f'{ck}_{suffix}', keep_bipod=cfg.get('keep_bipod', False))
        print(f'  swapped {pname:24s} cand={ck:16s} groups={len(fitted)} mainXY=({bx:.5f},{by:.5f}) disabledRenderers -> ok', flush=True)

# 手榴弹：单根节点，全部非手部件为弹体
gren_specs = [('Grenade_M24', 'ph_stick_m24', True), ('Grenade_MK2', 'mk2_olive', True)]
for gname, ck, head1 in gren_specs:
    fn, gp, tk = roots[gname][0]
    root_tk, items = collect_prefab_renderers((fn, gp))
    nh = [it for it in items if not it['is_hand']]
    rmn = np.min([it['rmn'] for it in nh], axis=0); rmx = np.max([it['rmx'] for it in nh], axis=0)
    fp = cand_cache[ck][0]
    fitted = fit_grenade_y(fp, rmn, rmx, head_at_cz_one=head1)
    add_visual_child_and_disable_old(root_tk, (fn, gp), items, f'GNSJ_{gname}', fitted, f'{ck}_{gname}', keep_bipod=False)
    print(f'  swapped grenade {gname:18s} groups={len(fitted)}', flush=True)

# =====================================================================
# 8. 保存 LZ4HC Bundle（原始格式带 data_flag=195 LZ4HC）并输出报告
# =====================================================================
print('--- 8. Saving patched data.unity3d with LZ4HC ...', flush=True)
t0 = time.time()
flush_res_s_buffers()
saved_bytes = bf.save(packer='lz4hc')
open(OUT_BUNDLE, 'wb').write(saved_bytes)
print(f'Saved {OUT_BUNDLE}: {len(saved_bytes)/1048576:.2f} MB (orig 99.83 MB), took {time.time()-t0:.1f}s', flush=True)

# 输出美化资源版权与来源说明（放入 APK assets/）
credits_txt = """清道夫美化版 (com.gnsj.scavskin) - 第三方开源美术资源与许可证说明
================================================================
本包基于用户自用的功能世界清道夫 v1.0.6 (Polyfield 0.7.6, Unity 2022.3.62f3)，
仅替换/增强本地客户端美术显示资源（贴图、法线、材质、手持武器/手榴弹视觉模型、天空全景、
本地光照阴影画质设置），不修改网络同步、碰撞体、弹道、伤害或任何联机判定，纯抹杀功能保持 0 新增玩法 hook。

所有引入的第三方美术素材均来自 GitHub 上明确以 CC0 (Creative Commons Zero 1.0) 发布的仓库，
未使用任何商业游戏（CS / 使命召唤 / 战地 / 和平精英等）解包或盗提取资源。
感谢以下原作者与 GitHub 镜像整理者：

1. Poly Haven (https://polyhaven.com) —— 所有资源 CC0 1.0
   GitHub 镜像仓库 (zuujis-cc0, CC0-1.0, 含 MANIFEST.tsv 与校验脚本):
   - zuujis-cc0/polyhaven-models-weapons:
     * bolt_action_rifle_7_62 (栓动步枪 1K glTF + PBR 贴图)
     * service_pistol (手枪 1K glTF + PBR 贴图)
     * stick_grenade (木柄手榴弹 1K glTF + PBR 贴图)
   - zuujis-cc0/polyhaven-hdris-pure-skies:
     * kloofendal_48d_partly_cloudy_puresky (清晨多云蓝天 HDRI)
     * qwantani_sunrise_puresky (日出 HDRI)
     * kloofendal_overcast_puresky (午后阴天 HDRI)
     （转换为 2048x1024 LDR ETC 全景图用于替换原版三张天空贴图）

2. ambientCG (https://ambientcg.com) —— 所有材质贴图 CC0 1.0
   GitHub 镜像仓库 (zuujis-cc0/ambientcg-materials-*, CC0-1.0):
   Wood007, Metal016, Metal011, Metal025, MetalPlates001, Fabric013, Fabric021,
   Grass003, Ground007, Gravel012, Snow007A, Rock001, Concrete012, Planks015,
   WoodSiding010, WoodSiding012, RoofingTiles013D, Rust006, Bark007 等
   的 Color 与 NormalGL 贴图（用于地形、军服布料、沙袋、砖木、金属表面及法线细节精修）。

3. Quaternius (https://quaternius.com) —— CC0 1.0
   GitHub 仓库: zuujis-cc0/opengameart-quaternius-3d-art (CC0-1.0，源 OpenGameArt CC0 条目)
   使用包:
   - Ultimate Gun Pack (AssaultRifle_2, AssaultRifle_3, SubmachineGun_2, SubmachineGun_4, SubmachineGun_5, Pistol_2 等 OBJ)
   - GunPack Vol.1 (RocketLauncher.obj)
   - FPS Pack (Rifle.obj, SniperRifle.obj)

4. OpenGameArt 上以 CC0 发布的具体条目 (经 GitHub 镜像 zuujis-cc0 收录，仓库 README 明确 CC0):
   - low-poly-weapon-pack (来源仓库 zuujis-cc0/opengameart-3d-art-2): sniper.obj
   - low-poly-guns-0 / pack_de_armas_3d_0 (来源仓库 zuujis-cc0/opengameart-3d-art-10):
     kar98k.obj, STG-44.obj, RPG-7.obj
   - Soviet_Assault_Rifle (来源仓库 zuujis-cc0/opengameart-3d-art-18): Soviet_Assault_Rifle.obj
   - mk2-grenade (来源仓库 zuujis-cc0/opengameart-3d-art-5): mk2_grenade.glb

5. 程序化生成内容（本项目原创）:
   - 军服布料织纹法线、从图集亮度生成的切线凹凸法线、坦克迷彩重配色图案等。
"""
open(TEX_OUT_DIR + '/gnsj_beauty_credits.txt', 'w', encoding='utf-8').write(credits_txt)
open(TEX_OUT_DIR + '/beauty_report.json', 'w', encoding='utf-8').write(json.dumps(report, ensure_ascii=False, indent=1))
print('Report counts:', {k:(len(v) if isinstance(v,list) else v) for k,v in report.items()}, flush=True)
print('ALL PATCH DONE in', round(time.time()-t_start,1), 's', flush=True)
