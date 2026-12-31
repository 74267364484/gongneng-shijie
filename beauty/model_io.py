import os, math
import numpy as np
from PIL import Image, ImageDraw

class Part:
    def __init__(self, name, verts, faces, uvs=None, normals=None, color=(0.7,0.7,0.7), tex=None, norm_tex=None, metal=0.0, rough=0.6):
        self.name = name
        self.verts = np.asarray(verts, dtype=np.float64)       # N x 3
        self.faces = np.asarray(faces, dtype=np.int64)         # M x 3
        self.uvs = None if uvs is None else np.asarray(uvs, dtype=np.float64)  # N x 2 (Unity bottom-left convention)
        self.normals = None if normals is None else np.asarray(normals, dtype=np.float64)  # N x 3
        self.color = tuple(color[:3])
        self.tex = tex            # PIL.Image RGB/RGBA or None
        self.norm_tex = norm_tex  # PIL.Image RGB or None
        self.metal = float(metal)
        self.rough = float(rough)

def parse_mtl(mtl_path):
    mats = {}
    cur = None
    if not mtl_path or not os.path.exists(mtl_path):
        return mats
    base = os.path.dirname(mtl_path)
    for line in open(mtl_path, encoding='utf-8', errors='ignore'):
        st = line.strip()
        if not st or st.startswith('#'): continue
        ps = st.split()
        k = ps[0].lower()
        if k == 'newmtl' and len(ps) >= 2:
            cur = ps[1]
            mats[cur] = {'color': (0.75,0.75,0.75), 'tex': None}
        elif cur and k == 'kd' and len(ps) >= 4:
            try: mats[cur]['color'] = tuple(max(0.0,min(1.0,float(x))) for x in ps[1:4])
            except Exception: pass
        elif cur and k in ('map_kd','map_diffuse') and len(ps) >= 2:
            rel = ps[-1]
            for cand in (os.path.join(base, rel), os.path.join(base, rel.replace('\\','/'))):
                if os.path.exists(cand):
                    try: mats[cur]['tex'] = Image.open(cand).convert('RGBA')
                    except Exception: pass
                    break
    return mats

def _compute_normals(v, f):
    fn = np.zeros_like(f, dtype=np.float64)
    a = v[f[:,0]]; b = v[f[:,1]]; c = v[f[:,2]]
    cr = np.cross(b - a, c - a)
    vn = np.zeros_like(v, dtype=np.float64)
    for j in range(3):
        np.add.at(vn, f[:,j], cr)
    ln = np.linalg.norm(vn, axis=1, keepdims=True)
    ln[ln < 1e-12] = 1.0
    vn /= ln
    return vn

