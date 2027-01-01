import os, re

SRC = '/root/work/repo/java/com/gnsj/GnsjBridge.java'
DST = '/root/gnsj_root/work/GnsjBridge.java'
s = open(SRC, encoding='utf-8').read()

# 1. fields: add fold fields + default rosterOpen=false + rFoldBtn rect
s = s.replace('        private boolean rosterOpen = true;',
              '        private boolean rosterOpen = false;\n        private boolean foldExpanded = false;\n'
              '        private float foldBtnX = -1f, foldBtnY = -1f;\n'
              '        private float fDownX = 0f, fDownY = 0f, fStartX = 0f, fStartY = 0f;\n'
              '        private boolean fTouchActive = false, fDragging = false, fLoadedPref = false;\n'
              '        private final RectF rFoldBtn = new RectF();', 1)

# 2. load prefs helper + constructor load call
s = s.replace('            updateRects();\n        }',
'''            updateRects();
            try {
                android.content.SharedPreferences fp = ctx.getSharedPreferences("gnsj_fold_ui_v108", 0);
                foldExpanded = fp.getBoolean("expanded", false);
                foldBtnX = fp.getFloat("bx", -1f);
                foldBtnY = fp.getFloat("by", -1f);
            } catch (Throwable ignored) {}
            fLoadedPref = true;
        }''', 1)

# 3. updateRects: replace whole method with mode-2 fold-aware layout
i0 = s.index('        private void updateRects() {')
i1 = s.index('        private void layoutRoster() {')
new_ur = '''        private void saveFoldPref() {
            try {
                getContext().getSharedPreferences("gnsj_fold_ui_v108", 0).edit()
                    .putBoolean("expanded", foldExpanded)
                    .putFloat("bx", foldBtnX)
                    .putFloat("by", foldBtnY)
                    .apply();
            } catch (Throwable ignored) {}
        }

        private void clearMode2Rects() {
            rTitle.set(0, 0, 0, 0); rTarget.set(0, 0, 0, 0);
            rMode.set(0, 0, 0, 0); rAuto.set(0, 0, 0, 0);
            rBlastMode.set(0, 0, 0, 0); rBoomNow.set(0, 0, 0, 0);
            rDevRnd.set(0, 0, 0, 0); rDevCus.set(0, 0, 0, 0);
            rRefresh.set(0, 0, 0, 0); rBeauty.set(0, 0, 0, 0);
            rRosterBg.set(0, 0, 0, 0); rRosterHdr.set(0, 0, 0, 0);
            rSelfBox.set(0, 0, 0, 0); rClearSel.set(0, 0, 0, 0);
            rPagePrev.set(0, 0, 0, 0); rPageNext.set(0, 0, 0, 0); rPageInfo.set(0, 0, 0, 0);
            for (int i = 0; i < rRowRects.length; i++) rRowRects[i].set(0, 0, 0, 0);
            rRowsTop = 0f; rRowsBottom = 0f;
        }

        private void updateRects() {
            if (mode == 2) {
                float W = getWidth() > 0 ? getWidth() : 1920f * dp / 3f;
                float H = getHeight() > 0 ? getHeight() : 1080f * dp / 3f;
                float bw = 78f * dp, bh = 34f * dp;
                if (foldBtnX < 0f || foldBtnY < 0f) {
                    foldBtnX = 8f * dp;
                    foldBtnY = H * 0.48f;
                }
                float maxX = Math.max(4f * dp, W - bw - 6f * dp);
                float maxY = Math.max(4f * dp, H - bh - 6f * dp);
                if (foldBtnX < 4f * dp) foldBtnX = 4f * dp;
                if (foldBtnX > maxX) foldBtnX = maxX;
                if (foldBtnY < 4f * dp) foldBtnY = 4f * dp;
                if (foldBtnY > maxY) foldBtnY = maxY;
                rFoldBtn.set(foldBtnX, foldBtnY, foldBtnX + bw, foldBtnY + bh);
                if (!foldExpanded) {
                    clearMode2Rects();
                    return;
                }
                // expanded: place panel below fold button if room, else above
                float px = foldBtnX;
                float panelW = 228f * dp;
                if (px + panelW > W - 6f * dp) px = Math.max(6f * dp, W - panelW - 6f * dp);
                float baseOff = 46f * dp; // rTitle top offset in original layout
                float panelH = (isBeautySupported() ? 290f : 258f) * dp;
                float py = foldBtnY + bh + 6f * dp;
                if (py + panelH > H - 6f * dp) {
                    py = foldBtnY - panelH - 6f * dp;
                    if (py < 6f * dp) py = 6f * dp;
                }
                // Shift offsets relative to original (12dp, 46dp)
                float dxOff = px - 12f * dp;
                float dyOff = py - baseOff;
                rTitle.set(12 * dp + dxOff, 46 * dp + dyOff, 132 * dp + dxOff, 94 * dp + dyOff);
                rTarget.set(12 * dp + dxOff, 99 * dp + dyOff, 240 * dp + dxOff, 127 * dp + dyOff);
                rMode.set(12 * dp + dxOff, 132 * dp + dyOff, 124 * dp + dyOff, 159 * dp + dyOff);
                rAuto.set(128 * dp + dxOff, 132 * dp + dyOff, 240 * dp + dxOff, 159 * dp + dyOff);
                rBlastMode.set(12 * dp + dxOff, 164 * dp + dyOff, 124 * dp + dyOff, 191 * dp + dyOff);
                rBoomNow.set(128 * dp + dxOff, 164 * dp + dyOff, 240 * dp + dxOff, 191 * dp + dyOff);
                rDevRnd.set(12 * dp + dxOff, 196 * dp + dyOff, 124 * dp + dyOff, 223 * dp + dyOff);
                rDevCus.set(128 * dp + dxOff, 196 * dp + dyOff, 240 * dp + dxOff, 223 * dp + dyOff);
                rRefresh.set(12 * dp + dxOff, 228 * dp + dyOff, 240 * dp + dxOff, 255 * dp + dyOff);
                if (isBeautySupported()) rBeauty.set(12 * dp + dxOff, 260 * dp + dyOff, 240 * dp + dxOff, 287 * dp + dyOff);
                else rBeauty.set(0, 0, 0, 0);
                layoutRoster();
            } else {
                rTitle.set(12 * dp, 46 * dp, 132 * dp, 94 * dp);
                rTarget.set(12 * dp, 99 * dp, 240 * dp, 127 * dp);
                rMode.set(12 * dp, 132 * dp, 124 * dp, 159 * dp);
                rAuto.set(128 * dp, 132 * dp, 240 * dp, 159 * dp);
                rBlastMode.set(12 * dp, 164 * dp, 124 * dp, 191 * dp);
                rBoomNow.set(128 * dp, 164 * dp, 240 * dp, 191 * dp);
                rDevRnd.set(12 * dp, 196 * dp, 124 * dp, 223 * dp);
                rDevCus.set(128 * dp, 196 * dp, 240 * dp, 223 * dp);
                rFoldBtn.set(0, 0, 0, 0);
                float wPx = getWidth();
                float right = (wPx > 0 ? wPx : 1080 * dp) - 12 * dp;
                rRefresh.set(right - 120 * dp, 40 * dp, right, 68 * dp);
                rBeauty.set(0, 0, 0, 0);
            }
        }

'''
s = s[:i0] + new_ur + s[i1:]

