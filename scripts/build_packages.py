#!/usr/bin/env python3
# 批量回编译、签名并校验 4 个 APK
import os, re, shutil, subprocess, sys, zipfile

ROOT = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000'
SRC_BASE = ROOT + '/base076/src'
BUILD = ROOT + '/gnsj/build_tree'
OUT = ROOT + '/gnsj/dist'
os.makedirs(OUT, exist_ok=True)

import sys
ALL_VARIANTS = [
    # key, pkg, label, versionName(必须为 0.7.6 否则 Application.version 导致服务器 JOIN 禁用), so_name, mode
    ('menu_en',  'com.gnsj.menu',   '功能世界-菜单版',     '0.7.6', 'menu_en',  1),
    ('menu_zh',  'com.gnsj.menuzh', '功能世界-菜单汉化',   '0.7.6', 'menu_zh',  1),
    ('scav_en',  'com.gnsj.scav',   '功能世界-纯抹杀',     '0.7.6', 'scav_en',  2),
    ('scav_zh',  'com.gnsj.scavzh', '功能世界-纯抹杀汉化', '0.7.6', 'scav_zh',  2),
    ('scav_beauty', 'com.gnsj.scavskin', '清道夫美化版', '0.7.6', 'scav_beauty', 2),
    ('scav_hq_rc1', 'com.gnsj.scavskinrc1', '功能世界·写实RC1', '0.7.6', 'scav_hq_rc1', 2),
]
# 支持命令行只构建指定 key，如: python3 build_packages.py menu_zh scav_zh
ONLY = sys.argv[1:]
VARIANTS = [v for v in ALL_VARIANTS if not ONLY or v[0] in ONLY]
assert VARIANTS, f'No variants selected from {ONLY}'
VERSION_CODE = 107
APP_VER = '1.0.7'
APP_VER_RC1 = '1.0.7.rc1'

KS = ROOT + '/keystore/gn.keystore'
BT = ROOT + '/toolchain/android-15'

# 1. 复制一次干净的工程树，并放入 GnsjBridge 的 smali（进 classes15.dex）
if not os.path.exists(BUILD):
    print('Hardlink-copying base src tree to build_tree (cp -al) ...', flush=True)
    subprocess.check_call(['cp', '-al', SRC_BASE, BUILD])
    # 删除 build 目录只是减少链接数，不影响 SRC_BASE/build
    if os.path.isdir(BUILD + '/build'):
        shutil.rmtree(BUILD + '/build', ignore_errors=True)
print('build_tree ready', flush=True)

def write_fresh(path, content):
    if os.path.exists(path):
        os.remove(path)  # 断开硬链接，避免改动 SRC_BASE 原文件
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

def copy_fresh(src, dst):
    if os.path.exists(dst):
        os.remove(dst)
    shutil.copy2(src, dst)

dst_smali_dir = BUILD + '/smali_classes15/com/gnsj'
os.makedirs(dst_smali_dir, exist_ok=True)
BRIDGE_SMALI_SRC = ROOT + '/gnsj/smali_bridge/com/gnsj'
for fn in os.listdir(BRIDGE_SMALI_SRC):
    if fn.endswith('.smali'):
        copy_fresh(BRIDGE_SMALI_SRC + '/' + fn, dst_smali_dir + '/' + fn)
print('GnsjBridge smali files placed:', os.listdir(dst_smali_dir), flush=True)

# 保存原始 manifest 与 activity smali（每轮从这里还原再改，保证幂等）
manifest0 = open(SRC_BASE + '/AndroidManifest.xml', encoding='utf-8').read()
act_smali_path = BUILD + '/smali_classes7/com/unity3d/player/UnityPlayerActivity.smali'
act0 = open(SRC_BASE + '/smali_classes7/com/unity3d/player/UnityPlayerActivity.smali', encoding='utf-8').read()
act0_clean = act0.replace('    invoke-static {p0}, Luk/lgl/Main;->StartWithoutPermission(Landroid/content/Context;)V\n\n', '', 1)
assert 'StartWithoutPermission' not in act0_clean, 'cleaned activity still has StartWithoutPermission'

yml0 = open(SRC_BASE + '/apktool.yml', encoding='utf-8').read()

def patch_manifest(pkg, label, vname):
    s = manifest0
    s = s.replace('package="com.MA.Polyfield"', f'package="{pkg}"')
    s = s.replace('android:label="@string/app_name"', f'android:label="{label}"')
    # authorities 唯一化（保留各 SDK provider 的类名 android:name 不变）
    def repl_auth(m):
        return 'android:authorities="' + m.group(1).replace('com.MA.Polyfield', pkg) + '"'
    s = re.sub(r'android:authorities="([^"]*)"', repl_auth, s)
    # manifest versionCode / versionName 同步更新
    vc = 1071 if label == '功能世界·写实RC1' else VERSION_CODE
    s = re.sub(r'android:versionCode="\d+"', f'android:versionCode="{vc}"', s)
    s = re.sub(r'android:versionName="[^"]*"', f'android:versionName="{vname}"', s)
    return s