def parse_obj(path):
    base_dir = os.path.dirname(path)
    mtl_libs = []
    raw = open(path, encoding='utf-8', errors='ignore').read().splitlines()
    for l in raw:
        st = l.strip()
        if st.lower().startswith('mtllib '):
            mtl_libs.extend(st.split()[1:])
    mats = {}
    for ml in mtl_libs:
        mtl_p = os.path.join(base_dir, ml)
        if not os.path.exists(mtl_p):
            # case-insensitive search in base_dir
            for fn in os.listdir(base_dir):
                if fn.lower() == ml.lower():
                    mtl_p = os.path.join(base_dir, fn); break
        for k, v in parse_mtl(mtl_p).items():
            mats.setdefault(k, v)

    vs = []; vts = []; vns = []
    # current groups keyed by (mat_name, group_name)
    groups = {}
    order = []
    cur_mat = 'default'
    cur_grp = 'part'
    def get_g():
        key = (cur_mat, cur_grp)
        if key not in groups:
            groups[key] = {'vd': {}, 'verts': [], 'uvs': [], 'norms': [], 'faces': []}
            order.append(key)
        return groups[key]
    def vid(tok):
        parts = tok.split('/')
        vi = int(parts[0]); vi = vi - 1 if vi > 0 else len(vs) + vi
        ti = None; ni = None
        if len(parts) >= 2 and parts[1]:
            ti = int(parts[1]); ti = ti - 1 if ti > 0 else len(vts) + ti
        if len(parts) >= 3 and parts[2]:
            ni = int(parts[2]); ni = ni - 1 if ni > 0 else len(vns) + ni
        return (vi, ti, ni)
    def add_v(key, tok):
        g = groups[key] if isinstance(key, tuple) and key in groups else None
        return None

    for l in raw:
        st = l.strip()
        if not st or st.startswith('#'): continue
        ps = st.split()
        tag = ps[0].lower()
        if tag == 'v' and len(ps) >= 4:
            try: vs.append((float(ps[1]), float(ps[2]), float(ps[3])))
            except Exception: pass
        elif tag == 'vt' and len(ps) >= 3:
            try: vts.append((float(ps[1]), float(ps[2])))
            except Exception: pass
        elif tag == 'vn' and len(ps) >= 4:
            try: vns.append((float(ps[1]), float(ps[2]), float(ps[3])))
            except Exception: pass
        elif tag == 'usemtl' and len(ps) >= 2:
            cur_mat = ps[1]
        elif tag in ('o','g') and len(ps) >= 2:
            cur_grp = '_'.join(ps[1:])[:40]
        elif tag == 'f' and len(ps) >= 4:
            g = get_g()
            idxs = []
            for tok in ps[1:]:
                k = vid(tok)
                if k not in g['vd']:
                    vi, ti, ni = k
                    if not (0 <= vi < len(vs)): continue
                    g['vd'][k] = len(g['verts'])
                    g['verts'].append(vs[vi])
                    g['uvs'].append(vts[ti] if (ti is not None and 0 <= ti < len(vts)) else (0.0, 0.0))
                    g['norms'].append(vns[ni] if (ni is not None and 0 <= ni < len(vns)) else None)
                idxs.append(g['vd'][k])
            for i in range(1, len(idxs)-1):
                tri = (idxs[0], idxs[i], idxs[i+1])
                # skip degenerate
                if tri[0] != tri[1] and tri[1] != tri[2] and tri[0] != tri[2]:
                    g['faces'].append(tri)

    parts = []
    for key in order:
        g = groups[key]
        f = np.array(g['faces'], dtype=np.int64)
        if len(f) == 0: continue
        v = np.array(g['verts'], dtype=np.float64)
        mat_info = mats.get(key[0], {})
        # if no explicit normals in file, compute smooth area-weighted normals
        has_all_n = len(g['norms']) == len(g['verts']) and all(x is not None for x in g['norms'])
        if has_all_n:
            vn = np.array(g['norms'], dtype=np.float64)
            nl = np.linalg.norm(vn, axis=1, keepdims=True); nl[nl<1e-12]=1.0
            vn = vn / nl
        else:
            vn = _compute_normals(v, f)
        uvs = np.array(g['uvs'], dtype=np.float64)
        # check if all uv are zero (no real UVs)
        if len(vts) == 0 or (np.max(np.abs(uvs)) < 1e-9):
            uvs = _box_uv(v)
        # sub-simplify group name: prefer material name when multiple groups share it
        nm = key[0] if key[0] != 'default' else key[1]
        parts.append(Part(nm, v, f, uvs, vn, color=mat_info.get('color',(0.72,0.72,0.72)), tex=mat_info.get('tex')))
    return parts

def _box_uv(v):
    mn = v.min(axis=0); mx = v.max(axis=0)
    span = np.maximum(mx - mn, 1e-9)
    n = np.abs(_compute_normals(v, np.array([[0,0,0]]))) if False else None
    # triplanar UV based on vertex position relative to dominant local axes — for non-zero UV meshes fallback: use XZ/Y projection scaled to [0,1]
    # choose two axes spanning widest extent
    ax = np.argsort(span)[::-1]
    i0, i1 = ax[0], ax[1]
    u = (v[:, i0] - mn[i0]) / span[i0]
    vv = (v[:, i1] - mn[i1]) / span[i1]
    return np.stack([u, vv], axis=1)

