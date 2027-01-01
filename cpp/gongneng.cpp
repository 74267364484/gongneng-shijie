// 功能世界 native 核心（统一编译四个版本：菜单英文/菜单汉化、清道夫/清道夫汉化）
// - 全部字段偏移与方法地址在 Unity 主线程经 il2cpp 反射按名字解析
// - Dobby 静态链接挂钩
// - Java 悬浮层只读 C++ 快照与动作队列，不跨线程调用 Unity API

#include <jni.h>
#include <android/log.h>
#include <dlfcn.h>
#include <link.h>
#include <pthread.h>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <signal.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdarg.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <string>
#include <vector>
#include <unordered_map>
#include <mutex>
#include <atomic>
#include <algorithm>
#include <cctype>

#include "dobby.h"
#include "features.hpp"
#ifndef BEAUTY_GFX
#define BEAUTY_GFX 0
#endif
#ifndef HQ_RC1
#define HQ_RC1 0
#endif
#ifndef HQ_RC2
#define HQ_RC2 0
#endif

#ifndef MODE_SCAV
#define MODE_SCAV 0
#endif
#ifndef MENU_ZH
#define MENU_ZH 0
#endif
#ifndef ENABLE_ZH
#define ENABLE_ZH 0
#endif

#define LOGT "GNSJ"

// ---------------- 基础日志（文件 + logcat） ----------------
static char g_log_path[512] = {0};
static char g_log_path_internal[512] = {0};
static volatile int g_stage = 0;
static std::atomic<uint64_t> g_tick_count{0};
static long long now_ms() {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000LL + ts.tv_nsec / 1000000LL;
}
static void logf(const char* fmt, ...) {
    char buf[1024];
    va_list ap; va_start(ap, fmt);
    int n = vsnprintf(buf, sizeof(buf) - 2, fmt, ap);
    va_end(ap);
    if (n < 0) return;
    if (n > (int)sizeof(buf) - 2) n = (int)sizeof(buf) - 2;
    buf[n++] = '\n'; buf[n] = 0;
#ifndef TEST_HARNESS
    __android_log_print(ANDROID_LOG_INFO, LOGT, "%s", buf);
#else
    fprintf(stderr, "%s", buf);
#endif
    if (g_log_path_internal[0]) {
        int fd = open(g_log_path_internal, O_WRONLY | O_CREAT | O_APPEND, 0666);
        if (fd >= 0) { ssize_t r = write(fd, buf, n); (void)r; close(fd); }
    }
    if (g_log_path[0]) {
        int fd = open(g_log_path, O_WRONLY | O_CREAT | O_APPEND, 0666);
        if (fd >= 0) { ssize_t r = write(fd, buf, n); (void)r; close(fd); }
    }
}
static void init_log_path(const char* pkg) {
    if (!pkg || !pkg[0]) pkg = "com.MA.Polyfield";
    char dir[256];
    snprintf(dir, sizeof(dir), "/storage/emulated/0/Android/data/%s/files", pkg);
    mkdir(dir, 0777);
    snprintf(g_log_path, sizeof(g_log_path), "%s/gnsj_log.txt", dir);
    snprintf(dir, sizeof(dir), "/data/user/0/%s/files", pkg);
    mkdir(dir, 0777);
    snprintf(g_log_path_internal, sizeof(g_log_path_internal), "%s/gnsj_log.txt", dir);
}
static void sig_handler(int sig, siginfo_t* info, void* uctx) {
    unsigned long pc = 0, lr = 0;
#if defined(__aarch64__)
    ucontext_t* uc = (ucontext_t*)uctx;
    pc = (unsigned long)uc->uc_mcontext.pc;
    lr = (unsigned long)uc->uc_mcontext.regs[30];
#endif
    char buf[256];
    int n = snprintf(buf, sizeof(buf), "!! SIGNAL %d addr=%p pc=%p lr=%p stage=%d\n", sig, info ? info->si_addr : 0, (void*)pc, (void*)lr, g_stage);
    const char* lp[2] = { g_log_path_internal, g_log_path };
    for (int k = 0; k < 2; k++) if (lp[k][0]) {
        int fd = open(lp[k], O_WRONLY | O_CREAT | O_APPEND, 0666);
        if (fd >= 0) { ssize_t r = write(fd, buf, n); (void)r; close(fd); }
    }
    struct sigaction sa; memset(&sa, 0, sizeof(sa)); sa.sa_handler = SIG_DFL; sigaction(sig, &sa, nullptr);
    signal(sig, SIG_DFL);
    raise(sig);
}
static void install_sig_handlers() {
    struct sigaction sa; memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = sig_handler; sa.sa_flags = SA_SIGINFO; sigemptyset(&sa.sa_mask);
    sigaction(SIGSEGV, &sa, nullptr); sigaction(SIGBUS, &sa, nullptr);
    sigaction(SIGILL, &sa, nullptr); sigaction(SIGABRT, &sa, nullptr);
}

// ---------------- 功能状态存储 ----------------
static std::atomic<bool> g_on[4096];
static std::atomic<int> g_int[4096];
static char g_str[16][512];
static pthread_mutex_t g_str_mtx = PTHREAD_MUTEX_INITIALIZER;
static std::atomic<bool> g_core_ready{false};
static std::atomic<bool> g_il2cpp_inited{false};
static std::atomic<pid_t> g_main_tid{0};
static int g_mode = MODE_SCAV ? 2 : 1; // 1=菜单版, 2=清道夫版

static int get_idx_str(int id) { return id - 5000; }
static void set_gstr(int id, const std::string& v) {
    int idx = get_idx_str(id);
    if (idx < 0 || idx >= 16) return;
    pthread_mutex_lock(&g_str_mtx);
    strncpy(g_str[idx], v.c_str(), sizeof(g_str[idx]) - 1);
    g_str[idx][sizeof(g_str[idx]) - 1] = 0;
    pthread_mutex_unlock(&g_str_mtx);
}
static std::string get_gstr(int id) {
    int idx = get_idx_str(id);
    if (idx < 0 || idx >= 16) return "";
    char tmp[512];
    pthread_mutex_lock(&g_str_mtx);
    strncpy(tmp, g_str[idx], sizeof(tmp) - 1);
    tmp[sizeof(tmp) - 1] = 0;
    pthread_mutex_unlock(&g_str_mtx);
    return std::string(tmp);
}

// 按钮动作队列（UI线程压入 -> Unity主线程消费）
static std::atomic<int> g_act_queue[256];
static std::atomic<int> g_act_w{0}, g_act_r{0};
static void push_action(int id) {
    int w = g_act_w.load(std::memory_order_relaxed);
    int nw = (w + 1) % 256;
    if (nw != g_act_r.load(std::memory_order_acquire)) {
        g_act_queue[w].store(id, std::memory_order_relaxed);
        g_act_w.store(nw, std::memory_order_release);
    }
}
static int pop_action() {
    int r = g_act_r.load(std::memory_order_acquire);
    if (r == g_act_w.load(std::memory_order_acquire)) return 0;
    int v = g_act_queue[r].load(std::memory_order_relaxed);
    g_act_r.store((r + 1) % 256, std::memory_order_release);
    return v;
}

// ---------------- il2cpp 反射 API ----------------
static void* (*p_dom_get)(void);
static void** (*p_dom_asms)(void*, size_t*);
static void* (*p_asm_img)(void*);
static const char* (*p_img_name)(void*);
static void* (*p_cls_from_name)(void*, const char*, const char*);
static void* (*p_fld_from_name)(void*, const char*);
static size_t (*p_fld_off)(void*);
static void (*p_fld_static_get)(void*, void*);
static void* (*p_m_from_name)(void*, const char*, int);
static void* (*p_cls_parent)(void*);
static const void* (*p_cls_type)(void*);
static void* (*p_type_obj)(const void*);
static void (*p_rt_cinit)(void*);
static void* (*p_str_new)(const char*);
static void* (*p_rt_invoke)(void*, void*, void**, void**);
static void* (*p_fld_type)(void*);
static void* (*p_cls_from_type)(void*);
static void* (*p_array_new)(void*, int);
static uint32_t (*p_gchandle_new)(void*, bool);
static void* (*p_gchandle_get)(uint32_t);
static void* (*p_cls_methods)(void*, void**);
static void* (*p_m_param)(void*, unsigned int);
static const char* (*p_m_getname)(const void*);
static char* (*p_type_name)(const void*);
static void (*p_il2_free)(void*);
static uintptr_t g_il2_base = 0, g_il2_end = 0;

static bool g_il2_syms_ok = false;
static void load_il2cpp_apis() {
    void* h = dlopen("libil2cpp.so", RTLD_NOW | RTLD_GLOBAL | RTLD_NOLOAD);
    if (!h) h = dlopen("libil2cpp.so", RTLD_NOW | RTLD_GLOBAL);
    if (!h) { logf("il2cpp dlopen failed"); return; }
#define GS(member, expname) p_##member = reinterpret_cast<decltype(p_##member)>(dlsym(h, expname))
    GS(dom_get, "il2cpp_domain_get");
    GS(dom_asms, "il2cpp_domain_get_assemblies");
    GS(asm_img, "il2cpp_assembly_get_image");
    GS(img_name, "il2cpp_image_get_name");
    GS(cls_from_name, "il2cpp_class_from_name");
    GS(fld_from_name, "il2cpp_class_get_field_from_name");
    GS(fld_off, "il2cpp_field_get_offset");
    GS(fld_static_get, "il2cpp_field_static_get_value");
    GS(m_from_name, "il2cpp_class_get_method_from_name");
    GS(cls_parent, "il2cpp_class_get_parent");
    GS(cls_type, "il2cpp_class_get_type");
    GS(type_obj, "il2cpp_type_get_object");
    GS(rt_cinit, "il2cpp_runtime_class_init");
    GS(str_new, "il2cpp_string_new");
    GS(rt_invoke, "il2cpp_runtime_invoke");
#undef GS
    p_fld_type = (void*(*)(void*))dlsym(h, "il2cpp_field_get_type");
    p_cls_from_type = (void*(*)(void*))dlsym(h, "il2cpp_class_from_type");
    p_array_new = (void*(*)(void*, int))dlsym(h, "il2cpp_array_new");
    p_gchandle_new = (uint32_t(*)(void*, bool))dlsym(h, "il2cpp_gchandle_new");
    p_gchandle_get = (void*(*)(uint32_t))dlsym(h, "il2cpp_gchandle_get_target");
    p_cls_methods = (void*(*)(void*, void**))dlsym(h, "il2cpp_class_get_methods");
    p_m_param = (void*(*)(void*, unsigned int))dlsym(h, "il2cpp_method_get_param");
    p_m_getname = (const char*(*)(const void*))dlsym(h, "il2cpp_method_get_name");
    p_type_name = (char*(*)(const void*))dlsym(h, "il2cpp_type_get_name");
    p_il2_free = (void(*)(void*))dlsym(h, "il2cpp_free");

    void* missing[] = {(void*)p_dom_get, (void*)p_dom_asms, (void*)p_asm_img, (void*)p_img_name, (void*)p_cls_from_name,
        (void*)p_fld_from_name, (void*)p_fld_off, (void*)p_fld_static_get, (void*)p_m_from_name, (void*)p_cls_parent,
        (void*)p_cls_type, (void*)p_type_obj, (void*)p_rt_cinit, (void*)p_str_new};
    int nMiss = 0; for (void* m : missing) if (!m) nMiss++;
    g_il2_syms_ok = (nMiss == 0);
    logf("il2cpp apis loaded, missing=%d", nMiss);

    Dl_info di;
    if (dladdr((void*)p_str_new, &di) && di.dli_fbase) {
        g_il2_base = (uintptr_t)di.dli_fbase;
        g_il2_end = g_il2_base + 0x4000000;
    }
}

struct Vec3 { float x, y, z; };
static inline Vec3 operator+(Vec3 a, Vec3 b) { return {a.x+b.x, a.y+b.y, a.z+b.z}; }
static inline Vec3 operator-(Vec3 a, Vec3 b) { return {a.x-b.x, a.y-b.y, a.z-b.z}; }
static inline Vec3 operator*(Vec3 a, float s) { return {a.x*s, a.y*s, a.z*s}; }
static inline float vlen(Vec3 a) { return sqrtf(a.x*a.x + a.y*a.y + a.z*a.z); }
static inline Vec3 vnorm(Vec3 a) { float l = vlen(a); return l > 1e-5f ? a * (1.0f/l) : Vec3{0,0,1}; }

struct MRef { void* ptr = nullptr; void* mi = nullptr; };

static void* g_ac_img = nullptr;
static void* find_class(const char* ns, const char* name) {
    if (!p_cls_from_name) return nullptr;
    if (g_ac_img && (!ns || !ns[0])) {
        void* c = p_cls_from_name(g_ac_img, "", name);
        if (c) return c;
    }
    if (!p_dom_get || !p_dom_asms) return nullptr;
    void* dom = p_dom_get();
    if (!dom) return nullptr;
    size_t cnt = 0;
    void** asms = p_dom_asms(dom, &cnt);
    if (!asms || cnt > 1000) return nullptr;
    const char* ns0 = ns ? ns : "";
    for (size_t i = 0; i < cnt; i++) {
        void* img = p_asm_img(asms[i]);
        if (!img) continue;
        void* c = p_cls_from_name(img, ns0, name);
        if (c) return c;
    }
    return nullptr;
}
static void* find_field_up(void* cls, const char* name) {
    while (cls) {
        void* f = p_fld_from_name(cls, name);
        if (f) return f;
        cls = p_cls_parent(cls);
    }
    return nullptr;
}
static int FO(void* cls, const char* name) {
    void* f = find_field_up(cls, name);
    if (!f || !p_fld_off) return -1;
    return (int)p_fld_off(f);
}
static MRef RM(void* cls, const char* name, int argc) {
    MRef r;
    if (!cls || !p_m_from_name) return r;
    void* cur = cls;
    void* mi = nullptr;
    while (cur && !mi) {
        mi = p_m_from_name(cur, name, argc);
        if (!mi) cur = p_cls_parent(cur);
    }
    if (mi) {
        r.mi = mi;
        r.ptr = *(void**)mi; // MethodInfo->methodPointer 偏移 0（前面已实测验证）
        if (g_il2_base && ((uintptr_t)r.ptr < g_il2_base || (uintptr_t)r.ptr >= g_il2_end)) {
            logf("WARN method %s ptr %p outside il2cpp range", name, r.ptr);
            r.ptr = nullptr; r.mi = nullptr;
        }
    }
    return r;
}
// 精确解析 SceneManager.LoadScene(int sceneBuildIndex) 重载，避免 LoadScene(string) 混淆
static MRef RM_loadscene_int(void* cls) {
    MRef r;
    if (!cls || !p_cls_methods || !p_m_getname || !p_m_param) return r;
    void* it = nullptr; void* mi = nullptr;
    while ((mi = p_cls_methods(cls, &it)) != nullptr) {
        const char* mn = p_m_getname(mi);
        if (!mn || strcmp(mn, "LoadScene") != 0) continue;
        void* p0 = p_m_param(mi, 0);
        if (!p0 || p_m_param(mi, 1) != nullptr) continue;
        bool isInt = false;
        if (p_type_name) {
            char* tn = p_type_name(p0);
            if (tn) {
                isInt = (strcmp(tn, "System.Int32") == 0);
                if (p_il2_free) p_il2_free(tn);
            }
        }
        if (isInt || *(void**)mi == (void*)(g_il2_base + 0x25d18b8)) {
            r.mi = mi; r.ptr = *(void**)mi;
            return r;
        }
    }
    return r;
}
static void* static_obj(void* cls, const char* field) {
    if (!cls) return nullptr;
    void* f = find_field_up(cls, field);
    if (!f || !p_fld_static_get) return nullptr;
    void* v = nullptr;
    p_fld_static_get(f, &v);
    return v;
}

// IL2CPP 对象读取小工具
static inline bool valid_obj(void* o) {
    uintptr_t a = (uintptr_t)o;
    return a > 0x10000 && (a & 3) == 0;
}
template<typename T>
static inline T rf(void* o, int off) {
    if (!valid_obj(o) || off < 0) return T{};
    return *(T*)((char*)o + off);
}
template<typename T>
static inline void wf(void* o, int off, T v) {
    if (!valid_obj(o) || off < 0) return;
    *(T*)((char*)o + off) = v;
}
static std::string u16_to_utf8(void* s, int maxLen = 512) {
    if (!valid_obj(s) || !p_str_new) return "";
    int len = *(int*)((char*)s + 0x10);
    if (len <= 0 || len > 65536) return "";
    int n = len > maxLen ? maxLen : len;
    const uint16_t* ch = (const uint16_t*)((char*)s + 0x14);
    std::string out;
    out.reserve(n);
    for (int i = 0; i < n; i++) {
        uint32_t c = ch[i];
        if (c >= 0xD800 && c <= 0xDBFF && i + 1 < n) {
            uint32_t c2 = ch[i + 1];
            if (c2 >= 0xDC00 && c2 <= 0xDFFF) { c = 0x10000 + ((c - 0xD800) << 10) + (c2 - 0xDC00); i++; }
        }
        if (c == 0) continue;
        if (c < 0x80) out.push_back((char)c);
        else if (c < 0x800) { out.push_back((char)(0xC0 | (c >> 6))); out.push_back((char)(0x80 | (c & 0x3F))); }
        else if (c < 0x10000) { out.push_back((char)(0xE0 | (c >> 12))); out.push_back((char)(0x80 | ((c >> 6) & 0x3F))); out.push_back((char)(0x80 | (c & 0x3F))); }
        else { out.push_back((char)(0xF0 | (c >> 18))); out.push_back((char)(0x80 | ((c >> 12) & 0x3F))); out.push_back((char)(0x80 | ((c >> 6) & 0x3F))); out.push_back((char)(0x80 | (c & 0x3F))); }
    }
    return out;
}

// 遍历 IL2CPP Dictionary<string, T>（前面在 qemu-user 真实增删实测：_entries@24, _count@32, 项步长24, value@+16）
template<typename F>
static void each_dict(void* dict, F cb) {
    if (!valid_obj(dict)) return;
    void* entries = *(void**)((char*)dict + 24);
    int count = *(int*)((char*)dict + 32);
    if (!valid_obj(entries) || count <= 0 || count > 10000) return;
    for (int i = 0; i < count; i++) {
        unsigned char* ep = (unsigned char*)entries + 0x20 + i * 24;
        int hc = *(int*)ep;
        if (hc < 0) continue;
        void* key = *(void**)(ep + 8);
        void* val = *(void**)(ep + 16);
        if (!val || !key) continue;
        if (!cb(key, val)) return;
    }
}
// 遍历 List<T>（_items@16, _size@24, 引用元素在 +0x20 起每 8 字节）
template<typename F>
static void each_list(void* list, F cb) {
    if (!valid_obj(list)) return;
    void* items = *(void**)((char*)list + 16);
    int size = *(int*)((char*)list + 24);
    if (!valid_obj(items) || size <= 0 || size > 4096) return;
    for (int i = 0; i < size; i++) {
        void* el = *(void**)((char*)items + 0x20 + i * 8);
        cb(el, i);
    }
}

// ---------------- 类与字段缓存 ----------------
static void *c_pc = nullptr, *c_pcbt = nullptr, *c_w = nullptr, *c_gadget = nullptr, *c_npc = nullptr;
static void *c_veh = nullptr, *c_pv = nullptr, *c_bullet = nullptr, *c_cg = nullptr;
static void *c_gm = nullptr, *c_mm = nullptr, *c_psu = nullptr, *c_hud = nullptr, *c_ii = nullptr;
static void *c_pm = nullptr, *c_nm = nullptr, *c_vm = nullptr, *c_invlist = nullptr, *g_str_class = nullptr;
static void *c_cam = nullptr, *c_comp = nullptr, *c_tr = nullptr, *c_rb = nullptr, *c_anim = nullptr, *c_obj = nullptr;
static void *c_text = nullptr, *c_font = nullptr, *c_res = nullptr, *c_ev = nullptr;

static int O_pc_health=-1, O_pc_hcCd=-1, O_pc_dead=-1, O_pc_deploy=-1, O_pc_respT=-1, O_pc_speed=-1,
    O_pc_gnd=-1, O_pc_inX=-1, O_pc_inY=-1, O_pc_rigid=-1, O_pc_shake=-1, O_pc_fov=-1, O_pc_lcam=-1,
    O_pc_team=-1, O_pc_pid=-1, O_pc_cpos=-1, O_pc_voted=-1, O_pc_pcb=-1, O_pc_pv=-1, O_pc_hud=-1, O_pc_cg=-1,
    O_pc_bfired=-1, O_pc_gthrown=-1, O_pc_rdone=-1, O_pc_krate=-1, O_pc_drate=-1, O_pc_erate=-1, O_pc_nrate=-1,
    O_pc_pw=-1, O_pc_tkw=-1, O_pc_netT=-1;
static int O_pc_vkicked = -1, O_gm_gray = -1, O_gm_blur = -1, O_pc_ready = -1, O_mc_onlineBtn = -1;
static int O_mc_ipInput = -1, O_mc_serverListLoading = -1, O_mc_serverListRefresh = -1;

static int O_pcb_pc=-1, O_pcb_kick=-1, O_pcb_sway=-1, O_pcb_rs=-1, O_pcb_acc=-1, O_pcb_inv=-1;
static int O_w_dmg=-1, O_w_rng=-1, O_w_spr=-1, O_w_mag=-1, O_w_aimfov=-1, O_w_oh=-1, O_w_ohb=-1,
    O_w_isrl=-1, O_w_cd=-1, O_w_magsz=-1, O_w_clipsz=-1, O_w_ammo=-1, O_w_magcnt=-1, O_w_pl=-1, O_w_fp=-1, O_w_cls=-1;
static int O_g_dmg=-1, O_g_rng=-1, O_g_mag=-1, O_g_aimfov=-1, O_g_isrl=-1, O_g_cd=-1, O_g_ammo=-1, O_g_magcnt=-1,
    O_g_pl=-1, O_g_fp=-1, O_g_cls=-1;
static int O_ii_type=-1, O_ii_w=-1, O_ii_amt=-1;
static int O_npc_hp=-1, O_npc_dead=-1, O_npc_team=-1, O_npc_cg=-1, O_npc_rigid=-1;
static int O_veh_hp=-1, O_veh_lap=-1;
static int O_pv_cv=-1, O_pv_cvid=-1, O_pv_cvs=-1, O_pv_pc=-1, O_pv_rep=-1, O_pv_rst=-1, O_pv_rrt=-1,
    O_pv_sgv=-1, O_pv_sgs=-1, O_pv_sgt=-1;
static int O_b_dmg=-1, O_b_rng=-1, O_b_td=-1, O_b_pl=-1;
static int O_cg_head=-1, O_cg_chest=-1, O_cg_anim=-1, O_cg_ctrlcols=-1;
static int O_hud_supp=-1, O_hud_vig=-1;

// 方法指针引用
static MRef M_get_Local, M_pc_SetColliders, M_pc_SafeToDeploy, M_pc_GrenadeInfo, M_phys_ignorecol;
static MRef M_pp_DeleteKey, M_pp_HasKey, M_pp_GetString, M_ui_setinteract, M_obj_typeof_menucontrol;
static void* c_pp = nullptr, *c_mc_menucontrol = nullptr, *c_sysinfo = nullptr, *c_da = nullptr, *c_sel_ui = nullptr;
static MRef M_tr_getpos, M_tr_setpos, M_tr_fwd, M_tr_right;
static MRef M_rb_getvel, M_rb_setvel, M_rb_setgrav, M_rb_setpos;
static MRef M_comp_tr, M_comp_go, M_obj_name;
static MRef M_cam_w2s, M_cam_main, M_cam_setfov, M_cam_getfov;
static MRef M_anim_bone;
static MRef M_pcb_Grenade, M_pcb_Shoot, M_pcb_PickUp, M_pcb_SelInv, M_pcb_CreateW;
static MRef M_pcu_PVP_netid, M_nb_netid;
static MRef M_gm_getinst, M_mm_getinst, M_gm_Respawn, M_gm_SpawnVeh, M_mm_SpawnObj, M_mm_SpawnList, M_mm_LoadMap;
static MRef M_pc_CmdDmg, M_pc_CmdChat, M_pc_CmdTeam, M_pc_CmdClass, M_pc_SetCSpawn;
static MRef M_pv_GetInOut, M_pv_CmdSyncTr, M_pv_CmdVehShoot, M_pv_RepairVeh;
static MRef M_veh_LocalShoot, M_veh_GetRb, M_veh_Repair, M_veh_GetSeats, M_veh_SyncWepAim;
static MRef M_pm_GetById, M_nm_GetById, M_psu_killlogics;
static MRef M_res_findall, M_res_getbuiltin, M_font_dyn, M_text_setfont, M_text_getfont, M_text_gettext;
static MRef M_gu_vecstr;
static MRef M_pp_Save, M_time_setts, M_nm_getsingleton, M_nm_isonline, M_nm_stopclient, M_nm_stophost, M_sm_load0;
static MRef M_btn_getonClick, M_ue_invoke, M_ui_getinteract, M_in_gettext, M_in_settext, M_pv_IsInVehicle;

// 被 Dobby 挂钩的原函数跳板
static void (*o_EventSystemUpdate)(void*, const void*) = nullptr;
static int (*o_il2cpp_init)(const char*) = nullptr;
static void (*o_PC_Update)(void*, const void*) = nullptr;
static void (*o_PC_LateUpdate)(void*, const void*) = nullptr;
static void (*o_PC_FixedUpdate)(void*, const void*) = nullptr;
static bool (*o_PC_IsGrounded)(void*, const void*) = nullptr;
static bool (*o_PC_SafeToDeploy)(void*, Vec3, const void*) = nullptr;
static void (*o_PC_RpcRespawn)(void*, void*, uint32_t, const void*) = nullptr;
static void (*o_GM_VoteKick)(void*, uint32_t, uint32_t, const void*) = nullptr;
static void (*o_CKL)(void*, void*, void*, void*, int, int, int, int, uint32_t, const void*) = nullptr;
static void (*o_CmdDamage)(void*, uint8_t, uint8_t, uint8_t, uint32_t, uint8_t, void*, const void*) = nullptr;
static void (*o_W_Update)(void*, const void*) = nullptr;
static void (*o_W_Reload)(void*, const void*) = nullptr;
static void (*o_W_CheckEmpty)(void*, const void*) = nullptr;
static void (*o_W_FireBullet)(void*, Vec3, const void*) = nullptr;
static void (*o_Gadget_Update)(void*, const void*) = nullptr;
static void (*o_Gadget_FireBullet)(void*, Vec3, const void*) = nullptr;
static void (*o_PCB_UpdateCombat)(void*, const void*) = nullptr;
static bool (*o_PCB_CanShoot)(void*, const void*) = nullptr;
static void (*o_PCB_CmdShoot)(void*, uint8_t, Vec3, const void*) = nullptr;
static void (*o_PCB_SetGrenadeCount)(void*, int, const void*) = nullptr;
static void (*o_Bullet_FixedUpdate)(void*, const void*) = nullptr;
static void (*o_PV_CmdSyncWeaponAim)(void*, uint32_t, int, Vec3, const void*) = nullptr;
static bool (*o_PV_ServerSeatedIn)(void*, uint32_t, int, const void*) = nullptr;
#if ENABLE_ZH
static void (*o_Text_set_text)(void*, void*, const void*) = nullptr;
#endif



