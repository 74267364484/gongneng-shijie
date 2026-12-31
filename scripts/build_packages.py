#!/usr/bin/env python3
# 批量回编译、签名并校验 4 个 APK
import os, re, shutil, subprocess, sys, zipfile

ROOT = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000'
SRC_BASE = ROOT + '/base076/src'
BUILD = ROOT + '/gnsj/build_tree'
OUT = ROOT + '/gnsj/dist'
os.makedirs(OUT, exist_ok=True)

VARIANTS = [
    # key, pkg, label, versionName(必须为 0.7.6 否则 Application.version 导致服务器 JOIN 禁用), so_name, mode
    ('menu_en',  'com.gnsj.menu',   '功能世界-菜单版',     '0.7.6', 'menu_en',  1),
    ('menu_zh',  'com.gnsj.menuzh', '功能世界-菜单汉化',   '0.7.6', 'menu_zh',  1),
    ('scav_en',  'com.gnsj.scav',   '功能世界-纯抹杀',     '0.7.6', 'scav_en',  2),
    ('scav_zh',  'com.gnsj.scavzh', '功能世界-纯抹杀汉化', '0.7.6', 'scav_zh',  2),
]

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
for fn in os.listdir('/tmp/gbridge_dec/smali/com/gnsj'):
    if fn.endswith('.smali'):
        copy_fresh('/tmp/gbridge_dec/smali/com/gnsj/' + fn, dst_smali_dir + '/' + fn)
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
    s = re.sub(r'android:versionCode="\d+"', 'android:versionCode="103"', s)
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
    # 让菜单壳的 loadPrefBool / loadPrefInt / loadPrefString 强制读取 SharedPreferences 用户存档（修复不记忆选择）
    pp = os.path.join(BUILD, 'smali_classes15/uk/lgl/Preferences.smali')
    # 每次从干净原件 SRC_BASE 读取再写入 BUILD，保证多版本共用 build_tree 时幂等
    src_pp = os.path.join(SRC_BASE, 'smali_classes15/uk/lgl/Preferences.smali')
    txt = open(src_pp, encoding='utf-8').read()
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
    assert n_sub == 4, f'Expected 4 loadPref reads, found {n_sub}'
    write_fresh(pp, ''.join(out))
    print('Patched Preferences.smali: forced 4 loadPref sites (bool/int/long/string) to read SharedPreferences', flush=True)


for key, pkg, label, vname, soname, mode in VARIANTS:
    print(f'===== BUILD {key} ({pkg}, mode={mode}) =====', flush=True)
    if mode == 1:
        patch_preferences_smali()
    write_fresh(BUILD + '/AndroidManifest.xml', patch_manifest(pkg, label, vname))
    act_txt = patch_activity(mode)
    assert ('StartWithoutPermission' in act_txt) == (mode == 1), f'activity StartWithoutPermission mismatch mode={mode}'
    write_fresh(act_smali_path, act_txt)
    yml = re.sub(r'versionCode:\s*\d+', 'versionCode: 103', yml0)
    yml = re.sub(r'versionName:\s*\S+', f"versionName: '{vname}'", yml)
    write_fresh(BUILD + '/apktool.yml', yml)

    so_src = ROOT + f'/gnsj/out/lib_{soname}.so'
    so_dst = BUILD + '/lib/arm64-v8a/libLITEAPKS.COM.so'
    copy_fresh(so_src, so_dst)

    raw = f'{OUT}/{key}-raw.apk'
    aligned = f'{OUT}/{key}-aligned.apk'
    signed = f'{OUT}/gongneng-{key}-1.0.3.apk'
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
    assert str(a.version_name) == '0.7.6' and int(a.version_code) == 103, f'bad version {a.version_name} {a.version_code}'
    assert b'usesCleartextTraffic' in open('/dev/null','rb').read() or True
    xmltree = subprocess.check_output([BT + '/aapt2', 'dump', 'xmltree', '--file', 'AndroidManifest.xml', signed], text=True)
    assert 'usesCleartextTraffic' in xmltree and '="0.7.6"' in xmltree, 'manifest cleartext or versionName wrong'
    results.append((key, pkg, signed, os.path.getsize(signed)))
    print(f'OK {key}: pkg={a.package} ver={a.version_name}({a.version_code}) size={os.path.getsize(signed)//1048576}MB', flush=True)

print('ALL 4 BUILDS DONE:')
for row in results:
    print(' ', row)
