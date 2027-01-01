#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Polyfield 1.0.8 全写实军事统一 bundle（基于官方原版 0.7.6 data.unity3d 干净构建）：
- 士兵：GitHub MIT 仓库 pengine_soldier 原生蒙皮权重 -> 22 根 mixamorig 骨骼真 SkinnedMesh 替换原 PolySoldier SMR，
  关闭同骨架重复头盔/背包 SMR 渲染（组件保留），原 UV 双 submesh 双材质，不新增任何 GameObject/Transform（零层级崩溃风险）。
- 人物配色：USA 橄榄绿作训迷彩感 / GER Feldgrau 原野灰蓝作训感（去胸前 SWAT 白字，保护皮肤），材质克隆原生 PolySolider 同 Shader。
- 场景：贴图/法线/天空/UI 底框素材均来自 GitHub（zuujis-cc0 ambientCG 镜像、zuujis-cc0 Poly Haven 天空镜像、GitHub Kenney CC0 UI 包）。
"""
import os, sys, math, json, time, copy, ntpath
import numpy as np
from PIL import Image
from scipy.ndimage import median_filter, gaussian_filter

sys.path.insert(0, '/root/gnsj_root/work')
from mesh_pack_lib import pack_vertex_data, matrix_to_typetree_dict, aabb_dict
from skinned_gltf import compute_tangents_simple

import UnityPy
from UnityPy.streams import EndianBinaryReader
from UnityPy.helpers import TypeTreeHelper
from UnityPy.enums import TextureFormat

# import hdr_to_sky_pil from repo beauty/hdr_io.py
sys.path.insert(0, '/root/work/repo/beauty')
from hdr_io import hdr_to_sky_pil

ROOT = '/root/gnsj_root'
SRC = ROOT + '/base076/data_orig076.unity3d'
OUT = ROOT + '/dist_v108/data_unity_v108_realistic.unity3d'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
PBR_DIR = ROOT + '/github_pbr'
SKY_DIR = ROOT + '/github_sky'
UI_DIR = ROOT + '/github_ui'
CAND_DIR = ROOT + '/cand_models/pengine_soldier'

GAME_BONES = ['mixamorig:Hips', 'mixamorig:Spine', 'mixamorig:Spine1', 'mixamorig:Spine2', 'mixamorig:Neck', 'mixamorig:Head', 'mixamorig:LeftShoulder', 'mixamorig:LeftArm', 'mixamorig:LeftForeArm', 'mixamorig:LeftHand', 'mixamorig:RightShoulder', 'mixamorig:RightArm', 'mixamorig:RightForeArm', 'mixamorig:RightHand', 'mixamorig:LeftUpLeg', 'mixamorig:LeftLeg', 'mixamorig:LeftFoot', 'mixamorig:LeftToeBase', 'mixamorig:RightUpLeg', 'mixamorig:RightLeg', 'mixamorig:RightFoot', 'mixamorig:RightToeBase']

t0 = time.time()
print('Loading official 0.7.6 bundle ...', flush=True)
env = UnityPy.load(SRC)
bf = env.file

def sync_reader(o):
    if o.data is not None:
        raw = o.data if isinstance(o.data, bytes) else bytes(o.data)
        o.data = raw
        o.byte_start = 0
        o.byte_size = len(raw)
        o.reader = EndianBinaryReader(raw, endian=o.reader.endian)

def read_tt(o):
    sync_reader(o)
    return o.read_typetree()

def save_tt(o, tree):
    o.save_typetree(tree)
    sync_reader(o)

def wrap_save(d):
    d.save()
    sync_reader(d.object_reader)

# .resS buffers
res_s_buf, res_s_end, res_s_flags = {}, {}, {}
for k, f in list(bf.files.items()):
    if k.endswith('.resS'):
        res_s_buf[k] = bytearray(bytes(f.bytes))
        res_s_end[k] = '>'
        res_s_flags[k] = getattr(f, 'flags', 0)

def flush_res_s():
    for k, buf in res_s_buf.items():
        raw = bytes(buf)
        nr = EndianBinaryReader(raw, endian='>')
        nr.flags = res_s_flags[k]
        assert nr.bytes == raw
        bf.files[k] = nr

def append_res_s(key, data_bytes):
    buf = res_s_buf[key]
    off = (len(buf) + 15) & ~15
    if off > len(buf):
        buf.extend(b'\x00' * (off - len(buf)))
    buf.extend(data_bytes)
    return off

sf_of = {o.assets_file.name: o.assets_file for o in env.objects}
tex_by_name, mat_by_name = {}, {}
for o in env.objects:
    if o.type.name == 'Texture2D':
        tex_by_name.setdefault(read_tt(o)['m_Name'], []).append(o)
    elif o.type.name == 'Material':
        mat_by_name.setdefault(read_tt(o)['m_Name'], []).append(o)
print('Textures:', sum(len(v) for v in tex_by_name.values()), 'Materials:', sum(len(v) for v in mat_by_name.values()), flush=True)

report = {'tex_replaced': [], 'soldier_smr_replaced': [], 'soldier_smr_hidden': [], 'mats_tuned': []}


def set_float_in_sp(sp, fk, fv):
    for idx, pair in enumerate(sp.get('m_Floats', [])):
        k = pair[0] if isinstance(pair, (tuple, list)) else pair.get('first')
        if k == fk:
            sp['m_Floats'][idx] = (k, float(fv)) if isinstance(pair, tuple) else {'first': k, 'second': float(fv)}
            return True
    return False


def write_tex(tr, pil_im, target_size=None, mipmap=True, aniso=4, label='', force_fmt=None):
    d = tr.read()
    orig_fmt = int(d.m_TextureFormat)
    use_fmt = force_fmt if force_fmt is not None else (orig_fmt if orig_fmt in (34, 47) else 34)
    sd0 = d.m_StreamData
    orig_sd_path = sd0.path if sd0 else ''
    orig_sd_off = int(sd0.offset) if sd0 else None
    orig_sd_size = int(sd0.size) if sd0 else None
    if target_size:
        w, h = int(target_size[0]), int(target_size[1])
    else:
        w, h = int(d.m_Width), int(d.m_Height)
    im = pil_im.convert('RGB') if use_fmt == 34 else pil_im.convert('RGBA')
    if im.size != (w, h):
        im = im.resize((w, h), Image.Resampling.LANCZOS)
    if mipmap:
        mc = int(math.floor(math.log2(max(w, h)))) + 1
    else:
        mc = 1
    d.set_image(im, use_fmt, mc)
    new_raw = bytes(d.image_data)
    fn = tr.assets_file.name
    rkey = ntpath.basename(orig_sd_path) if orig_sd_path else (fn + '.resS')
    if rkey not in res_s_buf:
        rkey = fn + '.resS'
    assert rkey in res_s_buf, f'resS {rkey} not found'
    buf = res_s_buf[rkey]
    if orig_sd_off is not None and orig_sd_size is not None and len(new_raw) <= orig_sd_size and orig_sd_off + orig_sd_size <= len(buf):
        buf[orig_sd_off:orig_sd_off + len(new_raw)] = new_raw
        used_off = orig_sd_off
    else:
        used_off = append_res_s(rkey, new_raw)
    if d.m_StreamData is None:
        raise RuntimeError('no streamdata on ' + str(read_tt(tr).get('m_Name')))
    d.m_StreamData.path = orig_sd_path or rkey
    d.m_StreamData.offset = int(used_off)
    d.m_StreamData.size = int(len(new_raw))
    d.image_data = b''
    d.m_TextureSettings.m_Aniso = int(aniso)
    d.m_TextureSettings.m_MipBias = 0.0
    wrap_save(d)
    report['tex_replaced'].append({'name': read_tt(tr)['m_Name'], 'size': [w, h], 'label': label})


class Alloc:
    def __init__(self, sf):
        self.sf = sf
        self._next = max(sf.objects.keys()) + 1
        self.tex34_t = None
        self.tex34_path = None
        for pid in sorted(sf.objects.keys()):
            o = sf.objects[pid]
            if o.type.name == 'Texture2D':
                tt = read_tt(o)
                sd = tt.get('m_StreamData') or {}
                if int(tt.get('m_TextureFormat', 0)) == 34 and tt.get('m_Width', 0) >= 64 and str(sd.get('path', '')).endswith('.resS'):
                    self.tex34_t = o
                    self.tex34_path = sd['path']
                    break
        assert self.tex34_t is not None

    def clone(self, tmpl):
        pid = self._next
        while pid in self.sf.objects:
            pid += 1
        self._next = pid + 1
        nr = copy.copy(tmpl)
        raw = tmpl.get_raw_data()
        nr.path_id = pid
        nr.set_raw_data(raw)
        nr.byte_start = 0
        nr.byte_size = len(raw)
        nr.reader = EndianBinaryReader(raw, endian=tmpl.reader.endian)
        self.sf.objects[pid] = nr
        self.sf.mark_changed()
        return pid, nr

    def add_tex(self, pil_im, fmt, name, mc=None, aniso=4, wrap_mode=0):
        pid, nr = self.clone(self.tex34_t)
        d = nr.read()
        im = pil_im.convert('RGB') if fmt == 34 else pil_im.convert('RGBA')
        if mc is None:
            mc = int(math.floor(math.log2(max(im.size)))) + 1
        d.set_image(im, fmt, int(mc))
        raw_d = bytes(d.image_data)
        d.m_Name = name
        ts = d.m_TextureSettings
        ts.m_FilterMode = 1; ts.m_Aniso = int(aniso); ts.m_MipBias = 0.0
        ts.m_WrapU = int(wrap_mode); ts.m_WrapV = int(wrap_mode); ts.m_WrapW = int(wrap_mode)
        rkey = ntpath.basename(self.tex34_path)
        self.write_new_tex(d, raw_d, rkey, self.tex34_path)
        wrap_save(d)
        return pid

    def write_new_tex(self, d, new_raw, rkey, path_str):
        used_off = append_res_s(rkey, new_raw)
        d.m_StreamData.path = path_str
        d.m_StreamData.offset = int(used_off)
        d.m_StreamData.size = int(len(new_raw))
        d.image_data = b''

    def add_material(self, tmpl_mat, name, main_tex_pid, bump_tex_pid=None, gloss=None, bump_scale=None, metal=None):
        pid, nr = self.clone(tmpl_mat)
        tt = read_tt(nr)
        tt['m_Name'] = name
        sp = tt['m_SavedProperties']
        for prop, tp in (('_MainTex', main_tex_pid), ('_MainTexBump', bump_tex_pid)):
            if tp is None:
                continue
            found = False
            for pair in sp['m_TexEnvs']:
                k = pair[0] if isinstance(pair, (tuple, list)) else pair.get('first')
                v = pair[1] if isinstance(pair, (tuple, list)) else pair.get('second')
                if k == prop:
                    v['m_Texture'] = {'m_FileID': 0, 'm_PathID': int(tp)}
                    v['m_Scale'] = {'x': 1.0, 'y': 1.0}; v['m_Offset'] = {'x': 0.0, 'y': 0.0}
                    found = True
                    break
            if not found:
                sp['m_TexEnvs'].append((prop, {'m_Texture': {'m_FileID': 0, 'm_PathID': int(tp)},
                                               'm_Scale': {'x': 1.0, 'y': 1.0}, 'm_Offset': {'x': 0.0, 'y': 0.0}}))
        if gloss is not None:
            set_float_in_sp(sp, '_Glossiness', gloss)
            set_float_in_sp(sp, '_Smoothness', gloss)
        if bump_scale is not None:
            set_float_in_sp(sp, '_BumpScale', bump_scale)
        if metal is not None:
            set_float_in_sp(sp, '_Metallic', metal)
        save_tt(nr, tt)
        return pid

    def add_mesh(self, m_name, body_geom, head_geom, smr_bone_tr_pids, smr_bone_names, mrel_map, tmpl_mesh_tt, tmpl_mesh_obj):
        """Builds ONE Mesh with 2 submeshes (body, head) using smr_bone_tr_pids order for m_BindPose & indices."""
        # map global GAME_BONES index -> smr bone index
        assert len(smr_bone_names) == 22 and set(smr_bone_names) == set(GAME_BONES), f'bone mismatch: {smr_bone_names}'
        gidx_to_smr = {g: smr_bone_names.index(GAME_BONES[g]) for g in range(22)}

        # merge body_geom (already merged part0+part1) + head_geom into one list
        gparts = []
        for g in (body_geom, head_geom):
            BI_local = np.vectorize(gidx_to_smr.get)(g['BW_idx']).astype(np.uint32)
            gparts.append(dict(V=g['V'], F=g['F'], N=g['N'], T=g['T'], UV=g['UV'], BI=BI_local, BW=g['BW_w'].astype(np.float32)))
        vd, subs, ib = pack_vertex_data(tmpl_mesh_tt['m_VertexData']['m_Channels'], gparts)
        mm = copy.deepcopy(tmpl_mesh_tt)
        mm['m_Name'] = m_name
        mm['m_VertexData'] = vd
        mm['m_SubMeshes'] = subs
        mm['m_IndexBuffer'] = list(ib)
        mm['m_IndexFormat'] = 0
        mm['m_MeshCompression'] = 0
        mm['m_IsReadable'] = True
        mm['m_StreamData'] = {'offset': 0, 'size': 0, 'path': ''}
        # bindposes in smr_bone_tr_pids order: inv(mrel[bone_tr_pid])
        bindposes = []
        for bp in smr_bone_tr_pids:
            M = mrel_map[bp]
            bindposes.append(matrix_to_typetree_dict(np.linalg.inv(M)))
        mm['m_BindPose'] = bindposes
        # overall AABB
        allV = np.vstack([body_geom['V'], head_geom['V']])
        mm['m_LocalAABB'] = aabb_dict(allV.min(0), allV.max(0))
        if isinstance(mm.get('m_BakedConvexCollisionMesh'), list):
            mm['m_BakedConvexCollisionMesh'] = []
        if isinstance(mm.get('m_BakedTriangleCollisionMesh'), list):
            mm['m_BakedTriangleCollisionMesh'] = []
        # clear bind-shape blendshape? keep m_Shapes from template (empty)
        pid, nr = self.clone(tmpl_mesh_obj)
        save_tt(nr, mm)
        return pid


# =====================================================================
# 1. SOLDIERS: recolor body texture (2 variants), skin head texture, build meshes
# =====================================================================
print('--- 1. Building true skinned soldiers from GitHub MIT pengine_soldier ---', flush=True)
npz = np.load(CAND_DIR + '/retargeted.npz')


def concat_geoms(p0, p1):
    off = len(p0['V'])
    F = np.vstack([p0['F'], p1['F'] + off])
    V = np.vstack([p0['V'], p1['V']])
    N = np.vstack([p0['N'], p1['N']])
    UV = np.vstack([p0['UV'], p1['UV']])
    BW_idx = np.vstack([p0['BW_idx'], p1['BW_idx']])
    BW_w = np.vstack([p0['BW_w'], p1['BW_w']])
    T = compute_tangents_simple(V, N, UV, F)
    return dict(V=V, F=F, N=N, UV=UV, T=T, BW_idx=BW_idx, BW_w=BW_w)


def part_from_npz(i):
    V = npz[f'{i}_V']; F = npz[f'{i}_F']; N = npz[f'{i}_N']; UV = npz[f'{i}_UV']
    T = compute_tangents_simple(V, N, UV, F)
    return dict(V=V, F=F, N=N, UV=UV, T=T, BW_idx=npz[f'{i}_BW_idx'], BW_w=npz[f'{i}_BW_w'])


body_geom = concat_geoms(part_from_npz(0), part_from_npz(1))
head_geom = part_from_npz(2)
print(f'body merged verts={len(body_geom["V"])} faces={len(body_geom["F"])}; head verts={len(head_geom["V"])} faces={len(head_geom["F"])}', flush=True)

body_src = Image.open(CAND_DIR + '/Soldier_Body_diffuse.png').convert('RGB')
if body_src.size != (1024, 1024):
    body_src = body_src.resize((1024, 1024), Image.Resampling.LANCZOS)
head_src = Image.open(CAND_DIR + '/Soldier_head_diffuse.png').convert('RGB')
if head_src.size != (1024, 1024):
    head_src = head_src.resize((1024, 1024), Image.Resampling.LANCZOS)
body_nrm_src = Image.open(CAND_DIR + '/Soldier_Body_normal.png').convert('RGB').resize((512, 512), Image.Resampling.LANCZOS)


def recolor_uniform(src_im, base_rgb, vest_mul=(1.0, 1.0, 1.0)):
    arr = np.asarray(src_im.convert('RGB'), np.float32)
    # 1. remove small bright SWAT text on dark vest via local median
    med = median_filter(arr, size=(11, 11, 1))
    bright_text = (arr.min(axis=2) > 135) & (med.max(axis=2) < 85)
    mask_t = gaussian_filter(bright_text.astype(np.float32), sigma=1.2)[:, :, None]
    arr2 = arr * (1.0 - 0.92 * mask_t) + med * (0.92 * mask_t)

    R, G, B = arr2[:, :, 0], arr2[:, :, 1], arr2[:, :, 2]
    lum = 0.299 * R + 0.587 * G + 0.114 * B
    # blue-grey fabric pixels
    blue = (B - R > 20.0) & (R < 175.0)
    blue_soft = gaussian_filter(blue.astype(np.float32), sigma=1.2)[:, :, None]
    # protect skin pixels just in case
    skin = (R > B * 1.25) & (R > 85.0)
    skin_soft = gaussian_filter(skin.astype(np.float32), sigma=1.0)[:, :, None]
    blue_soft = blue_soft * (1.0 - skin_soft)

    mean_l = float(lum[blue].mean()) if np.any(blue) else 100.0
    new_col = np.array(base_rgb, np.float32)[None, None, :] * (lum[:, :, None] / mean_l)
    new_col = np.clip(new_col, 0, 255)

    # dark gear vest slight tint for non-fabric
    dark_mask = ((lum < 70.0) & (~blue))[:, :, None].astype(np.float32)
    dark_target = np.clip(arr2 * np.array(vest_mul, np.float32)[None, None, :] + 3.0, 0, 255)

    out = arr2.copy()
    out = out * (1.0 - blue_soft) + new_col * blue_soft
    out = out * (1.0 - dark_mask * 0.6) + dark_target * (dark_mask * 0.6)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')


body_usa_im = recolor_uniform(body_src, (86, 105, 56), vest_mul=(0.98, 1.02, 0.94))   # US olive drab uniform
body_ger_im = recolor_uniform(body_src, (88, 100, 96), vest_mul=(1.0, 1.0, 1.0))      # German Feldgrau field-grey

s1 = bf.files['sharedassets1.assets']
al_s1 = Alloc(s1)
tex_body_usa_pid = al_s1.add_tex(body_usa_im, 34, 'GNSJ_Uniform_USA_Olive_Diffuse', mc=None, aniso=4)
tex_body_ger_pid = al_s1.add_tex(body_ger_im, 34, 'GNSJ_Uniform_GER_Feldgrau_Diffuse', mc=None, aniso=4)
tex_head_pid = al_s1.add_tex(head_src, 34, 'GNSJ_HeadSkin_Diffuse', mc=None, aniso=4)
tex_nrm_pid = al_s1.add_tex(body_nrm_src, 34, 'GNSJ_Uniform_Body_Normal', mc=None, aniso=4)

mat_tmpl = sf_of['sharedassets1.assets'].objects[13]
assert read_tt(mat_tmpl)['m_Name'] == 'PolySolider_Germany'
mat_body_usa_pid = al_s1.add_material(mat_tmpl, 'GNSJ_SkinnedMat_USA_Olive', tex_body_usa_pid, tex_nrm_pid, gloss=0.38, bump_scale=0.55, metal=0.0)
mat_body_ger_pid = al_s1.add_material(mat_tmpl, 'GNSJ_SkinnedMat_GER_Feldgrau', tex_body_ger_pid, tex_nrm_pid, gloss=0.38, bump_scale=0.55, metal=0.0)
mat_head_pid = al_s1.add_material(mat_tmpl, 'GNSJ_SkinnedMat_HeadSkin', tex_head_pid, None, gloss=0.40, bump_scale=0.0, metal=0.0)
print('Soldier materials & textures created in sharedassets1.assets', flush=True)

# Build per-SMR meshes & assign
level1_sf1_file_id = [i + 1 for i, e in enumerate(bf.files['level1'].externals) if ntpath.basename(e.path or '') == 'sharedassets1.assets'][0]
assert level1_sf1_file_id == 3

for fn in ('sharedassets1.assets', 'level1'):
    sf = bf.files[fn]
    mf_id = 0 if fn == 'sharedassets1.assets' else level1_sf1_file_id
    t_objs = {pid: o for pid, o in sf.objects.items() if o.type.name == 'Transform'}
    tmap = {pid: o.read_typetree() for pid, o in t_objs.items()}
    gmap_name = {pid: read_tt(o)['m_Name'] for pid, o in sf.objects.items() if o.type.name == 'GameObject'}
    tmap_name_by_tr = {pid: gmap_name.get(t['m_GameObject']['m_PathID'], '') for pid, t in tmap.items() if t['m_GameObject']['m_FileID'] == 0}

    def local_mat(t):
        M = np.eye(4)
        q = t['m_LocalRotation']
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
        pp = t['m_LocalPosition']
        M[:3, 3] = [pp['x'], pp['y'], pp['z']]
        return M

    # build mrel per variant root
    root_mrels = {}
    for rpid, nm in tmap_name_by_tr.items():
        if nm in ('PolySoldier_USA', 'PolySoldier_GER'):
            mrel = {rpid: np.eye(4)}
            stack = [rpid]
            while stack:
                p_ = stack.pop()
                for ch in tmap[p_]['m_Children']:
                    cp = ch['m_PathID'] if ch['m_FileID'] == 0 else 0
                    if cp in tmap and tmap[cp]['m_Father']['m_FileID'] == 0 and tmap[cp]['m_Father']['m_PathID'] == p_ and cp not in mrel:
                        mrel[cp] = mrel[p_] @ local_mat(tmap[cp])
                        stack.append(cp)
            root_mrels[nm] = (rpid, mrel)

    tmpl_mesh_o = sf.objects[339] if fn == 'sharedassets1.assets' else s1.objects[339]
    tmpl_mesh_tt = read_tt(s1.objects[339])

    for pid, o in list(sf.objects.items()):
        if o.type.name != 'SkinnedMeshRenderer':
            continue
        tt = read_tt(o)
        b0 = tt['m_Bones'][0]['m_PathID'] if tt['m_Bones'] and tt['m_Bones'][0]['m_FileID'] == 0 else None
        if b0 not in tmap:
            continue
        # find variant root by ancestor GameObject name
        cur = b0; vroot_name = None
        while cur and cur in tmap:
            nm = tmap_name_by_tr.get(cur, '')
            if nm.startswith('PolySoldier_') and nm in root_mrels:
                vroot_name = nm; break
            f = tmap[cur]['m_Father']
            cur = f['m_PathID'] if f['m_FileID'] == 0 and f['m_PathID'] else None
        if not vroot_name:
            continue
        gp = tt['m_GameObject']['m_PathID']
        go_name = gmap_name.get(gp, '')
        if go_name == 'PolySoldier':
            smr_bone_tr_pids = [b['m_PathID'] for b in tt['m_Bones']]
            variant = 'USA' if 'USA' in vroot_name else 'GER'
            mrel = root_mrels[vroot_name][1]
            m_name = f'GNSJ_SkinnedSoldier_{variant}_{fn[:5]}_Mesh'
            body_mat = mat_body_usa_pid if variant == 'USA' else mat_body_ger_pid
            smr_bone_names = [tmap_name_by_tr[bp] for bp in smr_bone_tr_pids]
            mesh_pid = al_s1.add_mesh(m_name, body_geom, head_geom, smr_bone_tr_pids, smr_bone_names, mrel, tmpl_mesh_tt, s1.objects[339])
            tt['m_Enabled'] = True
            tt['m_Mesh'] = {'m_FileID': int(mf_id), 'm_PathID': int(mesh_pid)}
            tt['m_Materials'] = [{'m_FileID': int(mf_id), 'm_PathID': int(body_mat)},
                                 {'m_FileID': int(mf_id), 'm_PathID': int(mat_head_pid)}]
            save_tt(o, tt)
            report['soldier_smr_replaced'].append({'file': fn, 'smr_pid': pid, 'variant': variant, 'mesh_pid': mesh_pid})
        else:
            tt['m_Enabled'] = False
            save_tt(o, tt)
            report['soldier_smr_hidden'].append({'file': fn, 'smr_pid': pid, 'go': go_name, 'variant_root': vroot_name})
print('Replaced body SMRs:', len(report['soldier_smr_replaced']), 'hidden extra SMRs:', len(report['soldier_smr_hidden']), flush=True)
assert len(report['soldier_smr_replaced']) == 4
assert len(report['soldier_smr_hidden']) == 8

import sys as _sys
if '--soldier-only' in _sys.argv:
    from UnityPy.helpers.MeshHelper import MeshHandler
    print('--- SOLDIER ONLY CHECK ---', flush=True)
    for r in report['soldier_smr_replaced']:
        fn, spid, mpid = r['file'], r['smr_pid'], r['mesh_pid']
        sfm = bf.files[fn]
        stt = read_tt(sfm.objects[spid])
        mt = read_tt(s1.objects[mpid])
        mh = MeshHandler(s1.objects[mpid].read())
        mh.process()
        nv = mt['m_VertexData']['m_VertexCount']
        nb = len(stt['m_Bones'])
        max_bi = max(max(bi) for bi in mh.m_BoneIndices) if mh.m_BoneIndices else -1
        wsum_min = min(sum(w) for w in mh.m_BoneWeights) if mh.m_BoneWeights else 0
        bp_n = len(mt['m_BindPose'])
        m_names = [tmap_name_by_tr.get(b['m_PathID'], '?') for b in stt['m_Bones']]
        assert stt['m_Enabled'] is True and len(stt['m_Materials']) == 2 and nb == 22 and bp_n == 22
        assert max_bi < 22 and abs(wsum_min - 1.0) < 1e-4 and len(mh.m_Vertices) == nv
        print(f"{fn} SMR {spid}: mesh '{mt['m_Name']}' nv={nv} bones={nb} maxBI={max_bi} wsum~1 ok, submesh0 idx={mt['m_SubMeshes'][0]['indexCount']}", flush=True)
    print('SOLDIER ONLY ALL CHECKS PASSED!', flush=True)
    _sys.exit(0)


# =====================================================================
# 2. Environment / buildings / armor / gun / sky textures (GitHub PBR unified palette)
# =====================================================================
print('--- 2. Applying GitHub CC0 PBR textures (unified military palette) ---', flush=True)


def pbr_img(aid, suf):
    p = f'{PBR_DIR}/{aid}/{aid}_1K-JPG_{suf}.jpg'
    return Image.open(p).convert('RGB') if os.path.exists(p) else None


def brighten(im, f):
    a = np.asarray(im.convert('RGB'), np.float32) * f
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')


def overlay_detail(base_im, detail_im, strength=0.2, sat_keep=0.88, bright=1.0):
    b = np.asarray(base_im.convert('RGB').resize((1024, 1024), Image.Resampling.LANCZOS), np.float32)
    d = np.asarray(detail_im.convert('RGB').resize((1024, 1024), Image.Resampling.LANCZOS), np.float32)
    dm = d.mean(axis=2, keepdims=True)
    delta = (d - dm) * strength + (dm - dm.mean()) * strength * 0.25
    out = b + delta
    # saturation control
    lum = (0.299*out[:,:,0] + 0.587*out[:,:,1] + 0.114*out[:,:,2])[:, :, None]
    out = lum + (out - lum) * sat_keep
    out = out * bright
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')


# Unified env color mapping using ONLY GitHub-downloaded IDs
env_color_aid = {
    'Ground_Gravel': 'Ground013',
    'Grass_dark': 'Grass003',
    'Sand_Dry_Soil': 'Ground007',
    'Terrain_Grass_02_a': 'Grass004',
    'ConcreteBare0440': 'Rock001',
    'ConcreteBare0356': 'Concrete012',
    'ConcreteBunker0260': 'Concrete012',
    'ConcreteBunkerDamaged0110': 'Concrete012',
    'ConcreteFloors0058': 'Concrete034',
    'ConcreteFloors0131': 'Concrete034',
    'BrickLargeBlocks0026': 'Bricks002',
    'BrickSmallBrown0255': 'Bricks014',
    'BrickSmallBrown0469': 'Bricks007',
    'BrickSmallBrown0471': 'Bricks014',
    'Wood_PlanksOld': 'Planks015',
    'WoodPlanksOld0273': 'Planks015',
    'WoodPlanksOld0292': 'Planks015',
    'WoodPlanksPainted0342': 'Wood007',
    'RoofingPlates0013': 'Metal032',
    'RooftilesCeramicOld0019': 'RoofingTiles013D',
    'RooftilesCeramicOld0099': 'RoofingTiles013D',
    'RooftilesWood0078': 'Planks015',
    'TexturesCom_BarkDecidious0217_1_M': 'Bark007',
    'metal_seamless_rust_by_jojo_ojoj': 'Metal025',
    'Metal_Rust_Hedgehog': 'Metal025',
    'dirty-steel-sheet-texture': 'Metal032',
    'Fence1': 'Planks015',
    'Fence2': 'Wood007',
    'Log_Fence': 'Bark007',
    'StoneGroutless0035': 'Rock030',
    'StoneMessy0070': 'Rock001',
    'StoneMessy0245': 'Rock030',
    'StoneRegular0300': 'Rock001',
    'TilesPlain0139': 'Concrete034',
    'TilesPlain0260': 'Concrete012',
    'TexturesCom_ConcreteBunker0162_1_seamless_S': 'Concrete012',
    'TexturesCom_FabricPlain0144_4_Desat': 'Fabric013',
    'TexturesCom_Snow0160_3_seamless_S': 'Snow007A',
}
color_cache = {}
for nm, aid in env_color_aid.items():
    im = pbr_img(aid, 'Color')
    if im is None:
        continue
    if aid == 'Concrete034':
        im = brighten(im, 0.74)   # bring bright white concrete down to ~136 warm grey to match Concrete012
    elif aid == 'Bricks002':
        im = brighten(im, 0.76)   # bring light brick down to weathered ~110 grey-brick
    elif aid == 'Grass004':
        im = brighten(im, 0.78)   # tone down bright lawn green toward natural olive grass
    elif aid == 'Wood007':
        # desaturate red-brown wood slightly toward weathered brown
        im = overlay_detail(im, pbr_img('Planks015', 'Color'), strength=0.22, sat_keep=0.78, bright=1.15)
    do_key = (aid, 'Color', nm)
    for tr in tex_by_name.get(nm, []):
        write_tex(tr, im, target_size=(1024, 1024), mipmap=True, aniso=4, label='env color 1K github')

# Replace original referenced normal textures (only existing normal slots, 512x512)
normal_map = {
    'TexturesCom_Ground_MudWet_1K_normal': 'Ground007',
    'Village_Desert_Normal': 'Concrete012',
    'metal_seamless_rust_by_jojo_ojoj_normal': 'Metal025',
    'Gun_Normal_Universal': 'Metal032',
}
for nname, aid in normal_map.items():
    nim = pbr_img(aid, 'NormalGL')
    if nim is not None:
        for tr in tex_by_name.get(nname, []):
            write_tex(tr, nim, target_size=(512, 512), mipmap=True, aniso=4, label='normal 512 github')

# Building atlases: preserve UV layout, subtle detail + unified desaturation
for bn, aid in [('Village1_Texture', 'Concrete012'), ('Village1_Texture2', 'Bricks014'), ('Village_Desert_Albedo', 'Ground054')]:
    det = pbr_img(aid, 'Color')
    for tr in tex_by_name.get(bn, []):
        orig_im = tr.read().image.convert('RGB')
        out_im = overlay_detail(orig_im, det if det is not None else orig_im, strength=0.16, sat_keep=0.84, bright=0.96) if det is not None else orig_im
        write_tex(tr, out_im, target_size=(1024, 1024), mipmap=True, aniso=4, label='building atlas unified 1K')

# Armor / tank textures: preserve camo UV layout, subtle metal plate detail & unified tone
for tn in ['Sherman_Albedo', 'Sherman_Albedo 1', 'Jadg_Skin_Default_bright', 'Sherman_Details', 'Sherman_Details 1', 'pantherg_track_diff', 'HigginsBoat']:
    if tn not in tex_by_name:
        continue
    det = pbr_img('MetalPlates001', 'Color')
    for tr in tex_by_name.get(tn, []):
        orig_im = tr.read().image.convert('RGB')
        out_im = overlay_detail(orig_im, det, strength=0.16, sat_keep=0.86, bright=0.94) if det is not None else orig_im
        write_tex(tr, out_im, target_size=(1024, 1024), mipmap=True, aniso=4, label='armor unified 1K')

# Legacy gun albedos: subtle gun steel detail, keep original size
for gn in ['Kar98k', 'LeeEnfield', 'LeeEnfieldMkIV', 'M1 Garand', 'M1915', 'M2 Browning', 'M3GreaseGun', 'MG34', 'MG42',
           'MosinNagant', 'MP40', 'PPSh41', 'Sten', 'STG 44', 'ThompsonM1A1', 'BAR1918A2', 'Bazooka', 'Panzerfaust', 'WaltherP38', 'Welrod', 'VG1_5']:
    if gn not in tex_by_name:
        continue
    det = pbr_img('Metal032', 'Color')
    for tr in tex_by_name.get(gn, []):
        orig_im = tr.read().image.convert('RGB')
        orig_sz = orig_im.size
        b = np.asarray(orig_im, np.float32)
        lum = (0.299*b[:,:,0] + 0.587*b[:,:,1] + 0.114*b[:,:,2])[:, :, None]
        b = lum + (b - lum) * 0.9
        im2 = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGB')
        out_im = overlay_detail(im2, det, strength=0.14, sat_keep=0.95, bright=1.0).resize(orig_sz, Image.Resampling.LANCZOS) if det is not None else orig_im
        write_tex(tr, out_im, target_size=None, mipmap=True, aniso=4, label='legacy gun detail')

# Skies: 3 GitHub Poly Haven HDRIs -> 2048x1024 LDR (mipmap=False for sky domes)
sky_list = [('morning_partly_cloudy', 'kloofendal_48d_partly_cloudy_puresky_2k.hdr', 0.36),
            ('sunrise_partly_cloudy', 'qwantani_sunrise_puresky_2k.hdr', 0.38),
            ('afternoon_overcast', 'kloofendal_overcast_puresky_2k.hdr', 0.44)]
for sn, hfile, exp in sky_list:
    hp = os.path.join(SKY_DIR, hfile)
    if not os.path.exists(hp):
        continue
    im, _ = hdr_to_sky_pil(hp, 2048, 1024, exp)
    for tr in tex_by_name.get(sn, []):
        write_tex(tr, im, target_size=(2048, 1024), mipmap=False, aniso=4, label='2K HDRI sky github')

print('Textures replaced count:', len(report['tex_replaced']), flush=True)

# =====================================================================
# 3. UI skins from GitHub Kenney (dark charcoal tactical panels only, no extra frames on icons)
# =====================================================================
print('--- 3. Applying GitHub Kenney UI panel skins (clean 9-slice dark charcoal) ---', flush=True)


def dark_kenney_panel(im, fill_rgb=(38, 46, 56), border_boost=1.0):
    """Preserve Kenney RGBA shape & border gradient, map light-grey fill into dark charcoal palette."""
    rgba = np.asarray(im.convert('RGBA'), np.float32)
    a = rgba[:, :, 3:4] / 255.0
    lum = (0.299*rgba[:,:,0] + 0.587*rgba[:,:,1] + 0.114*rgba[:,:,2])
    # normalize lum from [140..255] -> [fill_rgb .. brighter edge]
    t = np.clip((lum - 150.0) / 105.0, 0.0, 1.0)[:, :, None]
    f = np.array(fill_rgb, np.float32)[None, None, :]
    edge = np.array([fill_rgb[0]+32, fill_rgb[1]+34, fill_rgb[2]+36], np.float32)[None, None, :] * border_boost
    rgb = f + (edge - f) * t
    out = np.concatenate([np.clip(rgb, 0, 255), rgba[:, :, 3:4]], axis=2)
    return Image.fromarray(out.astype(np.uint8), 'RGBA')


kenney_panel_src = Image.open(os.path.join(UI_DIR, 'panel_grey_bolts_dark.png')).convert('RGBA')
kenney_btn_src = Image.open(os.path.join(UI_DIR, 'button_rectangle_flat.png')).convert('RGBA')
kp_dark = dark_kenney_panel(kenney_panel_src, fill_rgb=(34, 41, 50))
kb_dark = dark_kenney_panel(kenney_btn_src, fill_rgb=(42, 50, 60))

# Only touch clean background panel textures, preserve UI functionality and never draw extra rectangles on buttons
for un, src_pan in [('round Rect', kp_dark), ('Background', kp_dark), ('texture_menu', kp_dark), ('object_menu', kp_dark)]:
    for tr in tex_by_name.get(un, []):
        orig_tt = read_tt(tr)
        ow, oh = int(orig_tt['m_Width']), int(orig_tt['m_Height'])
        ofmt = int(orig_tt['m_TextureFormat'])
        # preserve RGBA if original format supports alpha (47 ETC2_RGBA8 or RGBA32 etc -> write_tex keeps fmt 47 else 34 converts RGB)
        im_use = src_pan.resize((ow, oh), Image.Resampling.LANCZOS)
        write_tex(tr, im_use, target_size=(ow, oh), mipmap=False, aniso=1, label='Kenney dark UI panel github', force_fmt=47)

# =====================================================================
# 4. Gentle PBR material tuning + clean postprocess (no grain, no noir)
# =====================================================================
print('--- 4. Material PBR & postprocess tuning ---', flush=True)
for mn, mrs in mat_by_name.items():
    low = mn.lower()
    if any(k in low for k in ('gun', 'weapon', 'metal', 'steel', 'tank', 'sherman', 'jadg', 'bazooka', 'panzerfaust')):
        metal, gloss = 0.45, 0.45
    else:
        continue
    for mr in mrs:
        tt = read_tt(mr)
        sp = tt.get('m_SavedProperties')
        if not sp:
            continue
        ch = False
        for fk, fv in (('_Metallic', metal), ('_Glossiness', gloss)):
            for idx, pair in enumerate(sp.get('m_Floats', [])):
                k = pair[0] if isinstance(pair, (tuple, list)) else pair.get('first')
                if k == fk:
                    sp['m_Floats'][idx] = (k, float(fv)) if isinstance(pair, tuple) else {'first': k, 'second': float(fv)}
                    ch = True
                    break
        if ch:
            save_tt(mr, tt)
            report['mats_tuned'].append(mn)

for mr in mat_by_name.get('CustomPostProcessing', []):
    tt = read_tt(mr); sp = tt['m_SavedProperties']
    set_float_in_sp(sp, '_GrainIntensity', 0.0)
    set_float_in_sp(sp, '_GlobalCamGrayscale', 0.0)
    save_tt(mr, tt)
for mr in mat_by_name.get('Sky_Custom', []):
    tt = read_tt(mr); sp = tt['m_SavedProperties']
    set_float_in_sp(sp, '_SkyFogAmount', 0.02)
    save_tt(mr, tt)

# Save bundle (LZ4HC via packer='original', source official uses data_flag 195 block_info_flag 3)
print('--- 5. Flushing .resS and saving LZ4HC bundle ...', flush=True)
flush_res_s()
saved = bf.save(packer='original')
open(OUT, 'wb').write(saved)
report['bundle_size'] = len(saved)
report['elapsed_sec'] = round(time.time() - t0, 1)
json.dump(report, open(os.path.join(os.path.dirname(OUT), 'v108_bundle_report.json'), 'w'), ensure_ascii=False, indent=1)
print(f'SAVED {OUT}: {len(saved)/1048576:.2f} MiB in {report["elapsed_sec"]}s', flush=True)
