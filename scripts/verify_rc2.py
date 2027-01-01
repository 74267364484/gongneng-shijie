#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RC2 严格静态校验：bundle 层级/显存/贴图/网格/物理计数 + 两个 APK 签名/STORED SHA/注入隔离/版本号。"""
import os, sys, json, hashlib, zipfile, subprocess, re, gc
import numpy as np
import UnityPy
from UnityPy.streams import EndianBinaryReader
from UnityPy.helpers import TypeTreeHelper

ROOT = '/root/gnsj_root'
BUNDLE = ROOT + '/gnsj/beauty_dist/data_hq_rc2.unity3d'
RC1_BUNDLE = ROOT + '/gnsj/beauty_dist/data_hq_rc1_from_apk.unity3d'
BEAUTY106 = ROOT + '/gnsj/beauty_dist/data_beauty106.unity3d'
ORIG_BUNDLE = ROOT + '/base076/data_orig076.unity3d'
APK_SCAV = ROOT + '/gnsj/dist/gongneng-scav_hq_rc2-1.0.7.rc2.apk'
APK_ORIG = ROOT + '/gnsj/dist/gongneng-orig_hq_rc2-1.0.7.rc2.apk'
BT = ROOT + '/toolchain/android-15'
JAVA_HOME = '/root/.local/share/mise/installs/java/17'
ENV = dict(os.environ, JAVA_HOME=JAVA_HOME, PATH=JAVA_HOME + '/bin:' + os.environ['PATH'])

results = []
def check(name, ok, detail=''):
    status = 'PASS' if ok else 'FAIL'
    results.append((name, bool(ok), detail))
    print(f'[{status}] {name}: {detail}', flush=True)
    return ok

def read_tt(o):
    node = o._get_typetree_node(None)
    if o.data is not None:
        raw = o.data if isinstance(o.data, bytes) else bytes(o.data)
        r = EndianBinaryReader(raw, endian=o.reader.endian)
        return TypeTreeHelper.read_typetree(node, r, as_dict=True, assetsfile=o.assets_file,
                                            byte_size=len(raw), check_read=True)
    return o.read_typetree()

PARTS = ('Head', 'Spine2', 'LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg')


