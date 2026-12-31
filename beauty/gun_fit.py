import numpy as np
from PIL import Image
from model_io import Part, load_model_parts, _compute_normals

# Material visual archetypes for preview and Unity material creation
ARCH_WOOD = 'wood'
ARCH_STEEL = 'steel'
ARCH_DARKSTEEL = 'darksteel'
ARCH_BRIGHT = 'silver'
ARCH_OLIVE = 'olive'
ARCH_OLIVE_DARK = 'olive_dark'
ARCH_BRASS = 'brass'
ARCH_GLASS = 'glass'
ARCH_BAKELITE = 'bakelite'

def classify_part_arch(name, color, is_textured=False):
    if is_textured: return 'rawtex'
    n = (name or '').lower()
    if 'glass' in n or 'lens' in n: return ARCH_GLASS
    if 'bullet' in n and ('yellow' in n or 'brass' in n or 'orange' in n): return ARCH_BRASS
    if 'bala' in n and 'carregador' not in n: return ARCH_BRASS
    if 'wood' in n or 'stock' in n or 'madeira' in n:
        if 'dark' in n: return ARCH_WOOD
        return ARCH_WOOD
    if 'olive' in n or 'green' in n:
        return ARCH_OLIVE
    if 'bright' in n or 'silver' in n or 'lightmetal' in n or 'chrome' in n:
        return ARCH_BRIGHT
    if 'darkmetal' in n or 'black' in n or 'darker' in n:
        return ARCH_DARKSTEEL
    if 'metal' in n or 'steel' in n or 'barrel' in n or 'main' in n:
        if 'light' in n: return ARCH_BRIGHT
        return ARCH_STEEL
    return ARCH_STEEL

def wood_vs_metal_spatial_split(part, z_min, z_max, barrel_y, style='bolt'):
    """Split a single-material gun part's triangles into wood vs metal by spatial location."""
    V = part.verts
    F = part.faces
    L = max(z_max - z_min, 1e-6)
    # triangle centroids
    tc = V[F].mean(axis=1)
    zn = (tc[:, 2] - z_min) / L
    yrel = (tc[:, 1] - barrel_y) / L  # relative to barrel line scaled by gun length
    if style == 'pistol':
        # pistol grip wood at rear-bottom, slide/barrel metal; bakelite grip
        is_wood = (zn < 0.38) & (yrel < -0.12)
        return [(f, ARCH_WOOD if w else ARCH_DARKSTEEL) for f, w in zip(F, is_wood)], None
    elif style == 'stg44':
        # STG44 wooden buttstock rear ~30%; stamped receiver & barrel steel; bakelite lower handguard optional
        is_wood = (zn < 0.27) & (yrel < 0.12)
        return [(f, ARCH_WOOD if w else ARCH_DARKSTEEL) for f, w in zip(F, is_wood)], None
    elif style == 'smg_wood':
        # wooden stock rear + lower handguard under barrel
        is_wood = ((zn < 0.32) & (yrel < 0.1)) | ((zn < 0.55) & (yrel < -0.03) & (yrel > -0.14))
        return [(f, ARCH_WOOD if w else ARCH_DARKSTEEL) for f, w in zip(F, is_wood)], None
    else:
        # classic bolt rifle: buttstock (rear 32%, below top comb) + wooden forend under barrel up to ~64%
        is_wood = ((zn < 0.33) & (yrel < 0.22)) | ((zn < 0.63) & (yrel < -0.012) & (yrel > -0.085))
        return [(f, ARCH_WOOD if w else ARCH_DARKSTEEL) for f, w in zip(F, is_wood)], None

def group_parts_for_model(parts, arch_hint=None, split_style=None, solid_arch=None):
    out = []
    for p in parts:
        if len(p.faces) == 0: continue
        p2 = Part(p.name, p.verts, p.faces, p.uvs, p.normals, p.color, p.tex, p.norm_tex, p.metal, p.rough)
        if solid_arch is not None:
            p2.arch = solid_arch
            p2.uv_mode = 'keep' if (p.tex is not None and solid_arch == 'rawtex') else 'box'
            out.append(p2)
            continue
        if p.tex is not None:
            p2.arch = 'rawtex'
            p2.uv_mode = 'keep'
            out.append(p2)
            continue
        if arch_hint == 'spatial' or (len(parts) == 1 and split_style):
            p2.spatial_style = split_style or 'bolt'
            p2.arch = ARCH_DARKSTEEL
            p2.uv_mode = 'box'
            out.append(p2)
            continue
        ar = classify_part_arch(p.name, p.color)
        p2.arch = ar
        p2.uv_mode = 'keep' if (p.tex is not None) else 'box'
        out.append(p2)
    return out

