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

.field private final rMode:Landroid/graphics/RectF;

.field private final rTarget:Landroid/graphics/RectF;

.field private final rTitle:Landroid/graphics/RectF;

.field private final rTmp:Landroid/graphics/RectF;


# direct methods
.method public constructor <init>(Landroid/content/Context;I)V
    .locals 3

    .line 96
    invoke-direct {p0, p1}, Landroid/view/View;-><init>(Landroid/content/Context;)V

    .line 75
    const/16 p1, 0x1a48

    new-array p1, p1, [F

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    .line 76
    const/16 p1, 0x50

    new-array p1, p1, [Ljava/lang/String;

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    .line 78
    new-instance p1, Landroid/graphics/Paint;

    const/4 v0, 0x1

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    .line 79
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    .line 80
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    .line 81
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1}, Landroid/graphics/Paint;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    .line 82
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    .line 83
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    .line 84
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    .line 85
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    .line 86
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    .line 87
    new-instance p1, Landroid/graphics/Paint;

    invoke-direct {p1, v0}, Landroid/graphics/Paint;-><init>(I)V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    .line 89
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    .line 90
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    .line 91
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    .line 92
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    .line 93
    new-instance p1, Landroid/graphics/RectF;

    invoke-direct {p1}, Landroid/graphics/RectF;-><init>()V

    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    .line 97
    iput p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    .line 98
    invoke-virtual {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getResources()Landroid/content/res/Resources;

    move-result-object p1

    invoke-virtual {p1}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object p1

    iget p1, p1, Landroid/util/DisplayMetrics;->density:F

    iput p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    .line 99
    const/4 p1, 0x0

    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setWillNotDraw(Z)V

    .line 100
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setFocusable(Z)V

    .line 101
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setClickable(Z)V

    .line 102
    invoke-virtual {p0, p1}, Lcom/gnsj/GnsjBridge$OverlayView;->setBackgroundColor(I)V

    .line 104
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 105
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    iget p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const v1, 0x3fcccccd    # 1.6f

    mul-float/2addr p2, v1

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 107
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 108
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const p2, 0x3f8ccccd    # 1.1f

    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, p2

    invoke-virtual {p1, v2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 110
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 111
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    const/high16 p2, 0x3fc00000    # 1.5f

    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, p2

    invoke-virtual {p1, v2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 112
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    const p2, -0x19000001

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 114
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 115
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    const/high16 p2, -0x67000000

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 117
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 119
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 120
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    const/high16 p2, 0x41280000    # 10.5f

    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, p2

    invoke-virtual {p1, v2}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 121
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {p1, v0}, Landroid/graphics/Paint;->setFakeBoldText(Z)V

    .line 123
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 124
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    const/high16 p2, -0x78000000

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 126
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 127
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    iget p2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p2, v1

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 129
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 130
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    const/4 p2, -0x1

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setColor(I)V

    .line 131
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {p1, v0}, Landroid/graphics/Paint;->setFakeBoldText(Z)V

    .line 132
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    sget-object p2, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;

    invoke-virtual {p1, p2}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 134
    invoke-direct {p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 135
    return-void
.end method

.method private drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V
    .locals 3

    .line 175
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {v0, p3}, Landroid/graphics/Paint;->setColor(I)V

    .line 176
    iget p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v0, 0x41000000    # 8.0f

    mul-float/2addr p3, v0

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v0

    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnBg:Landroid/graphics/Paint;

    invoke-virtual {p1, p2, p3, v1, v2}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 177
    iget-object p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {p3, p4}, Landroid/graphics/Paint;->setColor(I)V

    .line 178
    iget p3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p3, v0

    iget p4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p4, v0

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnStroke:Landroid/graphics/Paint;

    invoke-virtual {p1, p2, p3, p4, v0}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V

    .line 179
    invoke-direct {p0, p1, p2, p5, p6}, Lcom/gnsj/GnsjBridge$OverlayView;->drawCentered(Landroid/graphics/Canvas;Landroid/graphics/RectF;Ljava/lang/String;F)V

    .line 180
    return-void
.end method

.method private drawCentered(Landroid/graphics/Canvas;Landroid/graphics/RectF;Ljava/lang/String;F)V
    .locals 2

    .line 169
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr p4, v1

    invoke-virtual {v0, p4}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 170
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

    .line 171
    invoke-virtual {p2}, Landroid/graphics/RectF;->centerX()F

    move-result p2

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->pBtnText:Landroid/graphics/Paint;

    invoke-virtual {p1, p3, p2, p4, v0}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    .line 172
    return-void
.end method

.method private updateRects()V
    .locals 8

    .line 138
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

    .line 139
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

    .line 140
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v2

    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x430b0000    # 139.0f

    mul-float/2addr v2, v3

    const/high16 v4, 0x42f80000    # 124.0f

    iget v6, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v6, v4

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v7, 0x43270000    # 167.0f

    mul-float/2addr v4, v7

    invoke-virtual {v0, v1, v2, v6, v4}, Landroid/graphics/RectF;->set(FFFF)V

    .line 141
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    const/high16 v1, 0x43000000    # 128.0f

    iget v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v2, v1

    iget v1, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v3

    iget v3, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v5

    iget v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v4, v7

    invoke-virtual {v0, v2, v1, v3, v4}, Landroid/graphics/RectF;->set(FFFF)V

    .line 142
    return-void
.end method


# virtual methods
.method protected onDraw(Landroid/graphics/Canvas;)V
    .locals 26

    .line 184
    move-object/from16 v8, p0

    move-object/from16 v0, p1

    invoke-super/range {p0 .. p1}, Landroid/view/View;->onDraw(Landroid/graphics/Canvas;)V

    .line 186
    :try_start_0
    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getWidth()I

    move-result v1

    invoke-virtual/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->getHeight()I

    move-result v7

    .line 187
    if-lez v1, :cond_18

    if-gtz v7, :cond_0

    goto/16 :goto_c

    .line 188
    :cond_0
    invoke-static {v1, v7}, Lcom/gnsj/GnsjBridge;->access$200(II)V

    .line 190
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    invoke-static {v2, v3}, Lcom/gnsj/GnsjBridge;->access$400([F[Ljava/lang/String;)I

    move-result v9

    .line 191
    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v10, 0x2

    if-eq v2, v10, :cond_13

    if-lez v9, :cond_13

    .line 192
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    const/4 v11, 0x1

    aget v2, v2, v11

    float-to-int v12, v2

    .line 193
    int-to-float v2, v1

    const/high16 v13, 0x3f000000    # 0.5f

    mul-float v14, v2, v13

    .line 194
    rem-int/lit8 v2, v1, 0x2

    if-nez v2, :cond_1

    move v1, v14

    goto :goto_0

    :cond_1
    sub-int/2addr v1, v11

    int-to-float v1, v1

    mul-float/2addr v1, v13

    .line 196
    :goto_0
    and-int/lit8 v2, v12, 0x10

    const/high16 v15, 0x3f800000    # 1.0f

    if-eqz v2, :cond_2

    .line 197
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const v3, 0x66ffffff

    invoke-virtual {v2, v3}, Landroid/graphics/Paint;->setColor(I)V

    .line 198
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v3, v15

    invoke-virtual {v2, v3}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 199
    int-to-float v2, v7

    mul-float/2addr v2, v13

    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v3, v3, v10

    iget-object v4, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    invoke-virtual {v0, v1, v2, v3, v4}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V

    .line 202
    :cond_2
    const/16 v16, 0x0

    move/from16 v6, v16

    :goto_1
    if-ge v6, v9, :cond_13

    const/16 v1, 0x50

    if-ge v6, v1, :cond_13

    .line 203
    mul-int/lit8 v1, v6, 0x54

    add-int/lit8 v17, v1, 0x8

    .line 204
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    aget v1, v1, v17

    float-to-int v5, v1

    .line 205
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v17, 0x1

    aget v4, v1, v2

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v17, 0x2

    aget v1, v1, v2

    .line 206
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v3, v17, 0x3

    aget v2, v2, v3

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v3, v17, 0x4

    aget v3, v2, v3

    .line 207
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v18, v17, 0x5

    aget v18, v2, v18

    .line 210
    const/4 v2, 0x3

    if-ne v5, v11, :cond_3

    const v19, -0xc4d0

    move/from16 v11, v19

    goto :goto_2

    .line 211
    :cond_3
    if-ne v5, v10, :cond_4

    const v19, -0xcb38a7

    move/from16 v11, v19

    goto :goto_2

    .line 212
    :cond_4
    if-ne v5, v2, :cond_5

    const/16 v19, -0x6b00

    move/from16 v11, v19

    goto :goto_2

    .line 213
    :cond_5
    const v19, -0xcd521a

    move/from16 v11, v19

    .line 215
    :goto_2
    sub-float v19, v3, v1

    .line 216
    const/high16 v20, 0x41000000    # 8.0f

    cmpg-float v20, v19, v20

    if-gez v20, :cond_6

    const/high16 v19, 0x41600000    # 14.0f

    .line 217
    :cond_6
    const/4 v2, 0x4

    if-ne v5, v2, :cond_7

    const v2, 0x3faccccd    # 1.35f

    goto :goto_3

    :cond_7
    const v2, 0x3f0ccccd    # 0.55f

    :goto_3
    mul-float v19, v19, v2

    .line 218
    mul-float v19, v19, v13

    sub-float v2, v4, v19

    iget v13, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v21, 0x40400000    # 3.0f

    mul-float v13, v13, v21

    sub-float v13, v1, v13

    add-float v1, v4, v19

    .line 221
    and-int/lit8 v19, v12, 0x1

    if-eqz v19, :cond_8

    .line 222
    iget-object v10, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    invoke-virtual {v10, v11}, Landroid/graphics/Paint;->setColor(I)V

    .line 223
    iget-object v10, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v21, 0x3f800000    # 1.0f

    mul-float v15, v15, v21

    invoke-virtual {v10, v15}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 224
    int-to-float v10, v7

    iget-object v15, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    move/from16 v22, v7

    move v7, v1

    move-object/from16 v1, p1

    move/from16 v23, v9

    move v9, v2

    move v2, v14

    move/from16 v20, v3

    move v3, v10

    move v10, v5

    move/from16 v5, v20

    move/from16 v24, v6

    move-object v6, v15

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    goto :goto_4

    .line 221
    :cond_8
    move/from16 v20, v3

    move v10, v5

    move/from16 v24, v6

    move/from16 v22, v7

    move/from16 v23, v9

    move v7, v1

    move v9, v2

    .line 228
    :goto_4
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    invoke-virtual {v1, v11}, Landroid/graphics/Paint;->setColor(I)V

    .line 229
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    move/from16 v15, v20

    invoke-virtual {v1, v9, v13, v7, v15}, Landroid/graphics/RectF;->set(FFFF)V

    .line 230
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTmp:Landroid/graphics/RectF;

    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBox:Landroid/graphics/Paint;

    invoke-virtual {v0, v1, v2}, Landroid/graphics/Canvas;->drawRect(Landroid/graphics/RectF;Landroid/graphics/Paint;)V

    .line 233
    and-int/lit8 v1, v12, 0x4

    const/4 v7, 0x0

    if-eqz v1, :cond_b

    .line 234
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x40900000    # 4.5f

    mul-float/2addr v1, v2

    sub-float v20, v9, v1

    .line 235
    nop

    .line 236
    cmpg-float v1, v18, v7

    if-gez v1, :cond_9

    move/from16 v18, v7

    :cond_9
    const/high16 v1, 0x3f800000    # 1.0f

    cmpl-float v2, v18, v1

    if-lez v2, :cond_a

    const/high16 v18, 0x3f800000    # 1.0f

    .line 237
    :cond_a
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v25, 0x3fc00000    # 1.5f

    mul-float v1, v1, v25

    sub-float v2, v20, v1

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHpBg:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v3, v13

    move/from16 v4, v20

    move v5, v15

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 238
    const/high16 v1, 0x437f0000    # 255.0f

    const/high16 v2, 0x3f800000    # 1.0f

    sub-float v3, v2, v18

    mul-float/2addr v3, v1

    float-to-int v1, v3

    const/high16 v2, 0x435c0000    # 220.0f

    mul-float v2, v2, v18

    float-to-int v2, v2

    const/16 v3, 0x28

    invoke-static {v1, v2, v3}, Landroid/graphics/Color;->rgb(III)I

    move-result v1

    .line 239
    iget-object v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    invoke-virtual {v2, v1}, Landroid/graphics/Paint;->setColor(I)V

    .line 240
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float v1, v1, v25

    sub-float v2, v20, v1

    sub-float v3, v15, v13

    mul-float v3, v3, v18

    sub-float v3, v15, v3

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pHp:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move/from16 v4, v20

    move v5, v15

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 244
    :cond_b
    and-int/lit8 v1, v12, 0x2

    if-eqz v1, :cond_10

    .line 245
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v17, 0xb

    aget v1, v1, v2

    float-to-int v1, v1

    .line 246
    const/16 v2, 0x10

    if-le v1, v2, :cond_c

    move v15, v2

    goto :goto_5

    :cond_c
    move v15, v1

    .line 247
    :goto_5
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    const/4 v2, 0x3

    if-ne v10, v2, :cond_d

    const v2, -0x33001f4e

    goto :goto_6

    :cond_d
    const v2, -0x19000001

    :goto_6
    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 248
    move/from16 v10, v16

    :goto_7
    if-ge v10, v15, :cond_10

    .line 249
    add-int/lit8 v1, v17, 0xc

    mul-int/lit8 v2, v10, 0x4

    add-int/2addr v1, v2

    .line 250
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

    .line 251
    cmpl-float v1, v2, v7

    if-nez v1, :cond_e

    cmpl-float v1, v3, v7

    if-eqz v1, :cond_f

    :cond_e
    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pBone:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    .line 248
    :cond_f
    add-int/lit8 v10, v10, 0x1

    goto :goto_7

    .line 256
    :cond_10
    and-int/lit8 v1, v12, 0x8

    if-eqz v1, :cond_11

    .line 257
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v17, 0x7

    aget v4, v1, v2

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v17, 0x8

    aget v5, v1, v2

    .line 258
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    const/16 v2, -0x14c5

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 259
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const v3, 0x3fcccccd    # 1.6f

    mul-float/2addr v2, v3

    invoke-virtual {v1, v2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 260
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v2, v17, 0x9

    aget v2, v1, v2

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->buf:[F

    add-int/lit8 v17, v17, 0xa

    aget v3, v1, v17

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pLine:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    .line 264
    :cond_11
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->labels:[Ljava/lang/String;

    aget-object v7, v1, v24

    .line 265
    if-eqz v7, :cond_12

    invoke-virtual {v7}, Ljava/lang/String;->length()I

    move-result v1

    if-lez v1, :cond_12

    .line 266
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v1, v11}, Landroid/graphics/Paint;->setColor(I)V

    .line 267
    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v1, v7}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v1

    .line 268
    iget v2, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v3, 0x41700000    # 15.0f

    mul-float/2addr v2, v3

    sub-float v3, v13, v2

    add-float v2, v9, v1

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v10, 0x40800000    # 4.0f

    mul-float/2addr v1, v10

    add-float v4, v2, v1

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v11, 0x3f800000    # 1.0f

    mul-float/2addr v1, v11

    sub-float v5, v13, v1

    iget-object v6, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pTextBg:Landroid/graphics/Paint;

    move-object/from16 v1, p1

    move v2, v9

    invoke-virtual/range {v1 .. v6}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    .line 269
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    const/high16 v2, 0x40000000    # 2.0f

    mul-float/2addr v1, v2

    add-float v2, v9, v1

    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->dp:F

    mul-float/2addr v1, v10

    sub-float/2addr v13, v1

    iget-object v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->pText:Landroid/graphics/Paint;

    invoke-virtual {v0, v7, v2, v13, v1}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    goto :goto_8

    .line 265
    :cond_12
    const/high16 v11, 0x3f800000    # 1.0f

    .line 202
    :goto_8
    add-int/lit8 v6, v24, 0x1

    move v15, v11

    move/from16 v7, v22

    move/from16 v9, v23

    const/4 v10, 0x2

    const/4 v11, 0x1

    const/high16 v13, 0x3f000000    # 0.5f

    goto/16 :goto_1

    .line 274
    :cond_13
    iget v1, v8, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v2, 0x2

    if-ne v1, v2, :cond_19

    .line 275
    invoke-direct/range {p0 .. p0}, Lcom/gnsj/GnsjBridge$OverlayView;->updateRects()V

    .line 277
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$500()Ljava/lang/String;

    move-result-object v1

    .line 278
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    if-nez v1, :cond_14

    const-string v1, "KILL"

    :cond_14
    move-object v6, v1

    const/high16 v7, 0x41a00000    # 20.0f

    const v4, -0x1939d7d8

    const/16 v5, -0x7580

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 279
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$600()Ljava/lang/String;

    move-result-object v1

    .line 280
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    const-string v9, ""

    if-nez v1, :cond_15

    move-object v6, v9

    goto :goto_9

    :cond_15
    move-object v6, v1

    :goto_9
    const/high16 v7, 0x41300000    # 11.0f

    const v4, -0x26e1d9d0

    const/16 v5, -0x58da

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    :try_start_1
    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 281
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$700()Ljava/lang/String;

    move-result-object v1

    .line 282
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    if-nez v1, :cond_16

    move-object v6, v9

    goto :goto_a

    :cond_16
    move-object v6, v1

    :goto_a
    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26e1d9d0

    const v5, -0x6f5b52

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    .line 283
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$800()Ljava/lang/String;

    move-result-object v1

    .line 284
    iget-object v3, v8, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    if-nez v1, :cond_17

    move-object v6, v9

    goto :goto_b

    :cond_17
    move-object v6, v1

    :goto_b
    const/high16 v7, 0x41280000    # 10.5f

    const v4, -0x26e1d9d0

    const v5, -0x7f343c

    move-object/from16 v1, p0

    move-object/from16 v2, p1

    invoke-direct/range {v1 .. v7}, Lcom/gnsj/GnsjBridge$OverlayView;->drawButton(Landroid/graphics/Canvas;Landroid/graphics/RectF;IILjava/lang/String;F)V

    goto :goto_d

    .line 187
    :cond_18
    :goto_c
    const-wide/16 v0, 0x32

    invoke-virtual {v8, v0, v1}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidateDelayed(J)V
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_0

    return-void

    .line 286
    :catchall_0
    move-exception v0

    :cond_19
    :goto_d
    nop

    .line 287
    const-wide/16 v0, 0x1e

    invoke-virtual {v8, v0, v1}, Lcom/gnsj/GnsjBridge$OverlayView;->postInvalidateDelayed(J)V

    .line 288
    return-void
.end method

.method protected onSizeChanged(IIII)V
    .locals 0

    .line 146
    invoke-super {p0, p1, p2, p3, p4}, Landroid/view/View;->onSizeChanged(IIII)V

    .line 147
    :try_start_0
    invoke-static {p1, p2}, Lcom/gnsj/GnsjBridge;->access$200(II)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_0

    :catchall_0
    move-exception p1

    .line 148
    :goto_0
    return-void
.end method

.method public onTouchEvent(Landroid/view/MotionEvent;)Z
    .locals 5

    .line 152
    iget v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->mode:I

    const/4 v1, 0x0

    const/4 v2, 0x2

    if-eq v0, v2, :cond_0

    return v1

    .line 153
    :cond_0
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getActionMasked()I

    move-result v0

    const/4 v3, 0x1

    if-eqz v0, :cond_3

    .line 155
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getX()F

    move-result v2

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getY()F

    move-result v4

    invoke-virtual {v0, v2, v4}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v0

    if-nez v0, :cond_1

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getX()F

    move-result v2

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getY()F

    move-result v4

    invoke-virtual {v0, v2, v4}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v0

    if-nez v0, :cond_1

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    .line 156
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getX()F

    move-result v2

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getY()F

    move-result v4

    invoke-virtual {v0, v2, v4}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v0

    if-nez v0, :cond_1

    iget-object v0, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getX()F

    move-result v2

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getY()F

    move-result p1

    invoke-virtual {v0, v2, p1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_2

    :cond_1
    move v1, v3

    .line 155
    :cond_2
    return v1

    .line 158
    :cond_3
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getX()F

    move-result v0

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getY()F

    move-result p1

    .line 160
    :try_start_0
    iget-object v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTitle:Landroid/graphics/RectF;

    invoke-virtual {v4, v0, p1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v4

    if-eqz v4, :cond_4

    invoke-static {v3}, Lcom/gnsj/GnsjBridge;->access$300(I)V

    return v3

    .line 161
    :cond_4
    iget-object v4, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rTarget:Landroid/graphics/RectF;

    invoke-virtual {v4, v0, p1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v4

    if-eqz v4, :cond_5

    invoke-static {v2}, Lcom/gnsj/GnsjBridge;->access$300(I)V

    return v3

    .line 162
    :cond_5
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rMode:Landroid/graphics/RectF;

    invoke-virtual {v2, v0, p1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result v2

    if-eqz v2, :cond_6

    const/4 p1, 0x3

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$300(I)V

    return v3

    .line 163
    :cond_6
    iget-object v2, p0, Lcom/gnsj/GnsjBridge$OverlayView;->rAuto:Landroid/graphics/RectF;

    invoke-virtual {v2, v0, p1}, Landroid/graphics/RectF;->contains(FF)Z

    move-result p1

    if-eqz p1, :cond_7

    const/4 p1, 0x4

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$300(I)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    return v3

    .line 164
    :catchall_0
    move-exception p1

    :cond_7
    nop

    .line 165
    return v1
.end method