# 4. layoutRoster: place relative to main panel buttons (below rBeauty/rRefresh) instead of top-right
i2 = s.index('        private void layoutRoster() {')
i3 = s.index('        @Override\n        protected void onSizeChanged(')
new_lr = '''        private void layoutRoster() {
            if (!foldExpanded) {
                rRosterBg.set(0, 0, 0, 0); rRosterHdr.set(0, 0, 0, 0);
                rSelfBox.set(0, 0, 0, 0); rClearSel.set(0, 0, 0, 0);
                rPagePrev.set(0, 0, 0, 0); rPageNext.set(0, 0, 0, 0); rPageInfo.set(0, 0, 0, 0);
                for (int i = 0; i < rRowRects.length; i++) rRowRects[i].set(0, 0, 0, 0);
                rRowsTop = 0f; rRowsBottom = 0f;
                return;
            }
            float W = getWidth() > 0 ? getWidth() : 1920f * dp / 3f;
            float H = getHeight() > 0 ? getHeight() : 1080f * dp / 3f;
            float baseBottom = (rBeauty.width() > 0 ? rBeauty.bottom : rRefresh.bottom);
            float left = rTitle.left;
            // put roster toggle button directly under main buttons
            float top = baseBottom + 5f * dp;
            float hdrW = 228f * dp;
            if (top + 34f * dp > H - 6f * dp) {
                // place to the right of panel if bottom is tight
                left = rTitle.right + 6f * dp;
                top = rTitle.top;
                if (left + 300f * dp > W - 6f * dp) left = Math.max(6f * dp, W - 306f * dp);
                hdrW = 300f * dp;
            }
            rRosterHdr.set(left, top, left + hdrW, top + 29f * dp);
            if (!rosterOpen) {
                rSelfBox.set(0, 0, 0, 0); rClearSel.set(0, 0, 0, 0);
                rPagePrev.set(0, 0, 0, 0); rPageNext.set(0, 0, 0, 0); rPageInfo.set(0, 0, 0, 0);
                for (int i = 0; i < rRowRects.length; i++) rRowRects[i].set(0, 0, 0, 0);
                rRosterBg.set(rRosterHdr.left - 3f * dp, rRosterHdr.top - 3f * dp, rRosterHdr.right + 3f * dp, rRosterHdr.bottom + 3f * dp);
                rRowsTop = 0f; rRowsBottom = 0f;
                return;
            }
            float panelW = Math.min(318f * dp, W - left - 12f * dp);
            if (panelW < 240f * dp) panelW = 240f * dp;
            float right = left + panelW;
            if (right > W - 6f * dp) { right = W - 6f * dp; left = right - panelW; }
            rRosterHdr.set(left, rRosterHdr.top, right, rRosterHdr.top + 29f * dp);
            float y = rRosterHdr.bottom + 4f * dp;
            float subH = 24f * dp;
            rSelfBox.set(left + 3f * dp, y, left + 152f * dp, y + subH);
            rClearSel.set(right - 108f * dp, y, right - 3f * dp, y + subH);
            y += subH + 4f * dp;
            rRowsTop = y;
            float rowH = 34f * dp, rowStride = 37f * dp, footH = 28f * dp;
            float maxBottom = H - 8f * dp;
            float avail = maxBottom - footH - 5f * dp - rRowsTop;
            int k = (int) Math.floor(avail / rowStride);
            if (k < 1) k = 1;
            if (k > 6) k = 6;
            rK = k;
            for (int i = 0; i < rRowRects.length; i++) {
                if (i < k) rRowRects[i].set(left + 3f * dp, y + i * rowStride, right - 3f * dp, y + i * rowStride + rowH);
                else rRowRects[i].set(0, 0, 0, 0);
            }
            float rowsBottom = y + (k - 1) * rowStride + rowH;
            rRowsBottom = rowsBottom;
            float fTop = rowsBottom + 5f * dp;
            if (fTop + footH > maxBottom) fTop = maxBottom - footH;
            rPagePrev.set(left + 3f * dp, fTop, left + 82f * dp, fTop + footH - 3f * dp);
            rPageInfo.set(left + 85f * dp, fTop, right - 85f * dp, fTop + footH - 3f * dp);
            rPageNext.set(right - 82f * dp, fTop, right - 3f * dp, fTop + footH - 3f * dp);
            rRosterBg.set(left - 3f * dp, rRosterHdr.top - 3f * dp, right + 3f * dp, fTop + footH);
        }

'''
s = s[:i2] + new_lr + s[i3:]

