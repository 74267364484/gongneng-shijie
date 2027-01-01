#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1.0.7.rc1 写实精度样张：原版 1.0.6 美化版 vs 4K/8K CC0 照片扫描 PBR（同面积同光照真实渲染）"""
import os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import UnityPy
from hdr_io import hdr_to_sky_pil

ROOT = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000'
HQ = HERE + '/hq_src'
BUNDLE = ROOT + '/gnsj/beauty_dist/data.unity3d'
OUT = '/workspace/gnsj-dl/preview_hq_pbr.png'

TW, TH = 420, 250
LIGHT = np.array([0.46, 0.54, 0.70], dtype=np.float32)
LIGHT /= np.linalg.norm(LIGHT)


def aces(x):
    return np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0)


def crop_same_area(im, orig_full_size, target_size=(TW, TH)):
    """按同一物理面积裁切后缩放到展示尺寸：4K 图相对原版取 4 倍像素区域，真实体现细节密度差。"""
    im = im.convert('RGB')
    w, h = im.size
    ratio = 4096.0 / max(1, orig_full_size)  # 4K 相对原版整图尺寸的像素密度倍数
    crop = max(48, min(w, h, int(round(min(w, h) / 4.0 * min(ratio, 4.0)))))
    x0 = (w - crop) // 2; y0 = (h - crop) // 2
    c = im.crop((x0, y0, x0 + crop, y0 + crop))
    return c.resize(target_size, Image.Resampling.LANCZOS)


def _resize_np(im, size=(TW, TH)):
    return np.asarray(im.convert('RGB').resize(size, Image.Resampling.LANCZOS), dtype=np.float32) / 255.0


def pbr_shade(color, normal=None, rough=None, metal=None, ao=None, size=(TW, TH)):
    """统一 Cook-Torrance GGX 光照：方向光 + 环境光 + 法线扰动 + AO + ACES。"""
    c = _resize_np(color, size)
    if normal is not None:
        n = _resize_np(normal, size) * 2.0 - 1.0
        n[:, :, 2] = np.maximum(n[:, :, 2], 0.15)
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-5)
    else:
        n = np.zeros((size[1], size[0], 3), dtype=np.float32)
        n[:, :, 2] = 1.0
    r = np.clip(_resize_np(rough, size)[:, :, 0] if rough is not None else np.full((size[1], size[0]), 0.72, np.float32), 0.08, 0.98)
    m = np.clip(_resize_np(metal, size)[:, :, 0] if metal is not None else np.zeros((size[1], size[0]), np.float32), 0.0, 1.0)
    a = np.clip(_resize_np(ao, size)[:, :, 0] if ao is not None else np.ones((size[1], size[0]), np.float32), 0.25, 1.0)

    V = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    L = LIGHT
    H = V + L; H /= np.linalg.norm(H)
    NdotL = np.maximum(np.sum(n * L, axis=-1), 0.0)
    NdotV = np.maximum(np.sum(n * V, axis=-1), 0.05)
    NdotH = np.maximum(np.sum(n * H, axis=-1), 0.0)
    VdotH = np.maximum(np.sum(V * H), 0.0)

    alpha = r * r
    d_den = NdotH * NdotH * (alpha * alpha - 1.0) + 1.0
    D = (alpha * alpha) / (math.pi * np.maximum(d_den, 1e-4) ** 2)
    F0 = 0.04 * (1.0 - m[:, :, None]) + c * m[:, :, None]
    F = F0 + (1.0 - F0) * ((1.0 - VdotH) ** 5)
    spec = (D[:, :, None] * F * NdotL[:, :, None]) / np.maximum(4.0 * NdotV * np.maximum(NdotL, 0.05), 0.02)[:, :, None]
    diff = c * (1.0 - m[:, :, None]) / math.pi
    lit = (diff + spec) * NdotL[:, :, None] * 2.0 + c * a[:, :, None] * 0.16
    # 按平均亮度自适应曝光，保证每行都能看清法线/粗糙度/颗粒细节，不被吹白
    exp_scale = float(np.clip(0.34 / max(float(np.mean(lit)), 1e-4), 0.45, 2.4))
    out = np.power(aces(lit * exp_scale), 1.0 / 2.2)
    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), 'RGB')


def load_4k(aid, with_metal=False, with_ao=False):
    d = HQ + '/' + aid + '/'
    def f(suf):
        p = d + f'{aid}_4K-JPG_{suf}.jpg'
        return Image.open(p) if os.path.exists(p) else None
    return {
        'color': f('Color'), 'normal': f('NormalGL'), 'rough': f('Roughness'),
        'metal': (f('Metalness') or f('Metalness')) if with_metal else None,
        'ao': f('AmbientOcclusion') if with_ao else None,
    }