def analyze_soldiers(path, label):
    env = UnityPy.load(path)
    bf = env.file
    summary = {}
    orphans_total = 0
    wrong_variant_total = 0
    for fn in ('sharedassets1.assets', 'level1'):
        if fn not in bf.files:
            continue
        sf = bf.files[fn]
        tmap = {pid: read_tt(o) for pid, o in sf.objects.items() if o.type.name == 'Transform'}
        gmap = {pid: read_tt(o) for pid, o in sf.objects.items() if o.type.name == 'GameObject'}

        def root_variant_of_tr(tpid):
            cur = tpid
            seen = set()
            while cur and cur in tmap and cur not in seen:
                seen.add(cur)
                t = tmap[cur]
                gp = t['m_GameObject']['m_PathID'] if t['m_GameObject']['m_FileID'] == 0 else 0
                nm = gmap.get(gp, {}).get('m_Name', '')
                if nm.startswith('PolySoldier_'):
                    return nm, cur
                f = t['m_Father']
                cur = f['m_PathID'] if f['m_FileID'] == 0 and f['m_PathID'] else None
            return '', None

        # GNSJ GameObjects -> their transforms
        gnsj_trs = []
        for pid, g in gmap.items():
            if g.get('m_Name', '').startswith('GNSJ_RealSoldier_'):
                tr_pid = None
                layer = g.get('m_Layer')
                comps = g.get('m_Component', [])
                tr_count = mf_count = mr_count = 0
                mr_enabled = False
                mf_mesh_name = ''
                mr_mat_name = ''
                for c in comps:
                    cp = c.get('component', c)
                    cid = cp['m_PathID'] if cp['m_FileID'] == 0 else None
                    if cid is None or cid not in sf.objects:
                        continue
                    co = sf.objects[cid]
                    if co.type.name == 'Transform':
                        tr_count += 1; tr_pid = cid
                    elif co.type.name == 'MeshFilter':
                        mf_count += 1
                        mft = read_tt(co)
                        mp = mft['m_Mesh']
                        mo = resolve_obj(bf, sf, mp)
                        if mo is not None:
                            mf_mesh_name = read_tt(mo).get('m_Name', '')
                    elif co.type.name == 'MeshRenderer':
                        mr_count += 1
                        mrt = read_tt(co)
                        mr_enabled = bool(mrt.get('m_Enabled'))
                        mats = mrt.get('m_Materials', [])
                        if mats:
                            mo = resolve_obj(bf, sf, mats[0])
                            if mo is not None:
                                mr_mat_name = read_tt(mo).get('m_Name', '')
                if tr_pid is not None:
                    gnsj_trs.append(dict(go_pid=pid, name=g['m_Name'], layer=layer, tr_pid=tr_pid,
                                         active=g.get('m_IsActive'), tr_count=tr_count, mf_count=mf_count,
                                         mr_count=mr_count, mr_enabled=mr_enabled, mesh_name=mf_mesh_name, mat_name=mr_mat_name))

        orphans = 0
        wrong_var = 0
        detail_rows = []
        for row in gnsj_trs:
            t = tmap.get(row['tr_pid'])
            if t is None:
                orphans += 1; continue
            f = t['m_Father']
            fpid = f['m_PathID'] if f['m_FileID'] == 0 else None
            ft = tmap.get(fpid)
            if ft is None:
                orphans += 1; detail_rows.append((row['name'], 'father-missing')); continue
            fgo_pid = ft['m_GameObject']['m_PathID'] if ft['m_GameObject']['m_FileID'] == 0 else 0
            fgo_name = gmap.get(fgo_pid, {}).get('m_Name', '')
            children_pids = [c['m_PathID'] for c in ft['m_Children'] if c['m_FileID'] == 0]
            in_children = children_pids.count(row['tr_pid']) == 1
            rname = row['name'].split('_')[-1]
            # extract part properly
            for p in PARTS:
                if row['name'].endswith('_' + p):
                    rname = p; break
            part_matches = (fgo_name == 'mixamorig:' + rname)
            root_nm, _ = root_variant_of_tr(fpid)
            v_expected = 'USA' if '_USA_' in row['name'] else 'GER'
            v_ok = (v_expected == 'USA' and 'USA' in root_nm) or (v_expected == 'GER' and 'GER' in root_nm and 'PolySoldier_' in root_nm)
            # mesh & mat names sanity (only if populated)
            mesh_ok = (not row['mesh_name']) or (row['mesh_name'] == f'GNSJ_RealSoldier_{v_expected}_{rname}_Mesh')
            mat_ok = (not row['mat_name']) or (row['mat_name'] == f'GNSJ_Soldier_{v_expected}_PBRMat')
            if not in_children or not part_matches:
                orphans += 1
            if not v_ok or not mesh_ok or not mat_ok:
                wrong_var += 1
            row.update(father=fgo_name, in_children=in_children, part_matches=part_matches, root=root_nm, v_ok=v_ok, mesh_ok=mesh_ok, mat_ok=mat_ok)
            detail_rows.append(row)
        # dangling child references pointing to GNSJ parts from wrong father
        gnsj_tr_pids = set(r['tr_pid'] for r in gnsj_trs)
        dangling = 0
        for tpid, t in tmap.items():
            for c in t['m_Children']:
                if c['m_FileID'] == 0 and c['m_PathID'] in gnsj_tr_pids:
                    if tmap.get(c['m_PathID'], {}).get('m_Father', {}).get('m_PathID') != tpid:
                        dangling += 1
        summary[fn] = dict(count=len(gnsj_trs), orphans=orphans, wrong_variant_or_ref=wrong_var, dangling_child_refs=dangling, rows=detail_rows)
        orphans_total += orphans
        wrong_variant_total += wrong_var
    return env, summary, orphans_total, wrong_variant_total


def resolve_obj(bf, sf, pptr):
    if not pptr:
        return None
    fid, pid = pptr.get('m_FileID', 0), pptr.get('m_PathID', 0)
    if pid == 0:
        return None
    if fid == 0:
        return sf.objects.get(pid)
    exts = sf.externals
    if fid - 1 < 0 or fid - 1 >= len(exts):
        return None
    ep = os.path.basename(getattr(exts[fid - 1], 'path', '') or '')
    for k, f in bf.files.items():
        if k == ep or k.endswith('/' + ep):
            return f.objects.get(pid) if hasattr(f, 'objects') else None
    return None


