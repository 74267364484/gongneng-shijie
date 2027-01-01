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
        private int rPage = 0;
        private int rK = 3;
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
        private final RectF rFoldBtn = new RectF();
        private final RectF rWinBg = new RectF();
        private boolean foldExpanded = false;
        private float rRowStride = 28f;
        private float rRowH = 26f;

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
        }

        private void clearRosterSubRects() {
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
            while (s.length() > 1 && pBtnText.measureText(s + "..") > maxW) {
                s = s.substring(0, s.length() - 1);
            }
            return s + "..";
        }

        private void drawCentered(Canvas c, RectF r, String s, float textSizeDp) {
            pBtnText.setTextSize(textSizeDp * dp);
            pBtnText.setTextAlign(Paint.Align.CENTER);
            s = fitText(s, r.width() - 10f * dp);
            float ty = r.centerY() - (pBtnText.descent() + pBtnText.ascent()) / 2f;
            c.drawText(s, r.centerX(), ty, pBtnText);
        }

        private void drawButton(Canvas c, RectF r, int bgColor, int strokeColor, String text, float ts) {
            pBtnStroke.setStrokeWidth(1.4f * dp);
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

        private String dirShort(float bear) {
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
