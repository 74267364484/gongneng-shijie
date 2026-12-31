import numpy as np
from PIL import Image, ImageEnhance

def read_radiance_hdr(path):
    data = open(path, 'rb').read()
    # header ends at blank line then resolution line
    # find resolution line starting with -Y or +Y
    pos = 0
    lines = []
    while True:
        nl = data.find(b'\n', pos)
        if nl < 0: raise ValueError('Bad HDR header')
        line = data[pos:nl].decode('latin1')
        pos = nl + 1
        if line.startswith('-Y ') or line.startswith('+Y '):
            lines.append(line)
            break
        lines.append(line)
    res = lines[-1].split()
    # typical: -Y H +X W
    h = int(res[1]); w = int(res[3])
    out = np.zeros((h, w, 4), dtype=np.uint8)
    for y in range(h):
        if pos + 4 > len(data): raise ValueError('Unexpected EOF in HDR')
        b0, b1, b2, b3 = data[pos], data[pos+1], data[pos+2], data[pos+3]
        if b0 == 2 and b1 == 2 and ((b2 << 8) | b3) == w:
            pos += 4
            # RLE per channel
            row = np.zeros((w, 4), dtype=np.uint8)
            for c in range(4):
                x = 0
                while x < w:
                    cnt = data[pos]; pos += 1
                    if cnt > 128:
                        cnt -= 128
                        val = data[pos]; pos += 1
                        row[x:x+cnt, c] = val
                        x += cnt
                    else:
                        row[x:x+cnt, c] = np.frombuffer(data[pos:pos+cnt], dtype=np.uint8)
                        pos += cnt
                        x += cnt
            out[y] = row
        else:
            # flat uncompressed fallback
            row = np.frombuffer(data[pos:pos+w*4], dtype=np.uint8).reshape(w, 4)
            out[y] = row
            pos += w*4
    arr = out[:, :, :3].astype(np.float32)
    exp = out[:, :, 3].astype(np.float32)
    # RGBE: float = mantissa * 2^(E-128-8) = mantissa * 2^(E-136)
    scale = np.power(2.0, exp - 136.0)
    rgb = arr * scale[:, :, None]
    if res[0] == '+Y':
        rgb = rgb[::-1]
    if res[2] == '-X':
        rgb = rgb[:, ::-1]
    return rgb

def aces_tonemap(x):
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0)

def hdr_to_sky_pil(path, out_w=2048, out_h=1024, exposure_mult=1.0):
    rgb = read_radiance_hdr(path)  # H x W float, row0=zenith
    h0, w0, _ = rgb.shape
    # resize HDR before tonemap via PIL float per channel for smoothness (or downsample first if exact 2x)
    # simpler: resize each channel float32 with PIL F mode
    chans = [np.array(Image.fromarray(rgb[:, :, c], mode='F').resize((out_w, out_h), Image.Resampling.BICUBIC), dtype=np.float32) for c in range(3)]
    rgb = np.stack(chans, axis=-1)
    rgb = np.maximum(rgb, 0.0)
    lum = (0.2126*rgb[:,:,0] + 0.7152*rgb[:,:,1] + 0.0722*rgb[:,:,2])
    p90 = float(np.percentile(lum, 90))
    # target ACES 90th percentile around 0.78 -> auto exposure normalization so skies never blown black or white
    # approximate scale: ACES(x*s) ~ 0.78 when x ~ 2.0*s => s ~ 0.8 / p90? use midpoint p50
    p50 = max(float(np.percentile(lum, 50)), 1e-5)
    auto_s = 0.42 / p50 * exposure_mult
    mapped = aces_tonemap(rgb * auto_s)
    # gamma sRGB encode
    srgb = np.where(mapped <= 0.0031308, mapped * 12.92, 1.055 * np.power(np.maximum(mapped, 0), 1/2.4) - 0.055)
    srgb = np.clip(srgb, 0.0, 1.0)
    # slight vibrance boost to keep blue skies saturated after ACES
    pil = Image.fromarray((srgb * 255.0 + 0.5).astype(np.uint8), 'RGB')
    pil = ImageEnhance.Color(pil).enhance(1.18)
    return pil, auto_s
