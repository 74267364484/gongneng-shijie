#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builds the three v1.0.8 APKs signed with ORIGINAL gn.keystore:
1) gongneng-scav_zh-1.0.8.apk      pkg com.gnsj.scavzh      普通清道夫（原版贴图 0 改动 + 折叠悬浮窗） -> 可覆盖官方 v1.0.7 普通清道夫
2) gongneng-scav_beauty-1.0.8.apk  pkg com.gnsj.scavskin    写实美化清道夫（全写实统一 bundle + 折叠悬浮窗 + UI 皮肤） -> 可覆盖官方美化共存版
3) gongneng-orig_hq-1.0.8.apk      pkg com.polyfield.hq108  纯原版写实美化（无菜单无清道夫无悬浮层，全写实统一 bundle + UI 皮肤）
联机铁律：versionName 全部保持 "0.7.6"；versionCode 统一 1080（高于 107/1072 便于覆盖）。
"""
import os, re, shutil, subprocess, sys, zipfile, hashlib, glob

ROOT = '/root/gnsj_root'
JAVA_HOME = '/root/.local/share/mise/installs/java/17'
ENV = dict(os.environ, JAVA_HOME=JAVA_HOME, PATH=JAVA_HOME + '/bin:' + os.environ['PATH'])
JAVA = JAVA_HOME + '/bin/java'
APKTOOL = ROOT + '/tools/apktool.jar'
FW = '/tmp/apktool_fw108'
BT = ROOT + '/toolchain/android-15'
KS = ROOT + '/keystore/gn.keystore'
KS_PASS = 'gongneng123'
KS_ALIAS = 'gnsj'

OUT_DIR = ROOT + '/dist_v108'
os.makedirs(OUT_DIR, exist_ok=True)

SRC_SCAV = ROOT + '/base076/src_scavzh_clean'
SRC_OFFICIAL = ROOT + '/base076/src_official_clean'
CONFIG_ARM64 = ROOT + '/base076/config.arm64_v8a.apk'
BUNDLE_REALISTIC = ROOT + '/dist_v108/data_unity_v108_realistic.unity3d'
FOLD_SMALI_SRC = ROOT + '/work/bridge_build/dec/smali/com/gnsj'
SCAV_SO_REALISTIC = ROOT + '/lib_scav_hq_rc2_from_apk.so'  # BEAUTY_GFX=1, HQ_RC2=1 (aniso=4, shadowDist=90)
ICONS = ROOT + '/icons_tactical'


def run(cmd):
    print('+', ' '.join(str(c) for c in cmd)[:200], flush=True)
    subprocess.run([str(c) for c in cmd], env=ENV, check=True)


def clean_tree(dst, src, copy_build=False):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    ign = None if copy_build else shutil.ignore_patterns('build')
    shutil.copytree(src, dst, ignore=ign)


def strip_smali_assets(tree):
    sd = os.path.join(tree, 'smali_assets')
    if os.path.isdir(sd):
        shutil.rmtree(sd)
    assert os.path.exists(os.path.join(tree, 'assets', 'audience_network.dex'))


def place_fold_smali(tree):
    dst = os.path.join(tree, 'smali_classes15', 'com', 'gnsj')
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(FOLD_SMALI_SRC)):
        if f.endswith('.smali'):
            shutil.copyfile(os.path.join(FOLD_SMALI_SRC, f), os.path.join(dst, f))
    # ensure only one GnsjBridge.start (mode=2) in UnityPlayerActivity, no uk.lgl menu start
    act_p = os.path.join(tree, 'smali_classes7/com/unity3d/player/UnityPlayerActivity.smali')
    act = open(act_p, encoding='utf-8').read()
    assert act.count('Lcom/gnsj/GnsjBridge;->start(Landroid/app/Activity;I)V') == 1, 'scav base must already have 1 GnsjBridge.start'
    assert 'StartWithoutPermission' not in act, 'scav base should not have uk.lgl StartWithoutPermission'


def set_manifest_common(tree, pkg, label):
    mp = os.path.join(tree, 'AndroidManifest.xml')
    m = open(mp, encoding='utf-8').read()
    # set package
    m = re.sub(r'package="[^"]*"', f'package="{pkg}"', m, count=1)
    # replace authorities referencing known old package names (com.gnsj.scavzh or com.MA.Polyfield)
    def repl_auth(match):
        val = match.group(1)
        for old in ('com.gnsj.scavzh', 'com.MA.Polyfield', 'com.gnsj.scavskin'):
            if val.startswith(old):
                val = pkg + val[len(old):]
                break
        return f'android:authorities="{val}"'
    m = re.sub(r'android:authorities="([^"]*)"', repl_auth, m)
    # permission names DYNAMIC_RECEIVER
    m = m.replace('com.gnsj.scavzh.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION', pkg + '.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION')
    m = m.replace('com.MA.Polyfield.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION', pkg + '.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION')
    # label literal on application and activity
    m = re.sub(r'android:label="[^"]*"', f'android:label="{label}"', m)
    # version attributes if present
    m = re.sub(r'android:versionCode="\d+"', 'android:versionCode="1080"', m)
    m = re.sub(r'android:versionName="[^"]*"', 'android:versionName="0.7.6"', m)
    # remove split requirements
    m = m.replace(' android:requiredSplitTypes="base__abi"', '')
    m = m.replace(' android:splitTypes=""', '')
    m = re.sub(r'\s*<meta-data\s+android:name="com\.android\.vending\.splits(?:\.required)?"[^>]*/>', '', m)
    assert 'requiredSplitTypes' not in m and 'com.android.vending.splits' not in m
    open(mp, 'w', encoding='utf-8').write(m)
    # strings.xml app_name
    sp = os.path.join(tree, 'res', 'values', 'strings.xml')
    s = open(sp, encoding='utf-8').read()
    s = re.sub(r'(<string name="app_name">)[^<]*(</string>)', lambda mm: mm.group(1) + label + mm.group(2), s)
    open(sp, 'w', encoding='utf-8').write(s)
    # apktool.yml
    yp = os.path.join(tree, 'apktool.yml')
    y = open(yp, encoding='utf-8').read()
    y = re.sub(r'versionCode:\s*\d+', 'versionCode: 1080', y)
    y = re.sub(r"versionName:\s*'?[^'\n]+'?", "versionName: '0.7.6'", y)
    if '- assets/bin/Data/data.unity3d' not in y:
        y = y.replace('doNotCompress:\n', 'doNotCompress:\n- assets/bin/Data/data.unity3d\n', 1)
    open(yp, 'w', encoding='utf-8').write(y)


def place_bundle_and_icons(tree, bundle_src_or_none, use_tactical_icons):
    bdst = os.path.join(tree, 'assets/bin/Data/data.unity3d')
    if bundle_src_or_none is not None:
        shutil.copyfile(bundle_src_or_none, bdst)
    if use_tactical_icons:
        for src in glob.glob(ICONS + '/mipmap-*/app_icon*.png'):
            rel = os.path.relpath(src, ICONS)
            dst = os.path.join(tree, 'res', rel)
            if os.path.exists(dst):
                shutil.copyfile(src, dst)
    credits_dst = os.path.join(tree, 'assets/gnsj_beauty_credits.txt')
    if bundle_src_or_none is not None:
        shutil.copyfile(ROOT + '/dist_v108/gnsj_beauty_credits.txt', credits_dst)
    elif os.path.exists(credits_dst):
        os.remove(credits_dst)


def build_and_sign(tree, out_name):
    raw = f'/tmp/{out_name}.raw.apk'
    aligned = f'/tmp/{out_name}.aligned.apk'
    signed = os.path.join(OUT_DIR, out_name)
    for p in (raw, aligned, signed):
        if os.path.exists(p):
            os.remove(p)
    run([JAVA, '-jar', APKTOOL, 'b', tree, '-o', raw, '-p', FW])
    assert os.path.exists(raw), 'raw apk missing after apktool b'
    run([BT + '/zipalign', '-f', '-P', '16', '4', raw, aligned])
    run([BT + '/apksigner', 'sign', '--ks', KS, '--ks-key-alias', KS_ALIAS,
         '--ks-pass', 'pass:' + KS_PASS, '--key-pass', 'pass:' + KS_PASS,
         '--out', signed, aligned])
    run([BT + '/apksigner', 'verify', signed])
    os.remove(raw); os.remove(aligned)
    # remove .idsig sidecar so clean release dir
    idsig = signed + '.idsig'
    if os.path.exists(idsig):
        os.remove(idsig)
    print('OK built', signed, os.path.getsize(signed) / 1048576, 'MiB', flush=True)
    return signed


if __name__ == '__main__':
    only = sys.argv[1:]
    # A. 普通清道夫 (build first so B can reuse its smali compile cache)
    t_plain = ROOT + '/work/apk_plain_src'
    t_hq = ROOT + '/work/apk_hq_scav_src'
    t_orig = ROOT + '/work/apk_orig_src'

    if not only or 'plain' in only:
        print('=== Building plain scavenger v1.0.8 (com.gnsj.scavzh) ===', flush=True)
        clean_tree(t_plain, SRC_SCAV, copy_build=False)
        strip_smali_assets(t_plain)
        place_fold_smali(t_plain)
        set_manifest_common(t_plain, 'com.gnsj.scavzh', '清道夫1.0.8')
        # keep original unmodified data.unity3d & original scavenger .so untouched!
        place_bundle_and_icons(t_plain, None, False)
        build_and_sign(t_plain, 'gongneng-scav_zh-1.0.8.apk')

    if not only or 'hq' in only:
        print('=== Building HQ realistic scavenger v1.0.8 (com.gnsj.scavskin) ===', flush=True)
        # reuse plain's smali build cache for fast apktool rebuild
        clean_tree(t_hq, t_plain if os.path.isdir(t_plain) else SRC_SCAV, copy_build=True)
        place_fold_smali(t_hq)
        set_manifest_common(t_hq, 'com.gnsj.scavskin', '写实清道夫1.0.8')
        shutil.copyfile(SCAV_SO_REALISTIC, os.path.join(t_hq, 'lib/arm64-v8a/libLITEAPKS.COM.so'))
        place_bundle_and_icons(t_hq, BUNDLE_REALISTIC, True)
        build_and_sign(t_hq, 'gongneng-scav_beauty-1.0.8.apk')

    if not only or 'orig' in only:
        print('=== Building pure original HQ beauty v1.0.8 (com.polyfield.hq108) ===', flush=True)
        clean_tree(t_orig, SRC_OFFICIAL, copy_build=False)
        strip_smali_assets(t_orig)
        # merge official arm64 libs from config.arm64_v8a.apk
        z = zipfile.ZipFile(CONFIG_ARM64)
        for n in z.namelist():
            if n.startswith('lib/arm64-v8a/') and n.endswith('.so'):
                dst = os.path.join(t_orig, n)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with z.open(n) as s, open(dst, 'wb') as o:
                    shutil.copyfileobj(s, o)
        assert not os.path.exists(os.path.join(t_orig, 'lib/arm64-v8a/libLITEAPKS.COM.so'))
        set_manifest_common(t_orig, 'com.polyfield.hq108', 'Polyfield写实1.0.8')
        # keep manifest labels @string/app_name for original so strings.xml applies cleanly
        mp = os.path.join(t_orig, 'AndroidManifest.xml')
        m = open(mp).read()
        m = m.replace('android:label="Polyfield写实1.0.8"', 'android:label="@string/app_name"')
        open(mp, 'w').write(m)
        place_bundle_and_icons(t_orig, BUNDLE_REALISTIC, True)
        build_and_sign(t_orig, 'gongneng-orig_hq-1.0.8.apk')

    print('ALL REQUESTED v1.0.8 BUILDS COMPLETED!', flush=True)
