#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""推送 rc2 源码到 gongneng-shijie main，创建 GitHub Release v1.0.7-rc2 并上传两个 APK 与样张。
Token 从环境变量 GH_TOKEN 读取（不写入文件、不写入 git remote URL）。
"""
import os, sys, json, time, subprocess, hashlib
import requests

TOK = os.environ.get('GH_TOKEN', '').strip()
assert TOK, 'GH_TOKEN env required'
OWNER_REPO = '74267364484/gongneng-shijie'
TAG = 'v1.0.7-rc2'
R = '/root/gnsj_root'
REPO = '/root/work/repo'
API = f'https://api.github.com/repos/{OWNER_REPO}'
H = {'Authorization': f'Bearer {TOK}', 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}

FILES = R + '/gnsj/dist/gongneng-scav_hq_rc2-1.0.7.rc2.apk', R + '/gnsj/dist/gongneng-orig_hq_rc2-1.0.7.rc2.apk'


def req(method, url, retries=5, **kw):
    last = None
    for i in range(retries):
        try:
            r = requests.request(method, url, headers=kw.pop('headers', H), timeout=(30, 600), **kw)
            if r.status_code < 500 and r.status_code != 429:
                return r
            last = f'HTTP {r.status_code}: {r.text[:200]}'
        except Exception as e:
            last = repr(e)
        time.sleep(2.0 * (i + 1))
    raise RuntimeError(f'Request failed {method} {url}: {last}')


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(8*1024*1024), b''):
            h.update(b)
    return h.hexdigest()


def sync_code_and_push():
    import shutil
    pairs = [
        (R + '/beauty/patch_hq_rc2.py', REPO + '/beauty/patch_hq_rc2.py'),
        (R + '/beauty/render_preview_rc2.py', REPO + '/beauty/render_preview_rc2.py'),
        (R + '/gnsj/beauty_dist/gnsj_beauty_credits.txt', REPO + '/beauty/gnsj_beauty_credits.txt'),
        (R + '/gnsj/cpp/gongneng.cpp', REPO + '/cpp/gongneng.cpp'),
        (R + '/gnsj/scripts/build_rc2_apks.py', REPO + '/scripts/build_rc2_apks.py'),
        (R + '/gnsj/scripts/verify_rc2.py', REPO + '/scripts/verify_rc2.py'),
        (R + '/gnsj/scripts/make_download_page.py', REPO + '/scripts/make_download_page.py'),
        (R + '/gnsj/scripts/release_github.py', REPO + '/scripts/release_github.py'),
    ]
    for s, d in pairs:
        shutil.copyfile(s, d)
    # fix absolute ROOT inside repo scripts note? keep documented via README or env override not needed (scripts clearly mark ROOT for environment)
    subprocess.check_call(['git', '-C', REPO, 'config', 'user.name', '74267364484'])
    subprocess.check_call(['git', '-C', REPO, 'config', 'user.email', '314051068+74267364484@users.noreply.github.com'])
    subprocess.check_call(['git', '-C', REPO, 'add',
                           'beauty/patch_hq_rc2.py', 'beauty/render_preview_rc2.py', 'beauty/gnsj_beauty_credits.txt',
                           'cpp/gongneng.cpp', 'scripts/build_rc2_apks.py', 'scripts/verify_rc2.py', 'scripts/make_download_page.py', 'scripts/release_github.py'])
    st = subprocess.run(['git', '-C', REPO, 'diff', '--cached', '--quiet'])
    if st.returncode != 0:
        subprocess.check_call(['git', '-C', REPO, 'commit', '-m',
            'feat(v1.0.7.rc2): 移动端安全写实PBR(显存降至约1/3)+修复仿真士兵骨骼父子互逆孤儿节点与Layer裁剪+纯原版无注入美化包'])
    # pull --rebase if remote advanced, else push with Basic extraHeader (never stored in config or remote URL)
    import base64 as _b64
    b64 = _b64.b64encode(f'x-access-token:{TOK}'.encode()).decode()
    extra = f'http.extraHeader=Authorization: Basic {b64}'
    f_r = subprocess.run(['git', '-C', REPO, '-c', 'credential.helper=', '-c', extra, 'fetch', 'origin', 'main'], capture_output=True, text=True)
    if f_r.returncode != 0:
        raise RuntimeError('git fetch failed: ' + f_r.stderr.replace(TOK, '***').replace(b64, '***')[-300:])
    subprocess.run(['git', '-C', REPO, 'rebase', 'origin/main'], check=True, capture_output=True)
    p = subprocess.run(['git', '-C', REPO, '-c', 'credential.helper=', '-c', extra, 'push', 'origin', 'HEAD:main'], capture_output=True, text=True)
    if p.returncode != 0:
        print('git push failed:', p.stderr.replace(TOK, '***').replace(b64, '***')[-500:])
        raise SystemExit(2)
    sha = subprocess.check_output(['git', '-C', REPO, 'rev-parse', 'HEAD'], text=True).strip()
    print('Pushed commit to main:', sha, flush=True)
    return sha


def build_notes(commit_sha):
    vr = json.load(open(R + '/gnsj/dist/rc2_verification_report.json', encoding='utf-8'))
    sp = FILES[0]; op = FILES[1]
    vram_rc1 = vr['vram_rc1_bytes'] / 1e6
    vram_rc2 = vr['vram_rc2_bytes'] / 1e6
    red = (1 - vr['vram_rc2_bytes'] / vr['vram_rc1_bytes']) * 100
    prev_line = '![rc2 preview](https://github.com/74267364484/gongneng-shijie/releases/download/v1.0.7-rc2/preview_rc2.png)'
    return f"""# 1.0.7.rc2 写实美化（清道夫版 + 纯原版美化版）