def apply_spatial_splits(parts):
    """Must be called AFTER normalize_to_canonical (barrel line y=0, length=1 along Z, muzzle at z=1)."""
    out = []
    for p in parts:
        st = getattr(p, 'spatial_style', None)
        if not st:
            out.append(p)
            continue
        V = p.verts; F = p.faces
        tc = V[F].mean(axis=1)
        zn = tc[:, 2]  # 0=stock rear, 1=muzzle
        yrel = tc[:, 1]  # relative to barrel axis y=0
        if st == 'pistol':
            mask_w = (zn < 0.42) & (yrel < -0.10)
            arch_a, arch_b = ARCH_WOOD, ARCH_DARKSTEEL
        elif st == 'stg44':
            mask_w = (zn < 0.28) & (yrel < 0.015)
            arch_a, arch_b = ARCH_WOOD, ARCH_DARKSTEEL
        elif st == 'smg_wood':
            mask_w = ((zn < 0.32) & (yrel < 0.01)) | ((zn < 0.55) & (yrel < -0.02) & (yrel > -0.08))
            arch_a, arch_b = ARCH_WOOD, ARCH_DARKSTEEL
        else:
            # classic bolt rifle: buttstock below comb + forend under barrel ahead of receiver
            mask_w = ((zn < 0.34) & (yrel < 0.025)) | ((zn > 0.37) & (zn < 0.61) & (yrel < -0.011) & (yrel > -0.06))
            arch_a, arch_b = ARCH_WOOD, ARCH_DARKSTEEL
        for mask, ar in ((mask_w, arch_a), (~mask_w, arch_b)):
            if np.sum(mask) == 0: continue
            subf = F[mask]
            uniq, inv = np.unique(subf.reshape(-1), return_inverse=True)
            nv = V[uniq]
            nn = p.normals[uniq] if p.normals is not None else _compute_normals(nv, inv.reshape(-1,3))
            np_ = Part(p.name+'_'+ar, nv, inv.reshape(-1,3), None, nn, p.color, None, None)
            np_.arch = ar
            np_.uv_mode = 'box'
            out.append(np_)
    return out

