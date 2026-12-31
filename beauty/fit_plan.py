import os, glob, numpy as np
from PIL import Image
from model_io import Part
from gun_fit import (group_parts_for_model, normalize_to_canonical, apply_spatial_splits,
                     merge_groups, finalize_part_geometry, make_tinted_tex)
from preview_canon import prepare_candidate, get_arch_tex, SRC

# Handheld weapon model replacement plan (all verified CC0 on GitHub)
# mode: 'gun' barrel along +Z length 1; 'grenade_y' handle along Y head at +Y
FAMILY_PLAN = {
    'Kar98k':          {'cand': 'kar98_pda',     'keep_bipod': False},
    'MosinNagant':     {'cand': 'ph_rifle_noscope', 'keep_bipod': False},
    'LeeEnfield':      {'cand': 'lpw_sniper',    'keep_bipod': False},
    'LeeEnfieldMkIV':  {'cand': 'qfps_sniper',   'keep_bipod': False},
    'M1_Garand':       {'cand': 'qfps_rifle',    'keep_bipod': False},
    'VG15':            {'cand': 'qfp_ar2',       'keep_bipod': False},
    'STG44':           {'cand': 'pda_stg44',     'keep_bipod': False},
    'ThompsonM1A1':    {'cand': 'qfp_ar3',       'keep_bipod': False},
    'PPSh41':          {'cand': 'soviet_ar',     'keep_bipod': False},
    'MP40':            {'cand': 'qsub_2',        'keep_bipod': False},
    'Sten':            {'cand': 'qsub_5',        'keep_bipod': False},
    'M3GreaseGun':     {'cand': 'qsub_4',        'keep_bipod': False},
    'BAR_1918A2':      {'cand': 'lpw_stg44',    'keep_bipod': True},  # distinct from LeeEnfield via tint? use lpw variant? assign below
    'M1915':           {'cand': 'p38_q2',        'keep_bipod': False},
    'WaltherP38':      {'cand': 'ph_pistol',     'keep_bipod': False},
    'Bazooka_M1A1':    {'cand': 'q_rocketl',     'keep_bipod': False},
    'Panzerfaust':     {'cand': 'rpg7_pda',      'keep_bipod': False},
    # Special silhouette kept, PBR materials upgraded: MG42, Welrod
}

def build_candidate_cache():
    def find1(basename, hint=None):
        gs = glob.glob(os.path.join(SRC, '**', basename), recursive=True)
        if hint:
            hg = [g for g in gs if hint in g]
            if hg: return hg[0]
        return gs[0]
    cache = {}
    def make(key, path, **kw):
        cache[key] = prepare_candidate(path, **kw)
    make('kar98_pda', find1('kar98k.obj'), arch_hint='spatial', split_style='bolt', forward_sign=1)
    make('ph_rifle_noscope', find1('bolt_action_rifle_7_62_1k.gltf'),
         include_nodes=lambda n: (n=='bolt_action_rifle_7_62' or n.endswith('bolt_a') or n.endswith('_trigger')), forward_sign=1)
    make('lpw_sniper', find1('sniper.obj'), arch_hint='spatial', split_style='bolt', forward_sign=-1)
    make('qfps_sniper', find1('SniperRifle.obj'), forward_sign=-1)
    make('qfps_rifle', find1('Rifle.obj', hint='FPS Pack'), forward_sign=-1)
    make('qfp_ar2', find1('AssaultRifle_2.obj'), forward_sign=1)
    make('pda_stg44', find1('STG-44.obj'), arch_hint='spatial', split_style='stg44', forward_sign=-1)
    make('qfp_ar3', find1('AssaultRifle_3.obj'), forward_sign=1)
    make('soviet_ar', find1('Soviet_Assault_Rifle.obj'), arch_hint='spatial', split_style='smg_wood', forward_sign=1)
    make('qsub_2', find1('SubmachineGun_2.obj'), forward_sign=1)
    make('qsub_4', find1('SubmachineGun_4.obj'), forward_sign=1)
    make('qsub_5', find1('SubmachineGun_5.obj'), forward_sign=1)
    make('p38_q2', find1('Pistol_2.obj'), forward_sign=1)
    make('lpw_stg44', find1('stg44.obj'), arch_hint='spatial', split_style='stg44', forward_sign=1)
    make('ph_pistol', find1('service_pistol_1k.gltf'), include_nodes=lambda n: n.endswith('_a') and n.startswith('service_pistol'), forward_sign=1)
    make('q_rocketl', find1('RocketLauncher.obj'), solid_arch='olive', forward_sign=-1)
    make('rpg7_pda', find1('RPG-7.obj'), solid_arch='olive', forward_sign=-1)
    make('ph_stick_m24', find1('stick_grenade_1k.gltf'), forward_sign=1)
    # mk2 pineapple with olive painted steel material + normal map
    fp_mk, info_mk = prepare_candidate(find1('mk2_grenade.glb'), solid_arch='steel', forward_sign=1)
    from gun_fit import finalize_part_geometry
    olive_tex = get_arch_tex('olive')
    fp_mk2 = [finalize_part_geometry(q, tex_pil=olive_tex, color=(0.88,0.88,0.88)) for q in fp_mk]
    for q in fp_mk2: q.arch='olive'
    cache['mk2_olive'] = (fp_mk2, info_mk)
    return cache

