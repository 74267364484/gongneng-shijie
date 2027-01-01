#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build GnsjBridge.java for plain scavenger (com.gnsj.scavzh) from clean 1c07080 baseline.
Only touches Java UI layout/draw/touch. Native JNI methods & actions unchanged.
"""
import subprocess

BASE = subprocess.check_output(
    ['git', '-C', '/root/work/repo', 'show', '1c07080:java/com/gnsj/GnsjBridge.java'],
    text=True)
open('/root/gnsj_root/work/base_plain.java', 'w', encoding='utf-8').write(BASE)


def replace_between(src, start_marker, end_marker, new_block):
    i = src.find(start_marker)
    assert i >= 0, 'start not found: ' + start_marker[:60]
    j = src.find(end_marker, i + len(start_marker))
    assert j > i, 'end not found after start: ' + end_marker[:60]
    assert src.find(start_marker, i + 1) == -1 or src.find(start_marker, i + 1) > j, 'ambiguous start'
    return src[:i] + new_block + src[j:]


src = BASE

# 1) Fields: rosterOpen default false, rK default 3, add fold fields
old_f = """        private boolean rosterOpen = true;
        private int rPage = 0;
        private int rK = 6;"""
new_f = """        private boolean rosterOpen = false;
        private int rPage = 0;
        private int rK = 3;"""
assert src.count(old_f) == 1
src = src.replace(old_f, new_f)

old_tmp = "        private final RectF rTmp = new RectF();"
new_tmp = """        private final RectF rTmp = new RectF();
        private final RectF rFoldBtn = new RectF();
        private final RectF rWinBg = new RectF();
        private boolean foldExpanded = false;
        private float rRowStride = 28f;
        private float rRowH = 26f;"""
assert src.count(old_tmp) == 1
src = src.replace(old_tmp, new_tmp)

# 2) updateRects + layoutRoster
NEW_RECTS = """        private void clearRosterSubRects() {
            rSelfBox.set(0, 0, 0, 0); rClearSel.set(0, 0, 0, 0);
            rPagePrev.set(0, 0, 0, 0); rPageNext.set(0, 0, 0, 0); rPageInfo.set(0, 0, 0, 0);
            for (int i = 0; i < rRowRects.length; i++) rRowRects[i].set(0, 0, 0, 0);
            rRowsTop = 0f; rRowsBottom = 0f;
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
                rFoldBtn.set(0, 0, 0, 0); rWinBg.set(0, 0, 0, 0); rRosterBg.set(0, 0, 0, 0);
                rRosterHdr.set(0, 0, 0, 0);
                clearRosterSubRects();
                return;
            }
            // Plain scavenger fixed compact floating window on the left.
            // Never moves, never auto-collapses; only title bar toggles main fold.
            float L = 10f * dp, T = 44f * dp, R = 218f * dp;
            float c1L = 15f * dp, c1R = 111f * dp, c2L = 117f * dp, c2R = 213f * dp;
            rFoldBtn.set(L, T, R, T + 29f * dp);
            rWinBg.set(L, T, R, T + 29f * dp);
            rRosterBg.set(0, 0, 0, 0);
            rBeauty.set(0, 0, 0, 0);
            rTitle.set(0, 0, 0, 0); rTarget.set(0, 0, 0, 0); rMode.set(0, 0, 0, 0); rAuto.set(0, 0, 0, 0);
            rDevRnd.set(0, 0, 0, 0); rDevCus.set(0, 0, 0, 0); rRefresh.set(0, 0, 0, 0);
            rBlastMode.set(0, 0, 0, 0); rBoomNow.set(0, 0, 0, 0); rRosterHdr.set(0, 0, 0, 0);
            clearRosterSubRects();
            rK = 3; rRowStride = 28f * dp; rRowH = 26f * dp;
            if (!foldExpanded) return;

            rTitle.set(c1L, T + 33f * dp, c1R, T + 61f * dp);
            rTarget.set(c2L, T + 33f * dp, c2R, T + 61f * dp);
            rMode.set(c1L, T + 64f * dp, c1R, T + 88f * dp);
            rAuto.set(c2L, T + 64f * dp, c2R, T + 88f * dp);
            rBlastMode.set(c1L, T + 91f * dp, c1R, T + 115f * dp);
            rBoomNow.set(c2L, T + 91f * dp, c2R, T + 115f * dp);
            rDevRnd.set(c1L, T + 118f * dp, c1R, T + 142f * dp);
            rDevCus.set(c2L, T + 118f * dp, c2R, T + 142f * dp);
            rRefresh.set(c1L, T + 145f * dp, c1R, T + 169f * dp);
            rRosterHdr.set(c2L, T + 145f * dp, c2R, T + 169f * dp);
            if (!rosterOpen) {
                rWinBg.set(L, T, R, T + 173f * dp);
                return;
            }

            float hPx = getHeight();
            if (hPx <= 0) hPx = 393f * dp;
            rSelfBox.set(c1L, T + 172f * dp, c1R, T + 194f * dp);
            rClearSel.set(c2L, T + 172f * dp, c2R, T + 194f * dp);
            rRowsTop = T + 197f * dp;
            float rowH = 26f * dp, rowStride = 28f * dp, footH = 22f * dp;
            rRowH = rowH; rRowStride = rowStride;
            float maxBottom = hPx - 5f * dp;
            float afterRows = 3f * dp + footH + 4f * dp;
            float avail = (maxBottom - afterRows) - rRowsTop - rowH;
            int k = (int) Math.floor(avail / rowStride) + 1;
            if (k < 1) k = 1;
            if (k > 4) k = 4;
            rK = k;
            for (int i = 0; i < rRowRects.length; i++) {
                if (i < k) {
                    float ry = rRowsTop + i * rowStride;
                    rRowRects[i].set(c1L, ry, c2R, ry + rowH);
                } else {
                    rRowRects[i].set(0, 0, 0, 0);
                }
            }
            float rowsBottom = rRowsTop + (k - 1) * rowStride + rowH;
            rRowsBottom = rowsBottom;
            float fTop = rowsBottom + 3f * dp;
            rPagePrev.set(c1L, fTop, c1L + 48f * dp, fTop + footH);
            rPageInfo.set(c1L + 52f * dp, fTop, c2R - 52f * dp, fTop + footH);
            rPageNext.set(c2R - 48f * dp, fTop, c2R, fTop + footH);
            float winBottom = fTop + footH + 4f * dp;
            if (winBottom > hPx - 4f * dp) winBottom = hPx - 4f * dp;
            rWinBg.set(L, T, R, winBottom);
        }