// ---------------- Unity 调用封装 ----------------
static void* get_transform(void* comp) {
    if (!comp || !M_comp_tr.ptr) return nullptr;
    return ((void* (*)(void*, const void*))M_comp_tr.ptr)(comp, M_comp_tr.mi);
}
static Vec3 tr_pos(void* tr) {
    if (!tr || !M_tr_getpos.ptr) return {0,0,0};
    return ((Vec3 (*)(void*, const void*))M_tr_getpos.ptr)(tr, M_tr_getpos.mi);
}
static Vec3 obj_pos(void* comp) {
    return tr_pos(get_transform(comp));
}
static void obj_set_pos(void* comp, Vec3 p) {
    if (!comp) return;
    void* tr = get_transform(comp);
    if (tr && M_tr_setpos.ptr) ((void (*)(void*, Vec3, const void*))M_tr_setpos.ptr)(tr, p, M_tr_setpos.mi);
}
static std::string obj_go_name(void* comp) {
    if (!comp || !M_comp_go.ptr || !M_obj_name.ptr) return "";
    void* go = ((void* (*)(void*, const void*))M_comp_go.ptr)(comp, M_comp_go.mi);
    if (!go) return "";
    void* s = ((void* (*)(void*, const void*))M_obj_name.ptr)(go, M_obj_name.mi);
    return u16_to_utf8(s, 96);
}
static void* local_player() {
    if (!M_get_Local.ptr) return nullptr;
    void* p = ((void* (*)(const void*))M_get_Local.ptr)(M_get_Local.mi);
    return valid_obj(p) ? p : nullptr;
}
static void* local_cam() {
    void* me = local_player();
    void* cam = me ? rf<void*>(me, O_pc_lcam) : nullptr;
    if (valid_obj(cam)) return cam;
    if (M_cam_main.ptr) {
        void* c2 = ((void* (*)(const void*))M_cam_main.ptr)(M_cam_main.mi);
        if (valid_obj(c2)) return c2;
    }
    return nullptr;
}
static void rb_set_vel(void* rb, Vec3 v) {
    if (valid_obj(rb) && M_rb_setvel.ptr) ((void (*)(void*, Vec3, const void*))M_rb_setvel.ptr)(rb, v, M_rb_setvel.mi);
}
static Vec3 rb_get_vel(void* rb) {
    if (!valid_obj(rb) || !M_rb_getvel.ptr) return {0,0,0};
    return ((Vec3 (*)(void*, const void*))M_rb_getvel.ptr)(rb, M_rb_getvel.mi);
}
static void rb_set_grav(void* rb, bool on) {
    if (valid_obj(rb) && M_rb_setgrav.ptr) ((void (*)(void*, bool, const void*))M_rb_setgrav.ptr)(rb, on, M_rb_setgrav.mi);
}
// 按具体刚体指针跟踪“被我们关过 useGravity 的对象”，保证任何开关关闭/换实例/进载具后都精确恢复重力
static void* s_pc_grav_rb = nullptr;
static void* s_veh_grav_rb = nullptr;
static void restore_tracked_grav(void** slot) {
    void* rb = *slot;
    if (rb) {
        *slot = nullptr;
        if (valid_obj(rb)) rb_set_grav(rb, true);
    }
}
static void maintain_gravity_ownership() {
    bool pcNoGravMode = g_on[F_FLY].load() || g_on[F_WALLCLIP].load() || g_on[F_SINK].load() || g_on[F_LOWG].load();
    if (!pcNoGravMode) restore_tracked_grav(&s_pc_grav_rb);
    if (!g_on[F_VEHFLY].load()) restore_tracked_grav(&s_veh_grav_rb);
}
static uint32_t get_netid(void* nb) {
    if (!valid_obj(nb) || !M_nb_netid.ptr) return 0;
    return ((uint32_t (*)(void*, const void*))M_nb_netid.ptr)(nb, M_nb_netid.mi);
}
static bool same_team(void* a, void* b) {
    if (!a || !b) return false;
    void* s1 = rf<void*>(a, O_pc_team);
    void* s2 = rf<void*>(b, O_pc_team);
    if (!s1 || !s2) return false;
    if (s1 == s2) return true;
    std::string t1 = u16_to_utf8(s1, 32), t2 = u16_to_utf8(s2, 32);
    return !t1.empty() && t1 == t2;
}

static void* dict_players() { return static_obj(c_pm, "players"); }
static void* dict_npcs() { return static_obj(c_nm, "npcs"); }
static void* dict_vehicles() { return static_obj(c_vm, "vehicles"); }

// ---------------- 骨骼辅助 ----------------
static void* bone_tr(void* anim, int humanBone) {
    if (!valid_obj(anim) || !M_anim_bone.ptr) return nullptr;
    void* tr = ((void* (*)(void*, int, const void*))M_anim_bone.ptr)(anim, humanBone, M_anim_bone.mi);
    return valid_obj(tr) ? tr : nullptr;
}

// ---------------- 伤害发送：利用 dmgType=5 无攻击者直接扣血分支 ----------------
// 格式: "<pos.x, pos.y, pos.z>\n<GameObject名>:<伤害>\n..." （一行多条经换行分隔，前面已按字节核对）
static void call_CmdDamage(void* me, uint8_t dmgType, uint8_t wid, uint8_t dmg, uint32_t target, uint8_t isNpc, void* dataStr) {
    if (o_CmdDamage) {
        o_CmdDamage(me, dmgType, wid, dmg, target, isNpc, dataStr, M_pc_CmdDmg.mi);
    } else if (M_pc_CmdDmg.ptr) {
        // 未 hook CmdDamageEntities 时（纯清道夫模式），直接按 methodPointer ABI 调用
        ((void (*)(void*, uint8_t, uint8_t, uint8_t, uint32_t, uint8_t, void*, const void*))M_pc_CmdDmg.ptr)(
            me, dmgType, wid, dmg, target, isNpc, dataStr, M_pc_CmdDmg.mi);
    }
}

// 纯伤害包（绝不进入 2..5 爆炸分支）：dmgType=0 (DamageType.accident)。
// HandleDamageRPC 在 dmgType=0 分支内按 _target（数字 netId）调 GetPlayerById/GetNpcById 精确找人，
// 给 ClientKillLogics 传 issuedPlayer=null 直接 health -= dmg*DAMAGE_FACTOR（无友伤检查、不触发 GotHitFrom 位移）；
// _data 传“非 null 的空字符串”使其 length<1 直接干净 ret，不触发击杀播报聊天、不调用 CreateExplosion、不调用 DeformTerrain。
static bool send_pure_damage_to(uint32_t targetNetId, uint8_t weaponId = 0, uint8_t dmg = 255, uint8_t isNpcFlag = 0) {
    if (!targetNetId) return false;
    void* me = local_player();
    if (!me || (!o_CmdDamage && !M_pc_CmdDmg.ptr) || !p_str_new) return false;
    void* emptyStr = p_str_new("");
    if (!emptyStr) return false;
    call_CmdDamage(me, 0, weaponId, dmg, targetNetId, isNpcFlag, emptyStr);
    return true;
}

// 老方法“推加炸”包（dmgType=5 无攻击者高额点名伤害 + 独立爆炸物理冲击波）：
// _data 格式: "<pos.x, pos.y, pos.z>\nPlayer<netId>:99999\n"
// - PlayersManager 底层字典 key 即 "Player"+netId（GetPlayerById 同规则，RegisterPlayer 同时设为 GameObject.name），全局唯一不重名；
// - HandleDamageRPC 行内按 Split(':')[0] 查 PlayersManager.GetPlayer 精准点人，伤害 int=99999 不受 byte 255 上限；
// - 客户端参数 _target 传 0 -> HandleDamageRPC 里 issuedPlayer=GetPlayerById(0)=null，走无攻击者分支跳过友伤判断；
// - 关键：该分支循环后独立调用 GameUtility.CreateExplosion 产生爆炸冲击波物理推力，不经过 ClientKillLogics，
//   即便对方“无敌”把扣血函数全拦，爆炸推力照样在目标客户端把锁血者炸飞、炸停、打断飞行/炸图（这是老方法能治锁血的底牌）。
// 代价（原生分支绑死，已在 UI/说明中如实告知）：每个客户端本地会在该坐标产生地形坑（DeformTerrain）。
static bool send_scav_boom_packet(uint32_t targetNetId, Vec3 pos) {
    if (!targetNetId) return false;
    void* me = local_player();
    if (!me || (!o_CmdDamage && !M_pc_CmdDmg.ptr) || !p_str_new) return false;
    char head[96];
    snprintf(head, sizeof(head), "%.2f, %.2f, %.2f\n", pos.x, pos.y, pos.z);
    std::string data = std::string(head) + "Player" + std::to_string(targetNetId) + ":99999\n";
    void* s = p_str_new(data.c_str());
    if (!s) return false;
    call_CmdDamage(me, 5, 0, 0, 0, 0, s);
    return true;
}

// 爆炸刷屏（纯视觉与物理爆炸，不带伤害行 -> 不杀人只炸地形和特效）
static void send_visual_explosions(int count, float spreadRadius) {
    void* me = local_player();
    if (!me || (!o_CmdDamage && !M_pc_CmdDmg.ptr)) return;
    Vec3 base = obj_pos(me);
    for (int i = 0; i < count; i++) {
        float ang = (float)(rand() % 628) / 100.0f;
        float r = ((rand() % 100) / 100.0f) * spreadRadius + 3.0f;
        Vec3 p = { base.x + cosf(ang) * r, base.y + 0.5f, base.z + sinf(ang) * r };
        char buf[128];
        snprintf(buf, sizeof(buf), "%.2f, %.2f, %.2f", p.x, p.y, p.z);
        void* s = p_str_new ? p_str_new(buf) : nullptr;
        if (s) call_CmdDamage(me, 3, 0, 0, get_netid(me), 0, s);
    }
}

// ---------------- 目标查找（自瞄 / 炮塔 / 清道夫共用） ----------------
static std::atomic<int> g_scr_w{1080}, g_scr_h{2340};

struct TargetCand {
    void* obj = nullptr;     // PlayerControl 或 NpcControl 或 VehicleControl
    int kind = 0;            // 1 玩家 2 NPC 3 载具
    Vec3 pos = {0,0,0};      // 世界坐标瞄准点
    float score = 1e30f;     // 距离准星屏幕距离（越小越优先）或距离
    float dist = 0;
    std::string label;
    std::string goName;
    uint32_t netId = 0;
};

static void* get_head_pos_obj(void* entity, bool isNpc, Vec3& outPos) {
    void* cg = isNpc ? rf<void*>(entity, O_npc_cg) : rf<void*>(entity, O_pc_cg);
    if (valid_obj(cg)) {
        void* hb = rf<void*>(cg, O_cg_head);
        if (valid_obj(hb)) { outPos = tr_pos(hb); return hb; }
        void* cb = rf<void*>(cg, O_cg_chest);
        if (valid_obj(cb)) { outPos = tr_pos(cb); return cb; }
    }
    outPos = obj_pos(entity);
    outPos.y += isNpc ? 1.45f : 1.5f;
    return entity;
}

// 收集目标候选（主线程调用）
static void collect_candidates(std::vector<TargetCand>& out, bool includeNpc, bool includeVeh, bool skipAllies, bool onlyAlive) {
    void* me = local_player();
    Vec3 myPos = me ? obj_pos(me) : Vec3{0,0,0};
    void* d = dict_players();
    each_dict(d, [&](void* k, void* v) -> bool {
        if (v == me) return true;
        if (!valid_obj(v)) return true;
        bool ally = me && same_team(me, v);
        if (skipAllies && ally) return true;
        int hp = rf<int>(v, O_pc_health);
        if (onlyAlive && (hp <= 0 || rf<uint8_t>(v, O_pc_dead) != 0)) return true;
        TargetCand t;
        t.obj = v; t.kind = 1; t.pos = obj_pos(v);
        t.netId = get_netid(v);
        t.dist = vlen(t.pos - myPos);
        std::string pid = u16_to_utf8(rf<void*>(v, O_pc_pid), 64);
        t.goName = obj_go_name(v);
        t.label = pid.empty() ? t.goName : pid;
        out.push_back(t);
        return true;
    });
    if (includeNpc) {
        void* dn = dict_npcs();
        each_dict(dn, [&](void* k, void* v) -> bool {
            if (!valid_obj(v)) return true;
            int hp = rf<int>(v, O_npc_hp);
            if (onlyAlive && (hp <= 0 || rf<uint8_t>(v, O_npc_dead) != 0)) return true;
            TargetCand t;
            t.obj = v; t.kind = 2; t.pos = obj_pos(v); t.netId = get_netid(v);
            t.dist = vlen(t.pos - myPos);
            t.goName = obj_go_name(v);
            t.label = t.goName.empty() ? "BOT" : t.goName;
            out.push_back(t);
            return true;
        });
    }
    if (includeVeh) {
        void* dv = dict_vehicles();
        each_dict(dv, [&](void* k, void* v) -> bool {
            if (!valid_obj(v)) return true;
            TargetCand t;
            t.obj = v; t.kind = 3; t.pos = obj_pos(v); t.netId = get_netid(v);
            t.dist = vlen(t.pos - myPos);
            t.goName = obj_go_name(v);
            t.label = t.goName.empty() ? "Vehicle" : t.goName;
            out.push_back(t);
            return true;
        });
    }
}

// 寻找准星附近最佳目标（用于静默自瞄与炮塔自瞄）
static bool find_aim_target(Vec3& outWorldPos, Vec3& outDirFromCam, void* shootOriginObj, Vec3* outShootDir) {
    void* cam = local_cam();
    if (!cam || !M_cam_w2s.ptr) return false;
    float sw = (float)g_scr_w.load(), sh = (float)g_scr_h.load();
    if (sw < 10 || sh < 10) return false;
    float cx = sw * 0.5f, cy = sh * 0.5f;
    float maxR = (float)g_int[S_AIMFOV].load();
    if (maxR < 20) maxR = 150.0f;

    std::vector<TargetCand> cands;
    collect_candidates(cands, g_on[F_AIMNPC].load(), false, true, true);

    Vec3 camPos = obj_pos(cam);
    float bestScore = maxR;
    bool found = false;
    for (auto& c : cands) {
        Vec3 aimP = c.pos + Vec3{0, 1.5f, 0};
        if (c.kind == 1 || c.kind == 2) {
            void* hbObj = get_head_pos_obj(c.obj, c.kind == 2, aimP);
            if (!g_on[F_AIMHEAD].load()) {
                void* cg = c.kind == 2 ? rf<void*>(c.obj, O_npc_cg) : rf<void*>(c.obj, O_pc_cg);
                if (valid_obj(cg)) {
                    void* cb = rf<void*>(cg, O_cg_chest);
                    if (valid_obj(cb)) aimP = tr_pos(cb);
                }
            }
            (void)hbObj;
        } else {
            aimP.y += 1.6f;
        }
        Vec3 sp = ((Vec3 (*)(void*, Vec3, const void*))M_cam_w2s.ptr)(cam, aimP, M_cam_w2s.mi);
        if (sp.z <= 0.5f) continue; // 不在相机前方
        float sx = sp.x, sy = sh - sp.y; // Unity y 向上 -> 屏幕向下
        float dx = sx - cx, dy = sy - cy;
        float r = sqrtf(dx*dx + dy*dy);
        if (r < bestScore) {
            bestScore = r;
            outWorldPos = aimP;
            outDirFromCam = vnorm(aimP - camPos);
            found = true;
        }
    }
    if (found && outShootDir) {
        Vec3 origin = camPos;
        if (shootOriginObj) {
            void* fp = rf<void*>(shootOriginObj, O_w_fp);
            if (valid_obj(fp)) origin = tr_pos(fp);
            else {
                void* g = get_transform(shootOriginObj);
                if (g) origin = tr_pos(g);
            }
        }
        *outShootDir = vnorm(outWorldPos - origin);
    }
    return found;
}

// ---------------- 清道夫技能状态 ----------------
static std::atomic<int> g_scav_target_idx{0};      // 当前选中的候选索引（对 targets 列表）
static std::atomic<uint32_t> g_scav_sel_netid{0}; // HP/ID 表中勾选的指定玩家 netId（0=未指定；单体模式下严格锁定此人）
static std::atomic<int> g_scav_scope{0};           // 0=单体目标, 1=全体敌人, 2=全体玩家
static std::atomic<bool> g_scav_auto{false};       // 自动连续打击（连击）
static std::atomic<int> g_scav_blast_mode{0};      // 双模式：0=纯伤害优先（平时纯伤害不挖坑，疑似锁血自动推加炸）；1=全程老方法爆破推加炸
static std::atomic<int> g_scav_manual_boom_cnt{0}; // 当前手动“推加炸”任务数（原子发布，供 UI 线程零锁读取按钮文案）
static std::atomic<int> g_scav_boom_active_cnt{0}; // 当前处于推加炸中的任务总数（主线程写、UI 线程读，禁止跨线程遍历 vector）
static std::vector<std::pair<std::string, float>> g_scav_target_names; // <labelWithDist, dist> 按距离升序
static long long g_last_scav_fire = 0;

// 抹杀任务（只在 Unity 主线程访问；UI 只读原子计数或加锁快照）
struct ScavJob {
    uint32_t netId = 0;
    void* obj = nullptr;
    long long startMs = 0, nextFireMs = 0, untilMs = 0, boomUntilMs = 0, forceStopMs = 0;
    long long lastSampleMs = 0;
    int shotsSent = 0, prevHp = -1, hpRebounds = 0;
    int samplesTotal = 0, samplesHighHp = 0;
    // 真死 / 假死跟踪（依据 0.7.6 反汇编：远端玩家 respawnTimer 仅在 isLocalPlayer 分支递减，dead(+0x88) 仅服务器 RpcRespawn 清 0）：
    bool wasDead = false;            // 当前是否观察到本地 dead==1
    bool everDead = false;           // 本任务窗口内是否曾进入 dead==1
    long long firstDeadMs = 0;       // 本轮 dead==1 首次出现时间
    float deadMoveDist = 0;          // 本轮 dead==1 持续 0.3s 后的累计水平位移（纯伤害无推力，真尸体绝不动）
    float lastX = 0, lastZ = 0;
    long long lastZeroMs = 0;        // 最近一次观察到 hp<=0 的时间（用于无 dead 延迟直接回血回弹判据）
    bool sawFakeDeath = false;       // 已抓到疑似锁血铁证（假死移动/超速回血/久不重生/高伤满血）
    bool manualBoom = false;         // 手动“推加炸”按钮触发的任务（固定窗口，再点按钮可手动取消）
    bool inBoom = false;             // 当前正处于推加炸模式
};
static std::vector<ScavJob> g_scav_jobs;

// 统计当前手动推炸任务数并发布给 UI 原子变量（主线程调用）
static void sync_scav_manual_boom_count_main() {
    int n = 0;
    for (auto& j : g_scav_jobs) if (j.manualBoom) n++;
    g_scav_manual_boom_cnt.store(n, std::memory_order_relaxed);
}

static ScavJob* scav_find_job(uint32_t netId) {
    for (auto& j : g_scav_jobs) if (j.netId == netId) return &j;
    return nullptr;
}

static void scav_init_job_fields(ScavJob& j, void* targetObj, uint32_t netId, long long now) {
    j.netId = netId; j.obj = targetObj;
    j.startMs = now; j.untilMs = now + 1300; j.nextFireMs = now + 130; j.boomUntilMs = 0; j.forceStopMs = 0;
    j.lastSampleMs = now; j.prevHp = (O_pc_health >= 0) ? rf<int>(targetObj, O_pc_health) : -1;
    j.shotsSent = 0; j.hpRebounds = 0; j.samplesTotal = 0; j.samplesHighHp = 0;
    j.wasDead = false; j.everDead = false; j.firstDeadMs = 0; j.deadMoveDist = 0;
    j.lastX = obj_pos(targetObj).x; j.lastZ = obj_pos(targetObj).z; j.lastZeroMs = 0;
    j.sawFakeDeath = false; j.manualBoom = false; j.inBoom = false;
}

// 进入推加炸状态并立刻在目标当前坐标打第一发（纯伤害优先模式下被自动调用，或双模式=全程爆破/手动推加炸时调用）
static void scav_enter_boom_now(ScavJob& j, long long now, long long windowMs, bool manual) {
    j.inBoom = true;
    if (manual) { j.manualBoom = true; j.boomUntilMs = now + windowMs; }
    else if (j.boomUntilMs < now + windowMs) j.boomUntilMs = now + windowMs;
    if (j.untilMs < j.boomUntilMs) j.untilMs = j.boomUntilMs;
    if (j.obj && valid_obj(j.obj) && now >= j.nextFireMs - 60) {
        if (send_scav_boom_packet(j.netId, obj_pos(j.obj))) {
            j.shotsSent++;
            j.nextFireMs = now + 420; // 420ms 一发连续推加炸：冲击波连绵不断压住目标，又不过度轰炸
        }
    }
}

// 在候选列表中按 netId 精确找人（只认 netId 与对象有效性；绝不因本地 hp<=0/dead=1 拒绝——本地假死正是锁血特征！）
static void* find_player_by_netid_main(uint32_t netId) {
    if (!netId) return nullptr;
    void* me = local_player();
    void* found = nullptr;
    each_dict(dict_players(), [&](void* k, void* v) -> bool {
        if (!valid_obj(v) || v == me) return true;
        if (get_netid(v) == netId) { found = v; return false; }
        return true;
    });
    return found;
}

// 纯伤害优先模式下的单次抹杀：对指定 targetObj 建立/续期任务并按需立即补一发纯伤害
static void scav_upsert_pure_once(void* targetObj, uint32_t netId, bool fromAutoLoop = false) {
    if (!targetObj || !netId || !valid_obj(targetObj)) return;
    long long now = now_ms();
    bool blastAll = (g_scav_blast_mode.load() == 1);
    ScavJob* j = scav_find_job(netId);
    bool created = (j == nullptr);
    if (!j) {
        ScavJob nj;
        scav_init_job_fields(nj, targetObj, netId, now);
        nj.nextFireMs = now; // 新建任务允许立即发第一发
        g_scav_jobs.push_back(nj);
        j = &g_scav_jobs.back();
    } else {
        if (j->untilMs < now + 1300) j->untilMs = now + 1300;
    }
    if (blastAll) {
        // 全程老方法爆破模式：进入/保持推加炸（节奏由 nextFireMs 统一控制，避免连击与 tick 重复叠加）
        j->inBoom = true;
        if (j->boomUntilMs < now + 6000) j->boomUntilMs = now + 6000;
        if (j->untilMs < j->boomUntilMs) j->untilMs = j->boomUntilMs;
        if ((created || !fromAutoLoop || now >= j->nextFireMs) && send_scav_boom_packet(netId, obj_pos(targetObj))) {
            j->shotsSent++; j->nextFireMs = now + 420;
        }
        sync_scav_manual_boom_count_main();
        return;
    }
    // 若已在自动推炸中：再点抹杀 = 推加炸续期并立即补一发
    if (j->inBoom) {
        if (j->boomUntilMs < now + 6000) j->boomUntilMs = now + 6000;
        if (j->untilMs < j->boomUntilMs) j->untilMs = j->boomUntilMs;
        if ((!fromAutoLoop || now >= j->nextFireMs - 60) && send_scav_boom_packet(netId, obj_pos(targetObj))) {
            j->shotsSent++; j->nextFireMs = now + 420;
        }
        return;
    }
    // 纯伤害模式：目标若正处于本地 dead=1 观察期（可能真死躺尸也可能假死），不盲目补刀，交给 scav_tick 判定；否则立即发一发纯伤害
    bool isDeadNow = (O_pc_dead >= 0) ? (rf<uint8_t>(targetObj, O_pc_dead) != 0) : false;
    if (!isDeadNow && (created || !fromAutoLoop || now >= j->nextFireMs - 60)) {
        if (send_pure_damage_to(netId, 0, 255, 0)) { j->shotsSent++; j->nextFireMs = now + 130; }
    }
}

static void scav_fire_once(bool fromAutoLoop = false) {
    void* me = local_player();
    if (!me) return;
    int scope = g_scav_scope.load();
    if (scope == 0) {
        uint32_t selNid = g_scav_sel_netid.load();
        if (selNid != 0) {
            // 用户明确勾选了谁：严格只针对该 netId（含其本地假死状态）；目标离场找不到则宁停火也绝不回退打别人
            void* target = find_player_by_netid_main(selNid);
            if (!target) {
                static long long s_lastSelMissLog = 0;
                long long tn = now_ms();
                if (tn - s_lastSelMissLog > 2000) { s_lastSelMissLog = tn; logf("Scav selected netId=%u not in players dict; hold fire (never hit others)", selNid); }
                return;
            }
            scav_upsert_pure_once(target, selNid, fromAutoLoop);
            return;
        }
        // 未勾选具体人：与原生最近/索引候选一致（onlyAlive=false，不因本地假死把锁血者从候选里踢掉）
        std::vector<TargetCand> players;
        collect_candidates(players, false, false, false, false);
        if (players.empty()) return;
        std::sort(players.begin(), players.end(), [](const TargetCand& a, const TargetCand& b) { return a.dist < b.dist; });
        int want = g_scav_target_idx.load();
        want = ((want % (int)players.size()) + (int)players.size()) % (int)players.size();
        scav_upsert_pure_once(players[want].obj, get_netid(players[want].obj), fromAutoLoop);
    } else {
        // scope 1 全体敌人（跳过队友）/ scope 2 全体玩家；each job 独立成包，各打各的位置、各行只写各自己的 Player<netId>
        std::vector<TargetCand> players;
        collect_candidates(players, false, false, scope == 1, false);
        for (auto& t : players) scav_upsert_pure_once(t.obj, t.netId, fromAutoLoop);
    }
}

// 手动“推加炸”按钮（Unity 主线程执行）：立即对当前锁定目标开启 8 秒推加炸；若已有手动推炸任务再点一次则停止全部手动推炸
static void manual_scav_boom_main() {
    long long now = now_ms();
    bool anyManual = false;
    for (auto& j : g_scav_jobs) if (j.manualBoom) { anyManual = true; break; }
    if (anyManual) {
        for (auto it = g_scav_jobs.begin(); it != g_scav_jobs.end();) {
            if (it->manualBoom) it = g_scav_jobs.erase(it); else ++it;
        }
        sync_scav_manual_boom_count_main();
        logf("Manual Scav push+boom toggled OFF (all manual boom jobs cleared)");
        return;
    }
    int scope = g_scav_scope.load();
    std::vector<std::pair<void*, uint32_t>> targets;
    if (scope == 0) {
        uint32_t selNid = g_scav_sel_netid.load();
        if (selNid != 0) {
            void* t = find_player_by_netid_main(selNid);
            if (!t) { logf("Manual Scav boom: selected netId=%u not found, hold fire", selNid); return; }
            targets.push_back({t, selNid});
        } else {
            std::vector<TargetCand> players;
            collect_candidates(players, false, false, false, false);
            if (players.empty()) return;
            std::sort(players.begin(), players.end(), [](const TargetCand& a, const TargetCand& b) { return a.dist < b.dist; });
            int want = ((g_scav_target_idx.load() % (int)players.size()) + (int)players.size()) % (int)players.size();
            targets.push_back({players[want].obj, get_netid(players[want].obj)});
        }
    } else {
        std::vector<TargetCand> players;
        collect_candidates(players, false, false, scope == 1, false);
        for (auto& t : players) targets.push_back({t.obj, t.netId});
    }
    for (auto& pr : targets) {
        if (!pr.first || !pr.second || !valid_obj(pr.first)) continue;
        ScavJob* j = scav_find_job(pr.second);
        if (!j) {
            ScavJob nj; scav_init_job_fields(nj, pr.first, pr.second, now);
            g_scav_jobs.push_back(nj);
            j = &g_scav_jobs.back();
        }
        j->nextFireMs = now; // 允许立即打第一发
        scav_enter_boom_now(*j, now, 8000, true);
    }
    sync_scav_manual_boom_count_main();
    logf("Manual Scav push+boom started for %zu target(s), 8s window", targets.size());
}