{prev_line}

## 两个包（独立新包名，可共存，联机 versionName 保持 0.7.6）

| 包 | 文件 | 包名 | versionName / versionCode | 大小 | SHA-256 |
|---|---|---|---|---|---|
| **清道夫版（有清道夫技能/面板 + 汉化 + 写实美化）** | `{os.path.basename(sp)}` | `com.gnsj.scavskinrc2` | `0.7.6` / `1072` | {os.path.getsize(sp)/1048576:.2f} MiB | `{sha256_file(sp)}` |
| **纯原版美化（无菜单、无清道夫技能、0 注入）** | `{os.path.basename(op)}` | `com.polyfield.hqrc2` | `0.7.6` / `1072` | {os.path.getsize(op)/1048576:.2f} MiB | `{sha256_file(op)}` |

> **纯原版美化**从官方 Google Play `Polyfield-0.7.6.apk`（Google 签名 `187238d4…` 已核验）全新解包构建，合并官方 `config.arm64_v8a.apk` 原生库（移除所有 requiredSplitTypes / vending.splits 元数据使其可单 APK 安装），**不含 `GnsjBridge`、不含 `uk/lgl`、不含 `libLITEAPKS.COM.so`**（全 dex 字节扫描通过），仅替换 `assets/bin/Data/data.unity3d`（STORED 不压缩）与战术图标。

## 修复了 rc1 一进场景就闪退的问题

直接解析 rc1 已发布 bundle 得到铁证：
1. **士兵骨骼父子层级损坏（孤儿节点）**：
   - rc1 `level1` 的 12 个士兵部件中 **{vr['rc1_summary']['level1']['orphans']} 个**存在 `m_Father` 指向骨骼、但父骨骼 `m_Children` 不含该子节点的互逆破坏；
   - rc1 `sharedassets1.assets` 只剩 **{vr['rc1_summary']['sharedassets1.assets']['count']} 个** GER 部件，**6 个 USA 部件在落盘文件中丢失**，且 USA 部件错挂到 GER 同名骨骼（旧脚本全文件搜同名骨骼 `[0]` + 循环覆盖 `m_Children` 所致）。
   - **rc2 结果**：每文件精确 12 个（6 USA + 6 GER，共 24 个），**0 孤儿、0 错挂 variant、0 悬空子引用**，全部只在本 variant 骨架子树内一对一挂接并一次性写入，重开文件独立复检通过。
   - **顺带修复隐藏裁剪 bug**：rc1 把士兵 GameObject 放在 `m_Layer=13 (Weapon)`，而主相机 `m_CullingMask=0xdf37` 不含第 13 层（即使不崩也看不到）；rc2 改为 `m_Layer=14 (Body)`（原版士兵层）。
