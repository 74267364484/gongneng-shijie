// 功能世界 native 核心 —— 菜单壳沿用包内的 uk.lgl 9MOD 模板，这里只实现它的 native 端。
#include <jni.h>
#include <android/log.h>
#include <dlfcn.h>
#include <link.h>
#include <pthread.h>
#include <unistd.h>
#include <stdint.h>
#include <string.h>
#include "dobby.h"

#define LOGT "GNSJ"
#define LOGI(...) __android_log_print(ANDROID_LOG_INFO, LOGT, __VA_ARGS__)

// ---------------- 功能编号（Java 侧菜单开关的 id） ----------------
enum {
    F_GOD      = 101, // 无敌
    F_ONEHIT   = 102, // 秒杀
    F_DMG2     = 103, // 伤害倍增
    F_AMMO     = 104, // 无限弹药
    F_NORELOAD = 105, // 免换弹
    F_NORECOIL = 106, // 无后坐力
    F_NOACC    = 107, // 无散布
    F_SPEED    = 108, // 加速
    F_JUMP     = 109, // 无限跳
    F_DEPLOY   = 110, // 无视部署倒计时
    F_FOV      = 111, // 超广角
};

static volatile bool g_on[512];
static volatile bool g_ready = false;

// ---------------- il2cpp 函数指针（地址 = base + RVA，来自 Il2CppDumper） ----------------
#define RVA_get_Local          0x122532c
#define RVA_PC_Update          0x1227530
#define RVA_PC_LateUpdate      0x122cb4c
#define RVA_PC_Movement        0x122b8e0
#define RVA_PC_RpcUpdateHealth 0x122d8f8
#define RVA_PC_CmdDamage       0x1228e8c
#define RVA_Weapon_Update      0x12904e0
#define RVA_Weapon_Reload      0x1291140
#define RVA_PC_UpdateCombat    0x122031c
#define RVA_Cam_setFOV         0x259b0a8

static void* (*p_get_Local)(const void*) = nullptr;
static void  (*p_set_fov)(void*, float, const void*) = nullptr;

static void  (*o_Update)(void*, const void*) = nullptr;
static void  (*o_LateUpdate)(void*, const void*) = nullptr;
static void  (*o_Movement)(void*, const void*) = nullptr;
static void  (*o_WeaponUpdate)(void*, const void*) = nullptr;
static void  (*o_WeaponReload)(void*, const void*) = nullptr;
static void  (*o_UpdateCombat)(void*, const void*) = nullptr;
static void  (*o_RpcUpdateHealth)(void*, int, uint8_t, const void*) = nullptr;
static void  (*o_CmdDamage)(void*, uint8_t, uint8_t, uint8_t, uint32_t, uint8_t, void*, const void*) = nullptr;

static inline void* local_player() {
    return p_get_Local ? p_get_Local(nullptr) : nullptr;
}

// ---------------- hooks ----------------
// PlayerControl.Update 之后：改本地玩家字段（health 0x80, safeToDeploy 0x79, respawnTimer 0x7C, grounded 0xAD, playerSpeed 0xA8）
static void h_Update(void* self, const void* m) {
    o_Update(self, m);
    if (!p_get_Local) return;
    void* me = local_player();
    if (!me || self != me) return;
    char* p = (char*)self;
    if (g_on[F_GOD])    *(int*)(p + 0x80) = 100;
    if (g_on[F_JUMP])   *(uint8_t*)(p + 0xAD) = 1;
    if (g_on[F_DEPLOY]) { *(uint8_t*)(p + 0x79) = 1; *(float*)(p + 0x7C) = 0.0f; }
}

// PlayerControl.LateUpdate 之后：视野（camFov 0x17C / localCamera 0x170）
static void h_LateUpdate(void* self, const void* m) {
    o_LateUpdate(self, m);
    if (!g_on[F_FOV] || !p_get_Local) return;
    void* me = local_player();
    if (!me || self != me) return;
    char* p = (char*)self;
    *(float*)(p + 0x18C) = 100.0f;
    void* cam = *(void**)(p + 0x180);
    if (cam && p_set_fov) p_set_fov(cam, 100.0f, nullptr);
}

// PlayerControl.Movement：临时放大 playerSpeed（默认 5.0）
static void h_Movement(void* self, const void* m) {
    if (!g_on[F_SPEED] || !p_get_Local) { o_Movement(self, m); return; }
    void* me = local_player();
    if (self != me) { o_Movement(self, m); return; }
    float* sp = (float*)((char*)self + 0xA8);
    float old = *sp;
    if (old > 0.0f && old < 30.0f) *sp = old * 1.8f;
    o_Movement(self, m);
    *sp = old;
}

// PlayerControl.RpcUpdateHealth：本地玩家血量不让它掉
static void h_RpcUpdateHealth(void* self, int health, uint8_t inc, const void* m) {
    if (g_on[F_GOD] && p_get_Local && self == local_player() && health < 100) health = 100;
    o_RpcUpdateHealth(self, health, inc, m);
}