// 主线程周期推进：纯伤害打死；疑似锁血（本地假死却移动/超速回血/久不重生/持续满血）自动推加炸
static void scav_tick() {
    long long now = now_ms();

    for (size_t i = 0; i < g_scav_jobs.size();) {
        ScavJob& j = g_scav_jobs[i];
        if (j.forceStopMs && now >= j.forceStopMs) {
            g_scav_jobs.erase(g_scav_jobs.begin() + i);
            continue;
        }
        if (!valid_obj(j.obj) || get_netid(j.obj) != j.netId) {
            g_scav_jobs.erase(g_scav_jobs.begin() + i);
            continue;
        }

        bool finishedNormalRespawn = false;
        if (now - j.lastSampleMs >= 100) {
            Vec3 pos = obj_pos(j.obj);
            float dx = pos.x - j.lastX, dz = pos.z - j.lastZ;
            float stepDist = sqrtf(dx*dx + dz*dz);
            j.lastX = pos.x; j.lastZ = pos.z;

            int hp = (O_pc_health >= 0) ? rf<int>(j.obj, O_pc_health) : -1;
            float respT = (O_pc_respT >= 0) ? rf<float>(j.obj, O_pc_respT) : 0.0f;
            uint8_t deadB = (O_pc_dead >= 0) ? rf<uint8_t>(j.obj, O_pc_dead) : 0;
            (void)respT; // 远端玩家 respawnTimer 在本地不倒数（仅 isLocalPlayer 分支递减），不参与判据

            j.samplesTotal++;
            if (hp >= 85) j.samplesHighHp++;

            if (deadB != 0) {
                if (!j.wasDead) {
                    j.wasDead = true; j.everDead = true;
                    j.firstDeadMs = now; j.deadMoveDist = 0;
                } else {
                    // 跳过刚死亡 0.3s 内的物理余量/插值过渡，之后累计水平位移
                    if (now - j.firstDeadMs >= 300) j.deadMoveDist += stepDist;
                    // 铁证 1：本地已标 dead=1（假死），人却还在持续移动/飞行（纯伤害无爆炸推力，真尸体绝不会自己走 1m）
                    if (j.deadMoveDist > 1.0f) j.sawFakeDeath = true;
                    // 铁证 2：本地 dead=1 超过 11.5 秒仍不消失（正常重生约 8s + 3.5s 网络延迟余量）-> 卡死不重生型锁血
                    if (now - j.firstDeadMs > 11500) j.sawFakeDeath = true;
                }
            } else {
                if (j.wasDead) {
                    long long deadDur = now - j.firstDeadMs;
                    j.wasDead = false; j.firstDeadMs = 0; j.deadMoveDist = 0;
                    if (deadDur < 4500 && hp > 20) {
                        // 铁证 3：标死后不到 4.5s（正常躺满约 8s）就满血复活且没走正常重生周期 -> 锁血回血
                        j.hpRebounds++; j.sawFakeDeath = true;
                    } else {
                        // 真正走完死亡重生流程：目标确实被打死过一次并已正常重生！本轮单体抹杀完成，立刻停火清任务
                        finishedNormalRespawn = true;
                    }
                }
                // 铁证 4：没置 dead 而直接血量从 <=0 弹回正血（高频锁血回写），短时间内反复发生 >=2 次
                if (j.prevHp <= 0 && hp > 0) {
                    long long dtZero = (j.lastZeroMs > 0) ? (now - j.lastZeroMs) : 999999;
                    if (dtZero < 1500) j.hpRebounds++;
                    j.lastZeroMs = now;
                    if (j.hpRebounds >= 2) j.sawFakeDeath = true;
                }
                if (hp <= 0) j.lastZeroMs = now;
            }
            j.prevHp = hp;
            j.lastSampleMs = now;

            // 铁证 5：纯伤害连发 >=14 发（每发 255 伤害）、持续 >=1.8s，目标从未进入 dead 且 90% 采样血量 >=85（满血不掉）
            if (!j.sawFakeDeath && !j.everDead && j.shotsSent >= 14 && now - j.startMs >= 1800 &&
                j.samplesTotal >= 12 && j.samplesHighHp * 10 >= j.samplesTotal * 9) {
                j.sawFakeDeath = true;
            }
        }

        if (finishedNormalRespawn) {
            // 目标确认走完正常死亡重生（真被打死并复活）：本轮任务圆满收工（若开着“连击”，外层连击循环会按需开启新一轮）
            g_scav_jobs.erase(g_scav_jobs.begin() + i);
            continue;
        }

        // 双模式 1（全程老方法爆破）：所有任务保持推加炸
        if (g_scav_blast_mode.load() == 1) {
            if (!j.inBoom) j.inBoom = true;
        }

        if (j.inBoom) {
            bool isManualWindow = j.manualBoom;
            if (now >= j.boomUntilMs) {
                if (g_scav_auto.load() && !isManualWindow) {
                    // 开着连击且自动推炸窗口到期：退回纯伤害重新探测（清除本轮嫌疑标记重新观察）
                    j.inBoom = false; j.sawFakeDeath = false; j.hpRebounds = 0;
                    j.shotsSent = 0; j.samplesTotal = 0; j.samplesHighHp = 0; j.everDead = false;
                    j.untilMs = now + 1300; j.nextFireMs = now + 130;
                } else {
                    // 单次任务窗口结束（或手动推炸 8s 到期）：干净收工清任务，绝不无限挂后台
                    g_scav_jobs.erase(g_scav_jobs.begin() + i);
                    continue;
                }
            } else {
                if (!j.forceStopMs && now >= j.nextFireMs) {
                    if (send_scav_boom_packet(j.netId, obj_pos(j.obj))) {
                        j.shotsSent++;
                        j.nextFireMs = now + 420;
                    } else {
                        j.nextFireMs = now + 200;
                    }
                }
                i++;
                continue;
            }
        }

        // 纯伤害模式分支：
        // 自动判锁血开启条件：双模式=纯伤害优先 且 抓到锁血铁证 -> 自动推加炸（用户核心需求：只要检测到对方疑似锁血就推加炸）
        if (g_scav_blast_mode.load() == 0 && j.sawFakeDeath) {
            j.nextFireMs = now; // 允许立刻进推炸
            logf("Scav target netId=%u confirmed suspected HP-lock/fake-death (fakeMove=%.2fm rebounds=%d samples=%d/%d); auto push+boom!",
                 j.netId, j.deadMoveDist, j.hpRebounds, j.samplesHighHp, j.samplesTotal);
            scav_enter_boom_now(j, now, 6000, false);
            i++;
            continue;
        }

        // 纯伤害发包：目标本地 dead=1 观察期（正常躺尸）暂停鞭尸观察；否则按 130ms 间隔发纯伤害
        if (!j.wasDead && (g_scav_auto.load() || now < j.untilMs) && now >= j.nextFireMs) {
            send_pure_damage_to(j.netId, 0, 255, 0);
            j.shotsSent++;
            j.nextFireMs = now + 130;
        }

        // 过期回收（连击关闭时）：非观察期且纯伤害窗口到期，或任务总寿命超过 14s 兜底（防无限残留）
        bool expired = !g_scav_auto.load() && ((!j.wasDead && now >= j.untilMs) || (now - j.startMs > 14000));
        if (expired) {
            g_scav_jobs.erase(g_scav_jobs.begin() + i);
            continue;
        }
        i++;
    }

    sync_scav_manual_boom_count_main();
    int bc = 0; for (auto& j : g_scav_jobs) if (j.inBoom) bc++;
    g_scav_boom_active_cnt.store(bc, std::memory_order_relaxed);
}

static void scav_stop_all_jobs_soon() {
    long long lim = now_ms() + 200;
    for (auto& j : g_scav_jobs) {
        j.forceStopMs = lim; // 硬停止时间：无论是否处于 wasDead 观察期，到点无条件清任务
        j.manualBoom = false;
        j.sawFakeDeath = false; // 防止收尾前再触发自动推炸
    }
    sync_scav_manual_boom_count_main();
}

// ---------------- 玩家 HP/ID 列表勾选（只在 Unity 主线程改 g_scav_jobs；UI 线程通过动作队列触发） ----------------
static void clear_scav_selection_main() {
    uint32_t old = g_scav_sel_netid.exchange(0);
    logf("Scav selection cleared (was netId=%u, back to nearest/index target)", old);
}

static void apply_scav_selection_main(uint32_t netId) {
    if (netId == 0) { clear_scav_selection_main(); return; }
    uint32_t cur = g_scav_sel_netid.load();
    if (cur == netId) {
        // 再次点击已勾选的那一行 = 取消勾选，并立刻停掉该人的残留打击任务
        g_scav_sel_netid.store(0);
        for (auto it = g_scav_jobs.begin(); it != g_scav_jobs.end();) {
            if (it->netId == netId) it = g_scav_jobs.erase(it); else ++it;
        }
        sync_scav_manual_boom_count_main();
        logf("Scav selection toggled OFF for netId=%u", netId);
        return;
    }
    g_scav_sel_netid.store(netId);
    g_scav_scope.store(0); // 勾选具体人时自动回到单体模式，避免误触群体抹杀
    g_scav_target_idx.store(0);
    // 清理其它人的旧打击/强压任务：即使“连击”开着，也立刻改成只打新勾选的人
    for (auto it = g_scav_jobs.begin(); it != g_scav_jobs.end();) {
        if (it->netId != netId) it = g_scav_jobs.erase(it); else ++it;
    }
    sync_scav_manual_boom_count_main();
    logf("Scav target selected in HP/ID table: netId=%u (strict single netId, old other jobs cleared)", netId);
}

// ---------------- ESP 快照 ----------------
struct EspEnt {
    float type = 1, hx = 0, hy = 0, fx = 0, fy = 0, hpR = 1, dist = 0;
    float dxx = 0, dxy = 0, cx = 0, cy = 0, segN = 0;
    float segs[64];
    char label[160];
};
struct EspSnap {
    int count = 0;
    int flags = 0;
    float aimFovPx = 150;
    EspEnt ents[80];
};
static EspSnap g_esp_snap;
static pthread_mutex_t g_esp_mtx = PTHREAD_MUTEX_INITIALIZER;

// 玩家 HP/ID 表快照（UI 列表用；绝不转成世界坐标方框/骨骼等透视绘制）
struct ScavRosterEnt {
    uint32_t netId = 0;
    int hp = 0;
    int dead = 0;
    float dist = 0;
    float bearDeg = 0; // 相对镜头水平朝向的偏角（-180..180，正数=在镜头右侧，负数=左侧；无镜头时为世界方位角）
    int teamRel = 0;   // 1=队友, 0=敌方/未知
    int selected = 0;
    int jobState = 0;  // bit0=有进行中的抹杀任务, bit1=推加炸中
    float dy = 0;      // 目标相对我的高度差（米，正值=在我上方，飞行高度一目了然）
    int suspectedLock = 0; // 1=当前疑似锁血/本地假死或正在被推加炸（UI 用来避免把假死误显示成“阵亡”）
    std::string name;  // 昵称 _playerID
};
static std::vector<ScavRosterEnt> g_scav_roster_snap; // 受 g_esp_mtx 保护
static std::atomic<int> g_scav_self_hp{-1};

static bool w2s(void* cam, Vec3 world, float& sx, float& sy, float sh) {
    if (!M_cam_w2s.ptr) return false;
    Vec3 sp = ((Vec3 (*)(void*, Vec3, const void*))M_cam_w2s.ptr)(cam, world, M_cam_w2s.mi);
    if (sp.z <= 0.3f) return false;
    sx = sp.x; sy = sh - sp.y;
    return true;
}

static void update_scav_target_names_locked() {
    // 与 scav_fire_once 排序规则一致：按距离升序的非本地玩家
    std::vector<TargetCand> tp;
    collect_candidates(tp, false, false, false, false);
    std::sort(tp.begin(), tp.end(), [](const TargetCand& a, const TargetCand& b) { return a.dist < b.dist; });
    std::vector<std::pair<std::string, float>> names;
    for (auto& c : tp) {
        char buf[160];
        snprintf(buf, sizeof(buf), "%s (%.0fm)", c.label.c_str(), c.dist);
        names.push_back({buf, c.dist});
    }
    pthread_mutex_lock(&g_esp_mtx);
    g_scav_target_names.swap(names);
    pthread_mutex_unlock(&g_esp_mtx);
}

static void update_scav_roster_snapshot() {
    std::vector<ScavRosterEnt> out;
    int selfHp = -1;
    void* me = local_player();
    Vec3 myPos = me ? obj_pos(me) : Vec3{0,0,0};
    if (me && O_pc_health >= 0) selfHp = rf<int>(me, O_pc_health);

    float camYaw = 0.0f; bool hasCamYaw = false;
    void* cam = local_cam();
    if (cam && M_tr_fwd.ptr) {
        void* tr = get_transform(cam);
        if (tr) {
            Vec3 f = ((Vec3 (*)(void*, const void*))M_tr_fwd.ptr)(tr, M_tr_fwd.mi);
            if (f.x*f.x + f.z*f.z > 1e-6f) { camYaw = atan2f(f.x, f.z) * (180.0f / 3.14159265f); hasCamYaw = true; }
        }
    }

    each_dict(dict_players(), [&](void* k, void* v) -> bool {
        if (!valid_obj(v) || v == me) return true;
        if (out.size() >= 64) return false;
        uint32_t nid = get_netid(v);
        if (!nid) return true;
        ScavRosterEnt e;
        e.netId = nid;
        e.hp = (O_pc_health >= 0) ? rf<int>(v, O_pc_health) : 0;
        uint8_t deadB = (O_pc_dead >= 0) ? rf<uint8_t>(v, O_pc_dead) : 0;
        float respT = (O_pc_respT >= 0) ? rf<float>(v, O_pc_respT) : 0.0f;
        e.dead = (deadB || e.hp <= 0 || respT > 0.05f) ? 1 : 0;
        // 注意：e.dead 先按本地字段记录，下面循环若抓到正在推炸/假死会置 e.suspectedLock，由 Java 综合判断是否显示“阵亡”
        Vec3 p = obj_pos(v);
        float dx = p.x - myPos.x, dz = p.z - myPos.z;
        e.dy = p.y - myPos.y;
        e.dist = sqrtf(dx*dx + dz*dz);
        if (e.dist > 1e-3f) {
            float targetYaw = atan2f(dx, dz) * (180.0f / 3.14159265f);
            float rel = hasCamYaw ? (targetYaw - camYaw) : targetYaw;
            while (rel > 180.0f) rel -= 360.0f;
            while (rel < -180.0f) rel += 360.0f;
            e.bearDeg = rel;
        }
        e.teamRel = (me && same_team(me, v)) ? 1 : 0;
        e.selected = (g_scav_sel_netid.load() == nid) ? 1 : 0;
        std::string pid = u16_to_utf8(rf<void*>(v, O_pc_pid), 64);
        std::string gn = obj_go_name(v);
        e.name = !pid.empty() ? pid : (!gn.empty() ? gn : ("Player" + std::to_string(nid)));
        for (auto& j : g_scav_jobs) {
            if (j.netId == nid) {
                e.jobState |= 1;
                if (j.inBoom) e.jobState |= 2;
                if (j.inBoom || j.sawFakeDeath || (j.wasDead && j.deadMoveDist > 0.5f)) e.suspectedLock = 1;
            }
        }
        out.push_back(e);
        return true;
    });
    // 按当局固定 netId 升序排列：飞得再快距离怎么变，行位置也不会乱跳导致误点别人
    std::sort(out.begin(), out.end(), [](const ScavRosterEnt& a, const ScavRosterEnt& b) { return a.netId < b.netId; });
    g_scav_self_hp.store(selfHp, std::memory_order_relaxed);
    pthread_mutex_lock(&g_esp_mtx);
    g_scav_roster_snap.swap(out);
    pthread_mutex_unlock(&g_esp_mtx);
}

static void build_esp_snapshot() {
    EspSnap tmp;
    memset(&tmp, 0, sizeof(tmp));
    update_scav_target_names_locked();
    if (g_mode == 2) update_scav_roster_snapshot();
    bool espOn = (g_mode == 2) ? false : g_on[F_ESP].load();
    bool wantEspInScav = false;
    if (!espOn && !wantEspInScav) {
        pthread_mutex_lock(&g_esp_mtx);
        tmp.count = 0;
        g_esp_snap = tmp;
        pthread_mutex_unlock(&g_esp_mtx);
        return;
    }
    tmp.aimFovPx = (float)g_int[S_AIMFOV].load();
    if (g_on[F_SILENTAIM].load() || g_on[F_TURRETAIM].load()) tmp.flags |= 16; // 自瞄范围圈

    void* cam = local_cam();
    void* me = local_player();
    if (!cam || !M_cam_w2s.ptr || !M_tr_getpos.ptr) {
        pthread_mutex_lock(&g_esp_mtx);
        g_esp_snap.count = 0;
        pthread_mutex_unlock(&g_esp_mtx);
        return;
    }
    float sh = (float)g_scr_h.load();
    Vec3 myPos = me ? obj_pos(me) : obj_pos(cam);

    if (espOn) {
        if (g_on[F_ESPLINE].load()) tmp.flags |= 1;
        if (g_on[F_ESPBONE].load()) tmp.flags |= 2;
        if (g_on[F_ESPHP].load()) tmp.flags |= 4;
        if (g_on[F_ESPDIR].load()) tmp.flags |= 8;
    }

    // 骨骼对定义 (HumanBodyBones)
    static const int bonePairs[][2] = {
        {10, 9}, {9, 8}, {8, 0}, // Head-Neck, Neck-Chest, Chest-Hips
        {8, 11}, {11, 13}, {13, 15}, // 左臂
        {8, 12}, {12, 14}, {14, 16}, // 右臂
        {0, 1}, {1, 3}, {3, 5}, // 左腿
        {0, 2}, {2, 4}, {4, 6}  // 右腿
    };
    static const int nBonePairs = sizeof(bonePairs) / sizeof(bonePairs[0]);

    auto addEntity = [&](void* ent, int kind, bool isAlly, int hp, int maxHp, void* cgObj) {
        if (tmp.count >= 80) return;
        Vec3 rootW = obj_pos(ent);
        Vec3 topW = rootW + Vec3{0, kind == 3 ? 3.2f : 1.78f, 0};
        void* headTr = nullptr;
        if (cgObj && kind != 3) {
            void* hb = rf<void*>(cgObj, O_cg_head);
            if (valid_obj(hb)) { headTr = hb; topW = tr_pos(hb); }
        }
        float hx, hy, fx, fy;
        if (!w2s(cam, topW, hx, hy, sh)) return;
        if (!w2s(cam, rootW, fx, fy, sh)) { fx = hx; fy = hy + 50.0f; }
        if (hy < -2000 || hy > sh + 2000 || hx < -2000 || hx > (float)g_scr_w.load() + 2000) return;

        EspEnt& e = tmp.ents[tmp.count++];
        e.type = (float)kind; // 1敌玩家 2友玩家 3NPC 4载具
        e.hx = hx; e.hy = hy; e.fx = fx; e.fy = fy;
        float ratio = maxHp > 0 ? (float)hp / (float)maxHp : 1.0f;
        if (ratio < 0) ratio = 0; if (ratio > 1) ratio = 1;
        e.hpR = ratio;
        e.dist = vlen(rootW - myPos);
        Vec3 cW = rootW + Vec3{0, kind == 3 ? 1.5f : 0.95f, 0};
        float ccx, ccy;
        if (w2s(cam, cW, ccx, ccy, sh)) { e.cx = ccx; e.cy = ccy; } else { e.cx = hx; e.cy = (hy + fy) * 0.5f; }

        // 朝向线终点：entity 前方 2.5 米的世界点投影
        void* tr = get_transform(ent);
        if (tr && M_tr_fwd.ptr && g_on[F_ESPDIR].load()) {
            Vec3 fwd = ((Vec3 (*)(void*, const void*))M_tr_fwd.ptr)(tr, M_tr_fwd.mi);
            Vec3 ahead = cW + fwd * 2.5f;
            float ax, ay;
            if (w2s(cam, ahead, ax, ay, sh)) { e.dxx = ax; e.dxy = ay; } else { e.dxx = e.cx; e.dxy = e.cy; }
        } else { e.dxx = e.cx; e.dxy = e.cy; }

        // 骨骼线段
        if (g_on[F_ESPBONE].load() && kind != 3 && valid_obj(cgObj) && M_anim_bone.ptr) {
            void* anim = rf<void*>(cgObj, O_cg_anim);
            if (valid_obj(anim)) {
                void* cacheB[64] = {nullptr};
                int bIdx[64] = {0, 9, 8, 10, 11, 12, 13, 14, 15, 16, 1, 3, 5, 2, 4, 6}; // 16 unique bones
                for (int b = 0; b < 16; b++) cacheB[b] = bone_tr(anim, bIdx[b]);
                // 映射 boneId -> cacheB 索引
                auto idxOf = [&](int boneId) -> int {
                    for (int b = 0; b < 16; b++) if (bIdx[b] == boneId) return b;
                    return -1;
                };
                float px[16], py[16]; bool ok[16];
                for (int b = 0; b < 16; b++) {
                    ok[b] = cacheB[b] && w2s(cam, tr_pos(cacheB[b]), px[b], py[b], sh);
                    if (!ok[b]) { px[b] = py[b] = 0; }
                }
                int sN = 0;
                for (int k = 0; k < nBonePairs && sN < 16; k++) {
                    int ia = idxOf(bonePairs[k][0]), ib = idxOf(bonePairs[k][1]);
                    if (ia >= 0 && ib >= 0 && ok[ia] && ok[ib]) {
                        e.segs[sN*4+0] = px[ia]; e.segs[sN*4+1] = py[ia];
                        e.segs[sN*4+2] = px[ib]; e.segs[sN*4+3] = py[ib];
                        sN++;
                    }
                }
                e.segN = (float)sN;
            }
        }
        // 标签
        std::string label;
        if (kind == 4) {
            label = std::string("载具");
        } else if (kind == 3) {
            label = "NPC";
        } else {
            label = u16_to_utf8(rf<void*>(ent, O_pc_pid), 48);
            if (label.empty()) label = obj_go_name(ent);
            if (isAlly && label.size() > 0) label = "[友] " + label;
        }
        if (label.size() > 60) label = label.substr(0, 60);
        if (g_on[F_ESPHP].load()) {
            char tail[48];
            snprintf(tail, sizeof(tail), kind == 4 ? " HP%d %.0fm" : " %dHP %.0fm", hp, e.dist);
            label += tail;
        }
        if ((int)label.size() > 140) label = label.substr(0, 140);
        strncpy(e.label, label.c_str(), sizeof(e.label) - 1);
        e.label[sizeof(e.label) - 1] = 0;
        (void)isAlly;
    };

    bool showAlly = g_on[F_ESPALLY].load();
    bool showNpc = g_on[F_ESPNPC].load();
    bool showVeh = g_on[F_ESPVEH].load();

    each_dict(dict_players(), [&](void* k, void* v) -> bool {
        if (!valid_obj(v) || v == me) return true;
        bool ally = me && same_team(me, v);
        if (ally && !showAlly) return true;
        int hp = rf<int>(v, O_pc_health);
        if (hp < 0) hp = 0;
        void* cg = rf<void*>(v, O_pc_cg);
        addEntity(v, ally ? 2 : 1, ally, hp, 100, cg);
        return true;
    });
    if (showNpc) {
        each_dict(dict_npcs(), [&](void* k, void* v) -> bool {
            if (!valid_obj(v)) return true;
            int hp = rf<int>(v, O_npc_hp);
            if (hp <= 0) return true;
            void* cg = rf<void*>(v, O_npc_cg);
            addEntity(v, 3, false, hp, 100, cg);
            return true;
        });
    }
    if (showVeh) {
        each_dict(dict_vehicles(), [&](void* k, void* v) -> bool {
            if (!valid_obj(v)) return true;
            addEntity(v, 4, false, rf<int>(v, O_veh_hp), 1000, nullptr);
            return true;
        });
    }

    pthread_mutex_lock(&g_esp_mtx);
    g_esp_snap = tmp;
    pthread_mutex_unlock(&g_esp_mtx);
}

// ---------------- 武器原值缓存（关闭开关时恢复） ----------------
struct WOrig {
    void* w; bool saved = false;
    int dmg, rng, aimfov, magsz, clipsz; float spread, magf;
    std::string cls;
};
static WOrig g_worig[64];
static WOrig& worig_for(void* w) {
    static int rr = 0;
    for (int i = 0; i < 64; i++) if (g_worig[i].w == w) return g_worig[i];
    WOrig& o = g_worig[rr]; rr = (rr + 1) % 64;
    o = WOrig{}; o.w = w;
    o.dmg = rf<int>(w, O_w_dmg); o.rng = rf<int>(w, O_w_rng);
    o.aimfov = rf<int>(w, O_w_aimfov); o.magsz = rf<int>(w, O_w_magsz); o.clipsz = rf<int>(w, O_w_clipsz);
    o.spread = rf<float>(w, O_w_spr); o.magf = rf<float>(w, O_w_mag);
    o.cls = u16_to_utf8(rf<void*>(w, O_w_cls), 64);
    o.saved = true;
    return o;
}

// ---------------- 功能逻辑 tick（Unity 主线程执行） ----------------
static bool g_prev_modelclip = false, g_prev_noclip = false, g_prev_vehfly = false;
static long long g_last_colliders_set = 0, g_last_modelclip = 0, g_last_masss = 0, g_last_exp = 0, g_last_gren = 0;
static long long g_last_tankfire = 0, g_last_autoaimfire = 0, g_last_repair = 0, g_last_exppulse = 0;
static int g_respawn_override_frames = 0;
static Vec3 g_respawn_override_pos = {0,0,0};
static bool g_has_saved_spawn = false;
static Vec3 g_saved_spawn_pos = {0,0,0};
static bool g_infinite_ammo_prev = false, g_crossclass_prev = false;

static void parse_xyz(const std::string& s, Vec3& out, bool& ok) {
    ok = false;
    float x, y, z;
    // 允许逗号/空格/分号分隔
    std::string t = s;
    for (auto& ch : t) if (ch == ';' || ch == '|') ch = ',';
    if (sscanf(t.c_str(), " %f , %f , %f", &x, &y, &z) == 3 ||
        sscanf(t.c_str(), " %f %f %f", &x, &y, &z) == 3) {
        if (isfinite(x) && isfinite(y) && isfinite(z) && fabsf(x) < 100000 && fabsf(y) < 100000 && fabsf(z) < 100000) {
            out = {x, y, z}; ok = true;
        }
    }
}

static void teleport_local(Vec3 p) {
    void* me = local_player();
    if (!me) return;
    obj_set_pos(me, p);
    void* rb = rf<void*>(me, O_pc_rigid);
    rb_set_vel(rb, {0, 0, 0});
    // 同步网络位移字段以减少拉回
    if (O_pc_netT >= 0) {
        void* nt = rf<void*>(me, O_pc_netT);
        // 更新 _recivedPos 没必要（仅插值缓存），移动组件下帧会同步 transform
        (void)nt;
    }
}

// 纯伤害群杀：只对每个目标 netId 发送 dmgType=0 纯伤害包（不挖地形、不在自己头顶爆炸、不炸飞任何人）
static void do_mass_kill(bool includeAllNonLocal) {
    void* me = local_player();
    if (!me) return;
    std::vector<std::pair<uint32_t, uint8_t>> victims; // <netId, isNpcFlag>
    each_dict(dict_players(), [&](void* k, void* v) -> bool {
        if (!valid_obj(v) || v == me) return true;
        if (!includeAllNonLocal && same_team(me, v)) return true;
        uint32_t nid = get_netid(v);
        if (nid) victims.push_back({nid, 0});
        return true;
    });
    if (g_on[F_AOE_NPC].load() || includeAllNonLocal) {
        each_dict(dict_npcs(), [&](void* k, void* v) -> bool {
            if (!valid_obj(v)) return true;
            if (rf<int>(v, O_npc_hp) <= 0) return true;
            uint32_t nid = get_netid(v);
            if (nid) victims.push_back({nid, 1});
            return true;
        });
    }
    int sent = 0;
    for (int round = 0; round < 2; round++) {
        for (auto& p : victims) {
            if (send_pure_damage_to(p.first, 0, 255, p.second)) sent++;
        }
    }
    logf("do_mass_kill(pure dmgType=0): victims=%zu packets=%d (no explosion, no terrain deform)", victims.size(), sent);
}

// 给本地玩家当前背包加入一把指定型号的武器
static void give_weapon_model(int modelIdx) {
    void* me = local_player();
    if (!me || !M_pcb_CreateW.ptr || modelIdx < 0 || modelIdx >= 19) return;
    void* pcb = rf<void*>(me, O_pc_pcb);
    if (!valid_obj(pcb)) return;
    if (O_pc_health >= 0) { /* ensure alive/initialized */ }
    void* item = ((void* (*)(void*, int, void*, const void*))M_pcb_CreateW.ptr)(pcb, modelIdx, nullptr, M_pcb_CreateW.mi);
    if (!valid_obj(item)) { logf("give_weapon_model: CreateWeaponItem returned null for %d", modelIdx); return; }
    void* list = rf<void*>(pcb, O_pcb_inv);
    if (!valid_obj(list) || !c_invlist) return;
    // 找 List<InventoryItem>.Add 方法
    MRef m_add = RM(c_invlist, "Add", 1);
    if (m_add.ptr) {
        ((void (*)(void*, void*, const void*))m_add.ptr)(list, item, m_add.mi);
        int newSize = *(int*)((char*)list + 24);
        if (m_add.ptr && newSize > 0 && M_pcb_SelInv.ptr) {
            // 先把新武器的 allowedClass 放开
            void* wp = rf<void*>(item, O_ii_w);
            if (valid_obj(wp) && O_w_cls >= 0 && p_str_new) {
                wf<void*>(wp, O_w_cls, p_str_new("assault,medic,support,scout,tanker"));
            }
            // 新加进背包的武器放一个独立位置（前 3 格可能是默认武器槽），尝试切换到它
            ((void (*)(void*, int, const void*))M_pcb_SelInv.ptr)(pcb, newSize - 1, M_pcb_SelInv.mi);
        }
    }
}

static void pick_nearest_weapon() {
    // 从 GameManager.Instance.droppedWeapons (List<Weapon>) 找最近掉落的武器拾取
    if (!M_gm_getinst.ptr || !M_pcb_PickUp.ptr) return;
    void* gm = ((void* (*)(const void*))M_gm_getinst.ptr)(M_gm_getinst.mi);
    void* me = local_player();
    if (!valid_obj(gm) || !valid_obj(me)) return;
    int offDropped = FO(c_gm, "droppedWeapons");
    void* list = rf<void*>(gm, offDropped);
    void* pcb = rf<void*>(me, O_pc_pcb);
    if (!valid_obj(list) || !valid_obj(pcb)) return;
    Vec3 myP = obj_pos(me);
    void* best = nullptr; float bestD = 100.0f;
    each_list(list, [&](void* el, int) {
        if (!valid_obj(el)) return;
        Vec3 p = obj_pos(el);
        float d = vlen(p - myP);
        if (d < bestD) { bestD = d; best = el; }
    });
    if (best) ((void (*)(void*, void*, const void*))M_pcb_PickUp.ptr)(pcb, best, M_pcb_PickUp.mi);
}

