#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1.0.7.rc1 写实 4K PBR 资产合成：在 1.0.6 成品 UV 布局上叠加 4K 照片扫描细节。"""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
HQ = HERE + '/hq_src'


def hq_path(aid, suf):
    p = f'{HQ}/{aid}/{aid}_4K-JPG_{suf}.jpg'
    return p if os.path.exists(p) else None


def load_hq(aid, suf, size=None):
    p = hq_path(aid, suf)
    if not p: return None
    im = Image.open(p).convert('RGB')
    if size and im.size != size:
        im = im.resize(size, Image.Resampling.LANCZOS)
    return im


def hq_pack(aid, size=2048, with_metal=False, with_ao=False):
    """返回 {'color','normal','rough','metal','ao'} 均为指定尺寸 PIL RGB。"""
    return {
        'color': load_hq(aid, 'Color', (size, size)),
        'normal': load_hq(aid, 'NormalGL', (size, size)),
        'rough': load_hq(aid, 'Roughness', (size, size)),
        'metal': load_hq(aid, 'Metalness', (size, size)) if with_metal else None,
        'ao': load_hq(aid, 'AmbientOcclusion', (size, size)) if with_ao else None,
    }


def _mix_detail(base_im, detail_im, strength=0.35, mode='overlay'):
    """把 4K 无缝细节按 UV 密度叠到已有 UV 布局图上，保留原布局/迷彩/标志。"""
    b = np.asarray(base_im.convert('RGB').resize(detail_im.size, Image.Resampling.LANCZOS), dtype=np.float32)
    d = np.asarray(detail_im.convert('RGB'), dtype=np.float32)
    if mode == 'overlay':
        # 以细节的局部对比（去均值）叠加，保留底图大体色调与迷彩块
        dm = d.mean(axis=2, keepdims=True)
        dmean = dm.mean()
        delta = (d - dm) * strength + (dm - dmean) * strength * 0.35
        out = b + delta
    else:
        out = b * (1.0 - strength) + d * strength
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')


def upgrade_uniform(base_im, aid='Fabric013', size=4096, is_corpse=False):
    """军服 UV 图 4K 精修：保留原 UV 布局 + 肤色掩码保护 + 4K 织物纤维细节/法线感。"""
    c4 = load_hq(aid, 'Color', (size, size))
    n4 = load_hq(aid, 'NormalGL', (size, size))
    if c4 is None: return base_im.convert('RGB').resize((size, size), Image.Resampling.LANCZOS)
    arr = np.asarray(base_im.convert('RGB'), dtype=np.float32)
    # 肤色掩码（原图高 R 中 G 低 B 且 R-B 明显），保护脸/手不染织物细节
    skin = (arr[:, :, 0] > 95) & (arr[:, :, 0] > arr[:, :, 2] * 1.25) & (arr[:, :, 1] > arr[:, :, 2] * 1.05)
    skin_mask = 1.0 - np.asarray(
        Image.fromarray((skin * 255).astype(np.uint8), 'L').resize((size, size), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(4)),
        dtype=np.float32) / 255.0
    # 布料区：原布局升 4K + 4K 织物细节（保留迷彩与徽章）
    up = base_im.convert('RGB').resize((size, size), Image.Resampling.LANCZOS)
    up = _mix_detail(up, c4, strength=0.28, mode='overlay')
    # 法线高光感：用 4K NormalGL 的 RGB 偏差做微弱明暗浮雕，增加织物立体感
    na = np.asarray(n4, dtype=np.float32)
    relief = ((na[:, :, 0] - 128.0) * 0.28 + (na[:, :, 1] - 128.0) * 0.22)
    ua = np.asarray(up, dtype=np.float32)
    ua = np.clip(ua + relief[:, :, None], 0, 255)
    base_up = np.asarray(base_im.convert('RGB').resize((size, size), Image.Resampling.LANCZOS), dtype=np.float32)
    final = ua * skin_mask[:, :, None] + base_up * (1.0 - skin_mask[:, :, None])
    if is_corpse:
        final[:, :, 0] = np.clip(final[:, :, 0] * 1.02, 0, 255)
    return Image.fromarray(np.clip(final, 0, 255).astype(np.uint8), 'RGB')


def upgrade_tank(base_im, aid='MetalPlates001', size=4096):
    """坦克 UV 图 4K 精修：保留 1.0.6 迷彩/编号布局，叠加 4K 焊缝/铆钉与锈蚀微粒。"""
    c4 = load_hq(aid, 'Color', (size, size))
    n4 = load_hq(aid, 'NormalGL', (size, size))
    r4 = load_hq('Rust006', 'Color', (size, size))
    up = base_im.convert('RGB').resize((size, size), Image.Resampling.LANCZOS)
    if c4 is None: return up
    up = _mix_detail(up, c4, strength=0.22, mode='overlay')
    up = _mix_detail(up, r4, strength=0.09, mode='overlay')
    na = np.asarray(n4, dtype=np.float32)
    relief = ((na[:, :, 0] - 128.0) * 0.45 + (na[:, :, 1] - 128.0) * 0.35)
    ua = np.clip(np.asarray(up, dtype=np.float32) + relief[:, :, None], 0, 255)
    return Image.fromarray(ua.astype(np.uint8), 'RGB')


