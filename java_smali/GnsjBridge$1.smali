.class Lcom/gnsj/GnsjBridge$1;
.super Ljava/lang/Object;
.source "GnsjBridge.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gnsj/GnsjBridge;->start(Landroid/app/Activity;I)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic val$act:Landroid/app/Activity;

.field final synthetic val$h:Landroid/os/Handler;


# direct methods
.method constructor <init>(Landroid/app/Activity;Landroid/os/Handler;)V
    .locals 0
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "()V"
        }
    .end annotation

    .line 88
    iput-object p1, p0, Lcom/gnsj/GnsjBridge$1;->val$act:Landroid/app/Activity;

    iput-object p2, p0, Lcom/gnsj/GnsjBridge$1;->val$h:Landroid/os/Handler;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 3

    .line 92
    :try_start_0
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$000()Lcom/gnsj/GnsjBridge$OverlayView;

    move-result-object v0

    if-nez v0, :cond_0

    .line 93
    new-instance v0, Lcom/gnsj/GnsjBridge$OverlayView;

    iget-object v1, p0, Lcom/gnsj/GnsjBridge$1;->val$act:Landroid/app/Activity;

    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$100()I

    move-result v2

    invoke-direct {v0, v1, v2}, Lcom/gnsj/GnsjBridge$OverlayView;-><init>(Landroid/content/Context;I)V

    invoke-static {v0}, Lcom/gnsj/GnsjBridge;->access$002(Lcom/gnsj/GnsjBridge$OverlayView;)Lcom/gnsj/GnsjBridge$OverlayView;

    .line 95
    :cond_0
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$1;->val$act:Landroid/app/Activity;

    invoke-virtual {v0}, Landroid/app/Activity;->getWindow()Landroid/view/Window;

    move-result-object v0

    invoke-virtual {v0}, Landroid/view/Window;->getDecorView()Landroid/view/View;

    move-result-object v0

    check-cast v0, Landroid/view/ViewGroup;

    .line 97
    nop

    .line 98
    iget-object v1, p0, Lcom/gnsj/GnsjBridge$1;->val$act:Landroid/app/Activity;

    const v2, 0x1020002

    invoke-virtual {v1, v2}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;

    move-result-object v1

    .line 99
    instance-of v2, v1, Landroid/view/ViewGroup;

    if-eqz v2, :cond_1

    move-object v0, v1

    check-cast v0, Landroid/view/ViewGroup;

    .line 100
    :cond_1
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$000()Lcom/gnsj/GnsjBridge$OverlayView;

    move-result-object v1

    invoke-virtual {v1}, Lcom/gnsj/GnsjBridge$OverlayView;->getParent()Landroid/view/ViewParent;

    move-result-object v1

    if-nez v1, :cond_2

    .line 101
    new-instance v1, Landroid/widget/FrameLayout$LayoutParams;

    const/4 v2, -0x1

    invoke-direct {v1, v2, v2}, Landroid/widget/FrameLayout$LayoutParams;-><init>(II)V

    .line 104
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$000()Lcom/gnsj/GnsjBridge$OverlayView;

    move-result-object v2

    invoke-virtual {v0, v2, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 105
    goto :goto_0

    .line 106
    :cond_2
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$000()Lcom/gnsj/GnsjBridge$OverlayView;

    move-result-object v0

    invoke-virtual {v0}, Lcom/gnsj/GnsjBridge$OverlayView;->bringToFront()V

    .line 108
    :goto_0
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$000()Lcom/gnsj/GnsjBridge$OverlayView;

    move-result-object v0

    invoke-virtual {v0}, Lcom/gnsj/GnsjBridge$OverlayView;->invalidate()V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    .line 111
    goto :goto_1

    .line 109
    :catchall_0
    move-exception v0

    .line 110
    invoke-virtual {v0}, Ljava/lang/Throwable;->printStackTrace()V

    .line 113
    :goto_1
    iget-object v0, p0, Lcom/gnsj/GnsjBridge$1;->val$h:Landroid/os/Handler;

    const-wide/16 v1, 0x7d0

    invoke-virtual {v0, p0, v1, v2}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    .line 114
    return-void
.end method