static void request_online_refresh_main();
static void exec_button(int id) {
    void* me = local_player();
    switch (id) {
        case B_ONLINE_REFRESH: request_online_refresh_main(); break;
        case B_TPXYZ: {
            Vec3 p; bool ok = false; parse_xyz(get_gstr(T_TPXYZ).empty() ? "0,30,0" : get_gstr(T_TPXYZ), p, ok);
            if (ok) teleport_local(p);
            break;
        }
        case B_TP_FWD: {
            if (!me) break;
            void* cam = local_cam();
            if (cam) {
                void* tr = get_transform(cam);
                Vec3 fwd = tr ? ((Vec3 (*)(void*, const void*))M_tr_fwd.ptr)(tr, M_tr_fwd.mi) : Vec3{0,0,1};
                teleport_local(obj_pos(me) + fwd * 30.0f + Vec3{0, 1.0f, 0});
            }
            break;
        }
        case B_SINKNOW: {
            if (me) { Vec3 p = obj_pos(me); p.y -= 8.0f; teleport_local(p); }
            break;
        }
        case B_SETRESPAWNHERE: {
            if (me) {
                g_saved_spawn_pos = obj_pos(me);
                g_has_saved_spawn = true;
                char b[64]; snprintf(b, sizeof(b), "%.1f,%.1f,%.1f", g_saved_spawn_pos.x, g_saved_spawn_pos.y, g_saved_spawn_pos.z);
                set_gstr(T_RESPAWNXYZ, b);
                g_on[F_CUSTRES].store(true);
                logf("Saved custom respawn point %.1f %.1f %.1f", g_saved_spawn_pos.x, g_saved_spawn_pos.y, g_saved_spawn_pos.z);
            }
            break;
        }
        case B_AOKNOW: do_mass_kill(false); break;
        case B_NUKEALL: do_mass_kill(true); break;
        case B_TEAMRED:
            if (me && M_pc_CmdTeam.ptr) ((void (*)(void*, void*, const void*))M_pc_CmdTeam.ptr)(me, p_str_new("Red"), M_pc_CmdTeam.mi);
            break;
        case B_TEAMBLUE:
            if (me && M_pc_CmdTeam.ptr) ((void (*)(void*, void*, const void*))M_pc_CmdTeam.ptr)(me, p_str_new("Blue"), M_pc_CmdTeam.mi);
            break;
        case B_APPLYCLASS:
            if (me && M_pc_CmdClass.ptr) {
                int cls = g_int[S_CLASSSEL].load();
                if (cls < 0 || cls > 4) cls = 0;
                ((void (*)(void*, int, const void*))M_pc_CmdClass.ptr)(me, cls, M_pc_CmdClass.mi);
            }
            break;
        case B_GIVEWEAPON: give_weapon_model(g_int[S_WEAPONSEL].load()); break;
        case B_PICKNEARWEAPON: pick_nearest_weapon(); break;
        case B_THROWGRENADE: {
            if (me) {
                void* pcb = rf<void*>(me, O_pc_pcb);
                if (valid_obj(pcb) && M_pcb_Grenade.ptr) ((void (*)(void*, const void*))M_pcb_Grenade.ptr)(pcb, M_pcb_Grenade.mi);
            }
            break;
        }
        case B_GRENADE10: {
            if (me) {
                void* pcb = rf<void*>(me, O_pc_pcb);
                if (valid_obj(pcb) && M_pcb_Grenade.ptr) {
                    for (int i = 0; i < 10; i++) ((void (*)(void*, const void*))M_pcb_Grenade.ptr)(pcb, M_pcb_Grenade.mi);
                }
            }
            break;
        }
        case B_EXPNOW: send_visual_explosions(12, 25.0f); break;
        case B_ENTERNEARVEH: {
            if (me) {
                void* pv = rf<void*>(me, O_pc_pv);
                if (valid_obj(pv)) {
                    void* best = nullptr; float bestD = 100000.0f;
                    Vec3 myP = obj_pos(me);
                    each_dict(dict_vehicles(), [&](void* k, void* v) -> bool {
                        if (!valid_obj(v)) return true;
                        float d = vlen(obj_pos(v) - myP);
                        if (d < bestD) { bestD = d; best = v; }
                        return true;
                    });
                    if (best) {
                        Vec3 vp = obj_pos(best);
                        teleport_local(vp + Vec3{0, 1.5f, 0}); // 挪到载具旁边，距离检查必过
                        // 座位宽限字段设置，优先驾驶员位
                        // seatGraceVehicleId 用 vehicle netId
                        uint32_t vnid = get_netid(best);
                        wf<uint32_t>(pv, O_pv_sgv, vnid);
                        wf<int>(pv, O_pv_sgs, 0);
                        wf<float>(pv, O_pv_sgt, 9999.0f);
                        wf<uint32_t>(pv, O_pv_cvid, vnid);
                        if (M_pv_GetInOut.ptr) ((void (*)(void*, const void*))M_pv_GetInOut.ptr)(pv, M_pv_GetInOut.mi);
                    }
                }
            }
            break;
        }
        case B_VEHTPXYZ:
        case B_VEHTPFWD: {
            if (me) {
                void* pv = rf<void*>(me, O_pc_pv);
                if (valid_obj(pv)) {
                    void* veh = rf<void*>(pv, O_pv_cv);
                    Vec3 targetP; bool ok = true;
                    if (id == B_VEHTPFWD) {
                        Vec3 base = veh ? obj_pos(veh) : obj_pos(me);
                        void* cam = local_cam();
                        Vec3 fwd = cam ? ((Vec3 (*)(void*, const void*))M_tr_fwd.ptr)(get_transform(cam), M_tr_fwd.mi) : Vec3{0,0,1};
                        fwd.y = 0; fwd = vnorm(fwd);
                        targetP = base + fwd * 30.0f + Vec3{0, 3.0f, 0};
                    } else {
                        ok = false; parse_xyz(get_gstr(T_TPXYZ), targetP, ok);
                        if (!ok) break;
                    }
                    if (veh) {
                        obj_set_pos(veh, targetP);
                        void* vrb = M_veh_GetRb.ptr ? ((void* (*)(void*, const void*))M_veh_GetRb.ptr)(veh, M_veh_GetRb.mi) : nullptr;
                        rb_set_vel(vrb, {0,0,0});
                        if (M_pv_CmdSyncTr.ptr) {
                            uint32_t cvid = rf<uint32_t>(pv, O_pv_cvid);
                            int seat = rf<int>(pv, O_pv_cvs);
                            (void)seat;
                            ((void (*)(void*, uint32_t, Vec3, Vec3, Vec3, float, float, const void*))M_pv_CmdSyncTr.ptr)(pv, cvid, targetP, Vec3{0,0,0}, Vec3{0,0,0}, 0.0f, 0.0f, M_pv_CmdSyncTr.mi);
                        }
                    } else {
                        obj_set_pos(me, targetP);
                    }
                }
            }
            break;
        }
        case B_INJECTMAP: {
            if (!M_mm_getinst.ptr) break;
            void* mm = ((void* (*)(const void*))M_mm_getinst.ptr)(M_mm_getinst.mi);
            std::string raw = get_gstr(T_MAPDATA);
            if (!valid_obj(mm) || raw.empty()) break;
            // 把分号换成分行，构造 C# string[]
            std::vector<std::string> rows;
            std::string cur;
            for (char ch : raw) {
                if (ch == ';' || ch == '\n') { if (!cur.empty()) { rows.push_back(cur); cur.clear(); } }
                else cur.push_back(ch);
            }
            if (!cur.empty()) rows.push_back(cur);
            if (rows.empty()) break;
            // 用 il2cpp_array_new 或 Array 创建? 使用 il2cpp_runtime_invoke 过 Array.CreateInstance 太繁琐；
            // 直接用 il2cpp 导出的 il2cpp_array_new(type, length)！
            // 在 init 时拿 string 类型的 Il2CppClass* 保存。
            if (g_str_class && p_array_new) {
                void* arr = p_array_new(g_str_class, (int)rows.size());
                for (size_t i = 0; i < rows.size(); i++) {
                    void* s = p_str_new(rows[i].c_str());
                    void** elems = (void**)((char*)arr + 0x20);
                    elems[i] = s;
                }
                MRef setMd = RM(c_mm, "set_CustomMapData", 1);
                if (setMd.ptr) ((void (*)(void*, void*, const void*))setMd.ptr)(mm, arr, setMd.mi);
                if (M_mm_LoadMap.ptr) {
                    void* coro = ((void* (*)(void*, const void*))M_mm_LoadMap.ptr)(mm, M_mm_LoadMap.mi);
                    // StartCoroutine(IEnumerator)
                    MRef m_sc = RM(c_comp, "StartCoroutine", 1);
                    if (coro && m_sc.ptr) ((void* (*)(void*, void*, const void*))m_sc.ptr)(mm, coro, m_sc.mi);
                }
                logf("Injected custom map rows=%zu", rows.size());
            }
            break;
        }
        case B_SPAWNOBJ: {
            if (!M_mm_getinst.ptr || !M_mm_SpawnObj.ptr) break;
            void* mm = ((void* (*)(const void*))M_mm_getinst.ptr)(M_mm_getinst.mi);
            if (!valid_obj(mm)) break;
            std::string s = get_gstr(T_SPAWNSTR);
            std::string name; Vec3 pos; bool hasPos = false;
            // 解析 "名称,x,y,z" 或纯名称
            size_t comma = s.find(',');
            if (comma != std::string::npos) {
                name = s.substr(0, comma);
                bool ok = false; parse_xyz(s.substr(comma + 1), pos, ok); hasPos = ok;
            } else name = s;
            while (!name.empty() && name.front() == ' ') name.erase(name.begin());
            while (!name.empty() && name.back() == ' ') name.pop_back();
            if (name.empty()) break;
            if (!hasPos) {
                void* cam = local_cam();
                Vec3 fwd = {0,0,1};
                if (cam) fwd = ((Vec3 (*)(void*, const void*))M_tr_fwd.ptr)(get_transform(cam), M_tr_fwd.mi);
                pos = obj_pos(me ? me : cam) + fwd * 20.0f;
            }
            ((void (*)(void*, void*, Vec3, Vec3, Vec3, void*, const void*))M_mm_SpawnObj.ptr)(
                mm, p_str_new(name.c_str()), pos, Vec3{0,0,0}, Vec3{1,1,1}, p_str_new(""), M_mm_SpawnObj.mi);
            logf("Spawned object %s at %.1f %.1f %.1f", name.c_str(), pos.x, pos.y, pos.z);
            break;
        }
        case B_COVERING: {
            if (!M_mm_getinst.ptr || !M_mm_SpawnObj.ptr || !me) break;
            void* mm = ((void* (*)(const void*))M_mm_getinst.ptr)(M_mm_getinst.mi);
            if (!valid_obj(mm)) break;
            // 从 MapManager.objectPrefabs 里取真实存在的 prefab 名字
            int oPrefabs = FO(c_mm, "objectPrefabs");
            void* list = rf<void*>(mm, oPrefabs);
            std::vector<std::string> names;
            each_list(list, [&](void* el, int) {
                if (valid_obj(el)) {
                    std::string n = obj_go_name(el);
                    if (!n.empty() && names.size() < 40) names.push_back(n);
                }
            });
            if (names.empty()) { logf("objectPrefabs empty for cover ring"); break; }
            Vec3 myP = obj_pos(me);
            for (int i = 0; i < 12; i++) {
                float ang = i * 6.2831853f / 12.0f;
                Vec3 p = { myP.x + cosf(ang) * 14.0f, myP.y, myP.z + sinf(ang) * 14.0f };
                std::string& nm = names[i % names.size()];
                ((void (*)(void*, void*, Vec3, Vec3, Vec3, void*, const void*))M_mm_SpawnObj.ptr)(
                    mm, p_str_new(nm.c_str()), p, Vec3{0, 0, 0}, Vec3{1,1,1}, p_str_new(""), M_mm_SpawnObj.mi);
            }
            logf("Spawned cover ring with %zu prefab names", names.size());
            break;
        }
        case B_DUMPPREFABS: {
            if (!M_mm_getinst.ptr) break;
            void* mm = ((void* (*)(const void*))M_mm_getinst.ptr)(M_mm_getinst.mi);
            if (!valid_obj(mm)) break;
            void* list = rf<void*>(mm, FO(c_mm, "objectPrefabs"));
            std::string all;
            int cnt = 0;
            each_list(list, [&](void* el, int) {
                if (valid_obj(el)) { all += obj_go_name(el); all += "\n"; cnt++; }
            });
            logf("=== MAP OBJECT PREFABS (%d) ===\n%s=== END PREFABS ===", cnt, all.c_str());
            break;
        }
        case B_SPAWNVEH: {
            if (!M_gm_getinst.ptr || !M_gm_SpawnVeh.ptr) break;
            void* gm = ((void* (*)(const void*))M_gm_getinst.ptr)(M_gm_getinst.mi);
            void* cam = local_cam();
            if (!valid_obj(gm)) break;
            Vec3 base = obj_pos(me ? me : cam);
            Vec3 fwd = {0,0,1};
            if (cam) fwd = ((Vec3 (*)(void*, const void*))M_tr_fwd.ptr)(get_transform(cam), M_tr_fwd.mi);
            fwd.y = 0; fwd = vnorm(fwd);
            Vec3 sp = base + fwd * 15.0f;
            // SpawnVehicle(VehicleModel _model, Vector3 _pos, Vector3 _rot, bool _markNpc) -> enum 作为 int 传递
            ((uint32_t (*)(void*, int, Vec3, Vec3, bool, const void*))M_gm_SpawnVeh.ptr)(gm, 1, sp, Vec3{0,0,0}, false, M_gm_SpawnVeh.mi);
            logf("SpawnVehicle shermanFirefly at %.1f %.1f %.1f", sp.x, sp.y, sp.z);
            break;
        }
    }
}



// ---------------- 设备 ID 上报伪装（菜单版与清道夫版共用；拦截 CmdSyncPlayersData 第 3 个参数） ----------------
static std::atomic<int> g_devid_mode{0}; // 0=关闭(真实ID) 1=每局随机假ID 2=自定义固定假ID（清道夫版直接使用；菜单版同步映射到菜单控件）
static std::string g_devid_custom;
static pthread_mutex_t g_devid_mtx = PTHREAD_MUTEX_INITIALIZER;
static void (*o_CmdSyncPlayersData)(void*, void*, int, void*, const void*) = nullptr;

static uint64_t g_rng_state = 0;
static uint64_t next_rand64() {
    if (!g_rng_state) {
        g_rng_state = (uint64_t)now_ms() ^ ((uint64_t)getpid() << 32) ^ 0x9E3779B97F4A7C15ULL;
    }
    uint64_t x = g_rng_state;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    g_rng_state = x;
    return x;
}
static std::string make_rand_hex32() {
    static const char* hx = "0123456789abcdef";
    std::string s; s.reserve(32);
    uint64_t a = next_rand64(), b = next_rand64();
    for (int i = 0; i < 16; i++) { s.push_back(hx[(a >> (i * 4)) & 0xF]); s.push_back(hx[(b >> (i * 4)) & 0xF]); }
    return s;
}
static std::string sanitize_devid(const std::string& in) {
    std::string out; out.reserve(in.size());
    for (char c : in) {
        if (c == '/' || c == '|' || c == '<' || c == '>' || c == '*') continue;
        if ((unsigned char)c < 0x20 || c == 0x7f) continue;
        out.push_back(c);
    }
    size_t a = out.find_first_not_of(" \t\r\n"), b = out.find_last_not_of(" \t\r\n");
    if (a == std::string::npos) return "";
    out = out.substr(a, b - a + 1);
    if (out.size() > 64) out = out.substr(0, 64);
    if (out == "n/a" || out == "null") return "";
    return out;
}

static std::string pad_custom_devid(const std::string& clean) {
    if (clean.empty()) return "";
    if (clean.size() > 64) return clean.substr(0, 64);
    if (clean.size() >= 24) return clean;
    // 确定性 FNV-1a + xorshift 后缀补齐到 32 字符：同一输入每次补全结果完全一致，且满足服务端 24..64 位有效 deviceID 要求
    uint64_t h = 1469598103934665603ULL;
    for (unsigned char c : clean) { h ^= c; h *= 1099511628211ULL; }
    std::string out = clean;
    static const char* hx = "0123456789abcdef";
    while (out.size() < 32) {
        h ^= h << 13; h ^= h >> 7; h ^= h << 17;
        out.push_back(hx[h & 0xF]);
    }
    return out;
}

static bool get_devid_config(bool& randomMode, std::string& customStr) {
#if MODE_SCAV
    pthread_mutex_lock(&g_devid_mtx);
    int m = g_devid_mode.load();
    customStr = g_devid_custom;
    pthread_mutex_unlock(&g_devid_mtx);
    randomMode = (m == 1);
    return m != 0;
#else
    randomMode = (g_int[S_DEVID_MODE].load() != 1);
    customStr = get_gstr(T_DEVID_STR);
    return g_on[F_DEVID_FAKE].load();
#endif
}

static void set_devid_config(int mode, const std::string& custom) {
    if (mode < 0 || mode > 2) mode = 0;
    pthread_mutex_lock(&g_devid_mtx);
    g_devid_mode.store(mode);
    g_devid_custom = custom;
    pthread_mutex_unlock(&g_devid_mtx);
#if !MODE_SCAV
    g_on[F_DEVID_FAKE].store(mode != 0);
    g_int[S_DEVID_MODE].store(mode == 2 ? 1 : 0);
    set_gstr(T_DEVID_STR, custom);
#endif
}

static void toggle_scav_random_devid() {
    pthread_mutex_lock(&g_devid_mtx);
    int cur = g_devid_mode.load();
    int nv = (cur == 1) ? 0 : 1;
    g_devid_mode.store(nv);
    pthread_mutex_unlock(&g_devid_mtx);
    logf("Scav random fake deviceID toggled -> %s (takes effect for new player object / next match)", nv == 1 ? "ON" : "OFF");
}

static std::string g_match_fake_id;
static void* g_match_fake_owner = nullptr;

static std::string g_shared_fake_id;
static int g_last_dev_mode = -1;

static std::string g_last_custom_input;
static std::string get_live_fake_devid() {
    bool randomMode = true; std::string customRaw;
    if (!get_devid_config(randomMode, customRaw)) { g_last_dev_mode = 0; g_last_custom_input.clear(); return ""; }
    int curMode = randomMode ? 1 : 2;
    if (curMode == 1) {
        if (g_last_dev_mode != 1 || g_shared_fake_id.size() != 32) {
            g_shared_fake_id = make_rand_hex32();
        }
        g_last_dev_mode = 1; g_last_custom_input.clear();
    } else {
        std::string clean = sanitize_devid(customRaw);
        std::string c2 = clean.empty() ? "" : pad_custom_devid(clean);
        // 自定义文本或模式一变化立即重算；若清洗后为空/非法则回退一个稳定随机 32 hex（输入不变时不重复生成）
        if (g_last_dev_mode != 2 || customRaw != g_last_custom_input || g_shared_fake_id.empty()) {
            g_shared_fake_id = c2.empty() ? make_rand_hex32() : c2;
            g_last_custom_input = customRaw;
        }
        g_last_dev_mode = 2;
    }
    return g_shared_fake_id;
}

static void refresh_shared_fake_id() {
    bool randomMode = true; std::string customRaw;
    if (!get_devid_config(randomMode, customRaw)) { g_shared_fake_id.clear(); return; }
    if (randomMode) g_shared_fake_id = make_rand_hex32();
    else {
        g_shared_fake_id = pad_custom_devid(sanitize_devid(customRaw));
        if (g_shared_fake_id.empty()) g_shared_fake_id = make_rand_hex32();
    }
}

// hook SystemInfo.get_deviceUniqueIdentifier：连接认证 DeviceAuthenticator 与进对局 CmdSyncPlayersData 都从这里取值
static void* (*o_get_deviceUniqueIdentifier)(const void*) = nullptr;
static void* h_get_deviceUniqueIdentifier(const void* m) {
    bool randomMode = true; std::string customRaw;
    if (!get_devid_config(randomMode, customRaw)) return o_get_deviceUniqueIdentifier ? o_get_deviceUniqueIdentifier(m) : nullptr;
    std::string chosen = get_live_fake_devid();
    if (chosen.empty() || !p_str_new) return o_get_deviceUniqueIdentifier ? o_get_deviceUniqueIdentifier(m) : nullptr;
    return p_str_new(chosen.c_str());
}

// hook DeviceAuthenticator.OnClientAuthenticate（每次联网发起认证时最先调用）：随机模式下每次新连接刷新一次随机假 ID
static void (*o_DA_OnClientAuthenticate)(void*, const void*) = nullptr;
static void h_DA_OnClientAuthenticate(void* self, const void* m) {
    bool randomMode = true; std::string customRaw;
    if (get_devid_config(randomMode, customRaw)) refresh_shared_fake_id();
    if (o_DA_OnClientAuthenticate) o_DA_OnClientAuthenticate(self, m);
}

static void h_CmdSyncPlayersData(void* self, void* nameStr, int clsIdx, void* devStr, const void* m) {
    void* outDev = devStr;
    bool randomMode = true; std::string customRaw;
    if (get_devid_config(randomMode, customRaw) && p_str_new) {
        std::string chosen = get_live_fake_devid();
        void* s = chosen.empty() ? nullptr : p_str_new(chosen.c_str());
        if (s) {
            outDev = s;
            static void* s_lastLoggedObj = nullptr;
            static std::string s_lastLoggedVal;
            if (s_lastLoggedObj != self || s_lastLoggedVal != chosen) {
                s_lastLoggedObj = self; s_lastLoggedVal = chosen;
                logf("CmdSyncPlayersData deviceID spoofed -> %s (mode=%s cls=%d)", chosen.c_str(), randomMode ? "random" : "custom", clsIdx);
            }
        }
    }
    if (o_CmdSyncPlayersData) o_CmdSyncPlayersData(self, nameStr, clsIdx, outDev, m);
}

// ---------------- 本地在线封禁防护 + 一键解封刷新联机（所有版本默认启用，不属于游戏技能） ----------------
static void (*o_PP_SetString)(void*, void*, const void*) = nullptr;
static bool s_pending_online_btn_restore = true;
static int s_mc_start_seq = 0;
static std::atomic<int> s_online_refresh_req_count{0};

static bool il2str_contains_ci(void* s, const char* needle) {
    if (!valid_obj(s) || !needle) return false;
    std::string v = u16_to_utf8(s, 512);
    std::transform(v.begin(), v.end(), v.begin(), [](unsigned char c){ return (char)tolower(c); });
    return v.find(needle) != std::string::npos;
}

static void pp_delete_key_str(const char* key) {
    if (!M_pp_DeleteKey.ptr || !p_str_new || !key) return;
    void* k = p_str_new(key);
    if (k) ((void (*)(void*, const void*))M_pp_DeleteKey.ptr)(k, M_pp_DeleteKey.mi);
}

static void clear_local_ban_prefs_only() {
    pp_delete_key_str("ImHakar");
}

// MenuControl.Start 封禁分支的前提是 HasKey("ErrorTitle") 且 errorTitle 文本小写含 "banned"：
// 清掉这个持久化源头后，Start 不会再写 ImHakar、不会禁用 onlinePanelButton/ipInput、也不会清空 IP 地址。
static bool clear_banned_error_title_if_present() {
    if (!M_pp_HasKey.ptr || !M_pp_GetString.ptr || !M_pp_DeleteKey.ptr || !p_str_new) return false;
    void* kTitle = p_str_new("ErrorTitle");
    if (!kTitle) return false;
    bool has = ((bool (*)(void*, const void*))M_pp_HasKey.ptr)(kTitle, M_pp_HasKey.mi);
    if (!has) return false;
    void* vTitle = ((void* (*)(void*, const void*))M_pp_GetString.ptr)(kTitle, M_pp_GetString.mi);
    if (il2str_contains_ci(vTitle, "banned")) {
        pp_delete_key_str("ErrorTitle");
        pp_delete_key_str("ErrorReason");
        pp_delete_key_str("ImHakar");
        logf("Cleared persisted PlayerPrefs[ErrorTitle] containing 'banned' (prevents 4-day lock & ipInput reset)");
        return true;
    }
    return false;
}

static void h_PP_SetString(void* keyStr, void* valStr, const void* m) {
    std::string k = u16_to_utf8(keyStr, 64);
    if (k == "ImHakar") {
        logf("Blocked local ban write PlayerPrefs[ImHakar]");
        clear_local_ban_prefs_only();
        return;
    }
    if (k == "ErrorTitle" && il2str_contains_ci(valStr, "banned")) {
        // 源头拦截 GameUtility.SetErrorScreen 写入的 banned 标题，防止游戏退回主菜单触发本地 4 天封禁
        logf("Blocked PlayerPrefs[ErrorTitle] write containing 'banned' (root local-ban trigger)");
        pp_delete_key_str("ErrorTitle");
        pp_delete_key_str("ErrorReason");
        clear_local_ban_prefs_only();
        return;
    }
    if (o_PP_SetString) o_PP_SetString(keyStr, valStr, m);
}

static void restore_online_ui_for_mc(void* mcInst) {
#ifndef TEST_HARNESS
    if (!valid_obj(mcInst)) return;
    if (O_mc_onlineBtn >= 0 && M_ui_setinteract.ptr) {
        void* btn = rf<void*>(mcInst, O_mc_onlineBtn);
        if (valid_obj(btn)) {
            bool wasOff = false;
            if (M_ui_getinteract.ptr) wasOff = !((bool (*)(void*, const void*))M_ui_getinteract.ptr)(btn, M_ui_getinteract.mi);
            ((void (*)(void*, bool, const void*))M_ui_setinteract.ptr)(btn, true, M_ui_setinteract.mi);
            if (wasOff) logf("Restored local onlinePanelButton interactable=true (local ban cleared)");
        }
    }
    // 恢复封禁分支误关的 ipInput 可用状态；若文本被清空且本地存有 IpAddress 则一并还原显示
    if (O_mc_ipInput >= 0) {
        void* ipIn = rf<void*>(mcInst, O_mc_ipInput);
        if (valid_obj(ipIn) && M_ui_setinteract.ptr) {
            bool ipOff = M_ui_getinteract.ptr ? !((bool (*)(void*, const void*))M_ui_getinteract.ptr)(ipIn, M_ui_getinteract.mi) : true;
            if (ipOff) {
                ((void (*)(void*, bool, const void*))M_ui_setinteract.ptr)(ipIn, true, M_ui_setinteract.mi);
                logf("Restored ipInput interactable=true");
            }
            if (M_in_gettext.ptr && M_in_settext.ptr && M_pp_GetString.ptr && p_str_new) {
                void* curT = ((void* (*)(void*, const void*))M_in_gettext.ptr)(ipIn, M_in_gettext.mi);
                if (u16_to_utf8(curT, 128).empty()) {
                    void* kIp = p_str_new("IpAddress");
                    void* savedIp = kIp ? ((void* (*)(void*, const void*))M_pp_GetString.ptr)(kIp, M_pp_GetString.mi) : nullptr;
                    if (valid_obj(savedIp) && *(int*)((char*)savedIp + 0x10) > 0) {
                        ((void (*)(void*, void*, const void*))M_in_settext.ptr)(ipIn, savedIp, M_in_settext.mi);
                        logf("Restored empty ipInput text from PlayerPrefs[IpAddress]");
                    }
                }
            }
        }
    }
#else
    (void)mcInst;
#endif
}

#ifndef TEST_HARNESS
static void* find_menucontrol_instance() {
    if (!M_res_findall.ptr || !c_mc_menucontrol || !p_cls_type || !p_type_obj) return nullptr;
    void* ty = (void*)p_cls_type(c_mc_menucontrol);
    void* tyObj = ty ? p_type_obj(ty) : nullptr;
    if (!tyObj) return nullptr;
    void* arr = ((void* (*)(void*, const void*))M_res_findall.ptr)(tyObj, M_res_findall.mi);
    if (!arr) return nullptr;
    int len = *(int*)((char*)arr + 0x18);
    if (len <= 0) return nullptr;
    void* mcInst = *(void**)((char*)arr + 0x20);
    return valid_obj(mcInst) ? mcInst : nullptr;
}
#endif

