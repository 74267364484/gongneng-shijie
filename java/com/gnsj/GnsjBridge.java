package com.gnsj;

import android.app.Activity;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.os.Handler;
import android.os.Looper;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;

public class GnsjBridge {
    private static volatile int sMode = 1; // 1 = 菜单版(只画透视), 2 = 清道夫版(透视+左上角技能)
    private static OverlayView sView = null;
    private static Activity sActivity = null;

    // JNI 接口（由 libLITEAPKS.COM.so 导出）
    private static native void nativeSetMode(int mode);
    private static native void nativeOnSize(int w, int h);
    private static native int nativeFillEsp(float[] arr, String[] labels);
    private static native void nativeScavAction(int action);
    private static native String nativeGetBlastLabel();
    private static native String nativeGetBoomNowLabel();
    private static native int nativeToggleBlastMode();
    private static native int nativeGetBlastMode();
    private static native void nativeSetBlastMode(int m);
    private static native boolean nativeIsManualBoomOn();
    private static native void nativeOnlineRefresh();
    private static native int nativeFillRoster(float[] nums, String[] names);
    private static native int nativeGetSelfHp();
    private static native void nativeSelectScavTarget(int netId);
    private static native void nativeClearScavTarget();
    private static native boolean nativeBeautySupported();
    private static native boolean nativeGetBeautyGfxOn();
    private static native String nativeGetBeautyLabel();
    private static native void nativeToggleBeautyGfx();
    private static native void nativeSetBeautyGfxInitial(boolean on);
    private static volatile int sBeautySupported = -1;
    private static boolean isBeautySupported() {
        if (sBeautySupported == -1) {
            boolean b = false;
            try { b = nativeBeautySupported(); } catch (Throwable t) { b = false; }
            sBeautySupported = b ? 1 : 0;
        }
        return sBeautySupported == 1;
    }
    private static native String nativeGetBtnTitle();
    private static native String nativeGetTargetLabel();
    private static native String nativeGetModeLabel();
    private static native String nativeGetAutoLabel();
    private static native int nativeGetDevIdMode();
    private static native String nativeGetCustomDevId();
    private static native void nativeSetDevIdConfig(int mode, String custom);
    private static native String nativeGetDevRndLabel();
    private static native String nativeGetDevCusLabel();

    private static void persistDevCfg(Context ctx) {
        try {
            ctx.getSharedPreferences("gnsj_scav_devid", 0).edit()
                .putInt("mode", nativeGetDevIdMode())
                .putString("custom", nativeGetCustomDevId())
                .apply();
        } catch (Throwable ignored) {}
    }

    public static void start(final Activity act, int mode) {
        sMode = mode;
        sActivity = act;
        try {
            System.loadLibrary("LITEAPKS.COM");
        } catch (Throwable t) {
            t.printStackTrace();
        }
        nativeSetMode(mode);
        if (mode == 2) {
            try {
                android.content.SharedPreferences sp = act.getSharedPreferences("gnsj_scav_devid", 0);
                nativeSetDevIdConfig(sp.getInt("mode", 0), sp.getString("custom", ""));
            } catch (Throwable ignored) {}
        }
        if (mode == 2) {
            try {
                if (isBeautySupported()) {
                    android.content.SharedPreferences bsp = act.getSharedPreferences("gnsj_beauty_gfx", 0);
                    nativeSetBeautyGfxInitial(bsp.getBoolean("on", true));
                }
                try {
                    android.content.SharedPreferences msp = act.getSharedPreferences("gnsj_scav_modes", 0);
                    nativeSetBlastMode(msp.getInt("blast_mode", 0));
                } catch (Throwable ignored) {}
            } catch (Throwable ignored) {}
        }

        final Handler h = new Handler(Looper.getMainLooper());
        h.post(new Runnable() {
            @Override
            public void run() {
                try {
                    if (sView == null) {
                        sView = new OverlayView(act, sMode);
                    }
                    ViewGroup root = (ViewGroup) act.getWindow().getDecorView();
                    // 挂到 android.R.id.content 容器或 decorView 上
                    ViewGroup target = root;
                    View content = act.findViewById(android.R.id.content);
                    if (content instanceof ViewGroup) target = (ViewGroup) content;
                    if (sView.getParent() == null) {
                        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(
                                ViewGroup.LayoutParams.MATCH_PARENT,
                                ViewGroup.LayoutParams.MATCH_PARENT);
                        target.addView(sView, lp);
                    } else {
                        sView.bringToFront();
                    }
                    sView.invalidate();
                } catch (Throwable t) {
                    t.printStackTrace();
                }
                // 每 2 秒自检一次确保 View 仍在最上层（菜单重建/场景切换后依然显示）
                h.postDelayed(this, 2000);
            }
        });
    }

    public static class OverlayView extends View {
        private static final int MAX_ENT = 80;
        private static final int STRIDE = 84;
        private final int mode;
        private final float dp;
        private final float[] buf = new float[8 + MAX_ENT * STRIDE];
        private final String[] labels = new String[MAX_ENT];

        private final Paint pBox = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pLine = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pBone = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pHpBg = new Paint();
        private final Paint pHp = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pText = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pTextBg = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pBtnBg = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pBtnStroke = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pBtnText = new Paint(Paint.ANTI_ALIAS_FLAG);

        private final RectF rTitle = new RectF();
        private final RectF rTarget = new RectF();
        private final RectF rMode = new RectF();
        private final RectF rAuto = new RectF();
        private final RectF rDevRnd = new RectF();
        private final RectF rDevCus = new RectF();
        private final RectF rRefresh = new RectF();
        private final RectF rBeauty = new RectF();
        private final RectF rBlastMode = new RectF();
        private final RectF rBoomNow = new RectF();

