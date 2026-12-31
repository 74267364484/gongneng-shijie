import UnityPy, json
from collections import defaultdict

DATA = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000/base076/src/assets/bin/Data/data.unity3d'

class Catalog:
    def __init__(self, data_path=DATA, env=None):
        self.env = env if env is not None else UnityPy.load(data_path)
        self.by_file = {}
        self.af_of_file = {}
        for o in self.env.objects:
            fn = o.assets_file.name
            self.by_file.setdefault(fn, {})[o.path_id] = o
            self.af_of_file[fn] = o.assets_file
        # externals list per file: basename(path)
        self.exts = {}
        for fn, af in self.af_of_file.items():
            arr = []
            for e in af.externals:
                p = (e.path or '').replace('\\', '/')
                b = p.split('/')[-1]
                arr.append((b, p))
            self.exts[fn] = arr

    def resolve(self, af_name, fid, pid):
        if not pid: return None
        if fid == 0:
            return self.by_file.get(af_name, {}).get(pid)
        arr = self.exts.get(af_name, [])
        if not (1 <= fid <= len(arr)): return None
        b, full = arr[fid - 1]
        if b in self.by_file and pid in self.by_file[b]:
            return self.by_file[b][pid]
        # match by external full path (e.g. archive:/.../resources.assets)
        for fn in self.by_file:
            if (fn == b) or fn.endswith('/' + b) or full.endswith('/' + fn):
                if pid in self.by_file[fn]: return self.by_file[fn][pid]
        return None

    def pptr_key(self, af_name, d):
        o = self.resolve(af_name, d.get('m_FileID', 0), d.get('m_PathID', 0))
        return (o.assets_file.name, o.path_id) if o else None

    def shader_name(self, m_sh, af_name):
        key = self.pptr_key(af_name, m_sh or {})
        if not key: return '?'
        o = self.by_file[key[0]][key[1]]
        try:
            tt = o.read_typetree()
            return tt.get('m_ParsedForm', {}).get('m_Name') or tt.get('m_Name', '?')
        except Exception:
            return '?'

    def full_data(self):
        textures = {}
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name == 'Texture2D':
                    d = o.read()
                    textures[(fn, pid)] = {'key': [fn, pid], 'name': d.m_Name, 'w': d.m_Width, 'h': d.m_Height, 'fmt': int(d.m_TextureFormat), 'mips': int(d.m_MipCount or 1)}

        materials = {}
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name != 'Material': continue
                tt = o.read_typetree()
                texs = {}
                for pair in tt.get('m_SavedProperties', {}).get('m_TexEnvs', []):
                    k, v = pair if isinstance(pair, (list, tuple)) else (pair.get('first'), pair.get('second'))
                    mp2 = v.get('m_Texture', {}) if isinstance(v, dict) else {}
                    tk = self.pptr_key(fn, mp2)
                    tname = textures.get(tk, {}).get('name') if tk else None
                    texs[k] = {'tex': tname, 'key': list(tk) if tk else None, 'scale': v.get('m_Scale'), 'offset': v.get('m_Offset')}
                floats = {}
                for pair in tt.get('m_SavedProperties', {}).get('m_Floats', []):
                    k, v = pair if isinstance(pair, (list, tuple)) else (pair.get('first'), pair.get('second'))
                    floats[k] = round(v, 4)
                cols = {}
                for pair in tt.get('m_SavedProperties', {}).get('m_Colors', []):
                    k, v = pair if isinstance(pair, (list, tuple)) else (pair.get('first'), pair.get('second'))
                    cols[k] = [round(v.get(c, 0), 4) for c in ('r', 'g', 'b', 'a')] if isinstance(v, dict) else str(v)
                materials[(fn, pid)] = {'key': [fn, pid], 'name': tt.get('m_Name'), 'shader': self.shader_name(tt.get('m_Shader'), fn), 'texs': texs, 'floats': floats, 'colors': cols}

        # Transforms
        tr_tt = {}; tr_of_go = {}
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name == 'Transform':
                    try:
                        d = o.read_typetree()
                        tr_tt[(fn, pid)] = d
                        tr_of_go[(fn, d['m_GameObject']['m_PathID'])] = (fn, pid)
                    except Exception: pass
        go_names = {}
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name == 'GameObject':
                    try: go_names[(fn, pid)] = o.read_typetree().get('m_Name', '?')
                    except Exception: pass

        tr_by_pid_in_file = defaultdict(list)
        for (fn, pid) in tr_tt: tr_by_pid_in_file[fn].append(pid)
        # parent via fid+pid properly:
        def parent_key(k):
            d = tr_tt[k]
            fp = d.get('m_Father', {})
            pk = self.pptr_key(k[0], fp) if fp.get('m_PathID') else None
            return pk if pk in tr_tt else None

        path_cache = {}
        def tr_chain(tk):
            if tk in path_cache: return path_cache[tk]
            chain = []; cur = tk; seen = set()
            while cur and cur in tr_tt and cur not in seen:
                seen.add(cur)
                d = tr_tt[cur]
                gp = d['m_GameObject']['m_PathID']
                chain.append((go_names.get((cur[0], gp), '?'), d['m_LocalPosition'], d['m_LocalScale'], d['m_LocalRotation'], cur))
                cur = parent_key(cur)
            res = list(reversed(chain))
            path_cache[tk] = res
            return res

        go_mats = defaultdict(list)
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name in ('MeshRenderer', 'SkinnedMeshRenderer'):
                    tt = o.read_typetree()
                    gp = tt['m_GameObject']['m_PathID']
                    ml = []
                    for mptr in tt.get('m_Materials', []):
                        mk = self.pptr_key(fn, mptr)
                        ml.append((materials.get(tuple(mk), {}).get('name') if mk else None, list(mk) if mk else None))
                    go_mats[(fn, gp)] = ml

        meshes = {}
        mesh_usages = defaultdict(list)
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name not in ('MeshFilter', 'SkinnedMeshRenderer'): continue
                tt = o.read_typetree()
                mo = self.resolve(fn, tt['m_Mesh'].get('m_FileID', 0), tt['m_Mesh'].get('m_PathID', 0))
                if not mo or mo.type.name != 'Mesh': continue
                gp = tt['m_GameObject']['m_PathID']
                tk = tr_of_go.get((fn, gp))
                ch = tr_chain(tk) if tk else []
                mesh_usages[(mo.assets_file.name, mo.path_id)].append({
                    'path': [c[0] for c in ch],
                    'positions': [[round(c[1]['x'], 5), round(c[1]['y'], 5), round(c[1]['z'], 5)] for c in ch],
                    'scales': [[round(c[2]['x'], 5), round(c[2]['y'], 5), round(c[2]['z'], 5)] for c in ch],
                    'mats': [m[0] for m in go_mats.get((fn, gp), [])],
                    'mat_keys': [m[1] for m in go_mats.get((fn, gp), [])],
                    'type': o.type.name,
                    'renderer_key': [fn, pid],
                    'go_key': [fn, gp],
                    'mf_key': [fn, pid] if o.type.name == 'MeshFilter' else None,
                })
        for fn, mp in self.by_file.items():
            for pid, o in mp.items():
                if o.type.name != 'Mesh': continue
                m = o.read()
                aabb = m.m_LocalAABB
                meshes[(fn, pid)] = {
                    'key': [fn, pid], 'name': m.m_Name,
                    'verts': int(m.m_VertexData.m_VertexCount) if m.m_VertexData else 0,
                    'center': [aabb.m_Center.x, aabb.m_Center.y, aabb.m_Center.z],
                    'extent': [aabb.m_Extent.x, aabb.m_Extent.y, aabb.m_Extent.z],
                    'sub': len(m.m_SubMeshes) if m.m_SubMeshes else 0,
                    'usages': mesh_usages.get((fn, pid), [])
                }
        return {'textures': textures, 'materials': materials, 'meshes': meshes}