static void clear_local_ban_and_restore_online() {
    // 清掉已有 banned ErrorTitle（老存档升级用户装上即生效）
    bool clearedTitle = clear_banned_error_title_if_present();
    // 只在确有 ImHakar 或刚重载主菜单时写 DeleteKey，避免每 2 秒无意义触发 SharedPreferences 磁盘 apply
    bool hasIm = false;
    if (M_pp_HasKey.ptr && p_str_new) {
        void* k = p_str_new("ImHakar");
        if (k) hasIm = ((bool (*)(void*, const void*))M_pp_HasKey.ptr)(k, M_pp_HasKey.mi);
    } else {
        hasIm = true;
    }
    if (hasIm || s_pending_online_btn_restore || clearedTitle) clear_local_ban_prefs_only();
    if (!s_pending_online_btn_restore && !clearedTitle) return;
#ifndef TEST_HARNESS
    void* mcInst = find_menucontrol_instance();
    if (!mcInst) return; // 不在主菜单场景，下次再试
    restore_online_ui_for_mc(mcInst);
    s_pending_online_btn_restore = false;
#endif
}

static void (*o_MC_Start)(void*, const void*) = nullptr;
static void h_MC_Start(void* self, const void* m) {
    // 每次主菜单 Start 前清干净封禁键与 banned ErrorTitle，确保原生 Start 不进封禁分支
    clear_local_ban_prefs_only();
    clear_banned_error_title_if_present();
    if (o_MC_Start) o_MC_Start(self, m);
    s_mc_start_seq++;
    s_pending_online_btn_restore = true;
    restore_online_ui_for_mc(self);
}

// ---------------- 一键“解封并刷新联机”（替代“开一局本地再退出刷新状态”） ----------------
static bool s_post_refresh_pending = false;
static long long s_post_refresh_deadline = 0, s_post_refresh_not_before = 0;
static int s_post_refresh_seq0 = 0;

// 必须在 Unity 主线程调用（由 EventSystem.Update 消费动作队列后调用）
static void request_online_refresh_main() {
    s_online_refresh_req_count.fetch_add(1, std::memory_order_relaxed);
    logf("Online refresh requested on Unity main thread");
#ifndef TEST_HARNESS
    // 1. 删除本地封禁与持久化错误键（保留 IpAddress 和 Username）并立即落盘
    pp_delete_key_str("ImHakar");
    pp_delete_key_str("ErrorTitle");
    pp_delete_key_str("ErrorReason");
    if (M_pp_Save.ptr) ((void (*)(const void*))M_pp_Save.ptr)(M_pp_Save.mi);

    // 2. 停止残留网络 Client/Host（解决 CONNECTING... 卡住或半连接状态）
    if (M_nm_getsingleton.ptr && M_nm_stopclient.ptr && M_nm_stophost.ptr) {
        void* nm = ((void* (*)(const void*))M_nm_getsingleton.ptr)(M_nm_getsingleton.mi);
        if (valid_obj(nm)) {
            bool active = M_nm_isonline.ptr ? ((bool (*)(void*, const void*))M_nm_isonline.ptr)(nm, M_nm_isonline.mi) : true;
            if (active) {
                ((void (*)(void*, const void*))M_nm_stopclient.ptr)(nm, M_nm_stopclient.mi);
                ((void (*)(void*, const void*))M_nm_stophost.ptr)(nm, M_nm_stophost.mi);
                logf("Online refresh: stopped active NetworkManager client/host");
            }
        }
    }

    // 3. 恢复 timeScale = 1，避免暂停状态残留
    if (M_time_setts.ptr) ((void (*)(float, const void*))M_time_setts.ptr)(1.0f, M_time_setts.mi);

    // 4. 官方 H 键解封同款机制：SceneManager.LoadScene(0) 重载主菜单场景（Start 会重新解析 IpAddress 并重建按钮样式）
    s_post_refresh_seq0 = s_mc_start_seq;
    s_post_refresh_not_before = now_ms() + 800;
    s_post_refresh_deadline = now_ms() + 6000;
    if (M_sm_load0.ptr) {
        s_post_refresh_pending = true;
        ((void (*)(int, const void*))M_sm_load0.ptr)(0, M_sm_load0.mi);
        logf("Online refresh: invoked SceneManager.LoadScene(0)");
    } else {
        s_post_refresh_pending = false;
        logf("WARN Online refresh: SceneManager.LoadScene(int) unresolved");
    }
#endif
}

static void tick_post_online_refresh() {
#ifndef TEST_HARNESS
    if (!s_post_refresh_pending) return;
    long long t = now_ms();
    bool expired = (t >= s_post_refresh_deadline);
    if (t < s_post_refresh_not_before && !expired) return;
    void* mc = find_menucontrol_instance();
    bool freshMc = (mc && s_mc_start_seq > s_post_refresh_seq0); // 确认新场景的 MenuControl.Start 已跑完
    if ((freshMc && t >= s_post_refresh_not_before) || expired) {
        if (valid_obj(mc)) {
            clear_local_ban_prefs_only();
            restore_online_ui_for_mc(mc);
            // 自动点击原生“在线”按钮（调用它自己的 onClick 持久监听，与手点行为完全一致）
            void* btn = (O_mc_onlineBtn >= 0) ? rf<void*>(mc, O_mc_onlineBtn) : nullptr;
            if (valid_obj(btn) && M_btn_getonClick.ptr && M_ue_invoke.ptr) {
                void* ue = ((void* (*)(void*, const void*))M_btn_getonClick.ptr)(btn, M_btn_getonClick.mi);
                if (valid_obj(ue)) {
                    ((void (*)(void*, const void*))M_ue_invoke.ptr)(ue, M_ue_invoke.mi);
                    logf("Online refresh: invoked native onlinePanelButton onClick after scene reload");
                }
            }
            // 若服务器列表未在请求中，将刷新计时器置负，让 MenuControl.Update 立即触发 GetServers
            if (O_mc_serverListLoading >= 0 && O_mc_serverListRefresh >= 0 && rf<uint8_t>(mc, O_mc_serverListLoading) == 0) {
                wf<float>(mc, O_mc_serverListRefresh, -1.0f);
            }
        } else {
            logf("WARN Online refresh: post-reload MenuControl not found at timeout");
        }
        s_post_refresh_pending = false;
    }
#endif
}

// ---------------- 清道夫美化版专属：本地光影美化（纯本地渲染设置，0 新增 Dobby hook，不动碰撞/弹道/网络） ----------------
static std::atomic<bool> g_beauty_gfx_on{true};
static std::atomic<bool> s_beauty_gfx_need_apply{true};
static std::atomic<int> s_beauty_gfx_apply_calls{0};

#if BEAUTY_GFX
struct BtyColor { float r, g, b, a; };
static MRef M_lgt_get_type, M_lgt_get_int, M_lgt_set_int, M_lgt_get_col, M_lgt_set_col;
static MRef M_qs_set_aniso, M_qs_set_sdist, M_qs_set_sres;
static void* c_lgt_class_for_find = nullptr;
static void* s_bty_sun = nullptr;
static float s_bty_orig_int = 1.0f;
static BtyColor s_bty_orig_col = {1.0f, 1.0f, 1.0f, 1.0f};
static void* s_bty_applied_ptr = nullptr;
#endif

// 仅在 Unity 主线程调用（动作队列消费后或 EventSystem.Update 主线程帧内）
static void apply_beauty_gfx_state_main(bool force) {
    s_beauty_gfx_apply_calls.fetch_add(1, std::memory_order_relaxed);
#if BEAUTY_GFX && !defined(TEST_HARNESS)
    bool on = g_beauty_gfx_on.load();
    if (!on) {
        if (M_qs_set_aniso.ptr) ((void (*)(int, const void*))M_qs_set_aniso.ptr)(1, M_qs_set_aniso.mi);
        if (M_qs_set_sdist.ptr) ((void (*)(float, const void*))M_qs_set_sdist.ptr)(50.0f, M_qs_set_sdist.mi);
        if (M_qs_set_sres.ptr) ((void (*)(int, const void*))M_qs_set_sres.ptr)(1, M_qs_set_sres.mi);
        if (valid_obj(s_bty_sun) && M_lgt_set_int.ptr && M_lgt_set_col.ptr) {
            ((void (*)(void*, float, const void*))M_lgt_set_int.ptr)(s_bty_sun, s_bty_orig_int, M_lgt_set_int.mi);
            BtyColor oc = s_bty_orig_col;
            ((void (*)(void*, BtyColor*, const void*))M_lgt_set_col.ptr)(s_bty_sun, &oc, M_lgt_set_col.mi);
        }
        s_bty_applied_ptr = nullptr;
        logf("Beauty GFX: switched OFF and restored original lighting/quality settings");
        return;
    }

#if HQ_RC1
    if (M_qs_set_aniso.ptr) ((void (*)(int, const void*))M_qs_set_aniso.ptr)(16, M_qs_set_aniso.mi);
    if (M_qs_set_sdist.ptr) ((void (*)(float, const void*))M_qs_set_sdist.ptr)(150.0f, M_qs_set_sdist.mi);
    if (M_qs_set_sres.ptr) ((void (*)(int, const void*))M_qs_set_sres.ptr)(2, M_qs_set_sres.mi);
#elif HQ_RC2
    if (M_qs_set_aniso.ptr) ((void (*)(int, const void*))M_qs_set_aniso.ptr)(4, M_qs_set_aniso.mi);
    if (M_qs_set_sdist.ptr) ((void (*)(float, const void*))M_qs_set_sdist.ptr)(90.0f, M_qs_set_sdist.mi);
    if (M_qs_set_sres.ptr) ((void (*)(int, const void*))M_qs_set_sres.ptr)(2, M_qs_set_sres.mi);
#else
    if (M_qs_set_aniso.ptr) ((void (*)(int, const void*))M_qs_set_aniso.ptr)(2, M_qs_set_aniso.mi);
    if (M_qs_set_sdist.ptr) ((void (*)(float, const void*))M_qs_set_sdist.ptr)(95.0f, M_qs_set_sdist.mi);
    if (M_qs_set_sres.ptr) ((void (*)(int, const void*))M_qs_set_sres.ptr)(2, M_qs_set_sres.mi);
#endif

    if (!M_res_findall.ptr || !c_lgt_class_for_find || !p_cls_type || !p_type_obj || !M_lgt_get_type.ptr) return;
    void* ty = (void*)p_cls_type(c_lgt_class_for_find);
    void* tyObj = ty ? p_type_obj(ty) : nullptr;
    if (!tyObj) return;
    void* arr = ((void* (*)(void*, const void*))M_res_findall.ptr)(tyObj, M_res_findall.mi);
    if (!arr) return;
    int len = *(int*)((char*)arr + 0x18);
    void* dirLight = nullptr;
    for (int i = 0; i < len; i++) {
        void* l = *(void**)((char*)arr + 0x20 + i * sizeof(void*));
        if (!valid_obj(l)) continue;
        int lt = ((int (*)(void*, const void*))M_lgt_get_type.ptr)(l, M_lgt_get_type.mi);
        if (lt == 1) { dirLight = l; break; }
    }
    if (!dirLight) return;

    if (dirLight != s_bty_sun) {
        s_bty_sun = dirLight;
        if (M_lgt_get_int.ptr) s_bty_orig_int = ((float (*)(void*, const void*))M_lgt_get_int.ptr)(dirLight, M_lgt_get_int.mi);
        BtyColor c = {1,1,1,1};
        if (M_lgt_get_col.ptr) ((void (*)(void*, BtyColor*, const void*))M_lgt_get_col.ptr)(dirLight, &c, M_lgt_get_col.mi);
        s_bty_orig_col = c;
    }
    if (dirLight != s_bty_applied_ptr || force) {
        float boostInt = s_bty_orig_int * 1.20f;
        if (boostInt > 2.2f) boostInt = 2.2f;
        if (M_lgt_set_int.ptr) ((void (*)(void*, float, const void*))M_lgt_set_int.ptr)(dirLight, boostInt, M_lgt_set_int.mi);
        BtyColor nc = {
            s_bty_orig_col.r * 0.65f + 1.00f * 0.35f,
            s_bty_orig_col.g * 0.65f + 0.95f * 0.35f,
            s_bty_orig_col.b * 0.65f + 0.86f * 0.35f,
            1.0f
        };
        if (M_lgt_set_col.ptr) ((void (*)(void*, BtyColor*, const void*))M_lgt_set_col.ptr)(dirLight, &nc, M_lgt_set_col.mi);
        s_bty_applied_ptr = dirLight;
        logf("Beauty GFX: applied ON preset (sun warm boost, aniso ForceEnable, shadowDist 95, shadowRes High)");
    }
#else
    (void)force;
#endif
}

static void tick_beauty_gfx_main() {
    static long long s_last_bty_tick = 0;
    long long t = now_ms();
    if (t - s_last_bty_tick < 1500) return;
    s_last_bty_tick = t;
    if (!g_core_ready.load()) return;
    bool need = s_beauty_gfx_need_apply.exchange(false);
    if (need || g_beauty_gfx_on.load()) {
        apply_beauty_gfx_state_main(false);
    }
}

// ---------------- Hooks ----------------// ---------------- Hooks ----------------
// Dobby 对返回值 int 的函数用对应签名
static int h_il2cpp_init_wrap(const char* name) {
    int r = o_il2cpp_init ? o_il2cpp_init(name) : 0;
    g_il2cpp_inited.store(true);
    logf("il2cpp_init finished, r=%d", r);
    return r;
}

static void* s_col_off_target = nullptr;
static bool s_has_safe_ground = false;
static void* s_safe_owner = nullptr;
static Vec3 s_safe_ground_pos = {0,0,0};
static long long s_last_ground_sample = 0, s_void_since = 0, s_last_rescue_ms = 0;
static std::vector<std::pair<void*, void*>> s_mc_pairs;
static void* get_ctrl_capsule(void* playerObj) {
    if (!playerObj || O_pc_cg < 0 || O_cg_ctrlcols < 0) return nullptr;
    void* cg = rf<void*>(playerObj, O_pc_cg);
    if (!valid_obj(cg)) return nullptr;
    void* list = rf<void*>(cg, O_cg_ctrlcols);
    if (!valid_obj(list)) return nullptr;
    void* items = *(void**)((char*)list + 16);
    int size = *(int*)((char*)list + 24);
    if (!items || size <= 0) return nullptr;
    void* cap = *(void**)((char*)items + 32);
    return valid_obj(cap) ? cap : nullptr;
}

static void h_PC_Update(void* self, const void* m) {
    if (!o_PC_Update) return;
    o_PC_Update(self, m);
    if (!g_core_ready.load()) return;
    void* me = local_player();
    if (!me || self != me) return;
    maintain_gravity_ownership(); // 即使不在 FixedUpdate 中，也在 Update 保证关掉的飞行/钻地开关立即恢复重力

    // 无敌不再硬写 health / dead / hcCd：由 h_CKL 拦截子弹与爆炸伤害实现，保留原生 drown/意外致死重生能力

    // 防掉出地图自动救援（默认开，绝不干扰正常游戏）：
    // 仅在原生已部署状态 ready==1 且原生 o_PC_IsGrounded 站稳地面时采样安全点；
    // 换地图/重开玩家实例改变立即清空旧安全点缓存，绝不跨地图拉旧坐标。
    if (g_on[F_AUTORESCUE].load() && O_pc_ready >= 0 && O_pc_dead >= 0 && O_pc_health >= 0) {
        long long nowT = now_ms();
        if (s_safe_owner != self) { s_safe_owner = self; s_has_safe_ground = false; s_void_since = 0; }
        uint8_t readyB = rf<uint8_t>(self, O_pc_ready);
        bool canSample = (readyB != 0 && nowT - s_last_ground_sample >= 2000 &&
                          !g_on[F_WALLCLIP].load() && !g_on[F_SINK].load() && !g_on[F_FLY].load() &&
                          rf<uint8_t>(self, O_pc_dead) == 0 && rf<int>(self, O_pc_health) > 0 &&
                          (o_PC_IsGrounded ? o_PC_IsGrounded(self, m) : false));
        if (canSample) {
            Vec3 gp = obj_pos(self);
            if (s_has_safe_ground && gp.y < s_safe_ground_pos.y - 25.0f) canSample = false;
        }
        if (canSample) {
            Vec3 gp = obj_pos(self);
            s_safe_ground_pos = gp;
            s_has_safe_ground = true;
            s_last_ground_sample = nowT;
            s_void_since = 0;
        }
        Vec3 curP = obj_pos(self);
        // 触发条件：已部署状态、有可靠安全点、连续超过 2.2 秒没有重新踩到地面，且位置比最后安全地面低了 40 米以上（说明掉进无底虚空/地下回不去）
        bool belowVoid = (s_has_safe_ground && readyB != 0 && curP.y < s_safe_ground_pos.y - 40.0f &&
                          (nowT - s_last_ground_sample) >= 2200);
        if (belowVoid) {
            if (s_void_since == 0) s_void_since = nowT;
            if (nowT - s_void_since >= 500 && nowT - s_last_rescue_ms >= 4000) {
                Vec3 tp = s_safe_ground_pos; tp.y += 2.0f;
                g_respawn_override_frames = 0;
                restore_tracked_grav(&s_pc_grav_rb);
                void* rb2 = rf<void*>(self, O_pc_rigid);
                if (valid_obj(rb2)) rb_set_grav(rb2, true);
                teleport_local(tp);
                s_last_rescue_ms = nowT;
                s_void_since = 0;
                s_last_ground_sample = nowT;
                s_safe_ground_pos = tp;
                logf("AutoRescue: out of map below safe ground by 40m+ (y=%.1f < %.1f), pulled back to (%.1f, %.1f, %.1f)",
                     curP.y, s_safe_ground_pos.y - 42.0f, tp.x, tp.y, tp.z);
            }
        } else {
            s_void_since = 0;
        }
    }

    // 自定义复活点（仅用户显式开启 F_CUSTRES 时）：检测 ready 从 0 -> 1 上升沿（原生已落地完成）后传送一次到用户坐标，绝不改写 choosenSpawnPos
    if (O_pc_ready >= 0) {
        bool nowReady = (rf<uint8_t>(self, O_pc_ready) != 0);
        static bool s_prev_ready_state = false;
        if (!s_prev_ready_state && nowReady) {
            if (g_on[F_CUSTRES].load()) {
                Vec3 p; bool ok = false;
                std::string xyzs = get_gstr(T_RESPAWNXYZ);
                parse_xyz(xyzs.empty() ? "0,50,0" : xyzs, p, ok);
                if (ok) { teleport_local(p); logf("Custom respawn applied on ready edge: (%.1f, %.1f, %.1f)", p.x, p.y, p.z); }
            } else if (g_on[F_AIRRES].load()) {
                Vec3 p = obj_pos(self); p.y += 80.0f;
                teleport_local(p);
                logf("Air respawn applied on ready edge: (%.1f, %.1f, %.1f)", p.x, p.y, p.z);
            }
        }
        s_prev_ready_state = nowReady;
    }

    // 快速回血 / 无冷却
    if (g_on[F_FASTHEAL].load() || g_on[F_HEALNOCd].load()) {
        wf<float>(self, O_pc_hcCd, 0.0f);
        int h = rf<int>(self, O_pc_health);
        if (g_on[F_FASTHEAL].load() && h > 0 && h < 100) {
            h += 3; if (h > 100) h = 100;
            wf<int>(self, O_pc_health, h);
        }
    }
    // 无镜头抖动
    if (g_on[F_NOSHAKE].load()) {
        wf<float>(self, O_pc_shake, 0.0f);
    }
    // 无压制（HUD 与 GameManager 的压抑参数）
    if (g_on[F_NOSUPPRESS].load()) {
        void* hud = rf<void*>(self, O_pc_hud);
        if (valid_obj(hud)) { wf<float>(hud, O_hud_supp, 0.0f); wf<float>(hud, O_hud_vig, 0.0f); }
        void* gm = M_gm_getinst.ptr ? ((void* (*)(const void*))M_gm_getinst.ptr)(M_gm_getinst.mi) : nullptr;
        if (valid_obj(gm)) {
            if (O_gm_gray >= 0) wf<float>(gm, O_gm_gray, 0.0f);
            if (O_gm_blur >= 0) memset((char*)gm + O_gm_blur, 0, 8);
        }
    }
    // 无视安全部署倒计时
    if (g_on[F_SKIPDEPLOY].load()) {
        wf<uint8_t>(self, O_pc_deploy, 1);
        wf<float>(self, O_pc_respT, 0.0f);
    }
    // 防踢与投票保护
    if (g_on[F_ANTIKICK].load()) {
        wf<uint8_t>(self, O_pc_voted, 0);
        wf<uint8_t>(self, O_pc_vkicked, 0);
        wf<int>(self, O_pc_bfired, 0);
        wf<int>(self, O_pc_gthrown, 0);
        wf<int>(self, O_pc_rdone, 0);
        wf<int>(self, O_pc_krate, 0);
        wf<int>(self, O_pc_drate, 0);
        wf<int>(self, O_pc_erate, 0);
        wf<int>(self, O_pc_nrate, 0);
        wf<int>(self, O_pc_pw, 0);
        wf<int>(self, O_pc_tkw, 0);
    }

    // 无限手雷与道具滥用：补背包中手雷(type==2)及其它物品数量
    void* pcb = rf<void*>(self, O_pc_pcb);
    if (valid_obj(pcb)) {
        bool infG = g_on[F_INFGRENADE].load();
        bool abuse = g_on[F_ITEMABUSE].load();
        if (infG || abuse) {
            each_list(rf<void*>(pcb, O_pcb_inv), [&](void* item, int) {
                if (!valid_obj(item)) return;
                int type = rf<int>(item, O_ii_type);
                if (type == 2 && infG) wf<int>(item, O_ii_amt, 99);
                else if (abuse) wf<int>(item, O_ii_amt, 99);
            });
        }
    }

    // 移动状态处理（碰撞体开关精确绑定对象，关开关立即恢复，不依赖跨实例共享布尔误判）
    bool noclip = g_on[F_WALLCLIP].load() || g_on[F_SINK].load();
    if (noclip) {
        if (s_col_off_target && s_col_off_target != self) {
            if (valid_obj(s_col_off_target) && M_pc_SetColliders.ptr)
                ((void (*)(void*, bool, const void*))M_pc_SetColliders.ptr)(s_col_off_target, true, M_pc_SetColliders.mi);
            s_col_off_target = nullptr;
        }
        if (M_pc_SetColliders.ptr && (!s_col_off_target || now_ms() - g_last_colliders_set > 500)) {
            g_last_colliders_set = now_ms();
            ((void (*)(void*, bool, const void*))M_pc_SetColliders.ptr)(self, false, M_pc_SetColliders.mi);
            s_col_off_target = self;
        }
    } else if (s_col_off_target) {
        if (valid_obj(s_col_off_target) && M_pc_SetColliders.ptr)
            ((void (*)(void*, bool, const void*))M_pc_SetColliders.ptr)(s_col_off_target, true, M_pc_SetColliders.mi);
        s_col_off_target = nullptr;
    }

    // 穿人模式：只对“我的物理胶囊 vs 其它玩家物理胶囊”忽略碰撞（Physics.IgnoreCollision），完全不碰地面碰撞；
    // 开关关闭或目标变化时逐对恢复 IgnoreCollision(..., false)。绝不调用 SetPlayerColliders 禁用别人的地面胶囊。
    if (g_on[F_MODELCLIP].load() && M_phys_ignorecol.ptr) {
        void* myCap = get_ctrl_capsule(self);
        if (myCap) {
            long long t = now_ms();
            if (s_mc_pairs.empty() || t - g_last_modelclip > 800) {
                g_last_modelclip = t;
                std::vector<void*> curCaps;
                each_dict(dict_players(), [&](void* k, void* v) -> bool {
                    if (valid_obj(v) && v != me) { void* c = get_ctrl_capsule(v); if (c) curCaps.push_back(c); }
                    return true;
                });
                for (auto it = s_mc_pairs.begin(); it != s_mc_pairs.end();) {
                    bool still = (it->first == myCap);
                    if (still) { bool inCur = false; for (void* c : curCaps) if (c == it->second) { inCur = true; break; } still = inCur; }
                    if (!still) {
                        ((void (*)(void*, void*, bool, const void*))M_phys_ignorecol.ptr)(it->first, it->second, false, M_phys_ignorecol.mi);
                        it = s_mc_pairs.erase(it);
                    } else ++it;
                }
                for (void* c : curCaps) {
                    bool has = false; for (auto& pr : s_mc_pairs) if (pr.second == c) { has = true; break; }
                    if (!has) {
                        ((void (*)(void*, void*, bool, const void*))M_phys_ignorecol.ptr)(myCap, c, true, M_phys_ignorecol.mi);
                        s_mc_pairs.push_back({myCap, c});
                    }
                }
            }
        }
    } else if (!s_mc_pairs.empty()) {
        if (M_phys_ignorecol.ptr) {
            for (auto& pr : s_mc_pairs)
                ((void (*)(void*, void*, bool, const void*))M_phys_ignorecol.ptr)(pr.first, pr.second, false, M_phys_ignorecol.mi);
        }
        s_mc_pairs.clear();
        g_last_modelclip = 0;
    }

}

static void h_PC_LateUpdate(void* self, const void* m) {
    if (!o_PC_LateUpdate) return;
    o_PC_LateUpdate(self, m);
    if (!g_core_ready.load() || !g_on[F_WIDEFOV].load()) return;
    void* me = local_player();
    if (!me || self != me) return;
    float fov = (float)g_int[S_FOV].load();
    if (fov < 50.0f) fov = 50.0f;
    if (fov > 175.0f) fov = 175.0f;
    wf<float>(self, O_pc_fov, fov);
    void* cam = rf<void*>(self, O_pc_lcam);
    if (valid_obj(cam) && M_cam_setfov.ptr) {
        ((void (*)(void*, float, const void*))M_cam_setfov.ptr)(cam, fov, M_cam_setfov.mi);
    }
}

static bool local_in_vehicle(void* pc) {
    if (!valid_obj(pc) || O_pc_pv < 0 || !M_pv_IsInVehicle.ptr) return false;
    void* pv = rf<void*>(pc, O_pc_pv);
    if (!valid_obj(pv)) return false;
    return ((bool (*)(void*, const void*))M_pv_IsInVehicle.ptr)(pv, M_pv_IsInVehicle.mi);
}
static float move_horiz_mult() {
    float mult = 1.0f;
    if (g_on[F_SPEED].load()) {
        mult = (float)g_int[S_SPEED].load() / 100.0f;
        if (mult < 1.0f) mult = 1.5f; // 即使异常拿到 0 也保底 1.5 倍，绝不低于正常跑速
        if (mult > 10.0f) mult = 10.0f;
    } else if (g_on[F_SLOW].load()) {
        mult = 0.45f;
    }
    return mult;
}