        // 玩家 HP/ID 表状态（只读 native 快照，翻页在本地即时完成）
        private static final int R_STRIDE = 10;
        private static final int R_MAX = 64;
        private final float[] rBuf = new float[R_MAX * R_STRIDE];
        private final String[] rNames = new String[R_MAX];
        private int rCount = 0;
        private int rSelfHp = -1;
        private long rLastFetch = 0L;
        private boolean rosterOpen = false;
        private boolean foldExpanded = false;
        private float panelX = -1f, panelY = -1f;
        private float rRowStride = 50f;
        private boolean fTouchActive = false, fDragging = false;
        private float fDownX = 0f, fDownY = 0f, fStartPX = 0f, fStartPY = 0f;
        private final RectF rFoldBtn = new RectF();
        private final RectF rMainBg = new RectF();
        private final RectF rListTitle = new RectF();
        private int rPage = 0;
        private int rK = 6;
        private float rRowsTop = 0f, rRowsBottom = 0f;
        private float rowDownX = -1f, rowDownY = -1f;
        private final RectF rRosterBg = new RectF();
        private final RectF rRosterHdr = new RectF();
        private final RectF rSelfBox = new RectF();
        private final RectF rClearSel = new RectF();
        private final RectF rPagePrev = new RectF();
        private final RectF rPageNext = new RectF();
        private final RectF rPageInfo = new RectF();
        private final RectF[] rRowRects = new RectF[] {
            new RectF(), new RectF(), new RectF(), new RectF(),
            new RectF(), new RectF(), new RectF(), new RectF()
        };
        private final RectF rTmp = new RectF();

        public OverlayView(Context ctx, int m) {
            super(ctx);
            mode = m;
            dp = getResources().getDisplayMetrics().density;
            setWillNotDraw(false);
            setFocusable(false);
            setClickable(false);
            setBackgroundColor(Color.TRANSPARENT);

            pBox.setStyle(Paint.Style.STROKE);
            pBox.setStrokeWidth(1.6f * dp);

            pLine.setStyle(Paint.Style.STROKE);
            pLine.setStrokeWidth(1.1f * dp);

            pBone.setStyle(Paint.Style.STROKE);
            pBone.setStrokeWidth(1.5f * dp);
            pBone.setColor(0xE6FFFFFF);

            pHpBg.setStyle(Paint.Style.FILL);
            pHpBg.setColor(0x99000000);

            pHp.setStyle(Paint.Style.FILL);

            pText.setStyle(Paint.Style.FILL);
            pText.setTextSize(10.5f * dp);
            pText.setFakeBoldText(true);

            pTextBg.setStyle(Paint.Style.FILL);
            pTextBg.setColor(0x88000000);

            pBtnStroke.setStyle(Paint.Style.STROKE);
            pBtnStroke.setStrokeWidth(1.6f * dp);

            pBtnText.setStyle(Paint.Style.FILL);
            pBtnText.setColor(Color.WHITE);
            pBtnText.setFakeBoldText(true);
            pBtnText.setTextAlign(Paint.Align.CENTER);

            updateRects();
            try {
                android.content.SharedPreferences fp = ctx.getSharedPreferences("gnsj_fold_pos_v1081", 0);
                panelX = fp.getFloat("px", -1f);
                panelY = fp.getFloat("py", -1f);
            } catch (Throwable ignored) {}
            foldExpanded = false;
            rosterOpen = false;
            updateRects();
        }

        private void saveFoldPos() {
            try {
                getContext().getSharedPreferences("gnsj_fold_pos_v1081", 0).edit()
                    .putFloat("px", panelX).putFloat("py", panelY).apply();
            } catch (Throwable ignored) {}
        }

        private void zeroPanels() {
            rTitle.set(0,0,0,0); rTarget.set(0,0,0,0); rMode.set(0,0,0,0); rAuto.set(0,0,0,0);
            rBlastMode.set(0,0,0,0); rBoomNow.set(0,0,0,0); rDevRnd.set(0,0,0,0); rDevCus.set(0,0,0,0);
            rRefresh.set(0,0,0,0); rBeauty.set(0,0,0,0);
            rMainBg.set(0,0,0,0);
            rRosterBg.set(0,0,0,0); rRosterHdr.set(0,0,0,0); rListTitle.set(0,0,0,0);
            rSelfBox.set(0,0,0,0); rClearSel.set(0,0,0,0);
            rPagePrev.set(0,0,0,0); rPageNext.set(0,0,0,0); rPageInfo.set(0,0,0,0);
            for (int i = 0; i < rRowRects.length; i++) rRowRects[i].set(0,0,0,0);
            rRowsTop = 0f; rRowsBottom = 0f;
        }

