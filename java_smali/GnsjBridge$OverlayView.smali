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

    .line 173
    invoke-direct {p0, p1}, Landroid/view/View;-><init>(Landroid/content/Context;)V

    .line 123
    const/16 p1, 0x1a48

    new-array p1, p1, [F

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    .line 124
    const/16 p1, 0x50

    new-array p1, p1, [Ljava/lang/String;

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    .line 126
    new-instance p1, Landroid/graphics/Paint;

    const/4 v0, 0x1

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    .line 127
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    .line 128
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    .line 129
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1}, Landroid/graphics/Paint;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    .line 130
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    .line 131
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    .line 132
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    .line 133
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    .line 134
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    .line 135
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    .line 137
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    .line 138
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    .line 139
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    .line 140
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    .line 141
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    .line 142
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    .line 143
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    .line 144
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    .line 149
    const/16 p1, 0x280

    new-array p1, p1, [F

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    .line 150
    const/16 p1, 0x40

    new-array p1, p1, [Ljava/lang/String;

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rNames:[Ljava/lang/String;

    .line 151
    const/4 p1, 0x0

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    .line 152
    const/4 v1, -0x1

    iput v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfHp:I

    .line 153
    const-wide/16 v2, 0x0

    iput-wide v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rLastFetch:J

    .line 154
    iput-boolean v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    .line 155
    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 156
    const/4 v2, 0x6

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    .line 157
    const/4 v2, 0x0

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsBottom:F

    .line 158
    const/high16 v2, -0x40800000    # -1.0f

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 159
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    .line 160
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    .line 161
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfBox:Landroid/graphics/RectF;

    .line 162
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    .line 163
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    .line 164
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    .line 165
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    .line 166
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

    .line 170
    new-instance v2, Landroid/graphics/RectF;

    invoke-direct {v2}, Landroid/graphics/RectF;-><init>()V

    iput-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    .line 174
    iput p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    .line 175
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getResources()Landroid/content/res/Resources;

    move-result-object p2

    invoke-virtual {p2}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object p2

    iget p2, p2, Landroid/util/DisplayMetrics;->density:F

    iput p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    .line 176
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setWillNotDraw(Z)V

    .line 177
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setFocusable(Z)V

    .line 178
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setClickable(Z)V

    .line 179
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setBackgroundColor(I)V

    .line 181
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 182
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    iget p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const v2, 0x3fcccccd    # 1.6f

    mul-float/2addr p2, v2

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 184
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 185
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const p2, 0x3f8ccccd    # 1.1f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, p2

    invoke-virtual {p1, v3}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 187
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 188
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    const/high16 p2, 0x3fc00000    # 1.5f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, p2

    invoke-virtual {p1, v3}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 189
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    const p2, -0x19000001

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 191
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 192
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    const/high16 p2, -0x67000000

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 194
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 196
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 197
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    const/high16 p2, 0x41280000    # 10.5f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, p2

    invoke-virtual {p1, v3}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 198
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {p1, v0}, Landroid/graphics/Paint;->setFakeBoldText(Z)V

    .line 200
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 201
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    const/high16 p2, -0x78000000

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 203
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 204
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    iget p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p2, v2

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 206
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 207
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {p1, v1}, Landroid/graphics/Paint;->setColor(I)V

    .line 208
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {p1, v0}, Landroid/graphics/Paint;->setFakeBoldText(Z)V

    .line 209
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 211
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 212
    return-void
.end method

.method private dirStr(F)Ljava/lang/String;
    .locals 3

    .line 610
    invoke-static {p1}, Ljava/lang/Math;->abs(F)F

    move-result v0

    .line 611
    const/high16 v1, 0x41400000    # 12.0f

    cmpg-float v1, v0, v1

    if-gez v1, :cond_0

    const-string p1, "\u6b63\u524d"

    return-object p1

    .line 612
    :cond_0
    const/high16 v1, 0x43280000    # 168.0f

    cmpl-float v1, v0, v1

    if-lez v1, :cond_1

    const-string p1, "\u6b63\u540e"

    return-object p1

    .line 613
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

    .line 479
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v0, p3}, Landroid/graphics/Paint;->setColor(I)V

    .line 480
    iget p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v0, 0x41000000    # 8.0f

    mul-float/2addr p3, v0

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v0

    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {p1, p2, p3, v1, v2}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 481
    iget-object p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {p3, p4}, Landroid/graphics/Paint;->setColor(I)V

    .line 482
    iget p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p3, v0

    iget p4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p4, v0

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {p1, p2, p3, p4, v0}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 483
    invoke-direct {p0, p1, p2, p5, p6}, Lcom/gnsj/GnsjBridge$OverlayView;->drawCentered(Landroid/graphics/Canvas;Landroid/graphics/RectF;Ljava/lang/String;F)V

    .line 484
    return-void
.end method

.method private drawCentered(Landroid/graphics/Canvas;Landroid/graphics/RectF;Ljava/lang/String;F)V
    .locals 2

    .line 471
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p4, v1

    invoke-virtual {v0, p4}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 472
    iget-object p4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object v0, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;

    invoke-virtual {p4, v0}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 473
    invoke-virtual {p2}, Landroid/graphics/RectF;->width()F

    move-result p4

    const/high16 v0, 0x41200000    # 10.0f

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v0

    sub-float/2addr p4, v1

    invoke-direct {p0, p3, p4}, Lcom/gnsj/GnsjBridge$OverlayView;->fitText(Ljava/lang/String;F)Ljava/lang/String;

    move-result-object p3

    .line 474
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

    .line 475
    invoke-virtual {p2}, Landroid/graphics/RectF;->centerX()F

    move-result p2

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {p1, p3, p2, p4, v0}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 476
    return-void
.end method

.method private drawRosterPanel(Landroid/graphics/Canvas;)V
    .locals 36

    .line 617
    move-object/from16 v8, p0

    move-object/from16 v9, p1

    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    move-result-wide v0

    .line 618
    iget-wide v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rLastFetch:J

    sub-long v2, v0, v2

    const-wide/16 v4, 0x64

    cmp-long v2, v2, v4

    if-gez v2, :cond_0

    iget-wide v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rLastFetch:J

    const-wide/16 v4, 0x0

    cmp-long v2, v2, v4

    if-nez v2, :cond_1

    .line 619
    :cond_0
    iput-wide v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rLastFetch:J

    .line 621
    :try_start_0
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rNames:[Ljava/lang/String;

    invoke-static {v0, v1}, Lcom/gnsj/GnsjBridge;->access$2100([F[Ljava/lang/String;)I

    move-result v0

    iput v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    .line 622
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2200()I

    move-result v0

    iput v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfHp:I
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_0

    .line 623
    :catchall_0
    move-exception v0

    :goto_0
    nop

    .line 625
    :cond_1
    invoke-direct/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->totalPages()I

    move-result v0

    .line 626
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    const/4 v10, 0x0

    if-gez v1, :cond_2

    iput v10, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 627
    :cond_2
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    if-lt v1, v0, :cond_3

    add-int/lit8 v1, v0, -0x1

    iput v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 629
    :cond_3
    nop

    .line 630
    move v1, v10

    :goto_1
    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    const/16 v11, 0x40

    if-ge v1, v2, :cond_5

    if-ge v1, v11, :cond_5

    .line 631
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    mul-int/lit8 v3, v1, 0xa

    add-int/lit8 v3, v3, 0x6

    aget v2, v2, v3

    float-to-int v2, v2

    if-eqz v2, :cond_4

    const/4 v13, 0x1

    goto :goto_2

    .line 630
    :cond_4
    add-int/lit8 v1, v1, 0x1

    goto :goto_1

    .line 634
    :cond_5
    move v13, v10

    :goto_2
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    const v2, -0x26ebe1da

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 635
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x41100000    # 9.0f

    mul-float/2addr v2, v3

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    iget-object v5, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v2, v4, v5}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 636
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    if-eqz v13, :cond_6

    const/16 v2, -0x48b3

    goto :goto_3

    :cond_6
    const v2, -0xbd5a0b

    :goto_3
    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 637
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    const v2, 0x3fe66666    # 1.8f

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v2

    invoke-virtual {v1, v4}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 638
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, v3

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v2, v4, v3}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 640
    iget-boolean v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    const-string v2, "\u73a9\u5bb6HP/ID\u8868("

    if-eqz v1, :cond_7

    .line 641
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

    .line 642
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

    .line 643
    :goto_4
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    if-eqz v13, :cond_8

    const/16 v5, -0x48b3

    goto :goto_5

    :cond_8
    const v1, -0xb03c09

    move v5, v1

    :goto_5
    const/high16 v7, 0x41380000    # 11.5f

    const v4, -0x19eacdbe

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 644
    iget-boolean v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    if-nez v1, :cond_9

    return-void

    .line 646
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

    const v4, -0x33efd5e2    # -3.7791864E7f

    const v5, -0x994496

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 647
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    const-string v6, "\u53d6\u6d88\u52fe\u9009"

    const/high16 v7, 0x41200000    # 10.0f

    const v4, -0x33c5dcdd    # -4.8794764E7f

    const/16 v5, -0x7580

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 649
    move v7, v10

    :goto_7
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    if-ge v7, v1, :cond_25

    .line 650
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    mul-int/2addr v1, v2

    add-int/2addr v1, v7

    .line 651
    if-ltz v1, :cond_24

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    if-ge v1, v2, :cond_24

    if-lt v1, v11, :cond_b

    move/from16 v25, v0

    move/from16 v26, v13

    goto/16 :goto_1a

    .line 652
    :cond_b
    mul-int/lit8 v2, v1, 0xa

    .line 653
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    aget v3, v3, v2

    float-to-int v3, v3

    .line 654
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v5, v2, 0x1

    aget v4, v4, v5

    float-to-int v15, v4

    .line 655
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v5, v2, 0x2

    aget v4, v4, v5

    float-to-int v4, v4

    if-nez v4, :cond_d

    if-gtz v15, :cond_c

    goto :goto_8

    :cond_c
    move/from16 v16, v10

    goto :goto_9

    :cond_d
    :goto_8
    const/16 v16, 0x1

    .line 656
    :goto_9
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v5, v2, 0x3

    aget v17, v4, v5

    .line 657
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v5, v2, 0x4

    aget v6, v4, v5

    .line 658
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v5, v2, 0x5

    aget v4, v4, v5

    float-to-int v5, v4

    .line 659
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v18, v2, 0x6

    aget v4, v4, v18

    float-to-int v4, v4

    if-eqz v4, :cond_e

    const/16 v18, 0x1

    goto :goto_a

    :cond_e
    move/from16 v18, v10

    .line 660
    :goto_a
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v19, v2, 0x7

    aget v4, v4, v19

    float-to-int v4, v4

    .line 661
    iget-object v10, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    add-int/lit8 v2, v2, 0x8

    aget v10, v10, v2

    .line 662
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    aget-object v2, v2, v7

    .line 663
    invoke-virtual {v2}, Landroid/graphics/RectF;->width()F

    move-result v20

    const/4 v11, 0x0

    cmpg-float v20, v20, v11

    if-gtz v20, :cond_f

    move/from16 v25, v0

    move/from16 v26, v13

    goto/16 :goto_1a

    .line 665
    :cond_f
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    if-eqz v18, :cond_10

    const v21, -0x11b5cbf0

    goto :goto_b

    :cond_10
    const v21, -0x37e9ddd4

    :goto_b
    move/from16 v12, v21

    invoke-virtual {v11, v12}, Landroid/graphics/Paint;->setColor(I)V

    .line 666
    iget v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v12, 0x40c00000    # 6.0f

    mul-float/2addr v11, v12

    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v12

    iget-object v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v9, v2, v11, v14, v12}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 667
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    if-eqz v18, :cond_11

    const/16 v12, -0x48b3

    goto :goto_c

    :cond_11
    const v12, -0xc4b3a7

    :goto_c
    invoke-virtual {v11, v12}, Landroid/graphics/Paint;->setColor(I)V

    .line 668
    iget-object v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    if-eqz v18, :cond_12

    const/high16 v12, 0x40000000    # 2.0f

    goto :goto_d

    :cond_12
    const v12, 0x3f8ccccd    # 1.1f

    :goto_d
    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v14

    invoke-virtual {v11, v12}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 669
    iget v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v12, 0x40c00000    # 6.0f

    mul-float/2addr v11, v12

    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v12

    iget-object v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {v9, v2, v11, v14, v12}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 672
    iget v11, v2, Landroid/graphics/RectF;->left:F

    const/high16 v12, 0x41500000    # 13.0f

    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v12

    add-float/2addr v11, v14

    invoke-virtual {v2}, Landroid/graphics/RectF;->centerY()F

    move-result v12

    .line 673
    iget-object v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    if-eqz v18, :cond_13

    move/from16 v24, v4

    const/16 v4, -0x48b3

    goto :goto_e

    :cond_13
    const v23, -0x6f5b52

    move/from16 v24, v4

    move/from16 v4, v23

    :goto_e
    invoke-virtual {v14, v4}, Landroid/graphics/Paint;->setColor(I)V

    .line 674
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    const v14, 0x3fcccccd    # 1.6f

    move/from16 v23, v6

    iget v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v14

    invoke-virtual {v4, v6}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 675
    const/high16 v4, 0x40d00000    # 6.5f

    iget v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v4

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {v9, v11, v12, v6, v4}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V

    .line 676
    if-eqz v18, :cond_14

    .line 677
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    const/16 v14, -0x48b3

    invoke-virtual {v4, v14}, Landroid/graphics/Paint;->setColor(I)V

    .line 678
    const v4, 0x40733333    # 3.8f

    iget v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v4

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v9, v11, v12, v6, v4}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V

    goto :goto_f

    .line 676
    :cond_14
    const/16 v14, -0x48b3

    .line 681
    :goto_f
    iget v4, v2, Landroid/graphics/RectF;->left:F

    const/high16 v6, 0x41c80000    # 25.0f

    iget v11, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v11, v6

    add-float/2addr v11, v4

    .line 682
    iget v4, v2, Landroid/graphics/RectF;->top:F

    const/high16 v6, 0x3fc00000    # 1.5f

    iget v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v6

    add-float/2addr v4, v12

    iget v6, v2, Landroid/graphics/RectF;->top:F

    const/high16 v12, 0x41780000    # 15.5f

    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v12

    add-float/2addr v6, v14

    .line 683
    iget v12, v2, Landroid/graphics/RectF;->top:F

    const/high16 v14, 0x41880000    # 17.0f

    move/from16 v25, v0

    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v0, v14

    add-float/2addr v12, v0

    iget v0, v2, Landroid/graphics/RectF;->top:F

    const/high16 v14, 0x42020000    # 32.5f

    move/from16 v26, v13

    iget v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v13, v14

    add-float/2addr v0, v13

    .line 686
    iget-object v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object v14, Landroid/graphics/Paint$Align;->LEFT:Landroid/graphics/Paint$Align;

    invoke-virtual {v13, v14}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 687
    iget-object v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/4 v14, 0x1

    invoke-virtual {v13, v14}, Landroid/graphics/Paint;->setFakeBoldText(Z)V

    .line 688
    iget-object v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/high16 v22, 0x41380000    # 11.5f

    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v14, v14, v22

    invoke-virtual {v13, v14}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 689
    iget-object v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/4 v14, 0x1

    if-ne v5, v14, :cond_15

    const v14, -0x7e387c

    goto :goto_10

    :cond_15
    const/16 v14, -0x1412

    :goto_10
    invoke-virtual {v13, v14}, Landroid/graphics/Paint;->setColor(I)V

    .line 690
    iget-object v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rNames:[Ljava/lang/String;

    aget-object v13, v13, v1

    if-nez v13, :cond_16

    const-string v1, ""

    goto :goto_11

    :cond_16
    iget-object v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rNames:[Ljava/lang/String;

    aget-object v1, v13, v1

    .line 691
    :goto_11
    const/high16 v13, 0x42d80000    # 108.0f

    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v13

    invoke-direct {v8, v1, v14}, Lcom/gnsj/GnsjBridge$OverlayView;->fitText(Ljava/lang/String;F)Ljava/lang/String;

    move-result-object v1

    .line 692
    add-float/2addr v4, v6

    const/high16 v13, 0x3f000000    # 0.5f

    mul-float/2addr v4, v13

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v6}, Landroid/graphics/Paint;->descent()F

    move-result v6

    iget-object v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v14}, Landroid/graphics/Paint;->ascent()F

    move-result v14

    add-float/2addr v6, v14

    mul-float/2addr v6, v13

    sub-float v6, v4, v6

    .line 693
    iget-object v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v11, v6, v14}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 694
    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v6, v1}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v1

    add-float/2addr v1, v11

    const/high16 v6, 0x40800000    # 4.0f

    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v6

    add-float/2addr v1, v14

    .line 695
    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v27, 0x41280000    # 10.5f

    mul-float v14, v14, v27

    invoke-virtual {v6, v14}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 696
    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const v14, -0x7f2116

    invoke-virtual {v6, v14}, Landroid/graphics/Paint;->setColor(I)V

    .line 697
    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v6}, Landroid/graphics/Paint;->descent()F

    move-result v6

    iget-object v14, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v14}, Landroid/graphics/Paint;->ascent()F

    move-result v14

    add-float/2addr v6, v14

    mul-float/2addr v6, v13

    sub-float v14, v4, v6

    .line 698
    new-instance v4, Ljava/lang/StringBuilder;

    invoke-direct {v4}, Ljava/lang/StringBuilder;-><init>()V

    const-string v6, "#"

    invoke-virtual {v4, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v4

    invoke-virtual {v4, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v3, v1, v14, v4}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 701
    if-eqz v16, :cond_17

    const v1, -0x616162

    :goto_12
    move v6, v1

    goto :goto_13

    :cond_17
    const/16 v1, 0x3c

    if-le v15, v1, :cond_18

    const v1, -0xcb38a7

    goto :goto_12

    :cond_18
    const/16 v1, 0x19

    if-le v15, v1, :cond_19

    const/16 v1, -0x4d00

    goto :goto_12

    :cond_19
    const v1, -0xc4d0

    goto :goto_12

    .line 702
    :goto_13
    if-eqz v16, :cond_1a

    const/16 v28, 0x0

    goto :goto_14

    :cond_1a
    int-to-float v1, v15

    const/high16 v3, 0x42c80000    # 100.0f

    div-float/2addr v1, v3

    const/high16 v3, 0x3f800000    # 1.0f

    invoke-static {v3, v1}, Ljava/lang/Math;->min(FF)F

    move-result v1

    const/4 v3, 0x0

    invoke-static {v3, v1}, Ljava/lang/Math;->max(FF)F

    move-result v1

    move/from16 v28, v1

    .line 703
    :goto_14
    const/high16 v1, 0x42600000    # 56.0f

    iget v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v1

    add-float v29, v11, v3

    .line 704
    iget v1, v2, Landroid/graphics/RectF;->top:F

    const/high16 v3, 0x41ac0000    # 21.5f

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    add-float v30, v1, v4

    iget v1, v2, Landroid/graphics/RectF;->top:F

    const/high16 v3, 0x41dc0000    # 27.5f

    iget v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    add-float v31, v1, v4

    .line 705
    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move-object v3, v2

    move v2, v11

    move-object/from16 v32, v3

    move/from16 v3, v30

    move-object/from16 v33, v4

    move/from16 v4, v29

    move/from16 v34, v5

    move/from16 v5, v31

    move v13, v6

    move/from16 v35, v23

    move-object/from16 v6, v33

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 706
    const/4 v1, 0x0

    cmpl-float v1, v28, v1

    if-lez v1, :cond_1b

    .line 707
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    invoke-virtual {v1, v13}, Landroid/graphics/Paint;->setColor(I)V

    .line 708
    sub-float v1, v29, v11

    mul-float v1, v1, v28

    add-float v4, v11, v1

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v2, v11

    move/from16 v3, v30

    move/from16 v5, v31

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 710
    :cond_1b
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/high16 v2, 0x41200000    # 10.0f

    iget v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v2

    invoke-virtual {v1, v3}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 711
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v1, v13}, Landroid/graphics/Paint;->setColor(I)V

    .line 712
    if-eqz v16, :cond_1c

    const-string v1, "\u9635\u4ea1"

    goto :goto_15

    :cond_1c
    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "HP"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1, v15}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    .line 713
    :goto_15
    add-float/2addr v12, v0

    const/high16 v0, 0x3f000000    # 0.5f

    mul-float/2addr v12, v0

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v2}, Landroid/graphics/Paint;->descent()F

    move-result v2

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v3}, Landroid/graphics/Paint;->ascent()F

    move-result v3

    add-float/2addr v2, v3

    mul-float/2addr v2, v0

    sub-float/2addr v12, v2

    .line 714
    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x40a00000    # 5.0f

    mul-float/2addr v0, v2

    add-float v0, v29, v0

    .line 715
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v0, v12, v3}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 716
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v3, v1}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v1

    add-float/2addr v0, v1

    const/high16 v1, 0x40400000    # 3.0f

    iget v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v1

    add-float/2addr v0, v3

    .line 717
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v4, 0x41180000    # 9.5f

    mul-float/2addr v3, v4

    invoke-virtual {v1, v3}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 718
    if-eqz v18, :cond_1d

    .line 719
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/16 v3, -0x2ab1

    invoke-virtual {v1, v3}, Landroid/graphics/Paint;->setColor(I)V

    .line 720
    const-string v1, "\u5df2\u9009"

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v0, v12, v3}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    goto :goto_16

    .line 721
    :cond_1d
    and-int/lit8 v1, v24, 0x2

    if-eqz v1, :cond_1e

    .line 722
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/16 v3, -0x759b

    invoke-virtual {v1, v3}, Landroid/graphics/Paint;->setColor(I)V

    .line 723
    const-string v1, "\u5f3a\u538b"

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v0, v12, v3}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    goto :goto_16

    .line 724
    :cond_1e
    and-int/lit8 v1, v24, 0x1

    if-eqz v1, :cond_1f

    .line 725
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/16 v3, -0xe8a

    invoke-virtual {v1, v3}, Landroid/graphics/Paint;->setColor(I)V

    .line 726
    const-string v1, "\u6253\u51fb"

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v0, v12, v3}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 730
    :cond_1f
    :goto_16
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object v1, Landroid/graphics/Paint$Align;->RIGHT:Landroid/graphics/Paint$Align;

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 731
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v1, v1, v27

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 732
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/16 v1, -0x1f7e

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setColor(I)V

    .line 733
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    invoke-static/range {v17 .. v17}, Ljava/lang/Math;->round(F)I

    move-result v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "m "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    move/from16 v1, v35

    invoke-direct {v8, v1}, Lcom/gnsj/GnsjBridge$OverlayView;->dirStr(F)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    .line 734
    move-object/from16 v1, v32

    iget v3, v1, Landroid/graphics/RectF;->right:F

    iget v5, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v6, 0x40c00000    # 6.0f

    mul-float/2addr v5, v6

    sub-float/2addr v3, v5

    iget-object v5, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v3, v14, v5}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 736
    new-instance v0, Ljava/lang/StringBuilder;

    move/from16 v3, v34

    const/4 v5, 0x1

    if-ne v3, v5, :cond_20

    const-string v5, "\u961f\u53cb"

    goto :goto_17

    :cond_20
    const-string v5, "\u654c\u65b9"

    :goto_17
    invoke-direct {v0, v5}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    .line 737
    cmpl-float v2, v10, v2

    const-string v5, "m"

    if-ltz v2, :cond_21

    const-string v2, " \u4e0a+"

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-static {v10}, Ljava/lang/Math;->round(F)I

    move-result v6

    invoke-virtual {v2, v6}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    goto :goto_18

    .line 738
    :cond_21
    const/high16 v2, -0x3f600000    # -5.0f

    cmpg-float v2, v10, v2

    if-gtz v2, :cond_22

    const-string v2, " \u4e0b"

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    neg-float v6, v10

    invoke-static {v6}, Ljava/lang/Math;->round(F)I

    move-result v6

    invoke-virtual {v2, v6}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 739
    :cond_22
    :goto_18
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v5, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v4

    invoke-virtual {v2, v5}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 740
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/4 v4, 0x1

    if-ne v3, v4, :cond_23

    const v14, -0x7e387c

    goto :goto_19

    :cond_23
    const v14, -0x106566

    :goto_19
    invoke-virtual {v2, v14}, Landroid/graphics/Paint;->setColor(I)V

    .line 741
    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    iget v1, v1, Landroid/graphics/RectF;->right:F

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x40c00000    # 6.0f

    mul-float/2addr v2, v3

    sub-float/2addr v1, v2

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v1, v12, v2}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    goto :goto_1a

    .line 651
    :cond_24
    move/from16 v25, v0

    move/from16 v26, v13

    .line 649
    :goto_1a
    add-int/lit8 v7, v7, 0x1

    move/from16 v0, v25

    move/from16 v13, v26

    const/4 v10, 0x0

    const/16 v11, 0x40

    goto/16 :goto_7

    .line 744
    :cond_25
    move/from16 v25, v0

    move/from16 v26, v13

    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object v1, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;

    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 745
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    const-string v6, "\u4e0a\u4e00\u9875"

    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26e1d9d0

    const v5, -0x6f5b52

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 746
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    if-eqz v26, :cond_26

    const/16 v5, -0x48b3

    goto :goto_1b

    :cond_26
    const v0, -0x9b4a0a

    move v5, v0

    :goto_1b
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

    move/from16 v1, v25

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    .line 747
    if-eqz v26, :cond_27

    const-string v1, "\u9875\u00b7\u5b9a\u4f4d"

    goto :goto_1c

    :cond_27
    const-string v1, "\u9875(\u6ed1)"

    :goto_1c
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    .line 746
    const v4, -0x26e1d9d0

    const/high16 v7, 0x41200000    # 10.0f

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 748
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    const-string v6, "\u4e0b\u4e00\u9875"

    const/high16 v7, 0x41280000    # 10.5f

    const v5, -0x6f5b52

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 749
    return-void