def normalize_to_canonical(parts, forward_sign=None, up_sign=1, barrel_axis_override=None):
    allV = np.vstack([p.verts for p in parts])
    mn = allV.min(0); mx = allV.max(0)
    spans = mx - mn
    L_ax = barrel_axis_override if barrel_axis_override is not None else int(np.argmax(spans))
    rem = [i for i in range(3) if i != L_ax]
    W_ax = rem[int(np.argmin(spans[rem]))]  # smaller span = thickness
    U_ax = rem[int(np.argmax(spans[rem]))]  # larger span = height

    if forward_sign is None:
        # estimate narrower cross-section end along L_ax = muzzle
        lo_thr = mn[L_ax] + 0.06*spans[L_ax]
        hi_thr = mx[L_ax] - 0.06*spans[L_ax]
        near_lo = allV[allV[:, L_ax] <= lo_thr]
        near_hi = allV[allV[:, L_ax] >= hi_thr]
        # cross-section area proxy = y_span * other_span
        def cross_sp(near):
            return float(np.percentile(near[:, U_ax], 92) - np.percentile(near[:, U_ax], 8)) + 1e-9
        cs_lo = cross_sp(near_lo) if len(near_lo) else 1.0
        cs_hi = cross_sp(near_hi) if len(near_hi) else 1.0
        # muzzle usually narrower -> if hi end narrower than lo end, muzzle at +L_ax (forward_sign=+1)
        forward_sign = 1 if cs_hi <= cs_lo else -1

    z_row = np.zeros(3); z_row[L_ax] = float(forward_sign)
    y_row = np.zeros(3); y_row[U_ax] = float(up_sign)
    x_row = np.cross(y_row, z_row)
    R = np.vstack([x_row, y_row, z_row])  # 3x3 det = +1

    out = []
    for p in parts:
        Vc = p.verts - mn
        Vn = Vc @ R.T
        Nn = (p.normals @ R.T) if p.normals is not None else None
        p2 = Part(p.name, Vn, p.faces, p.uvs, Nn, p.color, p.tex, p.norm_tex, p.metal, p.rough)
        for k, v in p.__dict__.items():
            if k not in ('verts','faces','uvs','normals','tex','norm_tex'):
                setattr(p2, k, v)
        out.append(p2)
    allN = np.vstack([p.verts for p in out])
    nmn = allN.min(0); nmx = allN.max(0)
    # barrel line: median X and Y of vertices in front 25% of Z length (barrel zone ahead of grip/mag)
    Lz = max(float(nmx[2] - nmn[2]), 1e-6)
    fz = allN[allN[:,2] >= nmn[2] + 0.75*Lz]
    bx = float(np.median(fz[:,0])) if len(fz) else float(np.median(allN[:,0]))
    by = float(np.median(fz[:,1])) if len(fz) else float(np.median(allN[:,1]))
    # shift: barrel line to x=0,y=0; min Z to z=0 -> muzzle at z=Lz
    for p in out:
        p.verts[:, 0] -= bx
        p.verts[:, 1] -= by
        p.verts[:, 2] -= nmn[2]
        # apply box UV in canonical units (now scaled to real proportions)
        if getattr(p, 'uv_mode', 'box') == 'box':
            p.uvs = compute_box_uv_and_tangent(p.verts, p.faces)
    # normalize length to 1.0 in canonical space so scale factor = targetLen directly!
    Lz_final = max(float(np.vstack([p.verts for p in out])[:,2].max()), 1e-6)
    for p in out:
        p.verts *= (1.0 / Lz_final)
    return out, {'L_ax': L_ax, 'U_ax': U_ax, 'W_ax': W_ax, 'forward_sign': forward_sign, 'up_sign': up_sign, 'bx_src': bx, 'by_src': by}

def compute_box_uv_and_tangent(verts, faces, uv_density=3.0):
    """Per-face planar UV projection (in normalized model units, u along Z barrel direction for wood/metal grain lengthwise)."""
    uvs = np.zeros((len(verts), 2), dtype=np.float64)
    for f in faces:
        a, b, c = verts[f[0]], verts[f[1]], verts[f[2]]
        n = np.cross(b - a, c - a)
        ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
        # choose U coordinate: project along Z (grain lengthwise) when face isn't perpendicular to Z, else X/Y
        if az >= ax and az >= ay * 0.5:
            # side/top/bottom surfaces: U along Z (lengthwise grain), V along Y (or X for side faces facing ±X use Y height)
            if ax >= ay:
                u0, v0 = a[2], a[1]; u1, v1 = b[2], b[1]; u2, v2 = c[2], c[1]
            else:
                u0, v0 = a[2], a[0]; u1, v1 = b[2], b[0]; u2, v2 = c[2], c[0]
        else:
            # front/back faces (muzzle end cap, stock butt plate): U along X, V along Y
            u0, v0 = a[0], a[1]; u1, v1 = b[0], b[1]; u2, v2 = c[0], c[1]
        # store per-vertex (may overwrite shared vertices on seams; acceptable for grain but better expand faces?
        # To avoid shared-vertex UV conflict between perpendicular faces, handle by expanding vertices per face in build_mesh_stream!)
        uvs[f[0]] = (u0*uv_density, v0*uv_density)
        uvs[f[1]] = (u1*uv_density, v1*uv_density)
        uvs[f[2]] = (u2*uv_density, v2*uv_density)
    return uvs

