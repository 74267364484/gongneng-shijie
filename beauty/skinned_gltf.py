#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Load Mixamo-rigged glTF (.gltf external .bin/images or .glb) with native JOINTS_0/WEIGHTS_0 and retarget to target 22 bones.
All transforms computed in pure meters with orthonormal rotation matrices (no cm/m scale mixing).
"""
import os, json, struct, math
import numpy as np
from io import BytesIO
from PIL import Image


def ortho_rot(M3):
    u, _, vt = np.linalg.svd(np.asarray(M3, np.float64))
    R = u @ vt
    if np.linalg.det(R) < 0:
        u[:, -1] *= -1
        R = u @ vt
    return R


def node_local_matrix(n):
    if 'matrix' in n:
        return np.array(n['matrix'], dtype=np.float64).reshape(4, 4).T
    t = n.get('translation', [0.0, 0.0, 0.0])
    q = n.get('rotation', [0.0, 0.0, 0.0, 1.0])
    s = n.get('scale', [1.0, 1.0, 1.0])
    x, y, z, w = q
    nq = math.sqrt(x*x + y*y + z*z + w*w) or 1.0
    x, y, z, w = x/nq, y/nq, z/nq, w/nq
    R = np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],
    ], dtype=np.float64)
    M = np.eye(4)
    M[:3, 0] = R[:, 0]*s[0]; M[:3, 1] = R[:, 1]*s[1]; M[:3, 2] = R[:, 2]*s[2]; M[:3, 3] = t
    return M


class GLTFModel:
    def __init__(self, path):
        self.dir = os.path.dirname(os.path.abspath(path))
        self.buffers = []
        if path.lower().endswith('.glb'):
            raw = open(path, 'rb').read()
            assert raw[:4] == b'glTF'
            ln = struct.unpack_from('<I', raw, 12)[0]
            self.j = json.loads(raw[20:20+ln])
            off = 20 + ln
            while off + 8 <= len(raw):
                bl, bt = struct.unpack_from('<I4s', raw, off)
                if bt == b'BIN\x00':
                    self.buffers.append(raw[off+8:off+8+bl])
                off += 8 + bl
        else:
            self.j = json.load(open(path, encoding='utf-8'))
            for b in self.j.get('buffers', []):
                uri = b['uri']
                if uri.startswith('data:'):
                    b64 = uri.split(',', 1)[1]
                    import base64
                    self.buffers.append(base64.b64decode(b64))
                else:
                    self.buffers.append(open(os.path.join(self.dir, uri), 'rb').read())

        self.jnode_name = []
        self.all_by_name = {}
        self.parents = {}
        for i, n in enumerate(self.j['nodes']):
            nm = n.get('name') or f'node_{i}'
            self.jnode_name.append(nm)
            if nm not in self.all_by_name:
                self.all_by_name[nm] = i
            for c in n.get('children', []):
                self.parents[c] = i
        self._G = {}

    def get_G(self, i):
        if i not in self._G:
            chain = []
            cur = i
            while cur is not None:
                chain.append(cur)
                cur = self.parents.get(cur)
            M = np.eye(4)
            for idx in reversed(chain):
                M = M @ node_local_matrix(self.j['nodes'][idx])
            self._G[i] = M
        return self._G[i]

    def read_acc(self, ai):
        a = self.j['accessors'][ai]
        if 'bufferView' not in a:
            ncomp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
            return np.zeros((a['count'], ncomp), dtype=np.float64)
        bv = self.j['bufferViews'][a['bufferView']]
        buf = self.buffers[bv.get('buffer', 0)]
        bo = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        ncomp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        dt_s, bsize = {5126: ('<f4', 4), 5123: ('<u2', 2), 5125: ('<u4', 4), 5121: ('u1', 1)}[a['componentType']]
        stride = bv.get('byteStride', ncomp * bsize)
        cnt = a['count']
        out = np.empty((cnt, ncomp), dtype=dt_s)
        for i in range(cnt):
            out[i] = np.frombuffer(buf, dtype=dt_s, count=ncomp, offset=bo + i*stride)
        return out

    def clean_bone_name(self, nm):
        # Sketchfab suffix e.g. 'mixamorig:Hips.183_195' or 'mixamorig:Hips_01' -> keep 'mixamorig:xxx'
        if nm and nm.startswith('mixamorig:') and '.' in nm:
            nm = nm.split('.')[0]
        # also non-prefixed mixamo names like 'mixamorigHips' -> normalize 'mixamorig:Hips'
        if nm and nm.startswith('mixamorig') and not nm.startswith('mixamorig:'):
            nm = 'mixamorig:' + nm[len('mixamorig'):]
        return nm

    def map_joint_to_game_name(self, jname, valid_game_names):
        jname = self.clean_bone_name(jname)
        # find original node index by raw name for parent walk
        raw_name = jname
        cur = self.all_by_name.get(jname)
        if cur is None:
            for idx, nm in enumerate(self.jnode_name):
                if self.clean_bone_name(nm) == jname:
                    cur = idx; break
        while cur is not None:
            nm = self.clean_bone_name(self.jnode_name[cur])
            if nm in valid_game_names:
                return nm
            cur = self.parents.get(cur)
        return 'mixamorig:Hips'

    def get_image_for_tex(self, tex_index):
        tex_obj = self.j['textures'][tex_index]
        src = tex_obj.get('source')
        if src is None and 'extensions' in tex_obj:
            for ext in tex_obj['extensions'].values():
                if isinstance(ext, dict) and 'source' in ext:
                    src = ext['source']; break
        if src is None:
            return None
        im = self.j['images'][src]
        if 'bufferView' in im:
            bv = self.j['bufferViews'][im['bufferView']]
            buf = self.buffers[bv.get('buffer', 0)]
            st = bv.get('byteOffset', 0)
            data = buf[st:st + bv['byteLength']]
            return Image.open(BytesIO(data)).convert('RGB')
        elif 'uri' in im:
            uri = im['uri']
            if uri.startswith('data:'):
                import base64
                return Image.open(BytesIO(base64.b64decode(uri.split(',', 1)[1]))).convert('RGB')
            return Image.open(os.path.join(self.dir, uri)).convert('RGB')
        return None

    def retarget_to_game(self, game_bone_mrel_by_name, game_bones_list, target_height=1.85):
        """Pure-meter, orthonormal-rotation retarget from source bind pose to game rest pose using artist weights."""
        valid = set(game_bones_list)
        gidx_of = {nm: i for i, nm in enumerate(game_bones_list)}
        parts = []
        mats = {}

        # estimate stature in v_local units from all skinned mesh POSITION bounds in v_local
        all_y = []
        for n in self.j['nodes']:
            if 'mesh' in n and 'skin' in n:
                for pr in self.j['meshes'][n['mesh']]['primitives']:
                    Vp = self.read_acc(pr['attributes']['POSITION'])
                    all_y.append(Vp[:, 1])
        yy = np.concatenate(all_y, axis=0)
        height_v = float(np.percentile(yy, 99.9) - np.percentile(yy, 0.1))
        unit_to_m = target_height / max(height_v, 1e-6)

        for mesh_node_idx, n in enumerate(self.j['nodes']):
            if 'mesh' not in n or 'skin' not in n:
                continue
            sk = self.j['skins'][n['skin']]
            ibms = np.array([m.reshape(4, 4).T for m in self.read_acc(sk['inverseBindMatrices'])], dtype=np.float64)
            inv_ibms = np.linalg.inv(ibms)
            sk_joint_names_raw = [self.jnode_name[jn] for jn in sk['joints']]

            pairs = []
            for k in range(len(sk['joints'])):
                gname = self.map_joint_to_game_name(sk_joint_names_raw[k], valid)
                # source joint bind matrix in v_local space = inv(IBM)
                # rotation axes in v_local space = ortho_rot(inv_ibm[:3,:3]), pivot in v_local = inv_ibm[:3,3]
                R_src_v = ortho_rot(inv_ibms[k][:3, :3])
                p_src_v = inv_ibms[k][:3, 3]
                R_game = ortho_rot(game_bone_mrel_by_name[gname][:3, :3])
                p_game = game_bone_mrel_by_name[gname][:3, 3]
                # maps v_local -> p_game + R_game @ R_src_v.T @ ((v_local - p_src_v) * unit_to_m)
                L_comb = R_game @ R_src_v.T * unit_to_m
                t_comb = p_game - L_comb @ p_src_v
                # pure rotation part for normals: R_game @ R_src_v.T
                R_nrm = R_game @ R_src_v.T
                pairs.append((gidx_of[gname], L_comb, t_comb, R_nrm))

            for prim in self.j['meshes'][n['mesh']]['primitives']:
                attrs = prim['attributes']
                Vloc = self.read_acc(attrs['POSITION']).astype(np.float64)
                Nloc = self.read_acc(attrs['NORMAL']).astype(np.float64) if 'NORMAL' in attrs else np.zeros_like(Vloc)
                UV_raw = self.read_acc(attrs['TEXCOORD_0']).astype(np.float64) if 'TEXCOORD_0' in attrs else np.zeros((len(Vloc), 2))
                J = self.read_acc(attrs['JOINTS_0']).astype(np.int64) if 'JOINTS_0' in attrs else np.zeros((len(Vloc), 4), dtype=np.int64)
                W = self.read_acc(attrs['WEIGHTS_0']).astype(np.float64) if 'WEIGHTS_0' in attrs else np.tile(np.array([[1.,0,0,0]]), (len(Vloc), 1))
                if 'JOINTS_1' in attrs and 'WEIGHTS_1' in attrs:
                    J = np.hstack([J, self.read_acc(attrs['JOINTS_1']).astype(np.int64)])
                    W = np.hstack([W, self.read_acc(attrs['WEIGHTS_1']).astype(np.float64)])
                W = W / np.maximum(W.sum(axis=1, keepdims=True), 1e-12)

                F = self.read_acc(prim['indices']).reshape(-1, 3).astype(np.int64) if 'indices' in prim else np.arange(len(Vloc), dtype=np.int64).reshape(-1, 3)
                UV = np.column_stack([UV_raw[:, 0], 1.0 - UV_raw[:, 1]])

                nv = len(Vloc)
                Vout = np.zeros_like(Vloc)
                Nout = np.zeros_like(Nloc)
                BW_idx = np.zeros((nv, 4), dtype=np.int64)
                BW_w = np.zeros((nv, 4), dtype=np.float64)

                for vi in range(nv):
                    vl = Vloc[vi]
                    acc = np.zeros(3); nacc = np.zeros(3); wmap = {}
                    for k in range(len(J[vi])):
                        jj = int(J[vi, k])
                        if jj < 0 or jj >= len(pairs):
                            continue
                        ww = float(W[vi, k])
                        if ww <= 1e-6:
                            continue
                        gi, Lc, tc, Rn = pairs[jj]
                        acc += ww * (Lc @ vl + tc)
                        nacc += ww * (Rn @ Nloc[vi])
                        wmap[gi] = wmap.get(gi, 0.0) + ww
                    Vout[vi] = acc
                    nl = np.linalg.norm(nacc)
                    Nout[vi] = nacc/nl if nl > 1e-10 else Nloc[vi]
                    top = sorted(wmap.items(), key=lambda x: -x[1])[:4]
                    st = sum(x[1] for x in top) or 1.0
                    for kk in range(4):
                        if kk < len(top):
                            BW_idx[vi, kk] = top[kk][0]
                            BW_w[vi, kk] = top[kk][1] / st

                keepF = [(int(a), int(b), int(c)) for a, b, c in F if a != b and b != c and a != c]
                F = np.array(keepF, dtype=np.int64)

                mat_idx = prim.get('material', 0)
                mt = self.j['materials'][mat_idx] if self.j.get('materials') and mat_idx < len(self.j['materials']) else {}
                mname = mt.get('name') or f'mat_{mat_idx}'
                if mname not in mats:
                    pbr = mt.get('pbrMetallicRoughness', {}) or {}
                    bct = pbr.get('baseColorTexture')
                    sg = mt.get('extensions', {}).get('KHR_materials_pbrSpecularGlossiness', {})
                    if bct is None and sg.get('diffuseTexture'):
                        bct = sg['diffuseTexture']
                    tex = None
                    if bct is not None and 'index' in bct:
                        try:
                            tex = self.get_image_for_tex(bct['index'])
                        except Exception:
                            tex = None
                    bcf = pbr.get('baseColorFactor') or sg.get('diffuseFactor') or [1, 1, 1, 1]
                    if bcf is None:
                        bcf = [1, 1, 1, 1]
                    mats[mname] = dict(
                        tex=tex, base_color=bcf,
                        metal=float(pbr.get('metallicFactor', 0.05) or 0.05),
                        rough=float(pbr.get('roughnessFactor', 0.85) or 0.85),
                    )
                parts.append(dict(name=f'{mname}_{len(parts)}', mat_name=mname, V=Vout, F=F, N=Nout, UV=UV,
                                  T=None, BW_idx=BW_idx, BW_w=BW_w))
        for p in parts:
            p['T'] = compute_tangents_simple(p['V'], p['N'], p['UV'], p['F'])
        return parts, mats


def compute_tangents_simple(V, N, UV, F):
    V = np.asarray(V, np.float64); N = np.asarray(N, np.float64)
    UV = np.asarray(UV, np.float64); F = np.asarray(F, np.int64)
    t_acc = np.zeros_like(V); b_acc = np.zeros_like(V)
    # vectorized tangent accumulation per face
    p0 = V[F[:, 0]]; p1 = V[F[:, 1]]; p2 = V[F[:, 2]]
    u0 = UV[F[:, 0]]; u1 = UV[F[:, 1]]; u2 = UV[F[:, 2]]
    e1 = p1 - p0; e2 = p2 - p0
    du1 = u1[:, 0] - u0[:, 0]; dv1 = u1[:, 1] - u0[:, 1]
    du2 = u2[:, 0] - u0[:, 0]; dv2 = u2[:, 1] - u0[:, 1]
    det = du1 * dv2 - du2 * dv1
    valid = np.abs(det) > 1e-12
    r = np.where(valid, 1.0 / np.where(valid, det, 1.0), 0.0)
    T = (e1 * dv2[:, None] - e2 * dv1[:, None]) * r[:, None]
    B = (-e1 * du2[:, None] + e2 * du1[:, None]) * r[:, None]
    np.add.at(t_acc, F[:, 0], T); np.add.at(t_acc, F[:, 1], T); np.add.at(t_acc, F[:, 2], T)
    np.add.at(b_acc, F[:, 0], B); np.add.at(b_acc, F[:, 1], B); np.add.at(b_acc, F[:, 2], B)
    TW = np.zeros((len(V), 4), dtype=np.float64)
    # vectorized orthonormalize
    dnt = np.sum(N * t_acc, axis=1, keepdims=True)
    t = t_acc - dnt * N
    nl = np.linalg.norm(t, axis=1)
    # fallback for small tangents
    small = nl < 1e-10
    if np.any(small):
        # simple loop for small set
        for idx in np.where(small)[0]:
            ni = N[idx]
            ref = np.array([1.0, 0.0, 0.0]) if abs(ni[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
            ti = ref - np.dot(ni, ref) * ni
            t[idx] = ti / (np.linalg.norm(ti) or 1.0)
        nl = np.linalg.norm(t, axis=1)
    t /= np.maximum(nl[:, None], 1e-12)
    w = np.where(np.sum(np.cross(N, t) * b_acc, axis=1) >= 0, 1.0, -1.0)
    TW[:, :3] = t
    TW[:, 3] = w
    return TW