.end method

.method private fitText(Ljava/lang/String;F)Ljava/lang/String;
    .locals 4

    .line 462
    if-nez p1, :cond_0

    const-string p1, ""

    .line 463
    :cond_0
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {v0, p1}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v0

    cmpg-float v0, v0, p2

    if-gtz v0, :cond_1

    return-object p1

    .line 464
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

    .line 465
    invoke-virtual {p1}, Ljava/lang/String;->length()I

    move-result v0

    sub-int/2addr v0, v2

    const/4 v1, 0x0

    invoke-virtual {p1, v1, v0}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object p1

    goto :goto_0

    .line 467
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

    .line 407
    const/4 v0, 0x0

    move v1, v0

    :goto_0
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    if-ge v1, v2, :cond_1

    const/16 v2, 0x40

    if-ge v1, v2, :cond_1

    .line 408
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    mul-int/lit8 v3, v1, 0xa

    add-int/lit8 v3, v3, 0x6

    aget v2, v2, v3

    float-to-int v2, v2

    if-eqz v2, :cond_0

    .line 409
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    const/4 v2, 0x1

    invoke-static {v2, v0}, Ljava/lang/Math;->max(II)I

    move-result v0

    div-int/2addr v1, v0

    iput v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 410
    return-void

    .line 407
    :cond_0
    add-int/lit8 v1, v1, 0x1

    goto :goto_0

    .line 414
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

    .line 415
    :catchall_0
    move-exception v0

    :goto_1
    nop

    .line 416
    return-void