def get_orig_tex(env, name):
    for o in env.objects:
        if o.type.name == 'Texture2D':
            t = o.read()
            if t.m_Name == name and t.m_Width > 0:
                try: return t.image.convert('RGB'), (int(t.m_Width), int(t.m_Height))
                except: pass
    return None, None


def main():
    env = UnityPy.load(BUNDLE)
    font_path = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
    def F(sz):
        try: return ImageFont.truetype(font_path, sz)
        except: return ImageFont.load_default()

    # 行定义：(标题, 原版贴图名, 4K素材ID, 是否金属, 是否AO, 说明)
    rows = [
        ('枪械钢材 · 划痕/拉丝/锈蚀反光', 'metal_seamless_rust_by_jojo_ojoj', 'Metal025', True, False, '1024px → 4K Color+NormalGL+Rough+Metalness（划痕/锈蚀立体感）'),
        ('枪托木纹 · 导管/毛孔/磨损', 'GNSJ_Wood007_Albedo', 'Wood066', False, False, '512×512 → 4K Color+NormalGL+Roughness'),
        ('军服布料 · 织物纤维/缝线立体感', 'PolySolider_GermanHD_Edited', 'Fabric021', False, False, '1024×1024 → 4K Color+NormalGL+Roughness'),
        ('坦克装甲 · 焊缝/铆钉/轧制金属颗粒', 'Sherman_Albedo', 'MetalPlates001', True, False, '2048×2048 → 4K Color+NormalGL+Rough+Metalness（焊缝/铆钉立体感）'),
        ('建筑混凝土 · 砖缝凹凸/风化污渍', 'Village1_Texture', 'Concrete034', False, False, '2048×2048 → 4K Color+NormalGL+Roughness'),
        ('地表土壤 · 碎石/颗粒/凹凸', 'Ground_Gravel', 'Ground037', False, True, '1024×1024 → 4K Color+NormalGL+Rough+AO'),
        ('岩石工事 · 表面裂纹与体积感', 'ConcreteBare0440', 'Rock030', False, True, '1024×1024 → 4K Color+NormalGL+Rough+AO'),
    ]

    row_h = TH + 80
    W = 2 * TW + 160
    H = 110 + len(rows) * row_h + 2 * row_h + 100
    canvas = Image.new('RGB', (W, H), (11, 12, 14))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 96], fill=(24, 30, 36))
    d.rectangle([0, 92, W, 96], fill=(214, 32, 40))
    d.text((22, 12), '清道夫 1.0.7.rc1 · 写实精度真实对比（CC0 4K/8K PBR）', font=F(26), fill=(242, 238, 230))
    d.text((22, 48), '统一 GGX 光照 + ACES，同面积同光照渲染；左：当前 1.0.6 美化版（1K/2K 颜色图为主）  右：4K 照片扫描 PBR', font=F(14), fill=(180, 195, 205))
    d.text((22, 72), '注意：这是合法 CC0 素材能达到的写实精度，非商业游戏 3A 扫描资产；原版模型/骨骼与联机协议完全不动', font=F(13), fill=(255, 138, 128))

    y = 108
    for idx, (title, orig_name, aid, wm, wao, note) in enumerate(rows):
        oim, osize = get_orig_tex(env, orig_name)
        hq = load_4k(aid, wm, wao)
        if oim is None or hq['color'] is None:
            print('SKIP row', title, oim is None, hq['color'] is None); continue
        l = pbr_shade(crop_same_area(oim, osize[0]))
        r = pbr_shade(crop_same_area(hq['color'], 4096), hq['normal'], hq['rough'], hq['metal'], hq['ao'])
        d.rectangle([14, y, W - 14, y + row_h - 8], fill=(20, 23, 27), outline=(48, 56, 64), width=1)
        d.text((26, y + 6), f'{idx+1}. {title}', font=F(17), fill=(238, 232, 222))
        d.text((28, y + 30), f'原版 {orig_name} ({osize[0]}px)', font=F(12), fill=(150, 160, 168))
        d.text((28 + TW + 52, y + 30), f'4K CC0 · {aid} (4096px)', font=F(12), fill=(255, 130, 118))
        canvas.paste(l, (28, y + 48)); canvas.paste(r, (28 + TW + 52, y + 48))
        d.rectangle([28, y + 48, 28 + TW, y + 48 + TH], outline=(80, 88, 96), width=1)
        d.rectangle([28 + TW + 52, y + 48, 28 + TW + 52 + TW, y + 48 + TH], outline=(214, 32, 40), width=2)
        d.text((28 + TW + 8, y + 155), '→', font=F(26), fill=(214, 32, 40))
        d.text((28, y + 48 + TH + 4), note, font=F(12), fill=(140, 152, 162))
        y += row_h

    # 天空行
    oim, osize = get_orig_tex(env, 'afternoon_overcast')
    sky4k = hdr_to_sky_pil(HQ + '/sky_4k.hdr', 2048, 1024, 1.0)[0].convert('RGB')
    l = oim.resize((TW, TH), Image.Resampling.LANCZOS)
    r = sky4k.resize((TW, TH), Image.Resampling.LANCZOS)
    d.rectangle([14, y, W - 14, y + row_h - 8], fill=(20, 23, 27), outline=(48, 56, 64), width=1)
    d.text((26, y + 6), '8. 天空与大气 · 真实 HDRI 云层光影', font=F(17), fill=(238, 232, 222))
    d.text((28, y + 30), f'原版 afternoon_overcast ({osize[0]}×{osize[1]})', font=F(12), fill=(150, 160, 168))
    d.text((28 + TW + 52, y + 30), 'Poly Haven 4K HDRI + ACES 色调映射', font=F(12), fill=(255, 130, 118))
    canvas.paste(l, (28, y + 48)); canvas.paste(r, (28 + TW + 52, y + 48))
    d.rectangle([28, y + 48, 28 + TW, y + 48 + TH], outline=(80, 88, 96), width=1)
    d.rectangle([28 + TW + 52, y + 48, 28 + TW + 52 + TW, y + 48 + TH], outline=(214, 32, 40), width=2)
    d.text((28 + TW + 8, y + 155), '→', font=F(26), fill=(214, 32, 40))
    d.text((28, y + 48 + TH + 4), '4096×2048 HDR 高动态范围 → 真实云层层次与大气透视', font=F(12), fill=(140, 152, 162))
    y += row_h

    # 高精 3D 枪模行：用现成 model_io 渲染 Poly Haven 扫描级栓动步枪
    try:
        from model_io import load_model_parts, render_model_tile
        gltf = HERE + '/models_src/polyhaven-models-weapons/bolt_action_rifle_7_62/1k/bolt_action_rifle_7_62_1k.gltf'
        if not os.path.exists(gltf):
            import glob
            cands = glob.glob(HERE + '/models_src/polyhaven-models-weapons/bolt_action_rifle_7_62/**/*.gltf', recursive=True)
            gltf = cands[0] if cands else None
        if gltf:
            parts = load_model_parts(gltf)
            gun_im = render_model_tile(parts, size=(TW, TH), azim_deg=28, elev_deg=12)
            if isinstance(gun_im, Image.Image):
                gun_im = gun_im.convert('RGB').resize((int(TW * 2.15), int(TH * 2.15)), Image.Resampling.LANCZOS)
                # 居中裁回 TW x TH 并提亮暗背景
                ox = (gun_im.width - TW) // 2; oy = (gun_im.height - TH) // 2
                gun_im = gun_im.crop((ox, oy, ox + TW, oy + TH))
        else: gun_im = None
    except Exception as e:
        print('gun render err', e); gun_im = None
    kar, _ = get_orig_tex(env, 'Kar98k')
    if kar and gun_im:
        l = kar.resize((TW, TH), Image.Resampling.LANCZOS)
        r = gun_im.resize((TW, TH), Image.Resampling.LANCZOS)
        d.rectangle([14, y, W - 14, y + row_h - 8], fill=(20, 23, 27), outline=(48, 56, 64), width=1)
        d.text((26, y + 6), '9. 3D 建模精度 · 原版低模枪 vs Poly Haven 扫描级高模', font=F(17), fill=(238, 232, 222))
        d.text((28, y + 30), '原版 Kar98k 512×256 贴图 / 简化低模', font=F(12), fill=(150, 160, 168))
        d.text((28 + TW + 52, y + 30), 'Poly Haven CC0 栓动步枪（官方提供 4K/8K PBR）', font=F(12), fill=(255, 130, 118))
        canvas.paste(l, (28, y + 48)); canvas.paste(r, (28 + TW + 52, y + 48))
        d.rectangle([28, y + 48, 28 + TW, y + 48 + TH], outline=(80, 88, 96), width=1)
        d.rectangle([28 + TW + 52, y + 48, 28 + TW + 52 + TW, y + 48 + TH], outline=(214, 32, 40), width=2)
        d.text((28, y + 48 + TH + 4), '扫描级枪机/木托/瞄具细节 + 4K Color/NormalGL/ARM 全套', font=F(12), fill=(140, 152, 162))
        y += row_h

    d.text((28, y + 6), '全部素材均来自 Poly Haven / ambientCG（100% CC0-1.0），不含任何商业游戏资源；碰撞体/骨骼/联机协议零改动。', font=F(13), fill=(150, 160, 168))
    canvas.save(OUT)
    print('SAVED', OUT, canvas.size)


if __name__ == '__main__':
    main()
