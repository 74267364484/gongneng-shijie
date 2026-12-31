#define TEST_HARNESS 1
#include "../cpp/gongneng.cpp"


#include <ucontext.h>
#include <signal.h>
static uintptr_t g_exe_base = 0;
static void crash_rep(int sig, siginfo_t* info, void* u) {
    ucontext_t* uc = (ucontext_t*)u;
    fprintf(stderr, "CRASH sig=%d addr=%p pc=%p base=%p off=0x%llx\n", sig, info->si_addr, (void*)uc->uc_mcontext.pc, (void*)g_exe_base, (unsigned long long)(uc->uc_mcontext.pc - g_exe_base));
    _exit(99);
}

static int passes = 0, fails = 0;
static uint32_t (*test_gch_new)(void*, bool) = nullptr;
static void* mkpstr(const char* s) {
    void* str = p_str_new(s);
    if (test_gch_new) test_gch_new(str, true);
    return str;
}
#define CHECK(cond, msg) do { if (cond) { printf("PASS: %s\n", msg); passes++; } else { printf("FAIL: %s\n", msg); fails++; } fflush(stdout); } while(0)

static void* (*real_obj_new)(void*);
static void (*real_field_static_set)(void*, void*);

static unsigned char pool[128][0x1000] __attribute__((aligned(16)));
static int pool_i = 0;
static void* alloc_mock() { void* p = pool[pool_i++ % 128]; memset(p, 0, 0x1000); return p; }

struct MockPos { void* obj; Vec3 pos; };
static MockPos mock_positions[128]; static int nMockPos = 0;
static void set_mock_pos(void* o, Vec3 p) {
    for (int i=0;i<nMockPos;i++) if (mock_positions[i].obj==o) { mock_positions[i].pos=p; return; }
    if (nMockPos < 128) mock_positions[nMockPos++] = {o, p};
}
static Vec3 get_mock_pos(void* o) {
    for (int i=0;i<nMockPos;i++) if (mock_positions[i].obj==o) return mock_positions[i].pos;
    return {0,0,0};
}
static std::unordered_map<void*, std::string> mock_names;

// fake Unity methods
static void* fake_comp_tr(void* comp, const void*) { return comp; }
static void* fake_comp_go(void* comp, const void*) { return comp; }
static void* fake_obj_name(void* obj, const void*) {
    auto it = mock_names.find(obj);
    return p_str_new((it == mock_names.end()) ? "MockObj" : it->second.c_str());
}
static Vec3 fake_tr_getpos(void* tr, const void*) { return get_mock_pos(tr); }
static void fake_tr_setpos(void* tr, Vec3 p, const void*) { set_mock_pos(tr, p); }
static Vec3 fake_tr_fwd(void* tr, const void*) { return {0,0,1}; }
static Vec3 fake_tr_right(void* tr, const void*) { return {1,0,0}; }
static float g_camFovSeen = 0;
static void fake_cam_setfov(void* cam, float v, const void*) { g_camFovSeen = v; }
static Vec3 fake_cam_w2s(void* cam, Vec3 world, const void*) {
    (void)cam;
    // world (0,0,0) -> screen center (540, 1170) => y up convert in build_esp_snapshot
    float sx = world.x * 5.0f + 540.0f;
    float syUnity = world.y * 5.0f + 1170.0f;
    return {sx, syUnity, world.z > -500.0f ? 10.0f : -10.0f};
}
static void* fake_bone_null(void* anim, int b, const void*) { return nullptr; }

static void* (*s_get_local)(const void*) = nullptr;
static void* fake_get_local_fn(const void*) { extern void* g_local_mock_ptr; return g_local_mock_ptr; }
void* g_local_mock_ptr = nullptr;
void* g_pE1_ptr = nullptr;

static Vec3 fake_rb_getvel(void* rb, const void*) { return rf<Vec3>(rb, 0x800); }
static void fake_rb_setvel(void* rb, Vec3 v, const void*) { wf<Vec3>(rb, 0x800, v); }
static void fake_rb_setgrav(void* rb, bool g, const void*) { wf<uint8_t>(rb, 0x900, g ? 1 : 0); }