// PlayerControl.CmdDamageEntities：出门前把伤害字节改掉（byte 范围 0..255）
static void h_CmdDamage(void* self, uint8_t dmgType, uint8_t weaponID, uint8_t dmg,
                        uint32_t target, uint8_t isNPC, void* data, const void* m) {
    if (g_on[F_ONEHIT]) {
        dmg = 255;
    } else if (g_on[F_DMG2]) {
        int d = (int)dmg * 2;
        dmg = (uint8_t)(d > 255 ? 255 : d);
    }
    o_CmdDamage(self, dmgType, weaponID, dmg, target, isNPC, data, m);
}

// Weapon.Update 之后：弹药（ammo 0xC4 / mag 0xC8 / isReloading 0xB4），只对本地玩家手上的武器生效
static void h_WeaponUpdate(void* self, const void* m) {
    o_WeaponUpdate(self, m);
    bool ammo = g_on[F_AMMO], nr = g_on[F_NORELOAD];
    if (!ammo && !nr) return;
    char* w = (char*)self;
    void* pl = *(void**)(w + 0x168);
    if (pl && p_get_Local && pl != local_player()) return;
    *(int*)(w + 0xD4) = 999;
    *(int*)(w + 0xD8) = 999;
    if (nr) *(uint8_t*)(w + 0xC4) = 0;
}

// Weapon.WeaponReload：直接补满并跳过长换弹
static void h_WeaponReload(void* self, const void* m) {
    if (g_on[F_NORELOAD] || g_on[F_AMMO]) {
        char* w = (char*)self;
        *(int*)(w + 0xD4) = 999;
        *(int*)(w + 0xD8) = 999;
        *(uint8_t*)(w + 0xC4) = 0;
        return;
    }
    o_WeaponReload(self, m);
}

// PlayerCombat.UpdateCombat 之后：清后坐力/枪口抖动（weaponKick 0xBC / swayZ 0xC8 / recoilSpring 0xD0），accuracy 0xCC 拉满
static void h_UpdateCombat(void* self, const void* m) {
    o_UpdateCombat(self, m);
    char* c = (char*)self;
    if (g_on[F_NORECOIL]) {
        memset(c + 0xC4, 0, 12);
        *(float*)(c + 0xD0) = 0.0f;
        memset(c + 0xD8, 0, 8);
    }
    if (g_on[F_NOACC]) *(float*)(c + 0xD4) = 1.0f;
}

// ---------------- 线程：等 libil2cpp.so 出来再挂钩 ----------------
static uintptr_t g_base = 0;

static int find_il2cpp(struct dl_phdr_info* info, size_t, void*) {
    if (info->dlpi_name && strstr(info->dlpi_name, "libil2cpp.so")) {
        g_base = (uintptr_t)info->dlpi_addr;
        return 1;
    }
    return 0;
}

static void* worker(void*) {
    // 1) 等 libil2cpp.so 被映射
    while (!g_base) {
        dl_iterate_phdr(find_il2cpp, nullptr);
        if (!g_base) usleep(50000);
    }
    LOGI("libil2cpp base = %p", (void*)g_base);
#ifdef NO_HOOKS
    LOGI("NO_HOOKS build: skip hook install");
    return nullptr;
#endif

    // 2) 等 il2cpp 运行时初始化完成：il2cpp_domain_get() 返回非空，再留 1.5 秒余量
    typedef void* (*t_domain_get)(void);
    t_domain_get domain_get = nullptr;
    void* h = dlopen("libil2cpp.so", RTLD_NOW | RTLD_GLOBAL);
    if (h) domain_get = (t_domain_get)dlsym(h, "il2cpp_domain_get");
    if (domain_get) {
        for (int i = 0; i < 900; i++) {
            if (domain_get() != nullptr) break;
            usleep(100000);
        }
    }
    usleep(1500000);

    p_get_Local = (void* (*)(const void*))(g_base + RVA_get_Local);
    p_set_fov   = (void (*)(void*, float, const void*))(g_base + RVA_Cam_setFOV);

    int r = 0;
    r |= DobbyHook((void*)(g_base + RVA_PC_Update), (void*)h_Update, (void**)&o_Update);
    r |= DobbyHook((void*)(g_base + RVA_PC_LateUpdate), (void*)h_LateUpdate, (void**)&o_LateUpdate);
    r |= DobbyHook((void*)(g_base + RVA_PC_Movement), (void*)h_Movement, (void**)&o_Movement);
    r |= DobbyHook((void*)(g_base + RVA_PC_RpcUpdateHealth), (void*)h_RpcUpdateHealth, (void**)&o_RpcUpdateHealth);
    r |= DobbyHook((void*)(g_base + RVA_PC_CmdDamage), (void*)h_CmdDamage, (void**)&o_CmdDamage);
    r |= DobbyHook((void*)(g_base + RVA_Weapon_Update), (void*)h_WeaponUpdate, (void**)&o_WeaponUpdate);
    r |= DobbyHook((void*)(g_base + RVA_Weapon_Reload), (void*)h_WeaponReload, (void**)&o_WeaponReload);
    r |= DobbyHook((void*)(g_base + RVA_PC_UpdateCombat), (void*)h_UpdateCombat, (void**)&o_UpdateCombat);

    g_ready = true;
    LOGI("hooks installed, result=%d", r);
    return nullptr;
}

