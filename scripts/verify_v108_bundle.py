#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent verification on saved v1.0.8 bundle (reloaded from disk)."""
import sys, math, json
import numpy as np
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler

BUNDLE = '/root/gnsj_root/dist_v108/data_unity_v108_realistic.unity3d'
ORIG = '/root/gnsj_root/base076/data_orig076.unity3d'

checks = []
def check(name, ok, detail=''):
    checks.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    return ok

env = UnityPy.load(BUNDLE)
bf = env.file

# Load original for comparison of object counts
env_o = UnityPy.load(ORIG)
orig_counts = {}
for o in env_o.objects:
    orig_counts[o.type.name] = orig_counts.get(o.type.name, 0) + 1
new_counts = {}
for o in env.objects:
    new_counts[o.type.name] = new_counts.get(o.type.name, 0) + 1

for t in ['GameObject', 'Transform', 'BoxCollider', 'MeshCollider', 'CapsuleCollider', 'SphereCollider',
          'Rigidbody', 'MonoBehaviour', 'AnimationClip', 'AnimatorController', 'Animator', 'SkinnedMeshRenderer']:
    check(f'Count {t} identical to official 0.7.6 (no hierarchy/physics/anim changes)',
          new_counts.get(t, 0) == orig_counts.get(t, 0), f'orig={orig_counts.get(t,0)} new={new_counts.get(t,0)}')
del env_o

# SMR checks & skinning math on disk
replaced = []
hidden = []
for fn in ('sharedassets1.assets', 'level1'):
    sf = bf.files[fn]
    tmap = {pid: o.read_typetree() for pid, o in sf.objects.items() if o.type.name == 'Transform'}
    gmap = {pid: o.read_typetree() for pid, o in sf.objects.items() if o.type.name == 'GameObject'}

    def resolve(pptr):
        fid, pid = pptr.get('m_FileID', 0), pptr.get('m_PathID', 0)
        if pid == 0: return None
        if fid == 0: return sf.objects.get(pid)
        ex = sf.externals[fid - 1]
        ep = ex.path or ''
        import ntpath
        bn = ntpath.basename(ep)
        for k, f in bf.files.items():
            if k == bn or k.endswith('/' + bn):
                return f.objects.get(pid) if hasattr(f, 'objects') else None
        return None

    for pid, o in sf.objects.items():
        if o.type.name != 'SkinnedMeshRenderer': continue
        tt = o.read_typetree()
        b0 = tt['m_Bones'][0]['m_PathID'] if tt['m_Bones'] and tt['m_Bones'][0]['m_FileID'] == 0 else None
        if b0 not in tmap: continue
        gp = tt['m_GameObject']['m_PathID']
        gname = gmap.get(gp, {}).get('m_Name', '')
        mo = resolve(tt.get('m_Mesh', {}))
        mt = mo.read_typetree() if (mo is not None and mo.type.name == 'Mesh') else {}
        if gname == 'PolySoldier' and str(mt.get('m_Name', '')).startswith('GNSJ_SkinnedSoldier_'):
            replaced.append((fn, pid, gname, sf, tt, mo, mt))
        elif not tt.get('m_Enabled'):
            hidden.append((fn, pid, gname))

check('Exactly 4 SkinnedMeshRenderers replaced with GNSJ_SkinnedSoldier meshes', len(replaced) == 4, f'count={len(replaced)}')
check('8 redundant helmet/backpack SMRs disabled', len(hidden) == 8, f'hidden={len(hidden)} detail={[(h[0],h[2]) for h in hidden]}')