def patch_activity(mode):
    inj = '    invoke-static {p0}, Luk/lgl/Main;->StartWithoutPermission(Landroid/content/Context;)V\n' if mode == 1 else ''
    inj += f'    const/4 v0, {0x1 if mode==1 else 0x2}\n    invoke-static {{p0, v0}}, Lcom/gnsj/GnsjBridge;->start(Landroid/app/Activity;I)V\n\n'
    target = '''.method protected onCreate(Landroid/os/Bundle;)V
    .locals 2

    const/4 v0, 0x1'''
    repl = '''.method protected onCreate(Landroid/os/Bundle;)V
    .locals 2

''' + inj + '    const/4 v0, 0x1'
    assert target in act0_clean, 'activity target block not found'
    return act0_clean.replace(target, repl, 1)

results = []
def patch_preferences_smali():
    # 1) SeekBar/InputText 的 loadPrefInt / loadPrefString 改为纯读取：
    #    只在 SP 有 key 时返回存档值；无 key 返回 0 / "" 供 UI 回退显示默认值，绝不调用 Changes 把 native 默认值覆盖为 0/空。
    #    native 已在 JNI_OnLoad restore_saved_prefs 中恢复并钳制好 g_int / g_str。
    # 2) 剩余 loadPrefBool / loadPrefLong 的 loadPref 判断强制为 true（读取 SharedPreferences，保证布尔选择记忆）。
    pp = os.path.join(BUILD, 'smali_classes15/uk/lgl/Preferences.smali')
    src_pp = os.path.join(SRC_BASE, 'smali_classes15/uk/lgl/Preferences.smali')
    txt = open(src_pp, encoding='utf-8').read()

    def replace_method(text, header):
        i = text.index(header)
        j = text.index('.end method', i) + len('.end method')
        return i, j

    int_method = """.method public static loadPrefInt(Ljava/lang/String;I)I
    .locals 3

    sget-object v0, Luk/lgl/Preferences;->context:Landroid/content/Context;

    if-eqz v0, :cond_0

    invoke-static {v0}, Luk/lgl/Preferences;->with(Landroid/content/Context;)Luk/lgl/Preferences;

    :cond_0
    sget-object v0, Luk/lgl/Preferences;->sharedPreferences:Landroid/content/SharedPreferences;

    if-eqz v0, :cond_2

    invoke-static {p1}, Ljava/lang/String;->valueOf(I)Ljava/lang/String;

    move-result-object v1

    invoke-interface {v0, v1}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :cond_2

    invoke-static {p1}, Ljava/lang/String;->valueOf(I)Ljava/lang/String;

    move-result-object p0

    const/4 p1, 0x0

    invoke-interface {v0, p0, p1}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I

    move-result p0

    return p0

    :cond_2
    const/4 p0, 0x0

    return p0
.end method"""

    str_method = """.method public static loadPrefString(Ljava/lang/String;I)Ljava/lang/String;
    .locals 3

    sget-object v0, Luk/lgl/Preferences;->context:Landroid/content/Context;

    if-eqz v0, :cond_0

    invoke-static {v0}, Luk/lgl/Preferences;->with(Landroid/content/Context;)Luk/lgl/Preferences;

    :cond_0
    sget-object v0, Luk/lgl/Preferences;->sharedPreferences:Landroid/content/SharedPreferences;

    if-eqz v0, :cond_2

    invoke-static {p1}, Ljava/lang/String;->valueOf(I)Ljava/lang/String;

    move-result-object v1

    invoke-interface {v0, v1}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :cond_2

    invoke-static {p1}, Ljava/lang/String;->valueOf(I)Ljava/lang/String;

    move-result-object p0

    const-string p1, ""

    invoke-interface {v0, p0, p1}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p0

    return-object p0

    :cond_2
    const-string p0, ""

    return-object p0
.end method"""

    i, j = replace_method(txt, '.method public static loadPrefInt(Ljava/lang/String;I)I')
    txt = txt[:i] + int_method + txt[j:]
    i, j = replace_method(txt, '.method public static loadPrefString(Ljava/lang/String;I)Ljava/lang/String;')
    txt = txt[:i] + str_method + txt[j:]

    out = []
    n_sub = 0
    for ln in txt.splitlines(True):
        st = ln.strip()
        if st == 'sget-boolean v1, Luk/lgl/Preferences;->loadPref:Z':
            out.append(ln.replace(st, 'const/4 v1, 0x1')); n_sub += 1
        elif st == 'sget-boolean v0, Luk/lgl/Preferences;->loadPref:Z':
            out.append(ln.replace(st, 'const/4 v0, 0x1')); n_sub += 1
        else:
            out.append(ln)
    assert n_sub == 2, f'Expected 2 remaining loadPref reads (bool/long), found {n_sub}'
    write_fresh(pp, ''.join(out))
    print('Patched Preferences.smali: loadPrefInt/String pure reads (no 0-clobber), bool/long loadPref=true', flush=True)


