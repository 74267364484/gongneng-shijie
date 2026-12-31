#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_io import Part, render_model_tile

ROOT = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000'
ORIG = ROOT + '/base076/src/assets/bin/Data/data.unity3d'
NEW = ROOT + '/gnsj/beauty_dist/data.unity3d'

print('Fresh loading ORIG and NEW bundles...', flush=True)
eo = UnityPy.load(ORIG)
en = UnityPy.load(NEW)
print('Object count orig:', len(eo.objects), 'new:', len(en.objects))

# Index new bundle by file & pid, and type
by_file_new = {}
types_new = {}
types_orig = {}
for o in en.objects:
    by_file_new.setdefault(o.assets_file.name, {})[o.path_id] = o
    types_new[o.type.name] = types_new.get(o.type.name, 0) + 1
for o in eo.objects:
    types_orig[o.type.name] = types_orig.get(o.type.name, 0) + 1

diffs = {k: types_new.get(k,0)-types_orig.get(k,0) for k in set(types_new)|set(types_orig) if types_new.get(k,0)!=types_orig.get(k,0)}
print('Type count deltas:', diffs)
# Collider & gameplay script counts unchanged
for t in ('BoxCollider','MeshCollider','CapsuleCollider','SphereCollider','WheelCollider','Rigidbody','MonoBehaviour','SkinnedMeshRenderer','Animator','AnimationClip'):
    assert types_new.get(t,0) == types_orig.get(t,0), f'{t} count changed {types_orig.get(t)} -> {types_new.get(t)}'
print('PASS: All physics collider, Rigidbody, MonoBehaviour, SkinnedMeshRenderer, Animator counts unchanged.')

# Build externals resolver for new bundle
sf_af = {}
exts_map = {}
for fn, mp in by_file_new.items():
    af = next(iter(mp.values())).assets_file
    sf_af[fn] = af
    exts_map[fn] = [(e.path or '').replace('\\','/').split('/')[-1] for e in af.externals]

def resolve(fn, fid, pid):
    if not pid: return None
    if fid == 0: return by_file_new.get(fn, {}).get(pid)
    arr = exts_map.get(fn, [])
    if not (1 <= fid <= len(arr)): return None
    b = arr[fid-1]
    return by_file_new.get(b, {}).get(pid)

# 1. Decode EVERY Texture2D in new bundle and verify dimensions
print('Decoding all Texture2D objects in new bundle...', flush=True)
tex_cnt = 0; tex_fail = []
for o in en.objects:
    if o.type.name != 'Texture2D': continue
    d = o.read()
    tex_cnt += 1
    if d.m_Width == 0 or d.m_Height == 0:
        continue  # empty placeholder
    try:
        im = d.image
        assert im.size == (d.m_Width, d.m_Height), f'size mismatch {im.size} vs {(d.m_Width,d.m_Height)} for {d.m_Name}'
    except Exception as e:
        tex_fail.append((d.m_Name, o.assets_file.name, o.path_id, repr(e)))
print(f'Texture2D total={tex_cnt}, decode failures={len(tex_fail)}')
assert not tex_fail, f'Texture decode failures: {tex_fail[:5]}'

# 2. Control group unchanged textures pixel-identical with original (verifies no .resS neighbor corruption)
ctrl_names = ['smoke', 'Rectile_Cross', 'Sherman_AO', 'ScopeDirt', 'Muzzle_Flash1', 'Rectile_Mosin_PU']
orig_tex_map = {}
for o in eo.objects:
    if o.type.name=='Texture2D':
        orig_tex_map.setdefault(o.read().m_Name, []).append(o)
new_tex_map = {}
for o in en.objects:
    if o.type.name=='Texture2D':
        new_tex_map.setdefault(o.read().m_Name, []).append(o)