static void h_PC_FixedUpdate(void* self, const void* m) {
    if (!o_PC_FixedUpdate) return;
    o_PC_FixedUpdate(self, m);
    if (!g_core_ready.load()) return;

    // 先恢复已不再需要的无重力刚体（修复钻地 F_SINK 只设 false 不恢复导致“只能飘着不能跑”的 bug）
    maintain_gravity_ownership();

    void* me = local_player();
    if (!me || self != me) return;

    void* rb = rf<void*>(self, O_pc_rigid);
    bool inVeh = local_in_vehicle(self);

    // 载具飞车：开启期间跟踪载具刚体，关闭/换车/下车立即恢复其 useGravity=true
    if (inVeh && g_on[F_VEHFLY].load()) {
        void* pv = rf<void*>(self, O_pc_pv);
        void* veh = valid_obj(pv) ? rf<void*>(pv, O_pv_cv) : nullptr;
        void* vrb = (valid_obj(veh) && M_veh_GetRb.ptr) ? ((void* (*)(void*, const void*))M_veh_GetRb.ptr)(veh, M_veh_GetRb.mi) : nullptr;
        if (valid_obj(vrb)) {
            if (s_veh_grav_rb && s_veh_grav_rb != vrb) restore_tracked_grav(&s_veh_grav_rb);
            rb_set_grav(vrb, false);
            s_veh_grav_rb = vrb;
            Vec3 vv = {0,0,0};
            float vinX = rf<float>(self, O_pc_inX), vinY = rf<float>(self, O_pc_inY);
            void* cam = local_cam();
            if (cam && (fabsf(vinX) + fabsf(vinY) > 0.05f) && M_tr_fwd.ptr && M_tr_right.ptr) {
                void* tr = get_transform(cam);
                Vec3 cf = tr ? ((Vec3 (*)(void*, const void*))M_tr_fwd.ptr)(tr, M_tr_fwd.mi) : Vec3{0,0,1};
                Vec3 cr = tr ? ((Vec3 (*)(void*, const void*))M_tr_right.ptr)(tr, M_tr_right.mi) : Vec3{1,0,0};
                vv = cf * (vinY * 20.0f) + cr * (vinX * 14.0f);
            }
            rb_set_vel(vrb, vv);
        }
    } else {
        restore_tracked_grav(&s_veh_grav_rb);
    }

    // 在车上时不改玩家身体刚体的重力与水平速度（原生 FixedUpdate 在车上同样跳过 body velocity）
    if (inVeh) {
        restore_tracked_grav(&s_pc_grav_rb);
        return;
    }
    if (!valid_obj(rb)) {
        restore_tracked_grav(&s_pc_grav_rb);
        return;
    }
    if (s_pc_grav_rb && s_pc_grav_rb != rb) restore_tracked_grav(&s_pc_grav_rb); // 旧实例刚体立即恢复重力

    bool readyOk = (O_pc_ready < 0) || (rf<uint8_t>(self, O_pc_ready) != 0);
    bool aliveOk = (O_pc_dead < 0) || (rf<uint8_t>(self, O_pc_dead) == 0);
    bool noclip = g_on[F_WALLCLIP].load();
    bool fly = g_on[F_FLY].load() || noclip;
    bool sink = g_on[F_SINK].load();
    bool lowg = g_on[F_LOWG].load();
    float inX = rf<float>(self, O_pc_inX), inY = rf<float>(self, O_pc_inY);

    if (readyOk && aliveOk && (fly || sink)) {
        rb_set_grav(rb, false);
        s_pc_grav_rb = rb; // 无论 fly 还是 sink 都记录刚体，关开关后 100% 恢复重力
        Vec3 moveDir = {0,0,0};
        void* cam = local_cam();
        if (cam && M_tr_fwd.ptr && M_tr_right.ptr) {
            void* tr = get_transform(cam);
            Vec3 cf = tr ? ((Vec3 (*)(void*, const void*))M_tr_fwd.ptr)(tr, M_tr_fwd.mi) : Vec3{0,0,1};
            Vec3 cr = tr ? ((Vec3 (*)(void*, const void*))M_tr_right.ptr)(tr, M_tr_right.mi) : Vec3{1,0,0};
            float spd = fly ? 16.0f : 6.0f;
            moveDir = cf * (inY * spd) + cr * (inX * spd);
            if (sink) moveDir.y -= 4.0f;
        }
        rb_set_vel(rb, moveDir);
        return;
    }

    if (readyOk && aliveOk && lowg) {
        rb_set_grav(rb, false);
        s_pc_grav_rb = rb;
        Vec3 v = rb_get_vel(rb);
        v.y -= 0.05f;
        if (v.y < -8.0f) v.y = -8.0f;
        float mult = move_horiz_mult();
        if (mult != 1.0f) { v.x *= mult; v.z *= mult; }
        rb_set_vel(rb, v);
        return;
    }

    // 普通地面：确保重力恢复；仅缩放水平速度 x/z，竖直速度 v.y 完全交给原生（不碰 playerSpeed 字段，不干扰跳跃和下落）
    restore_tracked_grav(&s_pc_grav_rb);
    if (readyOk && aliveOk && (g_on[F_SPEED].load() || g_on[F_SLOW].load() || g_on[F_SLIDE].load())) {
        float mult = move_horiz_mult();
        if (g_on[F_SLIDE].load() && (fabsf(inX) + fabsf(inY) > 0.1f)) mult *= 1.15f;
        if (mult != 1.0f && M_rb_getvel.ptr && M_rb_setvel.ptr) {
            Vec3 v = rb_get_vel(rb);
            v.x *= mult; v.z *= mult;
            rb_set_vel(rb, v);
        }
    }
}

static bool h_PC_IsGrounded(void* self, const void* m) {
    bool orig = o_PC_IsGrounded ? o_PC_IsGrounded(self, m) : false;
    if (!orig && g_on[F_INFJUMP].load() && g_core_ready.load()) {
        void* me = local_player();
        if (me && self == me) return true;
    }
    return orig;
}

static bool h_PC_SafeToDeploy(void* self, Vec3 pos, const void* m) {
    void* me = local_player();
    if (g_on[F_SKIPDEPLOY].load() && me && self == me) return true;
    return o_PC_SafeToDeploy ? o_PC_SafeToDeploy(self, pos, m) : true;
}

static void h_PC_RpcRespawn(void* self, void* str, uint32_t veh, const void* m) {
    // 纯透传原生重生：原生 Respawn 协程内部负责把玩家从待命区传送到 spawnPos 并置 ready=1，绝不中途干预
    if (o_PC_RpcRespawn) o_PC_RpcRespawn(self, str, veh, m);
}

static void h_GM_VoteKick(void* self, uint32_t id, uint32_t by, const void* m) {
    void* me = local_player();
    if (g_on[F_ANTIKICK].load() && me && get_netid(me) == id) {
        return; // 针对我的投票踢出不在本地弹窗/标记
    }
    if (o_GM_VoteKick) o_GM_VoteKick(self, id, by, m);
}

static void h_CKL(void* issuedP, void* issuedNPC, void* targetP, void* targetNPC,
                  int dmgType, int weaponID, int dmg, int headshot, uint32_t vehID, const void* m) {
    if (g_core_ready.load()) {
        void* me = local_player();
        if (me) {
            // 无敌（新版）：只拦子弹(dmgType=1)与爆炸(dmgType 2..5)，放行 dmgType=0 意外/溺水(drown)环境伤害，
            // 让玩家掉出地图/深水区时仍能被原生 drown 扣血归零触发 Death()->Respawn 回到安全地面，绝不困死在地图外。
            if (g_on[F_GOD].load() && targetP == me && vehID == 0 && dmgType != 0) return;
            // 载具无敌：同样只拦非意外伤害，避免环境异常卡死
            if (g_on[F_VEHGOD].load() && vehID != 0 && dmgType != 0) {
                void* pv = rf<void*>(me, O_pc_pv);
                if (valid_obj(pv) && vehID == rf<uint32_t>(pv, O_pv_cvid)) return;
            }
        }
    }
    if (o_CKL) o_CKL(issuedP, issuedNPC, targetP, targetNPC, dmgType, weaponID, dmg, headshot, vehID, m);
}

// 出伤修改：CmdDamageEntities 由本地玩家发起时调整 _dmg，并在秒杀开启时追加高伤害收割包
static void h_CmdDamage(void* self, uint8_t dmgType, uint8_t weaponID, uint8_t dmg,
                        uint32_t target, uint8_t isNPC, void* data, const void* m) {
    void* me = local_player();
    bool isMine = me && self == me && target != get_netid(me);
    uint8_t outDmg = dmg;
    if (isMine && g_core_ready.load()) {
        if (g_on[F_ONEHIT].load()) outDmg = 255;
        else if (g_on[F_DMGMUL].load()) {
            int mul = g_int[S_DMGMUL].load();
            int v = (int)dmg * mul / 100;
            outDmg = (uint8_t)(v > 255 ? 255 : v);
        }
    }
    if (o_CmdDamage) o_CmdDamage(self, dmgType, weaponID, outDmg, target, isNPC, data, m);

    // 秒杀附加纯伤害包：普通子弹(dmgType<2)命中时按目标 netId 补发一发 dmgType=0 纯伤害（不爆炸不挖地形）
    if (isMine && g_core_ready.load() && g_on[F_ONEHIT].load()) {
        if (dmgType < 2 && target != 0 && target != get_netid(me)) {
            static std::unordered_map<uint32_t, long long> s_fin_cd;
            long long now = now_ms();
            long long& last = s_fin_cd[target];
            if (now - last >= 100) {
                last = now;
                if (s_fin_cd.size() > 256) s_fin_cd.clear();
                send_pure_damage_to(target, weaponID, 255, isNPC);
            }
        }
    }
}

static void h_W_Update(void* self, const void* m) {
    if (!o_W_Update) return;
    o_W_Update(self, m);
    if (!g_core_ready.load()) return;
    void* me = local_player();
    void* pl = rf<void*>(self, O_w_pl);
    if (!me || pl != me) return;

    WOrig& wo = worig_for(self);
    bool ammo = g_on[F_INFAMMO].load(), nr = g_on[F_NORELOAD].load();
    int magSize = rf<int>(self, O_w_magsz);
    if (magSize <= 0 || magSize > 500) magSize = 100;
    if (ammo) {
        wf<int>(self, O_w_ammo, 999);
        wf<int>(self, O_w_magcnt, 999);
    }
    if (nr || ammo) {
        wf<uint8_t>(self, O_w_isrl, 0);
    }
    if (g_on[F_NOOVERHEAT].load()) {
        wf<float>(self, O_w_oh, 0.0f);
        wf<uint8_t>(self, O_w_ohb, 0);
    }
    if (g_on[F_RAPIDFIRE].load()) {
        wf<float>(self, O_w_cd, 0.0f);
        int baseFr = 60; // 不依赖 fireRate 具体语义，火cooldown清零在 WeaponShoot 内同样生效
        (void)baseFr;
    }
    // 无散布
    if (g_on[F_NOSPREAD].load()) wf<float>(self, O_w_spr, 0.0f);
    else wf<float>(self, O_w_spr, wo.spread);

    // 伤害 / 距离 / 瞄具倍率（缓存原值以便关闭恢复）
    int dmg = wo.dmg;
    if (g_on[F_ONEHIT].load()) dmg = 500;
    else if (g_on[F_DMGMUL].load()) dmg = wo.dmg * g_int[S_DMGMUL].load() / 100;
    wf<int>(self, O_w_dmg, dmg > 0 ? dmg : 1);

    wf<int>(self, O_w_rng, g_on[F_NODIST].load() ? 999999 : wo.rng);

    if (g_on[F_NOSCOPETUNNEL].load()) {
        wf<int>(self, O_w_aimfov, 60);   // 放大镜内视野，去除管状视野限制
        wf<float>(self, O_w_mag, 1.0f);  // 固定 1 倍放大倍率
    } else {
        wf<int>(self, O_w_aimfov, wo.aimfov);
        wf<float>(self, O_w_mag, wo.magf);
    }
}

static void h_W_Reload(void* self, const void* m) {
    void* pl = rf<void*>(self, O_w_pl);
    void* me = local_player();
    if ((g_on[F_NORELOAD].load() || g_on[F_INFAMMO].load()) && me && pl == me) {
        wf<int>(self, O_w_ammo, 999);
        wf<int>(self, O_w_magcnt, 999);
        wf<uint8_t>(self, O_w_isrl, 0);
        return;
    }
    if (o_W_Reload) o_W_Reload(self, m);
}

static void h_W_CheckEmpty(void* self, const void* m) {
    void* pl = rf<void*>(self, O_w_pl);
    void* me = local_player();
    if (g_on[F_INFAMMO].load() && me && pl == me) {
        wf<int>(self, O_w_ammo, 999);
        wf<int>(self, O_w_magcnt, 999);
        return;
    }
    if (o_W_CheckEmpty) o_W_CheckEmpty(self, m);
}

static void h_W_FireBullet(void* self, Vec3 shootDir, const void* m) {
    Vec3 dir = shootDir;
    if (g_core_ready.load() && g_on[F_SILENTAIM].load()) {
        void* pl = rf<void*>(self, O_w_pl);
        void* me = local_player();
        if (me && pl == me) {
            Vec3 wp, dc, sd;
            if (find_aim_target(wp, dc, self, &sd)) dir = sd;
        }
    }
    if (o_W_FireBullet) o_W_FireBullet(self, dir, m);
}

static void h_Gadget_Update(void* self, const void* m) {
    if (!o_Gadget_Update) return;
    o_Gadget_Update(self, m);
    if (!g_core_ready.load()) return;
    void* me = local_player();
    void* pl = rf<void*>(self, O_g_pl);
    if (!me || pl != me) return;
    if (g_on[F_INFAMMO].load()) { wf<int>(self, O_g_ammo, 999); wf<int>(self, O_g_magcnt, 999); }
    if (g_on[F_NORELOAD].load()) wf<uint8_t>(self, O_g_isrl, 0);
    if (g_on[F_RAPIDFIRE].load()) wf<float>(self, O_g_cd, 0.0f);
    if (g_on[F_NODIST].load()) wf<int>(self, O_g_rng, 99999);
    if (g_on[F_ONEHIT].load()) wf<int>(self, O_g_dmg, 500);
    if (g_on[F_NOSCOPETUNNEL].load()) { wf<int>(self, O_g_aimfov, 60); wf<float>(self, O_g_mag, 1.0f); }
    if (g_on[F_CROSSCLASS].load() && O_g_cls >= 0) {
        void* cur = rf<void*>(self, O_g_cls);
        std::string s = u16_to_utf8(cur, 128);
        if (s.find("scout") == std::string::npos && p_str_new)
            wf<void*>(self, O_g_cls, p_str_new("assault,medic,support,scout,tanker"));
    }
}

static void h_Gadget_FireBullet(void* self, Vec3 shootDir, const void* m) {
    Vec3 dir = shootDir;
    if (g_core_ready.load() && g_on[F_SILENTAIM].load()) {
        void* pl = rf<void*>(self, O_g_pl);
        void* me = local_player();
        if (me && pl == me) {
            Vec3 wp, dc, sd;
            if (find_aim_target(wp, dc, self, &sd)) dir = sd;
        }
    }
    if (o_Gadget_FireBullet) o_Gadget_FireBullet(self, dir, m);
}

static void h_PCB_UpdateCombat(void* self, const void* m) {
    if (!o_PCB_UpdateCombat) return;
    o_PCB_UpdateCombat(self, m);
    if (!g_core_ready.load()) return;
    void* pl = rf<void*>(self, O_pcb_pc);
    void* me = local_player();
    if (!me || pl != me) return;
    if (g_on[F_NORECOIL].load()) {
        if (O_pcb_kick >= 0) memset((char*)self + O_pcb_kick, 0, 12);
        wf<float>(self, O_pcb_sway, 0.0f);
        if (O_pcb_rs >= 0) memset((char*)self + O_pcb_rs, 0, 8);
    }
    if (g_on[F_NOSPREAD].load()) wf<float>(self, O_pcb_acc, 1.0f);
}

static int O_pcb_isrl = -1, O_pcb_invtype = -1;
static bool h_PCB_CanShoot(void* self, const void* m) {
    bool r = o_PCB_CanShoot ? o_PCB_CanShoot(self, m) : true;
    if (!r && g_core_ready.load() && g_on[F_RAPIDFIRE].load()) {
        void* pl = rf<void*>(self, O_pcb_pc);
        void* me = local_player();
        if (me && pl == me && rf<uint8_t>(self, O_pcb_isrl) == 0 && rf<int>(self, O_pcb_invtype) == 0) {
            return true;
        }
    }
    return r;
}

static void h_PCB_CmdShoot(void* self, uint8_t weaponType, Vec3 shootDir, const void* m) {
    Vec3 dir = shootDir;
    if (g_core_ready.load() && g_on[F_SILENTAIM].load()) {
        void* pl = rf<void*>(self, O_pcb_pc);
        void* me = local_player();
        if (me && pl == me) {
            Vec3 wp, dc;
            if (find_aim_target(wp, dc, nullptr, nullptr)) {
                dir = dc;
            }
        }
    }
    if (o_PCB_CmdShoot) o_PCB_CmdShoot(self, weaponType, dir, m);
}

static void h_PCB_SetGrenadeCount(void* self, int value, const void* m) {
    void* pl = rf<void*>(self, O_pcb_pc);
    void* me = local_player();
    if (g_core_ready.load() && g_on[F_INFGRENADE].load() && me && pl == me) {
        each_list(rf<void*>(self, O_pcb_inv), [&](void* item, int) {
            if (valid_obj(item) && rf<int>(item, O_ii_type) == 2) wf<int>(item, O_ii_amt, 99);
        });
        return; // 不减少手雷数
    }
    if (o_PCB_SetGrenadeCount) o_PCB_SetGrenadeCount(self, value, m);
}

// Bullet.FixedUpdate 用来给本地子弹改伤害与射程（无距离衰减、无视距离）
static void h_Bullet_FixedUpdate(void* self, const void* m) {
    if (g_core_ready.load()) {
        void* me = local_player();
        void* bpl = rf<void*>(self, O_b_pl);
        if (me && bpl == me) {
            int curD = rf<int>(self, O_b_dmg);
            if (g_on[F_ONEHIT].load()) wf<int>(self, O_b_dmg, 500);
            else if (g_on[F_DMGMUL].load()) {
                int v = curD * g_int[S_DMGMUL].load() / 100;
                // 上限保护避免数值溢出；仅在未超过预期范围时乘一次（Update中W.damage已乘，这里不再重复乘以防指数膨胀）
                (void)v;
            }
            if (g_on[F_NODIST].load()) {
                wf<float>(self, O_b_rng, 999999.0f);
                wf<float>(self, O_b_td, 0.0f);
            }
        }
    }
    if (o_Bullet_FixedUpdate) o_Bullet_FixedUpdate(self, m);
}

static void h_PV_CmdSyncWeaponAim(void* self, uint32_t vehID, int seatID, Vec3 aim, const void* m) {
    Vec3 outAim = aim;
    if (g_core_ready.load() && g_on[F_TURRETAIM].load()) {
        void* me = local_player();
        void* pv = me ? rf<void*>(me, O_pc_pv) : nullptr;
        if (pv == self) {
            Vec3 wp, dc;
            if (find_aim_target(wp, dc, nullptr, nullptr)) outAim = wp;
        }
    }
    if (o_PV_CmdSyncWeaponAim) o_PV_CmdSyncWeaponAim(self, vehID, seatID, outAim, m);
}

static bool h_PV_ServerSeatedIn(void* self, uint32_t vehID, int seatID, const void* m) {
    if (g_core_ready.load() && g_on[F_ANYSEAT].load()) {
        void* me = local_player();
        void* pv = me ? rf<void*>(me, O_pc_pv) : nullptr;
        if (pv == self) return true;
    }
    return o_PV_ServerSeatedIn ? o_PV_ServerSeatedIn(self, vehID, seatID, m) : true;
}

#if ENABLE_ZH
// ---------------- 游戏整体汉化 ----------------
#include "zh_dict.hpp"
static std::unordered_map<std::string, std::string> g_zh_exact, g_zh_lower;
static void init_zh_maps() {
    if (!g_zh_exact.empty()) return;
    for (size_t i = 0; i < sizeof(kZhExact)/sizeof(kZhExact[0]); i++) {
        std::string k = kZhExact[i].first, v = kZhExact[i].second;
        g_zh_exact[k] = v;
        if (k.size() >= 2) {
            std::string low = k;
            for (auto& c : low) if (c >= 'A' && c <= 'Z') c = c - 'A' + 'a';
            if (g_zh_lower.find(low) == g_zh_lower.end()) g_zh_lower[low] = v;
        }
    }
}
static inline bool is_cjk_lead(unsigned char c) { return c >= 0xE4 && c <= 0xE9; }
static bool has_cjk(const std::string& s) {
    for (size_t i = 0; i < s.size(); i++) if (is_cjk_lead((unsigned char)s[i])) return true;
    return false;
}
static bool is_alpha_c(char c) { return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z'); }

static std::string translate_single_line(const std::string& in) {
    if (in.empty() || has_cjk(in)) return in;
    auto it = g_zh_exact.find(in);
    if (it != g_zh_exact.end()) return it->second;
    size_t b = 0, e = in.size();
    while (b < e && (in[b] == ' ' || in[b] == '\t')) b++;
    while (e > b && (in[e-1] == ' ' || in[e-1] == '\t')) e--;
    if (b >= e) return in;
    std::string mid = in.substr(b, e - b);
    auto it2 = g_zh_exact.find(mid);
    if (it2 != g_zh_exact.end()) return in.substr(0, b) + it2->second + in.substr(e);
    std::string low = mid;
    for (auto& c : low) if (c >= 'A' && c <= 'Z') c = c - 'A' + 'a';
    auto it3 = g_zh_lower.find(low);
    if (it3 != g_zh_lower.end()) return in.substr(0, b) + it3->second + in.substr(e);

    // 多词短语子串替换（避开 HTML 标签内部）
    std::string out = mid;
    bool changed = false;
    for (auto& rule : kZhSub) {
        std::string key = rule.first, val = rule.second;
        if (key.empty()) continue;
        size_t pos = 0;
        while ((pos = out.find(key, pos)) != std::string::npos) {
            // 不能在标签内部
            size_t lt = out.rfind('<', pos);
            size_t gt = out.rfind('>', pos);
            if (lt != std::string::npos && (gt == std::string::npos || lt > gt)) { pos += key.size(); continue; }
            // 前后字母边界（若 key 首尾是字母）
            if (is_alpha_c(key.front()) && pos > 0 && is_alpha_c(out[pos - 1])) { pos += key.size(); continue; }
            size_t endp = pos + key.size();
            if (is_alpha_c(key.back()) && endp < out.size() && is_alpha_c(out[endp])) { pos += key.size(); continue; }
            out.replace(pos, key.size(), val);
            pos += val.size();
            changed = true;
        }
    }
    if (!changed) return in;
    return in.substr(0, b) + out + in.substr(e);
}

static std::string translate_ui_text(const std::string& s) {
    if (s.empty() || has_cjk(s)) return s;
    init_zh_maps();
    if (s.find('\n') != std::string::npos) {
        std::string res, line;
        for (size_t i = 0; i <= s.size(); i++) {
            if (i == s.size() || s[i] == '\n') {
                res += translate_single_line(line);
                if (i < s.size()) res += '\n';
                line.clear();
            } else line.push_back(s[i]);
        }
        return res;
    }
    return translate_single_line(s);
}

static void* g_zh_font = nullptr;
static uint32_t g_zh_font_h = 0;
static bool g_zh_font_tried = false;

static void* get_text_font(void* textObj) {
    if (!M_text_getfont.ptr || !valid_obj(textObj)) return nullptr;
    return ((void* (*)(void*, const void*))M_text_getfont.ptr)(textObj, M_text_getfont.mi);
}
static bool font_is_dynamic(void* font) {
    if (!valid_obj(font) || !M_font_dyn.ptr) return false;
    return ((bool (*)(void*, const void*))M_font_dyn.ptr)(font, M_font_dyn.mi);
}
static void* find_dynamic_font_fallback() {
    // 用 Resources.GetBuiltinResource(Font, "LegacyRuntime.ttf") 拿 Unity 内置动态字体
    if (M_res_getbuiltin.ptr && c_font && p_cls_type && p_type_obj && p_str_new) {
        const void* ft = p_cls_type(c_font);
        void* typeObj = ft ? p_type_obj(ft) : nullptr;
        if (typeObj) {
            const char* names[2] = { "LegacyRuntime.ttf", "Arial.ttf" };
            for (int i = 0; i < 2; i++) {
                void* fn = p_str_new(names[i]);
                void* f = ((void* (*)(void*, void*, const void*))M_res_getbuiltin.ptr)(typeObj, fn, M_res_getbuiltin.mi);
                if (valid_obj(f) && font_is_dynamic(f)) {
                    logf("ZH font from builtin %s ptr=%p", names[i], f);
                    return f;
                }
            }
        }
    }
    // 退而求其次：从场景里找任意一个 dynamic == true 的 Text 的字体
    void* arr = nullptr;
    if (M_res_findall.ptr && c_text && p_cls_type && p_type_obj) {
        const void* tt = p_cls_type(c_text);
        void* typeObj = tt ? p_type_obj(tt) : nullptr;
        if (typeObj) arr = ((void* (*)(void*, const void*))M_res_findall.ptr)(typeObj, M_res_findall.mi);
    }
    if (valid_obj(arr)) {
        uint32_t len = *(uint32_t*)((char*)arr + 0x18);
        void** items = (void**)((char*)arr + 0x20);
        for (uint32_t i = 0; i < len && i < 5000; i++) {
            void* f = get_text_font(items[i]);
            if (font_is_dynamic(f)) { logf("ZH font fallback from scene Text ptr=%p", f); return f; }
        }
    }
    return nullptr;
}

static void apply_zh_font(void* textObj) {
    if (!valid_obj(textObj) || !M_text_setfont.ptr) return;
    void* f = get_text_font(textObj);
    if (font_is_dynamic(f)) return; // 已经是动态字体，保留原样式（走系统 CJK 回退）
    if (!g_zh_font_tried) {
        g_zh_font_tried = true;
        g_zh_font = find_dynamic_font_fallback();
        if (valid_obj(g_zh_font) && p_gchandle_new) g_zh_font_h = p_gchandle_new(g_zh_font, false);
    }
    void* fontToUse = (g_zh_font_h && p_gchandle_get) ? p_gchandle_get(g_zh_font_h) : g_zh_font;
    if (valid_obj(fontToUse)) {
        ((void (*)(void*, void*, const void*))M_text_setfont.ptr)(textObj, fontToUse, M_text_setfont.mi);
    }
}

static void h_Text_set_text(void* self, void* textStr, const void* m) {
    if (!g_core_ready.load() || !o_Text_set_text) {
        if (o_Text_set_text) o_Text_set_text(self, textStr, m);
        return;
    }
    std::string s = u16_to_utf8(textStr, 1024);
    if (!s.empty() && !has_cjk(s)) {
        std::string zh = translate_ui_text(s);
        if (zh != s) {
            apply_zh_font(self);
            void* ns = p_str_new(zh.c_str());
            o_Text_set_text(self, ns ? ns : textStr, m);
            return;
        }
    }
    o_Text_set_text(self, textStr, m);
}

static void scan_and_translate_texts() {
    if (!M_res_findall.ptr || !c_text || !o_Text_set_text) return;
    if (!g_zh_font_tried) { g_zh_font_tried = true; g_zh_font = find_dynamic_font_fallback(); if (valid_obj(g_zh_font) && p_gchandle_new) g_zh_font_h = p_gchandle_new(g_zh_font, false); }
    const void* tt = p_cls_type(c_text);
    void* typeObj = tt ? p_type_obj(tt) : nullptr;
    if (!typeObj) return;
    void* arr = ((void* (*)(void*, const void*))M_res_findall.ptr)(typeObj, M_res_findall.mi);
    if (!valid_obj(arr)) return;
    uint32_t len = *(uint32_t*)((char*)arr + 0x18);
    if (len > 50000) return;
    void** items = (void**)((char*)arr + 0x20);
    int changed = 0;
    for (uint32_t i = 0; i < len; i++) {
        void* t = items[i];
        if (!valid_obj(t)) continue;
        if (!M_text_gettext.ptr) break;
        void* cur = ((void* (*)(void*, const void*))M_text_gettext.ptr)(t, M_text_gettext.mi);
        std::string s = u16_to_utf8(cur, 512);
        if (s.size() < 2 || has_cjk(s)) continue;
        std::string zh = translate_ui_text(s);
        if (zh != s && !zh.empty()) {
            apply_zh_font(t);
            void* ns = p_str_new(zh.c_str());
            if (ns) { o_Text_set_text(t, ns, M_text_gettext.mi); changed++; }
        }
    }
    if (changed > 0 && g_tick_count.load() < 60) logf("ZH translated %d texts (total objs=%u)", changed, len);
}
#endif // ENABLE_ZH

// ---------------- 初始化所有反射与 hook（在 Unity 主线程 EventSystem.Update 第一次调用时执行） ----------------
static bool g_do_init_done = false;
static int g_hook_ok = 0, g_hook_fail = 0;

#define HOOKM(clsPtr, mname, margc, hookFn, origVar) do { \
    MRef _mr = RM((clsPtr), (mname), (margc)); \
    if (_mr.ptr) { \
        int _r = DobbyHook(_mr.ptr, (void*)(hookFn), (void**)&(origVar)); \
        if (_r == 0) g_hook_ok++; else { g_hook_fail++; logf("DobbyHook fail %s r=%d", mname, _r); } \
    } else { g_hook_fail++; logf("Method resolve fail %s/%d", mname, margc); } \
} while(0)

