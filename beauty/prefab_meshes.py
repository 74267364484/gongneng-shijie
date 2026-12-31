import numpy as np
from UnityPy.helpers.MeshHelper import MeshHandler
from model_io import Part

def quat_mat(q):
    x,y,z,w = q['x'],q['y'],q['z'],q['w']
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w),   2*(x*z+y*w),   0],
        [2*(x*y+z*w),   1-2*(x*x+z*z), 2*(y*z-x*w),   0],
        [2*(x*z-y*w),   2*(y*z+x*w),   1-2*(x*x+y*y), 0],
        [0,0,0,1]], dtype=np.float64)

def trs_mat(p, s, r):
    M = quat_mat(r)
    S = np.diag([s['x'], s['y'], s['z'], 1.0])
    T = np.eye(4); T[:3,3] = [p['x'],p['y'],p['z']]
    return T @ M @ S

class PrefabInspector:
    def __init__(self, env):
        self.env = env
        self.by_file = {}
        for o in env.objects:
            self.by_file.setdefault(o.assets_file.name, {})[o.path_id] = o
        self.exts = {}
        for fn, mp in self.by_file.items():
            af = next(iter(mp.values())).assets_file
            self.exts[fn] = [(e.path or '').replace('\\','/').split('/')[-1] for e in af.externals]
        self.trs = {}
        self.tr_tt = {}
        self.tr_of_go = {}
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name == 'Transform':
                    d = o.read_typetree()
                    self.trs[(fn,pid)] = o
                    self.tr_tt[(fn,pid)] = d
                    self.tr_of_go[(fn, d['m_GameObject']['m_PathID'])] = (fn,pid)
        self.children = {}
        for k, d in self.tr_tt.items():
            fo = self.resolve(k[0], d['m_Father'].get('m_FileID',0), d['m_Father'].get('m_PathID',0)) if d['m_Father'].get('m_PathID') else None
            pk = (fo.assets_file.name, fo.path_id) if fo is not None and fo.type.name == 'Transform' else None
            self.children.setdefault(pk, []).append(k)

    def resolve(self, af_name, fid, pid):
        if not pid: return None
        if fid == 0: return self.by_file.get(af_name, {}).get(pid)
        arr = self.exts.get(af_name, [])
        if not (1 <= fid <= len(arr)): return None
        b = arr[fid-1]
        return self.by_file.get(b, {}).get(pid)

    def root_gameobjects(self):
        out = {}
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name != 'GameObject': continue
                tk = self.tr_of_go.get((fn, pid))
                if tk is None: continue
                d = self.tr_tt[tk]
                fp = d['m_Father'].get('m_PathID', 0)
                if not fp:
                    out.setdefault(o.read_typetree().get('m_Name',''), []).append((fn,pid,tk))
        return out

    def chain_mat_to_root(self, root_tk, tk):
        # build chain from root_tk down to tk (tk must be descendant of root_tk)
        chain = []
        cur = tk
        while cur is not None:
            chain.append(cur)
            if cur == root_tk: break
            d = self.tr_tt[cur]
            fo = self.resolve(cur[0], d['m_Father'].get('m_FileID',0), d['m_Father'].get('m_PathID',0)) if d['m_Father'].get('m_PathID') else None
            cur = (fo.assets_file.name, fo.path_id) if fo is not None and fo.type.name == 'Transform' else None
        M = np.eye(4)
        for k in reversed(chain):
            d = self.tr_tt[k]
            M = M @ trs_mat(d['m_LocalPosition'], d['m_LocalScale'], d['m_LocalRotation'])
        return M

    def get_subtree_mesh_parts(self, root_go_key):
        fn, gp = root_go_key
        root_tk = self.tr_of_go[(fn, gp)]
        # root transform matrix relative to root = identity -> compute local-to-root matrix for each child node
        stack = [root_tk]
        parts = []
        meta = []
        while stack:
            cur = stack.pop()
            stack.extend(self.children.get(cur, []))
            d = self.tr_tt[cur]
            cgp = d['m_GameObject']['m_PathID']
            go = self.by_file[cur[0]].get(cgp)
            if go is None: continue
            gtt = go.read_typetree()
            mfs = []; mrs = []; smrs = []
            for cp in gtt['m_Component']:
                ptr = cp['component'] if isinstance(cp,dict) else cp
                co = self.resolve(cur[0], ptr.get('m_FileID',0), ptr.get('m_PathID',0))
                if co is None: continue
                if co.type.name == 'MeshFilter': mfs.append(co)
                elif co.type.name == 'MeshRenderer': mrs.append(co)
                elif co.type.name == 'SkinnedMeshRenderer': smrs.append(co)
            if smrs:
                # for skinned don't include in prefab weapon body bounds
                continue
            for mf in mfs:
                mftt = mf.read_typetree()
                mo = self.resolve(cur[0], mftt['m_Mesh'].get('m_FileID',0), mftt['m_Mesh'].get('m_PathID',0))
                if mo is None or mo.type.name != 'Mesh': continue
                md = mo.read()
                mh = MeshHandler(md); mh.process()
                if not mh.m_Vertices or not mh.m_VertexCount: continue
                V = np.array(mh.m_Vertices, dtype=np.float64)
                N = np.array(mh.m_Normals, dtype=np.float64) if mh.m_Normals and len(mh.m_Normals)==len(V) else None
                # local-to-root matrix (chain from root_tk excluding root's own local matrix: compute node M down from root child)
                # find chain root_tk -> cur and multiply matrices below root_tk (excluding root_tk local)
                chain = []
                c2 = cur
                while c2 is not None and c2 != root_tk:
                    chain.append(c2)
                    dd = self.tr_tt[c2]
                    fo = self.resolve(c2[0], dd['m_Father'].get('m_FileID',0), dd['m_Father'].get('m_PathID',0)) if dd['m_Father'].get('m_PathID') else None
                    c2 = (fo.assets_file.name, fo.path_id) if fo is not None and fo.type.name == 'Transform' else None
                L = np.eye(4)
                for k in reversed(chain):
                    dd = self.tr_tt[k]
                    L = L @ trs_mat(dd['m_LocalPosition'], dd['m_LocalScale'], dd['m_LocalRotation'])
                Vw = (np.c_[V, np.ones(len(V))] @ L.T)[:, :3]
                if N is not None:
                    R = L[:3,:3]
                    try: Nw = N @ np.linalg.inv(R).T
                    except Exception: Nw = N
                    nl = np.linalg.norm(Nw,axis=1,keepdims=True); nl[nl<1e-12]=1.0
                    Nw = Nw / nl
                tris_by_sub = mh.get_triangles()  # list per submesh of list of (a,b,c)
                mats = []
                mat_cols = []
                mat_names = []
                for mr in mrs:
                    mrt = mr.read_typetree()
                    for mp in mrt.get('m_Materials', []):
                        mo_mat = self.resolve(cur[0], mp.get('m_FileID',0), mp.get('m_PathID',0))
                        if mo_mat:
                            mt = mo_mat.read_typetree()
                            mn = mt.get('m_Name','')
                            col = (0.5,0.5,0.5)
                            for cp2 in mt.get('m_SavedProperties',{}).get('m_Colors',[]):
                                k2 = cp2[0] if isinstance(cp2,(list,tuple)) else cp2['first']
                                v2 = cp2[1] if isinstance(cp2,(list,tuple)) else cp2['second']
                                if k2 == '_Color' and isinstance(v2,dict):
                                    col = (v2.get('r',0.5), v2.get('g',0.5), v2.get('b',0.5))
                            mat_names.append(mn)
                            # tint wood / green / metal visually for preview
                            ln = mn.lower()
                            if 'wood' in ln: col = (0.48,0.24,0.11)
                            elif 'green' in ln or 'panzerfaust' in ln: col = (0.25,0.30,0.18)
                            elif 'silver' in ln or 'light' in ln: col = (0.55,0.56,0.58)
                            elif 'black' in ln or 'metal' in ln or 'dark' in ln: col = (0.14,0.15,0.17)
                            mat_cols.append(col)
                        else:
                            mat_names.append(None); mat_cols.append((0.5,0.5,0.5))
                if not mat_names: mat_names=['default']; mat_cols=[(0.4,0.42,0.45)]
                # one Part per submesh so material color maps correctly
                for si, tlist in enumerate(tris_by_sub):
                    if not tlist: continue
                    T = np.array(tlist, dtype=np.int64)
                    pcol = mat_cols[min(si, len(mat_cols)-1)]
                    pname = mat_names[min(si, len(mat_names)-1)]
                    uv = np.array(mh.m_UV0, dtype=np.float64) if mh.m_UV0 and len(mh.m_UV0)==len(V) else None
                    parts.append(Part(f"{gtt['m_Name']}.{pname}", Vw, T, uvs=uv, normals=Nw, color=pcol))
                # renderer info record
                mn = (np.min(Vw,axis=0), np.max(Vw,axis=0))
                local_mn = np.min(V,axis=0); local_mx = np.max(V,axis=0)
                meta.append({
                    'go_name': gtt['m_Name'], 'go_pid': cgp, 'go_key': [cur[0], cgp],
                    'mf_key': [mf.assets_file.name, mf.path_id],
                    'mesh_key': [mo.assets_file.name, mo.path_id], 'mesh_name': md.m_Name,
                    'mr_keys': [[mr.assets_file.name, mr.path_id] for mr in mrs],
                    'localAABB_center': [(local_mn[i]+local_mx[i])*0.5 for i in range(3)],
                    'localAABB_ext': [(local_mx[i]-local_mn[i])*0.5 for i in range(3)],
                    'rootMin': [float(mn[0][i]) for i in range(3)],
                    'rootMax': [float(mn[1][i]) for i in range(3)],
                    'rootCenter': [float((mn[0][i]+mn[1][i])*0.5) for i in range(3)],
                    'rootSize': [float(mn[1][i]-mn[0][i]) for i in range(3)],
                    'mats': mat_names,
                    'L_local_to_root': L.tolist(),
                    'subCount': len(tris_by_sub),
                    'triCount': sum(len(x) for x in tris_by_sub),
                    'isHand': ('hand' in gtt['m_Name'].lower() or any('hands' in m.lower() or 'poly solider' in m.lower() for m in mat_names)),
                })
        return parts, meta