def _per_face_uv_and_tan(v, f):
    """Compute per-corner planar UV and per-face tangent for normalized box UV (u along Z on sides, along X on end caps)."""
    uvs = np.zeros((len(f), 3, 2), dtype=np.float64)
    tans = np.zeros((len(f), 3), dtype=np.float64)
    for i, (i0, i1, i2) in enumerate(f):
        a, b, c = v[i0], v[i1], v[i2]
        n = np.cross(b - a, c - a)
        ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
        if az >= ax and az >= ay * 0.5:
            if ax >= ay:
                u0, v0 = a[2], a[1]; u1, v1 = b[2], b[1]; u2, v2 = c[2], c[1]
            else:
                u0, v0 = a[2], a[0]; u1, v1 = b[2], b[0]; u2, v2 = c[2], c[0]
        else:
            u0, v0 = a[0], a[1]; u1, v1 = b[0], b[1]; u2, v2 = c[0], c[1]
        uvs[i] = ((u0, v0), (u1, v1), (u2, v2))
        dp1 = b - a; dp2 = c - a
        du1 = u1 - u0; dv1 = v1 - v0
        du2 = u2 - u0; dv2 = v2 - v0
        det = du1 * dv2 - du2 * dv1
        if abs(det) > 1e-12:
            t = (dp1 * dv2 - dp2 * dv1) / det
            tl = np.linalg.norm(t)
            if tl > 1e-12: tans[i] = t / tl
        if np.linalg.norm(tans[i]) < 0.5:
            tans[i] = np.array([0.0, 0.0, 1.0]) if az < max(ax, ay) else np.array([1.0, 0.0, 0.0])
    return uvs, tans

def compute_uv_tangents(v, uv, n, f):
    tans = np.zeros_like(v, dtype=np.float64)
    p0 = v[f[:,0]]; p1 = v[f[:,1]]; p2 = v[f[:,2]]
    u0 = uv[f[:,0]]; u1 = uv[f[:,1]]; u2 = uv[f[:,2]]
    dp1 = p1 - p0; dp2 = p2 - p0
    du1 = u1[:,0] - u0[:,0]; dv1 = u1[:,1] - u0[:,1]
    du2 = u2[:,0] - u0[:,0]; dv2 = u2[:,1] - u0[:,1]
    det = du1*dv2 - du2*dv1
    safe = np.where(np.abs(det) < 1e-12, 1.0, det)
    T = (dp1 * dv2[:,None] - dp2 * dv1[:,None]) / safe[:,None]
    bad = np.abs(det) < 1e-12
    if np.any(bad): T[bad] = np.array([1.0, 0.0, 0.0])
    tl = np.linalg.norm(T, axis=1, keepdims=True); tl[tl<1e-12]=1.0
    T /= tl
    for j in range(3):
        np.add.at(tans, f[:,j], T)
    # Gram-Schmidt orthogonalize to normal
    nn = n / np.maximum(np.linalg.norm(n,axis=1,keepdims=True), 1e-12)
    tans = tans - nn * np.sum(tans * nn, axis=1, keepdims=True)
    tl = np.linalg.norm(tans, axis=1, keepdims=True); tl[tl<1e-12]=1.0
    tans /= tl
    return np.c_[tans, np.ones(len(v))]  # w=1 (bitangent sign handled fine for grain)

def finalize_part_geometry(p, tex_pil=None, color=(0.8,0.8,0.8)):
    """Return Part with clean welded (pos, normal, uv, tangent) arrays ready for Unity Mesh stream."""
    V = np.asarray(p.verts, dtype=np.float64)
    F = np.asarray(p.faces, dtype=np.int64)
    N = np.asarray(p.normals, dtype=np.float64) if p.normals is not None else _compute_normals(V, F)
    nl = np.linalg.norm(N, axis=1, keepdims=True); nl[nl<1e-12]=1.0
    N = N / nl

    if getattr(p, 'uv_mode', 'box') == 'box' or p.uvs is None:
        fuv, ftan = _per_face_uv_and_tan(V, F)
        # weld corners with same pos, normal (rounded 2 dec), uv (rounded 5 dec)
        vlist = []; nlist = []; uvlist = []; tlist = []; keymap = {}
        newf = np.zeros((len(F), 3), dtype=np.int64)
        for i in range(len(F)):
            for j in range(3):
                ci = F[i, j]
                key = (round(V[ci,0],6), round(V[ci,1],6), round(V[ci,2],6),
                       round(N[ci,0],2), round(N[ci,1],2), round(N[ci,2],2),
                       round(fuv[i,j,0],5), round(fuv[i,j,1],5))
                idx = keymap.get(key)
                if idx is None:
                    idx = len(vlist)
                    keymap[key] = idx
                    vlist.append(V[ci]); nlist.append(N[ci]); uvlist.append(fuv[i,j]); tlist.append(ftan[i])
                newf[i, j] = idx
        V2 = np.array(vlist, dtype=np.float64)
        N2 = np.array(nlist, dtype=np.float64)
        UV2 = np.array(uvlist, dtype=np.float64)
        T2 = np.array(tlist, dtype=np.float64)
        # orthogonalize tangent against normal and compute handedness w
        T2 = T2 - N2 * np.sum(T2*N2, axis=1, keepdims=True)
        tl = np.linalg.norm(T2, axis=1, keepdims=True); tl[tl<1e-12]=1.0
        T2 = T2 / tl
        B2 = np.cross(N2, T2)
        # sign of bitangent vs expected? keep w=1 default (safe for detail grain normal maps)
        TW = np.c_[T2, np.ones(len(V2))]
        uvmode = 'box'
    else:
        V2, F2, UV2, N2 = V, F, np.asarray(p.uvs, dtype=np.float64), N
        TW = compute_uv_tangents(V2, UV2, N2, F2)
        newf = F
        uvmode = 'keep'

    out = Part(p.name, V2, newf, UV2, N2, color=color, tex=tex_pil if tex_pil is not None else p.tex, norm_tex=p.norm_tex)
    out.tangents = TW
    out.arch = getattr(p, 'arch', 'steel')
    out.uv_mode = uvmode
    return out

