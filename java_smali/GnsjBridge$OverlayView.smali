.class public Lcom/gnsj/GnsjBridge$OverlayView;
.super Landroid/view/View;
.source "GnsjBridge.java"


# annotations
.annotation system Ldalvik/annotation/EnclosingClass;
    value = Lcom/gnsj/GnsjBridge;
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x9
    name = "OverlayView"
.end annotation


# static fields
.field private static final MAX_ENT:I = 0x50

.field private static final R_MAX:I = 0x40

.field private static final R_STRIDE:I = 0xa

.field private static final STRIDE:I = 0x54


# instance fields
.field private final buf:[F

.field private final dp:F

.field private final labels:[Ljava/lang/String;

.field private final mode:I

.field private final pBone:Landroid/graphics/Paint;

.field private final pBox:Landroid/graphics/Paint;

.field private final pBtnBg:Landroid/graphics/Paint;

.field private final pBtnStroke:Landroid/graphics/Paint;

.field private final pBtnText:Landroid/graphics/Paint;

.field private final pHp:Landroid/graphics/Paint;

.field private final pHpBg:Landroid/graphics/Paint;

.field private final pLine:Landroid/graphics/Paint;

.field private final pText:Landroid/graphics/Paint;

.field private final pTextBg:Landroid/graphics/Paint;

.field private final rAuto:Landroid/graphics/RectF;

.field private final rBeauty:Landroid/graphics/RectF;

.field private final rBlastMode:Landroid/graphics/RectF;

.field private final rBoomNow:Landroid/graphics/RectF;

.field private final rBuf:[F

.field private final rClearSel:Landroid/graphics/RectF;

.field private rCount:I

.field private final rDevCus:Landroid/graphics/RectF;

.field private final rDevRnd:Landroid/graphics/RectF;

.field private rK:I

.field private rLastFetch:J

.field private final rMode:Landroid/graphics/RectF;

.field private final rNames:[Ljava/lang/String;

.field private rPage:I

.field private final rPageInfo:Landroid/graphics/RectF;

.field private final rPageNext:Landroid/graphics/RectF;

.field private final rPagePrev:Landroid/graphics/RectF;

.field private final rRefresh:Landroid/graphics/RectF;

.field private final rRosterBg:Landroid/graphics/RectF;

.field private final rRosterHdr:Landroid/graphics/RectF;

.field private final rRowRects:[Landroid/graphics/RectF;

.field private rRowsBottom:F

.field private rRowsTop:F

.field private final rSelfBox:Landroid/graphics/RectF;

.field private rSelfHp:I

.field private final rTarget:Landroid/graphics/RectF;

.field private final rTitle:Landroid/graphics/RectF;

.field private final rTmp:Landroid/graphics/RectF;

.field private rosterOpen:Z

.field private rowDownX:F

.field private rowDownY:F


# direct methods
.method public constructor <init>(Landroid/content/Context;I)V
    .locals 11

    .line 186
    invoke-direct {p0, p1}, Landroid/view/View;-><init>(Landroid/content/Context;)V

    .line 134
    const/16 p1, 0x1a48

    new-array p1, p1, [F

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    .line 135
    const/16 p1, 0x50

    new-array p1, p1, [Ljava/lang/String;

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    .line 137
    new-instance p1, Landroid/graphics/Paint;

    const/4 v0, 0x1

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    .line 138
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    .line 139
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    .line 140
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1}, Landroid/graphics/Paint;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    .line 141
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    .line 142
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    .line 143
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    .line 144
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    .line 145
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    .line 146
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    .line 148
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    .line 149
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    .line 150
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    .line 151
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    .line 152
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    .line 153
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    .line 154
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    .line 155
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    .line 156
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBlastMode:Landroid/graphics/RectF;

    .line 157
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBoomNow:Landroid/graphics/RectF;

    .line 162
    const/16 p1, 0x280

    new-array p1, p1, [F

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    .line 163
    const/16 p1, 0x40

    new-array p1, p1, [Ljava/lang/String;

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rNames:[Ljava/lang/String;

    .line 164
    const/4 p1, 0x0

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    .line 165
    const/4 v1, -0x1

    iput v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfHp:I

    .line 166
    const-wide/16 v2, 0x0

    iput-wide v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rLastFetch:J

    .line 167
    iput-boolean v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    .line 168
    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 169
    const/4 v2, 0x6

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    .line 170
    const/4 v2, 0x0

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsBottom:F

    .line 171
    const/high16 v2, -0x40800000    # -1.0f

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 172
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    .line 173
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    .line 174
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfBox:Landroid/graphics/RectF;

    .line 175
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    .line 176
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    .line 177
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    .line 178
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    .line 179
    new-instance v3, Landroid/graphics/RectF;

    invoke-direct {v3}, Landroid/graphics/RectF;-><init>()V

    new-instance v4, Landroid/graphics/RectF;

    invoke-direct {v4}, Landroid/graphics/RectF;-><init>()V

    new-instance v5, Landroid/graphics/RectF;

    invoke-direct {v5}, Landroid/graphics/RectF;-><init>()V

    new-instance v6, Landroid/graphics/RectF;

    invoke-direct {v6}, Landroid/graphics/RectF;-><init>()V

    new-instance v7, Landroid/graphics/RectF;

    invoke-direct {v7}, Landroid/graphics/RectF;-><init>()V

    new-instance v8, Landroid/graphics/RectF;

    invoke-direct {v8}, Landroid/graphics/RectF;-><init>()V

    new-instance v9, Landroid/graphics/RectF;

    invoke-direct {v9}, Landroid/graphics/RectF;-><init>()V

    new-instance v10, Landroid/graphics/RectF;

    invoke-direct {v10}, Landroid/graphics/RectF;-><init>()V

    filled-new-array/range {v3 .. v10}, [Landroid/graphics/RectF;

    move-result-object v2

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    .line 183
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    .line 187
    iput p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    .line 188
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getResources()Landroid/content/res/Resources;

    move-result-object p2

    invoke-virtual {p2}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object p2

    iget p2, p2, Landroid/util/DisplayMetrics;->density:F

    iput p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    .line 189
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setWillNotDraw(Z)V

    .line 190
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setFocusable(Z)V

    .line 191
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setClickable(Z)V

    .line 192
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setBackgroundColor(I)V

    .line 194
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 195
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    iget p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const v2, 0x3fcccccd    # 1.6f

    mul-float/2addr p2, v2

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 197
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 198
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const p2, 0x3f8ccccd    # 1.1f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, p2

    invoke-virtual {p1, v3}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 200
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 201
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    const/high16 p2, 0x3fc00000    # 1.5f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, p2

    invoke-virtual {p1, v3}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 202
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    const p2, -0x19000001

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 204
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 205
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    const/high16 p2, -0x67000000

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 207
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 209
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 210
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    const/high16 p2, 0x41280000    # 10.5f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, p2

    invoke-virtual {p1, v3}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 211
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {p1, v0}, Landroid/graphics/Paint;->setFakeBoldText(Z)V

    .line 213
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 214
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    const/high16 p2, -0x78000000

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 216
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 217
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    iget p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p2, v2

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 219
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 220
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {p1, v1}, Landroid/graphics/Paint;->setColor(I)V

    .line 221
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {p1, v0}, Landroid/graphics/Paint;->setFakeBoldText(Z)V

    .line 222
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 224
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 225
    return-void
.end method

.method private dirStr(F)Ljava/lang/String;
    .locals 3

    .line 645
    invoke-static {p1}, Ljava/lang/Math;->abs(F)F

    move-result v0

    .line 646
    const/high16 v1, 0x41400000    # 12.0f

    cmpg-float v1, v0, v1

    if-gez v1, :cond_0

    const-string p1, "\u6b63\u524d"

    return-object p1

    .line 647
    :cond_0
    const/high16 v1, 0x43280000    # 168.0f

    cmpl-float v1, v0, v1

    if-lez v1, :cond_1

    const-string p1, "\u6b63\u540e"

    return-object p1

    .line 648
    :cond_1
    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const/4 v2, 0x0

    cmpl-float p1, p1, v2

    if-lez p1, :cond_2

    const-string p1, "\u53f3"

    goto :goto_0

    :cond_2
    const-string p1, "\u5de6"

    :goto_0
    invoke-virtual {v1, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-static {v0}, Ljava/lang/Math;->round(F)I

    move-result v0

    invoke-virtual {p1, v0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object p1

    const-string v0, "\u00b0"

    invoke-virtual {p1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    return-object p1
.end method

.method private drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V
    .locals 3

    .line 504
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v0, p3}, Landroid/graphics/Paint;->setColor(I)V

    .line 505
    iget p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v0, 0x41000000    # 8.0f

    mul-float/2addr p3, v0

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v0

    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {p1, p2, p3, v1, v2}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 506
    iget-object p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {p3, p4}, Landroid/graphics/Paint;->setColor(I)V

    .line 507
    iget p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p3, v0

    iget p4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p4, v0

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {p1, p2, p3, p4, v0}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 508
    invoke-direct {p0, p1, p2, p5, p6}, Lcom/gnsj/GnsjBridge$OverlayView;->drawCentered(Landroid/graphics/Canvas;Landroid/graphics/RectF;Ljava/lang/String;F)V

    .line 509
    return-void
.end method

.method private drawCentered(Landroid/graphics/Canvas;Landroid/graphics/RectF;Ljava/lang/String;F)V
    .locals 2

    .line 496
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p4, v1

    invoke-virtual {v0, p4}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 497
    iget-object p4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object v0, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;

    invoke-virtual {p4, v0}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 498
    invoke-virtual {p2}, Landroid/graphics/RectF;->width()F

    move-result p4

    const/high16 v0, 0x41200000    # 10.0f

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v0

    sub-float/2addr p4, v1

    invoke-direct {p0, p3, p4}, Lcom/gnsj/GnsjBridge$OverlayView;->fitText(Ljava/lang/String;F)Ljava/lang/String;

    move-result-object p3

    .line 499
    invoke-virtual {p2}, Landroid/graphics/RectF;->centerY()F

    move-result p4

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v0}, Landroid/graphics/Paint;->descent()F

    move-result v0

    iget-object v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v1}, Landroid/graphics/Paint;->ascent()F

    move-result v1

    add-float/2addr v0, v1

    const/high16 v1, 0x40000000    # 2.0f

    div-float/2addr v0, v1

    sub-float/2addr p4, v0

    .line 500
    invoke-virtual {p2}, Landroid/graphics/RectF;->centerX()F

    move-result p2

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {p1, p3, p2, p4, v0}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 501
    return-void
.end method

.method private drawRosterPanel(Landroid/graphics/Canvas;)V
    .locals 42

    .line 652
    move-object/from16 v8, p0

    move-object/from16 v9, p1

    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    move-result-wide v0

    .line 653
    iget-wide v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rLastFetch:J

    sub-long v2, v0, v2

    const-wide/16 v4, 0x64

    cmp-long v2, v2, v4

    if-gez v2, :cond_0

    iget-wide v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rLastFetch:J

    const-wide/16 v4, 0x0

    cmp-long v2, v2, v4

    if-nez v2, :cond_1

    .line 654
    :cond_0
    iput-wide v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rLastFetch:J

    .line 656
    :try_start_0
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rNames:[Ljava/lang/String;

    invoke-static {v0, v1}, Lcom/gnsj/GnsjBridge;->access$2700([F[Ljava/lang/String;)I

    move-result v0

    iput v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    .line 657
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2800()I

    move-result v0

    iput v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfHp:I
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_0

    .line 658
    :catchall_0
    move-exception v0

    :goto_0
    nop

    .line 660
    :cond_1
    invoke-direct/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->totalPages()I

    move-result v0

    .line 661
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    const/4 v10, 0x0

    if-gez v1, :cond_2

    iput v10, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 662
    :cond_2
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    if-lt v1, v0, :cond_3

    add-int/lit8 v1, v0, -0x1

    iput v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 664
    :cond_3
    nop

    .line 665
    move v1, v10

    :goto_1
    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    const/16 v11, 0x40

    if-ge v1, v2, :cond_5

    if-ge v1, v11, :cond_5

    .line 666
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    mul-int/lit8 v3, v1, 0xa

    add-int/lit8 v3, v3, 0x6

    aget v2, v2, v3

    float-to-int v2, v2

    if-eqz v2, :cond_4

    const/4 v13, 0x1

    goto :goto_2

    .line 665
    :cond_4
    add-int/lit8 v1, v1, 0x1

    goto :goto_1

    .line 669
    :cond_5
    move v13, v10

    :goto_2
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    const v2, -0x26f3efec

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 670
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x41100000    # 9.0f

    mul-float/2addr v2, v3

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    iget-object v5, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v2, v4, v5}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 671
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    if-eqz v13, :cond_6

    const/16 v2, -0x58da

    goto :goto_3

    :cond_6
    const v2, -0x876f64

    :goto_3
    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 672
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    const v2, 0x3fe66666    # 1.8f

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v2

    invoke-virtual {v1, v4}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 673
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, v3

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v2, v4, v3}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 675
    iget-boolean v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    const-string v2, "\u73a9\u5bb6HP/ID\u8868("

    if-eqz v1, :cond_7

    .line 676
    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, "\u4eba) \u70b9\u6211\u6536\u8d77"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    move-object v6, v1

    goto :goto_4

    .line 677
    :cond_7
    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, "\u4eba) \u70b9\u6211\u5c55\u5f00"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    move-object v6, v1

    .line 678
    :goto_4
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    const v16, -0x6f5b52

    if-eqz v13, :cond_8

    const/16 v5, -0x58da

    goto :goto_5

    :cond_8
    move/from16 v5, v16

    :goto_5
    const/high16 v7, 0x41380000    # 11.5f

    const v4, -0x26e9e1dc

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 679
    iget-boolean v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    if-nez v1, :cond_9

    return-void

    .line 681
    :cond_9
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfBox:Landroid/graphics/RectF;

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "\u81ea\u5df1HP:"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfHp:I

    if-gez v2, :cond_a

    const-string v2, "--"

    goto :goto_6

    :cond_a
    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfHp:I

    invoke-static {v2}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v2

    :goto_6
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x33efe3e8    # -3.7777504E7f

    const v5, -0x994496

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 682
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    const-string v6, "\u53d6\u6d88\u52fe\u9009"

    const/high16 v7, 0x41200000    # 10.0f

    const v4, -0x33d5e9e8    # -4.4587104E7f

    const/16 v5, -0x7580

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 684
    move v7, v10

    :goto_7
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    if-ge v7, v1, :cond_30

    .line 685
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    mul-int/2addr v1, v2

    add-int/2addr v1, v7

    .line 686
    if-ltz v1, :cond_2f

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    if-ge v1, v2, :cond_2f

    if-lt v1, v11, :cond_b

    move/from16 v27, v0

    move/from16 v31, v7

    move/from16 v29, v13

    goto/16 :goto_20

    .line 687
    :cond_b
    mul-int/lit8 v2, v1, 0xa

    .line 688
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    aget v3, v3, v2

    float-to-int v3, v3

    .line 689
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v5, v2, 0x1

    aget v4, v4, v5

    float-to-int v6, v4

    .line 690
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v5, v2, 0x9

    aget v4, v4, v5

    const/high16 v17, 0x3f000000    # 0.5f

    cmpl-float v4, v4, v17

    if-lez v4, :cond_c

    const/16 v18, 0x1

    goto :goto_8

    :cond_c
    move/from16 v18, v10

    .line 691
    :goto_8
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v5, v2, 0x2

    aget v4, v4, v5

    float-to-int v4, v4

    if-nez v4, :cond_d

    if-gtz v6, :cond_e

    :cond_d
    if-nez v18, :cond_e

    const/16 v19, 0x1

    goto :goto_9

    :cond_e
    move/from16 v19, v10

    .line 692
    :goto_9
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v20, v2, 0x3

    aget v20, v4, v20

    .line 693
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v21, v2, 0x4

    aget v4, v4, v21

    .line 694
    iget-object v10, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v22, v2, 0x5

    aget v10, v10, v22

    float-to-int v10, v10

    .line 695
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v23, v2, 0x6

    aget v11, v11, v23

    float-to-int v11, v11

    if-eqz v11, :cond_f

    const/4 v11, 0x1

    goto :goto_a

    :cond_f
    const/4 v11, 0x0

    .line 696
    :goto_a
    iget-object v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v24, v2, 0x7

    aget v14, v14, v24

    float-to-int v14, v14

    .line 697
    iget-object v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v2, v2, 0x8

    aget v15, v15, v2

    .line 698
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    aget-object v2, v2, v7

    .line 699
    invoke-virtual {v2}, Landroid/graphics/RectF;->width()F

    move-result v25

    const/4 v12, 0x0

    cmpg-float v25, v25, v12

    if-gtz v25, :cond_10

    move/from16 v27, v0

    move/from16 v31, v7

    move/from16 v29, v13

    goto/16 :goto_20

    .line 701
    :cond_10
    iget-object v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    if-eqz v11, :cond_11

    const v27, -0x11c5d9f0

    goto :goto_b

    :cond_11
    const v27, -0x38efeae6

    :goto_b
    move/from16 v28, v4

    move/from16 v4, v27

    invoke-virtual {v12, v4}, Landroid/graphics/Paint;->setColor(I)V

    .line 702
    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v12, 0x40c00000    # 6.0f

    mul-float/2addr v4, v12

    move/from16 v27, v0

    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v0, v12

    iget-object v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v9, v2, v4, v0, v12}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 703
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    if-eqz v11, :cond_12

    const/16 v4, -0x58da

    goto :goto_c

    :cond_12
    const v4, -0xc8b8b1

    :goto_c
    invoke-virtual {v0, v4}, Landroid/graphics/Paint;->setColor(I)V

    .line 704
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    if-eqz v11, :cond_13

    const/high16 v4, 0x40000000    # 2.0f

    goto :goto_d

    :cond_13
    const v4, 0x3f8ccccd    # 1.1f

    :goto_d
    iget v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v12

    invoke-virtual {v0, v4}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 705
    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v4, 0x40c00000    # 6.0f

    mul-float/2addr v0, v4

    iget v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v4

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {v9, v2, v0, v12, v4}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 708
    iget v0, v2, Landroid/graphics/RectF;->left:F

    const/high16 v4, 0x41500000    # 13.0f

    iget v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v4

    add-float/2addr v0, v12

    invoke-virtual {v2}, Landroid/graphics/RectF;->centerY()F

    move-result v4

    .line 709
    iget-object v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    move/from16 v29, v13

    if-eqz v11, :cond_14

    const/16 v13, -0x48b3

    goto :goto_e

    :cond_14
    move/from16 v13, v16

    :goto_e
    invoke-virtual {v12, v13}, Landroid/graphics/Paint;->setColor(I)V

    .line 710
    iget-object v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    const v13, 0x3fcccccd    # 1.6f

    move/from16 v31, v7

    iget v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v7, v13

    invoke-virtual {v12, v7}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 711
    const/high16 v7, 0x40d00000    # 6.5f

    iget v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v7

    iget-object v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v4, v12, v7}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V

    .line 712
    if-eqz v11, :cond_15

    .line 713
    iget-object v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    const/16 v12, -0x48b3

    invoke-virtual {v7, v12}, Landroid/graphics/Paint;->setColor(I)V

    .line 714
    const v7, 0x40733333    # 3.8f

    iget v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v7

    iget-object v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v4, v12, v7}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V

    .line 717
    :cond_15
    iget v0, v2, Landroid/graphics/RectF;->left:F

    const/high16 v4, 0x41c80000    # 25.0f

    iget v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v7, v4

    add-float/2addr v0, v7

    .line 718
    iget v4, v2, Landroid/graphics/RectF;->top:F

    const/high16 v7, 0x3fc00000    # 1.5f

    iget v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v7

    add-float/2addr v4, v12

    iget v7, v2, Landroid/graphics/RectF;->top:F

    const/high16 v12, 0x41780000    # 15.5f

    iget v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v13, v12

    add-float/2addr v7, v13

    .line 719
    iget v12, v2, Landroid/graphics/RectF;->top:F

    const/high16 v13, 0x41880000    # 17.0f

    move/from16 v30, v15

    iget v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v15, v13

    add-float/2addr v12, v15

    iget v13, v2, Landroid/graphics/RectF;->top:F

    const/high16 v15, 0x42020000    # 32.5f

    move/from16 v32, v11

    iget v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v11, v15

    add-float/2addr v13, v11

    .line 722
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object v15, Landroid/graphics/Paint$Align;->LEFT:Landroid/graphics/Paint$Align;

    invoke-virtual {v11, v15}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 723
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/4 v15, 0x1

    invoke-virtual {v11, v15}, Landroid/graphics/Paint;->setFakeBoldText(Z)V

    .line 724
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/high16 v26, 0x41380000    # 11.5f

    iget v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v15, v15, v26

    invoke-virtual {v11, v15}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 725
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/4 v15, 0x1

    if-ne v10, v15, :cond_16

    const v15, -0x7e387c

    goto :goto_f

    :cond_16
    const/16 v15, -0x1412

    :goto_f
    invoke-virtual {v11, v15}, Landroid/graphics/Paint;->setColor(I)V

    .line 726
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rNames:[Ljava/lang/String;

    aget-object v11, v11, v1

    if-nez v11, :cond_17

    const-string v1, ""

    goto :goto_10

    :cond_17
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rNames:[Ljava/lang/String;

    aget-object v1, v11, v1

    .line 727
    :goto_10
    const/high16 v11, 0x42d80000    # 108.0f

    iget v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v15, v11

    invoke-direct {v8, v1, v15}, Lcom/gnsj/GnsjBridge$OverlayView;->fitText(Ljava/lang/String;F)Ljava/lang/String;

    move-result-object v1

    .line 728
    add-float/2addr v4, v7

    mul-float v4, v4, v17

    iget-object v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v7}, Landroid/graphics/Paint;->descent()F

    move-result v7

    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v11}, Landroid/graphics/Paint;->ascent()F

    move-result v11

    add-float/2addr v7, v11

    mul-float v7, v7, v17

    sub-float v7, v4, v7

    .line 729
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v0, v7, v11}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 730
    iget-object v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v7, v1}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v1

    add-float/2addr v1, v0

    iget v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v11, 0x40800000    # 4.0f

    mul-float/2addr v7, v11

    add-float/2addr v1, v7

    .line 731
    iget-object v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v33, 0x41280000    # 10.5f

    mul-float v15, v15, v33

    invoke-virtual {v7, v15}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 732
    iget-object v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const v15, -0x7f2116

    invoke-virtual {v7, v15}, Landroid/graphics/Paint;->setColor(I)V

    .line 733
    iget-object v7, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v7}, Landroid/graphics/Paint;->descent()F

    move-result v7

    iget-object v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v15}, Landroid/graphics/Paint;->ascent()F

    move-result v15

    add-float/2addr v7, v15

    mul-float v7, v7, v17

    sub-float v7, v4, v7

    .line 734
    new-instance v4, Ljava/lang/StringBuilder;

    invoke-direct {v4}, Ljava/lang/StringBuilder;-><init>()V

    const-string v15, "#"

    invoke-virtual {v4, v15}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v4

    invoke-virtual {v4, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v3, v1, v7, v4}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 737
    if-eqz v18, :cond_19

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    aget v1, v1, v5

    cmpl-float v1, v1, v17

    if-gtz v1, :cond_18

    if-gtz v6, :cond_19

    :cond_18
    const/4 v15, 0x1

    goto :goto_11

    :cond_19
    const/4 v15, 0x0

    .line 738
    :goto_11
    const/16 v34, -0x759b

    if-eqz v19, :cond_1a

    const v1, -0x616162

    :goto_12
    move v5, v1

    goto :goto_13

    :cond_1a
    if-eqz v15, :cond_1b

    move/from16 v5, v34

    goto :goto_13

    :cond_1b
    const/16 v1, 0x3c

    if-le v6, v1, :cond_1c

    const v1, -0xcb38a7

    goto :goto_12

    :cond_1c
    const/16 v1, 0x19

    if-le v6, v1, :cond_1d

    const/16 v1, -0x4d00

    goto :goto_12

    :cond_1d
    const v1, -0xc4d0

    goto :goto_12

    .line 739
    :goto_13
    if-eqz v19, :cond_1e

    const/16 v35, 0x0

    goto :goto_15

    :cond_1e
    if-eqz v15, :cond_1f

    const v1, 0x3eb33333    # 0.35f

    goto :goto_14

    :cond_1f
    int-to-float v1, v6

    const/high16 v3, 0x42c80000    # 100.0f

    div-float/2addr v1, v3

    const/high16 v3, 0x3f800000    # 1.0f

    invoke-static {v3, v1}, Ljava/lang/Math;->min(FF)F

    move-result v1

    const/4 v3, 0x0

    invoke-static {v3, v1}, Ljava/lang/Math;->max(FF)F

    move-result v1

    :goto_14
    move/from16 v35, v1

    .line 740
    :goto_15
    const/high16 v1, 0x42480000    # 50.0f

    iget v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v1

    add-float v36, v0, v3

    .line 741
    iget v1, v2, Landroid/graphics/RectF;->top:F

    const/high16 v3, 0x41ac0000    # 21.5f

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    add-float v37, v1, v4

    iget v1, v2, Landroid/graphics/RectF;->top:F

    const/high16 v3, 0x41dc0000    # 27.5f

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    add-float v38, v1, v4

    .line 742
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move-object v3, v2

    move v2, v0

    move-object/from16 v39, v3

    move/from16 v3, v37

    move/from16 v40, v28

    move-object/from16 v28, v4

    move/from16 v4, v36

    move v11, v5

    move/from16 v5, v38

    move/from16 v41, v10

    move v10, v6

    move-object/from16 v6, v28

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 743
    const/4 v1, 0x0

    cmpl-float v1, v35, v1

    if-lez v1, :cond_20

    .line 744
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    invoke-virtual {v1, v11}, Landroid/graphics/Paint;->setColor(I)V

    .line 745
    sub-float v1, v36, v0

    mul-float v1, v1, v35

    add-float v4, v0, v1

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v2, v0

    move/from16 v3, v37

    move/from16 v5, v38

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 747
    :cond_20
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x41180000    # 9.5f

    mul-float/2addr v1, v2

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 748
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v0, v11}, Landroid/graphics/Paint;->setColor(I)V

    .line 749
    if-eqz v19, :cond_21

    const-string v0, "\u9635\u4ea1"

    goto :goto_16

    :cond_21
    if-eqz v15, :cond_22

    const-string v0, "\u5047\u6b7b\u9501\u8840"

    goto :goto_16

    :cond_22
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "HP"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, v10}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    .line 750
    :goto_16
    add-float/2addr v12, v13

    mul-float v12, v12, v17

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v1}, Landroid/graphics/Paint;->descent()F

    move-result v1

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v3}, Landroid/graphics/Paint;->ascent()F

    move-result v3

    add-float/2addr v1, v3

    mul-float v1, v1, v17

    sub-float/2addr v12, v1

    .line 751
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x40800000    # 4.0f

    mul-float/2addr v1, v3

    add-float v1, v36, v1

    .line 752
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v1, v12, v4}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 753
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v4, v0}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v0

    add-float/2addr v1, v0

    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v0, v3

    add-float/2addr v1, v0

    .line 754
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v2

    invoke-virtual {v0, v3}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 755
    nop

    .line 756
    nop

    .line 757
    and-int/lit8 v0, v14, 0x2

    if-eqz v0, :cond_24

    if-eqz v32, :cond_23

    const-string v0, "\u63a8\u70b8\u00b7\u5df2\u9009"

    goto :goto_17

    :cond_23
    const-string v0, "\u63a8\u70b8"

    :goto_17
    const v34, -0x8fbd

    move/from16 v3, v34

    goto :goto_1b

    .line 758
    :cond_24
    and-int/lit8 v0, v14, 0x1

    if-eqz v0, :cond_26

    if-eqz v32, :cond_25

    const-string v0, "\u6253\u51fb\u00b7\u5df2\u9009"

    goto :goto_18

    :cond_25
    const-string v0, "\u6253\u51fb"

    :goto_18
    const/16 v34, -0xe8a

    move/from16 v3, v34

    goto :goto_1b

    .line 759
    :cond_26
    if-eqz v18, :cond_28

    if-eqz v32, :cond_27

    const-string v0, "\u9501\u8840?\u00b7\u5df2\u9009"

    goto :goto_19

    :cond_27
    const-string v0, "\u9501\u8840?"

    :goto_19
    move/from16 v3, v34

    goto :goto_1b

    .line 760
    :cond_28
    if-eqz v32, :cond_29

    const-string v0, "\u5df2\u9009"

    const/16 v34, -0x2ab1

    goto :goto_1a

    :cond_29
    const/4 v0, 0x0

    const/16 v34, -0x1

    :goto_1a
    move/from16 v3, v34

    .line 761
    :goto_1b
    if-eqz v0, :cond_2a

    .line 762
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v4, v3}, Landroid/graphics/Paint;->setColor(I)V

    .line 763
    move-object/from16 v3, v39

    iget v4, v3, Landroid/graphics/RectF;->right:F

    const/high16 v5, 0x42b00000    # 88.0f

    iget v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v5

    sub-float/2addr v4, v6

    sub-float/2addr v4, v1

    invoke-direct {v8, v0, v4}, Lcom/gnsj/GnsjBridge$OverlayView;->fitText(Ljava/lang/String;F)Ljava/lang/String;

    move-result-object v0

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v1, v12, v4}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    goto :goto_1c

    .line 761
    :cond_2a
    move-object/from16 v3, v39

    .line 767
    :goto_1c
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object v1, Landroid/graphics/Paint$Align;->RIGHT:Landroid/graphics/Paint$Align;

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 768
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v1, v1, v33

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 769
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/16 v1, -0x1f7e

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setColor(I)V

    .line 770
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    invoke-static/range {v20 .. v20}, Ljava/lang/Math;->round(F)I

    move-result v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "m "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    move/from16 v1, v40

    invoke-direct {v8, v1}, Lcom/gnsj/GnsjBridge$OverlayView;->dirStr(F)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    .line 771
    iget v1, v3, Landroid/graphics/RectF;->right:F

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v5, 0x40c00000    # 6.0f

    mul-float/2addr v4, v5

    sub-float/2addr v1, v4

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v1, v7, v4}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 773
    new-instance v0, Ljava/lang/StringBuilder;

    move/from16 v1, v41

    const/4 v4, 0x1

    if-ne v1, v4, :cond_2b

    const-string v4, "\u961f\u53cb"

    goto :goto_1d

    :cond_2b
    const-string v4, "\u654c\u65b9"

    :goto_1d
    invoke-direct {v0, v4}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    .line 774
    const/high16 v4, 0x40a00000    # 5.0f

    cmpl-float v4, v30, v4

    const-string v5, "m"

    if-ltz v4, :cond_2c

    const-string v4, " \u4e0a+"

    invoke-virtual {v0, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v4

    invoke-static/range {v30 .. v30}, Ljava/lang/Math;->round(F)I

    move-result v6

    invoke-virtual {v4, v6}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v4

    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    goto :goto_1e

    .line 775
    :cond_2c
    const/high16 v4, -0x3f600000    # -5.0f

    cmpg-float v4, v30, v4

    if-gtz v4, :cond_2d

    const-string v4, " \u4e0b"

    invoke-virtual {v0, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v4

    move/from16 v6, v30

    neg-float v6, v6

    invoke-static {v6}, Ljava/lang/Math;->round(F)I

    move-result v6

    invoke-virtual {v4, v6}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v4

    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 776
    :cond_2d
    :goto_1e
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v5, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v2

    invoke-virtual {v4, v5}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 777
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/4 v4, 0x1

    if-ne v1, v4, :cond_2e

    const v15, -0x7e387c

    goto :goto_1f

    :cond_2e
    const v15, -0x106566

    :goto_1f
    invoke-virtual {v2, v15}, Landroid/graphics/Paint;->setColor(I)V

    .line 778
    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    iget v1, v3, Landroid/graphics/RectF;->right:F

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x40c00000    # 6.0f

    mul-float/2addr v2, v3

    sub-float/2addr v1, v2

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v1, v12, v2}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    goto :goto_20

    .line 686
    :cond_2f
    move/from16 v27, v0

    move/from16 v31, v7

    move/from16 v29, v13

    .line 684
    :goto_20
    add-int/lit8 v7, v31, 0x1

    move/from16 v0, v27

    move/from16 v13, v29

    const/4 v10, 0x0

    const/16 v11, 0x40

    goto/16 :goto_7

    .line 781
    :cond_30
    move/from16 v27, v0

    move/from16 v29, v13

    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object v1, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 782
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    const-string v6, "\u4e0a\u4e00\u9875"

    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26efebe8

    const v5, -0x876f64

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 783
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    if-eqz v29, :cond_31

    const/16 v5, -0x58da

    goto :goto_21

    :cond_31
    const v5, -0x876f64

    :goto_21
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    const/4 v2, 0x1

    add-int/2addr v1, v2

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "/"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    move/from16 v1, v27

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    .line 784
    if-eqz v29, :cond_32

    const-string v1, "\u9875\u00b7\u5b9a\u4f4d"

    goto :goto_22

    :cond_32
    const-string v1, "\u9875(\u6ed1)"

    :goto_22
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    .line 783
    const v4, -0x26efebe8

    const/high16 v7, 0x41200000    # 10.0f

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 785
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    const-string v6, "\u4e0b\u4e00\u9875"

    const/high16 v7, 0x41280000    # 10.5f

    const v5, -0x876f64

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 786
    return-void
.end method

.method private fitText(Ljava/lang/String;F)Ljava/lang/String;
    .locals 4

    .line 487
    if-nez p1, :cond_0

    const-string p1, ""

    .line 488
    :cond_0
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v0, p1}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v0

    cmpg-float v0, v0, p2

    if-gtz v0, :cond_1

    return-object p1

    .line 489
    :cond_1
    :goto_0
    invoke-virtual {p1}, Ljava/lang/String;->length()I

    move-result v0

    const-string v1, "\u2026"

    const/4 v2, 0x1

    if-le v0, v2, :cond_2

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v3, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v0, v3}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v0

    cmpl-float v0, v0, p2

    if-lez v0, :cond_2

    .line 490
    invoke-virtual {p1}, Ljava/lang/String;->length()I

    move-result v0

    sub-int/2addr v0, v2

    const/4 v1, 0x0

    invoke-virtual {p1, v1, v0}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object p1

    goto :goto_0

    .line 492
    :cond_2
    new-instance p2, Ljava/lang/StringBuilder;

    invoke-direct {p2}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {p2, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    return-object p1
.end method

.method private jumpToSelectedPage()V
    .locals 4

    .line 432
    const/4 v0, 0x0

    move v1, v0

    :goto_0
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    if-ge v1, v2, :cond_1

    const/16 v2, 0x40

    if-ge v1, v2, :cond_1

    .line 433
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    mul-int/lit8 v3, v1, 0xa

    add-int/lit8 v3, v3, 0x6

    aget v2, v2, v3

    float-to-int v2, v2

    if-eqz v2, :cond_0

    .line 434
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    const/4 v2, 0x1

    invoke-static {v2, v0}, Ljava/lang/Math;->max(II)I

    move-result v0

    div-int/2addr v1, v0

    iput v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 435
    return-void

    .line 432
    :cond_0
    add-int/lit8 v1, v1, 0x1

    goto :goto_0

    .line 439
    :cond_1
    :try_start_0
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object v1

    const-string v2, "\u5f53\u524d\u672a\u52fe\u9009\u73a9\u5bb6\uff0c\u70b9\u4efb\u610f\u4e00\u884c\u5373\u53ef\u52fe\u9009"

    invoke-static {v1, v2, v0}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object v0

    invoke-virtual {v0}, Landroid/widget/Toast;->show()V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_1

    .line 440
    :catchall_0
    move-exception v0

    :goto_1
    nop

    .line 441
    return-void
.end method

.method private layoutRoster()V
    .locals 17

    .line 249
    move-object/from16 v0, p0

    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getWidth()I

    move-result v1

    int-to-float v1, v1

    .line 250
    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getHeight()I

    move-result v2

    int-to-float v2, v2

    .line 251
    const/4 v3, 0x0

    cmpg-float v4, v1, v3

    if-gtz v4, :cond_0

    const/high16 v1, 0x44870000    # 1080.0f

    iget v4, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v4

    .line 252
    :cond_0
    cmpg-float v4, v2, v3

    if-gtz v4, :cond_1

    const v2, 0x43c48000    # 393.0f

    iget v4, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, v4

    .line 253
    :cond_1
    const/high16 v4, 0x439f0000    # 318.0f

    iget v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v4

    .line 254
    const/high16 v4, 0x41200000    # 10.0f

    iget v6, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v4

    sub-float/2addr v1, v6

    .line 255
    sub-float v4, v1, v5

    .line 256
    const/high16 v5, 0x41400000    # 12.0f

    iget v6, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v5

    .line 257
    iget-object v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    const/high16 v7, 0x41e80000    # 29.0f

    iget v8, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v7

    add-float/2addr v8, v6

    invoke-virtual {v5, v4, v6, v1, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 259
    iget-boolean v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    const/4 v7, 0x0

    const/high16 v8, 0x40400000    # 3.0f

    if-nez v5, :cond_3

    .line 260
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfBox:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    .line 261
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    .line 262
    nop

    :goto_0
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    array-length v2, v2

    if-ge v7, v2, :cond_2

    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    aget-object v2, v2, v7

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    add-int/lit8 v7, v7, 0x1

    goto :goto_0

    .line 263
    :cond_2
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    iget v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v8

    sub-float/2addr v4, v5

    iget v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v8

    sub-float/2addr v6, v5

    iget v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v8

    add-float/2addr v1, v5

    iget-object v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    iget v5, v5, Landroid/graphics/RectF;->bottom:F

    iget v7, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v7, v8

    add-float/2addr v5, v7

    invoke-virtual {v2, v4, v6, v1, v5}, Landroid/graphics/RectF;->set(FFFF)V

    .line 264
    iput v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    iput v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsBottom:F

    .line 265
    return-void

    .line 268
    :cond_3
    iget-object v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    iget v5, v5, Landroid/graphics/RectF;->bottom:F

    iget v9, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v10, 0x40800000    # 4.0f

    mul-float/2addr v9, v10

    add-float/2addr v5, v9

    .line 269
    const/high16 v9, 0x41c00000    # 24.0f

    iget v11, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v11, v9

    .line 270
    iget-object v9, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfBox:Landroid/graphics/RectF;

    iget v12, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v8

    add-float/2addr v12, v4

    const/high16 v13, 0x43180000    # 152.0f

    iget v14, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v13

    add-float/2addr v14, v4

    add-float v13, v5, v11

    invoke-virtual {v9, v12, v5, v14, v13}, Landroid/graphics/RectF;->set(FFFF)V

    .line 271
    iget-object v9, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    const/high16 v12, 0x42d80000    # 108.0f

    iget v14, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v12

    sub-float v12, v1, v14

    iget v14, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v8

    sub-float v14, v1, v14

    invoke-virtual {v9, v12, v5, v14, v13}, Landroid/graphics/RectF;->set(FFFF)V

    .line 272
    iget v9, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v9, v10

    add-float/2addr v11, v9

    add-float/2addr v5, v11

    .line 273
    iput v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    .line 275
    const/high16 v9, 0x42080000    # 34.0f

    iget v10, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v10, v9

    const/high16 v9, 0x42140000    # 37.0f

    iget v11, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v11, v9

    .line 276
    const/high16 v9, 0x41e00000    # 28.0f

    iget v12, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v9

    .line 277
    const/high16 v9, 0x41000000    # 8.0f

    iget v13, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v13, v9

    sub-float/2addr v2, v13

    .line 278
    sub-float v9, v2, v12

    iget v13, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v14, 0x40a00000    # 5.0f

    mul-float/2addr v13, v14

    sub-float v13, v9, v13

    iget v15, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    sub-float/2addr v13, v15

    .line 279
    div-float/2addr v13, v11

    float-to-double v14, v13

    invoke-static {v14, v15}, Ljava/lang/Math;->floor(D)D

    move-result-wide v13

    double-to-int v13, v13

    .line 280
    const/4 v14, 0x2

    if-ge v13, v14, :cond_4

    move v13, v14

    .line 281
    :cond_4
    const/4 v14, 0x6

    if-le v13, v14, :cond_5

    move v13, v14

    .line 282
    :cond_5
    iput v13, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    .line 283
    nop

    :goto_1
    iget-object v14, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    array-length v14, v14

    if-ge v7, v14, :cond_7

    .line 284
    if-ge v7, v13, :cond_6

    iget-object v14, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    aget-object v14, v14, v7

    iget v15, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v15, v8

    add-float/2addr v15, v4

    int-to-float v3, v7

    mul-float/2addr v3, v11

    add-float/2addr v3, v5

    move/from16 v16, v9

    iget v9, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v9, v8

    sub-float v9, v1, v9

    add-float v8, v3, v10

    invoke-virtual {v14, v15, v3, v9, v8}, Landroid/graphics/RectF;->set(FFFF)V

    const/4 v8, 0x0

    goto :goto_2

    .line 285
    :cond_6
    move/from16 v16, v9

    iget-object v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    aget-object v3, v3, v7

    const/4 v8, 0x0

    invoke-virtual {v3, v8, v8, v8, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 283
    :goto_2
    add-int/lit8 v7, v7, 0x1

    move v3, v8

    move/from16 v9, v16

    const/high16 v8, 0x40400000    # 3.0f

    goto :goto_1

    .line 287
    :cond_7
    move/from16 v16, v9

    add-int/lit8 v13, v13, -0x1

    int-to-float v3, v13

    mul-float/2addr v3, v11

    add-float/2addr v5, v3

    add-float/2addr v5, v10

    .line 288
    iput v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsBottom:F

    .line 289
    iget v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v7, 0x40a00000    # 5.0f

    mul-float/2addr v3, v7

    add-float/2addr v5, v3

    .line 290
    add-float v3, v5, v12

    cmpl-float v2, v3, v2

    if-lez v2, :cond_8

    move/from16 v9, v16

    goto :goto_3

    :cond_8
    move v9, v5

    .line 291
    :goto_3
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    iget v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v5, 0x40400000    # 3.0f

    mul-float/2addr v3, v5

    add-float/2addr v3, v4

    iget v7, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v8, 0x42a40000    # 82.0f

    mul-float/2addr v7, v8

    add-float/2addr v7, v4

    add-float/2addr v12, v9

    iget v10, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v10, v5

    sub-float v5, v12, v10

    invoke-virtual {v2, v3, v9, v7, v5}, Landroid/graphics/RectF;->set(FFFF)V

    .line 292
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    iget v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v5, 0x42aa0000    # 85.0f

    mul-float/2addr v3, v5

    add-float/2addr v3, v4

    iget v7, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v7, v5

    sub-float v5, v1, v7

    iget v7, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v10, 0x40400000    # 3.0f

    mul-float/2addr v7, v10

    sub-float v7, v12, v7

    invoke-virtual {v2, v3, v9, v5, v7}, Landroid/graphics/RectF;->set(FFFF)V

    .line 293
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    iget v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v8

    sub-float v3, v1, v3

    iget v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v10

    sub-float v5, v1, v5

    iget v7, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v7, v10

    sub-float v7, v12, v7

    invoke-virtual {v2, v3, v9, v5, v7}, Landroid/graphics/RectF;->set(FFFF)V

    .line 294
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    iget v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v10

    sub-float/2addr v4, v3

    iget v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v10

    sub-float/2addr v6, v3

    iget v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v10

    add-float/2addr v1, v3

    invoke-virtual {v2, v4, v6, v1, v12}, Landroid/graphics/RectF;->set(FFFF)V

    .line 295
    return-void
.end method

.method private showCustomDevDialog()V
    .locals 2

    .line 445
    :try_start_0
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1200()Landroid/app/Activity;

    move-result-object v0

    if-eqz v0, :cond_0

    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1200()Landroid/app/Activity;

    move-result-object v0

    goto :goto_0

    :cond_0
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object v0

    instance-of v0, v0, Landroid/app/Activity;

    if-eqz v0, :cond_1

    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object v0

    check-cast v0, Landroid/app/Activity;

    goto :goto_0

    :cond_1
    const/4 v0, 0x0

    .line 446
    :goto_0
    if-nez v0, :cond_2

    return-void

    .line 447
    :cond_2
    new-instance v1, Lcom/gnsj/GnsjBridge$OverlayView$1;

    invoke-direct {v1, p0}, Lcom/gnsj/GnsjBridge$OverlayView$1;-><init>(Lcom/gnsj/GnsjBridge$OverlayView;)V

    invoke-virtual {v0, v1}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_1

    .line 483
    :catchall_0
    move-exception v0

    :goto_1
    nop

    .line 484
    return-void
.end method

.method private totalPages()I
    .locals 3

    .line 427
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    const/4 v1, 0x1

    invoke-static {v1, v0}, Ljava/lang/Math;->max(II)I

    move-result v0

    .line 428
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    add-int/2addr v2, v0

    sub-int/2addr v2, v1

    div-int/2addr v2, v0

    invoke-static {v1, v2}, Ljava/lang/Math;->max(II)I

    move-result v0

    return v0
.end method

.method private updateRects()V
    .locals 11

    .line 228
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x41400000    # 12.0f

    mul-float/2addr v1, v2

    const/high16 v3, 0x42380000    # 46.0f

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v5, 0x43040000    # 132.0f

    mul-float/2addr v3, v5

    const/high16 v6, 0x42bc0000    # 94.0f

    iget v7, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v7, v6

    invoke-virtual {v0, v1, v4, v3, v7}, Landroid/graphics/RectF;->set(FFFF)V

    .line 229
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    const/high16 v3, 0x42c60000    # 99.0f

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v6, 0x43700000    # 240.0f

    mul-float/2addr v3, v6

    const/high16 v7, 0x42fe0000    # 127.0f

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v7

    invoke-virtual {v0, v1, v4, v3, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 230
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v5

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v7, 0x42f80000    # 124.0f

    mul-float/2addr v4, v7

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v9, 0x431f0000    # 159.0f

    mul-float/2addr v8, v9

    invoke-virtual {v0, v1, v3, v4, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 231
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x43000000    # 128.0f

    mul-float/2addr v1, v3

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v5

    iget v5, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v6

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v9

    invoke-virtual {v0, v1, v4, v5, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 232
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBlastMode:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v5, 0x43240000    # 164.0f

    mul-float/2addr v4, v5

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v7

    iget v9, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v10, 0x433f0000    # 191.0f

    mul-float/2addr v9, v10

    invoke-virtual {v0, v1, v4, v8, v9}, Landroid/graphics/RectF;->set(FFFF)V

    .line 233
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBoomNow:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v3

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v5

    iget v5, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v6

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v10

    invoke-virtual {v0, v1, v4, v5, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 234
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v5, 0x43440000    # 196.0f

    mul-float/2addr v4, v5

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v7

    iget v7, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v9, 0x435f0000    # 223.0f

    mul-float/2addr v7, v9

    invoke-virtual {v0, v1, v4, v8, v7}, Landroid/graphics/RectF;->set(FFFF)V

    .line 235
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v3

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v5

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v6

    iget v5, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v9

    invoke-virtual {v0, v1, v3, v4, v5}, Landroid/graphics/RectF;->set(FFFF)V

    .line 236
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v1, 0x2

    const/4 v3, 0x0

    if-ne v0, v1, :cond_1

    .line 237
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    const/high16 v4, 0x43640000    # 228.0f

    iget v5, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v4

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v6

    const/high16 v7, 0x437f0000    # 255.0f

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v7

    invoke-virtual {v0, v1, v5, v4, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 238
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$200()Z

    move-result v0

    if-eqz v0, :cond_0

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    const/high16 v2, 0x43820000    # 260.0f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v2

    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, v6

    const v4, 0x438f8000    # 287.0f

    iget v5, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v4

    invoke-virtual {v0, v1, v3, v2, v5}, Landroid/graphics/RectF;->set(FFFF)V

    goto :goto_0

    .line 239
    :cond_0
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    invoke-virtual {v0, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    .line 240
    :goto_0
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->layoutRoster()V

    goto :goto_2

    .line 242
    :cond_1
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getWidth()I

    move-result v0

    int-to-float v0, v0

    .line 243
    cmpl-float v1, v0, v3

    if-lez v1, :cond_2

    goto :goto_1

    :cond_2
    const/high16 v0, 0x44870000    # 1080.0f

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v0, v1

    :goto_1
    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    sub-float/2addr v0, v1

    .line 244
    iget-object v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    const/high16 v2, 0x42f00000    # 120.0f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v2

    sub-float v2, v0, v3

    const/high16 v3, 0x42200000    # 40.0f

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    const/high16 v3, 0x42880000    # 68.0f

    iget v5, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v3

    invoke-virtual {v1, v2, v4, v0, v5}, Landroid/graphics/RectF;->set(FFFF)V

    .line 246
    :goto_2
    return-void
.end method


# virtual methods
.method protected onDraw(Landroid/graphics/Canvas;)V
    .locals 27

    .line 513
    move-object/from16 v8, p0

    move-object/from16 v9, p1

    invoke-super/range {p0 .. p1}, Landroid/view/View;->onDraw(Landroid/graphics/Canvas;)V

    .line 515
    :try_start_0
    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getWidth()I

    move-result v0

    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getHeight()I

    move-result v7

    .line 516
    if-lez v0, :cond_26

    if-gtz v7, :cond_0

    goto/16 :goto_1a

    .line 517
    :cond_0
    invoke-static {v0, v7}, Lcom/gnsj/GnsjBridge;->access$300(II)V

    .line 519
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    invoke-static {v1, v2}, Lcom/gnsj/GnsjBridge;->access$1500([F[Ljava/lang/String;)I

    move-result v10

    .line 520
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v13, 0x2

    const/4 v14, 0x1

    if-eq v1, v13, :cond_13

    if-lez v10, :cond_13

    .line 521
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v1, v1, v14

    float-to-int v15, v1

    .line 522
    int-to-float v1, v0

    const/high16 v16, 0x3f000000    # 0.5f

    mul-float v17, v1, v16

    .line 523
    rem-int/lit8 v1, v0, 0x2

    if-nez v1, :cond_1

    move/from16 v0, v17

    goto :goto_0

    :cond_1
    sub-int/2addr v0, v14

    int-to-float v0, v0

    mul-float v0, v0, v16

    .line 525
    :goto_0
    and-int/lit8 v1, v15, 0x10

    const/high16 v18, 0x3f800000    # 1.0f

    if-eqz v1, :cond_2

    .line 526
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const v2, 0x66ffffff

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 527
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v2, v2, v18

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 528
    int-to-float v1, v7

    mul-float v1, v1, v16

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v2, v2, v13

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v1, v2, v3}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V

    .line 531
    :cond_2
    const/4 v0, 0x0

    :goto_1
    if-ge v0, v10, :cond_13

    const/16 v1, 0x50

    if-ge v0, v1, :cond_13

    .line 532
    mul-int/lit8 v1, v0, 0x54

    add-int/lit8 v19, v1, 0x8

    .line 533
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v1, v1, v19

    float-to-int v6, v1

    .line 534
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v19, 0x1

    aget v4, v1, v2

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v19, 0x2

    aget v1, v1, v2

    .line 535
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v3, v19, 0x3

    aget v2, v2, v3

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v3, v19, 0x4

    aget v5, v2, v3

    .line 536
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v3, v19, 0x5

    aget v20, v2, v3

    .line 539
    const/4 v3, 0x3

    if-ne v6, v14, :cond_3

    const v2, -0xc4d0

    goto :goto_2

    .line 540
    :cond_3
    if-ne v6, v13, :cond_4

    const v2, -0xcb38a7

    goto :goto_2

    .line 541
    :cond_4
    if-ne v6, v3, :cond_5

    const/16 v2, -0x6b00

    goto :goto_2

    .line 542
    :cond_5
    const v2, -0xcd521a

    .line 544
    :goto_2
    sub-float v21, v5, v1

    .line 545
    const/high16 v22, 0x41000000    # 8.0f

    cmpg-float v22, v21, v22

    if-gez v22, :cond_6

    const/high16 v21, 0x41600000    # 14.0f

    .line 546
    :cond_6
    const/4 v3, 0x4

    if-ne v6, v3, :cond_7

    const v3, 0x3faccccd    # 1.35f

    goto :goto_3

    :cond_7
    const v3, 0x3f0ccccd    # 0.55f

    :goto_3
    mul-float v21, v21, v3

    .line 547
    mul-float v21, v21, v16

    sub-float v3, v4, v21

    iget v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v23, 0x40400000    # 3.0f

    mul-float v11, v11, v23

    sub-float v11, v1, v11

    add-float v1, v4, v21

    .line 550
    and-int/lit8 v21, v15, 0x1

    if-eqz v21, :cond_8

    .line 551
    iget-object v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    invoke-virtual {v14, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 552
    iget-object v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v13, v13, v18

    invoke-virtual {v14, v13}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 553
    int-to-float v13, v7

    iget-object v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    move v12, v1

    move-object/from16 v1, p1

    move/from16 v24, v7

    move v7, v2

    move/from16 v2, v17

    move/from16 v22, v0

    move/from16 v25, v10

    const/4 v0, 0x3

    move v10, v3

    move v3, v13

    move v13, v5

    move/from16 v26, v6

    move-object v6, v14

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    goto :goto_4

    .line 550
    :cond_8
    move/from16 v22, v0

    move v12, v1

    move v13, v5

    move/from16 v26, v6

    move/from16 v24, v7

    move/from16 v25, v10

    const/4 v0, 0x3

    move v7, v2

    move v10, v3

    .line 557
    :goto_4
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    invoke-virtual {v1, v7}, Landroid/graphics/Paint;->setColor(I)V

    .line 558
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    invoke-virtual {v1, v10, v11, v12, v13}, Landroid/graphics/RectF;->set(FFFF)V

    .line 559
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v2}, Landroid/graphics/Canvas;->drawRect(Landroid/graphics/RectF;Landroid/graphics/Paint;)V

    .line 562
    and-int/lit8 v1, v15, 0x4

    if-eqz v1, :cond_b

    .line 563
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x40900000    # 4.5f

    mul-float/2addr v1, v2

    sub-float v12, v10, v1

    .line 564
    nop

    .line 565
    const/4 v1, 0x0

    cmpg-float v2, v20, v1

    if-gez v2, :cond_9

    const/16 v20, 0x0

    :cond_9
    cmpl-float v1, v20, v18

    if-lez v1, :cond_a

    move/from16 v20, v18

    .line 566
    :cond_a
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v14, 0x3fc00000    # 1.5f

    mul-float/2addr v1, v14

    sub-float v2, v12, v1

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v3, v11

    move v4, v12

    move v5, v13

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 567
    const/high16 v1, 0x437f0000    # 255.0f

    sub-float v2, v18, v20

    mul-float/2addr v2, v1

    float-to-int v1, v2

    const/high16 v2, 0x435c0000    # 220.0f

    mul-float v2, v2, v20

    float-to-int v2, v2

    const/16 v3, 0x28

    invoke-static {v1, v2, v3}, Landroid/graphics/Color;->rgb(III)I

    move-result v1

    .line 568
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    invoke-virtual {v2, v1}, Landroid/graphics/Paint;->setColor(I)V

    .line 569
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v14

    sub-float v2, v12, v1

    sub-float v5, v13, v11

    mul-float v5, v5, v20

    sub-float v3, v13, v5

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v4, v12

    move v5, v13

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 573
    :cond_b
    and-int/lit8 v1, v15, 0x2

    if-eqz v1, :cond_10

    .line 574
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v19, 0xb

    aget v1, v1, v2

    float-to-int v1, v1

    .line 575
    const/16 v2, 0x10

    if-le v1, v2, :cond_c

    move v12, v2

    goto :goto_5

    :cond_c
    move v12, v1

    .line 576
    :goto_5
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    move/from16 v2, v26

    if-ne v2, v0, :cond_d

    const v0, -0x33001f4e

    goto :goto_6

    :cond_d
    const v0, -0x19000001

    :goto_6
    invoke-virtual {v1, v0}, Landroid/graphics/Paint;->setColor(I)V

    .line 577
    const/4 v0, 0x0

    :goto_7
    if-ge v0, v12, :cond_10

    .line 578
    add-int/lit8 v1, v19, 0xc

    mul-int/lit8 v2, v0, 0x4

    add-int/2addr v1, v2

    .line 579
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v2, v2, v1

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v4, v1, 0x1

    aget v3, v3, v4

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v5, v1, 0x2

    aget v4, v4, v5

    iget-object v5, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v1, v1, 0x3

    aget v5, v5, v1

    .line 580
    const/4 v1, 0x0

    cmpl-float v6, v2, v1

    if-nez v6, :cond_e

    cmpl-float v6, v3, v1

    if-eqz v6, :cond_f

    :cond_e
    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    .line 577
    :cond_f
    add-int/lit8 v0, v0, 0x1

    goto :goto_7

    .line 585
    :cond_10
    and-int/lit8 v0, v15, 0x8

    if-eqz v0, :cond_11

    .line 586
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v1, v19, 0x7

    aget v4, v0, v1

    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v1, v19, 0x8

    aget v5, v0, v1

    .line 587
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const/16 v1, -0x14c5

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setColor(I)V

    .line 588
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const v2, 0x3fcccccd    # 1.6f

    mul-float/2addr v1, v2

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 589
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v1, v19, 0x9

    aget v2, v0, v1

    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v19, v19, 0xa

    aget v3, v0, v19

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    .line 593
    :cond_11
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    aget-object v0, v0, v22

    .line 594
    if-eqz v0, :cond_12

    invoke-virtual {v0}, Ljava/lang/String;->length()I

    move-result v1

    if-lez v1, :cond_12

    .line 595
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v1, v7}, Landroid/graphics/Paint;->setColor(I)V

    .line 596
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v1, v0}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v1

    .line 597
    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x41700000    # 15.0f

    mul-float/2addr v2, v3

    sub-float v3, v11, v2

    add-float/2addr v1, v10

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v7, 0x40800000    # 4.0f

    mul-float/2addr v2, v7

    add-float v4, v1, v2

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v1, v1, v18

    sub-float v5, v11, v1

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v2, v10

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 598
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x40000000    # 2.0f

    mul-float/2addr v1, v2

    add-float v3, v10, v1

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v7

    sub-float/2addr v11, v1

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v3, v11, v1}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 531
    :cond_12
    add-int/lit8 v0, v22, 0x1

    move/from16 v7, v24

    move/from16 v10, v25

    const/4 v13, 0x2

    const/4 v14, 0x1

    goto/16 :goto_1

    .line 603
    :cond_13
    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v1, 0x2

    if-ne v0, v1, :cond_25

    .line 604
    invoke-direct/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 606
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1600()Ljava/lang/String;

    move-result-object v0

    .line 607
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    if-nez v0, :cond_14

    const-string v0, "KILL"

    :cond_14
    move-object v6, v0

    const/high16 v7, 0x41a00000    # 20.0f

    const v4, -0x1957e1da

    const v5, -0x1fada8

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 608
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1700()Ljava/lang/String;

    move-result-object v0

    .line 609
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_3

    const-string v10, ""

    if-nez v0, :cond_15

    move-object v6, v10

    goto :goto_8

    :cond_15
    move-object v6, v0

    :goto_8
    const/high16 v7, 0x41300000    # 11.0f

    const v4, -0x26efebe8

    const/16 v5, -0x48b3

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    :try_start_1
    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 610
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1800()Ljava/lang/String;

    move-result-object v0

    .line 611
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    if-nez v0, :cond_16

    move-object v6, v10

    goto :goto_9

    :cond_16
    move-object v6, v0

    :goto_9
    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26efebe8

    const v5, -0x6f5b52

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 612
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1900()Ljava/lang/String;

    move-result-object v0

    .line 613
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    if-nez v0, :cond_17

    move-object v6, v10

    goto :goto_a

    :cond_17
    move-object v6, v0

    :goto_a
    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26efebe8

    const v5, -0x876f64

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_3

    .line 614
    nop

    .line 615
    :try_start_2
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2000()I

    move-result v0
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_0

    goto :goto_b

    :catchall_0
    move-exception v0

    const/4 v0, 0x0

    .line 616
    :goto_b
    :try_start_3
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2100()Ljava/lang/String;

    move-result-object v1

    .line 617
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBlastMode:Landroid/graphics/RectF;

    const v11, -0x26efebe8

    const/4 v12, 0x1

    if-ne v0, v12, :cond_18

    const v2, -0x19a7e1e6

    move v4, v2

    goto :goto_c

    :cond_18
    move v4, v11

    :goto_c
    if-ne v0, v12, :cond_19

    const v0, -0x8fbd

    goto :goto_d

    :cond_19
    const v0, -0x6f5b52

    :goto_d
    move v5, v0

    .line 618
    if-nez v1, :cond_1a

    move-object v6, v10

    goto :goto_e

    :cond_1a
    move-object v6, v1

    .line 617
    :goto_e
    const/high16 v7, 0x41280000    # 10.5f

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V
    :try_end_3
    .catchall {:try_start_3 .. :try_end_3} :catchall_3

    .line 619
    nop

    .line 620
    :try_start_4
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2200()Z

    move-result v0
    :try_end_4
    .catchall {:try_start_4 .. :try_end_4} :catchall_1

    goto :goto_f

    :catchall_1
    move-exception v0

    const/4 v0, 0x0

    .line 621
    :goto_f
    :try_start_5
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2300()Ljava/lang/String;

    move-result-object v1

    .line 622
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBoomNow:Landroid/graphics/RectF;

    if-eqz v0, :cond_1b

    const v2, -0x1957c400

    goto :goto_10

    :cond_1b
    const v2, -0x26aed5f4

    :goto_10
    move v4, v2

    if-eqz v0, :cond_1c

    const/16 v0, -0x2ab1

    goto :goto_11

    :cond_1c
    const/16 v0, -0x58da

    :goto_11
    move v5, v0

    .line 623
    if-nez v1, :cond_1d

    const-string v0, "BOOM"

    move-object v6, v0

    goto :goto_12

    :cond_1d
    move-object v6, v1

    .line 622
    :goto_12
    const/high16 v7, 0x41280000    # 10.5f

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 624
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2400()Ljava/lang/String;

    move-result-object v0

    .line 625
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    if-nez v0, :cond_1e

    move-object v6, v10

    goto :goto_13

    :cond_1e
    move-object v6, v0

    :goto_13
    const/high16 v7, 0x41200000    # 10.0f

    const v4, -0x26efebe8

    const v5, -0x876f64

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 626
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2500()Ljava/lang/String;

    move-result-object v0

    .line 627
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    if-nez v0, :cond_1f

    move-object v6, v10

    goto :goto_14

    :cond_1f
    move-object v6, v0

    :goto_14
    const/high16 v7, 0x41200000    # 10.0f

    const v4, -0x26efebe8

    const v5, -0x605726

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 628
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    const-string v6, "\u89e3\u5c01\u5e76\u5237\u65b0\u8054\u673a"

    const/high16 v7, 0x41380000    # 11.5f

    const v4, -0x26e7d7d0

    const v5, -0x876f64

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 629
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    invoke-virtual {v0}, Landroid/graphics/RectF;->width()F

    move-result v0
    :try_end_5
    .catchall {:try_start_5 .. :try_end_5} :catchall_3

    const/4 v1, 0x0

    cmpl-float v0, v0, v1

    if-lez v0, :cond_24

    .line 630
    nop

    .line 631
    :try_start_6
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$500()Z

    move-result v14
    :try_end_6
    .catchall {:try_start_6 .. :try_end_6} :catchall_2

    goto :goto_15

    :catchall_2
    move-exception v0

    move v14, v12

    .line 632
    :goto_15
    :try_start_7
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    if-eqz v14, :cond_20

    const v0, -0x26e5dfdc

    move v4, v0

    goto :goto_16

    :cond_20
    move v4, v11

    :goto_16
    if-eqz v14, :cond_21

    const v0, -0x4f413b

    goto :goto_17

    :cond_21
    const v0, -0x9f8275

    :goto_17
    move v5, v0

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    .line 633
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2600()Ljava/lang/String;

    move-result-object v1

    if-nez v1, :cond_22

    const-string v1, "GFX"

    goto :goto_18

    :cond_22
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2600()Ljava/lang/String;

    move-result-object v1

    :goto_18
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    if-eqz v14, :cond_23

    const-string v1, ":\u5f00"

    goto :goto_19

    :cond_23
    const-string v1, ":\u5173"

    :goto_19
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    .line 632
    const/high16 v7, 0x41280000    # 10.5f

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 635
    :cond_24
    invoke-direct/range {p0 .. p1}, Lcom/gnsj/GnsjBridge$OverlayView;->drawRosterPanel(Landroid/graphics/Canvas;)V

    .line 636
    goto :goto_1b

    .line 637
    :cond_25
    invoke-direct/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 638
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    const-string v6, "\u89e3\u5c01/\u5237\u65b0\u8054\u673a"

    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26e7d7d0

    const v5, -0x876f64

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    goto :goto_1b

    .line 516
    :cond_26
    :goto_1a
    const-wide/16 v0, 0x32

    invoke-virtual {v8, v0, v1}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidateDelayed(J)V
    :try_end_7
    .catchall {:try_start_7 .. :try_end_7} :catchall_3

    return-void

    .line 640
    :catchall_3
    move-exception v0

    :goto_1b
    nop

    .line 641
    const-wide/16 v0, 0x1e

    invoke-virtual {v8, v0, v1}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidateDelayed(J)V

    .line 642
    return-void
.end method

.method protected onSizeChanged(IIII)V
    .locals 0

    .line 299
    invoke-super {p0, p1, p2, p3, p4}, Landroid/view/View;->onSizeChanged(IIII)V

    .line 300
    :try_start_0
    invoke-static {p1, p2}, Lcom/gnsj/GnsjBridge;->access$300(II)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_0

    :catchall_0
    move-exception p1

    .line 301
    :goto_0
    return-void
.end method

.method public onTouchEvent(Landroid/view/MotionEvent;)Z
    .locals 9

    .line 305
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 306
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getX()F

    move-result v0

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getY()F

    move-result v1

    .line 307
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getActionMasked()I

    move-result p1

    .line 310
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    invoke-virtual {v2}, Landroid/graphics/RectF;->width()F

    move-result v2

    const/4 v3, 0x0

    cmpl-float v2, v2, v3

    const/4 v4, 0x0

    const/4 v5, 0x1

    if-lez v2, :cond_2

    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    invoke-virtual {v2, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v2

    if-eqz v2, :cond_2

    .line 311
    if-nez p1, :cond_1

    .line 313
    :try_start_0
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$400()V

    .line 314
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$500()Z

    move-result p1

    .line 315
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object v0

    const-string v1, "gnsj_beauty_gfx"

    invoke-virtual {v0, v1, v4}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v0

    const-string v1, "on"

    invoke-interface {v0, v1, p1}, Landroid/content/SharedPreferences$Editor;->putBoolean(Ljava/lang/String;Z)Landroid/content/SharedPreferences$Editor;

    move-result-object v0

    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 316
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object v0

    .line 317
    if-eqz p1, :cond_0

    const-string p1, "\u5149\u5f71\u7f8e\u5316\u5df2\u5f00\u542f\uff08\u6696\u9633/\u9634\u5f71\u589e\u5f3a/\u5404\u5411\u5f02\u6027\u8fc7\u6ee4\uff09"

    goto :goto_0

    :cond_0
    const-string p1, "\u5149\u5f71\u7f8e\u5316\u5df2\u5173\u95ed\uff08\u5df2\u6062\u590d\u539f\u7248\u5149\u7167\u53c2\u6570\uff09"

    .line 316
    :goto_0
    invoke-static {v0, p1, v4}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p1

    .line 318
    invoke-virtual {p1}, Landroid/widget/Toast;->show()V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_1

    .line 319
    :catchall_0
    move-exception p1

    :goto_1
    nop

    .line 320
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidate()V

    .line 322
    :cond_1
    return v5

    .line 326
    :cond_2
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    invoke-virtual {v2, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v2

    if-eqz v2, :cond_4

    .line 327
    if-nez p1, :cond_3

    .line 329
    :try_start_1
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$600()V

    .line 330
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object p1

    const-string v0, "\u6b63\u5728\u89e3\u5c01\u5e76\u5237\u65b0\u8054\u673a\uff0c\u65e0\u9700\u8fdb\u5355\u673a\u2026"

    invoke-static {p1, v0, v4}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p1

    invoke-virtual {p1}, Landroid/widget/Toast;->show()V
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_1

    goto :goto_2

    .line 331
    :catchall_1
    move-exception p1

    :goto_2
    nop

    .line 332
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidate()V

    .line 334
    :cond_3
    return v5

    .line 336
    :cond_4
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v6, 0x2

    if-eq v2, v6, :cond_5

    return v4

    .line 339
    :cond_5
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    invoke-virtual {v2, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v2

    const/4 v7, 0x3

    const/high16 v8, -0x40800000    # -1.0f

    if-eqz v2, :cond_15

    .line 340
    if-nez p1, :cond_f

    .line 341
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_6

    .line 342
    iget-boolean p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    xor-int/2addr p1, v5

    iput-boolean p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    .line 343
    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 344
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 345
    return v5

    .line 347
    :cond_6
    iget-boolean p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    if-nez p1, :cond_7

    return v5

    .line 348
    :cond_7
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_8

    .line 349
    :try_start_2
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$700()V
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_2

    goto :goto_3

    :catchall_2
    move-exception p1

    .line 350
    :goto_3
    return v5

    .line 352
    :cond_8
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_a

    .line 353
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    if-lez p1, :cond_9

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    sub-int/2addr p1, v5

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 354
    :cond_9
    return v5

    .line 356
    :cond_a
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_c

    .line 357
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->totalPages()I

    move-result v0

    sub-int/2addr v0, v5

    if-ge p1, v0, :cond_b

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    add-int/2addr p1, v5

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 358
    :cond_b
    return v5

    .line 360
    :cond_c
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_d

    .line 361
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->jumpToSelectedPage()V

    .line 362
    return v5

    .line 364
    :cond_d
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    cmpl-float p1, v1, p1

    if-ltz p1, :cond_e

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsBottom:F

    cmpg-float p1, v1, p1

    if-gtz p1, :cond_e

    .line 365
    iput v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 366
    return v5

    .line 368
    :cond_e
    return v5

    .line 370
    :cond_f
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    cmpl-float v2, v2, v3

    if-ltz v2, :cond_14

    .line 371
    if-eq p1, v5, :cond_10

    if-ne p1, v7, :cond_14

    .line 372
    :cond_10
    if-ne p1, v5, :cond_13

    iget-boolean p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    if-eqz p1, :cond_13

    .line 373
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    sub-float/2addr v0, p1

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    sub-float/2addr v1, p1

    .line 374
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->totalPages()I

    move-result p1

    .line 375
    invoke-static {v1}, Ljava/lang/Math;->abs(F)F

    move-result v2

    const/high16 v4, 0x42000000    # 32.0f

    iget v6, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v4

    cmpl-float v2, v2, v6

    if-lez v2, :cond_12

    invoke-static {v1}, Ljava/lang/Math;->abs(F)F

    move-result v2

    invoke-static {v0}, Ljava/lang/Math;->abs(F)F

    move-result v4

    cmpl-float v2, v2, v4

    if-lez v2, :cond_12

    .line 377
    cmpg-float v0, v1, v3

    if-gez v0, :cond_11

    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    sub-int/2addr p1, v5

    if-ge v0, p1, :cond_11

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    add-int/2addr p1, v5

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    goto :goto_4

    .line 378
    :cond_11
    cmpl-float p1, v1, v3

    if-lez p1, :cond_13

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    if-lez p1, :cond_13

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    sub-int/2addr p1, v5

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    goto :goto_4

    .line 379
    :cond_12
    float-to-double v2, v0

    float-to-double v0, v1

    invoke-static {v2, v3, v0, v1}, Ljava/lang/Math;->hypot(DD)D

    move-result-wide v0

    const/high16 p1, 0x41900000    # 18.0f

    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, p1

    float-to-double v2, v2

    cmpg-double p1, v0, v2

    if-gez p1, :cond_13

    .line 381
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    sub-float/2addr p1, v0

    const/high16 v0, 0x42140000    # 37.0f

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v0

    div-float/2addr p1, v1

    float-to-double v0, p1

    invoke-static {v0, v1}, Ljava/lang/Math;->floor(D)D

    move-result-wide v0

    double-to-int p1, v0

    .line 382
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    invoke-static {v5, v1}, Ljava/lang/Math;->max(II)I

    move-result v1

    mul-int/2addr v0, v1

    add-int/2addr v0, p1

    .line 383
    if-ltz p1, :cond_13

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    if-ge p1, v1, :cond_13

    if-ltz v0, :cond_13

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    if-ge v0, p1, :cond_13

    .line 384
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    mul-int/lit8 v0, v0, 0xa

    aget p1, p1, v0

    float-to-int p1, p1

    .line 385
    if-lez p1, :cond_13

    .line 386
    :try_start_3
    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$800(I)V
    :try_end_3
    .catchall {:try_start_3 .. :try_end_3} :catchall_3

    goto :goto_4

    :catchall_3
    move-exception p1

    .line 391
    :cond_13
    :goto_4
    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 394
    :cond_14
    return v5

    .line 395
    :cond_15
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    cmpl-float v2, v2, v3

    if-ltz v2, :cond_16

    .line 396
    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 399
    :cond_16
    if-eqz p1, :cond_19

    .line 401
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    .line 402
    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    .line 403
    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBlastMode:Landroid/graphics/RectF;

    .line 404
    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBoomNow:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_18

    :cond_17
    move v4, v5

    .line 401
    :cond_18
    return v4

    .line 407
    :cond_19
    :try_start_4
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1a

    invoke-static {v5}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    return v5

    .line 408
    :cond_1a
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1b

    invoke-static {v6}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    return v5

    .line 409
    :cond_1b
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1c

    invoke-static {v7}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    return v5

    .line 410
    :cond_1c
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1d

    const/4 p1, 0x4

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    return v5

    .line 411
    :cond_1d
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBlastMode:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1e

    .line 412
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1000()I

    move-result p1
    :try_end_4
    .catchall {:try_start_4 .. :try_end_4} :catchall_5

    .line 414
    :try_start_5
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object v0

    const-string v1, "gnsj_scav_modes"

    invoke-virtual {v0, v1, v4}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v0

    const-string v1, "blast_mode"

    invoke-interface {v0, v1, p1}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;

    move-result-object p1

    invoke-interface {p1}, Landroid/content/SharedPreferences$Editor;->apply()V
    :try_end_5
    .catchall {:try_start_5 .. :try_end_5} :catchall_4

    goto :goto_5

    .line 415
    :catchall_4
    move-exception p1

    :goto_5
    nop

    .line 416
    :try_start_6
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidate()V

    .line 417
    return v5

    .line 419
    :cond_1e
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBoomNow:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1f

    const/16 p1, 0x8

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidate()V

    return v5

    .line 420
    :cond_1f
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_20

    const/4 p1, 0x5

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidate()V

    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object p1

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$1100(Landroid/content/Context;)V

    return v5

    .line 421
    :cond_20
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_21

    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->showCustomDevDialog()V
    :try_end_6
    .catchall {:try_start_6 .. :try_end_6} :catchall_5

    return v5

    .line 422
    :catchall_5
    move-exception p1

    :cond_21
    nop

    .line 423
    return v4
.end method