def load_gltf_parts(path):
    import trimesh
    loaded = trimesh.load(path, process=False)
    parts = []
    if isinstance(loaded, trimesh.Trimesh):
        geoms = [(None, loaded, np.eye(4))]
    else:
        geoms = []
        for node_name in loaded.graph.nodes_geometry:
            T, geom_name = loaded.graph[node_name]
            g = loaded.geometry[geom_name]
            geoms.append((node_name, g, T))
    # merge by material to reduce submesh count while preserving distinct textures
    by_mat = {}
    order = []
    for node_name, g, T in geoms:
        m = getattr(g, 'visual', None)
        mat = getattr(m, 'material', None)
        mname = getattr(mat, 'name', None) or str(node_name or 'part')
        tex_img = None
        nor_img = None
        base_col = (0.75,0.75,0.75)
        metal = 0.2; rough = 0.65
        if mat is not None:
            # trimesh PBRMaterial
            bt = getattr(mat, 'baseColorTexture', None)
            nt = getattr(mat, 'normalTexture', None)
            if bt is not None:
                try: tex_img = bt.convert('RGB')
                except Exception: pass
            if nt is not None:
                try: nor_img = nt.convert('RGB')
                except Exception: pass
            bcf = getattr(mat, 'baseColorFactor', None)
            if bcf is not None and len(bcf) >= 3:
                arr = np.array(bcf[:3], dtype=float)
                if arr.max() > 1.0: arr /= 255.0
                base_col = tuple(float(x) for x in arr)
            mv = getattr(mat, 'metallicFactor', None)
            rv = getattr(mat, 'roughnessFactor', None)
            if mv is not None: metal = float(mv)
            if rv is not None: rough = float(rv)
        key = (mname, tex_img is not None and id(tex_img) or 0, base_col)
        # group strictly by material name + base color for consistency
        key = (mname, base_col)
        V = np.array(g.vertices, dtype=np.float64)
        # apply 4x4 node transform
        if T is not None:
            Vh = np.c_[V, np.ones(len(V))]
            V = (Vh @ np.array(T).T)[:, :3]
        F = np.array(g.faces, dtype=np.int64)
        uv = None
        if getattr(g.visual, 'kind', None) == 'texture' and getattr(g.visual, 'uv', None) is not None:
            uv = np.array(g.visual.uv, dtype=np.float64).copy()
            # trimesh gltf loader already flips v -> bottom-left convention (verified line 1730)
        N = np.array(g.vertex_normals, dtype=np.float64) if len(g.vertex_normals)==len(g.vertices) else None
        # transform normals by inverse transpose rotation
        if N is not None and T is not None:
            R = np.array(T)[:3,:3]
            try: ni = np.linalg.inv(R).T
            except Exception: ni = R
            N = N @ ni.T
            nl = np.linalg.norm(N,axis=1,keepdims=True); nl[nl<1e-12]=1.0
            N = N / nl
        if key not in by_mat:
            by_mat[key] = {'v':[], 'f':[], 'uv':[], 'n':[], 'off':0, 'base_col':base_col, 'tex':tex_img, 'nor':nor_img, 'metal':metal, 'rough':rough, 'name':mname}
            order.append(key)
        b = by_mat[key]
        b['v'].append(V)
        b['f'].append(F + b['off'])
        if uv is not None: b['uv'].append(uv)
        else: b['uv'].append(_box_uv(V))
        if N is not None: b['n'].append(N)
        else: b['n'].append(np.zeros((len(V),3)))
        b['off'] += len(V)
    for k in order:
        b = by_mat[k]
        parts.append(Part(b['name'], np.vstack(b['v']), np.vstack(b['f']), np.vstack(b['uv']), np.vstack(b['n']), color=b['base_col'], tex=b['tex'], norm_tex=b['nor'], metal=b['metal'], rough=b['rough']))
    return parts

def load_model_parts(path):
    if path.lower().endswith('.obj'):
        return parse_obj(path)
    elif path.lower().endswith(('.gltf','.glb')):
        return load_gltf_parts(path)
    raise ValueError(path)