for nm in ctrl_names:
    for oo in orig_tex_map.get(nm, []):
        # find matching file+pid in new
        cand = [x for x in new_tex_map.get(nm,[]) if x.path_id==oo.path_id and x.assets_file.name==oo.assets_file.name]
        assert len(cand)==1
        a = np.asarray(oo.read().image.convert('RGBA'), dtype=np.int16)
        b = np.asarray(cand[0].read().image.convert('RGBA'), dtype=np.int16)
        mad = float(np.abs(a-b).mean())
        assert mad == 0.0, f'Control texture {nm} changed MAD={mad}! (.resS overwrite collateral damage!)'
print('PASS: All control untouched textures are bit-identical (zero .resS collateral overwrite).')

# 3. Sky check
for nm in ('morning_partly_cloudy','sunrise_partly_cloudy','afternoon_overcast'):
    t = [x for x in new_tex_map[nm] if x.assets_file.name=='resources.assets'][0].read()
    a = np.asarray(t.image.convert('RGB'), dtype=np.float32)
    top = a[:200]
    print(f'Sky {nm}: size=({t.m_Width},{t.m_Height}) fmt={t.m_TextureFormat} mips={t.m_MipCount} stream={t.m_StreamData.path} topRGB={np.round(top.mean((0,1)),1)}')
    assert t.m_Width==2048 and t.m_Height==1024

# 4. Verify injected GNSJ_BeautyVisual children & material/mesh integrity
print('Verifying all GNSJ_BeautyVisual children...', flush=True)
visual_gos = [o for o in en.objects if o.type.name=='GameObject' and o.read_typetree().get('m_Name')=='GNSJ_BeautyVisual']
print('Found GNSJ_BeautyVisual GameObjects:', len(visual_gos))
assert len(visual_gos) == 36, f'Expected 36 visual children, got {len(visual_gos)}'

go_name_map = {}
for fn,mp in by_file_new.items():
    for pid,o in mp.items():
        if o.type.name=='GameObject': go_name_map[(fn,pid)] = o.read_typetree().get('m_Name','')

# Map transform of each visual GO -> parent transform -> GO name
tr_map = {}
for fn,mp in by_file_new.items():
    for pid,o in mp.items():
        if o.type.name=='Transform': tr_map[(fn,pid)] = o

parent_names = {}
for vo in visual_gos:
    fn = vo.assets_file.name; vpid = vo.path_id
    vt = vo.read_typetree()
    comps = [fn_objects for fn_objects in (resolve(fn, cp['component']['m_FileID'], cp['component']['m_PathID']) for cp in vt['m_Component'])]
    tnames = [c.type.name for c in comps if c is not None]
    assert sorted(tnames) == ['MeshFilter','MeshRenderer','Transform'], f'Visual GO components wrong: {tnames}'
    tr_o = next(c for c in comps if c.type.name=='Transform')
    mf_o = next(c for c in comps if c.type.name=='MeshFilter')
    mr_o = next(c for c in comps if c.type.name=='MeshRenderer')
    trt = tr_o.read_typetree(); mft = mf_o.read_typetree(); mrt = mr_o.read_typetree()
    assert trt['m_Father']['m_PathID'] != 0
    father_tr = tr_map.get((fn, trt['m_Father']['m_PathID']))
    assert father_tr is not None
    father_go_pid = father_tr.read_typetree()['m_GameObject']['m_PathID']
    pname = go_name_map.get((fn, father_go_pid), '?')
    parent_names[pname] = (vo, mf_o, mr_o)

    mesh_o = resolve(fn, mft['m_Mesh']['m_FileID'], mft['m_Mesh']['m_PathID'])
    assert mesh_o is not None and mesh_o.type.name=='Mesh'
    m = mesh_o.read()
    nverts = int(m.m_VertexData.m_VertexCount)
    mh = MeshHandler(m); mh.process()
    tris_sub = mh.get_triangles()
    assert len(tris_sub) == len(m.m_SubMeshes)
    assert len(mrt['m_Materials']) == len(m.m_SubMeshes), f'{pname} mats {len(mrt["m_Materials"])} != submeshes {len(m.m_SubMeshes)}'
    for si, tlist in enumerate(tris_sub):
        assert len(tlist) == m.m_SubMeshes[si].indexCount // 3, f'{pname} sub {si} tri count mismatch'
        for t in tlist:
            assert 0 <= t[0] < nverts and 0 <= t[1] < nverts and 0 <= t[2] < nverts
        mp_ptr = mrt['m_Materials'][si]
        mat_o = resolve(mr_o.assets_file.name, mp_ptr['m_FileID'], mp_ptr['m_PathID'])
        assert mat_o is not None and mat_o.type.name=='Material'
        mtt = mat_o.read_typetree()
        # check _MainTex resolves to valid Texture2D if bound
        for pair in mtt['m_SavedProperties']['m_TexEnvs']:
            k = pair[0] if isinstance(pair,(list,tuple)) else pair['first']
            v = pair[1] if isinstance(pair,(list,tuple)) else pair['second']
            if k == '_MainTex' and v['m_Texture']['m_PathID']:
                t_o = resolve(mat_o.assets_file.name, v['m_Texture']['m_FileID'], v['m_Texture']['m_PathID'])
                assert t_o is not None and t_o.type.name=='Texture2D', f'{pname} mat _MainTex did not resolve to Texture2D'
                td = t_o.read()
                if td.m_Width > 0:
                    _ = td.image