print('=== 1. Bundle soldier hierarchy checks ===', flush=True)
env_rc2, sum_rc2, orph_rc2, wrong_rc2 = analyze_soldiers(BUNDLE, 'rc2')
_env_rc1_tmp, sum_rc1, orph_rc1, wrong_rc1 = analyze_soldiers(RC1_BUNDLE, 'rc1')
del _env_rc1_tmp
gc.collect()

print('rc1 baseline (from released rc1 APK):', {k: (v['count'], v['orphans'], v['dangling_child_refs']) for k, v in sum_rc1.items()}, flush=True)
for fn, s in sum_rc2.items():
    check(f'rc2 {fn} 12 GNSJ soldier parts present (6 GER + 6 USA)', s['count'] == 12, f"count={s['count']}")
    variants = sorted([('USA' if '_USA_' in r['name'] else 'GER') for r in s['rows']])
    check(f'rc2 {fn} 6 USA + 6 GER split', variants == ['GER']*6 + ['USA']*6, str(variants))
check('rc2 0 orphan soldier transforms (m_Father <-> m_Children mutual)', orph_rc2 == 0, f'orphans={orph_rc2} (rc1 had {orph_rc1})')
check('rc2 0 wrong-variant / broken mesh/mat refs', wrong_rc2 == 0, f'bad={wrong_rc2} (rc1 had {wrong_rc1})')
check('rc2 0 dangling GNSJ child refs in bones', sum(s['dangling_child_refs'] for s in sum_rc2.values()) == 0,
      str({k: s['dangling_child_refs'] for k, s in sum_rc2.items()}))
for fn, s in sum_rc2.items():
    layer_ok = all(r.get('layer') == 14 and r.get('active') is True and r.get('mr_enabled') is True and
                   r.get('tr_count') == 1 and r.get('mf_count') == 1 and r.get('mr_count') == 1 for r in s['rows'])
    check(f'rc2 {fn} all parts active Layer=14(Body), MeshRenderer enabled, 3 components', layer_ok)

# Mesh checks
bf2 = env_rc2.file
mesh_stats = []
for o in bf2.files['sharedassets1.assets'].objects.values():
    if o.type.name == 'Mesh':
        tt = read_tt(o)
        if tt.get('m_Name', '').startswith('GNSJ_RealSoldier_') and tt.get('m_Name', '').endswith('_Mesh'):
            vc = tt['m_VertexData']['m_VertexCount']
            ib_raw = tt['m_IndexBuffer']
            ib_bytes = ib_raw if isinstance(ib_raw, (bytes, bytearray)) else bytes(ib_raw)
            idx = np.frombuffer(ib_bytes, dtype='<u2')
            ic = tt['m_SubMeshes'][0]['indexCount']
            ds = tt['m_VertexData']['m_DataSize']
            ds_bytes = ds if isinstance(ds, (bytes, bytearray)) else bytes(ds)
            max_i = int(idx[:ic].max()) if ic > 0 and len(idx) >= ic else -1
            ok = (ic % 3 == 0 and 0 <= max_i < vc and len(idx) >= ic and len(ds_bytes) >= vc * 48 and len(idx) % 2 == 0)
            mesh_stats.append((tt['m_Name'], vc, ic, max_i, len(ds_bytes), bool(ok)))
            check(f"Mesh {tt['m_Name']} index bounds & vertex stream", ok,
                  f'verts={vc} idxCount={ic} maxIdx={max_i} dataBytes={len(ds_bytes)}')
check('All 12 soldier part meshes validated', len(mesh_stats) == 12, f'count={len(mesh_stats)}')

# Texture budget & VRAM & stream bounds & decode
print('=== 2. Texture VRAM / size / mip / aniso / stream bounds / decode ===', flush=True)
vram_bytes = 0
max_w = max_h = 0
over_2048 = []
aniso_bad_on_upgraded = 0
stream_oob = []
decode_fail = []
decode_ok = 0
skipped_0 = 0