for fn, pid, gname, sf, stt, mo, mt in replaced:
    sf = bf.files[fn]
    tmap = {p2: o2.read_typetree() for p2, o2 in sf.objects.items() if o2.type.name == 'Transform'}
    gmap = {p2: o2.read_typetree() for p2, o2 in sf.objects.items() if o2.type.name == 'GameObject'}
    bones = stt['m_Bones']
    bp = mt['m_BindPose']
    layers = stt and sf.objects[stt['m_GameObject']['m_PathID']].read_typetree()['m_Layer']
    mh = MeshHandler(mo.read()); mh.process()
    nv = len(mh.m_Vertices)
    w_ok = (mh.m_BoneWeights is not None and len(mh.m_BoneWeights) == nv and
            all(abs(sum(w) - 1.0) < 1e-3 for w in mh.m_BoneWeights))
    bi_max = max(max(bi) for bi in mh.m_BoneIndices) if mh.m_BoneIndices else -1
    tris = mh.get_triangles()
    flat_idx = [i for sub in tris for tri in sub for i in tri]
    idx_ok = len(flat_idx) > 0 and max(flat_idx) < nv and min(flat_idx) >= 0
    check(f'{fn} SMR {pid} ({gname}) enabled Layer=14, bones==bindPose==22, weights sum~1, indices valid',
          stt['m_Enabled'] and layers == 14 and len(bones) == 22 and len(bp) == 22 and w_ok and bi_max < 22 and idx_ok and len(stt['m_Materials']) == 2,
          f'nv={nv} maxBI={bi_max} triIdxMax={max(flat_idx) if flat_idx else -1} mats={len(stt["m_Materials"])}')

    # material resolution
    mats_ok = all(resolve(m) is not None and resolve(m).type.name == 'Material' for m in stt['m_Materials'])
    check(f'{fn} SMR {pid} both material PPtrs resolve to valid Material objects', mats_ok)

    # bindPose rest identity: compute M_bone_root @ bindPose on sample vertices from Mesh -> must equal v_mesh (rest pose positions match!)
    # Need bone matrices mrel relative to PolySoldier root
    b0p = bones[0]['m_PathID']
    cur = b0p; root_tr = None
    while cur and cur in tmap:
        gp = tmap[cur]['m_GameObject']['m_PathID']
        nm = gmap.get(gp, {}).get('m_Name', '')
        if nm.startswith('PolySoldier_') and ('USA' in nm or 'GER' in nm):
            # ensure this is exact variant root (walk parent: parent should be Armature child or scene root not PolySoldier*)
            root_tr = cur; root_nm = nm; break
        f = tmap[cur]['m_Father']
        cur = f['m_PathID'] if f['m_FileID'] == 0 and f['m_PathID'] else None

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
        pp = t['m_LocalPosition']
        M[:3, 3] = [pp['x'], pp['y'], pp['z']]
        return M

    mrel = {root_tr: np.eye(4)}; stack = [root_tr]
    while stack:
        p_ = stack.pop()
        for ch in tmap[p_]['m_Children']:
            cp = ch['m_PathID'] if ch['m_FileID'] == 0 else 0
            if cp in tmap and tmap[cp]['m_Father']['m_FileID'] == 0 and tmap[cp]['m_Father']['m_PathID'] == p_ and cp not in mrel:
                mrel[cp] = mrel[p_] @ local_mat(tmap[cp]); stack.append(cp)

    # build M_rel in m_Bones order and bindpose matrices
    M_rel = [mrel[b['m_PathID']] for b in bones]
    BP = [np.array([[bp[i][f'e{r}{c}'] for c in range(4)] for r in range(4)]) for i in range(22)]
    # check M_rel[i] @ BP[i] == Identity for all 22 bones (rest skinning matrix identity!)
    rest_dev = max(float(np.abs(M_rel[i] @ BP[i] - np.eye(4)).max()) for i in range(22))
    check(f'{fn} SMR {pid} rest skinning matrix (M_bone @ bindPose) is Identity for all 22 bones', rest_dev < 2e-3, f'max deviation={rest_dev:.6f}')

    # simulate animation: rotate LeftUpLeg 50 deg -> hand vertices displacement must be ~0!
    lul_idx = next(i for i, b in enumerate(bones) if gmap[tmap[b['m_PathID']]['m_GameObject']['m_PathID']]['m_Name'] == 'mixamorig:LeftUpLeg')
    lh_idx = next(i for i, b in enumerate(bones) if gmap[tmap[b['m_PathID']]['m_GameObject']['m_PathID']]['m_Name'] == 'mixamorig:LeftHand')
    th = math.radians(50); c, s = math.cos(th), math.sin(th)
    Rx = np.array([[1,0,0],[0,c,-s],[0,s,c]])
    piv = M_rel[lul_idx][:3, 3]
    T_rot = np.eye(4); T_rot[:3, :3] = Rx; T_rot[:3, 3] = piv - Rx @ piv
    # new bone matrix relative root: M_rel_new[i] = T_rot @ M_rel[i] for bone lul_idx (in Unity global transform delta applies to bone's local subtree; since hand bone is not child of leg bone, hand bone M_rel_new = M_rel)
    M_new = list(M_rel)
    M_new[lul_idx] = T_rot @ M_rel[lul_idx]
    V = np.array(mh.m_Vertices)
    disp_hand = 0.0; n_hand = 0; max_hand = 0.0
    for vi in range(nv):
        wh = sum(w for bi, w in zip(mh.m_BoneIndices[vi], mh.m_BoneWeights[vi]) if bi == lh_idx)
        if wh < 0.5: continue
        n_hand += 1
        vh = np.array([V[vi,0], V[vi,1], V[vi,2], 1.0])
        v_rest = np.zeros(4); v_anim = np.zeros(4)
        for bi, w in zip(mh.m_BoneIndices[vi], mh.m_BoneWeights[vi]):
            v_rest += w * (M_rel[bi] @ BP[bi] @ vh)
            v_anim += w * (M_new[bi] @ BP[bi] @ vh)
        # note: M_rel is root-space matrix, vertex positions v are in root space -> M_new @ BP @ vh gives new pos relative root
        d = float(np.linalg.norm(v_anim[:3] - v_rest[:3]))
        disp_hand += d; max_hand = max(max_hand, d)
    mean_d = disp_hand / max(n_hand, 1)
    check(f'{fn} SMR {pid} SIMULATED LEG LIFT 50°: hand-weighted vertices do NOT move', n_hand > 100 and mean_d < 1e-4,
          f'hand verts={n_hand} mean displacement={mean_d:.8f}m max={max_hand:.8f}m')