def fit_parts_to_root_gun(fp, target_zmin, target_zmax, target_mx, target_my):
    """fp canonical gun parts (z in [0,1]). Uniform scale so new muzzle tip center lands EXACTLY on original muzzle tip center (target_mx, target_my, target_zmax)."""
    allV = np.vstack([p.verts for p in fp])
    scale = float(target_zmax - target_zmin)
    tip_mask = allV[:, 2] >= 0.965  # 最前端 3.5% 枪口段
    tips = allV[tip_mask]
    cx = float(np.mean(tips[:, 0])) if len(tips) else 0.0
    cy = float(np.mean(tips[:, 1])) if len(tips) else 0.0
    out = []
    for p in fp:
        V = p.verts.copy()
        V[:,0] = (V[:,0] - cx) * scale + target_mx
        V[:,1] = (V[:,1] - cy) * scale + target_my
        V[:,2] = target_zmax - (1.0 - V[:,2]) * scale
        q = Part(p.name, V, p.faces, p.uvs, p.normals, p.color, p.tex, p.norm_tex)
        q.tangents = getattr(p, 'tangents', None)
        q.arch = p.arch
        q.uv_mode = p.uv_mode
        out.append(q)
    return out

def fit_grenade_y(parts_final, target_min, target_max, head_at_cz_one=True):
    if head_at_cz_one:
        M = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])
    else:
        M = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])
    allC = np.vstack([ (p.verts @ M.T) for p in parts_final ])
    # now y runs from -1 (handle bottom when head at cz=0 -> cz*(-1) = 0..-1) to 0 (head top)
    # compute scale from target Y span
    target_h = float(target_max[1] - target_min[1])
    # use uniform scale = target_h so height matches exactly (handle length + head height matches)
    scale = target_h
    # center x/z on median of cross-section
    mx = float(np.median(allC[:,0])); mz = float(np.median(allC[:,2]))
    y_top = float(allC[:,1].max())  # head top in M-transformed space
    tx = (target_min[0] + target_max[0]) * 0.5
    tz = (target_min[2] + target_max[2]) * 0.5
    ty_top = float(target_max[1])
    out = []
    for p in parts_final:
        Vm = p.verts @ M.T
        Nm = p.normals @ M.T if p.normals is not None else None
        Tm = None
        if getattr(p, 'tangents', None) is not None:
            tw = p.tangents.copy()
            tv = tw[:, :3] @ M.T
            Tm = np.c_[tv, tw[:,3]]
        V = np.zeros_like(Vm)
        V[:,0] = (Vm[:,0] - mx) * scale + tx
        V[:,1] = (Vm[:,1] - y_top) * scale + ty_top
        V[:,2] = (Vm[:,2] - mz) * scale + tz
        q = Part(p.name, V, p.faces, p.uvs, Nm, p.color, p.tex, p.norm_tex)
        q.tangents = Tm if Tm is not None else getattr(p,'tangents',None)
        q.arch = p.arch; q.uv_mode = p.uv_mode
        out.append(q)
    return out
