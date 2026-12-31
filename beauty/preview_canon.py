import os, sys, glob, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_io import load_model_parts, render_model_tile, Part
from gun_fit import (group_parts_for_model, normalize_to_canonical, apply_spatial_splits, finalize_part_geometry,
                     merge_groups, make_tinted_tex)
import trimesh

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models_src')
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex_pbr')

# archetype textures cache (512px pre-tinted)
_ARCH_CACHE = {}
def get_arch_tex(arch):
    if arch in _ARCH_CACHE: return _ARCH_CACHE[arch]
    wood = Image.open(os.path.join(TEX, 'Wood007_Color.jpg'))
    steel = Image.open(os.path.join(TEX, 'Metal016_Color.jpg'))
    satin = Image.open(os.path.join(TEX, 'Metal011_Color.jpg'))
    olive = Image.open(os.path.join(TEX, 'Metal025_Color.jpg'))
    if arch == 'wood':
        t = make_tinted_tex(wood, (0.50, 0.27, 0.13), contrast=0.65, size=512, grain_horizontal=True)
    elif arch == 'bakelite':
        t = make_tinted_tex(wood, (0.30, 0.15, 0.08), contrast=0.35, size=256)
    elif arch == 'darksteel':
        t = make_tinted_tex(steel, (0.20, 0.21, 0.23), contrast=0.45, size=512)
    elif arch == 'steel':
        t = make_tinted_tex(steel, (0.27, 0.28, 0.30), contrast=0.45, size=512)
    elif arch == 'silver':
        t = make_tinted_tex(satin, (0.50, 0.51, 0.53), contrast=0.4, size=512)
    elif arch == 'olive':
        t = make_tinted_tex(olive, (0.24, 0.28, 0.17), contrast=0.4, size=512)
    elif arch == 'olive_dark':
        t = make_tinted_tex(olive, (0.17, 0.20, 0.12), contrast=0.4, size=512)
    elif arch == 'brass':
        t = make_tinted_tex(satin, (0.70, 0.50, 0.17), contrast=0.3, size=256)
    elif arch == 'glass':
        t = None
    else:
        t = None
    _ARCH_CACHE[arch] = t
    return t

ARCH_COLORS = {
    'glass': (0.07, 0.12, 0.18),
}