# ---------------- Software textured rasterizer (z-buffer, Lambert + rim spec) ----------------
def _raster_part(img_arr, zbuf, part, M_view, W, H):
    V = np.asarray(part.verts, dtype=np.float64)
    vh = np.c_[V, np.ones(len(V))] @ M_view.T
    v = vh[:, :3]
    F = part.faces
    N = part.normals
    uv = part.uvs
    tex_arr = None
    if part.tex is not None:
        t = part.tex.convert('RGB')
        # cap texture to 1024 for preview speed
        if max(t.size) > 1024:
            t2 = t.copy(); t2.thumbnail((1024,1024)); t = t2
        tex_arr = np.asarray(t, dtype=np.float32) / 255.0
    th, tw = (tex_arr.shape[:2] if tex_arr is not None else (0,0))

    # camera direction in view space is -Z? Use view matrix mapping camera at (0,0,camDist) looking toward origin -> +Z toward viewer or -Z? Let's use camera-space where camera at origin looking down -Z:
    # define M_view as world-to-camera (right, up, -forward), projection x' = x / (-z) * f + cx
    camz = -v[:, 2]
    # project
    fov_s = W * 0.95
    px = v[:, 0] / np.maximum(camz, 1e-4) * fov_s + W * 0.5
    py = -v[:, 1] / np.maximum(camz, 1e-4) * fov_s + H * 0.5
    # light dir in camera space (from top-left-front toward object)
    L = np.array([-0.45, 0.65, -0.6]); L /= np.linalg.norm(L)

    # Precompute face normals in camera space for flat fallback and shading
    p0 = v[F[:,0]]; p1 = v[F[:,1]]; p2 = v[F[:,2]]
    fn = np.cross(p1 - p0, p2 - p0)
    fn_len = np.linalg.norm(fn, axis=1, keepdims=True)
    fn_len[fn_len < 1e-12] = 1.0
    fn /= fn_len

    base_rgb = np.array(part.color, dtype=np.float32)

    # iterate triangles (sort back to front optional since zbuffer)
    for ti in range(len(F)):
        i0, i1, i2 = F[ti]
        if camz[i0] < 0.01 or camz[i1] < 0.01 or camz[i2] < 0.01:
            continue
        x0, y0 = px[i0], py[i0]
        x1, y1 = px[i1], py[i1]
        x2, y2 = px[i2], py[i2]
        area = (x1 - x0)*(y2 - y0) - (y1 - y0)*(x2 - x0)
        if abs(area) < 0.25:
            continue
        xmin = max(0, int(math.floor(min(x0, x1, x2))))
        xmax = min(W - 1, int(math.ceil(max(x0, x1, x2))))
        ymin = max(0, int(math.floor(min(y0, y1, y2))))
        ymax = min(H - 1, int(math.ceil(max(y0, y1, y2))))
        if xmin > xmax or ymin > ymax:
            continue
        # backface cull disabled (handle two-sided) — flip shading normal toward camera
        n = fn[ti]
        if n[2] < 0: n = -n  # point toward viewer (+Z in camera space since camera looks down -Z? viewer is at +Z so vector to viewer = (0,0,1) -> dot with n should >0 => n[2]>0!)
        # recompute: vector to viewer is (0,0,1); n[2] > 0 faces viewer
        n = fn[ti] if fn[ti][2] >= 0 else -fn[ti]
        lam = max(0.0, float(np.dot(n, -L)))  # L points from light to scene? Use light position dir
        # simpler light from camera-top-left:
        ldir = np.array([-0.35, 0.5, 0.8]); ldir /= np.linalg.norm(ldir)
        lam = max(0.0, float(np.dot(n, ldir)))
        diff = 0.32 + 0.68 * lam
        spec = max(0.0, lam) ** 24 * (0.12 + 0.35 * part.metal)

        inv_area = 1.0 / area
        ys, xs = np.mgrid[ymin:ymax+1, xmin:xmax+1]
        xs_f = xs + 0.5; ys_f = ys + 0.5
        w0 = ((x1 - xs_f)*(y2 - ys_f) - (y1 - ys_f)*(x2 - xs_f)) * inv_area
        w1 = ((x2 - xs_f)*(y0 - ys_f) - (y2 - ys_f)*(x0 - xs_f)) * inv_area
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-5) & (w1 >= -1e-5) & (w2 >= -1e-5)
        if not np.any(inside):
            continue
        # perspective-correct depth: 1/z interpolation
        iz0, iz1, iz2 = 1.0/camz[i0], 1.0/camz[i1], 1.0/camz[i2]
        iz = w0*iz0 + w1*iz1 + w2*iz2
        zval = 1.0 / np.maximum(iz, 1e-9)
        sub_z = zbuf[ymin:ymax+1, xmin:xmax+1]
        upd = inside & (zval < sub_z)
        if not np.any(upd):
            continue
        sub_z[upd] = zval[upd]

        if tex_arr is not None and uv is not None:
            # interpolate perspective-correct uv
            u0,v0 = uv[i0]; u1,v1 = uv[i1]; u2,v2 = uv[i2]
            u = (w0*u0*iz0 + w1*u1*iz1 + w2*u2*iz2) / np.maximum(iz, 1e-9)
            vv = (w0*v0*iz0 + w1*v1*iz1 + w2*v2*iz2) / np.maximum(iz, 1e-9)
            u = np.mod(u, 1.0)
            # repeat wrap; v bottom-left origin -> image y = (1-v)*(H-1)
            u = np.clip(u, 0.0, 0.9999)
            vv = np.clip(vv, 0.0, 0.9999)
            tx = (u * tw).astype(np.int32) % tw
            ty = np.clip(((1.0 - vv) * th).astype(np.int32), 0, th-1)
            pix = tex_arr[ty[upd], tx[upd]] * (base_rgb * 1.15 if part.tex.mode != 'RGB' else np.minimum(base_rgb*1.5, 1.0))
            # if base color near grey (0.75) or white, don't darken texture: check
            if part.color[0] > 0.65 and part.color[1] > 0.65 and part.color[2] > 0.65:
                pix = tex_arr[ty[upd], tx[upd]]
        else:
            pix = np.broadcast_to(base_rgb, (int(np.sum(upd)), 3)).copy()
        shaded = np.clip(pix * diff + spec, 0.0, 1.0) * 255.0
        sub_img = img_arr[ymin:ymax+1, xmin:xmax+1]
        sub_img[upd] = shaded.astype(np.uint8)