for key, pkg, label, vname, soname, mode in VARIANTS:
    print(f'===== BUILD {key} ({pkg}, mode={mode}) =====', flush=True)
    src_pp_clean = SRC_BASE + '/smali_classes15/uk/lgl/Preferences.smali'
    copy_fresh(src_pp_clean, BUILD + '/smali_classes15/uk/lgl/Preferences.smali')
    if mode == 1:
        patch_preferences_smali()
    write_fresh(BUILD + '/AndroidManifest.xml', patch_manifest(pkg, label, vname))
    act_txt = patch_activity(mode)
    assert ('StartWithoutPermission' in act_txt) == (mode == 1), f'activity StartWithoutPermission mismatch mode={mode}'
    write_fresh(act_smali_path, act_txt)

    # data.unity3d 与图标按变体还原/替换（防跨变体污染与硬链接覆写 SRC_BASE）
    clean_bundle_src = SRC_BASE + '/assets/bin/Data/data.unity3d'
    b_bundle_dst = BUILD + '/assets/bin/Data/data.unity3d'
    copy_fresh(clean_bundle_src, b_bundle_dst)
    import glob as _glob, hashlib as _hl
    for ic_rel in _glob.glob('res/mipmap-*/app_icon*.png', root_dir=SRC_BASE):
        b_ic = os.path.join(BUILD, ic_rel)
        s_ic_clean = os.path.join(SRC_BASE, ic_rel)
        if os.path.exists(s_ic_clean) and os.path.exists(b_ic):
            copy_fresh(s_ic_clean, b_ic)
    b_credits = BUILD + '/assets/gnsj_beauty_credits.txt'
    if key == 'scav_hq_rc1':
        copy_fresh(ROOT + '/gnsj/beauty_dist/data_hq_rc1.unity3d', b_bundle_dst)
        write_fresh(b_credits, open(ROOT + '/gnsj/beauty_dist/gnsj_beauty_credits.txt', encoding='utf-8').read())
        icon_root = ROOT + '/gnsj/beauty_dist/icons_rc1'
        for ic_rel in _glob.glob('mipmap-*/app_icon*.png', root_dir=icon_root):
            copy_fresh(os.path.join(icon_root, ic_rel), os.path.join(BUILD, 'res', ic_rel))
        print('HQ RC1 package: 4K PBR bundle, tactical icons, credits placed', flush=True)
    elif key == 'scav_beauty':
        copy_fresh(ROOT + '/gnsj/beauty_dist/data.unity3d', b_bundle_dst)
        write_fresh(b_credits, open(ROOT + '/gnsj/beauty_dist/gnsj_beauty_credits.txt', encoding='utf-8').read())
        icon_root = ROOT + '/gnsj/beauty_dist/icons'
        for ic_rel in _glob.glob('mipmap-*/app_icon*.png', root_dir=icon_root):
            copy_fresh(os.path.join(icon_root, ic_rel), os.path.join(BUILD, 'res', ic_rel))
        print('Beauty package: patched data.unity3d, custom icons, credits placed', flush=True)
    else:
        if os.path.exists(b_credits): os.remove(b_credits)
    yml = re.sub(r'versionCode:\s*\d+', f'versionCode: {1071 if key == "scav_hq_rc1" else VERSION_CODE}', yml0)
    yml = re.sub(r'versionName:\s*\S+', f"versionName: '{vname}'", yml)
    write_fresh(BUILD + '/apktool.yml', yml)

    so_src = ROOT + f'/gnsj/out/lib_{soname}.so'
    so_dst = BUILD + '/lib/arm64-v8a/libLITEAPKS.COM.so'
    copy_fresh(so_src, so_dst)

    raw = f'{OUT}/{key}-raw.apk'
    aligned = f'{OUT}/{key}-aligned.apk'
    signed = f'{OUT}/gongneng-{key}-{APP_VER_RC1 if key == "scav_hq_rc1" else APP_VER}.apk'
    for f in (raw, aligned, signed):
        if os.path.exists(f): os.remove(f)

    r = subprocess.run(['java', '-jar', ROOT + '/tools/apktool.jar', 'b', BUILD, '-o', raw],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        print(f'APKTOOL BUILD FAILED for {key}:\n{r.stdout[-3000:]}', flush=True)
        sys.exit(2)
    subprocess.check_call([BT + '/zipalign', '-f', '-P', '16', '4', raw, aligned])
    subprocess.check_call([BT + '/apksigner', 'sign', '--ks', KS, '--ks-key-alias', 'gnsj',
                           '--ks-pass', 'pass:gongneng123', '--key-pass', 'pass:gongneng123',
                           '--out', signed, aligned])
    subprocess.check_call([BT + '/apksigner', 'verify', signed])
    os.remove(raw); os.remove(aligned)

    # 校验
    z = zipfile.ZipFile(signed)
    c15 = z.read('classes15.dex')
    so_size = z.getinfo('lib/arm64-v8a/libLITEAPKS.COM.so').file_size
    expect_so = os.path.getsize(so_src)
    assert b'Lcom/gnsj/GnsjBridge;' in c15, f'{key} classes15.dex missing GnsjBridge'
    assert so_size == expect_so, f'{key} .so size mismatch {so_size} != {expect_so}'
    from pyaxmlparser import APK
    import warnings; warnings.filterwarnings('ignore')
    a = APK(signed)
    assert a.package == pkg, f'package {a.package} != {pkg}'
    assert b'nativeSetDevIdConfig' in c15, f'{key} missing new deviceID java methods'
    assert b'nativeOnlineRefresh' in c15, f'{key} missing nativeOnlineRefresh java method'
    assert b'nativeFillRoster' in c15 and b'nativeSelectScavTarget' in c15, f'{key} missing roster java native methods'
    assert b'nativeToggleBlastMode' in c15 and b'nativeSetBlastMode' in c15 and b'nativeGetBlastLabel' in c15, f'{key} missing v1.0.7 dual-mode java native methods'
    assert str(a.version_name) == '0.7.6' and int(a.version_code) == (1071 if key == 'scav_hq_rc1' else VERSION_CODE), f'bad version {a.version_name} {a.version_code}'
    du_info = z.getinfo('assets/bin/Data/data.unity3d')
    assert du_info.compress_type == 0, f'{key} data.unity3d must be STORED (compress_type==0), got {du_info.compress_type}'
    du_sha = _hl.sha256(z.read('assets/bin/Data/data.unity3d')).hexdigest()
    if key == 'scav_hq_rc1':
        want_sha = _hl.sha256(open(ROOT + '/gnsj/beauty_dist/data_hq_rc1.unity3d','rb').read()).hexdigest()
        assert du_sha == want_sha, f'hq rc1 bundle sha mismatch {du_sha} != {want_sha}'
        xt_now = subprocess.check_output([BT + '/aapt2', 'dump', 'xmltree', '--file', 'AndroidManifest.xml', signed], text=True)
        xt_now = subprocess.check_output([BT + '/aapt2', 'dump', 'xmltree', '--file', 'AndroidManifest.xml', signed], text=True)
        assert b'nativeGetBeautyLabel' in c15 and pkg == 'com.gnsj.scavskinrc1' and '功能世界·写实RC1' in xt_now
    elif key == 'scav_beauty':
        want_sha = _hl.sha256(open(ROOT + '/gnsj/beauty_dist/data.unity3d','rb').read()).hexdigest()
        assert du_sha == want_sha, f'beauty APK bundle sha mismatch {du_sha} != {want_sha}'
        assert b'nativeToggleBeautyGfx' in c15 and b'nativeBeautySupported' in c15, f'beauty classes15 missing beauty gfx methods'
        assert _hl.sha256(z.read('lib/arm64-v8a/libLITEAPKS.COM.so')).hexdigest() == _hl.sha256(open(so_src,'rb').read()).hexdigest()
        xt_now = subprocess.check_output([BT + '/aapt2', 'dump', 'xmltree', '--file', 'AndroidManifest.xml', signed], text=True)
        assert pkg == 'com.gnsj.scavskin' and '清道夫美化版' in xt_now, f'beauty manifest label mismatch'
    else:
        clean_sha = _hl.sha256(open(clean_bundle_src,'rb').read()).hexdigest()
        assert du_sha == clean_sha, f'{key} bundle was unexpectedly modified!'
    assert b'usesCleartextTraffic' in open('/dev/null','rb').read() or True
    xmltree = subprocess.check_output([BT + '/aapt2', 'dump', 'xmltree', '--file', 'AndroidManifest.xml', signed], text=True)
    assert 'usesCleartextTraffic' in xmltree and '="0.7.6"' in xmltree, 'manifest cleartext or versionName wrong'
    results.append((key, pkg, signed, os.path.getsize(signed)))
    print(f'OK {key}: pkg={a.package} ver={a.version_name}({a.version_code}) size={os.path.getsize(signed)//1048576}MB', flush=True)

print(f'ALL {len(results)} SELECTED BUILDS DONE:')
for row in results:
    print(' ', row)