"""
src = replace_between(src, '        private void updateRects() {', '        @Override\n        protected void onSizeChanged', NEW_RECTS)

# 3) onTouchEvent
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

            // Title bar: fixed position in every state, tap toggles expand/collapse.
            if (rFoldBtn.contains(x, y)) {
                if (act == MotionEvent.ACTION_DOWN) {
                    foldExpanded = !foldExpanded;
                    rowDownX = -1f; rowDownY = -1f;
                    updateRects();
                    postInvalidate();
                }
                return true;
            }

            // Collapsed: only title bar is interactive, everything else goes straight to the game.
            if (!foldExpanded) {
                rowDownX = -1f; rowDownY = -1f;
                return false;
            }

            // Expanded: any touch on the window card is consumed (never leaks to firing/joystick).
            if (rWinBg.contains(x, y)) {
                if (act == MotionEvent.ACTION_DOWN) {
                    rowDownX = -1f; rowDownY = -1f;
                    try {
                        if (rRefresh.contains(x, y)) {
                            nativeOnlineRefresh();
                            android.widget.Toast.makeText(getContext(), "正在解封并刷新联机，无需进单机…", android.widget.Toast.LENGTH_SHORT).show();
                            postInvalidate();
                            return true;
                        }
                        if (rRosterHdr.contains(x, y)) {
                            rosterOpen = !rosterOpen;
                            updateRects();
                            postInvalidate();
                            return true;
                        }
                        if (rosterOpen) {
                            if (rClearSel.contains(x, y)) {
                                nativeClearScavTarget();
                                postInvalidate();
                                return true;
                            }
                            if (rPagePrev.contains(x, y)) {
                                if (rPage > 0) rPage--;
                                postInvalidate();
                                return true;
                            }
                            if (rPageNext.contains(x, y)) {
                                if (rPage < totalPages() - 1) rPage++;
                                postInvalidate();
                                return true;
                            }
                            if (rPageInfo.contains(x, y)) {
                                jumpToSelectedPage();
                                postInvalidate();
                                return true;
                            }
                            if (y >= rRowsTop && y <= rRowsBottom) {
                                rowDownX = x; rowDownY = y;
                                return true;
                            }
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
                    return true;
                }
                if (rowDownY >= 0f) {
                    if (act == MotionEvent.ACTION_UP || act == MotionEvent.ACTION_CANCEL) {
                        if (act == MotionEvent.ACTION_UP && rosterOpen) {
                            float dx = x - rowDownX, dy = y - rowDownY;
                            int pages = totalPages();
                            if (Math.abs(dy) > 28f * dp && Math.abs(dy) > Math.abs(dx)) {
                                if (dy < 0f && rPage < pages - 1) rPage++;
                                else if (dy > 0f && rPage > 0) rPage--;
                            } else if (Math.hypot(dx, dy) < 16f * dp) {
                                int idx = (int) Math.floor((rowDownY - rRowsTop) / rRowStride);
                                float localY = (rowDownY - rRowsTop) - idx * rRowStride;
                                int gi = rPage * Math.max(1, rK) + idx;
                                if (idx >= 0 && idx < rK && localY >= 0f && localY <= rRowH && gi >= 0 && gi < rCount) {
                                    int nid = (int) rBuf[gi * R_STRIDE];
                                    if (nid > 0) {
                                        try { nativeSelectScavTarget(nid); } catch (Throwable ignored) {}
                                    }
                                }
                            }
                            postInvalidate();
                        }
                        rowDownX = -1f; rowDownY = -1f;
                    }
                }
                return true;
            }

            // Outside window: never auto-collapse, pass touch through to the game.
            boolean hadRowDown = rowDownY >= 0f;
            rowDownX = -1f; rowDownY = -1f;
            return hadRowDown && act != MotionEvent.ACTION_DOWN;
        }

"""
src = replace_between(src, '        @Override\n        public boolean onTouchEvent(MotionEvent e) {', '        private int totalPages() {', NEW_TOUCH)

