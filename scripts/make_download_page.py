#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据实际构建产物生成 /workspace/gnsj-dl/index.html（所有 SHA / 大小 / 校验数字均读真实文件）。"""
import os, json, hashlib, shutil

R = '/root/gnsj_root'
OUT = '/workspace/gnsj-dl'
os.makedirs(OUT, exist_ok=True)

REPO_REL = 'https://github.com/74267364484/gongneng-shijie/releases/download/v1.0.7-rc2'

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

scav_p = R + '/gnsj/dist/gongneng-scav_hq_rc2-1.0.7.rc2.apk'
orig_p = R + '/gnsj/dist/gongneng-orig_hq_rc2-1.0.7.rc2.apk'
prev_p = R + '/gnsj/dist/preview_rc2.png'
prev_local = OUT + '/preview_rc2.png'
if os.path.exists(prev_p) and not os.path.exists(prev_local):
    shutil.copyfile(prev_p, prev_local)
if os.path.exists('/root/work/ref/preview_hq_pbr_rc1.png'):
    shutil.copyfile('/root/work/ref/preview_hq_pbr_rc1.png', OUT + '/preview_rc1.png')

scav_name = os.path.basename(scav_p)
orig_name = os.path.basename(orig_p)
scav_size = os.path.getsize(scav_p)
orig_size = os.path.getsize(orig_p)
scav_sha = sha256_file(scav_p)
orig_sha = sha256_file(orig_p)

vr = json.load(open(R + '/gnsj/dist/rc2_verification_report.json', encoding='utf-8'))
vram_rc1_mb = vr['vram_rc1_bytes'] / 1e6
vram_rc2_mb = vr['vram_rc2_bytes'] / 1e6
red_pct = (1 - vr['vram_rc2_bytes'] / vr['vram_rc1_bytes']) * 100
passed = vr['passed']; total = vr['total_checks']