# 5. onTouchEvent: fold button drag/tap handler at top + block non-fold touches when collapsed in mode 2
old_touch_head = '''        public boolean onTouchEvent(MotionEvent e) {
            updateRects();
            float x = e.getX(), y = e.getY();
            int act = e.getActionMasked();
'''
new_touch_head = '''        public boolean onTouchEvent(MotionEvent e) {
            updateRects();
            float x = e.getX(), y = e.getY();
            int act = e.getActionMasked();

            if (mode == 2) {
                RectF hit = new RectF(rFoldBtn.left - 6f * dp, rFoldBtn.top - 6f * dp, rFoldBtn.right + 6f * dp, rFoldBtn.bottom + 6f * dp);
                if (!fTouchActive && act == MotionEvent.ACTION_DOWN && hit.contains(x, y)) {
                    fTouchActive = true; fDragging = false;
                    fDownX = x; fDownY = y; fStartX = foldBtnX; fStartY = foldBtnY;
                    return true;
                }
                if (fTouchActive) {
                    if (act == MotionEvent.ACTION_MOVE) {
                        float mx = x - fDownX, my = y - fDownY;
                        if (Math.hypot(mx, my) > 8f * dp) fDragging = true;
                        if (fDragging) {
                            foldBtnX = fStartX + mx; foldBtnY = fStartY + my;
                            updateRects();
                            invalidate();
                        }
                        return true;
                    }
                    if (act == MotionEvent.ACTION_UP || act == MotionEvent.ACTION_CANCEL) {
                        boolean wasDrag = fDragging;
                        fTouchActive = false; fDragging = false;
                        if (!wasDrag && act == MotionEvent.ACTION_UP) {
                            foldExpanded = !foldExpanded;
                            if (!foldExpanded) rosterOpen = false;
                        }
                        updateRects();
                        saveFoldPref();
                        invalidate();
                        return true;
                    }
                    return true;
                }
                if (!foldExpanded) return false;
            }
'''
assert old_touch_head in s
s = s.replace(old_touch_head, new_touch_head, 1)

# also guard rRefresh touch when its rect zero: existing `if (rRefresh.contains(x, y))` — RectF(0,0,0,0).contains returns false, safe.
# 6. onDraw: mode == 2 branch draw fold button, only draw panel when foldExpanded
old_draw_block_start = '''                if (mode == 2) {
                    updateRects();
                    // 大红色技能按钮'''
new_draw_block_start = '''                if (mode == 2) {
                    updateRects();
                    drawButton(c, rFoldBtn, foldExpanded ? 0xE6222A30 : 0xD91C2832, foldExpanded ? 0xFFFFB74D : 0xFF80CBC4,
                            foldExpanded ? "收起" : "功能 1.0.8", foldExpanded ? 12f : 11f);
                    if (!foldExpanded) {
                        postInvalidateDelayed(120);
                        return;
                    }
                    // 大红色技能按钮'''
assert old_draw_block_start in s
s = s.replace(old_draw_block_start, new_draw_block_start, 1)

open(DST, 'w', encoding='utf-8').write(s)
print('wrote patched GnsjBridge.java', len(s))
