.class Lcom/gnsj/GnsjBridge$OverlayView$1$2;
.super Ljava/lang/Object;
.source "GnsjBridge.java"

# interfaces
.implements Landroid/content/DialogInterface$OnClickListener;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gnsj/GnsjBridge$OverlayView$1;->run()V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$1:Lcom/gnsj/GnsjBridge$OverlayView$1;

.field final synthetic val$a:Landroid/app/Activity;


# direct methods
.method constructor <init>(Lcom/gnsj/GnsjBridge$OverlayView$1;Landroid/app/Activity;)V
    .locals 0
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "()V"
        }
    .end annotation

    .line 470
    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$2;->this$1:Lcom/gnsj/GnsjBridge$OverlayView$1;

    iput-object p2, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$2;->val$a:Landroid/app/Activity;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onClick(Landroid/content/DialogInterface;I)V
    .locals 0

    .line 473
    :try_start_0
    const-string p1, ""

    const/4 p2, 0x0

    invoke-static {p2, p1}, Lcom/gnsj/GnsjBridge;->access$1400(ILjava/lang/String;)V

    .line 474
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$2;->val$a:Landroid/app/Activity;

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$1100(Landroid/content/Context;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_0

    .line 475
    :catchall_0
    move-exception p1

    :goto_0
    nop

    .line 476
    return-void
.end method