static void do_main_init(void* anyPlayer) {
    if (g_do_init_done) return;
    g_do_init_done = true;
    g_stage = 10;
    logf("=== do_main_init start ===");

    // 主线程上确保关键类静态构造器已执行（字典、单例字段分配好）
    c_pc = find_class("", "PlayerControl");
    c_pcbt = find_class("", "PlayerCombat");
    c_w = find_class("", "Weapon");
    c_gadget = find_class("", "Gadget");
    c_npc = find_class("", "NpcControl");
    c_veh = find_class("", "VehicleControl");
    c_pv = find_class("", "PlayerVehicle");
    c_bullet = find_class("", "Bullet");
    c_cg = find_class("", "CharacterGraphics");
    c_gm = find_class("", "GameManager");
    c_mm = find_class("", "MapManager");
    c_psu = find_class("", "PlayerServerUtility");
    c_hud = find_class("", "PlayerHUD");
    c_ii = find_class("", "InventoryItem");
    c_pm = find_class("", "PlayersManager");
    c_nm = find_class("", "NpcManager");
    c_vm = find_class("", "VehiclesManager");

    c_cam = find_class("UnityEngine", "Camera");
    c_comp = find_class("UnityEngine", "Component");
    c_tr = find_class("UnityEngine", "Transform");
    c_rb = find_class("UnityEngine", "Rigidbody");
    c_anim = find_class("UnityEngine", "Animator");
    c_obj = find_class("UnityEngine", "Object");
    c_text = find_class("UnityEngine.UI", "Text");
    c_font = find_class("UnityEngine", "Font");
    c_res = find_class("UnityEngine", "Resources");
    c_ev = find_class("UnityEngine.EventSystems", "EventSystem");
    g_str_class = find_class("System", "String");

    c_pp = find_class("UnityEngine", "PlayerPrefs");
    c_mc_menucontrol = find_class("", "MenuControl");
    c_sysinfo = find_class("UnityEngine", "SystemInfo");
    c_da = find_class("Mirror.Authenticators", "DeviceAuthenticator");
#ifndef TEST_HARNESS
    void* importantClasses[] = {c_pm, c_nm, c_vm, c_gm, c_mm, c_pc, c_w};
#else
    void* importantClasses[] = {c_pm, c_nm, c_vm};
#endif
    for (void* cl : importantClasses) if (cl && p_rt_cinit) p_rt_cinit(cl);

    // 字段偏移
    O_pc_health = FO(c_pc, "health"); O_pc_hcCd = FO(c_pc, "healthRegenCooldown"); O_pc_dead = FO(c_pc, "dead");
    O_pc_deploy = FO(c_pc, "safeToDeploy"); O_pc_respT = FO(c_pc, "respawnTimer"); O_pc_speed = FO(c_pc, "playerSpeed");
    O_pc_gnd = FO(c_pc, "grounded"); O_pc_inX = FO(c_pc, "inputX"); O_pc_inY = FO(c_pc, "inputY");
    O_pc_rigid = FO(c_pc, "myRigid"); O_pc_shake = FO(c_pc, "camShake"); O_pc_fov = FO(c_pc, "camFov");
    O_pc_lcam = FO(c_pc, "localCamera"); O_pc_team = FO(c_pc, "team"); O_pc_pid = FO(c_pc, "_playerID");
    O_pc_cpos = FO(c_pc, "choosenSpawnPos"); O_pc_voted = FO(c_pc, "voted"); O_pc_pcb = FO(c_pc, "playerCombat");
    O_pc_pv = FO(c_pc, "playerVehicle"); O_pc_hud = FO(c_pc, "playerHUD"); O_pc_cg = FO(c_pc, "characterGraphics");
    O_pc_bfired = FO(c_pc, "bulletsFired"); O_pc_gthrown = FO(c_pc, "grenadesThrown"); O_pc_rdone = FO(c_pc, "reloadsDone");
    O_pc_krate = FO(c_pc, "killRate"); O_pc_drate = FO(c_pc, "damageRate"); O_pc_erate = FO(c_pc, "explosiveRate");
    O_pc_nrate = FO(c_pc, "networkRate"); O_pc_pw = FO(c_pc, "pingWarn"); O_pc_tkw = FO(c_pc, "teamKillWarn"); O_pc_vkicked = FO(c_pc, "voteKicked"); O_gm_gray = FO(c_gm, "camGrayscale"); O_gm_blur = FO(c_gm, "blurDir");
    O_pc_netT = FO(c_pc, "_netTransform");

    O_pcb_pc = FO(c_pcbt, "playerControl"); O_pcb_kick = FO(c_pcbt, "weaponKick"); O_pcb_sway = FO(c_pcbt, "swayZ");
    O_pcb_rs = FO(c_pcbt, "recoilSpring"); O_pcb_acc = FO(c_pcbt, "accuracy"); O_pcb_inv = FO(c_pcbt, "inventory");
    O_pcb_isrl = FO(c_pcbt, "isReloading"); O_pcb_invtype = FO(c_pcbt, "currInventoryType");

    O_w_dmg = FO(c_w, "damage"); O_w_rng = FO(c_w, "range"); O_w_spr = FO(c_w, "spread"); O_w_mag = FO(c_w, "magnification");
    O_w_aimfov = FO(c_w, "aimFOV"); O_w_oh = FO(c_w, "overHeat"); O_w_ohb = FO(c_w, "overHeated");
    O_w_isrl = FO(c_w, "isReloading"); O_w_cd = FO(c_w, "fireCoolDown"); O_w_magsz = FO(c_w, "MAG_SIZE");
    O_w_clipsz = FO(c_w, "CLIP_SIZE"); O_w_ammo = FO(c_w, "ammo"); O_w_magcnt = FO(c_w, "mag");
    O_w_pl = FO(c_w, "_player"); O_w_fp = FO(c_w, "firePoint"); O_w_cls = FO(c_w, "allowedClass");

    O_g_dmg = FO(c_gadget, "damage"); O_g_rng = FO(c_gadget, "range"); O_g_mag = FO(c_gadget, "magnification");
    O_g_aimfov = FO(c_gadget, "aimFOV"); O_g_isrl = FO(c_gadget, "isReloading"); O_g_cd = FO(c_gadget, "fireCoolDown");
    O_g_ammo = FO(c_gadget, "ammo"); O_g_magcnt = FO(c_gadget, "mag"); O_g_pl = FO(c_gadget, "_player");
    O_g_fp = FO(c_gadget, "firePoint"); O_g_cls = FO(c_gadget, "allowedClass");

    O_ii_type = FO(c_ii, "type"); O_ii_w = FO(c_ii, "weapon"); O_ii_amt = FO(c_ii, "amount");
    O_npc_hp = FO(c_npc, "health"); O_npc_dead = FO(c_npc, "dead"); O_npc_team = FO(c_npc, "team");
    O_npc_cg = FO(c_npc, "characterGraphics"); O_npc_rigid = FO(c_npc, "myRigid");
    O_veh_hp = FO(c_veh, "health"); O_veh_lap = FO(c_veh, "localAimPos");

    O_pv_cv = FO(c_pv, "currentVehicle"); O_pv_cvid = FO(c_pv, "currentVehicleId"); O_pv_cvs = FO(c_pv, "currentVehicleSeat");
    O_pv_pc = FO(c_pv, "playerControl"); O_pv_rep = FO(c_pv, "repairing"); O_pv_rst = FO(c_pv, "repairServerTimer");
    O_pv_rrt = FO(c_pv, "repairRecivedTimer"); O_pv_sgv = FO(c_pv, "seatGraceVehicleId");
    O_pv_sgs = FO(c_pv, "seatGraceSeat"); O_pv_sgt = FO(c_pv, "seatGraceTime");

    O_b_dmg = FO(c_bullet, "damage"); O_b_rng = FO(c_bullet, "range"); O_b_td = FO(c_bullet, "traveledDist");
    O_b_pl = FO(c_bullet, "_myPlayer");

    O_cg_head = FO(c_cg, "headBone"); O_cg_chest = FO(c_cg, "chestBone"); O_cg_anim = FO(c_cg, "characterAnimator"); O_cg_ctrlcols = FO(c_cg, "controllerColliders");
    O_hud_supp = FO(c_hud, "suppressAmount"); O_hud_vig = FO(c_hud, "vignetteAmount");

    // 日志确认关键字段偏移非 -1
    logf("Offsets: health=%d speed=%d ammo=%d dmg=%d camFov=%d lcam=%d pid=%d pcb=%d pv=%d",
         O_pc_health, O_pc_speed, O_w_ammo, O_w_dmg, O_pc_fov, O_pc_lcam, O_pc_pid, O_pc_pcb, O_pc_pv);

    // 反射 List<InventoryItem> 类型（用于取 Add 方法）
    void* invField = find_field_up(c_pcbt, "inventory");
    if (invField) {
        if (p_fld_type && p_cls_from_type) {
            void* ty = p_fld_type(invField);
            c_invlist = ty ? p_cls_from_type(ty) : nullptr;
        }
    }

    // 方法引用解析
    M_get_Local = RM(c_pc, "get_Local", 0);
    M_pc_SetColliders = RM(c_pc, "SetPlayerColliders", 1);
    M_comp_tr = RM(c_comp, "get_transform", 0);
    M_comp_go = RM(c_comp, "get_gameObject", 0);
    M_obj_name = RM(c_obj, "get_name", 0);
    M_tr_getpos = RM(c_tr, "get_position", 0);
    M_tr_setpos = RM(c_tr, "set_position", 1);
    M_tr_fwd = RM(c_tr, "get_forward", 0);
    M_tr_right = RM(c_tr, "get_right", 0);
    M_rb_getvel = RM(c_rb, "get_velocity", 0);
    M_rb_setvel = RM(c_rb, "set_velocity", 1);
    M_rb_setgrav = RM(c_rb, "set_useGravity", 1);
    M_cam_w2s = RM(c_cam, "WorldToScreenPoint", 1);
    M_cam_main = RM(c_cam, "get_main", 0);
    M_cam_setfov = RM(c_cam, "set_fieldOfView", 1);
    M_cam_getfov = RM(c_cam, "get_fieldOfView", 0);
    M_anim_bone = RM(c_anim, "GetBoneTransform", 1);
    M_pcb_Grenade = RM(c_pcbt, "Grenade", 0);
    M_pcb_Shoot = RM(c_pcbt, "Shoot", 0);
    M_pcb_PickUp = RM(c_pcbt, "PickTheWeaponUp", 1);
    M_pcb_SelInv = RM(c_pcbt, "SelectInventory", 1);
    M_pcb_CreateW = RM(c_pcbt, "CreateWeaponItem", 2);
    M_nb_netid = RM(c_pc, "get_netId", 0); // 沿父类 NetworkBehaviour 找到 get_netId
    M_gm_getinst = RM(c_gm, "get_Instance", 0);
    M_mm_getinst = RM(c_mm, "get_Instance", 0);
    M_gm_SpawnVeh = RM(c_gm, "SpawnVehicle", 4);
    M_mm_SpawnObj = RM(c_mm, "SpawnObject", 5);
    M_mm_LoadMap = RM(c_mm, "LoadMapData", 0);
    M_pc_CmdDmg = RM(c_pc, "CmdDamageEntities", 6);
    M_pc_CmdChat = RM(c_pc, "CmdSendChat", 1);
    M_pc_CmdTeam = RM(c_pc, "CmdSwitchTeam", 1);
    M_pc_CmdClass = RM(c_pc, "CmdUpdateClass", 1);
    M_pc_SetCSpawn = RM(c_pc, "SetChoosenSpawnPos", 2);
    M_pv_GetInOut = RM(c_pv, "GetInOutVehicle", 0);
    M_pv_CmdSyncTr = RM(c_pv, "CmdSyncTransform", 6);
    M_pv_CmdVehShoot = RM(c_pv, "CmdVehicleShoot", 2);
    M_veh_LocalShoot = RM(c_veh, "LocalShoot", 1);
    M_veh_GetRb = RM(c_veh, "GetRigidbody", 0);
    M_veh_Repair = RM(c_veh, "RepairVehicle", 1);
    M_pm_GetById = RM(c_pm, "GetPlayerById", 1);
    M_nm_GetById = RM(c_nm, "GetNpcById", 1);
    M_res_findall = RM(c_res, "FindObjectsOfTypeAll", 1);
    M_res_getbuiltin = RM(c_res, "GetBuiltinResource", 2);
    M_font_dyn = RM(c_font, "get_dynamic", 0);
    M_text_setfont = RM(c_text, "set_font", 1);
    M_text_getfont = RM(c_text, "get_font", 0);
    M_text_gettext = RM(c_text, "get_text", 0);
    M_gu_vecstr = RM(find_class("", "GameUtility"), "GetVectorString", 2);
    M_phys_ignorecol = RM(find_class("UnityEngine", "Physics"), "IgnoreCollision", 3);
    M_pp_DeleteKey = RM(c_pp, "DeleteKey", 1);
    M_pp_HasKey = RM(c_pp, "HasKey", 1);
    M_pp_GetString = RM(c_pp, "GetString", 1);
    M_pp_Save = RM(c_pp, "Save", 0);
    M_time_setts = RM(find_class("UnityEngine", "Time"), "set_timeScale", 1);
    void* c_nmgr = find_class("Mirror", "NetworkManager");
    M_nm_getsingleton = RM(c_nmgr, "get_singleton", 0);
    M_nm_isonline = RM(c_nmgr, "get_isNetworkActive", 0);
    M_nm_stopclient = RM(c_nmgr, "StopClient", 0);
    M_nm_stophost = RM(c_nmgr, "StopHost", 0);
    M_sm_load0 = RM_loadscene_int(find_class("UnityEngine.SceneManagement", "SceneManager"));
    void* c_btnui = find_class("UnityEngine.UI", "Button");
    void* c_inui = find_class("UnityEngine.UI", "InputField");
    M_btn_getonClick = RM(c_btnui, "get_onClick", 0);
    M_ue_invoke = RM(find_class("UnityEngine.Events", "UnityEvent"), "Invoke", 0);
    M_in_gettext = RM(c_inui, "get_text", 0);
    M_in_settext = RM(c_inui, "set_text", 1);
    M_pv_IsInVehicle = RM(c_pv, "IsInVehicle", 0);
    c_sel_ui = find_class("UnityEngine.UI", "Selectable");
    M_ui_setinteract = RM(c_sel_ui, "set_interactable", 1);
    M_ui_getinteract = RM(c_sel_ui, "get_interactable", 0);
    O_pc_ready = FO(c_pc, "ready");
    O_mc_onlineBtn = FO(c_mc_menucontrol, "onlinePanelButton");
    O_mc_ipInput = FO(c_mc_menucontrol, "ipInput");
    O_mc_serverListLoading = FO(c_mc_menucontrol, "serverListLoading");
    O_mc_serverListRefresh = FO(c_mc_menucontrol, "serverListRefresh");
#if BEAUTY_GFX
    {
        void* c_lgt = find_class("UnityEngine", "Light");
        c_lgt_class_for_find = c_lgt;
        M_lgt_get_type = RM(c_lgt, "get_type", 0);
        M_lgt_get_int = RM(c_lgt, "get_intensity", 0);
        M_lgt_set_int = RM(c_lgt, "set_intensity", 1);
        M_lgt_get_col = RM(c_lgt, "get_color_Injected", 1);
        M_lgt_set_col = RM(c_lgt, "set_color_Injected", 1);
        void* c_qs = find_class("UnityEngine", "QualitySettings");
        M_qs_set_aniso = RM(c_qs, "set_anisotropicFiltering", 1);
        M_qs_set_sdist = RM(c_qs, "set_shadowDistance", 1);
        M_qs_set_sres = RM(c_qs, "set_shadowResolution", 1);
    }
#endif

    g_stage = 11;
#if !MODE_SCAV
    // 安装游戏方法 hooks（菜单版专用；纯清道夫版一个都不装，不修改任何游戏玩法）
    HOOKM(c_pc, "Update", 0, h_PC_Update, o_PC_Update);
    HOOKM(c_pc, "LateUpdate", 0, h_PC_LateUpdate, o_PC_LateUpdate);
    HOOKM(c_pc, "FixedUpdate", 0, h_PC_FixedUpdate, o_PC_FixedUpdate);
    // 不再 hook Movement 篡改 playerSpeed（playerSpeed 也被原生 FixedUpdate 用作竖直速度上限，改动有副作用）
    HOOKM(c_pc, "IsGrounded", 0, h_PC_IsGrounded, o_PC_IsGrounded);
    HOOKM(c_pc, "SafeToDeploy", 1, h_PC_SafeToDeploy, o_PC_SafeToDeploy);
    HOOKM(c_pc, "UserCode_RpcRespawn__String__UInt32", 2, h_PC_RpcRespawn, o_PC_RpcRespawn);
    HOOKM(c_gm, "UserCode_RpcVoteKick__UInt32__UInt32", 2, h_GM_VoteKick, o_GM_VoteKick);
    HOOKM(c_psu, "ClientKillLogics", 9, h_CKL, o_CKL);
    HOOKM(c_pc, "CmdDamageEntities", 6, h_CmdDamage, o_CmdDamage);
    HOOKM(c_w, "Update", 0, h_W_Update, o_W_Update);
    HOOKM(c_w, "WeaponReload", 0, h_W_Reload, o_W_Reload);
    HOOKM(c_w, "CheckEmpty", 0, h_W_CheckEmpty, o_W_CheckEmpty);
    HOOKM(c_w, "FireBullet", 1, h_W_FireBullet, o_W_FireBullet);
    HOOKM(c_gadget, "Update", 0, h_Gadget_Update, o_Gadget_Update);
    HOOKM(c_gadget, "FireBullet", 1, h_Gadget_FireBullet, o_Gadget_FireBullet);
    HOOKM(c_pcbt, "UpdateCombat", 0, h_PCB_UpdateCombat, o_PCB_UpdateCombat);
    HOOKM(c_pcbt, "CanShoot", 0, h_PCB_CanShoot, o_PCB_CanShoot);
    HOOKM(c_pcbt, "CmdShoot", 2, h_PCB_CmdShoot, o_PCB_CmdShoot);
    HOOKM(c_pcbt, "set_GrenadeCount", 1, h_PCB_SetGrenadeCount, o_PCB_SetGrenadeCount);
    HOOKM(c_bullet, "FixedUpdate", 0, h_Bullet_FixedUpdate, o_Bullet_FixedUpdate);
    HOOKM(c_pv, "CmdSyncWeaponAim", 3, h_PV_CmdSyncWeaponAim, o_PV_CmdSyncWeaponAim);
    HOOKM(c_pv, "ServerSeatedIn", 2, h_PV_ServerSeatedIn, o_PV_ServerSeatedIn);
#endif

    // 设备 ID 上报伪装 hook（4 个版本都装；默认关闭时纯透传；覆盖最早的网络认证 get_deviceUniqueIdentifier 与 CmdSyncPlayersData）
    HOOKM(c_pc, "CmdSyncPlayersData", 3, h_CmdSyncPlayersData, o_CmdSyncPlayersData);
    HOOKM(c_sysinfo, "get_deviceUniqueIdentifier", 0, h_get_deviceUniqueIdentifier, o_get_deviceUniqueIdentifier);
    HOOKM(c_da, "OnClientAuthenticate", 0, h_DA_OnClientAuthenticate, o_DA_OnClientAuthenticate);
    // 本地在线封禁键 ImHakar 防护（4 个版本默认启用）：拦截 SetString 写入并清理已有键
    HOOKM(c_pp, "SetString", 2, h_PP_SetString, o_PP_SetString);
    HOOKM(c_mc_menucontrol, "Start", 0, h_MC_Start, o_MC_Start);

#if ENABLE_ZH
    init_zh_maps();
    HOOKM(c_text, "set_text", 1, h_Text_set_text, o_Text_set_text);
#endif

#if ENABLE_ZH
    // 首次扫描放在下一次 tick，避免本帧刚 hook 时扫描过重
#endif

#ifndef TEST_HARNESS
    clear_local_ban_and_restore_online();
#endif
    g_core_ready.store(true);
    g_stage = 12;
    logf("=== do_main_init done: hook_ok=%d hook_fail=%d ===", g_hook_ok, g_hook_fail);
}

// EventSystem.Update 中首次进入时做主初始化（Unity 主线程安全上下文）
static void ensure_main_init() {
    if (!g_do_init_done && g_il2cpp_inited.load()) {
        // 确保在 Unity 主线程上（EventSystem.Update 本身就在主线程）
        do_main_init(nullptr);
    }
}

// 队列动作分发（Unity 主线程执行）：返回 true 表示该动作码已消费，false 则交给 exec_button 通用菜单按钮处理
static bool dispatch_queued_action_main(int a) {
        if (a == -100) {
            clear_scav_selection_main(); // 表头“取消勾选”按钮
            return true;
        }
        if (a <= -1001) {
            apply_scav_selection_main((uint32_t)(-a - 1000)); // 表行勾选：编码 -(netId + 1000)
            return true;
        }
        if (a == 9007) {
            apply_beauty_gfx_state_main(true);
            return true;
        }
        if (a == 9006) {
            request_online_refresh_main(); // 悬浮“解封/刷新联机”按钮 -> 已在 Unity 主线程执行
            return true;
        }
        if (a == 9008) {
            manual_scav_boom_main(); // 悬浮“推加炸”按钮（Unity 主线程执行）
            return true;
        }
        if (a >= 9001 && a <= 9005) {
            int sub = a - 9000;
            if (sub == 1) { g_last_scav_fire = now_ms(); scav_fire_once(); }
            else if (sub == 2) { clear_scav_selection_main(); g_scav_scope.store(0); g_scav_target_idx.fetch_add(1); }
            else if (sub == 3) {
                int ns = (g_scav_scope.load() + 1) % 3;
                g_scav_scope.store(ns);
                if (ns != 0) clear_scav_selection_main();
            }
            else if (sub == 4) {
                bool nv = !g_scav_auto.load();
                g_scav_auto.store(nv);
                if (!nv) scav_stop_all_jobs_soon();
            }
            else if (sub == 5) { toggle_scav_random_devid(); }
            return true;
        }
    return false;
}

static void h_EventSystemUpdate(void* self, const void* m) {
    if (!o_EventSystemUpdate) return;
    // 先在主线程做首次初始化，再调原 Update（初始化完本帧后面逻辑即可用）
    ensure_main_init();
    if (!o_EventSystemUpdate) return;
    o_EventSystemUpdate(self, m);
    g_main_tid.store(syscall(SYS_gettid), std::memory_order_relaxed);
    if (!g_core_ready.load()) return;
    g_tick_count.fetch_add(1, std::memory_order_relaxed);

    // 周期动作消费与定时任务
    for (int guard = 0; guard < 32; guard++) {
        int a = pop_action();
        if (!a) break;
        if (!dispatch_queued_action_main(a)) exec_button(a);
    }

    static long long lastEspBuild = 0, lastAok = 0, lastExp = 0, lastGren = 0, lastAutoFire = 0, lastZhScan = 0;
    long long t = now_ms();
    if (t - lastEspBuild >= 33) { lastEspBuild = t; build_esp_snapshot(); }

    if (g_on[F_AUTOAOK].load()) {
        int interval = g_int[S_AOK_INT].load() * 100;
        if (interval < 2000) interval = 2000;
        if (t - lastAok >= interval) { lastAok = t; do_mass_kill(false); }
    }
    if (g_on[F_EXPSPAM].load()) {
        int interval = g_int[S_EXPINT].load();
        if (interval < 120) interval = 120;
        if (t - lastExp >= interval) { lastExp = t; send_visual_explosions(3, 28.0f); }
    }
    if (g_on[F_AUTOGRENADE].load()) {
        int interval = g_int[S_GRENADEINT].load();
        if (interval < 150) interval = 150;
        void* me = local_player();
        void* pcb = me ? rf<void*>(me, O_pc_pcb) : nullptr;
        if (valid_obj(pcb) && M_pcb_Grenade.ptr && t - lastGren >= interval) {
            lastGren = t;
            ((void (*)(void*, const void*))M_pcb_Grenade.ptr)(pcb, M_pcb_Grenade.mi);
        }
    }
    if (g_on[F_AUTOFIRE].load() && t - lastAutoFire >= 90) {
        Vec3 wp, dc;
        if (find_aim_target(wp, dc, nullptr, nullptr)) {
            void* me = local_player();
            void* pcb = me ? rf<void*>(me, O_pc_pcb) : nullptr;
            if (valid_obj(pcb) && M_pcb_Shoot.ptr) {
                lastAutoFire = t;
                ((void (*)(void*, const void*))M_pcb_Shoot.ptr)(pcb, M_pcb_Shoot.mi);
            }
        }
    }
    static long long s_last_ban_clean = 0;
    if (t - s_last_ban_clean >= 2000) {
        s_last_ban_clean = t;
        clear_local_ban_and_restore_online();
    }
    tick_post_online_refresh();
    tick_beauty_gfx_main();

    if (g_mode == 2 && g_scav_auto.load() && t - g_last_scav_fire >= 220) {
        g_last_scav_fire = t; scav_fire_once(true); // 自动连击走节流，不与 scav_tick 节奏叠加
    }
    if (g_mode == 2) scav_tick();
#if ENABLE_ZH
    if (t - lastZhScan >= 1200) {
        lastZhScan = t;
        scan_and_translate_texts();
    }
#endif
}

// 清道夫版后 8 个战斗默认开启项里把自动群杀/爆炸刷屏也保持关闭（与其它版本一致），但技能连击效果全开
// ---------------- JNI: uk.lgl.Menu / Preferences / GnsjBridge ----------------
static jobjectArray make_str_array(JNIEnv* env, const std::vector<std::string>& v) {
    jclass cls = env->FindClass("java/lang/String");
    jobjectArray arr = env->NewObjectArray((jsize)v.size(), cls, nullptr);
    for (size_t i = 0; i < v.size(); i++) {
        jstring s = env->NewStringUTF(v[i].c_str());
        env->SetObjectArrayElement(arr, (jsize)i, s);
        env->DeleteLocalRef(s);
    }
    return arr;
}

extern "C" jobjectArray JNICALL j_GetFeatureList(JNIEnv* env, jobject) {
    std::vector<std::string> out;
    int lastCat = -1;
    for (int i = 0; i < kMenuCount; i++) {
        const MenuRow& r = kMenu[i];
        if (r.id < 0) {
            if (r.cat != lastCat) {
                const char* cn = MENU_ZH ? kCatZH[r.cat] : kCatEN[r.cat];
                out.push_back(std::string("Category_") + cn);
                lastCat = r.cat;
            }
            continue;
        }
        const char* lbl = MENU_ZH ? r.zh : r.en;
        char head[512];
        std::string item;
        if (r.type == CT_TOGGLE) {
            snprintf(head, sizeof(head), "%d_Toggle_%s", r.id, lbl);
            item = head;
            if (g_on[r.id].load()) item += "_True";
        } else if (r.type == CT_SEEK) {
            snprintf(head, sizeof(head), "%d_SeekBar_%s_%d_%d", r.id, lbl, r.minV, r.maxV);
            item = head;
        } else if (r.type == CT_BUTTON) {
            snprintf(head, sizeof(head), "%d_Button_%s", r.id, lbl);
            item = head;
        } else if (r.type == CT_SPINNER) {
            snprintf(head, sizeof(head), "%d_Spinner_%s_%s", r.id, lbl, r.opts ? r.opts : "");
            item = head;
        } else if (r.type == CT_INPUT) {
            snprintf(head, sizeof(head), "%d_InputText_%s", r.id, lbl);
            item = head;
        }
        out.push_back(item);
    }
    return make_str_array(env, out);
}

extern "C" jstring JNICALL j_Icon(JNIEnv* env, jobject) {
    return env->NewStringUTF("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==");
}
extern "C" jstring JNICALL j_IconWebViewData(JNIEnv*, jobject) { return nullptr; }
extern "C" void JNICALL j_Init(JNIEnv*, jobject, jobject, jobject, jobject) { logf("Menu.Init called"); }
extern "C" jboolean JNICALL j_IsGameLibLoaded(JNIEnv*, jobject) { return g_core_ready.load() ? JNI_TRUE : JNI_FALSE; }
extern "C" jobjectArray JNICALL j_MiscList(JNIEnv* env, jobject) {
    std::vector<std::string> v;
    return make_str_array(env, v);
}
extern "C" jobjectArray JNICALL j_SettingsList(JNIEnv* env, jobject) {
    std::vector<std::string> v;
    v.push_back(std::string("Category_") + (MENU_ZH ? "设置" : "Settings"));
    return make_str_array(env, v);
}

extern "C" void JNICALL Java_uk_lgl_Preferences_Changes(
        JNIEnv* env, jclass, jobject, jint id, jstring, jint ival, jlong, jboolean bval, jstring jstr) {
#if MODE_SCAV
    return;
#endif
    if (id >= 1000 && id < 2000) {
        g_on[id].store(bval == JNI_TRUE);
    } else if (id >= 2000 && id < 3000) {
        // 钳制到菜单 SeekBar 的 [minV, maxV]，绝不允许被滑条初始化返回值 0 覆盖成 0
        for (int i = 0; i < kMenuCount; i++) {
            if (kMenu[i].id == (int)id && kMenu[i].type == CT_SEEK) {
                if (ival < kMenu[i].minV) ival = kMenu[i].minV;
                if (ival > kMenu[i].maxV) ival = kMenu[i].maxV;
                break;
            }
        }
        g_int[id].store(ival);
    } else if (id >= 3000 && id < 4000) {
        push_action(id);
    } else if (id >= 4000 && id < 5000) {
        g_int[id].store(ival);
    } else if (id >= 5000 && id < 6000) {
        std::string s;
        if (jstr) {
            const char* c = env->GetStringUTFChars(jstr, nullptr);
            if (c) { s = c; env->ReleaseStringUTFChars(jstr, c); }
        }
        set_gstr(id, s);
    }
}

