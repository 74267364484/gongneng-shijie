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
    private static native void nativeOnlineRefresh();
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
        }

        private void updateRects() {
            rTitle.set(12 * dp, 46 * dp, 132 * dp, 98 * dp);
            rTarget.set(12 * dp, 104 * dp, 240 * dp, 134 * dp);
            rMode.set(12 * dp, 139 * dp, 124 * dp, 167 * dp);
            rAuto.set(128 * dp, 139 * dp, 240 * dp, 167 * dp);
            rDevRnd.set(12 * dp, 173 * dp, 124 * dp, 201 * dp);
            rDevCus.set(128 * dp, 173 * dp, 240 * dp, 201 * dp);
            if (mode == 2) {
                rRefresh.set(12 * dp, 207 * dp, 240 * dp, 235 * dp);
            } else {
                float wPx = getWidth();
                float right = (wPx > 0 ? wPx : 1080 * dp) - 12 * dp;
                rRefresh.set(right - 120 * dp, 40 * dp, right, 68 * dp);
            }
        }

        @Override
        protected void onSizeChanged(int w, int h, int oldw, int oldh) {
            super.onSizeChanged(w, h, oldw, oldh);
            try { nativeOnSize(w, h); } catch (Throwable ignored) {}
        }

        @Override
        public boolean onTouchEvent(MotionEvent e) {
            updateRects();
            float tx = e.getX(), ty = e.getY();
            if (rRefresh.contains(tx, ty)) {
                if (e.getActionMasked() == MotionEvent.ACTION_DOWN) {
                    try {
                        nativeOnlineRefresh();
                        android.widget.Toast.makeText(getContext(), "正在解封并刷新联机，无需进单机…", android.widget.Toast.LENGTH_SHORT).show();
                    } catch (Throwable ignored) {}
                    postInvalidate();
                }
                return true; // 吞掉按下及后续抬起/移动事件，避免穿透触发游戏按钮
            }
            if (mode != 2) return false;
            if (e.getActionMasked() != MotionEvent.ACTION_DOWN) {
                // 在按钮区域内的后续事件吞掉，避免触发游戏
                return rTitle.contains(e.getX(), e.getY()) || rTarget.contains(e.getX(), e.getY())
                        || rMode.contains(e.getX(), e.getY()) || rAuto.contains(e.getX(), e.getY())
                        || rDevRnd.contains(e.getX(), e.getY()) || rDevCus.contains(e.getX(), e.getY());
            }
            float x = e.getX(), y = e.getY();
            try {
                if (rTitle.contains(x, y)) { nativeScavAction(1); return true; }
                if (rTarget.contains(x, y)) { nativeScavAction(2); return true; }
                if (rMode.contains(x, y)) { nativeScavAction(3); return true; }
                if (rAuto.contains(x, y)) { nativeScavAction(4); return true; }
                if (rDevRnd.contains(x, y)) { nativeScavAction(5); postInvalidate(); persistDevCfg(getContext()); return true; }
                if (rDevCus.contains(x, y)) { showCustomDevDialog(); return true; }
            } catch (Throwable ignored) {}
            return false;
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

        private void drawCentered(Canvas c, RectF r, String s, float textSizeDp) {
            pBtnText.setTextSize(textSizeDp * dp);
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
                    // 大红色技能按钮
                    String title = nativeGetBtnTitle();
                    drawButton(c, rTitle, 0xE6C62828, 0xFFFF8A80, title == null ? "KILL" : title, 20f);
                    String tl = nativeGetTargetLabel();
                    drawButton(c, rTarget, 0xD91E2630, 0xFFFFA726, tl == null ? "" : tl, 11f);
                    String ml = nativeGetModeLabel();
                    drawButton(c, rMode, 0xD91E2630, 0xFF90A4AE, ml == null ? "" : ml, 10.5f);
                    String al = nativeGetAutoLabel();
                    drawButton(c, rAuto, 0xD91E2630, 0xFF80CBC4, al == null ? "" : al, 10.5f);
                    String rl = nativeGetDevRndLabel();
                    drawButton(c, rDevRnd, 0xD91E2630, 0xFF64B5F6, rl == null ? "" : rl, 10f);
                    String cl = nativeGetDevCusLabel();
                    drawButton(c, rDevCus, 0xD91E2630, 0xFFBA68C8, cl == null ? "" : cl, 10f);
                    drawButton(c, rRefresh, 0xE6156C43, 0xFF80CBC4, "解封并刷新联机", 11.5f);
                } else {
                    updateRects();
                    drawButton(c, rRefresh, 0xD6156C43, 0xFF80CBC4, "解封/刷新联机", 10.5f);
                }
            } catch (Throwable ignored) {}
            postInvalidateDelayed(30);
        }
    }
}