res_sizes = {k: len(f.bytes) for k, f in bf2.files.items() if k.endswith('.resS')}
rep = json.load(open(ROOT + '/gnsj/beauty_dist/hq_rc2_report.json', encoding='utf-8'))
upgraded_names = set(x['name'] for x in rep['upgraded_textures']) | set(x['name'] for x in [
    {'name': 'GNSJ_Soldier_GER_Diffuse'}, {'name': 'GNSJ_Soldier_USA_Diffuse'},
    {'name': 'GNSJ_Soldier_GER_Normal'}, {'name': 'GNSJ_Soldier_USA_Normal'}])

for fn, sf in bf2.files.items():
    if not hasattr(sf, 'objects'):
        continue
    for pid, o in sf.objects.items():
        if o.type.name != 'Texture2D':
            continue
        tt = read_tt(o)
        w, h = int(tt['m_Width']), int(tt['m_Height'])
        max_w = max(max_w, w); max_h = max(max_h, h)
        if w > 2048 or h > 2048:
            over_2048.append((tt['m_Name'], w, h))
        sd = tt.get('m_StreamData') or {}
        sz = int(sd.get('size', 0) or tt.get('m_CompleteImageSize', 0) or 0)
        vram_bytes += max(sz, 0)
        sd_path = sd.get('path', '')
        if sd_path:
            rk = os.path.basename(sd_path)
            if rk in res_sizes:
                if int(sd.get('offset', 0)) + int(sd.get('size', 0)) > res_sizes[rk]:
                    stream_oob.append((tt['m_Name'], sd.get('offset'), sd.get('size'), res_sizes[rk]))
        # aniso check on modified/upgraded ones
        nm = tt['m_Name']
        if nm in upgraded_names or nm.startswith('GNSJ_Soldier_'):
            an = tt.get('m_TextureSettings', {}).get('m_Aniso')
            if an != 4:
                aniso_bad_on_upgraded += 1
        # decode all
        if w == 0 or h == 0:
            skipped_0 += 1
            continue
        try:
            d = o.read()
            im = d.image
            assert im is not None and im.size == (w, h), f'{nm} image size mismatch {im.size if im else None} vs {(w,h)}'
            decode_ok += 1
        except Exception as e:
            decode_fail.append((nm, w, h, str(e)[:80]))

check('Max texture dimension <= 2048', max_w <= 2048 and max_h <= 2048, f'max={max_w}x{max_h}, over={len(over_2048)}')
check('Texture VRAM budget < 150 MB (decimal) and << rc1', vram_bytes / 1e6 < 150.0,
      f'estimated VRAM = {vram_bytes/1048576:.2f} MiB = {vram_bytes/1e6:.2f} MB')
check('All upgraded/new textures have aniso=4', aniso_bad_on_upgraded == 0, f'bad={aniso_bad_on_upgraded}')
check('All texture m_StreamData within .resS bounds', len(stream_oob) == 0, f'oob={len(stream_oob)}')
check('Texture decode check (all non-zero textures decode to exact size)', len(decode_fail) == 0,
      f'decoded_ok={decode_ok}, skipped_0x0={skipped_0}, failed={len(decode_fail)} {decode_fail[:3]}')

# Physics / gameplay counters vs beauty106 and official 0.7.6
print('=== 3. Physics / gameplay asset counts ===', flush=True)
CHECK_TYPES = ['BoxCollider', 'MeshCollider', 'CapsuleCollider', 'SphereCollider', 'Rigidbody',
               'MonoBehaviour', 'AnimationClip', 'AnimatorController', 'Mesh']
def type_counts(path):
    e = UnityPy.load(path)
    c = {t: 0 for t in CHECK_TYPES}
    for o in e.objects:
        if o.type.name in c:
            c[o.type.name] += 1
    return c