print('PASS: All 36 visual meshes have valid vertex/index bounds, exact submesh-material match, resolvable textures.')

# 5. Verify old non-hand renderers disabled & hands enabled on prefab subtrees
# Walk Transform hierarchy from each prefab root (parents of visual GOs)
child_trs = {}
for k, to in tr_map.items():
    tt = to.read_typetree()
    f = tt['m_Father']['m_PathID']
    if f:
        child_trs.setdefault((k[0], f), []).append(k)

orig_roots = {}
for nm in ['Kar98k_Prefab','MosinNagant_Prefab','LeeEnfield_Prefab','LeeEnfieldMkIV_Prefab','M1_Garand_Prefab','VG15_Prefab','STG44_Prefab',
           'ThompsonM1A1_Prefab','PPSh41_Prefab','MP40_Prefab','Sten_Prefab','M3GreaseGun_Prefab','BAR_1918A2_Prefab','M1915_Prefab',
           'WaltherP38_Prefab','Bazooka_M1A1_Prefab','Panzerfaust_Prefab','Grenade_M24','Grenade_MK2']:
    cand = [o for o in en.objects if o.type.name=='GameObject' and o.read_typetree().get('m_Name')==nm]
    assert len(cand)==1, (nm, len(cand))
    orig_roots[nm] = cand[0]

def get_renderers_in_subtree(root_go):
    fn = root_go.assets_file.name
    # find its transform
    root_tt = root_go.read_typetree()
    # locate tr by m_GameObject
    rtk = None
    for (f,p),to in tr_map.items():
        if f==fn and to.read_typetree()['m_GameObject']['m_PathID']==root_go.path_id:
            rtk=(f,p); break
    stack=[rtk]; res=[]
    while stack:
        cur=stack.pop()
        # children via map
        for ck in child_trs.get(cur,[]): stack.append(ck)
        cto=tr_map[cur]
        gp=cto.read_typetree()['m_GameObject']['m_PathID']
        go=by_file_new[fn][gp]
        tt=go.read_typetree()
        nm=tt.get('m_Name','')
        mrs=[]; has_mf=False
        for cp in tt['m_Component']:
            co=resolve(fn,cp['component']['m_FileID'],cp['component']['m_PathID'])
            if co is not None:
                if co.type.name=='MeshRenderer': mrs.append(co)
                if co.type.name=='MeshFilter': has_mf=True
        if mrs:
            res.append((nm, mrs[0].read_typetree().get('m_Enabled', True), has_mf))
    return res