// ---------------- JNI: Menu 的 native 方法 ----------------
static jobjectArray make_array(JNIEnv* env, const char** items, int n) {
    jclass cls = env->FindClass("java/lang/String");
    jobjectArray arr = env->NewObjectArray(n, cls, nullptr);
    for (int i = 0; i < n; i++) {
        jstring s = env->NewStringUTF(items[i]);
        env->SetObjectArrayElement(arr, i, s);
        env->DeleteLocalRef(s);
    }
    return arr;
}

extern "C" jobjectArray JNICALL j_GetFeatureList(JNIEnv* env, jobject) {
    static const char* k[] = {
        "Category_功能世界",
        "Collapse_战斗",
        "101_CollapseAdd_Toggle_无敌_True",
        "102_CollapseAdd_Toggle_秒杀_True",
        "103_CollapseAdd_Toggle_伤害倍增_True",
        "104_CollapseAdd_Toggle_无限弹药_True",
        "105_CollapseAdd_Toggle_免换弹_True",
        "106_CollapseAdd_Toggle_无后坐力_True",
        "107_CollapseAdd_Toggle_无散布_True",
        "Collapse_移动",
        "108_CollapseAdd_Toggle_加速_True",
        "109_CollapseAdd_Toggle_无限跳_True",
        "110_CollapseAdd_Toggle_无视部署倒计时_True",
        "Collapse_其他",
        "111_CollapseAdd_Toggle_超广角_True",
    };
    return make_array(env, k, (int)(sizeof(k) / sizeof(k[0])));
}

extern "C" jstring JNICALL j_Icon(JNIEnv* env, jobject) {
    return env->NewStringUTF("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==");
}

extern "C" jstring JNICALL j_IconWebViewData(JNIEnv*, jobject) { return nullptr; }

extern "C" void JNICALL j_Init(JNIEnv*, jobject, jobject, jobject, jobject) {
    LOGI("Menu.Init called");
}

extern "C" jboolean JNICALL j_IsGameLibLoaded(JNIEnv*, jobject) {
    return g_ready ? JNI_TRUE : JNI_FALSE;
}

extern "C" jobjectArray JNICALL j_MiscList(JNIEnv* env, jobject) {
    return make_array(env, nullptr, 0);
}

extern "C" jobjectArray JNICALL j_SettingsList(JNIEnv* env, jobject) {
    static const char* k[] = {
        "Category_设置",
        "-1_Toggle_记住开关状态",
    };
    return make_array(env, k, (int)(sizeof(k) / sizeof(k[0])));
}

extern "C" JNIEXPORT void JNICALL Java_uk_lgl_Preferences_Changes(
        JNIEnv*, jclass, jobject, jint id, jstring, jint, jlong, jboolean bval, jstring) {
    if (id >= 0 && id < 512) g_on[id] = (bval == JNI_TRUE);
}

// ---------------- 入口 ----------------
extern "C" JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* vm, void*) {
    JNIEnv* env = nullptr;
    if (vm->GetEnv((void**)&env, JNI_VERSION_1_6) != JNI_OK) return JNI_ERR;

    static const int kOn[] = {F_GOD, F_ONEHIT, F_DMG2, F_AMMO, F_NORELOAD, F_NORECOIL, F_NOACC, F_SPEED, F_JUMP, F_DEPLOY, F_FOV};
    for (unsigned i = 0; i < sizeof(kOn)/sizeof(kOn[0]); i++) g_on[kOn[i]] = true;


    jclass menu = env->FindClass("uk/lgl/Menu");
    if (menu) {
        static const JNINativeMethod mm[] = {
            {"GetFeatureList", "()[Ljava/lang/String;", (void*)j_GetFeatureList},
            {"Icon", "()Ljava/lang/String;", (void*)j_Icon},
            {"IconWebViewData", "()Ljava/lang/String;", (void*)j_IconWebViewData},
            {"Init", "(Landroid/content/Context;Landroid/widget/TextView;Landroid/widget/TextView;)V", (void*)j_Init},
            {"IsGameLibLoaded", "()Z", (void*)j_IsGameLibLoaded},
            {"MiscList", "()[Ljava/lang/String;", (void*)j_MiscList},
            {"SettingsList", "()[Ljava/lang/String;", (void*)j_SettingsList},
        };
        env->RegisterNatives(menu, mm, 7);
    } else {
        LOGI("FindClass Menu failed");
        env->ExceptionClear();
    }

    jclass pref = env->FindClass("uk/lgl/Preferences");
    if (pref) {
        static const JNINativeMethod pm[] = {
            {"Changes", "(Landroid/content/Context;ILjava/lang/String;IJZLjava/lang/String;)V", (void*)Java_uk_lgl_Preferences_Changes},
        };
        env->RegisterNatives(pref, pm, 1);
    } else {
        env->ExceptionClear();
    }

    pthread_t th;
    pthread_create(&th, nullptr, worker, nullptr);
    pthread_detach(th);
    LOGI("JNI_OnLoad done");
    return JNI_VERSION_1_6;
}
