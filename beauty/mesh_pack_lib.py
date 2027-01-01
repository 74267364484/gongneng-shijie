#!/usr/bin/env python3
"""Reusable Unity 2022 SkinnedMesh typetree packer (multi-stream vertex layout matching template channels)."""
import math
import numpy as np


def aabb_dict(mn, mx):
    mn = np.asarray(mn, float); mx = np.asarray(mx, float)
    ctr = (mn + mx) * 0.5
    ext = (mx - mn) * 0.5
    return {
        'm_Center': {'x': float(ctr[0]), 'y': float(ctr[1]), 'z': float(ctr[2])},
        'm_Extent': {'x': max(float(ext[0]), 1e-4), 'y': max(float(ext[1]), 1e-4), 'z': max(float(ext[2]), 1e-4)},
    }


def matrix_to_typetree_dict(M):
    d = {}
    for r in range(4):
        for c in range(4):
            d[f'e{r}{c}'] = float(M[r, c])
    return d


def comp_size_for_format(fmt):
    return {0: 4, 1: 2, 2: 1, 3: 1, 4: 1, 5: 2, 6: 4, 7: 2, 8: 1, 9: 4, 10: 4, 11: 2}.get(int(fmt), 4)


def pack_vertex_data(template_channels, parts, uv1_fill=None):
    """parts: list of dict with V, N, T, UV, BI, BW. Returns (m_VertexData dict, submeshes_list, index_buffer_bytes)."""
    chans = [dict(c) for c in template_channels]
    VA = np.vstack([p['V'] for p in parts]).astype('<f4')
    NA = np.vstack([p['N'] for p in parts]).astype('<f4')
    TA = np.vstack([p['T'] for p in parts]).astype('<f4')
    UVA = np.vstack([p['UV'] for p in parts]).astype('<f4')
    UV1 = np.vstack([np.zeros_like(p['UV']) for p in parts]).astype('<f4') if uv1_fill is None else uv1_fill
    BWA = np.vstack([p['BW'] for p in parts]).astype('<f4')
    BIA = np.vstack([p['BI'] for p in parts]).astype('<u4')
    nv = len(VA)
    chan_arrays = {0: VA, 1: NA, 2: TA, 4: UVA, 5: UV1, 12: BWA, 13: BIA}

    max_s = max(int(c['stream']) for c in chans if c['dimension'] > 0)
    strides = {}
    for c in chans:
        s = int(c['stream'])
        if c['dimension'] > 0:
            strides[s] = strides.get(s, 0) + int(c['dimension']) * comp_size_for_format(c['format'])
    offsets = []
    off = 0
    for s in range(max_s + 1):
        offsets.append(off)
        off += nv * strides.get(s, 0)
        off = (off + 15) & ~15
    buf = bytearray(off)
    for ci, c in enumerate(chans):
        dim = int(c['dimension']) & 0xF
        if dim == 0:
            continue
        arr = chan_arrays[ci]
        assert arr.shape[1] == dim, f'channel {ci} dim mismatch {arr.shape} vs {dim}'
        bo = offsets[int(c['stream'])] + int(c['offset'])
        st_stride = strides[int(c['stream'])]
        dtype = np.dtype({0: '<f4', 10: '<u4', 11: '<u2'}.get(int(c['format']), '<f4'))
        flat = arr.astype(dtype).reshape(nv, dim)
        for vi in range(nv):
            p = bo + vi * st_stride
            b = flat[vi].tobytes()
            buf[p:p + len(b)] = b

    vd = {'m_VertexCount': int(nv), 'm_Channels': chans, 'm_DataSize': bytes(buf)}

    idx_all = []
    voff = 0
    submeshes = []
    for p in parts:
        Fg = p['F'] + voff
        clean = []
        for a, b, c in Fg:
            if a != b and b != c and a != c:
                clean.extend((int(a), int(b), int(c)))
        fb = len(idx_all) * 2
        idx_all.extend(clean)
        mn, mx = np.asarray(p['V']).min(0), np.asarray(p['V']).max(0)
        sd = {
            'firstByte': int(fb), 'indexCount': int(len(clean)), 'topology': 0, 'baseVertex': 0,
            'firstVertex': int(voff), 'vertexCount': int(len(p['V'])), 'localAABB': aabb_dict(mn, mx),
        }
        submeshes.append(sd)
        voff += len(p['V'])

    ib = np.asarray(idx_all, dtype='<u2').tobytes()
    if len(ib) % 4:
        ib += b'\x00' * (4 - len(ib) % 4)
    return vd, submeshes, ib