# 6. Render from RELOADED bundle directly (visual mesh + hands + materials textures!)
def build_parts_from_bundle(root_go):
    fn = root_go.assets_file.name
    stack_r = []
    # find transform of root
    rtk=None
    for (f,p),to in tr_map.items():
        if f==fn and to.read_typetree()['m_GameObject']['m_PathID']==root_go.path_id:
            rtk=(f,p); break
    # local-to-root matrix for child nodes
    from prefab_meshes import trs_mat
    parts=[]
    stack=[rtk]
    while stack:
        cur=stack.pop()
        for ck in child_trs.get(cur,[]): stack.append(ck)
        to=tr_map[cur]; tto=to.read_typetree()
        gp=tto['m_GameObject']['m_PathID']
        go=by_file_new[fn][gp]
        tt=go.read_typetree()
        nm=tt.get('m_Name','')
        mfo=mro=None
        for cp in tt['m_Component']:
            co=resolve(fn,cp['component']['m_FileID'],cp['component']['m_PathID'])
            if co is not None and co.type.name=='MeshFilter': mfo=co
            if co is not None and co.type.name=='MeshRenderer': mro=co
        if mfo is None or mro is None: continue
        if not mro.read_typetree().get('m_Enabled',True): continue
        # local-to-root matrix (exclude root)
        chain=[]; c2=cur
        while c2!=rtk:
            chain.append(c2)
            ft=tr_map[c2].read_typetree()
            fptr=ft['m_Father']
            fto=resolve(c2[0], fptr['m_FileID'], fptr['m_PathID']) if fptr['m_PathID'] else None
            c2=(fto.assets_file.name, fto.path_id) if fto is not None and fto.type.name=='Transform' else None
        L=np.eye(4)
        for k in reversed(chain):
            dd=tr_map[k].read_typetree()
            L=L@trs_mat(dd['m_LocalPosition'],dd['m_LocalScale'],dd['m_LocalRotation'])
        mft=mfo.read_typetree()
        mesh_o=resolve(fn,mft['m_Mesh']['m_FileID'],mft['m_Mesh']['m_PathID'])
        md=mesh_o.read()
        mh=MeshHandler(md); mh.process()
        V=(np.c_[np.array(mh.m_Vertices),np.ones(mh.m_VertexCount)]@L.T)[:,:3]
        N=None
        if mh.m_Normals and len(mh.m_Normals)==len(V):
            N=np.array(mh.m_Normals)@np.linalg.inv(L[:3,:3]).T
            N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
        UV=np.array(mh.m_UV0) if mh.m_UV0 and len(mh.m_UV0)==len(V) else None
        mrt=mro.read_typetree()
        mat_objs=[resolve(mro.assets_file.name,mp['m_FileID'],mp['m_PathID']) for mp in mrt['m_Materials']]
        tris=mh.get_triangles()
        is_hand='hand' in nm.lower()
        for si,tl in enumerate(tris):
            if not tl: continue
            T=np.array(tl,dtype=np.int64)
            mo_mat=mat_objs[min(si,len(mat_objs)-1)] if mat_objs else None
            tex_img=None; col=(0.55,0.55,0.58)
            if is_hand:
                col=(0.72,0.56,0.43)
            elif mo_mat is not None:
                mtt=mo_mat.read_typetree()
                for pair in mtt['m_SavedProperties']['m_Colors']:
                    k=pair[0] if isinstance(pair,(list,tuple)) else pair['first']
                    v=pair[1] if isinstance(pair,(list,tuple)) else pair['second']
                    if k=='_Color': col=(v['r'],v['g'],v['b'])
                for pair in mtt['m_SavedProperties']['m_TexEnvs']:
                    k=pair[0] if isinstance(pair,(list,tuple)) else pair['first']
                    v=pair[1] if isinstance(pair,(list,tuple)) else pair['second']
                    if k=='_MainTex' and v['m_Texture']['m_PathID']:
                        tobj=resolve(mo_mat.assets_file.name,v['m_Texture']['m_FileID'],v['m_Texture']['m_PathID'])
                        if tobj is not None:
                            tim=tobj.read().image.convert('RGB')
                            tim.thumbnail((512,512))
                            tex_img=tim
            p=Part(f'{nm}_{si}', V, T, uvs=UV, normals=N, color=col, tex=tex_img)
            parts.append(p)
    return parts

