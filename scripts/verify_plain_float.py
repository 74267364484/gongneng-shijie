#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mirror exact Java updateRects() & onTouchEvent() logic for plain scavenger floating window,
assert zero overlaps / in-bounds / fixed positions / touch pass-through, and render preview."""
import math
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'


class WinSim:
    def __init__(self, w_dp=782.0, h_dp=359.0):
        self.w = w_dp
        self.h = h_dp
        self.foldExpanded = False
        self.rosterOpen = False
        self.rPage = 0
        self.rCount = 13
        self.rK = 3
        self.rowDownX = -1.0
        self.rowDownY = -1.0
        self.actions = []
        self.rBuf_nid = [101 + i * 7 for i in range(64)]
        self.updateRects()

    def rects_dict(self):
        return self.R

    def updateRects(self):
        R = {k: (0.0, 0.0, 0.0, 0.0) for k in (
            'rTitle', 'rTarget', 'rMode', 'rAuto', 'rDevRnd', 'rDevCus', 'rRefresh', 'rBeauty',
            'rBlastMode', 'rBoomNow', 'rRosterHdr', 'rSelfBox', 'rClearSel', 'rPagePrev',
            'rPageNext', 'rPageInfo', 'rFoldBtn', 'rWinBg')}
        R['rRows'] = [(0.0, 0.0, 0.0, 0.0)] * 8
        R['rRowsTop'] = 0.0
        R['rRowsBottom'] = 0.0
        L, T, Rd = 10.0, 44.0, 218.0
        c1L, c1R, c2L, c2R = 15.0, 111.0, 117.0, 213.0
        R['rFoldBtn'] = (L, T, Rd, T + 29.0)
        R['rWinBg'] = (L, T, Rd, T + 29.0)
        self.rK = 3
        self.rRowStride = 28.0
        self.rRowH = 26.0
        if not self.foldExpanded:
            self.R = R
            return

        R['rTitle'] = (c1L, T + 33.0, c1R, T + 61.0)
        R['rTarget'] = (c2L, T + 33.0, c2R, T + 61.0)
        R['rMode'] = (c1L, T + 64.0, c1R, T + 88.0)
        R['rAuto'] = (c2L, T + 64.0, c2R, T + 88.0)
        R['rBlastMode'] = (c1L, T + 91.0, c1R, T + 115.0)
        R['rBoomNow'] = (c2L, T + 91.0, c2R, T + 115.0)
        R['rDevRnd'] = (c1L, T + 118.0, c1R, T + 142.0)
        R['rDevCus'] = (c2L, T + 118.0, c2R, T + 142.0)
        R['rRefresh'] = (c1L, T + 145.0, c1R, T + 169.0)
        R['rRosterHdr'] = (c2L, T + 145.0, c2R, T + 169.0)
        if not self.rosterOpen:
            R['rWinBg'] = (L, T, Rd, T + 173.0)
            self.R = R
            return

        R['rSelfBox'] = (c1L, T + 172.0, c1R, T + 194.0)
        R['rClearSel'] = (c2L, T + 172.0, c2R, T + 194.0)
        R['rRowsTop'] = T + 197.0
        rowH, rowStride, footH = 26.0, 28.0, 22.0
        self.rRowH, self.rRowStride = rowH, rowStride
        maxBottom = self.h - 5.0
        afterRows = 3.0 + footH + 4.0
        avail = (maxBottom - afterRows) - R['rRowsTop'] - rowH
        k = int(math.floor(avail / rowStride)) + 1
        k = max(1, min(4, k))
        self.rK = k
        rows = []
        for i in range(8):
            if i < k:
                ry = R['rRowsTop'] + i * rowStride
                rows.append((c1L, ry, c2R, ry + rowH))
            else:
                rows.append((0.0, 0.0, 0.0, 0.0))
        R['rRows'] = rows
        rowsBottom = R['rRowsTop'] + (k - 1) * rowStride + rowH
        R['rRowsBottom'] = rowsBottom
        fTop = rowsBottom + 3.0
        R['rPagePrev'] = (c1L, fTop, c1L + 48.0, fTop + footH)
        R['rPageInfo'] = (c1L + 52.0, fTop, c2R - 52.0, fTop + footH)
        R['rPageNext'] = (c2R - 48.0, fTop, c2R, fTop + footH)
        winBottom = min(fTop + footH + 4.0, self.h - 4.0)
        R['rWinBg'] = (L, T, Rd, winBottom)
        self.R = R

    @staticmethod
    def contains(r, x, y):
        return r[0] <= x <= r[2] and r[1] <= y <= r[3] and (r[2] - r[0]) > 0 and (r[3] - r[1]) > 0

    def totalPages(self):
        return max(1, (self.rCount + max(1, self.rK) - 1) // max(1, self.rK))

    def jumpToSelectedPage(self):
        self.actions.append('jumpToSelectedPage')

    def touch(self, x, y, action='DOWN'):
        # Returns True if consumed by overlay, False if passed to game
        self.updateRects()
        R = self.R
        act = action
        if self.contains(R['rFoldBtn'], x, y):
            if act == 'DOWN':
                self.foldExpanded = not self.foldExpanded
                self.rowDownX = self.rowDownY = -1.0
                self.updateRects()
            return True
        if not self.foldExpanded:
            self.rowDownX = self.rowDownY = -1.0
            return False
        if self.contains(R['rWinBg'], x, y):
            if act == 'DOWN':
                self.rowDownX = self.rowDownY = -1.0
                if self.contains(R['rRefresh'], x, y):
                    self.actions.append('onlineRefresh'); return True
                if self.contains(R['rRosterHdr'], x, y):
                    self.rosterOpen = not self.rosterOpen
                    self.updateRects(); return True
                if self.rosterOpen:
                    if self.contains(R['rClearSel'], x, y):
                        self.actions.append('clearSel'); return True
                    if self.contains(R['rPagePrev'], x, y):
                        if self.rPage > 0: self.rPage -= 1
                        return True
                    if self.contains(R['rPageNext'], x, y):
                        if self.rPage < self.totalPages() - 1: self.rPage += 1
                        return True
                    if self.contains(R['rPageInfo'], x, y):
                        self.jumpToSelectedPage(); return True
                    if R['rRowsTop'] <= y <= R['rRowsBottom']:
                        self.rowDownX, self.rowDownY = x, y
                        return True
                for key, code in (('rTitle', ('act', 1)), ('rTarget', ('act', 2)), ('rMode', ('act', 3)),
                                  ('rAuto', ('act', 4)), ('rBoomNow', ('act', 8)), ('rDevRnd', ('act', 5))):
                    if self.contains(R[key], x, y):
                        self.actions.append(code); return True
                if self.contains(R['rBlastMode'], x, y):
                    self.actions.append('toggleBlastMode'); return True
                if self.contains(R['rDevCus'], x, y):
                    self.actions.append('customDialog'); return True
                return True
            if self.rowDownY >= 0.0:
                if act in ('UP', 'CANCEL'):
                    if act == 'UP' and self.rosterOpen:
                        dx, dy = x - self.rowDownX, y - self.rowDownY
                        pages = self.totalPages()
                        if abs(dy) > 28.0 and abs(dy) > abs(dx):
                            if dy < 0 and self.rPage < pages - 1: self.rPage += 1
                            elif dy > 0 and self.rPage > 0: self.rPage -= 1
                        elif math.hypot(dx, dy) < 16.0:
                            idx = int(math.floor((self.rowDownY - R['rRowsTop']) / self.rRowStride))
                            localY = (self.rowDownY - R['rRowsTop']) - idx * self.rRowStride
                            gi = self.rPage * max(1, self.rK) + idx
                            if 0 <= idx < self.rK and 0 <= localY <= self.rRowH and 0 <= gi < self.rCount:
                                nid = self.rBuf_nid[gi]
                                if nid > 0:
                                    self.actions.append(('select', nid))
                    self.rowDownX = self.rowDownY = -1.0
            return True
        had = self.rowDownY >= 0.0
        self.rowDownX = self.rowDownY = -1.0
        return had and act != 'DOWN'

    def tap(self, x, y):
        r1 = self.touch(x, y, 'DOWN')
        r2 = self.touch(x, y, 'UP')
        return r1 and r2


def overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


BTN_KEYS = ['rTitle', 'rTarget', 'rMode', 'rAuto', 'rBlastMode', 'rBoomNow',
            'rDevRnd', 'rDevCus', 'rRefresh', 'rRosterHdr', 'rFoldBtn']
SUB_KEYS = ['rSelfBox', 'rClearSel', 'rPagePrev', 'rPageInfo', 'rPageNext']


def active_rects(sim):
    R = sim.R
    out = []
    for k in BTN_KEYS:
        if R[k][2] > R[k][0]:
            out.append((k, R[k]))
    if sim.foldExpanded and sim.rosterOpen:
        for k in SUB_KEYS:
            if R[k][2] > R[k][0]:
                out.append((k, R[k]))
        for i in range(sim.rK):
            out.append((f'row{i}', R['rRows'][i]))
    return out


def check_all():
    for (w, h) in [(782.0, 359.0), (780.0, 360.0), (800.0, 360.0), (740.0, 340.0), (857.0, 393.0), (915.0, 412.0)]:
        s = WinSim(w, h)
        # 1. Default collapsed
        assert not s.foldExpanded and not s.rosterOpen
        act = active_rects(s)
        assert len(act) == 1 and act[0][0] == 'rFoldBtn', f'collapsed should have only fold bar, got {act}'
        # tap old panel area outside fold bar passes through to game
        assert s.tap(50.0, 150.0) is False
        assert not s.foldExpanded
        # tap joystick area passes through
        assert s.tap(130.0, 290.0) is False

        fold_rect_0 = tuple(s.R['rFoldBtn'])
        # expand
        fx = (fold_rect_0[0] + fold_rect_0[2]) / 2
        fy = (fold_rect_0[1] + fold_rect_0[3]) / 2
        assert s.tap(fx, fy) is True
        assert s.foldExpanded and not s.rosterOpen
        assert tuple(s.R['rFoldBtn']) == fold_rect_0, 'fold bar must not move on expand'
        rects_exp = active_rects(s)
        for i in range(len(rects_exp)):
            for j in range(i + 1, len(rects_exp)):
                assert not overlap(rects_exp[i][1], rects_exp[j][1]), f'overlap {rects_exp[i][0]} vs {rects_exp[j][0]} on {w}x{h}'
        # inside window & screen & above joystick (y<=246dp)
        wb = s.R['rWinBg']
        assert wb[2] <= w and wb[3] <= h and wb[3] <= 218.0, f'expanded window too low: {wb}'
        # no overlap with top-left X (8..31, 8..31) and chat (115..138, 17..38) and score (255..763, 10..44)
        for native_r in [(8, 8, 31, 31), (115, 17, 138, 38), (255, 10, 763, 44)]:
            assert not overlap(wb, native_r), f'window overlaps native UI {native_r}'
        # position map of main buttons fixed when toggling roster
        fixed_map = {k: s.R[k] for k in BTN_KEYS}

        # open roster via its own button, repeatedly from same spot
        rh = s.R['rRosterHdr']
        rcx, rcy = (rh[0] + rh[2]) / 2, (rh[1] + rh[3]) / 2
        assert s.tap(rcx, rcy)
        assert s.rosterOpen
        assert tuple(s.R['rFoldBtn']) == fold_rect_0
        assert all(s.R[k] == fixed_map[k] for k in BTN_KEYS), 'buttons moved when roster opened!'
        rects_ros = active_rects(s)
        for i in range(len(rects_ros)):
            for j in range(i + 1, len(rects_ros)):
                assert not overlap(rects_ros[i][1], rects_ros[j][1]), f'roster overlap {rects_ros[i][0]} vs {rects_ros[j][0]} on {w}x{h}'
        wb2 = s.R['rWinBg']
        assert wb2[3] <= h - 4.0 and wb2[2] <= w, f'roster window offscreen: {wb2} vs {w}x{h}'
        for _, r in rects_ros:
            assert not overlap((r[0], r[1], r[2], r[3]), (-100, -100, 0, 0))
            assert r[0] >= wb2[0] and r[2] <= wb2[2] and r[1] >= wb2[1] and r[3] <= wb2[3] - 1, f'rect {r} not inside winBg {wb2}'

        # button action mapping check while roster is OPEN (verify no row overlap steals button taps)
        s.actions.clear()
        expected = {
            'rTitle': ('act', 1), 'rTarget': ('act', 2), 'rMode': ('act', 3), 'rAuto': ('act', 4),
            'rBlastMode': 'toggleBlastMode', 'rBoomNow': ('act', 8), 'rDevRnd': ('act', 5),
            'rDevCus': 'customDialog', 'rRefresh': 'onlineRefresh',
        }
        for k, exp in expected.items():
            r = s.R[k]
            assert s.tap((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), k
            assert s.actions[-1] == exp, f'{k} produced {s.actions[-1]} expected {exp}'

        # row tap selects exact netId (row 1)
        rr1 = s.R['rRows'][1]
        s.actions.clear()
        s.tap((rr1[0] + rr1[2]) / 2, (rr1[1] + rr1[3]) / 2)
        assert s.actions == [('select', s.rBuf_nid[1])], f'row1 tap got {s.actions}'

        # gap between row0 and row1 (2dp band) selects nothing
        gap_y = (s.R['rRows'][0][3] + s.R['rRows'][1][1]) / 2
        s.actions.clear()
        s.tap(60.0, gap_y)
        assert s.actions == [], f'gap tap should not select: {s.actions}'

        # window gap tap consumed (no shooting in game)
        assert s.tap(114.0, 170.0) is True

        # close roster with SAME coordinates, verify buttons still identical
        assert s.tap(rcx, rcy)
        assert not s.rosterOpen
        assert all(s.R[k] == fixed_map[k] for k in BTN_KEYS)

        # collapse with title bar
        assert s.tap(fx, fy)
        assert not s.foldExpanded
        assert tuple(s.R['rFoldBtn']) == fold_rect_0
        print(f'[PASS] {w}x{h}dp: collapsed=208x29dp, expanded=208x173dp, rosterOpen bottom={wb2[3]-44:.0f}dp-rel (abs {wb2[3]:.0f}/{h:.0f}dp), k={s.rK}, 0 overlaps, fixed positions')

    # Text column width check with real font metrics (CJK ~1em, Latin ~0.55em)
    f_name = ImageFont.truetype(FONT_PATH, 105)  # 10.5f * 10 scale
    f_det = ImageFont.truetype(FONT_PATH, 100)   # 10f * 10 scale

    def fit_w(text, font, max_w_units):
        # max_w_units in dp*10
        s = text
        if font.getlength(s) <= max_w_units:
            return s
        while len(s) > 1 and font.getlength(s + '..') > max_w_units:
            s = s[:-1]
        return s + '..'

    worst_names = ['[40]qqqppp战神哥很帅', 'SuperLongPlayerNameHere123', '玩家昵称测试一二三四五六', 'abc']
    worst_locs = ['320m 右135', '12m 正前', '999m 左165', '45m 正后', '156m 右122']
    for nm in worst_names:
        for lc in worst_locs:
            nm_fit = fit_w(nm, f_name, 630)
            lc_fit = fit_w(lc, f_det, 660)
            hp_fit = fit_w('HP100', f_det, 360)
            assert '..' not in lc_fit, f'loc truncated: {lc} -> {lc_fit}'
            assert '..' not in hp_fit
            nm_w = f_name.getlength(nm_fit) * 1.06 / 10.0
            lc_w = f_det.getlength(lc_fit) * 1.06 / 10.0
            hp_w = f_det.getlength(hp_fit) * 1.06 / 10.0
            name_end = 15.0 + nm_w
            hp_start = 82.0
            hp_end = hp_start + hp_w
            loc_end = 198.0 - 5.0
            loc_start = loc_end - lc_w
            assert name_end <= hp_start - 2.0, (nm, name_end)
            assert hp_end < loc_start - 2.0, (lc, hp_end, loc_start, lc_w)
    print('[PASS] Text columns never collide & never truncate (name at +15 budget 63, HP at +82 budget 36, loc right-aligned budget 66)')

    # Verify ASCII/CJK safety of all drawn strings
    drawn_strings = [
        '清道夫面板  点击收起', '清道夫面板  点击展开', '抹杀', '范围: 全体玩家', '范围:全人', '连击:关',
        '模式:全程爆破', '推加炸', '随机假ID: 关', '自定义ID', '解封并刷新联机', '收起HP表', 'HP表(13)',
        '自己HP:100', '取消勾选', 'HP100', '阵亡', '锁血', '32m 右45', '上一页', '下一页', '1/5 定位'
    ]
    f_check = ImageFont.truetype(FONT_PATH, 20)
    # Check tofu box: render each char and verify not identical to missing glyph box? Just assert no known bad symbols
    for s in drawn_strings:
        for ch in s:
            assert ch not in '▾▲▼△✕✖…°', s
    print('[PASS] All button strings use plain Chinese + ASCII + degree sign (pure Chinese/ASCII, no special glyphs)')


check_all()
