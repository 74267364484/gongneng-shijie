#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 1.0.7.rc2 两个 APK：
A) gongneng-scav_hq_rc2-1.0.7.rc2.apk   包名 com.gnsj.scavskinrc2  (清道夫技能 + 汉化 + 写实美化)
B) gongneng-orig_hq_rc2-1.0.7.rc2.apk   包名 com.polyfield.hqrc2   (纯净原版，无菜单/无清道夫技能，仅写实美术)
"""
import os, re, shutil, subprocess, sys, zipfile, hashlib, glob

ROOT = '/root/gnsj_root'
JAVA_HOME = '/root/.local/share/mise/installs/java/17'
ENV = dict(os.environ, JAVA_HOME=JAVA_HOME, PATH=JAVA_HOME + '/bin:' + os.environ['PATH'])
JAVA = JAVA_HOME + '/bin/java'
APKTOOL_JAR = ROOT + '/tools/apktool.jar'
FW_DIR = '/tmp/apktool_fw_rc2'
BT = ROOT + '/toolchain/android-15'
KS = ROOT + '/keystore/gn.keystore'
KS_ALIAS = 'gnsj'
KS_PASS = 'gongneng123'

BUNDLE = ROOT + '/gnsj/beauty_dist/data_hq_rc2.unity3d'
CREDITS = ROOT + '/gnsj/beauty_dist/gnsj_beauty_credits.txt'
ICONS_SRC = ROOT + '/gnsj/beauty_dist/icons_rc1'
SO_SRC = ROOT + '/gnsj/out/lib_scav_hq_rc2.so'
BRIDGE_SMALI_SRC = ROOT + '/gnsj/java_smali'

OUT_DIR = ROOT + '/gnsj/dist'
os.makedirs(OUT_DIR, exist_ok=True)

SRC_SCAV_RAW = ROOT + '/base076/src_scavzh'         # decoded from gongneng-scav_zh-1.0.7.apk
SRC_OFFICIAL_RAW = ROOT + '/base076/src_official'   # decoded from official Google Play Polyfield-0.7.6.apk
CONFIG_ARM64_APK = ROOT + '/base076/config.arm64_v8a.apk'
LIBIL2CPP_OFFICIAL = ROOT + '/base076/config.arm64_v8a.apk'


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def clean_copy_tree(src, dst):
    if os.environ.get('REUSE_TREES') == '1' and os.path.isdir(dst):
        return dst
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('build', 'dist'))
    return dst


def run(cmd, **kw):
    print('+', ' '.join(str(c) for c in cmd)[:220], flush=True)
    return subprocess.run(cmd, check=True, env=ENV, **kw)


def apktool_b(tree, out_apk):
    run([JAVA, '-jar', APKTOOL_JAR, 'b', tree, '-o', out_apk, '-p', FW_DIR])


def sign_apk(raw, aligned, signed):
    assert os.path.exists(raw), f'raw apk missing before sign: {raw}'
    for p in (aligned, signed):
        if os.path.exists(p):
            os.remove(p)
    run([BT + '/zipalign', '-f', '-P', '16', '4', raw, aligned])
    run([BT + '/apksigner', 'sign', '--ks', KS, '--ks-key-alias', KS_ALIAS,
         '--ks-pass', 'pass:' + KS_PASS, '--key-pass', 'pass:' + KS_PASS,
         '--out', signed, aligned])
    run([BT + '/apksigner', 'verify', signed])


def clean_nonstandard_smali_assets(tree):
    """apktool 2.12 会把 assets/audience_network.dex 同时解成 smali_assets/ 并留在 assets/，回编译时合并出重复类。
    这两个资产 dex 来自原包且我们从不修改，直接删除 smali_assets 保留原始 assets/audience_network.dex 字节即可。"""
    sd = os.path.join(tree, 'smali_assets')
    if os.path.isdir(sd):
        shutil.rmtree(sd)
    an = os.path.join(tree, 'assets', 'audience_network.dex')
    assert os.path.exists(an) and os.path.getsize(an) > 1000, 'audience_network.dex missing in assets/'


def place_common_assets(tree):
    # icons
    for src in glob.glob(ICONS_SRC + '/mipmap-*/app_icon*.png'):
        rel = os.path.relpath(src, ICONS_SRC)
        dst = os.path.join(tree, 'res', rel)
        if os.path.exists(dst):
            shutil.copyfile(src, dst)
    # also adaptive icon foreground if present
    mipmap_fg = glob.glob(os.path.join(tree, 'res', 'mipmap-*dpi', 'ic_launcher_foreground*.png'))
    # credits
    shutil.copyfile(CREDITS, os.path.join(tree, 'assets', 'gnsj_beauty_credits.txt'))
    # bundle
    b_dst = os.path.join(tree, 'assets', 'bin', 'Data', 'data.unity3d')
    assert os.path.exists(b_dst), 'target data.unity3d missing in tree: ' + b_dst
    shutil.copyfile(BUNDLE, b_dst)


def patch_yml(tree, vcode=1072):
    yml_p = os.path.join(tree, 'apktool.yml')
    y = open(yml_p, encoding='utf-8').read()
    y = re.sub(r'versionCode:\s*\d+', f'versionCode: {vcode}', y)
    y = re.sub(r"versionName:\s*'?[^'\n]+'?", "versionName: '0.7.6'", y)
    if '- assets/bin/Data/data.unity3d' not in y:
        y = y.replace('doNotCompress:\n', 'doNotCompress:\n- assets/bin/Data/data.unity3d\n', 1)
    open(yml_p, 'w', encoding='utf-8').write(y)


def assert_apktool_ok(tree, out_name, label):
    raw = f'/tmp/{out_name}_raw.apk'
    aligned = f'/tmp/{out_name}_aligned.apk'
    signed = f'{OUT_DIR}/{out_name}'
    apktool_b(tree, raw)
    sign_apk(raw, aligned, signed)
    os.remove(raw); os.remove(aligned)
    print('Built:', signed, os.path.getsize(signed) / 1048576, 'MiB', flush=True)
    return signed


def build_scav():
    name = 'gongneng-scav_hq_rc2-1.0.7.rc2.apk'
    pkg = 'com.gnsj.scavskinrc2'
    label = '功能世界·写实RC2'
    tree = clean_copy_tree(SRC_SCAV_RAW, ROOT + '/gnsj/build_scav_rc2_src')

    # 1. clean old GnsjBridge smali, place repo java_smali (verified 1c07080 matching C++ JNI)
    gs_dir = os.path.join(tree, 'smali_classes15', 'com', 'gnsj')
    if os.path.exists(gs_dir):
        shutil.rmtree(gs_dir)
    os.makedirs(gs_dir, exist_ok=True)
    for f in os.listdir(BRIDGE_SMALI_SRC):
        if f.endswith('.smali'):
            shutil.copyfile(os.path.join(BRIDGE_SMALI_SRC, f), os.path.join(gs_dir, f))

    # 2. UnityPlayerActivity.smali: strip old bridge/menu calls then inject mode=2 once
    act_rel = 'smali_classes7/com/unity3d/player/UnityPlayerActivity.smali'
    act_p = os.path.join(tree, act_rel)
    act = open(act_p, encoding='utf-8').read()
    # remove uk.lgl StartWithoutPermission if present (tolerate blank lines between smali instructions)
    act = re.sub(r'[ \t]*invoke-static \{p0\}, Luk/lgl/Main;->StartWithoutPermission\(Landroid/content/Context;\)V', '', act)
    # remove existing GnsjBridge.start blocks (const/4 vX + invoke-static {p0, vX}, tolerate blank lines between)
    act = re.sub(r'[ \t]*const/4 (v\d+), 0x[0-9a-f]+\s+invoke-static \{p0, \1\}, Lcom/gnsj/GnsjBridge;->start\(Landroid/app/Activity;I\)V', '', act)
    act = re.sub(r'[ \t]*invoke-static \{p0\}, Lcom/gnsj/GnsjBridge;->start\([^)]*\)V', '', act)
    assert 'GnsjBridge;->start' not in act and 'StartWithoutPermission' not in act, 'failed to clean activity smali'
    m_on = re.search(r'\.method protected onCreate\(Landroid/os/Bundle;\)V\n([ \t]*\.locals \d+)\n', act)
    assert m_on, 'onCreate header not found'
    pos = m_on.end()
    inj = '\n    const/4 v0, 0x2\n\n    invoke-static {p0, v0}, Lcom/gnsj/GnsjBridge;->start(Landroid/app/Activity;I)V\n\n'
    act = act[:pos] + inj + act[pos:].lstrip('\n')
    open(act_p, 'w', encoding='utf-8').write(act)

    # 3. Manifest: package, label, authorities, permissions, versionCode/name
    m_p = os.path.join(tree, 'AndroidManifest.xml')
    m = open(m_p, encoding='utf-8').read()
    m = m.replace('com.gnsj.scavzh', pkg)
    m = re.sub(r'android:label="[^"]*"', f'android:label="{label}"', m)
    m = re.sub(r'android:versionCode="\d+"', 'android:versionCode="1072"', m)
    m = re.sub(r'android:versionName="[^"]*"', 'android:versionName="0.7.6"', m)
    if 'android:versionCode' not in m:
        m = m.replace(f'package="{pkg}"', f'package="{pkg}" android:versionCode="1072" android:versionName="0.7.6"', 1)
    open(m_p, 'w', encoding='utf-8').write(m)
    # strings.xml app_name
    s_p = os.path.join(tree, 'res', 'values', 'strings.xml')
    s = open(s_p, encoding='utf-8').read()
    s = re.sub(r'(<string name="app_name">)[^<]*(</string>)', rf'\g<1>{label}\g<2>', s)
    open(s_p, 'w', encoding='utf-8').write(s)
    patch_yml(tree, 1072)

    # 4. native lib
    lib_dir = os.path.join(tree, 'lib', 'arm64-v8a')
    os.makedirs(lib_dir, exist_ok=True)
    assert os.path.exists(os.path.join(lib_dir, 'libil2cpp.so')), 'libil2cpp.so missing in scav tree'
    shutil.copyfile(SO_SRC, os.path.join(lib_dir, 'libLITEAPKS.COM.so'))

    # 5. assets
    clean_nonstandard_smali_assets(tree)
    place_common_assets(tree)
    return assert_apktool_ok(tree, name, label)


def build_orig():
    name = 'gongneng-orig_hq_rc2-1.0.7.rc2.apk'
    pkg = 'com.polyfield.hqrc2'
    label = 'Polyfield 写实RC2'
    tree = clean_copy_tree(SRC_OFFICIAL_RAW, ROOT + '/orig_rc2_src')

    # 1. merge official arm64 native libs from config.arm64_v8a.apk (extractNativeLibs=true in manifest)
    lib_dir = os.path.join(tree, 'lib', 'arm64-v8a')
    os.makedirs(lib_dir, exist_ok=True)
    z = zipfile.ZipFile(CONFIG_ARM64_APK)
    for n in z.namelist():
        if n.startswith('lib/arm64-v8a/') and n.endswith('.so'):
            dst = os.path.join(tree, n)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with z.open(n) as src, open(dst, 'wb') as out:
                shutil.copyfileobj(src, out)
    assert os.path.exists(os.path.join(lib_dir, 'libil2cpp.so'))
    assert not os.path.exists(os.path.join(lib_dir, 'libLITEAPKS.COM.so'))

    # 2. Manifest: pure original + standalone single APK (no required splits)
    m_p = os.path.join(tree, 'AndroidManifest.xml')
    m = open(m_p, encoding='utf-8').read()
    m = m.replace('package="com.MA.Polyfield"', f'package="{pkg}"')
    m = m.replace(' android:requiredSplitTypes="base__abi"', '')
    m = m.replace(' android:splitTypes=""', '')
    # remove split meta-data tags (allow indentation variants)
    m = re.sub(r'\s*<meta-data\s+android:name="com\.android\.vending\.splits(?:\.required)?"[^>]*/>', '', m)
    assert 'com.android.vending.splits' not in m, 'splits meta-data still present'
    assert 'requiredSplitTypes' not in m
    # replace authorities and custom permission names referencing old package
    m = m.replace('android:authorities="com.MA.Polyfield', f'android:authorities="{pkg}')
    m = m.replace('com.MA.Polyfield.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION', pkg + '.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION')
    m = re.sub(r'android:versionCode="\d+"', 'android:versionCode="1072"', m)
    m = re.sub(r'android:versionName="[^"]*"', 'android:versionName="0.7.6"', m)
    if 'android:versionCode' not in m:
        m = m.replace(f'package="{pkg}"', f'package="{pkg}" android:versionCode="1072" android:versionName="0.7.6"', 1)
    # label: keep @string/app_name and update strings.xml; also ensure explicit label on application
    open(m_p, 'w', encoding='utf-8').write(m)
    s_p = os.path.join(tree, 'res', 'values', 'strings.xml')
    s = open(s_p, encoding='utf-8').read()
    s = re.sub(r'(<string name="app_name">)[^<]*(</string>)', rf'\g<1>{label}\g<2>', s)
    open(s_p, 'w', encoding='utf-8').write(s)
    patch_yml(tree, 1072)

    # 3. assets (icons + credits + bundle)
    clean_nonstandard_smali_assets(tree)
    place_common_assets(tree)
    return assert_apktool_ok(tree, name, label)


if __name__ == '__main__':
    which = sys.argv[1:] or ['scav', 'orig']
    res = []
    if 'scav' in which:
        res.append(build_scav())
    if 'orig' in which:
        res.append(build_orig())
    print('DONE:', res, flush=True)