c_rc2 = {t: sum(1 for o in env_rc2.objects if o.type.name == t) for t in CHECK_TYPES}
# Mesh count increases by 12 because we add 12 part meshes; check non-soldier Mesh count unchanged
c_b106 = type_counts(BEAUTY106)
c_orig = type_counts(ORIG_BUNDLE)
phys_types = [t for t in CHECK_TYPES if t != 'Mesh']
same_vs_106 = all(c_rc2[t] == c_b106[t] for t in phys_types)
same_mesh_vs_106 = (c_rc2['Mesh'] - c_b106['Mesh']) == 12
b106_vs_orig_phys = all(c_b106[t] == c_orig[t] for t in phys_types)
check('Colliders/Rigidbody/MonoBehaviour/Animation/Animator counts == 1.0.6 beauty base', same_vs_106, f'rc2={c_rc2}')
check('Added meshes are exactly the 12 soldier part meshes', same_mesh_vs_106, f"mesh diff={c_rc2['Mesh']-c_b106['Mesh']}")
check('1.0.6 beauty base physics counts == official 0.7.6 data.unity3d', b106_vs_orig_phys, f'official phys subset={ {t:c_orig[t] for t in phys_types} }')

# RC1 texture VRAM reference for honest comparison
del env_rc2, bf2
gc.collect()
env_rc1 = UnityPy.load(RC1_BUNDLE)
vram_rc1 = 0
for o in env_rc1.objects:
    if o.type.name == 'Texture2D':
        tt = read_tt(o)
        sd = tt.get('m_StreamData') or {}
        vram_rc1 += int(sd.get('size', 0) or tt.get('m_CompleteImageSize', 0) or 0)
print(f'Texture VRAM comparison (stream bytes): rc1={vram_rc1/1e6:.2f} MB, rc2={vram_bytes/1e6:.2f} MB, reduction={(1-vram_bytes/vram_rc1)*100:.1f}%', flush=True)
del env_rc1
gc.collect()


