#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plain scavenger (com.gnsj.scavzh) v1.0.8 window patch from clean 1c07080 baseline.
- Left: exact same option layout & colors as user's old screenshot, inside a compact floating window
  with a thin top bar that toggles fold in place. Never moves, never auto-collapses.
- Top-right: original HP/ID roster switch & original expanded roster panel kept 100% independent
  (original layoutRoster, original drawRosterPanel, original touch handling). Default closed.
"""
import subprocess

BASE = subprocess.check_output(
    ['git', '-C', '/root/work/repo', 'show', '1c07080:java/com/gnsj/GnsjBridge.java'],
    text=True)
open('/root/gnsj_root/work/base_plain.java', 'w', encoding='utf-8').write(BASE)
src = BASE


def replace_between(s, start_marker, end_marker, new_block):
    i = s.find(start_marker)
    assert i >= 0, 'start not found: ' + start_marker[:60]
    j = s.find(end_marker, i + len(start_marker))
    assert j > i, 'end not found: ' + end_marker[:60]
    return s[:i] + new_block + s[j:]


# 1) Fields: default rosterOpen=false (switch visible at top-right, collapsed like screenshot), add left window fields
old_f = """        private boolean rosterOpen = true;
        private int rPage = 0;
        private int rK = 6;"""
new_f = """        private boolean rosterOpen = false;
        private int rPage = 0;
        private int rK = 6;"""
assert src.count(old_f) == 1
src = src.replace(old_f, new_f)

old_tmp = "        private final RectF rTmp = new RectF();"
new_tmp = """        private final RectF rTmp = new RectF();
        private final RectF rFoldBtn = new RectF();
        private final RectF rWinBg = new RectF();
        private boolean foldExpanded = false;"""
assert src.count(old_tmp) == 1
src = src.replace(old_tmp, new_tmp)

# 2) updateRects: left window (compact, original option arrangement) + original layoutRoster() at top-right
NEW_UPDATE = """        private void clearLeftButtons() {
            rTitle.set(0, 0, 0, 0); rTarget.set(0, 0, 0, 0); rMode.set(0, 0, 0, 0); rAuto.set(0, 0, 0, 0);
            rDevRnd.set(0, 0, 0, 0); rDevCus.set(0, 0, 0, 0); rRefresh.set(0, 0, 0, 0); rBeauty.set(0, 0, 0, 0);
            rBlastMode.set(0, 0, 0, 0); rBoomNow.set(0, 0, 0, 0);
        }

        private void updateRects() {
            if (mode != 2) {
                rTitle.set(12 * dp, 46 * dp, 132 * dp, 94 * dp);
                rTarget.set(12 * dp, 99 * dp, 240 * dp, 127 * dp);
                rMode.set(12 * dp, 132 * dp, 124 * dp, 159 * dp);
                rAuto.set(128 * dp, 132 * dp, 240 * dp, 159 * dp);
                rBlastMode.set(12 * dp, 164 * dp, 124 * dp, 191 * dp);
                rBoomNow.set(128 * dp, 164 * dp, 240 * dp, 191 * dp);
                rDevRnd.set(12 * dp, 196 * dp, 124 * dp, 223 * dp);
                rDevCus.set(128 * dp, 196 * dp, 240 * dp, 223 * dp);
                rBeauty.set(0, 0, 0, 0);
                float wPx = getWidth();
                float right = (wPx > 0 ? wPx : 1080 * dp) - 12 * dp;
                rRefresh.set(right - 120 * dp, 40 * dp, right, 68 * dp);
                rFoldBtn.set(0, 0, 0, 0); rWinBg.set(0, 0, 0, 0);
                return;
            }
            // Left floating window: fixed position on the left, exact old option rows, compact size.
            // Outer width 196dp, expanded height 199dp (old left block was 228x209dp without any title bar).
            float L = 10f * dp, T = 44f * dp, R = 206f * dp;
            float c1L = 15f * dp, c1R = 105f * dp, c2L = 111f * dp, c2R = 201f * dp;
            rFoldBtn.set(L, T, R, T + 25f * dp);
            rWinBg.set(L, T, R, T + 25f * dp);
            clearLeftButtons();
            if (foldExpanded) {
                rWinBg.set(L, T, R, T + 199f * dp);
                rTitle.set(c1L, T + 28f * dp, c1L + 100f * dp, T + 60f * dp);
                rTarget.set(c1L, T + 63f * dp, c2R, T + 87f * dp);
                rMode.set(c1L, T + 90f * dp, c1R, T + 114f * dp);
                rAuto.set(c2L, T + 90f * dp, c2R, T + 114f * dp);
                rBlastMode.set(c1L, T + 117f * dp, c1R, T + 141f * dp);
                rBoomNow.set(c2L, T + 117f * dp, c2R, T + 141f * dp);
                rDevRnd.set(c1L, T + 144f * dp, c1R, T + 168f * dp);
                rDevCus.set(c2L, T + 144f * dp, c2R, T + 168f * dp);
                rRefresh.set(c1L, T + 171f * dp, c2R, T + 195f * dp);
                if (isBeautySupported()) {
                    rBeauty.set(0, 0, 0, 0);
                }
            }
            // Top-right HP/ID switch & roster: original independent panel, untouched layout.
            layoutRoster();
        }

