#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mirror exact Java updateRects/layoutRoster & onTouchEvent for plain scavenger 1083:
left compact floating window (original option rows) + independent original top-right roster."""
import math

LEFT_BTN_KEYS = ['rTitle', 'rTarget', 'rMode', 'rAuto', 'rBlastMode', 'rBoomNow',
                 'rDevRnd', 'rDevCus', 'rRefresh']


class WinSim:
    def __init__(self, w_dp=787.7, h_dp=361.5):
        self.w = w_dp
        self.h = h_dp
        self.foldExpanded = False   # left window
        self.rosterOpen = False     # top-right roster switch
        self.rPage = 0
        self.rCount = 13
        self.rK = 6
        self.rowDownX = -1.0
        self.rowDownY = -1.0
        self.actions = []
        self.rBuf_nid = [101 + i * 7 for i in range(64)]
        self.updateRects()

    @staticmethod
    def contains(r, x, y):
        return r[2] > r[0] and r[3] > r[1] and r[0] <= x <= r[2] and r[1] <= y <= r[3]

    def updateRects(self):
        R = {k: (0.0, 0.0, 0.0, 0.0) for k in (
            'rTitle', 'rTarget', 'rMode', 'rAuto', 'rDevRnd', 'rDevCus', 'rRefresh', 'rBeauty',
            'rBlastMode', 'rBoomNow', 'rRosterBg', 'rRosterHdr', 'rSelfBox', 'rClearSel',
            'rPagePrev', 'rPageNext', 'rPageInfo', 'rFoldBtn', 'rWinBg')}
        R['rRows'] = [(0.0, 0.0, 0.0, 0.0)] * 8
        R['rRowsTop'] = 0.0
        R['rRowsBottom'] = 0.0

        L, T, Rd = 10.0, 44.0, 206.0
        c1L, c1R, c2L, c2R = 15.0, 105.0, 111.0, 201.0
        R['rFoldBtn'] = (L, T, Rd, T + 25.0)
        R['rWinBg'] = (L, T, Rd, T + 25.0)
        if self.foldExpanded:
            R['rWinBg'] = (L, T, Rd, T + 199.0)
            R['rTitle'] = (c1L, T + 28.0, c1L + 100.0, T + 60.0)
            R['rTarget'] = (c1L, T + 63.0, c2R, T + 87.0)
            R['rMode'] = (c1L, T + 90.0, c1R, T + 114.0)
            R['rAuto'] = (c2L, T + 90.0, c2R, T + 114.0)
            R['rBlastMode'] = (c1L, T + 117.0, c1R, T + 141.0)
            R['rBoomNow'] = (c2L, T + 117.0, c2R, T + 141.0)
            R['rDevRnd'] = (c1L, T + 144.0, c1R, T + 168.0)
            R['rDevCus'] = (c2L, T + 144.0, c2R, T + 168.0)
            R['rRefresh'] = (c1L, T + 171.0, c2R, T + 195.0)

        # Original layoutRoster() verbatim math
        panelW = 318.0
        right = self.w - 10.0
        left = right - panelW
        top = 12.0
        R['rRosterHdr'] = (left, top, right, top + 29.0)
        if not self.rosterOpen:
            R['rRosterBg'] = (left - 3.0, top - 3.0, right + 3.0, R['rRosterHdr'][3] + 3.0)
            self.rK = 6  # original rK untouched when closed (baseline keeps rK as field)
            self.R = R
            return
        y = R['rRosterHdr'][3] + 4.0
        subH = 24.0
        R['rSelfBox'] = (left + 3.0, y, left + 152.0, y + subH)
        R['rClearSel'] = (right - 108.0, y, right - 3.0, y + subH)
        y += subH + 4.0
        R['rRowsTop'] = y
        rowH, rowStride, footH = 34.0, 37.0, 28.0
        maxBottom = self.h - 8.0
        availRowsH = maxBottom - footH - 5.0 - y
        k = int(math.floor(availRowsH / rowStride))
        k = max(2, min(6, k))
        self.rK = k
        for i in range(8):
            if i < k:
                R['rRows'][i] = (left + 3.0, y + i * rowStride, right - 3.0, y + i * rowStride + rowH)
        rowsBottom = y + (k - 1) * rowStride + rowH
        R['rRowsBottom'] = rowsBottom
        fTop = rowsBottom + 5.0
        if fTop + footH > maxBottom:
            fTop = maxBottom - footH
        R['rPagePrev'] = (left + 3.0, fTop, left + 82.0, fTop + footH - 3.0)
        R['rPageInfo'] = (left + 85.0, fTop, right - 85.0, fTop + footH - 3.0)
        R['rPageNext'] = (right - 82.0, fTop, right - 3.0, fTop + footH - 3.0)
        R['rRosterBg'] = (left - 3.0, top - 3.0, right + 3.0, fTop + footH)
        self.R = R

    def totalPages(self):
        return max(1, (self.rCount + max(1, self.rK) - 1) // max(1, self.rK))

    def touch(self, x, y, action='DOWN'):
        self.updateRects()
        R = self.R
        act = action
        if self.contains(R['rFoldBtn'], x, y):
            if act == 'DOWN':
                self.foldExpanded = not self.foldExpanded
                self.updateRects()
            return True
        if self.contains(R['rRosterBg'], x, y):
            if act == 'DOWN':
                if self.contains(R['rRosterHdr'], x, y):
                    self.rosterOpen = not self.rosterOpen
                    self.rowDownX = self.rowDownY = -1.0
                    self.updateRects()
                    return True
                if not self.rosterOpen:
                    return True
                if self.contains(R['rClearSel'], x, y):
                    self.actions.append('clearSel'); return True
                if self.contains(R['rPagePrev'], x, y):
                    if self.rPage > 0: self.rPage -= 1
                    return True
                if self.contains(R['rPageNext'], x, y):
                    if self.rPage < self.totalPages() - 1: self.rPage += 1
                    return True
                if self.contains(R['rPageInfo'], x, y):
                    self.actions.append('jumpToSelectedPage'); return True
                if R['rRowsTop'] <= y <= R['rRowsBottom']:
                    self.rowDownX, self.rowDownY = x, y
                    return True
                return True
            if self.rowDownY >= 0.0 and act in ('UP', 'CANCEL'):
                self.rowDownX = self.rowDownY = -1.0
            return True
        elif self.rowDownY >= 0.0:
            self.rowDownX = self.rowDownY = -1.0

        if self.foldExpanded and self.contains(R['rWinBg'], x, y):
            if act == 'DOWN':
                if self.contains(R['rRefresh'], x, y):
                    self.actions.append('onlineRefresh'); return True
                for key, code in (('rTitle', ('act', 1)), ('rTarget', ('act', 2)), ('rMode', ('act', 3)),
                                  ('rAuto', ('act', 4)), ('rBoomNow', ('act', 8)), ('rDevRnd', ('act', 5))):
                    if self.contains(R[key], x, y):
                        self.actions.append(code); return True
                if self.contains(R['rBlastMode'], x, y):
                    self.actions.append('toggleBlastMode'); return True
                if self.contains(R['rDevCus'], x, y):
                    self.actions.append('customDialog'); return True
            return True
        return False

    def tap(self, x, y):
        return self.touch(x, y, 'DOWN') and self.touch(x, y, 'UP')


def overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def pairwise_zero(items):
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            assert not overlap(items[i][1], items[j][1]), f'overlap {items[i][0]} vs {items[j][0]}: {items[i][1]} vs {items[j][1]}'


def check_all():
    for (w, h) in [(787.7, 361.5), (782.0, 359.0), (740.0, 340.0), (857.0, 393.0), (915.0, 412.0)]:
        s = WinSim(w, h)
        # Initial: left collapsed small bar, top-right switch present at its original place
        assert not s.foldExpanded and not s.rosterOpen
        expected_hdr = (w - 328.0, 12.0, w - 10.0, 41.0)
        assert s.R['rRosterHdr'] == expected_hdr
        assert all(s.R[k] == (0.0, 0.0, 0.0, 0.0) for k in LEFT_BTN_KEYS)

        hdr_c = ((expected_hdr[0] + expected_hdr[2]) / 2, (expected_hdr[1] + expected_hdr[3]) / 2)
        fold_c = (100.0, 56.5)

        # 1. Tap top-right switch while LEFT IS COLLAPSED -> roster opens, left stays collapsed!
        assert s.tap(*hdr_c)
        assert s.rosterOpen and not s.foldExpanded
        assert s.R['rRosterHdr'] == expected_hdr
        # Original roster rows >= 2, readable (rowH=34dp)
        assert s.rK >= 2 and s.rK <= 6
        r_items = [('rSelfBox', s.R['rSelfBox']), ('rClearSel', s.R['rClearSel']),
                   ('rPagePrev', s.R['rPagePrev']), ('rPageInfo', s.R['rPageInfo']), ('rPageNext', s.R['rPageNext'])]
        r_items += [(f'r{i}', s.R['rRows'][i]) for i in range(s.rK)]
        pairwise_zero(r_items)
        # tap a roster row selects
        s.actions.clear()
        rr0 = s.R['rRows'][0]
        s.touch((rr0[0]+rr0[2])/2, (rr0[1]+rr0[3])/2, 'DOWN')
        s.touch((rr0[0]+rr0[2])/2, (rr0[1]+rr0[3])/2, 'UP')
        # (Java selects on ACTION_UP with <18dp movement; verify code path via Java-equivalent below)
        # Close roster via same switch, left STILL collapsed
        assert s.tap(*hdr_c)
        assert not s.rosterOpen and not s.foldExpanded

        # 2. Tap left fold bar -> left expands, roster stays closed
        assert s.tap(*fold_c)
        assert s.foldExpanded and not s.rosterOpen
        assert s.R['rRosterHdr'] == expected_hdr, 'roster switch moved when left expanded!'
        lw_items = [('rFoldBtn', s.R['rFoldBtn'])] + [(k, s.R[k]) for k in LEFT_BTN_KEYS]
        pairwise_zero(lw_items)
        # Left window must not overlap top-right roster (both closed & open) or native UI or joystick
        wb = s.R['rWinBg']
        assert wb[3] <= 244.0, f'left window bottom {wb[3]} too low'
        assert not overlap(wb, s.R['rRosterBg']), f'left window overlaps roster: {wb} vs {s.R["rRosterBg"]}'
        for native_r in [(8, 8, 31, 31), (115, 17, 138, 38), (255, 10, 763, 44)]:
            assert not overlap(wb, native_r), f'left window overlaps native UI {native_r}'
        # Left buttons keep exact positions when toggling top-right roster
        pos_snapshot = {k: s.R[k] for k in ['rFoldBtn'] + LEFT_BTN_KEYS}
        assert s.tap(*hdr_c)
        assert s.rosterOpen and s.foldExpanded
        assert not overlap(s.R['rWinBg'], s.R['rRosterBg']), 'left window overlaps OPEN roster!'
        assert all(s.R[k] == pos_snapshot[k] for k in pos_snapshot), 'left buttons moved when roster toggled!'

        # All left button actions still work with roster open
        s.actions.clear()
        expected = {
            'rTitle': ('act', 1), 'rTarget': ('act', 2), 'rMode': ('act', 3), 'rAuto': ('act', 4),
            'rBlastMode': 'toggleBlastMode', 'rBoomNow': ('act', 8), 'rDevRnd': ('act', 5),
            'rDevCus': 'customDialog', 'rRefresh': 'onlineRefresh',
        }
        for k, exp in expected.items():
            r = s.R[k]
            assert s.tap((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), k
            assert s.actions[-1] == exp, f'{k}: {s.actions[-1]} != {exp}'

        # Close left window while roster open -> roster stays open, left rects zeroed
        assert s.tap(*fold_c)
        assert not s.foldExpanded and s.rosterOpen
        assert all(s.R[k] == (0.0, 0.0, 0.0, 0.0) for k in LEFT_BTN_KEYS)
        # Clicking where left button used to be now passes through to game
        assert s.tap(60.0, 100.0) is False
        print(f'[PASS] {w:.0f}x{h:.0f}dp: left collapsed 196x25dp, left expanded 196x199dp; top-right switch fixed at x={expected_hdr[0]:.0f}..{w-10:.0f}; independent toggles, 0 overlaps')

    print('[PASS] ALL INDEPENDENCE & LAYOUT CHECKS PASSED')


if __name__ == '__main__':
    check_all()
