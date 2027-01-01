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
.field private static sActivity:Landroid/app/Activity;

.field private static volatile sBeautySupported:I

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

    .line 19
    sput-object v0, Lcom/gnsj/GnsjBridge;->sActivity:Landroid/app/Activity;

    .line 42
    const/4 v0, -0x1

    sput v0, Lcom/gnsj/GnsjBridge;->sBeautySupported:I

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

.method static synthetic access$1000()I
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeToggleBlastMode()I

    move-result v0

    return v0
.end method

.method static synthetic access$1100(Landroid/content/Context;)V
    .locals 0

    .line 16
    invoke-static {p0}, Lcom/gnsj/GnsjBridge;->persistDevCfg(Landroid/content/Context;)V

    return-void
.end method

.method static synthetic access$1200()Landroid/app/Activity;
    .locals 1

    .line 16
    sget-object v0, Lcom/gnsj/GnsjBridge;->sActivity:Landroid/app/Activity;

    return-object v0
.end method

.method static synthetic access$1300()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetCustomDevId()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$1400(ILjava/lang/String;)V
    .locals 0

    .line 16
    invoke-static {p0, p1}, Lcom/gnsj/GnsjBridge;->nativeSetDevIdConfig(ILjava/lang/String;)V

    return-void
.end method

.method static synthetic access$1500([F[Ljava/lang/String;)I
    .locals 0

    .line 16
    invoke-static {p0, p1}, Lcom/gnsj/GnsjBridge;->nativeFillEsp([F[Ljava/lang/String;)I

    move-result p0

    return p0
.end method

.method static synthetic access$1600()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetBtnTitle()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$1700()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetTargetLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$1800()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetModeLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$1900()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetAutoLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$200()Z
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->isBeautySupported()Z

    move-result v0

    return v0
.end method

.method static synthetic access$2000()I
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetBlastMode()I

    move-result v0

    return v0
.end method

.method static synthetic access$2100()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetBlastLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$2200()Z
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeIsManualBoomOn()Z

    move-result v0

    return v0
.end method

.method static synthetic access$2300()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetBoomNowLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$2400()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetDevRndLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$2500()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetDevCusLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$2600()Ljava/lang/String;
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetBeautyLabel()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method static synthetic access$2700([F[Ljava/lang/String;)I
    .locals 0

    .line 16
    invoke-static {p0, p1}, Lcom/gnsj/GnsjBridge;->nativeFillRoster([F[Ljava/lang/String;)I

    move-result p0

    return p0
.end method

.method static synthetic access$2800()I
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetSelfHp()I

    move-result v0

    return v0
.end method

.method static synthetic access$300(II)V
    .locals 0

    .line 16
    invoke-static {p0, p1}, Lcom/gnsj/GnsjBridge;->nativeOnSize(II)V

    return-void
.end method

.method static synthetic access$400()V
    .locals 0

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeToggleBeautyGfx()V

    return-void
.end method

.method static synthetic access$500()Z
    .locals 1

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetBeautyGfxOn()Z

    move-result v0

    return v0
.end method

.method static synthetic access$600()V
    .locals 0

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeOnlineRefresh()V

    return-void
.end method

.method static synthetic access$700()V
    .locals 0

    .line 16
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeClearScavTarget()V

    return-void
.end method

.method static synthetic access$800(I)V
    .locals 0

    .line 16
    invoke-static {p0}, Lcom/gnsj/GnsjBridge;->nativeSelectScavTarget(I)V

    return-void
.end method

.method static synthetic access$900(I)V
    .locals 0

    .line 16
    invoke-static {p0}, Lcom/gnsj/GnsjBridge;->nativeScavAction(I)V

    return-void
.end method

.method private static isBeautySupported()Z
    .locals 3

    .line 44
    sget v0, Lcom/gnsj/GnsjBridge;->sBeautySupported:I

    const/4 v1, -0x1

    const/4 v2, 0x0

    if-ne v0, v1, :cond_0

    .line 45
    nop

    .line 46
    :try_start_0
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeBeautySupported()Z

    move-result v0
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_0

    :catchall_0
    move-exception v0

    move v0, v2

    .line 47
    :goto_0
    sput v0, Lcom/gnsj/GnsjBridge;->sBeautySupported:I

    .line 49
    :cond_0
    sget v0, Lcom/gnsj/GnsjBridge;->sBeautySupported:I

    const/4 v1, 0x1

    if-ne v0, v1, :cond_1

    move v2, v1

    :cond_1
    return v2
.end method

.method private static native nativeBeautySupported()Z
.end method

.method private static native nativeClearScavTarget()V
.end method

.method private static native nativeFillEsp([F[Ljava/lang/String;)I
.end method

.method private static native nativeFillRoster([F[Ljava/lang/String;)I
.end method

.method private static native nativeGetAutoLabel()Ljava/lang/String;
.end method

.method private static native nativeGetBeautyGfxOn()Z
.end method

.method private static native nativeGetBeautyLabel()Ljava/lang/String;
.end method

.method private static native nativeGetBlastLabel()Ljava/lang/String;
.end method

.method private static native nativeGetBlastMode()I
.end method

.method private static native nativeGetBoomNowLabel()Ljava/lang/String;
.end method

.method private static native nativeGetBtnTitle()Ljava/lang/String;
.end method

.method private static native nativeGetCustomDevId()Ljava/lang/String;
.end method

.method private static native nativeGetDevCusLabel()Ljava/lang/String;
.end method

.method private static native nativeGetDevIdMode()I
.end method

.method private static native nativeGetDevRndLabel()Ljava/lang/String;
.end method

.method private static native nativeGetModeLabel()Ljava/lang/String;
.end method

.method private static native nativeGetSelfHp()I
.end method

.method private static native nativeGetTargetLabel()Ljava/lang/String;
.end method

.method private static native nativeIsManualBoomOn()Z
.end method

.method private static native nativeOnSize(II)V
.end method

.method private static native nativeOnlineRefresh()V
.end method

.method private static native nativeScavAction(I)V
.end method

.method private static native nativeSelectScavTarget(I)V
.end method

.method private static native nativeSetBeautyGfxInitial(Z)V
.end method

.method private static native nativeSetBlastMode(I)V
.end method

.method private static native nativeSetDevIdConfig(ILjava/lang/String;)V
.end method

.method private static native nativeSetMode(I)V
.end method

.method private static native nativeToggleBeautyGfx()V
.end method

.method private static native nativeToggleBlastMode()I
.end method

.method private static persistDevCfg(Landroid/content/Context;)V
    .locals 2

    .line 63
    :try_start_0
    const-string v0, "gnsj_scav_devid"

    const/4 v1, 0x0

    invoke-virtual {p0, v0, v1}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object p0

    invoke-interface {p0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    const-string v0, "mode"

    .line 64
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetDevIdMode()I

    move-result v1

    invoke-interface {p0, v0, v1}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    const-string v0, "custom"

    .line 65
    invoke-static {}, Lcom/gnsj/GnsjBridge;->nativeGetCustomDevId()Ljava/lang/String;

    move-result-object v1

    invoke-interface {p0, v0, v1}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    .line 66
    invoke-interface {p0}, Landroid/content/SharedPreferences$Editor;->apply()V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    goto :goto_0

    .line 67
    :catchall_0
    move-exception p0

    :goto_0
    nop

    .line 68
    return-void
.end method

.method public static start(Landroid/app/Activity;I)V
    .locals 6

    .line 71
    sput p1, Lcom/gnsj/GnsjBridge;->sMode:I

    .line 72
    sput-object p0, Lcom/gnsj/GnsjBridge;->sActivity:Landroid/app/Activity;

    .line 74
    :try_start_0
    const-string v0, "LITEAPKS.COM"

    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    .line 77
    goto :goto_0

    .line 75
    :catchall_0
    move-exception v0

    .line 76
    invoke-virtual {v0}, Ljava/lang/Throwable;->printStackTrace()V

    .line 78
    :goto_0
    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->nativeSetMode(I)V

    .line 79
    const/4 v0, 0x2

    const/4 v1, 0x0

    if-ne p1, v0, :cond_0

    .line 81
    :try_start_1
    const-string v2, "gnsj_scav_devid"

    invoke-virtual {p0, v2, v1}, Landroid/app/Activity;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v2

    .line 82
    const-string v3, "mode"

    invoke-interface {v2, v3, v1}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I

    move-result v3

    const-string v4, "custom"

    const-string v5, ""

    invoke-interface {v2, v4, v5}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    invoke-static {v3, v2}, Lcom/gnsj/GnsjBridge;->nativeSetDevIdConfig(ILjava/lang/String;)V
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_1

    goto :goto_1

    .line 83
    :catchall_1
    move-exception v2

    :goto_1
    nop

    .line 85
    :cond_0
    if-ne p1, v0, :cond_2

    .line 87
    :try_start_2
    invoke-static {}, Lcom/gnsj/GnsjBridge;->isBeautySupported()Z

    move-result p1

    if-eqz p1, :cond_1

    .line 88
    const-string p1, "gnsj_beauty_gfx"

    invoke-virtual {p0, p1, v1}, Landroid/app/Activity;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object p1

    .line 89
    const-string v0, "on"

    const/4 v2, 0x1

    invoke-interface {p1, v0, v2}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z

    move-result p1

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->nativeSetBeautyGfxInitial(Z)V
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_3

    .line 92
    :cond_1
    :try_start_3
    const-string p1, "gnsj_scav_modes"

    invoke-virtual {p0, p1, v1}, Landroid/app/Activity;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object p1

    .line 93
    const-string v0, "blast_mode"

    invoke-interface {p1, v0, v1}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I

    move-result p1

    invoke-static {p1}, Lcom/gnsj/GnsjBridge;->nativeSetBlastMode(I)V
    :try_end_3
    .catchall {:try_start_3 .. :try_end_3} :catchall_2

    goto :goto_2

    .line 94
    :catchall_2
    move-exception p1

    :goto_2
    goto :goto_3

    .line 95
    :catchall_3
    move-exception p1

    :goto_3
    nop

    .line 98
    :cond_2
    new-instance p1, Landroid/os/Handler;

    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    move-result-object v0

    invoke-direct {p1, v0}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    .line 99
    new-instance v0, Lcom/gnsj/GnsjBridge$1;

    invoke-direct {v0, p0, p1}, Lcom/gnsj/GnsjBridge$1;-><init>(Landroid/app/Activity;Landroid/os/Handler;)V

    invoke-virtual {p1, v0}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    .line 127
    return-void
.end method