if __name__ == '__main__':
    cat = Catalog()
    d = cat.full_data()
    ser = {k: {f'{fn}|{pid}': v for (fn, pid), v in grp.items()} for k, grp in d.items()}
    json.dump(ser, open('/tmp/poly_catalog_fixed.json', 'w'), ensure_ascii=False, indent=1)
    lines = []
    for (fn, pid), m in sorted(d['materials'].items(), key=lambda kv: (kv[0][0], kv[1]['name'] or '')):
        ts = ', '.join(f"{k}:{v['tex']}" for k, v in m['texs'].items() if v.get('key'))
        fls = ', '.join(f"{k}={m['floats'][k]}" for k in ('_Metallic', '_Glossiness', '_Smoothness', '_BumpScale') if k in m['floats'])
        col = m['colors'].get('_Color', [1, 1, 1])[:3]
        lines.append(f"{fn:22s}:{pid:<5} {m['name'][:26]:26s} | {m['shader'][:32]:32s} | {ts[:95]:95s} | {fls} | col={col}")
    open('/tmp/materials_fixed.txt', 'w').write('\n'.join(lines))
    print('materials:', len(lines), 'meshes:', len(d['meshes']), 'textures:', len(d['textures']))
    # Used textures for non-UI materials
    tex_usage = defaultdict(list)
    for (fn, pid), m in d['materials'].items():
        for k, v in m['texs'].items():
            if v.get('key') and v['key'] not in (None, []):
                tex_usage[tuple(v['key'])].append(f"{m['name']}.{k}")
    for (fn, pid), t in sorted(d['textures'].items(), key=lambda kv: kv[1]['name'].lower()):
        u = tex_usage.get((fn, pid), [])
        if u and not all(any(x in s.lower() for x in ('ui', 'button', 'icon', 'font', 'hud', 'crosshair', 'gradient')) for s in u):
            print(f"{t['name'][:34]:34s} {t['w']:4d}x{t['h']:<4d} fmt={t['fmt']:<3d} mips={t['mips']:<2d} {fn}:{pid} <- {', '.join(u[:4])}")
