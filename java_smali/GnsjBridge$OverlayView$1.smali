.class Lcom/gnsj/GnsjBridge$OverlayView$1;
.super Ljava/lang/Object;
.source "GnsjBridge.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gnsj/GnsjBridge$OverlayView;->showCustomDevDialog()V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lcom/gnsj/GnsjBridge$OverlayView;


# direct methods
.method constructor <init>(Lcom/gnsj/GnsjBridge$OverlayView;)V
    .locals 0

    .line 446
    iput-object p1, p0, Lcom/gnsj/GnsjBridge$OverlayView$1;->this$0:Lcom/gnsj/GnsjBridge$OverlayView;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 5

    .line 449
    :try_start_0
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1200()Landroid/app/Activity;

    move-result-object v0

    .line 450
    new-instance v1, Landroid/widget/EditText;

    invoke-direct {v1, v0}, Landroid/widget/EditText;-><init>(Landroid/content/Context;)V

    .line 451
    invoke-static {}, Lcom/gnsj/GnsjBridge;->access$1300()Ljava/lang/String;

    move-result-object v2

    .line 452
    if-nez v2, :cond_0

    const-string v2, ""

    .line 453
    :cond_0
    invoke-virtual {v1, v2}, Landroid/widget/EditText;->setText(Ljava/lang/CharSequence;)V

    .line 454
    const/4 v2, 0x1

    invoke-virtual {v1, v2}, Landroid/widget/EditText;->setSingleLine(Z)V

    .line 455
    const-string v2, "\u5047 deviceID \u5b57\u7b26\u4e32"

    invoke-virtual {v1, v2}, Landroid/widget/EditText;->setHint(Ljava/lang/CharSequence;)V

    .line 456
    new-instance v2, Landroid/app/AlertDialog$Builder;

    invoke-direct {v2, v0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    .line 457
    const-string v3, "\u81ea\u5b9a\u4e49\u5047\u8bbe\u5907 ID"

    invoke-virtual {v2, v3}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    .line 458
    const-string v3, "\u8f93\u5165\u975e\u7a7a\u5b57\u7b26\u4e32\u540e\u70b9\u201c\u4fdd\u5b58\u542f\u7528\u201d\u5373\u751f\u6548\uff08\u9996\u6b21\u4e0a\u62a5\u7ed9\u670d\u52a1\u7aef\u65f6\u66ff\u6362\uff09\u3002\u70b9\u201c\u6062\u590d\u771f\u5b9e\u201d\u5173\u95ed\u4f2a\u88c5\u3002"

    invoke-virtual {v2, v3}, Landroid/app/AlertDialog$Builder;->setMessage(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    .line 459
    invoke-virtual {v2, v1}, Landroid/app/AlertDialog$Builder;->setView(Landroid/view/View;)Landroid/app/AlertDialog$Builder;

    .line 460
    const-string v3, "\u4fdd\u5b58\u542f\u7528"

    new-instance v4, Lcom/gnsj/GnsjBridge$OverlayView$1$1;

    invoke-direct {v4, p0, v1, v0}, Lcom/gnsj/GnsjBridge$OverlayView$1$1;-><init>(Lcom/gnsj/GnsjBridge$OverlayView$1;Landroid/widget/EditText;Landroid/app/Activity;)V

    invoke-virtual {v2, v3, v4}, Landroid/app/AlertDialog$Builder;->setPositiveButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    .line 469
    const-string v1, "\u6062\u590d\u771f\u5b9e"

    new-instance v3, Lcom/gnsj/GnsjBridge$OverlayView$1$2;

    invoke-direct {v3, p0, v0}, Lcom/gnsj/GnsjBridge$OverlayView$1$2;-><init>(Lcom/gnsj/GnsjBridge$OverlayView$1;Landroid/app/Activity;)V

    invoke-virtual {v2, v1, v3}, Landroid/app/AlertDialog$Builder;->setNeutralButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    .line 477
    const-string v0, "\u53d6\u6d88"

    const/4 v1, 0x0

    invoke-virtual {v2, v0, v1}, Landroid/app/AlertDialog$Builder;->setNegativeButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    .line 478
    invoke-virtual {v2}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    .line 479
    goto :goto_0

    :catchall_0
    move-exception v0

    invoke-virtual {v0}, Ljava/lang/Throwable;->printStackTrace()V

    .line 480
    :goto_0
    return-void
.end method