def prepare_candidate(path, arch_hint=None, split_style=None, solid_arch=None, forward_sign=None, up_sign=1, keep_fn=None, include_nodes=None):
    if path.lower().endswith(('.gltf', '.glb')):
        sc = trimesh.load(path, process=False)
        # reuse load_gltf_parts with node filter by monkey logic: build filtered parts manually from scene nodes
        from gun_fit import merge_groups as _mg
        nodes = list(sc.graph.nodes_geometry)
        if include_nodes is not None:
            nodes = [n for n in nodes if include_nodes(n)]
        elif keep_fn is not None:
            nodes = [n for n in nodes if keep_fn(n)]
        by_mat = {}; order = []
        from model_io import Part as MPart
        for n in nodes:
            T, gn = sc.graph[n]
            g = sc.geometry[gn]
            mat = getattr(g.visual, 'material', None)
            mname = getattr(mat, 'name', None) or n
            tex_img = None; nor_img = None; col = (0.75,0.75,0.75)
            if mat is not None:
                bt = getattr(mat, 'baseColorTexture', None)
                nt = getattr(mat, 'normalTexture', None)
                if bt is not None:
                    try: tex_img = bt.convert('RGB')
                    except Exception: pass
                if nt is not None:
                    try: nor_img = nt.convert('RGB')
                    except Exception: pass
                bcf = getattr(mat, 'baseColorFactor', None)
                if bcf is not None and len(bcf)>=3:
                    a = np.array(bcf[:3],dtype=float)
                    if a.max()>1.0: a/=255.0
                    col = tuple(float(x) for x in a)
            key = mname
            Vw = (np.c_[g.vertices, np.ones(len(g.vertices))] @ np.array(T).T)[:, :3]
            F = np.array(g.faces, dtype=np.int64)
            uv = np.array(g.visual.uv, dtype=np.float64) if getattr(g.visual,'uv',None) is not None else None
            N = np.array(g.vertex_normals, dtype=np.float64) if len(g.vertex_normals)==len(g.vertices) else None
            if N is not None:
                R = np.array(T)[:3,:3]
                try: N = N @ np.linalg.inv(R).T
                except Exception: N = N @ R.T
                N = N / np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
            if key not in by_mat:
                by_mat[key] = {'v':[],'f':[],'uv':[],'n':[],'off':0,'tex':tex_img,'nor':nor_img,'name':mname}
                order.append(key)
            b = by_mat[key]
            b['v'].append(Vw); b['f'].append(F+b['off'])
            b['uv'].append(uv if uv is not None else np.zeros((len(Vw),2)))
            if N is not None: b['n'].append(N)
            else: b['n'].append(np.zeros((len(Vw),3)))
            b['off'] += len(Vw)
        parts = []
        for k in order:
            b = by_mat[k]
            uv = np.vstack(b['uv']) if b['uv'] else None
            p = MPart(b['name'], np.vstack(b['v']), np.vstack(b['f']), uv, np.vstack(b['n']), color=(0.75,0.75,0.75), tex=b['tex'], norm_tex=b['nor'])
            parts.append(p)
    else:
        parts = load_model_parts(path)
        # drop loose bullet-only tiny parts if asked via keep_fn on part names? handle through split/normal
    parts = group_parts_for_model(parts, arch_hint=arch_hint, split_style=split_style, solid_arch=solid_arch)
    norm, info = normalize_to_canonical(parts, forward_sign=forward_sign, up_sign=up_sign)
    norm = apply_spatial_splits(norm)
    # after normalization length is 1.0: compute final per-part geometry with arch textures
    groups = merge_groups(norm)
    final_parts = []
    for g in groups:
        ar = g.arch
        if ar == 'rawtex':
            # check if glass material by name
            if 'glass' in g.name.lower():
                fp = finalize_part_geometry(g, tex_pil=None, color=(0.08,0.13,0.20))
                fp.arch = 'glass'
            else:
                fp = finalize_part_geometry(g, tex_pil=g.tex, color=(0.85,0.85,0.85))
                fp.arch = 'rawtex'
        else:
            at = get_arch_tex(ar)
            col = ARCH_COLORS.get(ar, (0.85,0.85,0.85))
            fp = finalize_part_geometry(g, tex_pil=at, color=col)
            fp.arch = ar
        final_parts.append(fp)
    return final_parts, info

def build_default_candidates():
    def find1(basename, hint=None):
        gs = glob.glob(os.path.join(SRC, '**', basename), recursive=True)
        if hint:
            hg = [g for g in gs if hint in g]
            if hg: return hg[0]
        if not gs: raise FileNotFoundError(basename)
        return gs[0]
    C = []
    def add(key, path, **kw):
        C.append((key, path, kw))

    # Bolt rifles & scoped rifles
    add('kar98_pda', find1('kar98k.obj'), arch_hint='spatial', split_style='bolt', forward_sign=1)
    add('ph_rifle_noscope', find1('bolt_action_rifle_7_62_1k.gltf'),
        include_nodes=lambda n: (n=='bolt_action_rifle_7_62' or n.endswith('bolt_a') or n.endswith('_trigger')), forward_sign=1)
    add('ph_rifle_scope', find1('bolt_action_rifle_7_62_1k.gltf'),
        include_nodes=lambda n: (n=='bolt_action_rifle_7_62' or n.endswith('bolt_a') or 'scope' in n or n.endswith('_trigger')), forward_sign=1)
    add('qfps_rifle', find1('Rifle.obj', hint='FPS Pack'), forward_sign=-1)
    add('qfps_sniper', find1('SniperRifle.obj'), forward_sign=-1)
    # Assault / STG / Soviet rifles
    add('pda_stg44', find1('STG-44.obj'), arch_hint='spatial', split_style='stg44', forward_sign=-1)
    add('lpw_stg44', find1('stg44.obj'), arch_hint='spatial', split_style='stg44', forward_sign=1)
    add('qfp_ar2', find1('AssaultRifle_2.obj'), forward_sign=1)
    add('qfp_ar3', find1('AssaultRifle_3.obj'), forward_sign=1)
    add('soviet_ar', find1('Soviet_Assault_Rifle.obj'), arch_hint='spatial', split_style='smg_wood', forward_sign=1)
    # SMGs
    add('qsub_2', find1('SubmachineGun_2.obj'), forward_sign=1)
    add('qsub_4', find1('SubmachineGun_4.obj'), forward_sign=1)
    add('qsub_5', find1('SubmachineGun_5.obj'), forward_sign=1)
    add('qsub_1', find1('SubmachineGun_1.obj'), forward_sign=1)
    # Pistols
    add('ph_pistol', find1('service_pistol_1k.gltf'), include_nodes=lambda n: n.endswith('_a') and n.startswith('service_pistol'), forward_sign=1)
    add('p38_q1', find1('Pistol_1.obj'), forward_sign=1)
    add('p38_q2', find1('Pistol_2.obj'), forward_sign=1)
    add('mauser_c96', find1('mauser_c96.obj'), arch_hint='spatial', split_style='pistol', forward_sign=1)
    # Rocket launchers (explicit forward tests)
    add('q_rocketl_fs1', find1('RocketLauncher.obj'), solid_arch='olive', forward_sign=1)
    add('q_rocketl_fsm1', find1('RocketLauncher.obj'), solid_arch='olive', forward_sign=-1)
    add('rpg7_pda_fs1', find1('RPG-7.obj'), solid_arch='olive', forward_sign=1)
    add('rpg7_lpw_fs1', find1('rpg7_1.obj'), solid_arch='olive', forward_sign=1)
    # Grenades
    add('ph_stick_m24', find1('stick_grenade_1k.gltf'), forward_sign=1)
    add('mk2_glb', find1('mk2_grenade.glb'), solid_arch='steel', forward_sign=1)
    return C