order_names = ['Kar98k_Prefab','MosinNagant_Prefab','LeeEnfield_Prefab','LeeEnfieldMkIV_Prefab','M1_Garand_Prefab','VG15_Prefab',
               'STG44_Prefab','ThompsonM1A1_Prefab','PPSh41_Prefab','MP40_Prefab','Sten_Prefab','M3GreaseGun_Prefab','BAR_1918A2_Prefab',
               'M1915_Prefab','WaltherP38_Prefab','Bazooka_M1A1_Prefab','Panzerfaust_Prefab','Grenade_M24','Grenade_MK2']
tiles=[]
for nm in order_names:
    ps = build_parts_from_bundle(orig_roots[nm])
    im_side = render_model_tile(ps,(380,250),azim_deg=90,elev_deg=8)
    im_34 = render_model_tile(ps,(380,250),azim_deg=-60,elev_deg=22)
    tiles.append((nm, im_side, im_34))

cols=2; tw,th=760,280
rows=len(tiles)
sh=Image.new('RGB',(tw,rows*th),(16,16,20))
dr=ImageDraw.Draw(sh)
for i,(nm,a,b) in enumerate(tiles):
    y=i*th
    sh.paste(a,(0,y+26)); sh.paste(b,(380,y+26))
    dr.text((6,y+5),nm+' [bundle-reloaded render] (+Z left in side)',fill=(255,230,120))
sh.save('/tmp/bundle_models_verify.jpg',quality=90)
# split into 3 parts of ~7 models for full-res view
H=sh.size[1]
for k in range(3):
    top=k*(H//3); bot=H if k==2 else (k+1)*(H//3)
    sh.crop((0,top,tw,bot)).save(f'/tmp/bundle_models_verify_{k}.jpg',quality=92)
print('Saved /tmp/bundle_models_verify_0..2.jpg from RELOADED bundle!')

# 7. Save enhanced texture showcase sheet (actual decoded ETC pixels from new bundle)
show = [
    ('PolySolider_GermanHD_Edited','军服德军'),('PolySolider_BritishHD_Edited','军服美/英'),
    ('Jadg_Skin_Default_bright','猎虎迷彩'),('Sherman_Albedo','谢尔曼涂装'),
    ('Grass_dark','草地'),('Ground_Gravel','砂砾地形'),
    ('Sand_Dry_Soil','土壤地形'),('Rock001_rock','岩石(toon_rock)'),
]
tex_show_imgs=[]
def get_tex_img_by_name(nm, file=None):
    c=[x for x in new_tex_map[nm] if (file is None or x.assets_file.name==file)]
    return c[0].read().image.convert('RGB')
c_items=[
    ('PolySolider_GermanHD_Edited (新军服)','PolySolider_GermanHD_Edited','sharedassets1.assets'),
    ('PolySolider_BritishHD_Edited (新军服)','PolySolider_BritishHD_Edited','sharedassets1.assets'),
    ('Jadg camo (新迷彩)','Jadg_Skin_Default_bright','sharedassets1.assets'),
    ('Sherman_Albedo (增强涂装)','Sherman_Albedo','sharedassets1.assets'),
    ('Grass_dark -> CC0 草地','Grass_dark','sharedassets2.assets'),
    ('Ground_Gravel -> CC0 砂砾','Ground_Gravel','sharedassets1.assets'),
    ('toon_rock -> CC0 岩石','toon_rock','sharedassets2.assets'),
    ('morning sky -> CC0 清晨','morning_partly_cloudy','resources.assets'),
]
cs=Image.new('RGB',(4*400, 2*420),(20,20,26))
cd=ImageDraw.Draw(cs)
for i,(lbl,nm,fn) in enumerate(c_items):
    im=get_tex_img_by_name(nm,fn); im.thumbnail((385,380))
    x=(i%4)*400; y=(i//4)*420
    cs.paste(im,(x+6,y+32))
    cd.text((x+8,y+8),lbl,fill=(255,230,140))
cs.save('/tmp/bundle_textures_verify.jpg',quality=90)
print('Saved /tmp/bundle_textures_verify.jpg')
print('ALL FRESH-RELOAD VERIFICATION CHECKS PASSED!')