def make_tinted_tex(base_img, target_rgb, contrast=0.55, size=512, grain_horizontal=True):
    im = base_img.convert('RGB')
    if max(im.size) != size:
        im = im.resize((size, size), Image.Resampling.LANCZOS)
    # detect grain direction if requested: gradient magnitude smaller along grain direction
    arr0 = np.asarray(im, dtype=np.float32).mean(axis=2)
    if grain_horizontal:
        gx = float(np.mean(np.abs(np.diff(arr0, axis=1))))
        gy = float(np.mean(np.abs(np.diff(arr0, axis=0))))
        if gy < gx:
            # vertical grain (less vertical change) -> rotate 90 so grain runs horizontally along U
            im = im.rotate(90, expand=True)
            arr0 = np.asarray(im, dtype=np.float32).mean(axis=2)
    arr = np.asarray(im, dtype=np.float32) / 255.0
    lum = (0.2126*arr[:,:,0] + 0.7152*arr[:,:,1] + 0.0722*arr[:,:,2])
    mean_l = max(float(np.mean(lum)), 1e-4)
    rel = np.clip(lum / mean_l, 0.3, 2.5)
    factor = 1.0 - contrast + contrast * rel  # centered at ~1.0
    tgt = np.array(target_rgb, dtype=np.float32)[None, None, :]
    out = np.clip(tgt * factor[:, :, None], 0.0, 1.0)
    # preserve tiny color variation from original too? factor grayscale keeps grain clean
    return Image.fromarray((out * 255.0 + 0.5).astype(np.uint8), 'RGB')

def merge_groups(parts):
    """Group parts by material key (arch for procedural, (rawtex, name, id(tex))) for Poly Haven distinct diffuse maps."""
    groups = {}
    order = []
    for p in parts:
        ar = getattr(p, 'arch', 'steel')
        if ar == 'rawtex' and p.tex is not None:
            key = ('rawtex', p.name, id(p.tex))
        else:
            key = ('arch', ar)
        if key not in groups:
            groups[key] = {'parts': [], 'name': p.name}
            order.append(key)
        groups[key]['parts'].append(p)
    out = []
    for k in order:
        ps = groups[k]['parts']
        V = np.vstack([p.verts for p in ps])
        F = []; off = 0
        N = []; UV = []
        all_uv = True; all_n = True
        for p in ps:
            F.append(np.asarray(p.faces, dtype=np.int64) + off)
            off += len(p.verts)
            if p.uvs is not None: UV.append(p.uvs)
            else: all_uv = False
            if p.normals is not None: N.append(p.normals)
            else: all_n = False
        uvs = np.vstack(UV) if (all_uv and UV) else None
        ns = np.vstack(N) if (all_n and N) else None
        first = ps[0]
        mp = Part(groups[k]['name'], V, np.vstack(F), uvs, ns, color=first.color, tex=first.tex, norm_tex=getattr(first,'norm_tex',None), metal=getattr(first,'metal',0.2), rough=getattr(first,'rough',0.6))
        mp.arch = getattr(first, 'arch', 'steel')
        # keep uv only for rawtex textured groups; untextured always box UV
        mp.uv_mode = 'keep' if (mp.arch == 'rawtex' and uvs is not None) else 'box'
        out.append(mp)
    return out