        private void updateRects() {
            if (mode != 2) {
                rFoldBtn.set(0,0,0,0); rMainBg.set(0,0,0,0); rListTitle.set(0,0,0,0);
                rTitle.set(12*dp, 46*dp, 132*dp, 94*dp);
                rTarget.set(12*dp, 99*dp, 240*dp, 127*dp);
                rMode.set(12*dp, 132*dp, 124*dp, 159*dp);
                rAuto.set(128*dp, 132*dp, 240*dp, 159*dp);
                rBlastMode.set(12*dp, 164*dp, 124*dp, 191*dp);
                rBoomNow.set(128*dp, 164*dp, 240*dp, 191*dp);
                rDevRnd.set(12*dp, 196*dp, 124*dp, 223*dp);
                rDevCus.set(128*dp, 196*dp, 240*dp, 223*dp);
                rRefresh.set(12*dp, 228*dp, 240*dp, 255*dp);
                rBeauty.set(0,0,0,0);
                float wPx = getWidth();
                float right = (wPx > 0 ? wPx : 1080*dp) - 12*dp;
                rRefresh.set(right - 120*dp, 40*dp, right, 68*dp);
                return;
            }
            float W = getWidth() > 0 ? getWidth() : 1920f;
            float H = getHeight() > 0 ? getHeight() : 1080f;
            float PW = 268f * dp;
            if (panelX < 0f || panelY < 0f) {
                panelX = 12f * dp;
                panelY = Math.max(8f*dp, H * 0.25f);
            }
            zeroPanels();
            if (!foldExpanded) {
                float cw = 132f * dp, ch = 42f * dp;
                float px = panelX;
                float py = panelY;
                if (px < 6f*dp) px = 6f*dp;
                if (px > W - cw - 6f*dp) px = Math.max(6f*dp, W - cw - 6f*dp);
                if (py < 6f*dp) py = 6f*dp;
                if (py > H - ch - 6f*dp) py = Math.max(6f*dp, H - ch - 6f*dp);
                rFoldBtn.set(px, py, px + cw, py + ch);
                return;
            }
            // Two-pass exact layout: pass 0 measures real panel height, pass 1 places fully inside screen
            float colW = 130f * dp;
            float rgt = 0f;
            for (int pass = 0; pass < 2; pass++) {
                float left = panelX;
                float top = panelY;
                if (pass == 1) {
                    float realH = rMainBg.height() + 4f*dp;
                    if (top + realH > H - 6f*dp) top = Math.max(6f*dp, H - realH - 6f*dp);
                    if (left + PW > W - 6f*dp) left = Math.max(6f*dp, W - PW - 6f*dp);
                    if (left < 6f*dp) left = 6f*dp;
                    if (top < 6f*dp) top = 6f*dp;
                } else {
                    top = 0f; left = 0f;
                }
                rFoldBtn.set(left, top, left + PW, top + 44f*dp);
                rgt = left + PW;
                float rcolL = rgt - colW;
                float y = top + 50f*dp;
                rTitle.set(left, y, rgt, y + 42f*dp);
                y += 48f*dp;
                rTarget.set(left, y, rgt, y + 38f*dp);
                y += 44f*dp;
                rMode.set(left, y, left + colW, y + 38f*dp);
                rAuto.set(rcolL, y, rgt, y + 38f*dp);
                y += 44f*dp;
                rBlastMode.set(left, y, left + colW, y + 38f*dp);
                rBoomNow.set(rcolL, y, rgt, y + 38f*dp);
                y += 44f*dp;
                rDevRnd.set(left, y, left + colW, y + 38f*dp);
                rDevCus.set(rcolL, y, rgt, y + 38f*dp);
                y += 44f*dp;
                if (isBeautySupported()) {
                    rRefresh.set(left, y, left + colW, y + 38f*dp);
                    rBeauty.set(rcolL, y, rgt, y + 38f*dp);
                } else {
                    rRefresh.set(left, y, rgt, y + 38f*dp);
                    rBeauty.set(0,0,0,0);
                }
                y += 44f*dp;
                rRosterHdr.set(left, y, rgt, y + 38f*dp);
                rMainBg.set(left - 4f*dp, top - 4f*dp, rgt + 4f*dp, y + 42f*dp);
            }
            panelX = rFoldBtn.left;
            panelY = rFoldBtn.top;
            layoutRoster();
        }

        private void layoutRoster() {
            if (!foldExpanded || !rosterOpen) {
                rRosterBg.set(0,0,0,0); rListTitle.set(0,0,0,0);
                rSelfBox.set(0,0,0,0); rClearSel.set(0,0,0,0);
                rPagePrev.set(0,0,0,0); rPageNext.set(0,0,0,0); rPageInfo.set(0,0,0,0);
                for (int i = 0; i < rRowRects.length; i++) rRowRects[i].set(0,0,0,0);
                rRowsTop = 0f; rRowsBottom = 0f;
                return;
            }
            float W = getWidth() > 0 ? getWidth() : 1920f;
            float H = getHeight() > 0 ? getHeight() : 1080f;
            float panelW = Math.min(360f * dp, W - 16f*dp);
            // place to the right of main panel if fits without overlap, else at right side as top modal
            float left = rFoldBtn.right + 12f * dp;
            if (left + panelW > W - 8f*dp) {
                left = Math.max(8f*dp, W - panelW - 10f*dp);
            }
            float top = 8f * dp;
            float rhdr = 42f * dp;
            rListTitle.set(left, top, left + panelW, top + rhdr);

            float y = top + rhdr + 8f*dp;
            float subH = 34f * dp;
            rSelfBox.set(left + 6f*dp, y, left + panelW*0.52f - 4f*dp, y + subH);
            rClearSel.set(left + panelW*0.52f + 2f*dp, y, left + panelW - 6f*dp, y + subH);
            y += subH + 8f*dp;
            rRowsTop = y;

            rRowStride = 52f * dp;   // big rows! (row height 47dp, step 52dp)
            float rowH = 47f * dp;
            float footH = 38f * dp;
            float maxBottom = H - 8f * dp;
            float avail = maxBottom - footH - 8f*dp - rRowsTop;
            int k = (int) Math.floor(avail / rRowStride);
            if (k < 1) k = 1;
            if (k > 4) k = 4;        // max 4 large readable rows per page
            rK = k;
            for (int i = 0; i < rRowRects.length; i++) {
                if (i < k) rRowRects[i].set(left + 4f*dp, y + i*rRowStride, left + panelW - 4f*dp, y + i*rRowStride + rowH);
                else rRowRects[i].set(0,0,0,0);
            }
            float rowsBottom = y + (k - 1)*rRowStride + rowH;
            rRowsBottom = rowsBottom;
            float fTop = rowsBottom + 8f*dp;
            rPagePrev.set(left + 6f*dp, fTop, left + 108f*dp, fTop + footH);
            rPageInfo.set(left + 114f*dp, fTop, left + panelW - 114f*dp, fTop + footH);
            rPageNext.set(left + panelW - 108f*dp, fTop, left + panelW - 6f*dp, fTop + footH);
            rRosterBg.set(left - 3f*dp, top - 3f*dp, left + panelW + 3f*dp, fTop + footH + 5f*dp);
        }

