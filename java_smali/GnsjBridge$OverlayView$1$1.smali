.class Lcom/gnsj/GnsjBridge$OverlayView$1$1;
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

.field final synthetic val$et:Landroid/widget/EditText;


# direct methods
.method constructor <init>(Lcom/gnsj/GnsjBridge$OverlayView$1;Landroid/widget/EditText;Landroid/app/Activity;)V
    .locals 0
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "()V"
        }
    .end annotation

    .line 460
    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$1;->this$1:Lcom/gnsj/GnsjBridge$OverlayView$1;

    iput-object p2, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$1;->val$et:Landroid/widget/EditText;

    iput-object p3, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$1;->val$a:Landroid/app/Activity;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onClick(Landroid/content/DialogInterface;I)V
    .locals 0

    .line 463
    :try_start_0
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$1;->val$et:Landroid/widget/EditText;

    invoke-virtual {p1}, Landroid/widget/EditText;->getText()Landroid/text/Editable;

    move-result-object p1

    if-eqz p1, :cond_0

    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$1;->val$et:Landroid/widget/EditText;

    invoke-virtual {p1}, Landroid/widget/EditText;->getText()Landroid/text/Editable;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/Object;->toString()Ljava/lang/String;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object p1

    goto :goto_0

    :cond_0
    const-string p1, ""

    .line 464
    :goto_0
    invoke-virtual {p1}, Ljava/lang/String;->length()I

    move-result p2

    if-lez p2, :cond_1

    const/4 p2, 0x2

    goto :goto_1

    :cond_1
    const/4 p2, 0x0

    :goto_1
    invoke-static {p2, p1}, Lcom/gnsj/GnsjBridge;->access$1400(ILjava/lang/String;)V

    .line 465
    iget-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView$1$1;->val$a:Landroid/app/Activity;

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->access$1100(Landroid/content/Context;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_2

    .line 466
    :catchall_0
    move-exception p1

    :goto_2
    nop

    .line 467
    return-void
.end method