# 4) fitText ellipsis -> ASCII dots (guaranteed glyph), drawButton stroke width fixed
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
            pBtnStroke.setStrokeWidth(1.4f * dp);
            pBtnBg.setColor(bgColor);"""
assert src.count(old_db) == 1
src = src.replace(old_db, new_db)

# 5) onDraw mode==2 block
NEW_DRAW_MODE2 = """                if (mode == 2) {
                    updateRects();
                    pBtnBg.setColor(0xE610151B);
                    c.drawRoundRect(rWinBg, 9 * dp, 9 * dp, pBtnBg);
                    pBtnStroke.setStrokeWidth(1.4f * dp);
                    pBtnStroke.setColor(0xFF607D8B);
                    c.drawRoundRect(rWinBg, 9 * dp, 9 * dp, pBtnStroke);

                    drawButton(c, rFoldBtn, foldExpanded ? 0xFF26333C : 0xF21B252D, 0xFFFFB74D,
                            foldExpanded ? "清道夫面板  点击收起" : "清道夫面板  点击展开", 11.5f);

                    if (foldExpanded) {
                        String title = nativeGetBtnTitle();
                        drawButton(c, rTitle, 0xE6B71C1C, 0xFFE05258, title == null ? "KILL" : title, 14.5f);
                        String tl = nativeGetTargetLabel();
                        drawButton(c, rTarget, 0xD9101418, 0xFFFFB74D, tl == null ? "" : tl, 10f);
                        String ml = nativeGetModeLabel();
                        drawButton(c, rMode, 0xD9101418, 0xFF90A4AE, ml == null ? "" : ml, 10f);
                        String al = nativeGetAutoLabel();
                        drawButton(c, rAuto, 0xD9101418, 0xFF78909C, al == null ? "" : al, 10f);
                        int bm = 0;
                        try { bm = nativeGetBlastMode(); } catch (Throwable ignored) {}
                        String bml = nativeGetBlastLabel();
                        drawButton(c, rBlastMode, bm == 1 ? 0xE6581E1A : 0xD9101418, bm == 1 ? 0xFFFF7043 : 0xFF90A4AE,
                                bml == null ? "" : bml, 10.0f);
                        boolean mbOn = false;
                        try { mbOn = nativeIsManualBoomOn(); } catch (Throwable ignored) {}
                        String bnl = nativeGetBoomNowLabel();
                        drawButton(c, rBoomNow, mbOn ? 0xE6A83C00 : 0xE0C25712, mbOn ? 0xFFFFD54F : 0xFFFFA726,
                                bnl == null ? "BOOM" : bnl, 10f);
                        String rl = nativeGetDevRndLabel();
                        drawButton(c, rDevRnd, 0xD9101418, 0xFF78909C, rl == null ? "" : rl, 10f);
                        String cl = nativeGetDevCusLabel();
                        drawButton(c, rDevCus, 0xD9101418, 0xFF9FA8DA, cl == null ? "" : cl, 10f);
                        drawButton(c, rRefresh, 0xE6226E37, 0xFF7CE495, "解封并刷新联机", 10f);
                    }
                    drawRosterPanel(c);
                } else {
"""
src = replace_between(src, '                if (mode == 2) {\n                    updateRects();', '                    updateRects();\n                    drawButton(c, rRefresh, 0xD9182830, 0xFF78909C, "解封/刷新联机", 10.5f);',
                       NEW_DRAW_MODE2)

# 6) drawRosterPanel
NEW_ROSTER = """        private String dirShort(float bear) {
            float a = Math.abs(bear);
            if (a < 12f) return "正前";
            if (a > 168f) return "正后";
            return (bear > 0f ? "右" : "左") + Math.round(a);
        }

        private void drawRosterPanel(Canvas c) {
            long nowT = System.currentTimeMillis();
            if (nowT - rLastFetch >= 100 || rLastFetch == 0) {
                rLastFetch = nowT;
                try {
                    rCount = nativeFillRoster(rBuf, rNames);
                    rSelfHp = nativeGetSelfHp();
                } catch (Throwable ignored) {}
            }
            if (!foldExpanded) return;

            boolean anySel = false;
            for (int i = 0; i < rCount && i < R_MAX; i++) {
                if ((int) rBuf[i * R_STRIDE + 6] != 0) { anySel = true; break; }
            }

            String hdr = rosterOpen ? "收起HP表" : ("HP表(" + rCount + ")");
            drawButton(c, rRosterHdr, rosterOpen ? 0xE61E323E : 0xD9141C22,
                    rosterOpen ? 0xFF4FC3F7 : (anySel ? 0xFFFFA726 : 0xFF78909C), hdr, 10f);
            if (!rosterOpen) return;

            int pages = totalPages();
            if (rPage < 0) rPage = 0;
            if (rPage >= pages) rPage = pages - 1;

            drawButton(c, rSelfBox, 0xCC101C18, 0xFF66BB6A, "自己HP:" + (rSelfHp < 0 ? "--" : rSelfHp), 10f);
            drawButton(c, rClearSel, 0xCC2A1618, 0xFFFF8A80, "取消勾选", 10f);

            for (int i = 0; i < rK; i++) {
                int gi = rPage * rK + i;
                if (gi < 0 || gi >= rCount || gi >= R_MAX) continue;
                int b = gi * R_STRIDE;
                int nid = (int) rBuf[b];
                int hp = (int) rBuf[b + 1];
                boolean suspectedLock = rBuf[b + 9] > 0.5f;
                boolean dead = (((int) rBuf[b + 2]) != 0 || hp <= 0) && !suspectedLock;
                float dist = rBuf[b + 3];
                float bear = rBuf[b + 4];
                int team = (int) rBuf[b + 5];
                boolean sel = ((int) rBuf[b + 6]) != 0;
                int st = (int) rBuf[b + 7];
                RectF rr = rRowRects[i];
                if (rr.width() <= 0) continue;

                pBtnBg.setColor(sel ? 0xF04A2E10 : 0xE01A222B);
                c.drawRoundRect(rr, 5 * dp, 5 * dp, pBtnBg);
                pBtnStroke.setColor(sel ? 0xFFFFB74D : (st != 0 ? 0xFFFF7043 : 0xFF455A64));
                pBtnStroke.setStrokeWidth((sel ? 1.6f : 1f) * dp);
                c.drawRoundRect(rr, 5 * dp, 5 * dp, pBtnStroke);

                float ccx = rr.left + 9f * dp, ccy = rr.centerY();
                if (sel) {
                    pBtnBg.setColor(0xFFFFB74D);
                    c.drawCircle(ccx, ccy, 3.8f * dp, pBtnBg);
                } else {
                    pBtnStroke.setColor(0xFF90A4AE);
                    pBtnStroke.setStrokeWidth(1.2f * dp);
                    c.drawCircle(ccx, ccy, 3.5f * dp, pBtnStroke);
                }

                float ty = rr.centerY() - (pBtnText.descent() + pBtnText.ascent()) * 0.5f;
                pBtnText.setFakeBoldText(true);

                // Column 1: nickname (left aligned at left+15dp, budget 63dp)
                pBtnText.setTextAlign(Paint.Align.LEFT);
                pBtnText.setTextSize(10.5f * dp);
                pBtnText.setColor(team == 1 ? 0xFF81C784 : 0xFFFFFFFF);
                String nm = rNames[gi] == null ? "" : rNames[gi];
                if (nm.length() == 0) nm = "#" + nid;
                c.drawText(fitText(nm, 63f * dp), rr.left + 15f * dp, ty, pBtnText);

                // Column 2: HP (left aligned at left+82dp, budget 36dp)
                boolean fakeShown = suspectedLock && ((rBuf[b + 2] > 0.5f) || hp <= 0);
                int hpCol = dead ? 0xFF9E9E9E : (fakeShown ? 0xFFFF8A65 : (hp > 60 ? 0xFF34C759 : (hp > 25 ? 0xFFFFB300 : 0xFFFF3B30)));
                String hpTxt = dead ? "阵亡" : (fakeShown ? "锁血" : ("HP" + hp));
                pBtnText.setTextSize(10f * dp);
                pBtnText.setColor(hpCol);
                c.drawText(fitText(hpTxt, 36f * dp), rr.left + 82f * dp, ty, pBtnText);

                // Column 3: distance + bearing (right aligned at right-5dp, budget 66dp)
                pBtnText.setTextAlign(Paint.Align.RIGHT);
                pBtnText.setTextSize(10f * dp);
                pBtnText.setColor(0xFFFFE082);
                String locTxt = Math.round(dist) + "m " + dirShort(bear);
                c.drawText(fitText(locTxt, 66f * dp), rr.right - 5f * dp, ty, pBtnText);
            }

            drawButton(c, rPagePrev, 0xD9101418, 0xFF78909C, "上一页", 10f);
            drawButton(c, rPageInfo, 0xD9101418, anySel ? 0xFFFFA726 : 0xFF78909C,
                    (rPage + 1) + "/" + pages + (anySel ? " 定位" : ""), 10f);
            drawButton(c, rPageNext, 0xD9101418, 0xFF78909C, "下一页", 10f);
        }
    }
}
"""
src = replace_between(src, '        private void drawRosterPanel(Canvas c) {', '', NEW_ROSTER) if False else (
    src[:src.find('        private void drawRosterPanel(Canvas c) {')] + NEW_ROSTER
)

# Sanity: no tofu-prone special symbols anywhere
for bad in ('▾', '▲', '✕', '▼', '△', '✖'):
    assert bad not in src, 'forbidden glyph in source: ' + bad

open('/root/gnsj_root/work/GnsjBridge.java', 'w', encoding='utf-8').write(src)
print('Wrote GnsjBridge.java:', len(src), 'bytes,', src.count('\n') + 1, 'lines')
