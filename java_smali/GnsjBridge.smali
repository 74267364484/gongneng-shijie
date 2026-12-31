.class public Lcom/gnsj/GnsjBridge;
.super Ljava/lang/Object;
.source "GnsjBridge.java"


# annotations
.annotation system Ldalvik/annotation/MemberClasses;
    value = {
        Lcom/gnsj/GnsjBridge$OverlayView;
    }
.end annotation


# static fields
.field private static volatile sMode:I

.field private static sView:Lcom/gnsj/GnsjBridge$OverlayView;


# direct methods
.method static constructor <clinit>()V
    .locals 1

    .line 17
    const/4 v0, 0x1

    sput v0, Lcom/gnsj/GnsjBridge;->sMode:I

    .line 18
    const/4 v0, 0x0

    sput-object v0, Lcom/gnsj/GnsjBridge;->sView:Lcom/gnsj/GnsjBridge$OverlayView;

    return-void
.end method

.method public constructor <init>()V
    .locals 0

    .line 16
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method static synthetic access$000()Lcom/gnsj/GnsjBridge$OverlayView;
    .locals 1

    .line 16
    sget-object v0, Lcom/gnsj/GnsjBridge;->sView:Lcom/gnsj/GnsjBridge$OverlayView;

    return-object v0
.end method

.method static synthetic access$002(Lcom/gnsj/GnsjBridge$OverlayView;)Lcom/gnsj/GnsjBridge$OverlayView;
    .locals 0

    .line 16
    sput-object p0, Lcom/gnsj/GnsjBridge;->sView:Lcom/gnsj/GnsjBridge$OverlayView;

    return-object p0
.end method

.method static synthetic access$100()I
    .locals 1

    .line 16
    sget v0, Lcom/gnsj/GnsjBridge;->sMode:I

    return v0
.end method

.method static synthetic access$200(II)V
    .locals 0

    .line 16
    invoke-static {p0, p1}, Lcom/gnsj/GnsjBridge;->nativeOnSize(II)V

    return-void
.end method

.method static synthetic access$300(I)V
    .locals 0

    .line 16
    invoke-static {p0}, Lcom/gnsj/GnsjBridge;->nativeScavAction(I)V

    return-void
.end method

.method static synthetic access$400([F[Ljava/lang/String;)I
    .locals 0

    .line 16
    invoke-static {p0, p1}, Lcom/gnsj/GnsjBridge;->nativeFillEsp([F[Ljava/lang/String;)I

    move-result p0

    return p0
.end method

.method static synthetic access$500()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetBtnTitle()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$600()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetTargetLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$700()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetModeLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$800()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetAutoLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method private static native nativeFillEsp([F[Ljava/lang/String;)I
.end method

.method private static native nativeGetAutoLabel()Ljava/lang/String;
.end method

.method private static native nativeGetBtnTitle()Ljava/lang/String;
.end method

.method private static native nativeGetModeLabel()Ljava/lang/String;
.end method

.method private static native nativeGetTargetLabel()Ljava/lang/String;
.end method

.method private static native nativeOnSize(II)V
.end method

.method private static native nativeScavAction(I)V
.end method

.method private static native nativeSetMode(I)V
.end method

.method public static start(Landroid/app/Activity;I)V
    .locals 1

    .line 31
    sput p1, Lcom/gnsj/GnsjBridge;->sMode:I

    .line 33
    :try_start_0
    const-string v0, "LITEAPKS.COM"

    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    .line 36
    goto :goto_0

    .line 34
    :catchall_0
    move-exception v0

    .line 35
    invoke-virtual {v0}, Ljava/lang/Throwable;->printStackTrace()V

    .line 37
    :goto_0
    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->nativeSetMode(I)V

    .line 39
    new-instance p1, Landroid/os/Handler;

    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    move-result-object v0

    invoke-direct {p1, v0}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    .line 40
    new-instance v0, Lcom/gnsj/GnsjBridge$1;

    invoke-direct {v0, p0, p1}, Lcom/gnsj/GnsjBridge$1;-><init>(Landroid/app/Activity;Landroid/os/Handler;)V

    invoke-virtual {p1, v0}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    .line 68
    return-void
.end method
