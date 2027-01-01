#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, re, zipfile, hashlib, subprocess, json

ROOT = '/root/gnsj_root'
BT = ROOT + '/toolchain/android-15'
JAVA_HOME = '/root/.local/share/mise/installs/java/17'
ENV = dict(os.environ, JAVA_HOME=JAVA_HOME, PATH=JAVA_HOME + '/bin:' + os.environ['PATH'])
BUNDLE = ROOT + '/dist_v108/data_unity_v108_realistic.unity3d'
ORIG_BUNDLE = ROOT + '/base076/data_orig076.unity3d'

APKS = [
    ('plain', ROOT + '/dist_v108/gongneng-scav_zh-1.0.8.apk', 'com.gnsj.scavzh', '清道夫1.0.8'),
    ('hq', ROOT + '/dist_v108/gongneng-scav_beauty-1.0.8.apk', 'com.gnsj.scavskin', '写实清道夫1.0.8'),
    ('orig', ROOT + '/dist_v108/gongneng-orig_hq-1.0.8.apk', 'com.polyfield.hq108', 'Polyfield写实1.0.8'),
]


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    return sha_bytes(open(p, 'rb').read())


checks = []
def check(name, ok, detail=''):
    checks.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)


# reference official cert from official 1.0.7 scavzh APK
ref_r = subprocess.run([BT + '/apksigner', 'verify', '--print-certs', '/root/work/dl/scavzh107.apk'], env=ENV, capture_output=True, text=True)
ref_cert = re.search(r'SHA-256 digest: ([0-9a-f]+)', ref_r.stdout).group(1)
print('Official gn.keystore cert SHA-256:', ref_cert, flush=True)

bundle_sha = sha_file(BUNDLE)
orig_bundle_sha = sha_file(ORIG_BUNDLE)

for kind, path, exp_pkg, exp_label in APKS:
    check(f'{kind} file exists & size>150MB', os.path.exists(path) and os.path.getsize(path) > 150*1024*1024,
          f'{os.path.getsize(path)/1048576:.2f} MiB' if os.path.exists(path) else 'missing')
    r = subprocess.run([BT + '/apksigner', 'verify', '--print-certs', path], env=ENV, capture_output=True, text=True)
    m = re.search(r'SHA-256 digest: ([0-9a-f]+)', r.stdout)
    cert = m.group(1) if m else ''
    check(f'{kind} signature valid & signed with ORIGINAL gn.keystore cert (matches official v1.0.7)',
          r.returncode == 0 and cert == ref_cert, f'rc={r.returncode} cert={cert[:16]}... ref={ref_cert[:16]}...')

    badging = subprocess.check_output([BT + '/aapt2', 'dump', 'badging', path], env=ENV, text=True, stderr=subprocess.DEVNULL)
    bm = re.search(r"package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", badging)
    pkg, vc, vn = bm.group(1), bm.group(2), bm.group(3)
    xt = subprocess.check_output([BT + '/aapt2', 'dump', 'xmltree', '--file', 'AndroidManifest.xml', path], env=ENV, text=True)
    check(f'{kind} package name == {exp_pkg}', pkg == exp_pkg, f'pkg={pkg}')
    check(f'{kind} versionCode == 1080', vc == '1080', f'versionCode={vc}')
    check(f'{kind} online versionName == 0.7.6 (JOIN compatible)', vn == '0.7.6' and '="0.7.6"' in xt, f'versionName={vn}')
    check(f'{kind} app label == {exp_label}', exp_label in xt, f'label found={exp_label in xt}')
    check(f'{kind} no requiredSplitTypes / splits blockers', 'requiredSplitTypes' not in xt and 'com.android.vending.splits' not in xt)

    z = zipfile.ZipFile(path)
    names = z.namelist()
    check(f'{kind} no duplicate zip entries', len(names) == len(set(names)))
    du = z.getinfo('assets/bin/Data/data.unity3d')
    du_sha = sha_bytes(z.read('assets/bin/Data/data.unity3d'))
    if kind == 'plain':
        check('plain data.unity3d is 100% original unmodified bundle (no beauty changes)',
              du_sha == orig_bundle_sha and du.compress_type == 0, f'sha match orig={du_sha == orig_bundle_sha} compress_type={du.compress_type}')
    else:
        check(f'{kind} data.unity3d STORED & SHA == v108 realistic bundle',
              du.compress_type == 0 and du_sha == bundle_sha, f'compress={du.compress_type} sha_match={du_sha == bundle_sha}')

    has_il2 = 'lib/arm64-v8a/libil2cpp.so' in names
    check(f'{kind} standalone libil2cpp.so included', has_il2)

    if kind == 'orig':
        has_mod = 'lib/arm64-v8a/libLITEAPKS.COM.so' in names
        hits = []
        for n in names:
            if n.endswith('.dex'):
                b = z.read(n)
                for pat in (b'GnsjBridge', b'Lcom/gnsj/', b'uk/lgl/', b'gnsj_fold_ui_v108'):
                    if pat in b:
                        hits.append((n, pat.decode()))
        check('orig ZERO injection (no mod .so, all dex 0 GnsjBridge / 0 uk.lgl / 0 fold code)',
              not has_mod and not hits, f'has_mod={has_mod} hits={hits[:3]}')
    else:
        # both scavenger packages must have fold UI string in classes15.dex
        c15 = z.read('classes15.dex')
        has_fold_str = b'gnsj_fold_ui_v108' in c15
        has_v108_label = '功能 1.0.8'.encode('utf-8') in c15
        check(f'{kind} classes15.dex contains new fold-UI prefs key & "功能 1.0.8" button label',
              has_fold_str and has_v108_label, f'fold_key={has_fold_str} v108_label={has_v108_label}')
        act_p = ROOT + '/work/' + ('apk_plain_src' if kind == 'plain' else 'apk_hq_scav_src') + '/smali_classes7/com/unity3d/player/UnityPlayerActivity.smali'
        at = open(act_p).read()
        check(f'{kind} UnityPlayerActivity has 1 mode=2 GnsjBridge.start, no uk.lgl menu start',
              at.count('Lcom/gnsj/GnsjBridge;->start(Landroid/app/Activity;I)V') == 1 and 'StartWithoutPermission' not in at)
        if kind == 'plain':
            # original scav zh .so kept
            orig_so = zipfile.ZipFile('/root/work/dl/scavzh107.apk').read('lib/arm64-v8a/libLITEAPKS.COM.so')
            check('plain .so identical to original v1.0.7 scavenger .so (no beauty native changes)',
                  sha_bytes(z.read('lib/arm64-v8a/libLITEAPKS.COM.so')) == sha_bytes(orig_so))

bv = json.load(open(ROOT + '/dist_v108/bundle_verify.json'))
passed = sum(1 for c in checks if c[1]) + bv['passed']
total = len(checks) + bv['total']
summary = {'apk_passed': sum(1 for c in checks if c[1]), 'apk_total': len(checks),
           'total_passed': passed, 'total_checks': total, 'all_passed': passed == total}
json.dump(summary, open(ROOT + '/dist_v108/all_verify_summary.json', 'w'), indent=2)
print(f"=== APK CHECKS: {summary['apk_passed']}/{summary['apk_total']} PASSED ===")
print(f"=== COMBINED (BUNDLE+APK): {passed}/{total} PASSED, all_passed={summary['all_passed']} ===")
import sys
sys.exit(0 if summary['all_passed'] else 1)