"""
_orig_lr_i = BASE.index('        private void layoutRoster() {')
_orig_lr_j = BASE.index('        @Override\n        protected void onSizeChanged', _orig_lr_i)
ORIG_LAYOUT_ROSTER = BASE[_orig_lr_i:_orig_lr_j]

src = replace_between(src, '        private void updateRects() {', '        @Override\n        protected void onSizeChanged', NEW_UPDATE + ORIG_LAYOUT_ROSTER)

# 3) onTouchEvent: fold bar -> original roster branch verbatim -> left window branch -> pass through
NEW_TOUCH = """        @Override
        public boolean onTouchEvent(MotionEvent e) {
            updateRects();
            float x = e.getX(), y = e.getY();
            int act = e.getActionMasked();

            if (mode != 2) {
                if (rRefresh.contains(x, y)) {
                    if (act == MotionEvent.ACTION_DOWN) {
                        try {
                            nativeOnlineRefresh();
                            android.widget.Toast.makeText(getContext(), "正在解封并刷新联机，无需进单机…", android.widget.Toast.LENGTH_SHORT).show();
                        } catch (Throwable ignored) {}
                        postInvalidate();
                    }
                    return true;
                }
                return false;
            }

            // Left window thin title bar: fixed position, tap toggles expand/collapse in place.
            if (rFoldBtn.contains(x, y)) {
                if (act == MotionEvent.ACTION_DOWN) {
                    foldExpanded = !foldExpanded;
                    updateRects();
                    postInvalidate();
                }
                return true;
            }

            // Top-right HP/ID roster panel: original independent touch logic, verbatim.
            if (rRosterBg.contains(x, y)) {
                if (act == MotionEvent.ACTION_DOWN) {
                    if (rRosterHdr.contains(x, y)) {
                        rosterOpen = !rosterOpen;
                        rowDownX = -1f; rowDownY = -1f;
                        updateRects();
                        return true;
                    }
                    if (!rosterOpen) return true;
                    if (rClearSel.contains(x, y)) {
                        try { nativeClearScavTarget(); } catch (Throwable ignored) {}
                        return true;
                    }
                    if (rPagePrev.contains(x, y)) {
                        if (rPage > 0) rPage--;
                        return true;
                    }
                    if (rPageNext.contains(x, y)) {
                        if (rPage < totalPages() - 1) rPage++;
                        return true;
                    }
                    if (rPageInfo.contains(x, y)) {
                        jumpToSelectedPage();
                        return true;
                    }
                    if (y >= rRowsTop && y <= rRowsBottom) {
                        rowDownX = x; rowDownY = y;
                        return true;
                    }
                    return true;
                }
                if (rowDownY >= 0f) {
                    if (act == MotionEvent.ACTION_UP || act == MotionEvent.ACTION_CANCEL) {
                        if (act == MotionEvent.ACTION_UP && rosterOpen) {
                            float dx = x - rowDownX, dy = y - rowDownY;
                            int pages = totalPages();
                            if (Math.abs(dy) > 32f * dp && Math.abs(dy) > Math.abs(dx)) {
                                if (dy < 0f && rPage < pages - 1) rPage++;
                                else if (dy > 0f && rPage > 0) rPage--;
                            } else if (Math.hypot(dx, dy) < 18f * dp) {
                                int idx = (int) Math.floor((rowDownY - rRowsTop) / (37f * dp));
                                int gi = rPage * Math.max(1, rK) + idx;
                                if (idx >= 0 && idx < rK && gi >= 0 && gi < rCount) {
                                    int nid = (int) rBuf[gi * R_STRIDE];
                                    if (nid > 0) {
                                        try { nativeSelectScavTarget(nid); } catch (Throwable ignored) {}
                                    }
                                }
                            }
                        }
                        rowDownX = -1f; rowDownY = -1f;
                    }
                }
                return true;
            } else if (rowDownY >= 0f) {
                rowDownX = -1f; rowDownY = -1f;
            }

            // Left floating window body: original button actions, never merges with roster.
            if (foldExpanded && rWinBg.contains(x, y)) {
                if (act == MotionEvent.ACTION_DOWN) {
                    try {
                        if (rRefresh.contains(x, y)) {
                            nativeOnlineRefresh();
                            android.widget.Toast.makeText(getContext(), "正在解封并刷新联机，无需进单机…", android.widget.Toast.LENGTH_SHORT).show();
                            postInvalidate();
                            return true;
                        }
                        if (rTitle.contains(x, y)) { nativeScavAction(1); postInvalidate(); return true; }
                        if (rTarget.contains(x, y)) { nativeScavAction(2); postInvalidate(); return true; }
                        if (rMode.contains(x, y)) { nativeScavAction(3); postInvalidate(); return true; }
                        if (rAuto.contains(x, y)) { nativeScavAction(4); postInvalidate(); return true; }
                        if (rBlastMode.contains(x, y)) {
                            int m = nativeToggleBlastMode();
                            try {
                                getContext().getSharedPreferences("gnsj_scav_modes", 0).edit().putInt("blast_mode", m).apply();
                            } catch (Throwable ignored) {}
                            postInvalidate();
                            return true;
                        }
                        if (rBoomNow.contains(x, y)) { nativeScavAction(8); postInvalidate(); return true; }
                        if (rDevRnd.contains(x, y)) { nativeScavAction(5); postInvalidate(); persistDevCfg(getContext()); return true; }
                        if (rDevCus.contains(x, y)) { showCustomDevDialog(); return true; }
                    } catch (Throwable ignored) {}
                }
                return true;
            }

            // Anywhere else: pass straight through to the game, never auto-collapse.
            return false;
        }