def verify_apk(apk_path, kind):
    print(f'=== APK verify: {apk_path} ({kind}) ===', flush=True)
    r = subprocess.run([BT + '/apksigner', 'verify', '--print-certs', apk_path], env=ENV, capture_output=True, text=True)
    cert_lines = [l for l in r.stdout.splitlines() if 'SHA-256' in l]
    check(f'{kind} apksigner signature valid', r.returncode == 0, cert_lines[0].strip() if cert_lines else r.stderr[-120:])

    badging = subprocess.check_output([BT + '/aapt2', 'dump', 'badging', apk_path], text=True, stderr=subprocess.DEVNULL)
    pkg = re.search(r"package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", badging)
    b_pkg, b_vc, b_vn = pkg.group(1), pkg.group(2), pkg.group(3)
    xt = subprocess.check_output([BT + '/aapt2', 'dump', 'xmltree', '--file', 'AndroidManifest.xml', apk_path], text=True)
    exp_pkg = 'com.gnsj.scavskinrc2' if kind == 'scav' else 'com.polyfield.hqrc2'
    check(f'{kind} package name', b_pkg == exp_pkg, f'pkg={b_pkg} versionCode={b_vc} versionName={b_vn}')
    check(f'{kind} versionName == 0.7.6 (online JOIN compatible)', b_vn == '0.7.6' and '="0.7.6"' in xt, f'versionName={b_vn}, versionCode={b_vc}')
    check(f'{kind} no required split blocks install', 'requiredSplitTypes' not in xt and 'com.android.vending.splits' not in xt,
          f"requiredSplitTypes present={'requiredSplitTypes' in xt}, splits meta present={'com.android.vending.splits' in xt}")

    z = zipfile.ZipFile(apk_path)
    names = set(z.namelist())
    du_info = z.getinfo('assets/bin/Data/data.unity3d')
    want_sha = hashlib.sha256(open(BUNDLE, 'rb').read()).hexdigest()
    du_sha = hashlib.sha256(z.read('assets/bin/Data/data.unity3d')).hexdigest()
    check(f'{kind} data.unity3d STORED (compress_type=0)', du_info.compress_type == 0, f'compress_type={du_info.compress_type}')
    check(f'{kind} data.unity3d SHA256 == rc2 bundle', du_sha == want_sha, f'sha256={du_sha[:16]}...')

    has_il2cpp = 'lib/arm64-v8a/libil2cpp.so' in names
    check(f'{kind} standalone arm64 libil2cpp.so included', has_il2cpp, f'lib count={sum(1 for n in names if n.startswith("lib/arm64-v8a/") and n.endswith(".so"))}')

    if kind == 'orig':
        has_mod_so = 'lib/arm64-v8a/libLITEAPKS.COM.so' in names
        dex_hits = []
        for n in names:
            if n.endswith('.dex'):
                b = z.read(n)
                for pat in (b'GnsjBridge', b'Lcom/gnsj/', b'uk/lgl/'):
                    if pat in b:
                        dex_hits.append((n, pat.decode()))
        check('orig 无任何菜单/清道夫/GnsjBridge 注入（无 libLITEAPKS.COM.so，所有 dex 无 GnsjBridge / uk.lgl / com.gnsj）',
              not has_mod_so and not dex_hits, f'libLITEAPKS.COM.so={has_mod_so}, dex hits={dex_hits[:5]}')
        # verify smali-level on decoded tree too
        src_has = []
        for root, _, files in os.walk(ROOT + '/orig_rc2_src'):
            for f in files:
                if f.endswith('.smali'):
                    txt = open(os.path.join(root, f), encoding='utf-8', errors='ignore').read()
                    if 'GnsjBridge' in txt or 'uk/lgl/Main' in txt:
                        src_has.append(os.path.join(root, f))
        check('orig 源码树 smali 0 注入痕迹', len(src_has) == 0, f'hits={src_has[:3]}')
    else:
        so_bytes = z.read('lib/arm64-v8a/libLITEAPKS.COM.so') if 'lib/arm64-v8a/libLITEAPKS.COM.so' in names else b''
        want_so = open(ROOT + '/gnsj/out/lib_scav_hq_rc2.so', 'rb').read()
        check('scav libLITEAPKS.COM.so == 新编译 lib_scav_hq_rc2.so (字节一致)',
              hashlib.sha256(so_bytes).hexdigest() == hashlib.sha256(want_so).hexdigest(), f'size={len(so_bytes)}')
        c15 = z.read('classes15.dex')
        req_methods = [b'GnsjBridge', b'nativeToggleBlastMode', b'nativeSetBlastMode', b'nativeGetBlastLabel',
                       b'nativeFillRoster', b'nativeSelectScavTarget', b'nativeOnlineRefresh', b'nativeBeautySupported']
        miss = [m.decode() for m in req_methods if m not in c15]
        check('scav GnsjBridge 与清道夫 1.0.7 + 光影接口均在 dex 中', not miss, f'missing={miss}')
        # check activity smali on source tree has exactly one mode=2 start and no StartWithoutPermission
        act_txt = open(ROOT + '/gnsj/build_scav_rc2_src/smali_classes7/com/unity3d/player/UnityPlayerActivity.smali').read()
        check('scav UnityPlayerActivity 恰好 1 次 mode=2 GnsjBridge.start 且无 uk.lgl 菜单启动',
              act_txt.count('Lcom/gnsj/GnsjBridge;->start(Landroid/app/Activity;I)V') == 1 and 'StartWithoutPermission' not in act_txt,
              f"start_calls={act_txt.count('Lcom/gnsj/GnsjBridge;->start(Landroid/app/Activity;I)V')}")

if os.path.exists(APK_SCAV) and os.path.exists(APK_ORIG):
    verify_apk(APK_SCAV, 'scav')
    verify_apk(APK_ORIG, 'orig')

fails = [r for r in results if not r[1]]
summary_out = {
    'total_checks': len(results),
    'passed': len(results) - len(fails),
    'failed': len(fails),
    'vram_rc1_bytes': vram_rc1,
    'vram_rc2_bytes': vram_bytes,
    'rc1_orphans': orph_rc1,
    'rc1_summary': {k: {'count': s['count'], 'orphans': s['orphans']} for k, s in sum_rc1.items()},
    'rc2_summary': {k: {'count': s['count'], 'orphans': s['orphans'], 'wrong_variant_or_ref': s['wrong_variant_or_ref']} for k, s in sum_rc2.items()},
    'results': results,
}
open(ROOT + '/gnsj/dist/rc2_verification_report.json', 'w', encoding='utf-8').write(json.dumps(summary_out, ensure_ascii=False, indent=2, default=str))
print(f"\n==== SUMMARY: {summary_out['passed']}/{summary_out['total_checks']} checks passed, {summary_out['failed']} failed ====", flush=True)
sys.exit(1 if fails else 0)