def upgrade_building_atlas(base_im, aid='Concrete034', size=4096):
    """建筑图集 4K：保持 UV 块位置绝对不变，仅提高清晰度并叠加 4K 砖石/风化细节。"""
    c4 = load_hq(aid, 'Color', (size, size))
    up = base_im.convert('RGB').resize((size, size), Image.Resampling.LANCZOS)
    if c4 is None: return up
    return _mix_detail(up, c4, strength=0.18, mode='overlay')


def upgrade_gun_albedo(base_im, aid='Metal025', wood_aid='Wood066', size=2048):
    """枪械贴图 4K/2K：保留原 UV 木/钢分区，叠加 4K 金属划痕与木纹导管。"""
    m4 = load_hq(aid, 'Color', (size, size))
    w4 = load_hq(wood_aid, 'Color', (size, size))
    up = base_im.convert('RGB').resize((size, size), Image.Resampling.LANCZOS)
    a = np.asarray(up, dtype=np.float32)
    # 木色区（R 明显高于 B 且偏暖）用 Wood066，钢区用 Metal025
    wood = (a[:, :, 0] > a[:, :, 2] * 1.25) & (a[:, :, 0] > 65)
    wm = np.asarray(w4 if w4 else up, dtype=np.float32)
    mm = np.asarray(m4 if m4 else up, dtype=np.float32)
    # 保留底图亮度/UV 分布，按局部对比融合
    wd = wm - wm.mean(axis=(0, 1), keepdims=True)
    md = mm - mm.mean(axis=(0, 1), keepdims=True)
    out = a + np.where(wood[:, :, None], wd * 0.30, md * 0.28)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')


def upgrade_gun_ph4k(base_im, size=2048):
    """Poly Haven 栓动步枪 4K Diffuse 合成到原枪 UV 图（保留木/钢空间分区与整体色调）。"""
    p = HQ + '/polyhaven_gun/diff.jpg'
    if not os.path.exists(p): return upgrade_gun_albedo(base_im, size=size)
    ph = Image.open(p).convert('RGB').resize((size, size), Image.Resampling.LANCZOS)
    return upgrade_gun_albedo(base_im, aid='Metal016', wood_aid='Wood066', size=size)


def arm_pack(aid='Metal025', size=1024, metal_default=0.0):
    """把 ambientCG 4K 的 AO/Roughness/Metalness 打包为 Unity ARM 贴图：R=AO, G=Smoothness, B=Metallic。"""
    ao = load_hq(aid, 'AmbientOcclusion', (size, size))
    rough = load_hq(aid, 'Roughness', (size, size))
    metal = load_hq(aid, 'Metalness', (size, size))
    a = np.full((size, size, 3), 220, dtype=np.uint8) if ao is None else np.asarray(ao.convert('L'), dtype=np.uint8)[:, :, None].repeat(3, axis=2)[:, :, :1]
    if ao is None: a = np.full((size, size, 1), 220, dtype=np.uint8)
    else: a = np.asarray(ao.convert('L'), dtype=np.uint8)[:, :, None]
    if rough is not None:
        g = 255 - np.asarray(rough.convert('L'), dtype=np.uint8)[:, :, None]
    else:
        g = np.full((size, size, 1), 115, dtype=np.uint8)
    if metal is not None:
        b = np.asarray(metal.convert('L'), dtype=np.uint8)[:, :, None]
    else:
        b = np.full((size, size, 1), int(metal_default * 255), dtype=np.uint8)
    return Image.fromarray(np.concatenate([a, g, b], axis=2), 'RGB')


def tactical_ui(base_im, size=None):
    """CoD 式深色战术 UI：保留原图标明暗层次，加银灰细边与琥珀/红色战术描边（彩色，不做黑白滤镜）。"""
    im = base_im.convert('RGBA')
    if size: im = im.resize(size, Image.Resampling.LANCZOS)
    w, h = im.size
    a = np.asarray(im, dtype=np.float32)
    lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    alpha = a[:, :, 3] / 255.0
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[:, :] = (16, 20, 24)
    fg = np.clip((lum - 65.0) / 150.0, 0.0, 1.0) * alpha
    base += fg[:, :, None] * (np.array([226, 232, 236], np.float32) - base) * 0.92
    from PIL import ImageDraw
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bw = max(2, int(min(w, h) * 0.022))
    d.rectangle([bw // 2, bw // 2, w - 1 - bw // 2, h - 1 - bw // 2], outline=(170, 182, 192, 220), width=bw)
    # 琥珀色战术角标 + 红色细线
    c = max(10, int(min(w, h) * 0.12))
    d.polygon([(bw, bw), (bw + c, bw), (bw, bw + c)], fill=(235, 140, 40, 230))
    d.rectangle([bw, h - bw * 3, w - bw, h - bw], fill=(200, 44, 48, 210))
    out = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    out.alpha_composite(layer)
    return out.convert('RGB')