// fake original trampolines
static int g_called_oUpdate=0, g_called_oCKL=0, g_called_oReload=0, g_called_oCmdDmg=0, g_called_oCBShoot=0;
static void fake_o_PC_Update(void*, const void*) { g_called_oUpdate++; }
static void fake_o_CKL(void*, void*, void*, void*, int, int, int, int, uint32_t, const void*) { g_called_oCKL++; }
static void fake_o_W_Update(void*, const void*) {}
static void fake_o_W_Reload(void*, const void*) { g_called_oReload++; }
static void fake_o_CheckEmpty(void*, const void*) {}
static Vec3 g_last_fire_dir;
static void fake_o_W_FireBullet(void* self, Vec3 dir, const void*) { g_last_fire_dir = dir; }
static void fake_o_PCB_UpdateCombat(void*, const void*) {}
static bool fake_o_IsGrounded(void*, const void*) { return false; }
static bool fake_o_SafeToDeploy(void*, Vec3, const void*) { return false; }
static void fake_o_PCB_CmdShoot(void*, uint8_t, Vec3 dir, const void*) { g_last_fire_dir = dir; }
static void fake_o_PCB_Grenade(void* self, const void*) { g_called_oCBShoot++; }
static float g_seen_speed = -1;
static void fake_o_PC_Movement(void* self, const void* m) { g_seen_speed = rf<float>(self, 0); /* replaced below via global offset */ }
static int g_speed_off_for_test = 0;
static void fake_o_PC_Movement2(void* self, const void*) { g_seen_speed = *(float*)((char*)self + g_speed_off_for_test); }

struct CmdRec { uint8_t t; uint32_t target; std::string data; int cnt; };
static std::vector<CmdRec> g_cmds;
static void fake_o_CmdDamage(void* self, uint8_t t, uint8_t wid, uint8_t d, uint32_t target, uint8_t isnpc, void* data, const void*) {
    g_called_oCmdDmg++;
    g_cmds.push_back({t, target, u16_to_utf8(data, 8192), (int)d});
}

static void* create_real_dict_from_field(void* ownerCls, const char* fname) {
    void* fld = find_field_up(ownerCls, fname);
    void* dc = p_cls_from_type(p_fld_type(fld));
    void* dict = real_obj_new(dc);
    MRef ctor = RM(dc, ".ctor", 0); void* ex = nullptr;
    p_rt_invoke(ctor.mi, dict, nullptr, &ex);
    real_field_static_set(fld, &dict);
    return dict;
}
static void dict_put(void* dict, const char* key, void* val) {
    MRef si = RM(dict, "set_Item", 1); // instance -> cls from obj header not needed, pass set_Item from class
    (void)si;
}