if __name__ == '__main__':
    C = build_default_candidates()
    print('total canonical candidates:', len(C))
    outdir = '/tmp/canon_previews_v2'
    os.makedirs(outdir, exist_ok=True)
    meta = {}
    tiles = []
    for key, path, kw in C:
        try:
            fp, info = prepare_candidate(path, **kw)
            verts = sum(len(p.verts) for p in fp); tris = sum(len(p.faces) for p in fp)
            V = np.vstack([p.verts for p in fp])
            mn = V.min(0); mx = V.max(0)
            arches = [p.arch for p in fp]
            meta[key] = {'info': info, 'verts': verts, 'tris': tris, 'arches': arches, 'min': mn.tolist(), 'max': mx.tolist(), 'path': path, 'kw': {k:v for k,v in kw.items() if isinstance(v,(str,int,float,bool,type(None)))}}
            # left side view azim=-90 -> +Z right; right 3/4 azim=-55 elev=24
            im_side = render_model_tile(fp, (250, 230), azim_deg=-90, elev_deg=6)
            im_34 = render_model_tile(fp, (250, 230), azim_deg=-55, elev_deg=24)
            tiles.append((key, f'fs={info["forward_sign"]} up={info["up_sign"]} L_ax={info["L_ax"]} tris={tris} {arches}', im_side, im_34))
            print(f'{key:20s} OK tris={tris} verts={verts} arches={arches} minZ={mn[2]:.3f} maxZ={mx[2]:.3f} spanY={mx[1]-mn[1]:.3f} fs={info["forward_sign"]} up={info["up_sign"]} L_ax={info["L_ax"]}')
        except Exception as e:
            import traceback; traceback.print_exc()
    import json
    json.dump(meta, open('/tmp/canon_meta.json','w'), indent=1)
    per=8; tw,th=500,255
    for s in range(0, len(tiles), per):
        ch = tiles[s:s+per]
        sh = Image.new('RGB', (tw*2, th*len(ch)), (18,18,22))
        for i,(key,sub,a,b) in enumerate(ch):
            y = i*th
            sh.paste(a, (0, y+24))
            sh.paste(b, (tw, y+24))
            dr = ImageDraw.Draw(sh)
            dr.text((6, y+4), key + '  [side: +Z RIGHT ->]', fill=(255,230,120))
            dr.text((tw+6, y+4), sub, fill=(170,210,235))
        out = f'{outdir}/canon_{s//per}.jpg'
        sh.save(out, quality=92)
        print('saved', out)