def render_model_tile(parts, size=(360, 300), azim_deg=35, elev_deg=18, title=None):
    W, H = size
    # gather all vertices world bounds
    allV = np.vstack([p.verts for p in parts if len(p.verts)])
    mn = allV.min(axis=0); mx = allV.max(axis=0)
    center = (mn + mx) * 0.5
    dims = mx - mn
    max_dim = max(float(np.max(dims)), 1e-6)

    az = math.radians(azim_deg); el = math.radians(elev_deg)
    # camera direction from center: we define camera position in object space
    dir_v = np.array([math.cos(el)*math.sin(az), math.sin(el), math.cos(el)*math.cos(az)])
    cam_dist = max_dim * 2.6
    cam_pos = center + dir_v * cam_dist
    forward = (center - cam_pos); forward /= np.linalg.norm(forward)  # camera looks along forward
    up_ref = np.array([0.0, 1.0, 0.0])
    right = np.cross(forward, up_ref)
    if np.linalg.norm(right) < 1e-6: right = np.array([1.0,0.0,0.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    # world-to-camera: x_cam = dot(p-cam, right), y_cam = dot(p-cam, up), z_cam = dot(p-cam, -forward) (since viewer looks down -Z in our raster)
    # so camz = dot(p-cam, forward)
    R = np.stack([right, up, forward], axis=0)
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = -R @ cam_pos
    # In raster code camz = -z_cam, z_cam = dot(p-cam, forward) -> z_cam is negative in front! Fix: put third row = -forward so z_cam negative in front, camz = -z_cam = dot(p-cam,forward) positive.
    M[2, :3] = -forward
    M[2, 3] = float(np.dot(forward, cam_pos))

    img = np.zeros((H, W, 3), dtype=np.uint8)
    # nice dark gradient background
    bg = np.linspace(42, 20, H).astype(np.uint8)[:, None]
    img[:, :, 0] = (bg * 0.9).astype(np.uint8)
    img[:, :, 1] = bg
    img[:, :, 2] = (bg * 1.18).astype(np.uint8)
    zbuf = np.full((H, W), np.inf, dtype=np.float64)
    for p in parts:
        _raster_part(img, zbuf, p, M, W, H)
    im = Image.fromarray(img)
    return im