int main(int argc, char** argv) {
    setbuf(stdout, NULL); setbuf(stderr, NULL);
    FILE* f = fopen("/proc/self/maps", "r");
    char ln[256]; while (f && fgets(ln, sizeof(ln), f)) { if (strstr(ln, "test_core")) { g_exe_base = strtoull(ln, 0, 16); break; } }
    if (f) fclose(f);
    struct sigaction sa; memset(&sa,0,sizeof(sa)); sa.sa_sigaction=crash_rep; sa.sa_flags=SA_SIGINFO;
    sigaction(SIGSEGV,&sa,nullptr); sigaction(SIGBUS,&sa,nullptr); sigaction(SIGABRT,&sa,nullptr);
    fprintf(stderr, "maps base=%p\n", (void*)g_exe_base);
    void* h = dlopen(argv[1], RTLD_NOW | RTLD_GLOBAL);
    mkdir("/tmp/ildata3", 0777); mkdir("/tmp/ildata3/Metadata", 0777);
    int in=open(argv[2], O_RDONLY), out=open("/tmp/ildata3/Metadata/global-metadata.dat", O_WRONLY|O_CREAT|O_TRUNC, 0666);
    char buf[65536]; ssize_t n; while((n=read(in,buf,sizeof(buf)))>0) write(out,buf,n); close(in); close(out);
    void (*set_cfg)(const char*) = (void(*)(const char*))dlsym(h,"il2cpp_set_config_dir");
    void (*set_data)(const char*) = (void(*)(const char*))dlsym(h,"il2cpp_set_data_dir");
    set_cfg("/tmp/ildata3"); set_data("/tmp/ildata3");
    int (*init_fn)(const char*) = (int(*)(const char*))dlsym(h, "il2cpp_init");
    int r = init_fn("Polyfield");
    printf("il2cpp_init=%d\n", r);
    if (r != 1) { printf("ABORT init failed\n"); return 2; }

    fprintf(stderr, "before load apis\n");
    load_il2cpp_apis();
    fprintf(stderr, "after load apis\n");
    g_il2cpp_inited.store(true);
    Dl_info di; dladdr((void*)p_str_new, &di); g_il2_base = (uintptr_t)di.dli_fbase; g_il2_end = g_il2_base + 0x4000000;

    void* dom = p_dom_get(); size_t cnt=0; void** asms = p_dom_asms(dom, &cnt);
    for (size_t i=0;i<cnt;i++) { void* img=p_asm_img(asms[i]); if(!img) continue; const char* nm=p_img_name(img); if(nm&&strstr(nm,"Assembly-CSharp")) { g_ac_img=img; break; } }
    real_obj_new = (void*(*)(void*))dlsym(h, "il2cpp_object_new");
    real_field_static_set = (void(*)(void*,void*))dlsym(h, "il2cpp_field_static_set_value");

    init_feature_defaults();

    fprintf(stderr, "before do_main_init\n");
    test_gch_new = (uint32_t(*)(void*,bool))dlsym(h, "il2cpp_gchandle_new");
    do_main_init(nullptr);
    fprintf(stderr, "after do_main_init\n");
    printf("g_hook_ok=%d g_hook_fail=%d g_core_ready=%d\n", g_hook_ok, g_hook_fail, (int)g_core_ready.load());
    CHECK(g_hook_fail == 0, "All expected Dobby hooks installed on real libil2cpp with 0 failures");
#if MODE_SCAV
    CHECK(g_hook_ok == (ENABLE_ZH ? 1 : 0), "Pure Scav: ZERO gameplay Dobby hooks installed (only optional Text.set_text)");
    bool anyDefOn = false; for (int i=0;i<6000;i++) if (g_on[i].load()) anyDefOn = true;
    CHECK(!anyDefOn, "Pure Scav: every cheat toggle g_on is false by default");
#else
    CHECK(g_hook_ok >= (ENABLE_ZH ? 24 : 23), "Menu build: all gameplay hooks installed");
#endif

    int missingOff = 0;
    int offs[] = {O_pc_health,O_pc_hcCd,O_pc_dead,O_pc_deploy,O_pc_respT,O_pc_speed,O_pc_gnd,O_pc_inX,O_pc_inY,O_pc_rigid,O_pc_shake,O_pc_fov,O_pc_lcam,O_pc_team,O_pc_pid,O_pc_cpos,O_pc_pcb,O_pc_pv,O_pc_hud,O_pc_cg,O_pc_bfired,O_pc_gthrown,O_pc_rdone,O_pc_krate,O_pc_drate,O_pc_erate,O_pc_nrate,O_pc_pw,O_pc_tkw,O_pc_vkicked,O_gm_gray,O_gm_blur,O_pcb_pc,O_pcb_kick,O_pcb_sway,O_pcb_rs,O_pcb_acc,O_pcb_inv,O_w_dmg,O_w_rng,O_w_spr,O_w_mag,O_w_aimfov,O_w_oh,O_w_ohb,O_w_isrl,O_w_cd,O_w_magsz,O_w_clipsz,O_w_ammo,O_w_magcnt,O_w_pl,O_w_fp,O_w_cls,O_g_dmg,O_g_rng,O_g_mag,O_g_aimfov,O_g_isrl,O_g_cd,O_g_ammo,O_g_magcnt,O_g_pl,O_g_fp,O_g_cls,O_ii_type,O_ii_w,O_ii_amt,O_npc_hp,O_npc_dead,O_npc_team,O_npc_cg,O_veh_hp,O_veh_lap,O_pv_cv,O_pv_cvid,O_pv_cvs,O_pv_pc,O_pv_rep,O_pv_rst,O_pv_rrt,O_pv_sgv,O_pv_sgs,O_pv_sgt,O_b_dmg,O_b_rng,O_b_td,O_b_pl,O_cg_head,O_cg_chest,O_cg_anim,O_hud_supp,O_hud_vig,O_pcb_isrl,O_pcb_invtype};
    for (int x : offs) if (x < 0) missingOff++;
    CHECK(missingOff == 0, "Every required field offset resolved (missing==0)");

    MRef mrefs[] = {M_get_Local, M_pc_SetColliders, M_comp_tr, M_comp_go, M_obj_name, M_tr_getpos, M_tr_setpos, M_tr_fwd, M_tr_right, M_rb_getvel, M_rb_setvel, M_rb_setgrav, M_cam_w2s, M_cam_main, M_cam_setfov, M_anim_bone, M_pcb_Grenade, M_pcb_Shoot, M_pcb_PickUp, M_pcb_SelInv, M_pcb_CreateW, M_nb_netid, M_gm_getinst, M_mm_getinst, M_gm_SpawnVeh, M_mm_SpawnObj, M_mm_LoadMap, M_pc_CmdDmg, M_pc_CmdTeam, M_pc_CmdClass, M_pv_GetInOut, M_pv_CmdSyncTr, M_pv_CmdVehShoot, M_veh_LocalShoot, M_veh_GetRb, M_veh_Repair, M_pm_GetById, M_nm_GetById, M_res_findall, M_res_getbuiltin, M_font_dyn, M_text_setfont, M_text_getfont, M_text_gettext};
    int badM = 0; for (auto& m : mrefs) if (!m.ptr) badM++;
    CHECK(badM == 0, "Every required method pointer resolved (missing==0)");

    // swap to mock functions
    M_comp_tr.ptr = (void*)fake_comp_tr; M_comp_go.ptr = (void*)fake_comp_go; M_obj_name.ptr = (void*)fake_obj_name;
    M_tr_getpos.ptr = (void*)fake_tr_getpos; M_tr_setpos.ptr = (void*)fake_tr_setpos;
    M_tr_fwd.ptr = (void*)fake_tr_fwd; M_tr_right.ptr = (void*)fake_tr_right;
    M_rb_getvel.ptr = (void*)fake_rb_getvel; M_rb_setvel.ptr = (void*)fake_rb_setvel; M_rb_setgrav.ptr = (void*)fake_rb_setgrav;
    M_cam_w2s.ptr = (void*)fake_cam_w2s; M_cam_setfov.ptr = (void*)fake_cam_setfov; M_anim_bone.ptr = (void*)fake_bone_null;
    M_get_Local.ptr = (void*)fake_get_local_fn;
    struct FakeNetId { static uint32_t get(void* o, const void*) { return (uint32_t)rf<uint32_t>(o, 0x700); } };
    M_nb_netid.ptr = (void*)&FakeNetId::get;

    o_PC_Update = fake_o_PC_Update; o_CKL = fake_o_CKL; o_W_Update = fake_o_W_Update; o_W_Reload = fake_o_W_Reload;
    o_W_CheckEmpty = fake_o_CheckEmpty; o_W_FireBullet = fake_o_W_FireBullet; o_PCB_UpdateCombat = fake_o_PCB_UpdateCombat;
    o_PC_IsGrounded = fake_o_IsGrounded; o_PC_SafeToDeploy = fake_o_SafeToDeploy; o_CmdDamage = fake_o_CmdDamage;
    o_PCB_CmdShoot = fake_o_PCB_CmdShoot;
    g_speed_off_for_test = O_pc_speed;
    o_PC_Movement = fake_o_PC_Movement2;
    M_pc_SetColliders.ptr = (void*)fake_o_IsGrounded; // not used to check - avoid real call (void return, harmless)
    // give SetPlayerColliders a proper no-op void fn
    auto fakeSetCol = [](void*, bool, const void*){};
    // C++ non-capturing lambda converts to fn pointer
    M_pc_SetColliders.ptr = (void*)(void(*)(void*,bool,const void*))fakeSetCol;

    // mock world setup
    g_local_mock_ptr = alloc_mock();
    void* me = g_local_mock_ptr;
    void* pAlly = alloc_mock(); void* pE1 = alloc_mock(); void* pE2 = alloc_mock();
    set_mock_pos(me, {0,0,0}); set_mock_pos(pAlly, {10,0,10}); set_mock_pos(pE1, {5,0,40}); set_mock_pos(pE2, {-30,0,20});
    void* camM = alloc_mock(); wf<void*>(me, O_pc_lcam, camM); set_mock_pos(camM, {0,1.6f,0});
    mock_names[me] = "MeObj"; mock_names[pAlly] = "AllyObj"; mock_names[pE1] = "EnemyOneObj"; mock_names[pE2] = "EnemyTwoObj";
    void* sRed = p_str_new("Red"), *sBlue = p_str_new("Blue");
    wf<void*>(me, O_pc_team, sRed); wf<void*>(pAlly, O_pc_team, sRed);
    wf<void*>(pE1, O_pc_team, sBlue); wf<void*>(pE2, O_pc_team, sBlue);
    wf<void*>(me, O_pc_pid, mkpstr("MyNick")); wf<void*>(pAlly, O_pc_pid, mkpstr("AllyNick"));
    wf<void*>(pE1, O_pc_pid, mkpstr("EnemyNick1"));
    wf<uint32_t>(me, 0x700, 1001); wf<uint32_t>(pAlly, 0x700, 1002); wf<uint32_t>(pE1, 0x700, 1003); wf<uint32_t>(pE2, 0x700, 1004);
    wf<int>(me, O_pc_health, 100); wf<int>(pAlly, O_pc_health, 80); wf<int>(pE1, O_pc_health, 100); wf<int>(pE2, O_pc_health, 100);

    // real Dictionary<string, PlayerControl>
    void* realDict = static_obj(c_pm, "players");
    void* dcls = p_cls_from_type(p_fld_type(find_field_up(c_pm, "players")));
    MRef setItem = RM(dcls, "set_Item", 2);
    void* ex = nullptr;
    auto putp = [&](const char* k, void* v){ void* a[2]={p_str_new(k), v}; ex=nullptr; p_rt_invoke(setItem.mi, realDict, a, &ex); };
    putp("k1", me); putp("k2", pAlly); putp("k3", pE1); putp("k4", pE2);
    void* npcDict = static_obj(c_nm, "npcs");
    void* vehDict = static_obj(c_vm, "vehicles");
    fprintf(stderr, "dicts players=%p npcs=%p vehs=%p\n", realDict, npcDict, vehDict);
    // mock GameManager.get_Instance
    static unsigned char gmMockBuf[0x1000] __attribute__((aligned(16)));
    struct FakeGM { static void* get(const void*) { return (void*)gmMockBuf; } };
    M_gm_getinst.ptr = (void*)&FakeGM::get;

    void* wMock = nullptr;
    // mock vehicle methods so per-frame vehicle branch doesn't call real C# on mock vehicles
    struct FakeVeh { static void rep(void*, int, const void*){} static void* getrb(void*, const void*) { return nullptr; } static void shoot(void*, int, const void*){} };
    M_veh_Repair.ptr = (void*)&FakeVeh::rep; M_veh_GetRb.ptr = (void*)&FakeVeh::getrb; M_veh_LocalShoot.ptr = (void*)&FakeVeh::shoot;
    M_pv_CmdVehShoot.ptr = (void*)&FakeVeh::shoot;
    // === Tests ===
printf("STEP 1\n"); fflush(stdout);
try {

    // 1. God mode & deploy
    g_on[F_GOD].store(true); g_on[F_SKIPDEPLOY].store(true); g_on[F_ANTIKICK].store(false); g_on[F_FASTHEAL].store(false);
    wf<int>(me, O_pc_health, 12);
    g_called_oUpdate = 0;
    h_PC_Update(me, nullptr);
    CHECK(rf<int>(me, O_pc_health) == 100 && g_called_oUpdate == 1, "God mode sets health=100 in Update and calls original");

    g_called_oCKL = 0;
    h_CKL(nullptr, nullptr, me, nullptr, 5, 0, 99999, 0, 0, nullptr);
    CHECK(g_called_oCKL == 0, "CKL blocks damage to local player under God mode");
    h_CKL(nullptr, nullptr, pE1, nullptr, 5, 0, 99999, 0, 0, nullptr);
    CHECK(g_called_oCKL == 1, "CKL allows damage to enemy");

    void* pvMock = alloc_mock(); void* vehMock = alloc_mock();
    wf<void*>(me, O_pc_pv, pvMock); wf<void*>(pvMock, O_pv_cv, vehMock); wf<uint32_t>(pvMock, O_pv_cvid, 777);
    g_on[F_VEHGOD].store(true);
    h_CKL(nullptr, nullptr, nullptr, nullptr, 5, 0, 50, 0, 777, nullptr);
    h_CKL(nullptr, nullptr, nullptr, nullptr, 5, 0, 50, 0, 888, nullptr);
    CHECK(g_called_oCKL == 2, "Vehicle god mode skips own vehicle 777, allows 888");


} catch (...) { printf("EXC caught in block 1\n"); }
printf("STEP 2\n"); fflush(stdout);
try {

    // 2. Weapon stats & restore
    wMock = alloc_mock();
    wf<void*>(wMock, O_w_pl, me); wf<int>(wMock, O_w_dmg, 25); wf<int>(wMock, O_w_rng, 300);
    wf<int>(wMock, O_w_aimfov, 20); wf<float>(wMock, O_w_mag, 3.0f); wf<int>(wMock, O_w_ammo, 2); wf<float>(wMock, O_w_spr, 0.35f); wf<float>(wMock, O_w_oh, 60.0f);
    g_on[F_INFAMMO].store(true); g_on[F_NOSPREAD].store(true); g_on[F_NOOVERHEAT].store(true);
    g_on[F_ONEHIT].store(false); g_on[F_DMGMUL].store(true); g_int[S_DMGMUL].store(200);
    g_on[F_NODIST].store(true); g_on[F_NOSCOPETUNNEL].store(true);
    h_W_Update(wMock, nullptr);
    CHECK(rf<int>(wMock, O_w_ammo) == 999 && rf<float>(wMock, O_w_oh) == 0.0f && rf<float>(wMock, O_w_spr) == 0.0f, "Infinite ammo / no overheat / no spread on weapon");
    CHECK(rf<int>(wMock, O_w_dmg) == 50 && rf<int>(wMock, O_w_rng) == 999999 && rf<int>(wMock, O_w_aimfov) == 60, "Damage x2 (50), range 999999, aimFOV 60");
    g_on[F_DMGMUL].store(false); g_on[F_NOSPREAD].store(false); g_on[F_NODIST].store(false); g_on[F_NOSCOPETUNNEL].store(false); g_on[F_INFAMMO].store(false); g_on[F_NOOVERHEAT].store(false);
    h_W_Update(wMock, nullptr);
    CHECK(rf<int>(wMock, O_w_dmg) == 25 && rf<int>(wMock, O_w_rng) == 300 && fabsf(rf<float>(wMock, O_w_spr)-0.35f)<0.001f && rf<int>(wMock, O_w_aimfov) == 20, "Weapon stats restored when toggles off");

    g_on[F_NORELOAD].store(true); g_called_oReload = 0; wf<int>(wMock, O_w_ammo, 0);
    h_W_Reload(wMock, nullptr);
    CHECK(g_called_oReload == 0 && rf<int>(wMock, O_w_ammo) == 999, "No reload skips WeaponReload and refills ammo");


} catch (...) { printf("EXC caught in block 2\n"); }
printf("STEP 3\n"); fflush(stdout);
try {

    // 3. Jump / SafeToDeploy
    g_on[F_INFJUMP].store(true); g_on[F_SKIPDEPLOY].store(true);
    CHECK(h_PC_IsGrounded(me, nullptr) && h_PC_SafeToDeploy(me, {0,0,0}, nullptr), "Infinite jump & skip deploy bool hooks work");


} catch (...) { printf("EXC caught in block 3\n"); }
printf("STEP 4\n"); fflush(stdout);
try {

    // 4. Speed movement restore
    *(float*)((char*)me + O_pc_speed) = 5.0f;
    g_on[F_SPEED].store(true); g_on[F_SLOW].store(false); g_int[S_SPEED].store(200); // 2x
    g_seen_speed = -1;
    h_PC_Movement(me, nullptr);
    CHECK(fabsf(g_seen_speed - 10.0f) < 0.01f && fabsf(*(float*)((char*)me + O_pc_speed) - 5.0f) < 0.01f, "Speed boost gives 2x to Movement and restores after");


} catch (...) { printf("EXC caught in block 4\n"); }
printf("STEP 5\n"); fflush(stdout);
try {

    // 5. Mass kill packet (AoE): only enemies + NPC(0) no allies, target arg = 0, dmgType = 5
    g_cmds.clear(); g_on[F_AOE_NPC].store(false); g_on[F_AOE_VEH].store(false);
    do_mass_kill(false);
    CHECK(g_cmds.size() == 1 && g_cmds[0].t == 5 && g_cmds[0].target == 0, "Mass kill sends one dmgType=5 broadcast with target=0");
    std::string d0 = g_cmds.empty() ? "" : g_cmds[0].data;
    bool hasE1 = d0.find("EnemyOneObj:99999") != std::string::npos;
    bool hasE2 = d0.find("EnemyTwoObj:99999") != std::string::npos;
    bool hasAlly = d0.find("AllyObj:") != std::string::npos;
    bool hasMe = d0.find("MeObj:") != std::string::npos;
    CHECK(hasE1 && hasE2 && !hasAlly && !hasMe, "Mass kill _data contains enemy names only, excludes allies and self");


} catch (...) { printf("EXC caught in block 5\n"); }
printf("STEP 6\n"); fflush(stdout);
try {

    // 6. Silent aim bullet dir points toward target head (enemy at (5, y, 40))
    g_on[F_SILENTAIM].store(true); g_on[F_AIMHEAD].store(true); g_on[F_AIMNPC].store(false);
    g_int[S_AIMFOV].store(500);
    g_last_fire_dir = {0,0,0};
    try {
        printf("substep 6a before FireBullet\n");
        h_W_FireBullet(wMock, {0,0,1}, nullptr);
        printf("substep 6a after FireBullet\n");
    } catch (...) { printf("EXC in 6a FireBullet\n"); }
    // target head approx (5, 1.5, 40), firePoint not set -> origin from cam (0,1.6,0) or self (fallback): check z component large positive and x component positive
    CHECK(g_last_fire_dir.z > 0.8f && g_last_fire_dir.x > 0.01f && fabsf(vlen(g_last_fire_dir) - 1.0f) < 0.01f, "Silent aim FireBullet rewrites normalized direction toward enemy");
    // local weapon check: other player's weapon must NOT be redirected
    void* wOther = alloc_mock(); wf<void*>(wOther, O_w_pl, pAlly);
    g_last_fire_dir = {9,9,9}; // mark
    // use h_PCB_CmdShoot with non-local pcb
    void* otherPcb = alloc_mock(); wf<void*>(otherPcb, O_pcb_pc, pAlly);
    try { h_PCB_CmdShoot(otherPcb, 0, {0, 1, 0}, nullptr); } catch (...) { printf("EXC in 6b CmdShoot\n"); }
    CHECK(fabsf(g_last_fire_dir.y - 1.0f) < 0.001f, "CmdShoot silent aim does not modify other player's shoot call");


} catch (...) { printf("EXC caught in block 6\n"); }
printf("STEP 7\n"); fflush(stdout);
try {

    // Silent aim h_CmdDamage finisher test: fake GetPlayerById returns pE1
    struct FakeGetP { static void* get(uint32_t id, const void*) { extern void* g_pE1_ptr; return (void*)g_pE1_ptr; } };
    extern void* g_pE1_ptr;
    g_pE1_ptr = pE1;
    M_pm_GetById.ptr = (void*)&FakeGetP::get;
    void* nmFnNull = (void*)0; (void)nmFnNull;
    M_nm_GetById.ptr = nullptr; // avoid real GetNpcById
    o_CmdDamage = fake_o_CmdDamage;
    g_cmds.clear();
    g_on[F_ONEHIT].store(true); g_on[F_DMGMUL].store(false);
    // set netId on me and pE1 via fake netid
    h_CmdDamage(me, 1, 2, 20, 555, 0, nullptr, nullptr);
    CHECK(g_cmds.size() == 2 && g_cmds[0].cnt == 255, "h_CmdDamage one-hit rewrites bullet damage byte to 255");
    bool finisher = false; for (auto& c : g_cmds) if (c.t == 5 && c.data.find("EnemyOneObj:9999") != std::string::npos) finisher = true;
    CHECK(finisher, "h_CmdDamage one-hit sends dmgType=5 finisher packet at target");


} catch (...) { printf("EXC caught in block 7\n"); }
printf("STEP 8\n"); fflush(stdout);
try {

    // 7. Teleport action via queue/button
    set_gstr(T_TPXYZ, "123.5, 45.0, -67.25");
    exec_button(B_TPXYZ);
    Vec3 mp = get_mock_pos(me);
    CHECK(fabsf(mp.x - 123.5f) < 0.01f && fabsf(mp.y - 45.0f) < 0.01f && fabsf(mp.z + 67.25f) < 0.01f, "Teleport button moves local player to input XYZ");


} catch (...) { printf("EXC caught in block 8\n"); }
printf("STEP 9\n"); fflush(stdout);
try {

    // 8. Save respawn point & custom respawn override
    set_mock_pos(me, {77, 88, 99});
    exec_button(B_SETRESPAWNHERE);
    CHECK(g_on[F_CUSTRES].load() && g_has_saved_spawn, "Set Respawn Here enables custom respawn and saves position");
    // simulate rpc respawn (with AIRRES off to check exact point)
    g_on[F_AIRRES].store(false);
    o_PC_RpcRespawn = nullptr; // no orig
    g_respawn_override_frames = 0;
    h_PC_RpcRespawn(me, nullptr, 0, nullptr);
    g_on[F_GOD].store(false); g_on[F_FASTHEAL].store(false); g_on[F_MODELCLIP].store(false);
    h_PC_Update(me, nullptr);
    Vec3 rp = get_mock_pos(me);
    CHECK(fabsf(rp.x - 77) < 0.01f && fabsf(rp.y - 88) < 0.01f && fabsf(rp.z - 99) < 0.01f, "Custom respawn overrides position after respawn");


} catch (...) { printf("EXC caught in block 9\n"); }
printf("STEP 10\n"); fflush(stdout);
try {

#if MODE_SCAV
    build_esp_snapshot();
    CHECK(g_esp_snap.count == 0, "Pure Scav: ESP snapshot stays empty (no boxes/lines drawn)");
    Java_com_gnsj_GnsjBridge_nativeSetMode(nullptr, nullptr, 1);
    CHECK(g_mode == 2, "Pure Scav: nativeSetMode(1) is ignored and stays in mode 2");
    pthread_mutex_lock(&g_esp_mtx);
    size_t tn = g_scav_target_names.size();
    pthread_mutex_unlock(&g_esp_mtx);
    CHECK(tn == 3, "Pure Scav: target selector list contains 3 non-local players sorted by distance");
#else
    // 9. ESP snapshot contains enemies & labels (3 other players in dict)
    g_on[F_ESP].store(true); g_on[F_ESPLINE].store(true); g_on[F_ESPHP].store(true); g_on[F_ESPBONE].store(false);
    build_esp_snapshot();
    int espCount = g_esp_snap.count;
    CHECK(espCount == 3, "ESP snapshot collects 3 non-local players (excludes self)");
    bool foundEnemyLabel = false;
    for (int i=0;i<espCount;i++) if (strstr(g_esp_snap.ents[i].label, "EnemyNick1")) foundEnemyLabel = true;
    CHECK(foundEnemyLabel, "ESP label uses player nickname _playerID (EnemyNick1)");
#endif


} catch (...) { printf("EXC caught in block 10\n"); }
printf("STEP 11\n"); fflush(stdout);
try {

    // 10. Scav skill action in single-target mode -> fires dmgType=5 on target
    g_mode = 2; g_scav_scope.store(0); g_scav_target_idx.store(0);
    g_cmds.clear(); scav_fire_once();
    bool anyT5 = false; for (auto& c : g_cmds) if (c.t == 5 && c.data.find(":99999") != std::string::npos) anyT5 = true;
    CHECK(anyT5, "Scavenger skill single-target fires dmgType=5 lethal packets");
    // Verify direct methodPointer path (when o_CmdDamage trampoline is null, i.e. no hook installed in pure Scav)
    void (*savedOCmd)(void*, uint8_t, uint8_t, uint8_t, uint32_t, uint8_t, void*, const void*) = o_CmdDamage;
    o_CmdDamage = nullptr;
    void (*savedMCmd)(void*, uint8_t, uint8_t, uint8_t, uint32_t, uint8_t, void*, const void*) = nullptr;
    (void)savedMCmd;
    void* savedMPtr = M_pc_CmdDmg.ptr;
    M_pc_CmdDmg.ptr = (void*)fake_o_CmdDamage;
    g_cmds.clear();
    scav_fire_once();
    bool directSent = false; for (auto& c : g_cmds) if (c.t == 5 && c.data.find(":99999") != std::string::npos) directSent = true;
    CHECK(directSent, "Scav fires dmgType=5 packets via direct methodPointer even without any CmdDamage hook");
    o_CmdDamage = savedOCmd;
    M_pc_CmdDmg.ptr = savedMPtr;
    g_mode = 1;


} catch (...) { printf("EXC caught in block 11\n"); }
#if ENABLE_ZH
    init_zh_maps();
    CHECK(translate_ui_text("DEPLOY") == "部署出击", "ZH translate DEPLOY -> 部署出击");
    CHECK(translate_ui_text(">Target too far<") == ">目标太远<", "ZH translate >Target too far<");
    CHECK(translate_ui_text("开始游戏") == "开始游戏", "ZH skips already Chinese text");
    CHECK(translate_ui_text("Player123") == "Player123", "ZH does not touch unknown nickname Player123");
    CHECK(translate_ui_text("assault") == "突击兵", "ZH translate lowercase class assault");
    std::string multi = translate_ui_text("Health\nAmmo\nDEPLOY");
    CHECK(multi.find("生命值") != std::string::npos && multi.find("弹药") != std::string::npos && multi.find("部署出击") != std::string::npos, "ZH translates multiline HUD label lines");
    std::string tagS = translate_ui_text("<i><color=red> committed suicide.</i>");
    CHECK(tagS.find("自杀身亡") != std::string::npos, "ZH translates kill reason inside rich text tags");
    std::string board = translate_ui_text("                 # ENEMY FORCES                                              K          D      LATENCY");
    CHECK(board.find("敌方兵力") != std::string::npos, "ZH translates scoreboard header");
#endif
    printf("\n==== SUMMARY: passes=%d fails=%d ====\n", passes, fails);
    fflush(stdout);
    return fails ? 1 : 0;
}