        @Override
        protected void onSizeChanged(int w, int h, int oldw, int oldh) {
            super.onSizeChanged(w, h, oldw, oldh);
            try { nativeOnSize(w, h); } catch (Throwable ignored) {}
        }

        @Override
        public boolean onTouchEvent(MotionEvent e) {
            updateRects();
            float x = e.getX(), y = e.getY();
            int act = e.getActionMasked();

            if (mode == 2) {
                // A. handle press/drag on top collapse bar or collapsed pill (highest priority, never overlapped)
                if (fTouchActive) {
                    if (act == MotionEvent.ACTION_MOVE) {
                        float mx = x - fDownX, my = y - fDownY;
                        if (Math.hypot(mx, my) > 13f * dp) fDragging = true;
                        if (fDragging) {
                            panelX = fStartPX + mx;
                            panelY = fStartPY + my;
                            updateRects();
                            invalidate();
                        }
                        return true;
                    }
                    if (act == MotionEvent.ACTION_UP || act == MotionEvent.ACTION_CANCEL) {
                        boolean doClick = (act == MotionEvent.ACTION_UP && !fDragging);
                        fTouchActive = false;
                        fDragging = false;
                        if (doClick) {
                            foldExpanded = !foldExpanded;
                            if (!foldExpanded) rosterOpen = false;
                            updateRects();
                            panelX = rFoldBtn.left;
                            panelY = rFoldBtn.top;
                            saveFoldPos();
                        } else {
                            panelX = rFoldBtn.left;
                            panelY = rFoldBtn.top;
                            saveFoldPos();
                        }
                        invalidate();
                        return true;
                    }
                    return true;
                }
                if (act == MotionEvent.ACTION_DOWN && rFoldBtn.contains(x, y)) {
                    fTouchActive = true; fDragging = false;
                    fDownX = x; fDownY = y;
                    fStartPX = rFoldBtn.left; fStartPY = rFoldBtn.top;
                    return true;
                }
                if (!foldExpanded) {
                    // collapsed: 100% pass-through outside the single pill button
                    return false;
                }

                // B. roster list modal if open (drawn on top, large close bar rListTitle)
                if (rosterOpen && rRosterBg.contains(x, y)) {
                    if (act == MotionEvent.ACTION_DOWN) {
                        if (rListTitle.contains(x, y)) {
                            rosterOpen = false; updateRects(); invalidate(); return true;
                        }
                        if (rClearSel.contains(x, y)) {
                            try { nativeClearScavTarget(); } catch (Throwable ignored) {}
                            invalidate(); return true;
                        }
                        if (rPagePrev.contains(x, y)) { if (rPage > 0) rPage--; invalidate(); return true; }
                        if (rPageNext.contains(x, y)) { if (rPage < totalPages() - 1) rPage++; invalidate(); return true; }
                        if (rPageInfo.contains(x, y)) { jumpToSelectedPage(); invalidate(); return true; }
                        if (y >= rRowsTop && y <= rRowsBottom) { rowDownX = x; rowDownY = y; return true; }
                        return true;
                    }
                    if (rowDownY >= 0f && (act == MotionEvent.ACTION_UP || act == MotionEvent.ACTION_CANCEL)) {
                        if (act == MotionEvent.ACTION_UP) {
                            float dx = x - rowDownX, dy = y - rowDownY;
                            int pages = totalPages();
                            if (Math.abs(dy) > 32f * dp && Math.abs(dy) > Math.abs(dx)) {
                                if (dy < 0f && rPage < pages - 1) rPage++;
                                else if (dy > 0f && rPage > 0) rPage--;
                            } else if (Math.hypot(dx, dy) < 20f * dp) {
                                int idx = (int) Math.floor((rowDownY - rRowsTop) / rRowStride);
                                int gi = rPage * Math.max(1, rK) + idx;
                                if (idx >= 0 && idx < rK && gi >= 0 && gi < rCount) {
                                    int nid = (int) rBuf[gi * R_STRIDE];
                                    if (nid > 0) { try { nativeSelectScavTarget(nid); } catch (Throwable ignored) {} }
                                }
                            }
                        }
                        rowDownX = -1f; rowDownY = -1f;
                        invalidate();
                    }
                    return true;
                }

                // C. main panel interior
                if (rMainBg.contains(x, y)) {
                    if (act == MotionEvent.ACTION_DOWN) {
                        try {
                            if (rTitle.contains(x, y)) { nativeScavAction(1); return true; }
                            if (rTarget.contains(x, y)) { nativeScavAction(2); return true; }
                            if (rMode.contains(x, y)) { nativeScavAction(3); return true; }
                            if (rAuto.contains(x, y)) { nativeScavAction(4); return true; }
                            if (rBlastMode.contains(x, y)) {
                                int m = nativeToggleBlastMode();
                                try { getContext().getSharedPreferences("gnsj_scav_modes", 0).edit().putInt("blast_mode", m).apply(); } catch (Throwable ignored) {}
                                invalidate(); return true;
                            }
                            if (rBoomNow.contains(x, y)) { nativeScavAction(8); invalidate(); return true; }
                            if (rDevRnd.contains(x, y)) { nativeScavAction(5); invalidate(); persistDevCfg(getContext()); return true; }
                            if (rDevCus.contains(x, y)) { showCustomDevDialog(); return true; }
                            if (rRefresh.contains(x, y)) {
                                try { nativeOnlineRefresh(); android.widget.Toast.makeText(getContext(), "正在解封并刷新联机…", android.widget.Toast.LENGTH_SHORT).show(); } catch (Throwable ignored) {}
                                return true;
                            }
                            if (rBeauty.width() > 0 && rBeauty.contains(x, y)) {
                                try {
                                    nativeToggleBeautyGfx();
                                    boolean bOn = nativeGetBeautyGfxOn();
                                    getContext().getSharedPreferences("gnsj_beauty_gfx", 0).edit().putBoolean("on", bOn).apply();
                                    android.widget.Toast.makeText(getContext(), bOn ? "写实光影已开启" : "写实光影已关闭", android.widget.Toast.LENGTH_SHORT).show();
                                } catch (Throwable ignored) {}
                                invalidate(); return true;
                            }
                            if (rRosterHdr.contains(x, y)) {
                                rosterOpen = !rosterOpen;
                                rowDownX = -1f; rowDownY = -1f;
                                updateRects(); invalidate(); return true;
                            }
                        } catch (Throwable ignored) {}
                    }
                    return true;
                }

                // D. tapped outside panel & roster -> collapse cleanly and consume this touch so game doesn't mis-trigger
                if (act == MotionEvent.ACTION_DOWN) {
                    foldExpanded = false; rosterOpen = false; rowDownY = -1f;
                    updateRects();
                    panelX = rFoldBtn.left; panelY = rFoldBtn.top;
                    saveFoldPos(); invalidate();
                    return true;
                }
                return false;
            }

            // 光影美化开关（仅美化包 nativeBeautySupported()=true 时出现）
            if (rBeauty.width() > 0 && rBeauty.contains(x, y)) {
                if (act == MotionEvent.ACTION_DOWN) {
                    try {
                        nativeToggleBeautyGfx();
                        boolean bOn = nativeGetBeautyGfxOn();
                        getContext().getSharedPreferences("gnsj_beauty_gfx", 0).edit().putBoolean("on", bOn).apply();
                        android.widget.Toast.makeText(getContext(),
                            bOn ? "光影美化已开启（暖阳/阴影增强/各向异性过滤）" : "光影美化已关闭（已恢复原版光照参数）",
                            android.widget.Toast.LENGTH_SHORT).show();
                    } catch (Throwable ignored) {}
                    postInvalidate();
                }
                return true;
            }

            // 解封刷新按钮两种模式都可点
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
            if (mode != 2) return false;

            // 右侧玩家 HP/ID 表面板：所有触摸全部吞掉，不穿透到游戏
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
                                // 上下滑动翻页：向上滑 -> 下一页，向下滑 -> 上一页
                                if (dy < 0f && rPage < pages - 1) rPage++;
                                else if (dy > 0f && rPage > 0) rPage--;
                            } else if (Math.hypot(dx, dy) < 18f * dp) {
                                // 轻点某一行：按 netId 勾选/取消勾选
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

            if (act != MotionEvent.ACTION_DOWN) {
                // 在按钮区域内的后续事件吞掉，避免触发游戏
                return rTitle.contains(x, y) || rTarget.contains(x, y)
                        || rMode.contains(x, y) || rAuto.contains(x, y)
                        || rDevRnd.contains(x, y) || rDevCus.contains(x, y)
                        || rBlastMode.contains(x, y) || rBoomNow.contains(x, y);
            }
            try {
                if (rTitle.contains(x, y)) { nativeScavAction(1); return true; }
                if (rTarget.contains(x, y)) { nativeScavAction(2); return true; }
                if (rMode.contains(x, y)) { nativeScavAction(3); return true; }
                if (rAuto.contains(x, y)) { nativeScavAction(4); return true; }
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
            return false;
        }

        private int totalPages() {
            int k = Math.max(1, rK);
            return Math.max(1, (rCount + k - 1) / k);
        }

        private void jumpToSelectedPage() {
            for (int i = 0; i < rCount && i < R_MAX; i++) {
                if ((int) rBuf[i * R_STRIDE + 6] != 0) {
                    rPage = i / Math.max(1, rK);
                    return;
                }
            }
            try {
                android.widget.Toast.makeText(getContext(), "当前未勾选玩家，点任意一行即可勾选", android.widget.Toast.LENGTH_SHORT).show();
            } catch (Throwable ignored) {}
        }

        private void showCustomDevDialog() {
            try {
                Activity act = sActivity != null ? sActivity : (getContext() instanceof Activity ? (Activity) getContext() : null);
                if (act == null) return;
                act.runOnUiThread(new Runnable() {
                    @Override public void run() {
                        try {
                            final Activity a = sActivity;
                            final android.widget.EditText et = new android.widget.EditText(a);
                            String cur = nativeGetCustomDevId();
                            if (cur == null) cur = "";
                            et.setText(cur);
                            et.setSingleLine(true);
                            et.setHint("假 deviceID 字符串");
                            android.app.AlertDialog.Builder b = new android.app.AlertDialog.Builder(a);
                            b.setTitle("自定义假设备 ID");
                            b.setMessage("输入非空字符串后点“保存启用”即生效（首次上报给服务端时替换）。点“恢复真实”关闭伪装。");
                            b.setView(et);
                            b.setPositiveButton("保存启用", new android.content.DialogInterface.OnClickListener() {
                                @Override public void onClick(android.content.DialogInterface d, int which) {
                                    try {
                                        String s = et.getText() != null ? et.getText().toString().trim() : "";
                                        nativeSetDevIdConfig(s.length() > 0 ? 2 : 0, s);
                                        persistDevCfg(a);
                                    } catch (Throwable ignored) {}
                                }
                            });
                            b.setNeutralButton("恢复真实", new android.content.DialogInterface.OnClickListener() {
                                @Override public void onClick(android.content.DialogInterface d, int which) {
                                    try {
                                        nativeSetDevIdConfig(0, "");
                                        persistDevCfg(a);
                                    } catch (Throwable ignored) {}
                                }
                            });
                            b.setNegativeButton("取消", null);
                            b.show();
                        } catch (Throwable t) { t.printStackTrace(); }
                    }
                });
            } catch (Throwable ignored) {}
        }

        private String fitText(String s, float maxW) {
            if (s == null) s = "";
            if (pBtnText.measureText(s) <= maxW) return s;
            while (s.length() > 1 && pBtnText.measureText(s + "…") > maxW) {
                s = s.substring(0, s.length() - 1);
            }
            return s + "…";
        }

        private void drawCentered(Canvas c, RectF r, String s, float textSizeDp) {
            pBtnText.setTextSize(textSizeDp * dp);
            pBtnText.setTextAlign(Paint.Align.CENTER);
            s = fitText(s, r.width() - 10f * dp);
            float ty = r.centerY() - (pBtnText.descent() + pBtnText.ascent()) / 2f;
            c.drawText(s, r.centerX(), ty, pBtnText);
        }

        private void drawButton(Canvas c, RectF r, int bgColor, int strokeColor, String text, float ts) {
            pBtnBg.setColor(bgColor);
            c.drawRoundRect(r, 8 * dp, 8 * dp, pBtnBg);
            pBtnStroke.setColor(strokeColor);
            c.drawRoundRect(r, 8 * dp, 8 * dp, pBtnStroke);
            drawCentered(c, r, text, ts);
        }

        @Override
        protected void onDraw(Canvas c) {
            super.onDraw(c);
            try {
                int w = getWidth(), h = getHeight();
                if (w <= 0 || h <= 0) { postInvalidateDelayed(50); return; }
                nativeOnSize(w, h);

                int n = nativeFillEsp(buf, labels);
                if (mode != 2 && n > 0) {
                    int flags = (int) buf[1];
                    float cxScreen = w * 0.5f;
                    float cxAim = (w % 2 == 0) ? w * 0.5f : (w - 1) * 0.5f;
                    // 自瞄范围圈（bit4）
                    if ((flags & 16) != 0) {
                        pLine.setColor(0x66FFFFFF);
                        pLine.setStrokeWidth(1.0f * dp);
                        c.drawCircle(cxAim, h * 0.5f, buf[2], pLine);
                    }

                    for (int i = 0; i < n && i < MAX_ENT; i++) {
                        int b = 8 + i * STRIDE;
                        int type = (int) buf[b];
                        float hx = buf[b + 1], hy = buf[b + 2];
                        float fx = buf[b + 3], fy = buf[b + 4];
                        float hpRatio = buf[b + 5];

                        int col;
                        if (type == 1) col = 0xFFFF3B30;      // 敌人红
                        else if (type == 2) col = 0xFF34C759; // 队友绿
                        else if (type == 3) col = 0xFFFF9500; // NPC 橙
                        else col = 0xFF32ADE6;               // 载具蓝青

                        float boxH = fy - hy;
                        if (boxH < 8f) boxH = 14f;
                        float boxW = boxH * (type == 4 ? 1.35f : 0.55f);
                        float left = hx - boxW * 0.5f, top = hy - 3f * dp, right = hx + boxW * 0.5f, bottom = fy;

                        // 连线
                        if ((flags & 1) != 0) {
                            pLine.setColor(col);
                            pLine.setStrokeWidth(1.0f * dp);
                            c.drawLine(cxScreen, h, hx, fy, pLine);
                        }

                        // 方框
                        pBox.setColor(col);
                        rTmp.set(left, top, right, bottom);
                        c.drawRect(rTmp, pBox);

                        // 血条（bit2）
                        if ((flags & 4) != 0) {
                            float bx = left - 4.5f * dp;
                            float rHp = hpRatio;
                            if (rHp < 0f) rHp = 0f; if (rHp > 1f) rHp = 1f;
                            c.drawRect(bx - 1.5f * dp, top, bx, bottom, pHpBg);
                            int hc = Color.rgb((int) (255 * (1f - rHp)), (int) (220 * rHp), 40);
                            pHp.setColor(hc);
                            c.drawRect(bx - 1.5f * dp, bottom - (bottom - top) * rHp, bx, bottom, pHp);
                        }

                        // 骨骼（bit1）
                        if ((flags & 2) != 0) {
                            int segN = (int) buf[b + 11];
                            if (segN > 16) segN = 16;
                            pBone.setColor(type == 3 ? 0xCCFFE0B2 : 0xE6FFFFFF);
                            for (int k = 0; k < segN; k++) {
                                int si = b + 12 + k * 4;
                                float x1 = buf[si], y1 = buf[si + 1], x2 = buf[si + 2], y2 = buf[si + 3];
                                if (x1 != 0f || y1 != 0f) c.drawLine(x1, y1, x2, y2, pBone);
                            }
                        }

                        // 朝向线（bit3）
                        if ((flags & 8) != 0) {
                            float dx = buf[b + 7], dy = buf[b + 8];
                            pLine.setColor(0xFFFFEB3B);
                            pLine.setStrokeWidth(1.6f * dp);
                            c.drawLine(buf[b + 9], buf[b + 10], dx, dy, pLine);
                        }

                        // 文字标签
                        String lb = labels[i];
                        if (lb != null && lb.length() > 0) {
                            pText.setColor(col);
                            float tw = pText.measureText(lb);
                            c.drawRect(left, top - 15f * dp, left + tw + 4f * dp, top - 1f * dp, pTextBg);
                            c.drawText(lb, left + 2f * dp, top - 4f * dp, pText);
                        }
                    }
                }

                if (mode == 2) {
                    updateRects();
                    if (!foldExpanded) {
                        drawButton(c, rFoldBtn, 0xE6142028, 0xFF80CBC4, "功能菜单 1.0.8", 14f);
                        postInvalidateDelayed(120);
                        return;
                    }
                    // main panel background card
                    pBtnBg.setColor(0xD90D141B);
                    c.drawRoundRect(rMainBg, 10f * dp, 10f * dp, pBtnBg);
                    // top collapse bar drawn LAST so nothing can ever cover it
                    String title = nativeGetBtnTitle();
                    drawButton(c, rTitle, 0xE6A81E26, 0xFFFF6E6E, title == null ? "抹杀" : title, 16f);
                    drawButton(c, rTarget, 0xE618242C, 0xFFFFB74D, nativeGetTargetLabel(), 12f);
                    drawButton(c, rMode, 0xE618242C, 0xFF90A4AE, nativeGetModeLabel(), 11.5f);
                    drawButton(c, rAuto, 0xE618242C, 0xFF90A4AE, nativeGetAutoLabel(), 11.5f);
                    int bm = 0;
                    try { bm = nativeGetBlastMode(); } catch (Throwable ignored) {}
                    drawButton(c, rBlastMode, bm == 1 ? 0xE6581E1A : 0xE618242C, bm == 1 ? 0xFFFF7043 : 0xFF90A4AE, nativeGetBlastLabel(), 11.5f);
                    boolean mbOn = false;
                    try { mbOn = nativeIsManualBoomOn(); } catch (Throwable ignored) {}
                    drawButton(c, rBoomNow, mbOn ? 0xE6A83C00 : 0xE63A2814, 0xFFFFB74D, nativeGetBoomNowLabel(), 12f);
                    drawButton(c, rDevRnd, 0xE618242C, 0xFF78909C, nativeGetDevRndLabel(), 11.5f);
                    drawButton(c, rDevCus, 0xE618242C, 0xFF90CAF9, nativeGetDevCusLabel(), 11.5f);
                    drawButton(c, rRefresh, 0xE618242C, 0xFF78909C, "解封刷新", 11.5f);
                    if (rBeauty.width() > 0) {
                        boolean bOn = true;
                        try { bOn = nativeGetBeautyGfxOn(); } catch (Throwable ignored) {}
                        drawButton(c, rBeauty, bOn ? 0xE61B2A30 : 0xE618242C, bOn ? 0xFFB0BEC5 : 0xFF607D8B, bOn ? "光影:开" : "光影:关", 11.5f);
                    }
                    drawButton(c, rRosterHdr, 0xE6223242, rosterOpen ? 0xFFFFB74D : 0xFF78909C,
                            rosterOpen ? "关闭玩家列表" : "打开玩家列表", 12.5f);
                    if (rosterOpen) drawRosterPanel(c);
                    // draw fold bar last (on top of everything)
                    drawButton(c, rFoldBtn, 0xF03B2A14, 0xFFFFB74D, "收起面板（点我或拖动）", 14f);
                } else {
                    updateRects();
                    drawButton(c, rRefresh, 0xD9182830, 0xFF78909C, "解封/刷新联机", 10.5f);
                }
            } catch (Throwable ignored) {}
            postInvalidateDelayed(30);
        }

        private String dirStr(float bear) {
            float a = Math.abs(bear);
            if (a < 12f) return "正前";
            if (a > 168f) return "正后";
            return (bear > 0f ? "右" : "左") + Math.round(a) + "°";
        }

        private void drawRosterPanel(Canvas c) {
            long nowT = System.currentTimeMillis();
            if (nowT - rLastFetch >= 120 || rLastFetch == 0) {
                rLastFetch = nowT;
                try {
                    rCount = nativeFillRoster(rBuf, rNames);
                    rSelfHp = nativeGetSelfHp();
                } catch (Throwable ignored) {}
            }
            int pages = totalPages();
            if (rPage < 0) rPage = 0;
            if (rPage >= pages) rPage = pages - 1;

            boolean anySel = false;
            for (int i = 0; i < rCount && i < R_MAX; i++) {
                if ((int) rBuf[i * R_STRIDE + 6] != 0) { anySel = true; break; }
            }

            pBtnBg.setColor(0xF20B1218);
            c.drawRoundRect(rRosterBg, 10 * dp, 10 * dp, pBtnBg);
            pBtnStroke.setColor(anySel ? 0xFFFFA726 : 0xFF78909C);
            pBtnStroke.setStrokeWidth(2f * dp);
            c.drawRoundRect(rRosterBg, 10 * dp, 10 * dp, pBtnStroke);

            drawButton(c, rListTitle, 0xF03B2A14, 0xFFFFB74D,
                    "关闭列表（点我收起，共" + rCount + "人）", 14f);
            drawButton(c, rSelfBox, 0xCC14281E, 0xFF66BB6A, "自己HP:" + (rSelfHp < 0 ? "--" : rSelfHp), 12.5f);
            drawButton(c, rClearSel, 0xCC3A1A1E, 0xFFFF8A80, "清空勾选", 12f);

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
                float dy = rBuf[b + 8];
                RectF rr = rRowRects[i];
                if (rr.width() <= 0) continue;

                pBtnBg.setColor(sel ? 0xEE4A3212 : 0xE618242E);
                c.drawRoundRect(rr, 6 * dp, 6 * dp, pBtnBg);
                pBtnStroke.setColor(sel ? 0xFFFFB74D : 0xFF546E7A);
                pBtnStroke.setStrokeWidth((sel ? 2.4f : 1.4f) * dp);
                c.drawRoundRect(rr, 6 * dp, 6 * dp, pBtnStroke);

                float leftTx = rr.left + 10f * dp;
                float wRow = rr.width() - 20f * dp;
                float line1C = rr.top + 14f * dp;
                float line2C = rr.top + 33f * dp;

                // Line 1: check circle + name + netId (large 13f/11.5f)
                pBtnText.setTextAlign(Paint.Align.LEFT);
                pBtnText.setTextSize(13.5f * dp);
                pBtnText.setFakeBoldText(true);
                pBtnText.setColor(sel ? 0xFFFFD54F : 0xFFFFFFFF);
                String prefix = sel ? "[√] " : "";
                c.drawText(prefix, leftTx, line1C, pBtnText);
                float xAfterSel = leftTx + pBtnText.measureText(prefix) + 2f * dp;

                pBtnText.setTextSize(13f * dp);
                pBtnText.setColor(team == 1 ? 0xFF81C784 : 0xFFFFEBEE);
                String nm = rNames[gi] == null ? "" : rNames[gi];
                String shownNm = fitText(nm, wRow * 0.45f);
                float ty1 = line1C - (pBtnText.descent() + pBtnText.ascent()) * 0.5f;
                c.drawText(shownNm, xAfterSel, ty1, pBtnText);
                float nx = xAfterSel + pBtnText.measureText(shownNm) + 4f * dp;
                pBtnText.setTextSize(11.5f * dp);
                pBtnText.setColor(0xFF80DEEA);
                float ty1b = line1C - (pBtnText.descent() + pBtnText.ascent()) * 0.5f;
                c.drawText("#" + nid, nx, ty1b, pBtnText);

                // Right side of line 1: distance + direction (12f)
                pBtnText.setTextAlign(Paint.Align.RIGHT);
                pBtnText.setTextSize(12.5f * dp);
                pBtnText.setColor(0xFFFFE082);
                String locTxt = Math.round(dist) + "m " + dirStr(bear);
                c.drawText(locTxt, rr.right - 8f * dp, ty1b, pBtnText);

                // Line 2: HP bar + HP text + status tag (11.5f large) + team/dy on right
                boolean fakeShown = suspectedLock && ((rBuf[b + 2] > 0.5f) || hp <= 0);
                int hpCol = dead ? 0xFFBDBDBD : (fakeShown ? 0xFFFF8A65 : (hp > 60 ? 0xFF34C759 : (hp > 25 ? 0xFFFFB300 : 0xFFFF3B30)));
                float ratio = dead ? 0f : (fakeShown ? 0.35f : Math.max(0f, Math.min(1f, hp / 100f)));
                float barL = leftTx, barR = leftTx + 62f * dp;
                float barT = line2C - 6f * dp, barB = line2C + 6f * dp;
                c.drawRect(barL, barT, barR, barB, pHpBg);
                if (ratio > 0f) {
                    pHp.setColor(hpCol);
                    c.drawRect(barL, barT, barL + (barR - barL) * ratio, barB, pHp);
                }
                pBtnText.setTextAlign(Paint.Align.LEFT);
                pBtnText.setTextSize(11.5f * dp);
                pBtnText.setColor(hpCol);
                String hpTxt = dead ? "阵亡" : (fakeShown ? "假死" : ("HP " + hp));
                float ty2 = line2C - (pBtnText.descent() + pBtnText.ascent()) * 0.5f;
                float hpTxX = barR + 8f * dp;
                c.drawText(hpTxt, hpTxX, ty2, pBtnText);
                float stX = hpTxX + pBtnText.measureText(hpTxt) + 6f * dp;
                String tagTxt = null;
                int tagCol = 0xFFFFFFFF;
                if ((st & 2) != 0) { tagTxt = sel ? "推炸·选" : "推炸"; tagCol = 0xFFFF7043; }
                else if ((st & 1) != 0) { tagTxt = sel ? "打击·选" : "打击"; tagCol = 0xFFFFF176; }
                else if (suspectedLock) { tagTxt = sel ? "锁血·选" : "锁血?"; tagCol = 0xFFFF8A65; }
                else if (sel) { tagTxt = "已选"; tagCol = 0xFFFFD54F; }
                pBtnText.setTextSize(11f * dp);
                if (tagTxt != null) {
                    pBtnText.setColor(tagCol);
                    c.drawText(tagTxt, stX, ty2, pBtnText);
                }
                pBtnText.setTextAlign(Paint.Align.RIGHT);
                pBtnText.setTextSize(11.5f * dp);
                pBtnText.setColor(team == 1 ? 0xFF81C784 : 0xFFEF9A9A);
                StringBuilder rb = new StringBuilder(team == 1 ? "队友" : "敌方");
                if (dy >= 5f) rb.append(" 高+").append(Math.round(dy));
                else if (dy <= -5f) rb.append(" 低").append(Math.round(-dy));
                c.drawText(rb.toString(), rr.right - 8f * dp, ty2, pBtnText);
            }

            pBtnText.setTextAlign(Paint.Align.CENTER);
            drawButton(c, rPagePrev, 0xE618242C, 0xFF90A4AE, "上一页", 12.5f);
            drawButton(c, rPageInfo, 0xE618242C, anySel ? 0xFFFFA726 : 0xFF90A4AE,
                    (rPage + 1) + "/" + pages + "页", 12f);
            drawButton(c, rPageNext, 0xE618242C, 0xFF90A4AE, "下一页", 12.5f);
        }
    }
}