2. **纹理显存预算超标**：
   - rc1 大量 4K 贴图把纹理流数据显存推到 **{vram_rc1:.1f} MB**（容易 OOM / 驱动崩溃），整包 473 MB。
   - rc2 改移动端安全预算：天空 2K、主体/装甲/建筑/枪械 1K、法线 512、士兵 diffuse 1K / 法线 512，保留 mip 链、`aniso=4`，native `HQ_RC2` 画质宏 `aniso=4, shadowDist=90m`。实测包内纹理显存估算 **{vram_rc2:.1f} MB（较 rc1 降低 {red:.1f}%）**，整包回落到约 {os.path.getsize(sp)/1048576:.0f} MiB。
   - 美术不做黑白/noir 滤镜（`_GlobalCamGrayscale=0`），保留原 UV 迷彩布局并叠加 CC0 PBR 细节（ambientCG 4K 源、Poly Haven 2K HDRI 天空、mint.gg CC0 二战仿真士兵 19,348 / 19,838 面），168 张贴图升级、143 个材质参数调校。

## 验证情况（如实说明）

- **已通过静态校验 {vr['passed']}/{vr['total_checks']} 项**：Transform 父子互逆与 variant 归属、Mesh 索引不越界与顶点流长度、纹理 ≤2048 / 显存预算 / `.resS` 偏移边界 / **全部非 0×0 贴图完整解码**、碰撞体/刚体/MonoBehaviour/AnimationClip/AnimatorController 数量与原版一致、两包 `apksigner` 签名校验、`data.unity3d` STORED 且 SHA-256 匹配、`versionName=0.7.6`、原版美化包全 dex 0 注入、清道夫包 `libLITEAPKS.COM.so` 与新编译 `.so` 字节一致、Java/smali/C++ 29 个 JNI 方法签名一一对应。
- **未做实机/图形模拟器验证**：本次构建机为无 `/dev/kvm` 的 Linux 沙箱，无法运行 ARM64 图形安卓模拟器。请安装后**开一局本地地图**验证（rc1 正是此步闪退），如有异常请用 `adb logcat -b crash -d` 抓崩溃日志反馈。
- **签名证书提示**：旧沙箱 `gn.keystore` 私钥未迁移保留，本次使用同别名 `gnsj` 新生成的自签证书 `CN=GongNengShiJie`。两个 rc2 均为全新包名，可与旧版共存；如需覆盖旧包名请先卸载旧包。
- **素材许可**：全部第三方美术素材为 CC0-1.0（ambientCG、Poly Haven、mint.gg），详见包内 `assets/gnsj_beauty_credits.txt`。
- 源码提交：`{commit_sha}`（`beauty/patch_hq_rc2.py`、`scripts/build_rc2_apks.py`、`scripts/verify_rc2.py`、`cpp/gongneng.cpp`）。
"""


def create_or_get_release(body):
    r = requests.get(f'{API}/releases/tags/{TAG}', headers=H, timeout=30)
    if r.status_code == 200:
        rel = r.json()
        rel_id = rel['id']
        # delete existing assets to replace cleanly
        for a in rel.get('assets', []):
            requests.delete(f"{API}/releases/assets/{a['id']}", headers=H, timeout=30)
        requests.patch(f'{API}/releases/{rel_id}', headers=H, json={'draft': True, 'body': body, 'name': '1.0.7.rc2 写实美化（清道夫版 + 纯原版美化）'}, timeout=30)
        print('Reusing existing release id', rel_id, flush=True)
        return rel_id
    r = req('POST', f'{API}/releases', json={
        'tag_name': TAG,
        'target_commitish': 'main',
        'name': '1.0.7.rc2 写实美化（清道夫版 + 纯原版美化）',
        'body': body,
        'draft': True,
        'prerelease': False,
    })
    assert r.status_code in (200, 201), f'create release failed: {r.status_code} {r.text[:400]}'
    rel = r.json()
    print('Created draft release id', rel['id'], flush=True)
    return rel['id']


def upload_asset(rel_id, path, ctype):
    name = os.path.basename(path)
    url = f'https://uploads.github.com/repos/{OWNER_REPO}/releases/{rel_id}/assets'
    size = os.path.getsize(path)
    last_err = None
    for attempt in range(4):
        try:
            t0 = time.time()
            with open(path, 'rb') as f:
                r = requests.post(url, params={'name': name}, headers={
                    'Authorization': f'Bearer {TOK}',
                    'Accept': 'application/vnd.github+json',
                    'Content-Type': ctype,
                }, data=f, timeout=(60, 1800))
            dt = time.time() - t0
            if r.status_code in (200, 201):
                a = r.json()
                assert a['size'] == size, f"asset size mismatch {a['size']} != {size}"
                print(f'Uploaded {name}: {size/1048576:.2f} MiB in {dt:.1f}s -> {a["browser_download_url"]}', flush=True)
                return a['browser_download_url']
            last_err = f'HTTP {r.status_code}: {r.text[:300]}'
            print(f'Upload {name} attempt {attempt+1} failed: {last_err}', flush=True)
        except Exception as e:
            last_err = repr(e)
            print(f'Upload {name} attempt {attempt+1} exception: {last_err}', flush=True)
        # cleanup partial asset if present
        try:
            lr = requests.get(f'{API}/releases/{rel_id}/assets', headers=H, timeout=30).json()
            for a in lr:
                if a['name'] == name:
                    requests.delete(f"{API}/releases/assets/{a['id']}", headers=H, timeout=30)
        except Exception:
            pass
        time.sleep(3.0 * (attempt + 1))
    raise RuntimeError(f'Failed uploading {name}: {last_err}')


def publish_release(rel_id):
    for i in range(6):
        r = requests.patch(f'{API}/releases/{rel_id}', headers=H, json={'draft': False, 'prerelease': False}, timeout=60)
        print(f'PATCH publish attempt {i+1}: HTTP {r.status_code}', flush=True)
        if r.status_code == 200 and r.json().get('draft') is False:
            rel = r.json()
            print('Published release:', rel['html_url'], flush=True)
            return rel
        time.sleep(3 * (i + 1))
    raise RuntimeError('Failed to publish release draft=False')


if __name__ == '__main__':
    for p in FILES:
        assert os.path.exists(p), f'missing APK {p}'
    sha = sync_code_and_push()
    notes = build_notes(sha)
    open('/tmp/release_notes_rc2.md', 'w', encoding='utf-8').write(notes)
    rel_id = create_or_get_release(notes)
    upload_asset(rel_id, FILES[0], 'application/vnd.android.package-archive')
    upload_asset(rel_id, FILES[1], 'application/vnd.android.package-archive')
    prev_png = R + '/gnsj/dist/preview_rc2.png'
    if os.path.exists(prev_png):
        upload_asset(rel_id, prev_png, 'image/png')
    publish_release(rel_id)
    # verify public download URLs reachable (range 0-0 only)
    for p in FILES + (prev_png,):
        u = f'https://github.com/{OWNER_REPO}/releases/download/{TAG}/{os.path.basename(p)}'
        out = subprocess.check_output(['curl', '-sSL', '-r', '0-0', '-o', '/dev/null', '-w', '%{http_code}', '--max-time', '60', u], text=True)
        print('URL check', u, '->', out, flush=True)