// ---------------- GnsjBridge JNI ----------------
static std::string s_btn_title = MODE_SCAV ? (MENU_ZH ? "抹杀" : "SCAV KILL") : "ESP";
static std::string s_target_label = "Target";
static std::string s_mode_label = "Scope";
static std::string s_auto_label = "Auto";
static pthread_mutex_t g_label_mtx = PTHREAD_MUTEX_INITIALIZER;

static std::string compute_target_label() {
    int scope = g_scav_scope.load();
    if (g_mode == 2) {
        if (scope == 0) {
            uint32_t selNid = g_scav_sel_netid.load();
            if (selNid != 0) {
                std::string out = MENU_ZH ? "已选:" : "Sel:";
                bool found = false;
                pthread_mutex_lock(&g_esp_mtx);
                for (auto& e : g_scav_roster_snap) {
                    if (e.netId == selNid) {
                        char nb[128];
                        if (e.suspectedLock && e.hp <= 0) snprintf(nb, sizeof(nb), "%s#%u %s", e.name.c_str(), e.netId, MENU_ZH ? "HP:假死/锁血" : "HP:fake");
                        else snprintf(nb, sizeof(nb), "%s#%u HP:%d", e.name.c_str(), e.netId, e.hp);
                        out += nb;
                        if (e.jobState & 2) out += (MENU_ZH ? " 推炸" : " BOOM");
                        else if (e.suspectedLock) out += (MENU_ZH ? " 锁血?" : " LOCK?");
                        found = true;
                        break;
                    }
                }
                pthread_mutex_unlock(&g_esp_mtx);
                if (!found) {
                    char nb[64]; snprintf(nb, sizeof(nb), "#%u (%s)", selNid, MENU_ZH ? "离场/重生" : "gone");
                    out += nb;
                }
                return out;
            }
            std::string name = MENU_ZH ? "无其它玩家" : "No target";
            pthread_mutex_lock(&g_esp_mtx);
            size_t cnt = g_scav_target_names.size();
            if (cnt > 0) {
                int idx = g_scav_target_idx.load();
                idx = ((idx % (int)cnt) + (int)cnt) % (int)cnt;
                name = g_scav_target_names[idx].first;
            }
            pthread_mutex_unlock(&g_esp_mtx);
            int lc = g_scav_boom_active_cnt.load(std::memory_order_relaxed);
            if (lc > 0) name += (MENU_ZH ? " [推炸中]" : " [BOOM]");
            return std::string(MENU_ZH ? "目标: " : "Target: ") + name;
        } else if (scope == 1) {
            return MENU_ZH ? "范围: 全体敌人" : "Scope: All Enemies";
        } else {
            return MENU_ZH ? "范围: 全体玩家" : "Scope: All Players";
        }
    }
    return "ESP";
}

extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeSetMode(JNIEnv*, jclass, jint m) {
#if MODE_SCAV
    g_mode = 2; (void)m;
#else
    g_mode = m;
#endif
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeOnSize(JNIEnv*, jclass, jint w, jint h) {
    if (w > 0 && h > 0) { g_scr_w.store(w); g_scr_h.store(h); }
}
extern "C" JNIEXPORT jint JNICALL Java_com_gnsj_GnsjBridge_nativeFillEsp(JNIEnv* env, jclass, jfloatArray arr, jobjectArray labels) {
    static thread_local float fbuf[8 + 80 * 84];
    memset(fbuf, 0, sizeof(fbuf));
    int n = 0, flags = 0;
    float aimFov = 150.0f;
    std::vector<std::string> lbls;
    pthread_mutex_lock(&g_esp_mtx);
    n = g_esp_snap.count;
    if (n < 0) n = 0; if (n > 80) n = 80;
    flags = g_esp_snap.flags;
    aimFov = g_esp_snap.aimFovPx;
    for (int i = 0; i < n; i++) {
        const EspEnt& e = g_esp_snap.ents[i];
        int b = 8 + i * 84;
        fbuf[b + 0] = e.type; fbuf[b + 1] = e.hx; fbuf[b + 2] = e.hy; fbuf[b + 3] = e.fx; fbuf[b + 4] = e.fy;
        fbuf[b + 5] = e.hpR; fbuf[b + 6] = e.dist; fbuf[b + 7] = e.dxx; fbuf[b + 8] = e.dxy;
        fbuf[b + 9] = e.cx; fbuf[b + 10] = e.cy; fbuf[b + 11] = e.segN;
        memcpy(&fbuf[b + 12], e.segs, sizeof(e.segs));
        lbls.push_back(e.label);
    }
    pthread_mutex_unlock(&g_esp_mtx);

    fbuf[0] = (float)n; fbuf[1] = (float)flags; fbuf[2] = aimFov;
    int totalFloats = 8 + n * 84;
    if (arr && env->GetArrayLength(arr) >= totalFloats) {
        env->SetFloatArrayRegion(arr, 0, totalFloats, fbuf);
    }
    if (labels) {
        for (int i = 0; i < n; i++) {
            jstring js = env->NewStringUTF(lbls[i].c_str());
            env->SetObjectArrayElement(labels, i, js);
            env->DeleteLocalRef(js);
        }
    }
    return n;
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeScavAction(JNIEnv*, jclass, jint action) {
    push_action(9000 + (int)action);
}
// 玩家 HP/ID 表 JNI（Android UI 线程安全：只读主线程快照或压动作队列，不触碰 Unity/IL2CPP 对象）
extern "C" JNIEXPORT jint JNICALL Java_com_gnsj_GnsjBridge_nativeFillRoster(JNIEnv* env, jclass, jfloatArray nums, jobjectArray names) {
    constexpr int STRIDE = 10;
    static thread_local float rbuf[64 * STRIDE];
    memset(rbuf, 0, sizeof(rbuf));
    std::vector<std::string> lbls;
    int n = 0;
    pthread_mutex_lock(&g_esp_mtx);
    n = (int)g_scav_roster_snap.size();
    if (n > 64) n = 64;
    for (int i = 0; i < n; i++) {
        const ScavRosterEnt& e = g_scav_roster_snap[i];
        int b = i * STRIDE;
        rbuf[b + 0] = (float)e.netId;
        rbuf[b + 1] = (float)e.hp;
        rbuf[b + 2] = (float)e.dead;
        rbuf[b + 3] = e.dist;
        rbuf[b + 4] = e.bearDeg;
        rbuf[b + 5] = (float)e.teamRel;
        rbuf[b + 6] = (float)e.selected;
        rbuf[b + 7] = (float)e.jobState;
        rbuf[b + 8] = e.dy;
        rbuf[b + 9] = (float)e.suspectedLock;
        lbls.push_back(e.name);
    }
    pthread_mutex_unlock(&g_esp_mtx);
    if (nums && env && env->GetArrayLength(nums) >= n * STRIDE) {
        env->SetFloatArrayRegion(nums, 0, n * STRIDE, rbuf);
    }
    if (names && env) {
        for (int i = 0; i < n; i++) {
            jstring js = env->NewStringUTF(lbls[i].c_str());
            env->SetObjectArrayElement(names, i, js);
            env->DeleteLocalRef(js);
        }
    }
    return (jint)n;
}
extern "C" JNIEXPORT jint JNICALL Java_com_gnsj_GnsjBridge_nativeGetSelfHp(JNIEnv*, jclass) {
    return (jint)g_scav_self_hp.load(std::memory_order_relaxed);
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeSelectScavTarget(JNIEnv*, jclass, jint netId) {
    if (netId <= 0 || netId > 1000000000) return;
    push_action(-((int)netId + 1000)); // 负数动作码不会与任何正数按钮/技能动作冲突
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeClearScavTarget(JNIEnv*, jclass) {
    push_action(-100);
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeOnlineRefresh(JNIEnv*, jclass) {
    // 任意线程调用安全：只压动作队列，由 Unity 主线程 EventSystem.Update 消费执行
    push_action(9006);
}

extern "C" JNIEXPORT jboolean JNICALL Java_com_gnsj_GnsjBridge_nativeBeautySupported(JNIEnv*, jclass) {
    return BEAUTY_GFX ? JNI_TRUE : JNI_FALSE;
}
extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetBeautyLabel(JNIEnv* env, jclass) {
#if HQ_RC1
    return env->NewStringUTF(MENU_ZH ? "写实光影: 开/关" : "4K GFX: ON/OFF");
#elif HQ_RC2
    return env->NewStringUTF(MENU_ZH ? "写实光影RC2: 开/关" : "HQ RC2 GFX: ON/OFF");
#else
    return env->NewStringUTF(MENU_ZH ? "光影美化: 开/关" : "Beauty GFX");
#endif
}
extern "C" JNIEXPORT jboolean JNICALL Java_com_gnsj_GnsjBridge_nativeGetBeautyGfxOn(JNIEnv*, jclass) {
    return g_beauty_gfx_on.load() ? JNI_TRUE : JNI_FALSE;
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeSetBeautyGfxInitial(JNIEnv*, jclass, jboolean on) {
    g_beauty_gfx_on.store(on == JNI_TRUE);
    s_beauty_gfx_need_apply.store(true);
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeToggleBeautyGfx(JNIEnv*, jclass) {
    bool cur = g_beauty_gfx_on.load();
    g_beauty_gfx_on.store(!cur);
    s_beauty_gfx_need_apply.store(true);
    if (BEAUTY_GFX) push_action(9007);
}extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetBtnTitle(JNIEnv* env, jclass) {
    const char* t = MENU_ZH ? "抹杀" : "SCAV KILL";
    return env->NewStringUTF(t);
}
extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetTargetLabel(JNIEnv* env, jclass) {
    std::string s = compute_target_label();
    return env->NewStringUTF(s.c_str());
}
extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetModeLabel(JNIEnv* env, jclass) {
    int sc = g_scav_scope.load();
    const char* s;
    if (MENU_ZH) s = (sc == 0) ? "范围:单体" : (sc == 1 ? "范围:敌全" : "范围:全人");
    else s = (sc == 0) ? "Mode:1" : (sc == 1 ? "Mode:Foes" : "Mode:All");
    return env->NewStringUTF(s);
}
extern "C" JNIEXPORT jint JNICALL Java_com_gnsj_GnsjBridge_nativeGetDevIdMode(JNIEnv*, jclass) {
#if MODE_SCAV
    return g_devid_mode.load();
#else
    if (!g_on[F_DEVID_FAKE].load()) return 0;
    return (g_int[S_DEVID_MODE].load() == 1) ? 2 : 1;
#endif
}
extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetCustomDevId(JNIEnv* env, jclass) {
#if MODE_SCAV
    pthread_mutex_lock(&g_devid_mtx);
    std::string s = g_devid_custom;
    pthread_mutex_unlock(&g_devid_mtx);
#else
    std::string s = get_gstr(T_DEVID_STR);
#endif
    return env->NewStringUTF(s.c_str());
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeSetDevIdConfig(JNIEnv* env, jclass, jint mode, jstring jstr) {
    std::string s;
    if (jstr) {
        const char* cs = env->GetStringUTFChars(jstr, nullptr);
        if (cs) { s = cs; env->ReleaseStringUTFChars(jstr, cs); }
    }
    set_devid_config((int)mode, s);
    logf("DevID config set via UI: mode=%d customLen=%zu", mode, s.size());
}
extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetDevRndLabel(JNIEnv* env, jclass) {
    bool rndOn = false;
#if MODE_SCAV
    rndOn = (g_devid_mode.load() == 1);
#else
    rndOn = g_on[F_DEVID_FAKE].load() && g_int[S_DEVID_MODE].load() != 1;
#endif
    const char* t = rndOn ? (MENU_ZH ? "随机假ID: 开" : "RndID: ON") : (MENU_ZH ? "随机假ID: 关" : "RndID: OFF");
    return env->NewStringUTF(t);
}
extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetDevCusLabel(JNIEnv* env, jclass) {
    bool cusOn = false;
#if MODE_SCAV
    cusOn = (g_devid_mode.load() == 2);
#else
    cusOn = g_on[F_DEVID_FAKE].load() && g_int[S_DEVID_MODE].load() == 1;
#endif
    const char* t = cusOn ? (MENU_ZH ? "自定义ID: 开" : "CusID: ON") : (MENU_ZH ? "自定义ID" : "Custom ID");
    return env->NewStringUTF(t);
}
extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetAutoLabel(JNIEnv* env, jclass) {
    bool a = g_scav_auto.load();
    const char* s;
    if (MENU_ZH) s = a ? "连击:开" : "连击:关";
    else s = a ? "Auto:ON" : "Auto:OFF";
    return env->NewStringUTF(s);
}

extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetBlastLabel(JNIEnv* env, jclass) {
    bool full = (g_scav_blast_mode.load() == 1);
    const char* s;
    if (MENU_ZH) s = full ? "模式:全程爆破" : "模式:智能推炸";
    else s = full ? "Mode:Blast" : "Mode:Smart";
    return env->NewStringUTF(s);
}
extern "C" JNIEXPORT jstring JNICALL Java_com_gnsj_GnsjBridge_nativeGetBoomNowLabel(JNIEnv* env, jclass) {
    bool running = g_scav_manual_boom_cnt.load(std::memory_order_relaxed) > 0;
    const char* s;
    if (MENU_ZH) s = running ? "推炸中(再点停)" : "推加炸";
    else s = running ? "BOOM(STOP)" : "BOOM PUSH";
    return env->NewStringUTF(s);
}
extern "C" JNIEXPORT jint JNICALL Java_com_gnsj_GnsjBridge_nativeGetBlastMode(JNIEnv*, jclass) {
    return (jint)g_scav_blast_mode.load();
}
extern "C" JNIEXPORT void JNICALL Java_com_gnsj_GnsjBridge_nativeSetBlastMode(JNIEnv*, jclass, jint m) {
    g_scav_blast_mode.store(m == 1 ? 1 : 0);
}
extern "C" JNIEXPORT jboolean JNICALL Java_com_gnsj_GnsjBridge_nativeIsManualBoomOn(JNIEnv*, jclass) {
    return g_scav_manual_boom_cnt.load(std::memory_order_relaxed) > 0 ? JNI_TRUE : JNI_FALSE;
}
extern "C" JNIEXPORT jint JNICALL Java_com_gnsj_GnsjBridge_nativeToggleBlastMode(JNIEnv*, jclass) {
    // 纯原子整数翻转，不触碰任何 Unity/IL2CPP 对象，UI 线程直接调用安全
    int nv = (g_scav_blast_mode.load() == 1) ? 0 : 1;
    g_scav_blast_mode.store(nv);
    return (jint)nv;
}

// ---------------- 线程：等 il2cpp 后挂 EventSystem.Update 引导 hook ----------------
static uintptr_t g_il2_phdr_base = 0;
static int find_il2cpp_phdr(struct dl_phdr_info* info, size_t, void*) {
    if (info->dlpi_name && strstr(info->dlpi_name, "libil2cpp.so")) {
        g_il2_phdr_base = (uintptr_t)info->dlpi_addr;
        return 1;
    }
    return 0;
}

static void* worker(void*) {
    g_stage = 1;
    logf("worker started (mode=%d menuZh=%d enableZh=%d)", MODE_SCAV, MENU_ZH, ENABLE_ZH);
    while (!g_il2_phdr_base) {
        dl_iterate_phdr(find_il2cpp_phdr, nullptr);
        if (!g_il2_phdr_base) usleep(10000);
    }
    logf("libil2cpp mapped at %p", (void*)g_il2_phdr_base);
    load_il2cpp_apis();

    // 钩住 il2cpp_init 以得知 il2cpp 初始化何时完成（比直接调用 domain_get 安全得多）
    void* initAddr = dlsym(RTLD_DEFAULT, "il2cpp_init");
    if (!initAddr) {
        void* h = dlopen("libil2cpp.so", RTLD_NOW | RTLD_NOLOAD);
        if (h) initAddr = dlsym(h, "il2cpp_init");
    }
    if (initAddr) {
        int hr = DobbyHook(initAddr, (void*)h_il2cpp_init_wrap, (void**)&o_il2cpp_init);
        logf("hook il2cpp_init at %p r=%d", initAddr, hr);
        if (hr != 0) o_il2cpp_init = nullptr;
    }

    // 严格等 il2cpp_init 完成（il2cpp_init hook 在 UnityPlayer 初始化前就装好了，必定能捕获；
    // 绝不盲目调 il2cpp_domain_get 提前探测导致未初始化崩溃）
    for (int i = 0; i < 1200 && !g_il2cpp_inited.load(); i++) usleep(100000); // 最长等 120s
    if (!g_il2cpp_inited.load()) logf("WARN il2cpp_init still not flagged after 120s, will retry loop safely");

    g_stage = 2;
    // 重试循环直到成功解析并挂上 EventSystem.Update（慢设备上元数据未就绪就等一等再来）
    for (int attempt = 0; attempt < 240; attempt++) {
        if (!g_il2cpp_inited.load() && attempt < 240) { usleep(500000); continue; }
        void* evCls = find_class("UnityEngine.EventSystems", "EventSystem");
        MRef evUp = evCls ? RM(evCls, "Update", 0) : MRef{};
        if (!evUp.ptr) {
            if (attempt % 10 == 0) logf("waiting EventSystem.Update (attempt %d)", attempt);
            usleep(500000);
            continue;
        }
        logf("EventSystem.Update ptr=%p mi=%p (attempt %d)", evUp.ptr, evUp.mi, attempt);
        int r = DobbyHook(evUp.ptr, (void*)h_EventSystemUpdate, (void**)&o_EventSystemUpdate);
        logf("DobbyHook EventSystem.Update r=%d", r);
        if (r == 0) break;
        usleep(500000);
    }
    return nullptr;
}

static void init_feature_defaults() {
    memset(g_on, 0, sizeof(g_on));
    memset(g_int, 0, sizeof(g_int));
    for (int i = 0; i < kMenuCount; i++) {
        const MenuRow& r = kMenu[i];
        if (r.id < 0) continue;
#if !MODE_SCAV
        if (r.type == CT_TOGGLE) g_on[r.id].store(r.defB != 0);
        else if (r.type == CT_SEEK) g_int[r.id].store(r.minV);
        else if (r.type == CT_SPINNER) g_int[r.id].store(0);
        else if (r.type == CT_INPUT) set_gstr(r.id, r.defStr ? r.defStr : "");
#endif
    }
}

#if !MODE_SCAV
static void restore_saved_prefs(JNIEnv* env) {
    if (!env) return;
    jclass atCls = env->FindClass("android/app/ActivityThread");
    if (!atCls || env->ExceptionCheck()) { env->ExceptionClear(); return; }
    jmethodID curApp = env->GetStaticMethodID(atCls, "currentApplication", "()Landroid/app/Application;");
    if (!curApp) { env->ExceptionClear(); env->DeleteLocalRef(atCls); return; }
    jobject ctx = env->CallStaticObjectMethod(atCls, curApp);
    env->DeleteLocalRef(atCls);
    if (!ctx || env->ExceptionCheck()) { env->ExceptionClear(); return; }

    jclass ctxCls = env->GetObjectClass(ctx);
    jmethodID getPkg = env->GetMethodID(ctxCls, "getPackageName", "()Ljava/lang/String;");
    jmethodID getSP = env->GetMethodID(ctxCls, "getSharedPreferences", "(Ljava/lang/String;I)Landroid/content/SharedPreferences;");
    jstring pkg = getPkg ? (jstring)env->CallObjectMethod(ctx, getPkg) : nullptr;
    if (!pkg || !getSP || env->ExceptionCheck()) {
        if (env->ExceptionCheck()) env->ExceptionClear();
        env->DeleteLocalRef(ctxCls); env->DeleteLocalRef(ctx); return;
    }
    const char* pk = env->GetStringUTFChars(pkg, nullptr);
    std::string prefName = std::string(pk ? pk : "") + "_preferences";
    if (pk) env->ReleaseStringUTFChars(pkg, pk);
    env->DeleteLocalRef(pkg);
    jstring jprefName = env->NewStringUTF(prefName.c_str());
    jobject sp = env->CallObjectMethod(ctx, getSP, jprefName, 0);
    env->DeleteLocalRef(jprefName);
    if (!sp || env->ExceptionCheck()) {
        if (env->ExceptionCheck()) env->ExceptionClear();
        env->DeleteLocalRef(ctxCls); env->DeleteLocalRef(ctx); return;
    }

    jclass spCls = env->GetObjectClass(sp);
    jmethodID mContains = env->GetMethodID(spCls, "contains", "(Ljava/lang/String;)Z");
    jmethodID mGetBool = env->GetMethodID(spCls, "getBoolean", "(Ljava/lang/String;Z)Z");
    jmethodID mGetInt = env->GetMethodID(spCls, "getInt", "(Ljava/lang/String;I)I");
    jmethodID mGetStr = env->GetMethodID(spCls, "getString", "(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;");
    if (!mContains || !mGetBool || !mGetInt || !mGetStr) {
        env->ExceptionClear();
        env->DeleteLocalRef(spCls); env->DeleteLocalRef(sp); env->DeleteLocalRef(ctxCls); env->DeleteLocalRef(ctx);
        return;
    }

    int restored = 0;
    for (int i = 0; i < kMenuCount; i++) {
        const MenuRow& r = kMenu[i];
        if (r.id < 0) continue;
        char kb[32]; snprintf(kb, sizeof(kb), "%d", r.id);
        jstring key = env->NewStringUTF(kb);
        jboolean has = env->CallBooleanMethod(sp, mContains, key);
        if (env->ExceptionCheck()) { env->ExceptionClear(); env->DeleteLocalRef(key); continue; }
        if (has == JNI_TRUE) {
            if (r.type == CT_TOGGLE && mGetBool) {
                jboolean v = env->CallBooleanMethod(sp, mGetBool, key, (jboolean)(r.defB != 0));
                g_on[r.id].store(v == JNI_TRUE);
                restored++;
            } else if (r.type == CT_SEEK && mGetInt) {
                jint v = env->CallIntMethod(sp, mGetInt, key, r.minV);
                if (v < r.minV) v = r.minV;
                if (v > r.maxV) v = r.maxV;
                g_int[r.id].store(v);
                restored++;
            } else if (r.type == CT_SPINNER && mGetInt) {
                jint v = env->CallIntMethod(sp, mGetInt, key, 0);
                if (v < 0) v = 0;
                g_int[r.id].store(v);
                restored++;
            } else if (r.type == CT_INPUT && mGetStr) {
                jstring jv = (jstring)env->CallObjectMethod(sp, mGetStr, key, nullptr);
                if (jv) {
                    const char* c = env->GetStringUTFChars(jv, nullptr);
                    if (c) { set_gstr(r.id, c); env->ReleaseStringUTFChars(jv, c); restored++; }
                    env->DeleteLocalRef(jv);
                }
            }
        }
        if (env->ExceptionCheck()) env->ExceptionClear();
        env->DeleteLocalRef(key);
    }
    // 默认值写入 SharedPreferences（仅补缺，绝不覆盖用户已保存的选择）：
    // 防止菜单壳 loadPrefInt 在无 key 时读到 0 而界面又显示 min 的不一致，同时保证 InputText 显示默认字符串
    jclass edCls = env->FindClass("android/content/SharedPreferences$Editor");
    jmethodID mEdit = spCls ? env->GetMethodID(spCls, "edit", "()Landroid/content/SharedPreferences$Editor;") : nullptr;
    jobject ed = (mEdit && !env->ExceptionCheck()) ? env->CallObjectMethod(sp, mEdit) : nullptr;
    int seeded = 0;
    if (ed && edCls && mContains) {
        jmethodID mPutB = env->GetMethodID(edCls, "putBoolean", "(Ljava/lang/String;Z)Landroid/content/SharedPreferences$Editor;");
        jmethodID mPutI = env->GetMethodID(edCls, "putInt", "(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;");
        jmethodID mPutS = env->GetMethodID(edCls, "putString", "(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;");
        jmethodID mApply = env->GetMethodID(edCls, "apply", "()V");
        if (!mPutB || !mPutI || !mPutS || !mApply) { if (env->ExceptionCheck()) env->ExceptionClear(); }
        else {
            for (int i = 0; i < kMenuCount; i++) {
                const MenuRow& r = kMenu[i];
                if (r.id < 0) continue;
                char kb3[32]; snprintf(kb3, sizeof(kb3), "%d", r.id);
                jstring kk = env->NewStringUTF(kb3);
                jboolean has = env->CallBooleanMethod(sp, mContains, kk);
                if (has != JNI_TRUE && !env->ExceptionCheck()) {
                    if (r.type == CT_TOGGLE) env->CallObjectMethod(ed, mPutB, kk, (jboolean)(r.defB != 0));
                    else if (r.type == CT_SEEK) env->CallObjectMethod(ed, mPutI, kk, (jint)r.minV);
                    else if (r.type == CT_SPINNER) env->CallObjectMethod(ed, mPutI, kk, (jint)0);
                    else if (r.type == CT_INPUT) {
                        jstring defS = env->NewStringUTF(r.defStr ? r.defStr : "");
                        env->CallObjectMethod(ed, mPutS, kk, defS);
                        env->DeleteLocalRef(defS);
                    } else { env->DeleteLocalRef(kk); continue; }
                    seeded++;
                }
                if (env->ExceptionCheck()) env->ExceptionClear();
                env->DeleteLocalRef(kk);
            }
            // 一次性迁移标记：仅 v1.0.3 及更早版本升级首次运行时清理旧默认开启的移动开关；v1.0.4+ 用户选择不动
            jstring migKey = env->NewStringUTF("gnsj_mig_v104_done");
            jboolean migDone = env->CallBooleanMethod(sp, mContains, migKey);
            if (migDone != JNI_TRUE) {
                const int migOff[] = {F_SPEED, F_SLIDE, F_INFJUMP, F_WALLCLIP, F_MODELCLIP, F_FLY, F_LOWG, F_VEHFLY, F_AIRRES, F_SKIPDEPLOY, F_SINK, F_CUSTRES};
                for (int mid : migOff) {
                    g_on[mid].store(false);
                    char kb2[32]; snprintf(kb2, sizeof(kb2), "%d", mid);
                    jstring kk2 = env->NewStringUTF(kb2);
                    env->CallObjectMethod(ed, mPutB, kk2, (jboolean)JNI_FALSE);
                    env->DeleteLocalRef(kk2);
                }
                env->CallObjectMethod(ed, mPutB, migKey, (jboolean)JNI_TRUE);
                logf("First-run migration: reset legacy default-ON movement toggles OFF in SharedPreferences (future user choices persist)");
            }
            env->CallVoidMethod(ed, mApply);
            if (env->ExceptionCheck()) env->ExceptionClear();
            env->DeleteLocalRef(migKey);
        }
        env->DeleteLocalRef(ed);
        env->DeleteLocalRef(edCls);
        if (env->ExceptionCheck()) env->ExceptionClear();
    } else {
        if (env->ExceptionCheck()) env->ExceptionClear();
    }
    logf("restore_saved_prefs: restored %d saved user preferences, seeded %d missing defaults into SharedPreferences", restored, seeded);
    env->DeleteLocalRef(spCls); env->DeleteLocalRef(sp); env->DeleteLocalRef(ctxCls); env->DeleteLocalRef(ctx);
}
#endif

extern "C" JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* vm, void*) {
    JNIEnv* env = nullptr;
    if (vm->GetEnv((void**)&env, JNI_VERSION_1_6) != JNI_OK) return JNI_ERR;

    // 读取进程包名用于日志路径
    char cmdline[128] = {0};
    int fd = open("/proc/self/cmdline", O_RDONLY);
    if (fd >= 0) { ssize_t n = read(fd, cmdline, sizeof(cmdline) - 1); close(fd); if (n > 0) cmdline[n] = 0; }
    char* colon = strchr(cmdline, ':'); if (colon) *colon = 0;
    init_log_path(cmdline);
    install_sig_handlers();

    // 默认值初始化（严格与菜单表一致），随后从 SharedPreferences 恢复用户已保存的选择
    memset(g_on, 0, sizeof(g_on));
    memset(g_int, 0, sizeof(g_int));
    memset(g_str, 0, sizeof(g_str));
    init_feature_defaults();
#if !MODE_SCAV
    restore_saved_prefs(env);
#endif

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
        env->DeleteLocalRef(menu);
    } else {
        logf("WARN uk/lgl/Menu not found (expected in scav mode)");
        env->ExceptionClear();
    }

    jclass pref = env->FindClass("uk/lgl/Preferences");
    if (pref) {
        static const JNINativeMethod pm[] = {
            {"Changes", "(Landroid/content/Context;ILjava/lang/String;IJZLjava/lang/String;)V", (void*)Java_uk_lgl_Preferences_Changes},
        };
        env->RegisterNatives(pref, pm, 1);
        env->DeleteLocalRef(pref);
    } else {
        env->ExceptionClear();
    }

    pthread_t th;
    pthread_create(&th, nullptr, worker, nullptr);
    pthread_detach(th);
    logf("JNI_OnLoad done");
    return JNI_VERSION_1_6;
}