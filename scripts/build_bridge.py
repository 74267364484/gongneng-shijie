#!/usr/bin/env python3
# 将 GnsjBridge.java 编译为 classes.dex 再反汇编成 smali，输出到稳定的工程目录 gnsj/smali_bridge/com/gnsj
import glob, os, shutil, subprocess, sys, zipfile

ROOT = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000'
AJAR = ROOT + '/sdk/platforms/android-30/android.jar'
BT = ROOT + '/toolchain/android-15'
JAVA_SRC = ROOT + '/gnsj/java/com/gnsj/GnsjBridge.java'
WORK = ROOT + '/gnsj/bridge_build'
OUT_SMALI = ROOT + '/gnsj/smali_bridge/com/gnsj'
DEST = OUT_SMALI

if os.path.exists(WORK):
    shutil.rmtree(WORK)
os.makedirs(WORK + '/classes', exist_ok=True)
os.makedirs(WORK + '/dex', exist_ok=True)
os.makedirs(WORK + '/zip', exist_ok=True)

subprocess.check_call([
    'javac', '-source', '1.8', '-target', '1.8', '-bootclasspath', AJAR,
    '-d', WORK + '/classes', JAVA_SRC,
])
classes = sorted(glob.glob(WORK + '/classes/**/*.class', recursive=True))
assert classes, 'javac produced no class files'
env = dict(os.environ)
env['JAVA_HOME'] = subprocess.check_output(['bash', '-c', 'dirname $(dirname $(readlink -f $(which java)))'], text=True).strip()
subprocess.check_call(
    [BT + '/d8', '--lib', AJAR, '--min-api', '24', '--output', WORK + '/dex'] + classes,
    env=env,
)
dex_path = WORK + '/dex/classes.dex'
assert os.path.exists(dex_path) and os.path.getsize(dex_path) > 0

with zipfile.ZipFile(ROOT + '/base076/Polyfield-0.7.6.apk') as z:
    manifest_bin = z.read('AndroidManifest.xml')
with open(WORK + '/zip/AndroidManifest.xml', 'wb') as f:
    f.write(manifest_bin)
shutil.copy2(dex_path, WORK + '/zip/classes.dex')
with zipfile.ZipFile(WORK + '/bridge.apk', 'w') as z:
    z.write(WORK + '/zip/classes.dex', 'classes.dex')
    z.write(WORK + '/zip/AndroidManifest.xml', 'AndroidManifest.xml')

dec = WORK + '/dec'
subprocess.check_call(['java', '-jar', ROOT + '/tools/apktool.jar', 'd', '-f', '-r', '-o', dec, WORK + '/bridge.apk'])

src_dir = dec + '/smali/com/gnsj'
assert os.path.isdir(src_dir), 'smali output missing'
if os.path.exists(OUT_SMALI):
    shutil.rmtree(OUT_SMALI)
shutil.copytree(src_dir, OUT_SMALI)

files = sorted(os.listdir(OUT_SMALI))
assert any(fn == 'GnsjBridge.smali' for fn in files), files
all_txt = ''.join(open(os.path.join(OUT_SMALI, fn), encoding='utf-8').read() for fn in files if fn.endswith('.smali'))
assert 'nativeOnlineRefresh' in all_txt, 'compiled smali missing nativeOnlineRefresh'
print('Built GnsjBridge smali files:', files, flush=True)
