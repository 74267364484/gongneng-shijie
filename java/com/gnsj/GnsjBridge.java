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
        private float foldBtnX = -1f, foldBtnY = -1f;
        private float fDownX = 0f, fDownY = 0f, fStartX = 0f, fStartY = 0f;
        private boolean fTouchActive = false, fDragging = false, fLoadedPref = false;
        private final RectF rFoldBtn = new RectF();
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
                android.content.SharedPreferences fp = ctx.getSharedPreferences("gnsj_fold_ui_v108", 0);
                foldExpanded = fp.getBoolean("expanded", false);
                foldBtnX = fp.getFloat("bx", -1f);
                foldBtnY = fp.getFloat("by", -1f);
            } catch (Throwable ignored) {}
            fLoadedPref = true;
        }

        private void saveFoldPref() {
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

        private void layoutRoster() {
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
                    drawButton(c, rFoldBtn, foldExpanded ? 0xE6222A30 : 0xD91C2832, foldExpanded ? 0xFFFFB74D : 0xFF80CBC4,
                            foldExpanded ? "收起" : "功能 1.0.8", foldExpanded ? 12f : 11f);
                    if (!foldExpanded) {
                        postInvalidateDelayed(120);
                        return;
                    }
                    // 大红色技能按钮
                    String title = nativeGetBtnTitle();
                    drawButton(c, rTitle, 0xE6A81E26, 0xFFE05258, title == null ? "KILL" : title, 20f);
                    String tl = nativeGetTargetLabel();
                    drawButton(c, rTarget, 0xD9101418, 0xFFFFB74D, tl == null ? "" : tl, 11f);
                    String ml = nativeGetModeLabel();
                    drawButton(c, rMode, 0xD9101418, 0xFF90A4AE, ml == null ? "" : ml, 10.5f);
                    String al = nativeGetAutoLabel();
                    drawButton(c, rAuto, 0xD9101418, 0xFF78909C, al == null ? "" : al, 10.5f);
                    int bm = 0;
                    try { bm = nativeGetBlastMode(); } catch (Throwable ignored) {}
                    String bml = nativeGetBlastLabel();
                    drawButton(c, rBlastMode, bm == 1 ? 0xE6581E1A : 0xD9101418, bm == 1 ? 0xFFFF7043 : 0xFF90A4AE,
                            bml == null ? "" : bml, 10.5f);
                    boolean mbOn = false;
                    try { mbOn = nativeIsManualBoomOn(); } catch (Throwable ignored) {}
                    String bnl = nativeGetBoomNowLabel();
                    drawButton(c, rBoomNow, mbOn ? 0xE6A83C00 : 0xD9512A0C, mbOn ? 0xFFFFD54F : 0xFFFFA726,
                            bnl == null ? "BOOM" : bnl, 10.5f);
                    String rl = nativeGetDevRndLabel();
                    drawButton(c, rDevRnd, 0xD9101418, 0xFF78909C, rl == null ? "" : rl, 10f);
                    String cl = nativeGetDevCusLabel();
                    drawButton(c, rDevCus, 0xD9101418, 0xFF9FA8DA, cl == null ? "" : cl, 10f);
                    drawButton(c, rRefresh, 0xD9182830, 0xFF78909C, "解封并刷新联机", 11.5f);
                    if (rBeauty.width() > 0) {
                        boolean bOn = true;
                        try { bOn = nativeGetBeautyGfxOn(); } catch (Throwable ignored) {}
                        drawButton(c, rBeauty, bOn ? 0xD91A2024 : 0xD9101418, bOn ? 0xFFB0BEC5 : 0xFF607D8B,
                                (nativeGetBeautyLabel() == null ? "GFX" : nativeGetBeautyLabel()) + (bOn ? ":开" : ":关"), 10.5f);
                    }
                    drawRosterPanel(c);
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
            if (nowT - rLastFetch >= 100 || rLastFetch == 0) {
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

            pBtnBg.setColor(0xD90C1014);
            c.drawRoundRect(rRosterBg, 9 * dp, 9 * dp, pBtnBg);
            pBtnStroke.setColor(anySel ? 0xFFFFA726 : 0xFF78909C);
            pBtnStroke.setStrokeWidth(1.8f * dp);
            c.drawRoundRect(rRosterBg, 9 * dp, 9 * dp, pBtnStroke);

            String hdr = rosterOpen
                    ? ("玩家HP/ID表(" + rCount + "人) 点我收起")
                    : ("玩家HP/ID表(" + rCount + "人) 点我展开");
            drawButton(c, rRosterHdr, 0xD9161E24, anySel ? 0xFFFFA726 : 0xFF90A4AE, hdr, 11.5f);
            if (!rosterOpen) return;

            drawButton(c, rSelfBox, 0xCC101C18, 0xFF66BB6A, "自己HP:" + (rSelfHp < 0 ? "--" : rSelfHp), 10.5f);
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
                float dy = rBuf[b + 8];
                RectF rr = rRowRects[i];
                if (rr.width() <= 0) continue;

                pBtnBg.setColor(sel ? 0xEE3A2610 : 0xC710151A);
                c.drawRoundRect(rr, 6 * dp, 6 * dp, pBtnBg);
                pBtnStroke.setColor(sel ? 0xFFFFA726 : 0xFF37474F);
                pBtnStroke.setStrokeWidth((sel ? 2f : 1.1f) * dp);
                c.drawRoundRect(rr, 6 * dp, 6 * dp, pBtnStroke);

                // 左侧单选圈
                float ccx = rr.left + 13f * dp, ccy = rr.centerY();
                pBtnStroke.setColor(sel ? 0xFFFFB74D : 0xFF90A4AE);
                pBtnStroke.setStrokeWidth(1.6f * dp);
                c.drawCircle(ccx, ccy, 6.5f * dp, pBtnStroke);
                if (sel) {
                    pBtnBg.setColor(0xFFFFB74D);
                    c.drawCircle(ccx, ccy, 3.8f * dp, pBtnBg);
                }

                float leftTx = rr.left + 25f * dp;
                float l1y0 = rr.top + 1.5f * dp, l1y1 = rr.top + 15.5f * dp;
                float l2y0 = rr.top + 17f * dp, l2y1 = rr.top + 32.5f * dp;

                // 第一行左：昵称（按队伍着色） + #netId
                pBtnText.setTextAlign(Paint.Align.LEFT);
                pBtnText.setFakeBoldText(true);
                pBtnText.setTextSize(11.5f * dp);
                pBtnText.setColor(team == 1 ? 0xFF81C784 : 0xFFFFEBEE);
                String nm = rNames[gi] == null ? "" : rNames[gi];
                String shownNm = fitText(nm, 108f * dp);
                float ty1 = (l1y0 + l1y1) * 0.5f - (pBtnText.descent() + pBtnText.ascent()) * 0.5f;
                c.drawText(shownNm, leftTx, ty1, pBtnText);
                float nx = leftTx + pBtnText.measureText(shownNm) + 4f * dp;
                pBtnText.setTextSize(10.5f * dp);
                pBtnText.setColor(0xFF80DEEA);
                float ty1b = (l1y0 + l1y1) * 0.5f - (pBtnText.descent() + pBtnText.ascent()) * 0.5f;
                c.drawText("#" + nid, nx, ty1b, pBtnText);

                // 第二行左：血条 + HP 数值 + 状态
                boolean fakeShown = suspectedLock && ((rBuf[b + 2] > 0.5f) || hp <= 0);
                int hpCol = dead ? 0xFF9E9E9E : (fakeShown ? 0xFFFF8A65 : (hp > 60 ? 0xFF34C759 : (hp > 25 ? 0xFFFFB300 : 0xFFFF3B30)));
                float ratio = dead ? 0f : (fakeShown ? 0.35f : Math.max(0f, Math.min(1f, hp / 100f)));
                float barL = leftTx, barR = barL + 50f * dp;
                float barT = rr.top + 21.5f * dp, barB = rr.top + 27.5f * dp;
                c.drawRect(barL, barT, barR, barB, pHpBg);
                if (ratio > 0f) {
                    pHp.setColor(hpCol);
                    c.drawRect(barL, barT, barL + (barR - barL) * ratio, barB, pHp);
                }
                pBtnText.setTextSize(9.5f * dp);
                pBtnText.setColor(hpCol);
                String hpTxt = dead ? "阵亡" : (fakeShown ? "假死锁血" : ("HP" + hp));
                float ty2 = (l2y0 + l2y1) * 0.5f - (pBtnText.descent() + pBtnText.ascent()) * 0.5f;
                float hpTxX = barR + 4f * dp;
                c.drawText(hpTxt, hpTxX, ty2, pBtnText);
                float stX = hpTxX + pBtnText.measureText(hpTxt) + 4f * dp;
                pBtnText.setTextSize(9.5f * dp);
                String tagTxt = null;
                int tagCol = 0xFFFFFFFF;
                if ((st & 2) != 0) { tagTxt = sel ? "推炸·已选" : "推炸"; tagCol = 0xFFFF7043; }
                else if ((st & 1) != 0) { tagTxt = sel ? "打击·已选" : "打击"; tagCol = 0xFFFFF176; }
                else if (suspectedLock) { tagTxt = sel ? "锁血?·已选" : "锁血?"; tagCol = 0xFFFF8A65; }
                else if (sel) { tagTxt = "已选"; tagCol = 0xFFFFD54F; }
                if (tagTxt != null) {
                    pBtnText.setColor(tagCol);
                    c.drawText(fitText(tagTxt, (rr.right - 88f * dp) - stX), stX, ty2, pBtnText);
                }

                // 右侧：距离+方位（找人定位），下方队伍+高低差
                pBtnText.setTextAlign(Paint.Align.RIGHT);
                pBtnText.setTextSize(10.5f * dp);
                pBtnText.setColor(0xFFFFE082);
                String locTxt = Math.round(dist) + "m " + dirStr(bear);
                c.drawText(locTxt, rr.right - 6f * dp, ty1b, pBtnText);

                StringBuilder rb = new StringBuilder(team == 1 ? "队友" : "敌方");
                if (dy >= 5f) rb.append(" 上+").append(Math.round(dy)).append("m");
                else if (dy <= -5f) rb.append(" 下").append(Math.round(-dy)).append("m");
                pBtnText.setTextSize(9.5f * dp);
                pBtnText.setColor(team == 1 ? 0xFF81C784 : 0xFFEF9A9A);
                c.drawText(rb.toString(), rr.right - 6f * dp, ty2, pBtnText);
            }

            pBtnText.setTextAlign(Paint.Align.CENTER);
            drawButton(c, rPagePrev, 0xD9101418, 0xFF78909C, "上一页", 10.5f);
            drawButton(c, rPageInfo, 0xD9101418, anySel ? 0xFFFFA726 : 0xFF78909C,
                    (rPage + 1) + "/" + pages + (anySel ? "页·定位" : "页(滑)"), 10f);
            drawButton(c, rPageNext, 0xD9101418, 0xFF78909C, "下一页", 10.5f);
        }
    }
}