"""
src = replace_between(src, '        @Override\n        public boolean onTouchEvent(MotionEvent e) {', '        private int totalPages() {', NEW_TOUCH)

# 4) drawButton fixed stroke width + fitText ASCII dots only (drawRosterPanel stays original; it uses fitText too, '..' is fine)
old_fit = '''            while (s.length() > 1 && pBtnText.measureText(s + "…") > maxW) {
                s = s.substring(0, s.length() - 1);
            }
            return s + "…";'''
new_fit = '''            while (s.length() > 1 && pBtnText.measureText(s + "..") > maxW) {
                s = s.substring(0, s.length() - 1);
            }
            return s + "..";'''
assert src.count(old_fit) == 1
src = src.replace(old_fit, new_fit)

old_db = """        private void drawButton(Canvas c, RectF r, int bgColor, int strokeColor, String text, float ts) {
            pBtnBg.setColor(bgColor);"""
new_db = """        private void drawButton(Canvas c, RectF r, int bgColor, int strokeColor, String text, float ts) {
            pBtnStroke.setStrokeWidth(1.5f * dp);
            pBtnBg.setColor(bgColor);"""
assert src.count(old_db) == 1
src = src.replace(old_db, new_db)

# 5) onDraw mode==2: draw left floating window (original look & order) + original drawRosterPanel (top-right)
NEW_DRAW_MODE2 = """                if (mode == 2) {
                    updateRects();
                    pBtnBg.setColor(0xE610151B);
                    c.drawRoundRect(rWinBg, 9 * dp, 9 * dp, pBtnBg);
                    pBtnStroke.setStrokeWidth(1.4f * dp);
                    pBtnStroke.setColor(0xFF607D8B);
                    c.drawRoundRect(rWinBg, 9 * dp, 9 * dp, pBtnStroke);

                    drawButton(c, rFoldBtn, foldExpanded ? 0xFF26333C : 0xF21B252D, 0xFFFFB74D,
                            foldExpanded ? "清道夫面板  点我收起" : "清道夫面板  点我展开", 10.5f);

                    if (foldExpanded) {
                        String title = nativeGetBtnTitle();
                        drawButton(c, rTitle, 0xE6A81E26, 0xFFE05258, title == null ? "KILL" : title, 16.5f);
                        String tl = nativeGetTargetLabel();
                        drawButton(c, rTarget, 0xD9101418, 0xFFFFB74D, tl == null ? "" : tl, 10.5f);
                        String ml = nativeGetModeLabel();
                        drawButton(c, rMode, 0xD9101418, 0xFF90A4AE, ml == null ? "" : ml, 10.5f);
                        String al = nativeGetAutoLabel();
                        drawButton(c, rAuto, 0xD9101418, 0xFF78909C, al == null ? "" : al, 10.5f);
                        int bm = 0;
                        try { bm = nativeGetBlastMode(); } catch (Throwable ignored) {}
                        String bml = nativeGetBlastLabel();
                        drawButton(c, rBlastMode, bm == 1 ? 0xE6581E1A : 0xD9101418, bm == 1 ? 0xFFFF7043 : 0xFF90A4AE,
                                bml == null ? "" : bml, 10f);
                        boolean mbOn = false;
                        try { mbOn = nativeIsManualBoomOn(); } catch (Throwable ignored) {}
                        String bnl = nativeGetBoomNowLabel();
                        drawButton(c, rBoomNow, mbOn ? 0xE6A83C00 : 0xE6B85614, mbOn ? 0xFFFFD54F : 0xFFFFA726,
                                bnl == null ? "BOOM" : bnl, 10.5f);
                        String rl = nativeGetDevRndLabel();
                        drawButton(c, rDevRnd, 0xD9101418, 0xFF5CB3FF, rl == null ? "" : rl, 10f);
                        String cl = nativeGetDevCusLabel();
                        drawButton(c, rDevCus, 0xD9101418, 0xFFB388FF, cl == null ? "" : cl, 10f);
                        drawButton(c, rRefresh, 0xE6207A3A, 0xFF7CE495, "解封并刷新联机", 11f);
                    }
                    drawRosterPanel(c);
                } else {
"""
src = replace_between(src, '                if (mode == 2) {\n                    updateRects();', '                    updateRects();\n                    drawButton(c, rRefresh, 0xD9182830, 0xFF78909C, "解封/刷新联机", 10.5f);',
                       NEW_DRAW_MODE2)

for bad in ('▾', '▲', '✕', '▼', '△', '✖'):
    assert bad not in src, 'forbidden glyph: ' + bad

open('/root/gnsj_root/work/GnsjBridge.java', 'w', encoding='utf-8').write(src)
print('Wrote GnsjBridge.java:', len(src), 'bytes')