html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>1.0.7.rc2 写实美化 · 清道夫版 &amp; 纯原版美化版</title>
<style>
:root{{color-scheme:dark}}
*{{box-sizing:border-box}}
body{{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans CJK SC",system-ui,sans-serif;background:#0d1218;color:#e8eef4;margin:0;padding:24px 14px;line-height:1.65}}
.wrap{{max-width:860px;margin:0 auto}}
h1{{font-size:26px;margin:0 0 6px;color:#f3f6f9}}
.sub{{color:#9fb3c4;font-size:14px;margin-bottom:18px}}
.card{{background:#18212b;border:1px solid #2a3948;border-radius:16px;padding:20px 20px 18px;margin-bottom:18px}}
.card.rec{{border:2px solid #e6b84c;background:linear-gradient(180deg,#23251b 0%,#18212b 45%)}}
.card.plain{{border:2px solid #4fc3f7}}
h2{{font-size:20px;margin:4px 0 8px}}
p{{margin:6px 0;color:#bfd0de;font-size:14px}}
.tag{{display:inline-block;font-size:12px;padding:2px 9px;border-radius:999px;background:#263646;color:#9fd0ff;margin:2px 6px 2px 0}}
.tag.gold{{background:#3d2e10;color:#ffd54f}}.tag.green{{background:#143329;color:#6fe3b5}}.tag.blue{{background:#103040;color:#4dd0e1}}.tag.warn{{background:#3d2412;color:#ffb74d}}
a.btn{{display:block;margin:12px 0 6px;background:#e6b84c;color:#181818;text-align:center;padding:15px;border-radius:12px;font-weight:800;text-decoration:none;font-size:17px}}
a.btn.blue{{background:#64b5f6;color:#0b1b2b}}
a.mirror{{display:block;text-align:center;color:#82cafd;text-decoration:none;font-size:13px;margin-top:6px;word-break:break-all}}
.hash{{background:#0f161d;border:1px solid #2b3a48;border-radius:8px;padding:10px 12px;font-family:ui-monospace,Menlo,monospace;font-size:12px;color:#9fd0ff;word-break:break-all;margin-top:10px}}
.notice{{background:#17222b;border-left:4px solid #4caf50;padding:12px 14px;border-radius:8px;font-size:13.5px;color:#c8d6df;margin:12px 0}}
.notice.warn{{border-left-color:#ffa726}}.notice.blue{{border-left-color:#42a5f5}}.notice.danger{{border-left-color:#ef5350}}
ul{{margin:6px 0;padding-left:20px;font-size:13.5px;color:#c4d2de}}
li{{margin:4px 0}}
code{{color:#9fd0ff;font-size:12.5px;word-break:break-all}}
img.prev{{width:100%;border-radius:12px;border:1px solid #2c3b4a;display:block;margin:10px 0}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;margin:8px 0}}
td,th{{border:1px solid #2b3a48;padding:7px 8px;text-align:left}}
th{{color:#ffd54f;background:#202b25}}
</style></head><body><div class="wrap">
<h1>1.0.7.rc2 写实美化：清道夫版 + 纯原版美化版</h1>
<div class="sub">基于官方 Google Play Polyfield <code>0.7.6</code>（arm64-v8a）· 联机 <code>versionName="0.7.6"</code> 保持不变 · 两包均为全新独立包名可共存 · <code>versionCode=1072</code></div>

<div class="notice warn">
  <b>下载地址说明（重要）</b>：旧固定下载页 <code>https://a53a3e7cab05ad203.app.workbuddy.host/?sharecode=LNJ37JLGKS</code> 绑定旧 WorkBuddy 沙箱，换平台后<b>无法再由我们更新其内容</b>，旧页仍挂的是会闪退的 rc1。<br>
  请从本页或 <b>GitHub Release v1.0.7-rc2</b> 下载：<a class="mirror" style="text-align:left;display:inline;color:#82cafd" href="https://github.com/74267364484/gongneng-shijie/releases/tag/v1.0.7-rc2">https://github.com/74267364484/gongneng-shijie/releases/tag/v1.0.7-rc2</a>
</div>

<div class="card">
  <span class="tag green">先看样张</span><span class="tag gold">实包贴图解码渲染</span><span class="tag blue">非伪造截图</span>
  <h2>rc2 图像样例预览</h2>
  <p>下方中/右仿真士兵贴图与右下包内纹理均直接解码自 <code>data_hq_rc2.unity3d</code>。样张为离线 PBR 材质球与包内模型/贴图渲染，<b>不是手机实机截图</b>。</p>
  <img class="prev" src="preview_rc2.png" alt="rc2 样张">
  <details><summary style="cursor:pointer;color:#9fd0ff;font-size:13px">点开对比：rc1 样张原图（平面贴图对比方向）</summary>
    <img class="prev" src="preview_rc1.png" alt="rc1 样张">
  </details>
</div>

<div class="card rec">
  <span class="tag gold">A · 清道夫版</span><span class="tag green">保留清道夫技能与面板</span><span class="tag blue">写实美化</span>
  <h2>清道夫 1.0.7.rc2 写实美化版</h2>
  <table>
    <tr><th style="width:28%">项目</th><th>值</th></tr>
    <tr><td>包名</td><td><code>com.gnsj.scavskinrc2</code>（与正版、旧清道夫、rc1 共存互不覆盖）</td></tr>
    <tr><td>桌面名称 / 版本</td><td><code>功能世界·写实RC2</code> · versionName <code>0.7.6</code> · versionCode <code>1072</code></td></tr>
    <tr><td>功能</td><td>清道夫 1.0.7 全部功能（智能推炸/全程爆破、自动与手动推加炸、5 条锁血判定、HP/ID 表勾选抹杀、假 ID、解封刷新、光影开关）+ 全游戏汉化 + rc2 写实美术</td></tr>
    <tr><td>文件大小</td><td>{scav_size/1048576:.2f} MiB（{scav_size/1e6:.1f} MB）</td></tr>
  </table>
  <a class="btn" href="{REPO_REL}/{scav_name}">GitHub 直链下载 · 清道夫版 rc2（{scav_size/1048576:.1f} MiB）</a>
  <a class="mirror" href="https://ghproxy.net/{REPO_REL}/{scav_name}">国内备用加速直链（ghproxy 镜像）</a>
  <div class="hash">SHA-256: {scav_sha}</div>
</div>

<div class="card plain">
  <span class="tag blue">B · 纯原版美化</span><span class="tag green">无菜单</span><span class="tag green">无清道夫技能</span><span class="tag blue">0 注入代码</span>
  <h2>原版 0.7.6 纯写实美化版 rc2</h2>
  <table>
    <tr><th style="width:28%">项目</th><th>值</th></tr>
    <tr><td>包名</td><td><code>com.polyfield.hqrc2</code>（独立于官方 <code>com.MA.Polyfield</code>）</td></tr>
    <tr><td>桌面名称 / 版本</td><td><code>Polyfield 写实RC2</code> · versionName <code>0.7.6</code> · versionCode <code>1072</code></td></tr>
    <tr><td>纯净保证</td><td>用官方 Google Play <code>Polyfield-0.7.6.apk</code>（Google Play 签名校验通过）全新解包制作，合并官方 arm64 原生库；<b>不含 GnsjBridge、不含 uk.lgl 菜单类、不含 libLITEAPKS.COM.so、Manifest 无 GnsjBridge 调用</b>。只替换 <code>data.unity3d</code> 美术资源与图标/credits，碰撞体/刚体/动画/联机协议数量与原版一致。</td></tr>
    <tr><td>文件大小</td><td>{orig_size/1048576:.2f} MiB（{orig_size/1e6:.1f} MB）</td></tr>
  </table>
  <a class="btn blue" href="{REPO_REL}/{orig_name}">GitHub 直链下载 · 纯原版美化版 rc2（{orig_size/1048576:.1f} MiB）</a>
  <a class="mirror" href="https://ghproxy.net/{REPO_REL}/{orig_name}">国内备用加速直链（ghproxy 镜像）</a>
  <div class="hash">SHA-256: {orig_sha}</div>
</div>

<div class="card">
  <span class="tag green">rc1 闪退根因与修复</span>
  <h2>为什么 rc1 一进场景就闪退，rc2 改了什么</h2>
  <ul>
    <li><b>根因 1（实锤）— 注入士兵骨骼层级双向不一致（孤儿节点）</b>：直接解析 rc1 bundle 复检发现，rc1 的 <code>level1</code> 里 12 个士兵部件有 <b>6 个</b>的 Transform <code>m_Father</code> 指向某骨骼、但该骨骼的 <code>m_Children</code> 里根本没有它（父↔子不互逆）；同时 <code>sharedassets1.assets</code> 里<b>丢失了全部 6 个 USA 部件</b>（只剩 GER 6 个），且 USA 部件错挂到 GER 同名骨骼上。Unity 构建 Transform 树时层级互逆被破坏会触发 native 崩溃 → 一进场景闪退。原因是旧脚本在全文件搜第一个同名骨骼 + 循环重复 read/append/save 把之前的 <code>m_Children</code> 覆盖掉。</li>
    <li><b>rc2 修复</b>：每个部件只在自己所属 variant（<code>PolySoldier_USA</code> 或 <code>PolySoldier_GER</code>）骨架子树内查骨骼，严格一对一挂到 6 个部位，先内存汇总再对每根骨骼<b>只写入一次</b>。重打包重开文件校验：<b>每文件 12 个（6 USA + 6 GER），0 孤儿、0 错 variant、0 悬空子引用</b>，mesh 索引全部不越界。</li>
    <li><b>顺手修掉的隐藏问题（Layer 层级）</b>：rc1 把新士兵 GameObject 放在 <code>m_Layer=13</code>（Weapon），但游戏主相机裁剪掩码 <code>0xdf37</code> 不含第 13 层——即使不闪退也看不见士兵！rc2 改放到 <code>m_Layer=14</code>（Body，原版士兵所在层），相机正常渲染。</li>
    <li><b>根因 2（显存/内存预算超标）</b>：rc1 把大量贴图换成 4K 且无 mip 控制，纹理显存流数据达 <b>{vram_rc1_mb:.1f} MB</b>，手机极易 OOM 或驱动崩溃。rc2 改为移动端安全预算：天空 2K、主体/装甲/建筑/枪械贴图 1K、法线 512、士兵 diffuse 1K / 法线 512，开启 mip 并将 aniso 统一为 4（native 画质宏也改为 aniso=4、阴影距离 90m）。实测包内纹理流数据预算 <b>{vram_rc2_mb:.1f} MB</b>（比 rc1 降低 {red_pct:.1f}%），APK 从 rc1 的 473MB 回落到约 {scav_size/1048576:.0f}MB 级别。</li>
    <li><b>画面效果</b>：材质不再做黑白/ noir 滤镜（<code>_GlobalCamGrayscale=0</code>），保留原 UV 迷彩/布局并叠加 CC0 PBR 细节，调 143 个材质金属度/粗糙度/法线强度，换 Poly Haven 2K HDRI 天空，保留战术风深色琥珀图标与 HUD 配色。</li>
  </ul>
</div>

<div class="card">
  <h2>验证情况（如实说明，不谎称实机通过）</h2>
  <div class="notice blue">本次静态校验 <b>{passed}/{total} 项全部通过</b>，但<b>尚未在手机或图形安卓模拟器中实装进入场景实测</b>。</div>
  <ul>
    <li><b>已通过</b>：包内 Transform 父子互逆/variant 归属/Mesh 索引边界/mip 与纹理大小/全部非 0 尺寸 Texture2D 完整解码、.resS 偏移边界、碰撞体/刚体/MonoBehaviour/动画控制器数量与底包一致、两包 <code>apksigner</code> 签名校验通过、<code>data.unity3d</code> 为 STORED 且 SHA-256 与源 bundle 完全一致、原版美化包全 dex 0 GnsjBridge / 0 uk.lgl / 无 libLITEAPKS.COM.so、native <code>lib_scav_hq_rc2.so</code> 已用 NDK r27c + Dobby 静态编译链接成功且与 Java/smali 29 个 JNI 方法声明 100% 对应。</li>
    <li><b>未做到</b>：本 Linux 沙箱无 <code>/dev/kvm</code> 硬件虚拟化，无法运行 ARM64 图形安卓模拟器；<code>test_core.cpp</code> 逻辑测试程序依赖旧沙箱未保留的 mock libil2cpp 环境未能完整跑通（本次 <code>gongneng.cpp</code> 清道夫玩法代码未改动，仅新增 <code>HQ_RC2</code> 本地光影数值 aniso=4 / 阴影 90m）。rc1 闪退根因是通过直接解析 rc1 包结构得到的确定证据。</li>
    <li><b>请你真机首测步骤</b>：安装后启动 → 进主界面 → <b>开一局本地地图（rc1 就是这里闪退）</b> → 看士兵是否正常显示、无紫块/乱飞、帧率是否正常 → 清道夫版再试左上角面板。若崩溃请抓日志发我：<code>adb logcat -b crash -d</code> 或 <code>adb shell cat /data/tombstones/*</code>。</li>
  </ul>
</div>

<div class="card">
  <h2>安装注意（签名证书变更）</h2>
  <p>旧沙箱的 <code>gn.keystore</code> 私钥文件未保留下来，本次使用同别名（<code>gnsj</code>）、同密码新生成的自签证书（CN=GongNengShiJie）签名，因此证书指纹与旧版不同。</p>
  <p>好在本次两个 rc2 都使用<b>全新包名</b>（<code>com.gnsj.scavskinrc2</code>、<code>com.polyfield.hqrc2</code>），和你手机上已有的官方版、旧清道夫版、rc1 <b>互不冲突可直接安装</b>；只有将来覆盖安装本次同包名 rc2 时需证书一致（同一证书可互覆盖）。<b>请务必卸载旧 rc1（com.gnsj.scavskinrc1），它带有会导致闪退的坏层级 bundle。</b></p>
</div>

</div></body></html>
"""
open(OUT + '/index.html', 'w', encoding='utf-8').write(html)
print('Wrote', OUT + '/index.html')