.end method

.method private layoutRoster()V
    .locals 17

    .line 234
    move-object/from16 v0, p0

    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getWidth()I

    move-result v1

    int-to-float v1, v1

    .line 235
    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getHeight()I

    move-result v2

    int-to-float v2, v2

    .line 236
    const/4 v3, 0x0

    cmpg-float v4, v1, v3

    if-gtz v4, :cond_0

    const/high16 v1, 0x44870000    # 1080.0f

    iget v4, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v4

    .line 237
    :cond_0
    cmpg-float v4, v2, v3

    if-gtz v4, :cond_1

    const v2, 0x43c48000    # 393.0f

    iget v4, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, v4

    .line 238
    :cond_1
    const/high16 v4, 0x439f0000    # 318.0f

    iget v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v4

    .line 239
    const/high16 v4, 0x41200000    # 10.0f

    iget v6, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v4

    sub-float/2addr v1, v6

    .line 240
    sub-float v4, v1, v5

    .line 241
    const/high16 v5, 0x41400000    # 12.0f

    iget v6, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v5

    .line 242
    iget-object v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    const/high16 v7, 0x41e80000    # 29.0f

    iget v8, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v7

    add-float/2addr v8, v6

    invoke-virtual {v5, v4, v6, v1, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 244
    iget-boolean v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    const/4 v7, 0x0

    const/high16 v8, 0x40400000    # 3.0f

    if-nez v5, :cond_3

    .line 245
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rSelfBox:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    .line 246
    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    iget-object v2, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    invoke-virtual {v2, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    .line 247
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

    .line 248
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

    .line 249
    iput v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    iput v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsBottom:F

    .line 250
    return-void

    .line 253
    :cond_3
    iget-object v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    iget v5, v5, Landroid/graphics/RectF;->bottom:F

    iget v9, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v10, 0x40800000    # 4.0f

    mul-float/2addr v9, v10

    add-float/2addr v5, v9

    .line 254
    const/high16 v9, 0x41c00000    # 24.0f

    iget v11, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v11, v9

    .line 255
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

    .line 256
    iget-object v9, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    const/high16 v12, 0x42d80000    # 108.0f

    iget v14, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v12

    sub-float v12, v1, v14

    iget v14, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v14, v8

    sub-float v14, v1, v14

    invoke-virtual {v9, v12, v5, v14, v13}, Landroid/graphics/RectF;->set(FFFF)V

    .line 257
    iget v9, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v9, v10

    add-float/2addr v11, v9

    add-float/2addr v5, v11

    .line 258
    iput v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    .line 260
    const/high16 v9, 0x42080000    # 34.0f

    iget v10, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v10, v9

    const/high16 v9, 0x42140000    # 37.0f

    iget v11, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v11, v9

    .line 261
    const/high16 v9, 0x41e00000    # 28.0f

    iget v12, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v12, v9

    .line 262
    const/high16 v9, 0x41000000    # 8.0f

    iget v13, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v13, v9

    sub-float/2addr v2, v13

    .line 263
    sub-float v9, v2, v12

    iget v13, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v14, 0x40a00000    # 5.0f

    mul-float/2addr v13, v14

    sub-float v13, v9, v13

    iget v15, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    sub-float/2addr v13, v15

    .line 264
    div-float/2addr v13, v11

    float-to-double v14, v13

    invoke-static {v14, v15}, Ljava/lang/Math;->floor(D)D

    move-result-wide v13

    double-to-int v13, v13

    .line 265
    const/4 v14, 0x2

    if-ge v13, v14, :cond_4

    move v13, v14

    .line 266
    :cond_4
    const/4 v14, 0x6

    if-le v13, v14, :cond_5

    move v13, v14

    .line 267
    :cond_5
    iput v13, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    .line 268
    nop

    :goto_1
    iget-object v14, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    array-length v14, v14

    if-ge v7, v14, :cond_7

    .line 269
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

    .line 270
    :cond_6
    move/from16 v16, v9

    iget-object v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowRects:[Landroid/graphics/RectF;

    aget-object v3, v3, v7

    const/4 v8, 0x0

    invoke-virtual {v3, v8, v8, v8, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 268
    :goto_2
    add-int/lit8 v7, v7, 0x1

    move v3, v8

    move/from16 v9, v16

    const/high16 v8, 0x40400000    # 3.0f

    goto :goto_1

    .line 272
    :cond_7
    move/from16 v16, v9

    add-int/lit8 v13, v13, -0x1

    int-to-float v3, v13

    mul-float/2addr v3, v11

    add-float/2addr v5, v3

    add-float/2addr v5, v10

    .line 273
    iput v5, v0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsBottom:F

    .line 274
    iget v3, v0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v7, 0x40a00000    # 5.0f

    mul-float/2addr v3, v7

    add-float/2addr v5, v3

    .line 275
    add-float v3, v5, v12

    cmpl-float v2, v3, v2

    if-lez v2, :cond_8

    move/from16 v9, v16

    goto :goto_3

    :cond_8
    move v9, v5

    .line 276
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

    .line 277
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

    .line 278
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

    .line 279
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

    .line 280
    return-void
.end method

.method private showCustomDevDialog()V
    .locals 2

    .line 420
    :try_start_0
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1100()Landroid/app/Activity;

    move-result-object v0

    if-eqz v0, :cond_0

    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1100()Landroid/app/Activity;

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

    .line 421
    :goto_0
    if-nez v0, :cond_2

    return-void

    .line 422
    :cond_2
    new-instance v1, Lcom/gnsj/GnsjBridge$OverlayView$1;

    invoke-direct {v1, p0}, Lcom/gnsj/GnsjBridge$OverlayView$1;-><init>(Lcom/gnsj/GnsjBridge$OverlayView;)V

    invoke-virtual {v0, v1}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_1

    .line 458
    :catchall_0
    move-exception v0

    :goto_1
    nop

    .line 459
    return-void
.end method

.method private totalPages()I
    .locals 3

    .line 402
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    const/4 v1, 0x1

    invoke-static {v1, v0}, Ljava/lang/Math;->max(II)I

    move-result v0

    .line 403
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    add-int/2addr v2, v0

    sub-int/2addr v2, v1

    div-int/2addr v2, v0

    invoke-static {v1, v2}, Ljava/lang/Math;->max(II)I

    move-result v0

    return v0
.end method

.method private updateRects()V
    .locals 10

    .line 215
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x41400000    # 12.0f

    mul-float/2addr v1, v2

    const/high16 v3, 0x42380000    # 46.0f

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    const/high16 v3, 0x43040000    # 132.0f

    iget v5, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v3

    const/high16 v3, 0x42c40000    # 98.0f

    iget v6, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v3

    invoke-virtual {v0, v1, v4, v5, v6}, Landroid/graphics/RectF;->set(FFFF)V

    .line 216
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    const/high16 v3, 0x42d00000    # 104.0f

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v3

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v5, 0x43700000    # 240.0f

    mul-float/2addr v3, v5

    const/high16 v6, 0x43060000    # 134.0f

    iget v7, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v7, v6

    invoke-virtual {v0, v1, v4, v3, v7}, Landroid/graphics/RectF;->set(FFFF)V

    .line 217
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v4, 0x430b0000    # 139.0f

    mul-float/2addr v3, v4

    iget v6, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v7, 0x42f80000    # 124.0f

    mul-float/2addr v6, v7

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v9, 0x43270000    # 167.0f

    mul-float/2addr v8, v9

    invoke-virtual {v0, v1, v3, v6, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 218
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x43000000    # 128.0f

    mul-float/2addr v1, v3

    iget v6, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v4

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v5

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v9

    invoke-virtual {v0, v1, v6, v4, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 219
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v6, 0x432d0000    # 173.0f

    mul-float/2addr v4, v6

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v7

    iget v7, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v9, 0x43490000    # 201.0f

    mul-float/2addr v7, v9

    invoke-virtual {v0, v1, v4, v8, v7}, Landroid/graphics/RectF;->set(FFFF)V

    .line 220
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v3

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v6

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v5

    iget v6, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v9

    invoke-virtual {v0, v1, v3, v4, v6}, Landroid/graphics/RectF;->set(FFFF)V

    .line 221
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v1, 0x2

    const/4 v3, 0x0

    if-ne v0, v1, :cond_1

    .line 222
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    const/high16 v4, 0x434f0000    # 207.0f

    iget v6, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v4

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v5

    const/high16 v7, 0x436b0000    # 235.0f

    iget v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v8, v7

    invoke-virtual {v0, v1, v6, v4, v8}, Landroid/graphics/RectF;->set(FFFF)V

    .line 223
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$200()Z

    move-result v0

    if-eqz v0, :cond_0

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    const/high16 v2, 0x43710000    # 241.0f

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v2

    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, v5

    const v4, 0x43868000    # 269.0f

    iget v5, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v5, v4

    invoke-virtual {v0, v1, v3, v2, v5}, Landroid/graphics/RectF;->set(FFFF)V

    goto :goto_0

    .line 224
    :cond_0
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    invoke-virtual {v0, v3, v3, v3, v3}, Landroid/graphics/RectF;->set(FFFF)V

    .line 225
    :goto_0
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->layoutRoster()V

    goto :goto_2

    .line 227
    :cond_1
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getWidth()I

    move-result v0

    int-to-float v0, v0

    .line 228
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

    .line 229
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

    .line 231
    :goto_2
    return-void
.end method


# virtual methods
.method protected onDraw(Landroid/graphics/Canvas;)V
    .locals 26

    .line 488
    move-object/from16 v8, p0

    move-object/from16 v9, p1

    invoke-super/range {p0 .. p1}, Landroid/view/View;->onDraw(Landroid/graphics/Canvas;)V

    .line 490
    :try_start_0
    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getWidth()I

    move-result v0

    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getHeight()I

    move-result v7

    .line 491
    if-lez v0, :cond_1f

    if-gtz v7, :cond_0

    goto/16 :goto_11

    .line 492
    :cond_0
    invoke-static {v0, v7}, Lcom/gnsj/GnsjBridge;->access$300(II)V

    .line 494
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    invoke-static {v1, v2}, Lcom/gnsj/GnsjBridge;->access$1400([F[Ljava/lang/String;)I

    move-result v10

    .line 495
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v12, 0x2

    const/4 v13, 0x1

    if-eq v1, v12, :cond_13

    if-lez v10, :cond_13

    .line 496
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v1, v1, v13

    float-to-int v14, v1

    .line 497
    int-to-float v1, v0

    const/high16 v15, 0x3f000000    # 0.5f

    mul-float v16, v1, v15

    .line 498
    rem-int/lit8 v1, v0, 0x2

    if-nez v1, :cond_1

    move/from16 v0, v16

    goto :goto_0

    :cond_1
    sub-int/2addr v0, v13

    int-to-float v0, v0

    mul-float/2addr v0, v15

    .line 500
    :goto_0
    and-int/lit8 v1, v14, 0x10

    const/high16 v17, 0x3f800000    # 1.0f

    if-eqz v1, :cond_2

    .line 501
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const v2, 0x66ffffff

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 502
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v2, v2, v17

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 503
    int-to-float v1, v7

    mul-float/2addr v1, v15

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v2, v2, v12

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    invoke-virtual {v9, v0, v1, v2, v3}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V

    .line 506
    :cond_2
    const/4 v6, 0x0

    :goto_1
    if-ge v6, v10, :cond_13

    const/16 v1, 0x50

    if-ge v6, v1, :cond_13

    .line 507
    mul-int/lit8 v1, v6, 0x54

    add-int/lit8 v18, v1, 0x8

    .line 508
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v1, v1, v18

    float-to-int v5, v1

    .line 509
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v18, 0x1

    aget v4, v1, v2

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v18, 0x2

    aget v1, v1, v2

    .line 510
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v3, v18, 0x3

    aget v2, v2, v3

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v3, v18, 0x4

    aget v3, v2, v3

    .line 511
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v19, v18, 0x5

    aget v19, v2, v19

    .line 514
    const/4 v2, 0x3

    if-ne v5, v13, :cond_3

    const v20, -0xc4d0

    move/from16 v0, v20

    goto :goto_2

    .line 515
    :cond_3
    if-ne v5, v12, :cond_4

    const v20, -0xcb38a7

    move/from16 v0, v20

    goto :goto_2

    .line 516
    :cond_4
    if-ne v5, v2, :cond_5

    const/16 v20, -0x6b00

    move/from16 v0, v20

    goto :goto_2

    .line 517
    :cond_5
    const v20, -0xcd521a

    move/from16 v0, v20

    .line 519
    :goto_2
    sub-float v20, v3, v1

    .line 520
    const/high16 v21, 0x41000000    # 8.0f

    cmpg-float v21, v20, v21

    if-gez v21, :cond_6

    const/high16 v20, 0x41600000    # 14.0f

    .line 521
    :cond_6
    const/4 v2, 0x4

    if-ne v5, v2, :cond_7

    const v2, 0x3faccccd    # 1.35f

    goto :goto_3

    :cond_7
    const v2, 0x3f0ccccd    # 0.55f

    :goto_3
    mul-float v20, v20, v2

    .line 522
    mul-float v20, v20, v15

    sub-float v2, v4, v20

    iget v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v22, 0x40400000    # 3.0f

    mul-float v13, v13, v22

    sub-float v13, v1, v13

    add-float v1, v4, v20

    .line 525
    and-int/lit8 v20, v14, 0x1

    if-eqz v20, :cond_8

    .line 526
    iget-object v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    invoke-virtual {v15, v0}, Landroid/graphics/Paint;->setColor(I)V

    .line 527
    iget-object v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v12, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v12, v12, v17

    invoke-virtual {v15, v12}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 528
    int-to-float v12, v7

    iget-object v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    move v11, v1

    move-object/from16 v1, p1

    move/from16 v23, v7

    move/from16 v21, v10

    const/4 v10, 0x3

    move v7, v2

    move/from16 v2, v16

    move/from16 v24, v3

    move v3, v12

    move v12, v5

    move/from16 v5, v24

    move/from16 v25, v6

    move-object v6, v15

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    goto :goto_4

    .line 525
    :cond_8
    move v11, v1

    move/from16 v24, v3

    move v12, v5

    move/from16 v25, v6

    move/from16 v23, v7

    move/from16 v21, v10

    const/4 v10, 0x3

    move v7, v2

    .line 532
    :goto_4
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    invoke-virtual {v1, v0}, Landroid/graphics/Paint;->setColor(I)V

    .line 533
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    move/from16 v15, v24

    invoke-virtual {v1, v7, v13, v11, v15}, Landroid/graphics/RectF;->set(FFFF)V

    .line 534
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    invoke-virtual {v9, v1, v2}, Landroid/graphics/Canvas;->drawRect(Landroid/graphics/RectF;Landroid/graphics/Paint;)V

    .line 537
    and-int/lit8 v1, v14, 0x4

    if-eqz v1, :cond_b

    .line 538
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x40900000    # 4.5f

    mul-float/2addr v1, v2

    sub-float v11, v7, v1

    .line 539
    nop

    .line 540
    const/4 v1, 0x0

    cmpg-float v2, v19, v1

    if-gez v2, :cond_9

    const/16 v19, 0x0

    :cond_9
    cmpl-float v1, v19, v17

    if-lez v1, :cond_a

    move/from16 v19, v17

    .line 541
    :cond_a
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v24, 0x3fc00000    # 1.5f

    mul-float v1, v1, v24

    sub-float v2, v11, v1

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v3, v13

    move v4, v11

    move v5, v15

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 542
    const/high16 v1, 0x437f0000    # 255.0f

    sub-float v2, v17, v19

    mul-float/2addr v2, v1

    float-to-int v1, v2

    const/high16 v2, 0x435c0000    # 220.0f

    mul-float v2, v2, v19

    float-to-int v2, v2

    const/16 v3, 0x28

    invoke-static {v1, v2, v3}, Landroid/graphics/Color;->rgb(III)I

    move-result v1

    .line 543
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    invoke-virtual {v2, v1}, Landroid/graphics/Paint;->setColor(I)V

    .line 544
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v1, v1, v24

    sub-float v2, v11, v1

    sub-float v3, v15, v13

    mul-float v3, v3, v19

    sub-float v3, v15, v3

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v4, v11

    move v5, v15

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 548
    :cond_b
    and-int/lit8 v1, v14, 0x2

    if-eqz v1, :cond_10

    .line 549
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v18, 0xb

    aget v1, v1, v2

    float-to-int v1, v1

    .line 550
    const/16 v2, 0x10

    if-le v1, v2, :cond_c

    move v11, v2

    goto :goto_5

    :cond_c
    move v11, v1

    .line 551
    :goto_5
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    if-ne v12, v10, :cond_d

    const v2, -0x33001f4e

    goto :goto_6

    :cond_d
    const v2, -0x19000001

    :goto_6
    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 552
    const/4 v10, 0x0

    :goto_7
    if-ge v10, v11, :cond_10

    .line 553
    add-int/lit8 v1, v18, 0xc

    mul-int/lit8 v2, v10, 0x4

    add-int/2addr v1, v2

    .line 554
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

    .line 555
    const/4 v1, 0x0

    cmpl-float v6, v2, v1

    if-nez v6, :cond_e

    cmpl-float v6, v3, v1

    if-eqz v6, :cond_f

    :cond_e
    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    .line 552
    :cond_f
    add-int/lit8 v10, v10, 0x1

    goto :goto_7

    .line 560
    :cond_10
    and-int/lit8 v1, v14, 0x8

    if-eqz v1, :cond_11

    .line 561
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v18, 0x7

    aget v4, v1, v2

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v18, 0x8

    aget v5, v1, v2

    .line 562
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const/16 v2, -0x14c5

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 563
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const v3, 0x3fcccccd    # 1.6f

    mul-float/2addr v2, v3

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 564
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v18, 0x9

    aget v2, v1, v2

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v18, v18, 0xa

    aget v3, v1, v18

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    .line 568
    :cond_11
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    aget-object v10, v1, v25

    .line 569
    if-eqz v10, :cond_12

    invoke-virtual {v10}, Ljava/lang/String;->length()I

    move-result v1

    if-lez v1, :cond_12

    .line 570
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v1, v0}, Landroid/graphics/Paint;->setColor(I)V

    .line 571
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v0, v10}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v0

    .line 572
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x41700000    # 15.0f

    mul-float/2addr v1, v2

    sub-float v3, v13, v1

    add-float v2, v7, v0

    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v11, 0x40800000    # 4.0f

    mul-float/2addr v0, v11

    add-float v4, v2, v0

    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v0, v0, v17

    sub-float v5, v13, v0

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v2, v7

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 573
    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v1, 0x40000000    # 2.0f

    mul-float/2addr v0, v1

    add-float v2, v7, v0

    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v0, v11

    sub-float/2addr v13, v0

    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v9, v10, v2, v13, v0}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 506
    :cond_12
    add-int/lit8 v6, v25, 0x1

    move/from16 v10, v21

    move/from16 v7, v23

    const/4 v12, 0x2

    const/4 v13, 0x1

    const/high16 v15, 0x3f000000    # 0.5f

    goto/16 :goto_1

    .line 578
    :cond_13
    iget v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v1, 0x2

    if-ne v0, v1, :cond_1e

    .line 579
    invoke-direct/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 581
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1500()Ljava/lang/String;

    move-result-object v0

    .line 582
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    if-nez v0, :cond_14

    const-string v0, "KILL"

    :cond_14
    move-object v6, v0

    const/high16 v7, 0x41a00000    # 20.0f

    const v4, -0x1939d7d8

    const/16 v5, -0x7580

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 583
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1600()Ljava/lang/String;

    move-result-object v0

    .line 584
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_1

    const-string v10, ""

    if-nez v0, :cond_15

    move-object v6, v10

    goto :goto_8

    :cond_15
    move-object v6, v0

    :goto_8
    const/high16 v7, 0x41300000    # 11.0f

    const v4, -0x26e1d9d0

    const/16 v5, -0x58da

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    :try_start_1
    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 585
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1700()Ljava/lang/String;

    move-result-object v0

    .line 586
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    if-nez v0, :cond_16

    move-object v6, v10

    goto :goto_9

    :cond_16
    move-object v6, v0

    :goto_9
    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26e1d9d0

    const v5, -0x6f5b52

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 587
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1800()Ljava/lang/String;

    move-result-object v0

    .line 588
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    if-nez v0, :cond_17

    move-object v6, v10

    goto :goto_a

    :cond_17
    move-object v6, v0

    :goto_a
    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26e1d9d0

    const v5, -0x7f343c

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 589
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1900()Ljava/lang/String;

    move-result-object v0

    .line 590
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    if-nez v0, :cond_18

    move-object v6, v10

    goto :goto_b

    :cond_18
    move-object v6, v0

    :goto_b
    const/high16 v7, 0x41200000    # 10.0f

    const v4, -0x26e1d9d0

    const v5, -0x9b4a0a

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 591
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$2000()Ljava/lang/String;

    move-result-object v0

    .line 592
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    if-nez v0, :cond_19

    move-object v6, v10

    goto :goto_c

    :cond_19
    move-object v6, v0

    :goto_c
    const/high16 v7, 0x41200000    # 10.0f

    const v4, -0x26e1d9d0

    const v5, -0x459738

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 593
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    const-string v6, "\u89e3\u5c01\u5e76\u5237\u65b0\u8054\u673a"

    const/high16 v7, 0x41380000    # 11.5f

    const v4, -0x19ea93bd

    const v5, -0x7f343c

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 594
    iget-object v0, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    invoke-virtual {v0}, Landroid/graphics/RectF;->width()F

    move-result v0
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_1

    const/4 v1, 0x0

    cmpl-float v0, v0, v1

    if-lez v0, :cond_1d

    .line 595
    nop

    .line 596
    :try_start_2
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$500()Z

    move-result v13
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_0

    goto :goto_d

    :catchall_0
    move-exception v0

    const/4 v13, 0x1

    .line 597
    :goto_d
    :try_start_3
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rBeauty:Landroid/graphics/RectF;

    if-eqz v13, :cond_1a

    const v0, -0x19b5cbf0

    goto :goto_e

    :cond_1a
    const v0, -0x26d5cfc8

    :goto_e
    move v4, v0

    if-eqz v13, :cond_1b

    const/16 v0, -0x2ab1

    goto :goto_f

    :cond_1b
    const v0, -0x6f5b52

    :goto_f
    move v5, v0

    .line 598
    if-eqz v13, :cond_1c

    const-string v0, "\u5149\u5f71\u7f8e\u5316: \u5f00"

    goto :goto_10

    :cond_1c
    const-string v0, "\u5149\u5f71\u7f8e\u5316: \u5173"

    :goto_10
    move-object v6, v0

    .line 597
    const/high16 v7, 0x41300000    # 11.0f

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 600
    :cond_1d
    invoke-direct/range {p0 .. p1}, Lcom/gnsj/GnsjBridge$OverlayView;->drawRosterPanel(Landroid/graphics/Canvas;)V

    .line 601
    goto :goto_12

    .line 602
    :cond_1e
    invoke-direct/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 603
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    const-string v6, "\u89e3\u5c01/\u5237\u65b0\u8054\u673a"

    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x29ea93bd

    const v5, -0x7f343c

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    goto :goto_12

    .line 491
    :cond_1f
    :goto_11
    const-wide/16 v0, 0x32

    invoke-virtual {v8, v0, v1}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidateDelayed(J)V
    :try_end_3
    .catchall {:try_start_3 .. :try_end_3} :catchall_1

    return-void

    .line 605
    :catchall_1
    move-exception v0

    :goto_12
    nop

    .line 606
    const-wide/16 v0, 0x1e

    invoke-virtual {v8, v0, v1}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidateDelayed(J)V

    .line 607
    return-void
.end method

.method protected onSizeChanged(IIII)V
    .locals 0

    .line 284
    invoke-super {p0, p1, p2, p3, p4}, Landroid/view/View;->onSizeChanged(IIII)V

    .line 285
    :try_start_0
    invoke-static {p1, p2}, Lcom/gnsj/GnsjBridge;->access$300(II)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_0

    :catchall_0
    move-exception p1

    .line 286
    :goto_0
    return-void
.end method

.method public onTouchEvent(Landroid/view/MotionEvent;)Z
    .locals 9

    .line 290
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 291
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getX()F

    move-result v0

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getY()F

    move-result v1

    .line 292
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getActionMasked()I

    move-result p1

    .line 295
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

    .line 296
    if-nez p1, :cond_1

    .line 298
    :try_start_0
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$400()V

    .line 299
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$500()Z

    move-result p1

    .line 300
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

    .line 301
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object v0

    .line 302
    if-eqz p1, :cond_0

    const-string p1, "\u5149\u5f71\u7f8e\u5316\u5df2\u5f00\u542f\uff08\u6696\u9633/\u9634\u5f71\u589e\u5f3a/\u5404\u5411\u5f02\u6027\u8fc7\u6ee4\uff09"

    goto :goto_0

    :cond_0
    const-string p1, "\u5149\u5f71\u7f8e\u5316\u5df2\u5173\u95ed\uff08\u5df2\u6062\u590d\u539f\u7248\u5149\u7167\u53c2\u6570\uff09"

    .line 301
    :goto_0
    invoke-static {v0, p1, v4}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p1

    .line 303
    invoke-virtual {p1}, Landroid/widget/Toast;->show()V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_1

    .line 304
    :catchall_0
    move-exception p1

    :goto_1
    nop

    .line 305
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidate()V

    .line 307
    :cond_1
    return v5

    .line 311
    :cond_2
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRefresh:Landroid/graphics/RectF;

    invoke-virtual {v2, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v2

    if-eqz v2, :cond_4

    .line 312
    if-nez p1, :cond_3

    .line 314
    :try_start_1
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$600()V

    .line 315
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object p1

    const-string v0, "\u6b63\u5728\u89e3\u5c01\u5e76\u5237\u65b0\u8054\u673a\uff0c\u65e0\u9700\u8fdb\u5355\u673a\u2026"

    invoke-static {p1, v0, v4}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p1

    invoke-virtual {p1}, Landroid/widget/Toast;->show()V
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_1

    goto :goto_2

    .line 316
    :catchall_1
    move-exception p1

    :goto_2
    nop

    .line 317
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidate()V

    .line 319
    :cond_3
    return v5

    .line 321
    :cond_4
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v6, 0x2

    if-eq v2, v6, :cond_5

    return v4

    .line 324
    :cond_5
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterBg:Landroid/graphics/RectF;

    invoke-virtual {v2, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v2

    const/4 v7, 0x3

    const/high16 v8, -0x40800000    # -1.0f

    if-eqz v2, :cond_15

    .line 325
    if-nez p1, :cond_f

    .line 326
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRosterHdr:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_6

    .line 327
    iget-boolean p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    xor-int/2addr p1, v5

    iput-boolean p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    .line 328
    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 329
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 330
    return v5

    .line 332
    :cond_6
    iget-boolean p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    if-nez p1, :cond_7

    return v5

    .line 333
    :cond_7
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rClearSel:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_8

    .line 334
    :try_start_2
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$700()V
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_2

    goto :goto_3

    :catchall_2
    move-exception p1

    .line 335
    :goto_3
    return v5

    .line 337
    :cond_8
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPagePrev:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_a

    .line 338
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    if-lez p1, :cond_9

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    sub-int/2addr p1, v5

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 339
    :cond_9
    return v5

    .line 341
    :cond_a
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageNext:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_c

    .line 342
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->totalPages()I

    move-result v0

    sub-int/2addr v0, v5

    if-ge p1, v0, :cond_b

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    add-int/2addr p1, v5

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    .line 343
    :cond_b
    return v5

    .line 345
    :cond_c
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPageInfo:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_d

    .line 346
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->jumpToSelectedPage()V

    .line 347
    return v5

    .line 349
    :cond_d
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsTop:F

    cmpl-float p1, v1, p1

    if-ltz p1, :cond_e

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rRowsBottom:F

    cmpg-float p1, v1, p1

    if-gtz p1, :cond_e

    .line 350
    iput v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 351
    return v5

    .line 353
    :cond_e
    return v5

    .line 355
    :cond_f
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    cmpl-float v2, v2, v3

    if-ltz v2, :cond_14

    .line 356
    if-eq p1, v5, :cond_10

    if-ne p1, v7, :cond_14

    .line 357
    :cond_10
    if-ne p1, v5, :cond_13

    iget-boolean p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rosterOpen:Z

    if-eqz p1, :cond_13

    .line 358
    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    sub-float/2addr v0, p1

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    sub-float/2addr v1, p1

    .line 359
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->totalPages()I

    move-result p1

    .line 360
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

    .line 362
    cmpg-float v0, v1, v3

    if-gez v0, :cond_11

    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    sub-int/2addr p1, v5

    if-ge v0, p1, :cond_11

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    add-int/2addr p1, v5

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    goto :goto_4

    .line 363
    :cond_11
    cmpl-float p1, v1, v3

    if-lez p1, :cond_13

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    if-lez p1, :cond_13

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    sub-int/2addr p1, v5

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    goto :goto_4

    .line 364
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

    .line 366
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

    .line 367
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rPage:I

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    invoke-static {v5, v1}, Ljava/lang/Math;->max(II)I

    move-result v1

    mul-int/2addr v0, v1

    add-int/2addr v0, p1

    .line 368
    if-ltz p1, :cond_13

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rK:I

    if-ge p1, v1, :cond_13

    if-ltz v0, :cond_13

    iget p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rCount:I

    if-ge v0, p1, :cond_13

    .line 369
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rBuf:[F

    mul-int/lit8 v0, v0, 0xa

    aget p1, p1, v0

    float-to-int p1, p1

    .line 370
    if-lez p1, :cond_13

    .line 371
    :try_start_3
    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$800(I)V
    :try_end_3
    .catchall {:try_start_3 .. :try_end_3} :catchall_3

    goto :goto_4

    :catchall_3
    move-exception p1

    .line 376
    :cond_13
    :goto_4
    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 379
    :cond_14
    return v5

    .line 380
    :cond_15
    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    cmpl-float v2, v2, v3

    if-ltz v2, :cond_16

    .line 381
    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownX:F

    iput v8, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rowDownY:F

    .line 384
    :cond_16
    if-eqz p1, :cond_19

    .line 386
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    .line 387
    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    .line 388
    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-nez p1, :cond_17

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_18

    :cond_17
    move v4, v5

    .line 386
    :cond_18
    return v4

    .line 391
    :cond_19
    :try_start_4
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1a

    invoke-static {v5}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    return v5

    .line 392
    :cond_1a
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1b

    invoke-static {v6}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    return v5

    .line 393
    :cond_1b
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1c

    invoke-static {v7}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    return v5

    .line 394
    :cond_1c
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1d

    const/4 p1, 0x4

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    return v5

    .line 395
    :cond_1d
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevRnd:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1e

    const/4 p1, 0x5

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$900(I)V

    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidate()V

    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getContext()Landroid/content/Context;

    move-result-object p1

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$1000(Landroid/content/Context;)V

    return v5

    .line 396
    :cond_1e
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rDevCus:Landroid/graphics/RectF;

    invoke-virtual {p1, v0, v1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_1f

    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->showCustomDevDialog()V
    :try_end_4
    .catchall {:try_start_4 .. :try_end_4} :catchall_4

    return v5

    .line 397
    :catchall_4
    move-exception p1

    :cond_1f
    nop

    .line 398
    return v4
.end method