# Texture checks: size <= 2048, VRAM < 150MB, decode all non-zero, stream bounds
vram = 0; over = []; dec_fail = []; dec_ok = 0; skip0 = 0; oob = []
res_sz = {k: len(f.bytes) for k, f in bf.files.items() if k.endswith('.resS')}
for fn, f in bf.files.items():
    if not hasattr(f, 'objects'): continue
    for pid, o in f.objects.items():
        if o.type.name != 'Texture2D': continue
        tt = o.read_typetree()
        w, h = int(tt['m_Width']), int(tt['m_Height'])
        if w > 2048 or h > 2048: over.append((tt['m_Name'], w, h))
        sd = tt.get('m_StreamData') or {}
        vram += int(sd.get('size', 0) or tt.get('m_CompleteImageSize', 0) or 0)
        if sd.get('path'):
            rk = sd['path'].split('/')[-1]
            if rk in res_sz and int(sd.get('offset', 0)) + int(sd.get('size', 0)) > res_sz[rk]:
                oob.append(tt['m_Name'])
        if w == 0 or h == 0:
            skip0 += 1; continue
        try:
            im = o.read().image
            assert im is not None and im.size == (w, h)
            dec_ok += 1
        except Exception as e:
            dec_fail.append((tt['m_Name'], str(e)[:60]))

check('Max texture <= 2048', len(over) == 0, f'over={over}')
check('Texture stream VRAM < 150 MB', vram / 1e6 < 150.0, f'VRAM={vram/1048576:.2f} MiB = {vram/1e6:.2f} MB')
check('Texture stream offsets within .resS', len(oob) == 0, f'oob={oob[:5]}')
check('All non-zero textures decode to exact size', len(dec_fail) == 0, f'decoded={dec_ok} skipped0={skip0} fail={dec_fail[:3]}')

passed = sum(1 for c in checks if c[1]); total = len(checks)
print(f'=== BUNDLE VERIFICATION: {passed}/{total} PASSED, {total-passed} FAILED ===', flush=True)
json.dump({'passed': passed, 'total': total, 'vram_mb': vram/1e6, 'results': checks}, open('/root/gnsj_root/dist_v108/bundle_verify.json', 'w'), default=str, indent=1)
sys.exit(0 if passed == total else 1)
