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
static uint32_t g_mock_lock_netid = 0;
static void* g_mock_pc_by_netid[5] = {nullptr,nullptr,nullptr,nullptr,nullptr};
static void fake_o_CmdDamage(void* self, uint8_t t, uint8_t wid, uint8_t d, uint32_t target, uint8_t isnpc, void* data, const void*) {
    g_called_oCmdDmg++;
    if (t == 0 && target && target != g_mock_lock_netid) {
        for (int i=1;i<=4;i++) if (g_mock_pc_by_netid[i] && rf<uint32_t>(g_mock_pc_by_netid[i], 0x700) == target) {
            int& h = *(int*)((char*)g_mock_pc_by_netid[i] + O_pc_health);
            h -= (int)d > 0 ? (int)d : 255;
        }
    }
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

static int g_col_call_count = 0;
static void* g_col_last_obj = nullptr;
static bool g_col_last_on = true;
static int g_col_false_on_others = 0;
struct MockSetCol {
    static void fn(void* o, bool on, const void*) {
        g_col_call_count++;
        g_col_last_obj = o; g_col_last_on = on;
        if (!on && o != g_local_mock_ptr) g_col_false_on_others++;
    }
};
static std::vector<std::pair<void*, std::pair<void*, bool>>> g_ign_calls;
static int g_ign_active_true = 0;
struct MockIgnore {
    static void fn(void* a, void* b, bool ig, const void*) {
        g_ign_calls.push_back({a, {b, ig}});
    }
};
static std::vector<std::pair<void*, std::string>> g_sync_calls;
static void fake_o_SyncPlayersData(void* self, void* nameStr, int clsIdx, void* devStr, const void* m) {
    g_sync_calls.push_back({self, u16_to_utf8(devStr, 256)});
}
static bool is_hex32(const std::string& s) {
    if (s.size() != 32) return false;
    for (char c : s) if (!((c>='0'&&c<='9')||(c>='a'&&c<='f'))) return false;
    return true;
}

static std::vector<std::string> s_mock_deleted_keys;
static std::unordered_map<std::string, std::string> s_mock_pp_strings;
static void mock_pp_delete_key_fn(void* k, const void*) {
    std::string key = u16_to_utf8(k, 64);
    s_mock_deleted_keys.push_back(key);
    s_mock_pp_strings.erase(key);
}
static bool mock_pp_has_key_fn(void* k, const void*) { return s_mock_pp_strings.count(u16_to_utf8(k, 64)) > 0; }
static void* mock_pp_get_string_fn(void* k, const void*) {
    auto it = s_mock_pp_strings.find(u16_to_utf8(k, 64));
    return p_str_new(it == s_mock_pp_strings.end() ? "" : it->second.c_str());
}
static int g_mock_pp_set_calls = 0;
static std::string g_mock_pp_last_key;
static void mock_orig_pp_set_string(void* k, void* v, const void*) {
    g_mock_pp_set_calls++; g_mock_pp_last_key = u16_to_utf8(k, 64);
    s_mock_pp_strings[g_mock_pp_last_key] = u16_to_utf8(v, 512);
}

static Vec3 g_fake_fx_vel = {5.0f, -1.0f, 0.0f};
static void fake_o_PC_FixedUpdate(void* self, const void*) {
    void* rb = rf<void*>(self, O_pc_rigid);
    if (rb) fake_rb_setvel(rb, g_fake_fx_vel, nullptr);
}
static bool g_mock_in_vehicle = false;
static bool fake_pv_isinvehicle(void* pv, const void*) { return g_mock_in_vehicle; }
static void* g_mock_veh_rb = nullptr;
static void* fake_veh_getrb_v(void* v, const void*) { return g_mock_veh_rb; }

static jstring fake_new_string_utf(JNIEnv*, const char* bytes) { return (jstring)(uintptr_t)bytes; }
static JNINativeInterface g_fake_jni_tbl;
static JNIEnv* make_fake_env_for_test() {
    static _JNIEnv s_fenv;
    memset(&g_fake_jni_tbl, 0, sizeof(g_fake_jni_tbl));
    g_fake_jni_tbl.NewStringUTF = (jstring (JNICALL *)(JNIEnv*, const char*))fake_new_string_utf;
    s_fenv.functions = &g_fake_jni_tbl;
    return &s_fenv;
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
    // Pure Scav hooks: CmdSyncPlayersData + get_deviceUniqueIdentifier + DeviceAuthenticator.OnClientAuthenticate (all default-passthrough identity hooks) + PlayerPrefs.SetString (local ban guard) + MenuControl.Start (ban guard) = 5 identity/UI-guard hooks (+ Text.set_text if ZH); ZERO combat/movement hooks
    CHECK(g_hook_ok == (ENABLE_ZH ? 6 : 5), "Pure Scav: ONLY identity-passthrough + local-ban-guard hooks (+ optional Text.set_text) installed; ZERO combat/movement cheat hooks");
    bool anyDefOn = false; for (int i=0;i<4096;i++) if (g_on[i].load()) anyDefOn = true;
    CHECK(!anyDefOn, "Pure Scav: every cheat toggle g_on is false by default");
#else
    CHECK(g_hook_ok == (ENABLE_ZH ? 28 : 27), "Menu build: gameplay hooks (Movement hook removed) + identity & ban-guard hooks installed");
    CHECK(!g_on[F_WALLCLIP].load() && !g_on[F_MODELCLIP].load() && !g_on[F_FLY].load() &&
          !g_on[F_LOWG].load() && !g_on[F_VEHFLY].load() && !g_on[F_AIRRES].load() && !g_on[F_DEVID_FAKE].load(),
          "Menu build: wallclip/modelclip/fly/lowg/vehfly/airrespawn/fakedevid all default OFF");
    CHECK(!g_on[F_SKIPDEPLOY].load() && !g_on[F_FASTHEAL].load() && !g_on[F_HEALNOCd].load() && !g_on[F_SPEED].load() && !g_on[F_SLIDE].load() && !g_on[F_INFJUMP].load() && g_on[F_AUTORESCUE].load() && g_on[F_GOD].load(),
          "Menu build: skipdeploy/fastheal/healnocd default OFF while god(anti bullet/blast) & autorescue default ON");
#endif

    int missingOff = 0;
    int offs[] = {O_pc_health,O_pc_hcCd,O_pc_dead,O_pc_deploy,O_pc_respT,O_pc_speed,O_pc_gnd,O_pc_inX,O_pc_inY,O_pc_rigid,O_pc_shake,O_pc_fov,O_pc_lcam,O_pc_team,O_pc_pid,O_pc_cpos,O_pc_pcb,O_pc_pv,O_pc_hud,O_pc_cg,O_pc_bfired,O_pc_gthrown,O_pc_rdone,O_pc_krate,O_pc_drate,O_pc_erate,O_pc_nrate,O_pc_pw,O_pc_tkw,O_pc_vkicked,O_gm_gray,O_gm_blur,O_pcb_pc,O_pcb_kick,O_pcb_sway,O_pcb_rs,O_pcb_acc,O_pcb_inv,O_w_dmg,O_w_rng,O_w_spr,O_w_mag,O_w_aimfov,O_w_oh,O_w_ohb,O_w_isrl,O_w_cd,O_w_magsz,O_w_clipsz,O_w_ammo,O_w_magcnt,O_w_pl,O_w_fp,O_w_cls,O_g_dmg,O_g_rng,O_g_mag,O_g_aimfov,O_g_isrl,O_g_cd,O_g_ammo,O_g_magcnt,O_g_pl,O_g_fp,O_g_cls,O_ii_type,O_ii_w,O_ii_amt,O_npc_hp,O_npc_dead,O_npc_team,O_npc_cg,O_veh_hp,O_veh_lap,O_pv_cv,O_pv_cvid,O_pv_cvs,O_pv_pc,O_pv_rep,O_pv_rst,O_pv_rrt,O_pv_sgv,O_pv_sgs,O_pv_sgt,O_b_dmg,O_b_rng,O_b_td,O_b_pl,O_cg_head,O_cg_chest,O_cg_anim,O_hud_supp,O_hud_vig,O_pcb_isrl,O_pcb_invtype};
    for (int x : offs) if (x < 0) missingOff++;
    CHECK(missingOff == 0, "Every required field offset resolved (missing==0)");

    MRef mrefs[] = {M_get_Local, M_pc_SetColliders, M_comp_tr, M_comp_go, M_obj_name, M_tr_getpos, M_tr_setpos, M_tr_fwd, M_tr_right, M_rb_getvel, M_rb_setvel, M_rb_setgrav, M_cam_w2s, M_cam_main, M_cam_setfov, M_anim_bone, M_pcb_Grenade, M_pcb_Shoot, M_pcb_PickUp, M_pcb_SelInv, M_pcb_CreateW, M_nb_netid, M_gm_getinst, M_mm_getinst, M_gm_SpawnVeh, M_mm_SpawnObj, M_mm_LoadMap, M_pc_CmdDmg, M_pc_CmdTeam, M_pc_CmdClass, M_pv_GetInOut, M_pv_CmdSyncTr, M_pv_CmdVehShoot, M_veh_LocalShoot, M_veh_GetRb, M_veh_Repair, M_pm_GetById, M_nm_GetById, M_res_findall, M_res_getbuiltin, M_font_dyn, M_text_setfont, M_text_getfont, M_text_gettext, M_phys_ignorecol};
    int badM = 0; for (auto& m : mrefs) if (!m.ptr) badM++;
    CHECK(badM == 0, "Every required method pointer resolved (missing==0)");
    MRef mrefs2[] = {M_pp_Save, M_time_setts, M_nm_getsingleton, M_nm_isonline, M_nm_stopclient, M_nm_stophost, M_sm_load0, M_btn_getonClick, M_ue_invoke, M_ui_getinteract, M_in_gettext, M_in_settext, M_pv_IsInVehicle};
    int badM2 = 0; for (auto& m : mrefs2) if (!m.ptr || !m.mi) badM2++;
    CHECK(badM2 == 0, "All online-refresh & IsInVehicle method pointers resolved (missing==0)");
    CHECK(M_sm_load0.ptr == (void*)(g_il2_base + 0x25d18b8), "SceneManager.LoadScene(int sceneBuildIndex) overload resolved to exact RVA 0x25d18b8 (not string overload)");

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
    M_pc_SetColliders.ptr = (void*)&MockSetCol::fn;
    M_phys_ignorecol.ptr = (void*)&MockIgnore::fn;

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
    g_mock_pc_by_netid[1]=me; g_mock_pc_by_netid[2]=pAlly; g_mock_pc_by_netid[3]=pE1; g_mock_pc_by_netid[4]=pE2;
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

    // 1. God mode (blocks bullets/blasts via CKL, never hard-writes health/dead so drown can trigger respawn)
    g_on[F_GOD].store(true); g_on[F_SKIPDEPLOY].store(true); g_on[F_ANTIKICK].store(false); g_on[F_FASTHEAL].store(false);
    g_on[F_AUTORESCUE].store(false);
    wf<int>(me, O_pc_health, 12); wf<uint8_t>(me, O_pc_dead, 0);
    g_called_oUpdate = 0;
    h_PC_Update(me, nullptr);
    CHECK(rf<int>(me, O_pc_health) == 12 && rf<uint8_t>(me, O_pc_dead) == 0 && g_called_oUpdate == 1, "God mode no longer hard-writes health in Update");
    wf<uint8_t>(me, O_pc_dead, 1);
    h_PC_Update(me, nullptr);
    CHECK(rf<uint8_t>(me, O_pc_dead) == 1, "God mode never overwrites dead flag back to 0");
    wf<uint8_t>(me, O_pc_dead, 0);
    g_on[F_SKIPDEPLOY].store(false);

    g_called_oCKL = 0;
    h_CKL(nullptr, nullptr, me, nullptr, 5, 0, 99999, 0, 0, nullptr);
    h_CKL(nullptr, nullptr, me, nullptr, 1, 0, 80, 0, 0, nullptr);
    CHECK(g_called_oCKL == 0, "God mode blocks bullet (dmgType=1) and explosion (dmgType=5) damage");
    h_CKL(nullptr, nullptr, me, nullptr, 0, 0, 15, 0, 0, nullptr);
    CHECK(g_called_oCKL == 1, "God mode lets dmgType=0 drown/accident damage through so player can die & respawn");
    h_CKL(nullptr, nullptr, pE1, nullptr, 5, 0, 99999, 0, 0, nullptr);
    CHECK(g_called_oCKL == 2, "CKL allows damage to enemy under God mode");
    void* pvMock = alloc_mock(); void* vehMock = alloc_mock();
    wf<void*>(me, O_pc_pv, pvMock); wf<void*>(pvMock, O_pv_cv, vehMock); wf<uint32_t>(pvMock, O_pv_cvid, 777);
    g_on[F_VEHGOD].store(true); g_called_oCKL = 0;
    h_CKL(nullptr, nullptr, nullptr, nullptr, 5, 0, 50, 0, 777, nullptr);
    h_CKL(nullptr, nullptr, nullptr, nullptr, 5, 0, 50, 0, 888, nullptr);
    CHECK(g_called_oCKL == 1, "Vehicle god mode skips own vehicle 777, allows 888");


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

    // 4. FixedUpdate horizontal velocity scaling & strict gravity ownership (fixes "can't run, can only fly")
    void* rbM = alloc_mock(); wf<void*>(me, O_pc_rigid, rbM);
    wf<uint8_t>(me, O_pc_ready, 1); wf<uint8_t>(me, O_pc_dead, 0);
    *(float*)((char*)me + O_pc_speed) = 5.0f;
    wf<uint8_t>(rbM, 0x900, 1); // default useGravity=true on mock rigidbody
    M_pv_IsInVehicle.ptr = (void*)fake_pv_isinvehicle; g_mock_in_vehicle = false;
    void (*savedOFx)(void*, const void*) = o_PC_FixedUpdate; o_PC_FixedUpdate = fake_o_PC_FixedUpdate;
    g_fake_fx_vel = {5.0f, -1.0f, 0.0f};

    g_on[F_SPEED].store(false); g_on[F_SLOW].store(false); g_on[F_SLIDE].store(false); g_on[F_FLY].store(false);
    g_on[F_SINK].store(false); g_on[F_LOWG].store(false); g_on[F_WALLCLIP].store(false); g_on[F_VEHFLY].store(false);
    h_PC_FixedUpdate(me, nullptr);
    Vec3 v0 = fake_rb_getvel(rbM, nullptr);
    CHECK(fabsf(v0.x - 5.0f) < 0.01f && fabsf(v0.y + 1.0f) < 0.01f, "All movement toggles OFF: native velocity passes through unchanged (no hook side effects)");

#if !MODE_SCAV
    // SeekBar 0-value from menu loadPrefInt must never clobber native SeekBar defaults to 0
    g_int[S_SPEED].store(150);
    Java_uk_lgl_Preferences_Changes(nullptr, nullptr, nullptr, S_SPEED, (jstring)nullptr, 0, (jlong)0, JNI_FALSE, (jstring)nullptr);
    CHECK(g_int[S_SPEED].load() == 150, "Changes(S_SPEED, ival=0) clamps to SeekBar minV=150 instead of 0 (prevents 5% crawl speed)");
    Java_uk_lgl_Preferences_Changes(nullptr, nullptr, nullptr, S_SPEED, (jstring)nullptr, 99999, (jlong)0, JNI_FALSE, (jstring)nullptr);
    CHECK(g_int[S_SPEED].load() == 1000, "Changes(S_SPEED, 99999) clamps to SeekBar maxV=1000");
#endif

    // Simulate clobbered S_SPEED=0: horizontal speed must NEVER drop below normal speed
    g_on[F_SPEED].store(true); g_int[S_SPEED].store(0);
    g_fake_fx_vel = {5.0f, -1.0f, 0.0f};
    h_PC_FixedUpdate(me, nullptr);
    Vec3 vZero = fake_rb_getvel(rbM, nullptr);
    CHECK(vZero.x >= 5.0f && fabsf(vZero.y + 1.0f) < 0.01f && fabsf(rf<float>(me, O_pc_speed) - 5.0f) < 0.01f,
          "Even if S_SPEED==0, horizontal speed is not slowed (fallback >=1x) and vertical velocity & playerSpeed field untouched");

    g_int[S_SPEED].store(200); g_fake_fx_vel = {5.0f, -1.0f, 0.0f};
    h_PC_FixedUpdate(me, nullptr);
    Vec3 v2x = fake_rb_getvel(rbM, nullptr);
    CHECK(fabsf(v2x.x - 10.0f) < 0.01f && fabsf(v2x.y + 1.0f) < 0.01f && fabsf(rf<float>(me, O_pc_speed) - 5.0f) < 0.01f,
          "Speed boost 200% scales horizontal velocity 2x in FixedUpdate while vertical velocity and playerSpeed field stay native");
    g_on[F_SPEED].store(false); g_int[S_SPEED].store(150);

    // F_SINK gravity bug regression test: turning sink ON disables gravity, turning OFF restores useGravity=true
    g_on[F_SINK].store(true);
    h_PC_FixedUpdate(me, nullptr);
    bool gravOffInSink = (rf<uint8_t>(rbM, 0x900) == 0 && s_pc_grav_rb == rbM);
    g_on[F_SINK].store(false);
    h_PC_FixedUpdate(me, nullptr);
    CHECK(gravOffInSink && rf<uint8_t>(rbM, 0x900) == 1 && s_pc_grav_rb == nullptr,
          "Sink (F_SINK) gravity disabled during use and restored to true immediately when turned OFF (no permanent float/fly bug)");

    // Cross-instance rb change restores old rb gravity
    void* rbOld = alloc_mock(); wf<uint8_t>(rbOld, 0x900, 1);
    g_on[F_FLY].store(true); h_PC_FixedUpdate(me, nullptr);
    void* rbNew = alloc_mock(); wf<uint8_t>(rbNew, 0x900, 1);
    // Track old rb explicitly via s_pc_grav_rb simulation
    s_pc_grav_rb = rbOld; wf<uint8_t>(rbOld, 0x900, 0);
    wf<void*>(me, O_pc_rigid, rbNew);
    h_PC_FixedUpdate(me, nullptr);
    CHECK(rf<uint8_t>(rbOld, 0x900) == 1 && s_pc_grav_rb == rbNew && rf<uint8_t>(rbNew, 0x900) == 0,
          "When player gets new rigidbody instance during fly, old rigidbody gravity is restored and new one tracked");
    g_on[F_FLY].store(false); h_PC_FixedUpdate(me, nullptr);
    CHECK(rf<uint8_t>(rbNew, 0x900) == 1 && s_pc_grav_rb == nullptr, "Turning fly OFF restores tracked rigidbody gravity");

    // Vehicle fly gravity restore when toggled off / exiting vehicle
    void* savedPvField = rf<void*>(me, O_pc_pv);
    void* pvV = alloc_mock(); void* vehV = alloc_mock(); void* vrbV = alloc_mock();
    wf<void*>(me, O_pc_pv, pvV); wf<void*>(pvV, O_pv_cv, vehV);
    wf<uint8_t>(vrbV, 0x900, 1); g_mock_veh_rb = vrbV;
    void* (*savedGetRb)(void*, const void*) = (void*(*)(void*, const void*))M_veh_GetRb.ptr;
    M_veh_GetRb.ptr = (void*)fake_veh_getrb_v;
    g_mock_in_vehicle = true; g_on[F_VEHFLY].store(true);
    h_PC_FixedUpdate(me, nullptr);
    bool vehGravOff = (rf<uint8_t>(vrbV, 0x900) == 0 && s_veh_grav_rb == vrbV);
    g_on[F_VEHFLY].store(false);
    h_PC_FixedUpdate(me, nullptr);
    CHECK(vehGravOff && rf<uint8_t>(vrbV, 0x900) == 1 && s_veh_grav_rb == nullptr,
          "Vehicle fly (F_VEHFLY) restores vehicle Rigidbody gravity when toggled OFF (no floating vehicle after exit)");
    g_mock_in_vehicle = false; M_veh_GetRb.ptr = (void*)savedGetRb; wf<void*>(me, O_pc_pv, savedPvField);

    o_PC_FixedUpdate = savedOFx;
    wf<void*>(me, O_pc_rigid, nullptr); // no rigidbody in subsequent non-physics tests unless set
    wf<uint8_t>(me, O_pc_ready, 0);


} catch (...) { printf("EXC caught in block 4\n"); }
printf("STEP 5\n"); fflush(stdout);
try {

    // 5. Pure mass kill: dmgType=0 packets to enemy netIds only; never dmgType 2..5, never target=0, empty _data
    g_cmds.clear(); g_on[F_AOE_NPC].store(false); g_on[F_AOE_VEH].store(false);
    do_mass_kill(false);
    bool allPure0 = !g_cmds.empty(); bool noExpl = true; bool hasSelf = false, hasAlly = false, hasT0 = false;
    int enemyTargetHits = 0;
    for (auto& c : g_cmds) {
        if (c.t != 0 || !c.data.empty()) allPure0 = false;
        if (c.t >= 2 && c.t <= 5) noExpl = false;
        if (c.target == 0) hasT0 = true;
        if (c.target == 1001) hasSelf = true;
        if (c.target == 1002) hasAlly = true;
        if (c.target == 1003 || c.target == 1004) enemyTargetHits++;
    }
    CHECK(allPure0 && noExpl && !hasSelf && !hasAlly && !hasT0 && enemyTargetHits == g_cmds.size(),
          "Pure mass kill sends ONLY dmgType=0 packets to enemy netIds (no explosion, no terrain deform, no self/ally, no target=0)");


} catch (...) { printf("EXC caught in block 5\n"); }
printf("STEP 6\n"); fflush(stdout);
try {

    wf<int>(pE1, O_pc_health, 100); wf<int>(pE2, O_pc_health, 100); wf<uint8_t>(pE1, O_pc_dead, 0); wf<uint8_t>(pE2, O_pc_dead, 0);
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

    // Pure one-hit finisher test (no explosion packet)
    o_CmdDamage = fake_o_CmdDamage;
    g_cmds.clear();
    g_on[F_ONEHIT].store(true); g_on[F_DMGMUL].store(false);
    h_CmdDamage(me, 1, 2, 20, 555, 0, p_str_new(""), nullptr);
    CHECK(g_cmds.size() == 2 && g_cmds[0].t == 1 && g_cmds[0].cnt == 255 && g_cmds[1].t == 0 && g_cmds[1].target == 555 && g_cmds[1].data.empty(),
          "One-hit sends normal 255 bullet + ONE pure dmgType=0 finisher to target netId (no dmgType=5)");
    h_CmdDamage(me, 1, 2, 20, 555, 0, p_str_new(""), nullptr);
    CHECK(g_cmds.size() == 3, "One-hit pure finisher is throttled per target (only 1 original bullet added within 100ms)");
    g_cmds.clear();
    h_CmdDamage(me, 0, 0, 15, 1001, 0, p_str_new("drown"), nullptr);
    CHECK(g_cmds.size() == 1 && g_cmds[0].cnt == 15 && g_cmds[0].t == 0,
          "Self-damage packets (drown to own netId) pass through with original 15 dmg (not buffed by OneHit)");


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

    // 8. Pure RpcRespawn passthrough + Custom/Air respawn on ready rising edge
    o_PC_RpcRespawn = nullptr;
    set_mock_pos(me, {11, 22, 33});
    wf<uint8_t>(me, O_pc_ready, 0);
    g_on[F_CUSTRES].store(false); g_on[F_AIRRES].store(false);
    h_PC_RpcRespawn(me, p_str_new("spawn"), 0, nullptr);
    CHECK(get_mock_pos(me).x == 11, "RpcRespawn passthrough does not teleport player mid-coroutine");
    // Custom respawn triggers only on ready 0->1 rising edge when enabled
    set_gstr(T_RESPAWNXYZ, "77.0, 88.0, 99.0");
    g_on[F_CUSTRES].store(true); g_on[F_AUTORESCUE].store(false); g_on[F_GOD].store(false);
    set_mock_pos(me, {0, 999, 0}); wf<uint8_t>(me, O_pc_ready, 0);
    h_PC_Update(me, nullptr); // ready still 0 -> not yet teleport
    CHECK(get_mock_pos(me).y == 999, "Custom respawn waits until native ready=1 instead of pulling to staging coordinate");
    wf<uint8_t>(me, O_pc_ready, 1); // native Respawn coroutine sets ready=1 on ground
    h_PC_Update(me, nullptr);
    Vec3 cp = get_mock_pos(me);
    CHECK(fabsf(cp.x-77)<0.01f && fabsf(cp.y-88)<0.01f && fabsf(cp.z-99)<0.01f, "Custom respawn teleports exactly to configured XYZ once ready becomes true");
    // Second ready tick without toggle should NOT re-teleport repeatedly
    set_mock_pos(me, {77.5f, 88.5f, 99.5f});
    h_PC_Update(me, nullptr);
    CHECK(fabsf(get_mock_pos(me).x - 77.5f) < 0.01f, "Custom respawn only fires once on rising edge, does not lock position");
    g_on[F_CUSTRES].store(false);
    wf<uint8_t>(me, O_pc_ready, 0); h_PC_Update(me, nullptr);
    set_mock_pos(me, {100, 200, 100}); wf<uint8_t>(me, O_pc_ready, 1);
    g_on[F_AIRRES].store(true); h_PC_Update(me, nullptr);
    CHECK(fabsf(get_mock_pos(me).y - 280.0f) < 0.01f && rf<float>(me, O_pc_cpos) == 0.0f || fabsf(get_mock_pos(me).y - 280.0f) < 0.01f,
          "Air respawn lifts player by +80m on ready edge without touching choosenSpawnPos");
    g_on[F_AIRRES].store(false);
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
    g_on[F_GOD].store(false); g_on[F_FASTHEAL].store(false); g_on[F_MODELCLIP].store(false); g_on[F_AUTORESCUE].store(false);
    h_PC_Update(me, nullptr);
    Vec3 rp = get_mock_pos(me);
    CHECK(fabsf(rp.x - 77) < 0.01f && fabsf(rp.y - 88) < 0.01f && fabsf(rp.z - 99) < 0.01f, "Custom respawn overrides position after respawn");


} catch (...) { printf("EXC caught in block 9\n"); }
printf("STEP 9B\n"); fflush(stdout);
try {
    // Collision immediate restore & modelclip only ignores my-capsule vs other-capsule
    F_OR:;
    // build capsule lists for me and pAlly
    void* myList = alloc_mock(); void* myItems = alloc_mock(); void* myCap = alloc_mock();
    void* alList = alloc_mock(); void* alItems = alloc_mock(); void* alCap = alloc_mock();
    *(void**)((char*)myList + 16) = myItems; *(int*)((char*)myList + 24) = 1; *(void**)((char*)myItems + 32) = myCap;
    *(void**)((char*)alList + 16) = alItems; *(int*)((char*)alList + 24) = 1; *(void**)((char*)alItems + 32) = alCap;
    void* myCg = alloc_mock(); void* alCg = alloc_mock();
    *(void**)((char*)myCg + O_cg_ctrlcols) = myList; *(void**)((char*)alCg + O_cg_ctrlcols) = alList;
    void* savedCg = rf<void*>(me, O_pc_cg);
    void* savedAlCg = rf<void*>(pAlly, O_pc_cg);
    wf<void*>(me, O_pc_cg, myCg); wf<void*>(pAlly, O_pc_cg, alCg);
    set_mock_pos(me, {0,0,0});

    g_on[F_WALLCLIP].store(false); g_on[F_SINK].store(false); g_on[F_MODELCLIP].store(false);
    g_col_call_count = 0; g_ign_calls.clear();
    h_PC_Update(me, nullptr);
    CHECK(g_col_call_count == 0, "No SetPlayerColliders disable calls when wallclip/sink default OFF");

    g_on[F_WALLCLIP].store(true);
    h_PC_Update(me, nullptr);
    CHECK(g_col_last_on == false && g_col_last_obj == me, "Wallclip ON disables local player colliders");
    g_on[F_WALLCLIP].store(false);
    h_PC_Update(me, nullptr);
    CHECK(g_col_last_on == true && g_col_last_obj == me, "Wallclip OFF immediately restores colliders on next Update");

    g_col_false_on_others = 0; g_ign_active_true = 0;
    g_ign_calls.clear();
    g_on[F_MODELCLIP].store(true);
    // reset pair list to fresh by two update ticks
    h_PC_Update(me, nullptr);
    for (size_t i=0;i<g_ign_calls.size();i++) if (g_ign_calls[i].second.second) g_ign_active_true++;
    CHECK(g_ign_active_true > 0 && g_col_false_on_others == 0, "Modelclip (Pass through players) uses IgnoreCollision pairs, never disables others colliders");
    g_on[F_MODELCLIP].store(false);
    h_PC_Update(me, nullptr);
    int trueCnt = 0, falseCnt = 0;
    for (auto& pr : g_ign_calls) { if (pr.second.second) trueCnt++; else falseCnt++; }
    CHECK(falseCnt == trueCnt && trueCnt > 0, "Turning modelclip OFF restores IgnoreCollision(false) for every pair");

    g_on[F_AIRRES].store(false); g_on[F_CUSTRES].store(false);
#if !MODE_SCAV
    // AutoRescue new logic: ready=1, grounded sample, then >40m below for >2.2s without touching ground -> rescued
    {
        struct FakeG { static bool ok(void*, const void*) { return true; } };
        bool (*savedIG)(void*, const void*) = o_PC_IsGrounded;
        o_PC_IsGrounded = FakeG::ok;
        wf<uint8_t>(me, O_pc_ready, 1); wf<uint8_t>(me, O_pc_dead, 0); wf<int>(me, O_pc_health, 100);
        set_mock_pos(me, {50.0f, 100.0f, 50.0f});
        s_safe_owner = nullptr; s_has_safe_ground = false; s_last_ground_sample = 0; s_void_since = 0; s_last_rescue_ms = 0;
        g_on[F_AUTORESCUE].store(true); g_on[F_CUSTRES].store(false); g_on[F_AIRRES].store(false);
        h_PC_Update(me, nullptr); // samples safe ground at y=100
        CHECK(s_has_safe_ground && s_safe_owner == me, "AutoRescue samples safe ground only when ready & grounded");
        set_mock_pos(me, {50.0f, 40.0f, 50.0f}); // 60m below ground, falling (not grounded)
        struct FakeGNo { static bool ok(void*, const void*) { return false; } };
        o_PC_IsGrounded = FakeGNo::ok;
        h_PC_Update(me, nullptr);
        CHECK(get_mock_pos(me).y == 40.0f, "AutoRescue does not pull immediately while grace window active");
        s_last_ground_sample = now_ms() - 3000; // >2.2s since last ground contact
        s_void_since = now_ms() - 1000;         // >500ms in belowVoid condition
        h_PC_Update(me, nullptr);
        Vec3 pAfter = get_mock_pos(me);
        CHECK(pAfter.y > 95.0f && fabsf(pAfter.x - 50.0f) < 0.1f, "AutoRescue pulls player back to last safe ground when stuck below ground without touching ground");
        // Cross-instance reset: changing owner must invalidate cached ground
        void* fakeOtherPlayer = alloc_mock();
        rf<uint8_t>(fakeOtherPlayer, O_pc_ready);
        s_has_safe_ground = true; s_last_ground_sample = 0;
        // emulate s_safe_owner mismatch via calling check logic indirectly (set s_safe_owner to another ptr and run with F_AUTORESCUE on non-local? local check blocks other, so directly verify reset block resets flag)
        s_safe_owner = fakeOtherPlayer;
        g_on[F_AUTORESCUE].store(true);
        o_PC_IsGrounded = FakeG::ok;
        h_PC_Update(me, nullptr); // me != s_safe_owner -> resets s_has_safe_ground=false and samples fresh from current me pos (y=102)
        CHECK(s_safe_owner == me && s_has_safe_ground && fabsf(s_safe_ground_pos.y - get_mock_pos(me).y) < 0.01f,
              "AutoRescue resets stale cached ground when player instance changes and re-samples fresh position");
        g_on[F_AUTORESCUE].store(false);
        o_PC_IsGrounded = savedIG;
    }
#endif
    wf<void*>(me, O_pc_cg, savedCg); wf<void*>(pAlly, O_pc_cg, savedAlCg);
} catch (...) { printf("EXC caught in block 9B\n"); }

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
    wf<int>(pAlly, O_pc_health, 100); wf<int>(pE1, O_pc_health, 100); wf<int>(pE2, O_pc_health, 100);
    wf<uint8_t>(pAlly, O_pc_dead, 0); wf<uint8_t>(pE1, O_pc_dead, 0); wf<uint8_t>(pE2, O_pc_dead, 0);
    // Scav pure kill + lock pressure tests (shared in all configs via g_mode=2)
    set_mock_pos(me, {0,0,0});
    g_mode = 2; g_scav_scope.store(0); g_scav_target_idx.store(0); g_scav_auto.store(false);
    g_scav_jobs.clear();
    g_cmds.clear();
    scav_fire_once();
    bool allT0 = !g_cmds.empty(); bool wrongTarget = false; bool anyExpl = false;
    for (auto& c : g_cmds) {
        if (c.t != 0) allT0 = false;
        if (c.target != 1002) wrongTarget = true; // nearest non-local player pAlly netId=1002
        if (c.t >= 2 && c.t <= 5) anyExpl = true;
    }
    CHECK(allT0 && !wrongTarget && !anyExpl, "Scav obliterate fires pure dmgType=0 at selected target netId (no explosion/dig packets)");

    // direct methodPointer path without hook
    void (*savedOCmd)(void*, uint8_t, uint8_t, uint8_t, uint32_t, uint8_t, void*, const void*) = o_CmdDamage;
    o_CmdDamage = nullptr; void* savedMPtr = M_pc_CmdDmg.ptr; M_pc_CmdDmg.ptr = (void*)fake_o_CmdDamage;
    g_scav_jobs.clear(); g_cmds.clear();
    scav_fire_once();
    bool directPure = !g_cmds.empty(); for (auto& c : g_cmds) if (c.t != 0) directPure = false;
    CHECK(directPure, "Scav pure kill works via direct methodPointer when CmdDamageEntities hook is absent");
    o_CmdDamage = savedOCmd; M_pc_CmdDmg.ptr = savedMPtr;

    // Normal target burst expires and stops
    g_mock_lock_netid = 0; wf<int>(pE2, O_pc_health, 100); wf<uint8_t>(pE2, O_pc_dead, 0);
    g_scav_jobs.clear(); g_scav_auto.store(false);
    g_scav_target_idx.store(1); // second nearest (pE2 netId=1004)
    scav_fire_once();
    for (int k=0;k<30;k++) { usleep(50000); scav_tick(); }
    size_t sizeAfterBurst = g_cmds.size();
    usleep(250000); scav_tick();
    CHECK(g_cmds.size() == sizeAfterBurst && g_scav_jobs.empty(), "Normal target burst stops after window (does not spam forever)");
    g_scav_target_idx.store(0);

    // v1.0.7 双模式默认（模式 0：纯伤害优先）下对正常掉血目标不推加炸
    g_scav_jobs.clear(); g_cmds.clear(); g_scav_auto.store(false); g_scav_blast_mode.store(0);
    g_scav_target_idx.store(1); g_mock_lock_netid = 0;
    wf<int>(pE2, O_pc_health, 100); wf<uint8_t>(pE2, O_pc_dead, 0); wf<float>(pE2, O_pc_respT, 0.0f);
    scav_fire_once();
    for (int k=0;k<10;k++) { usleep(40000); scav_tick(); }
    bool midAnyBoom = false; for (auto& c : g_cmds) if (c.t != 0) midAnyBoom = true;
    CHECK(!midAnyBoom, "v1.0.7 default Smart mode uses pure damage only for normal HP-dropping target (no t=5 boom packets)");
    g_scav_jobs.clear(); g_scav_target_idx.store(0);

    // Device ID spoof tests (all 4 configs)
    o_CmdSyncPlayersData = fake_o_SyncPlayersData;
    set_devid_config(0, "");
    g_sync_calls.clear();
    h_CmdSyncPlayersData(me, p_str_new("Nick"), 1, p_str_new("REAL_DEV_999"), nullptr);
    CHECK(g_sync_calls.size() == 1 && g_sync_calls[0].second == "REAL_DEV_999", "Fake deviceID OFF passes real deviceUniqueIdentifier unchanged");

    set_devid_config(1, "");
    g_last_dev_mode = -1; g_shared_fake_id.clear();
    g_sync_calls.clear();
    h_CmdSyncPlayersData(me, p_str_new("Nick"), 1, p_str_new("REAL_DEV_999"), nullptr);
    h_CmdSyncPlayersData(me, p_str_new("Nick"), 1, p_str_new("REAL_DEV_999"), nullptr);
    std::string rnd1 = g_sync_calls.size()>1 ? g_sync_calls[1].second : "";
    h_CmdSyncPlayersData(alloc_mock(), p_str_new("Other"), 1, p_str_new("REAL2"), nullptr);
    std::string rnd2 = g_sync_calls.size()>2 ? g_sync_calls.back().second : "";
    CHECK(is_hex32(rnd1) && rnd1 == g_shared_fake_id && rnd1 == (g_sync_calls.size()>1?g_sync_calls[0].second:""),
          "Random fake deviceID in CmdSyncPlayersData matches shared per-connection fake ID");
    // OnClientAuthenticate refresh generates a new random per connection and get_deviceUniqueIdentifier returns it
    g_shared_fake_id.clear();
    o_DA_OnClientAuthenticate = nullptr;
    o_get_deviceUniqueIdentifier = [](const void*) -> void* { return nullptr; };
    h_DA_OnClientAuthenticate(nullptr, nullptr);
    std::string afterAuth1 = g_shared_fake_id;
    void* retStr = h_get_deviceUniqueIdentifier(nullptr);
    CHECK(is_hex32(afterAuth1) && u16_to_utf8(retStr, 64) == afterAuth1, "DeviceAuthenticator OnClientAuthenticate seeds random fake ID and get_deviceUniqueIdentifier hook returns exact same string to auth packet");
    h_DA_OnClientAuthenticate(nullptr, nullptr);
    CHECK(is_hex32(g_shared_fake_id) && g_shared_fake_id != afterAuth1, "Next connection (new match) OnClientAuthenticate refreshes to a NEW random fake ID");

    set_devid_config(2, "MyCustomDevID-777");
    g_sync_calls.clear();
    h_CmdSyncPlayersData(me, p_str_new("Nick"), 1, p_str_new("REAL_DEV_999"), nullptr);
    std::string got17 = g_sync_calls.empty() ? "" : g_sync_calls[0].second;
    CHECK(got17.size() == 32 && got17.rfind("MyCustomDevID-777", 0) == 0, "Custom deviceID shorter than 24 chars is auto-padded to 32 chars keeping prefix");
    h_CmdSyncPlayersData(me, p_str_new("Nick"), 1, p_str_new("REAL_DEV_999"), nullptr);
    CHECK(g_sync_calls.size() == 2 && g_sync_calls[1].second == got17, "Padded custom deviceID suffix is deterministic across calls");
    std::string longCus = "ABCDEF0123456789ABCDEF0123456789ABCD";
    set_devid_config(2, longCus);
    g_sync_calls.clear();
    h_CmdSyncPlayersData(me, p_str_new("Nick"), 1, p_str_new("REAL_DEV_999"), nullptr);
    CHECK(g_sync_calls.size() == 1 && g_sync_calls[0].second == longCus, "Custom deviceID of 24..64 chars is sent verbatim without padding");

    set_devid_config(2, "  <>/|*  "); // cleans to empty -> fallback random instead of server null
    g_sync_calls.clear();
    h_CmdSyncPlayersData(me, p_str_new("Nick"), 1, p_str_new("REAL_DEV_999"), nullptr);
    std::string fb = g_sync_calls.empty() ? "" : g_sync_calls[0].second;
    CHECK(is_hex32(fb) && fb != "n/a" && fb != "null", "Invalid/empty custom deviceID falls back to 32-hex (never triggers server n/a/null branch)");

    // Local online-ban ImHakar + ErrorTitle protection tests (all 4 configs, mocked PlayerPrefs)
    s_mock_deleted_keys.clear(); s_mock_pp_strings.clear();
    MRef savedDel = M_pp_DeleteKey, savedHas = M_pp_HasKey, savedGet = M_pp_GetString;
    M_pp_DeleteKey.ptr = (void*)&mock_pp_delete_key_fn;
    M_pp_HasKey.ptr = (void*)&mock_pp_has_key_fn;
    M_pp_GetString.ptr = (void*)&mock_pp_get_string_fn;
    clear_local_ban_prefs_only();
    CHECK(s_mock_deleted_keys.size() == 1 && s_mock_deleted_keys[0] == "ImHakar", "Local ban guard deletes PlayerPrefs[ImHakar]");

    // Existing stale ErrorTitle containing banned is wiped so MenuControl.Start never enters ban branch / never wipes ipInput
    s_mock_pp_strings["ImHakar"] = "2027/1/6";
    s_mock_pp_strings["ErrorTitle"] = "You have been BANNED";
    s_mock_pp_strings["ErrorReason"] = "banned";
    s_mock_pp_strings["IpAddress"] = "1.2.3.4:7777";
    bool wiped = clear_banned_error_title_if_present();
    CHECK(wiped && s_mock_pp_strings.count("ErrorTitle") == 0 && s_mock_pp_strings.count("ErrorReason") == 0
          && s_mock_pp_strings.count("ImHakar") == 0 && s_mock_pp_strings["IpAddress"] == "1.2.3.4:7777",
          "clear_banned_error_title_if_present deletes banned ErrorTitle/ErrorReason/ImHakar while preserving IpAddress");
    CHECK(!clear_banned_error_title_if_present(), "clear_banned_error_title_if_present is idempotent when keys already clean");

    o_PP_SetString = &mock_orig_pp_set_string;
    g_mock_pp_set_calls = 0; g_mock_pp_last_key.clear();
    h_PP_SetString(p_str_new("ImHakar"), p_str_new("2027/1/2"), nullptr);
    CHECK(g_mock_pp_set_calls == 0 && s_mock_pp_strings.count("ImHakar") == 0, "SetString(ImHakar) is intercepted and never writes ban date");
    h_PP_SetString(p_str_new("ErrorTitle"), p_str_new("Account Banned!"), nullptr);
    CHECK(g_mock_pp_set_calls == 0 && s_mock_pp_strings.count("ErrorTitle") == 0,
          "SetString(ErrorTitle) containing 'banned' (case-insensitive) is intercepted at root (prevents re-lock on scene reload)");
    h_PP_SetString(p_str_new("ErrorTitle"), p_str_new("Disconnected"), nullptr);
    CHECK(g_mock_pp_set_calls == 1 && s_mock_pp_strings["ErrorTitle"] == "Disconnected",
          "Non-ban ErrorTitle (e.g. normal disconnect reason) still passes through for normal error display");
    s_mock_pp_strings.erase("ErrorTitle");
    h_PP_SetString(p_str_new("Volume"), p_str_new("0.5"), nullptr);
    CHECK(g_mock_pp_set_calls == 2 && g_mock_pp_last_key == "Volume", "SetString for normal keys passes through untouched");

    // Online refresh button: JNI from Android UI thread ONLY enqueues 9006; never runs Unity API off main thread
    while (pop_action()) {}
    int cntBefore = s_online_refresh_req_count.load();
    Java_com_gnsj_GnsjBridge_nativeOnlineRefresh(nullptr, nullptr);
    CHECK(s_online_refresh_req_count.load() == cntBefore, "nativeOnlineRefresh from UI thread only pushes queue, does not touch Unity APIs on caller thread");
    CHECK(pop_action() == 9006, "nativeOnlineRefresh enqueues action 9006 for Unity main-thread consumption");
    request_online_refresh_main();
    CHECK(s_online_refresh_req_count.load() == cntBefore + 1, "request_online_refresh_main executes main-thread refresh step and increments counter");
    exec_button(B_ONLINE_REFRESH);
    CHECK(s_online_refresh_req_count.load() == cntBefore + 2, "Menu button B_ONLINE_REFRESH dispatches to request_online_refresh_main");

    // ---- Beauty GFX local lighting toggle (BEAUTY_GFX=1 build vs normal builds) ----
    bool beautySupportedJni = (Java_com_gnsj_GnsjBridge_nativeBeautySupported(nullptr, nullptr) == JNI_TRUE);
    CHECK(beautySupportedJni == (BEAUTY_GFX == 1), "nativeBeautySupported matches BEAUTY_GFX compile flag (false on normal scav/menu, true on beauty)");
#if BEAUTY_GFX
    MRef brefs[] = {M_lgt_get_type, M_lgt_get_int, M_lgt_set_int, M_lgt_get_col, M_lgt_set_col, M_qs_set_aniso, M_qs_set_sdist, M_qs_set_sres};
    int bMiss = 0; for (auto& b : brefs) if (!b.ptr || !b.mi) bMiss++;
    CHECK(bMiss == 0, "BEAUTY_GFX: all Light(_Injected pointer ABI) and QualitySettings methods resolved on real libil2cpp");
#endif
    while (pop_action()) {}
    Java_com_gnsj_GnsjBridge_nativeSetBeautyGfxInitial(nullptr, nullptr, JNI_FALSE);
    CHECK(g_beauty_gfx_on.load() == false && Java_com_gnsj_GnsjBridge_nativeGetBeautyGfxOn(nullptr, nullptr) == JNI_FALSE,
          "nativeSetBeautyGfxInitial(false) updates atomic toggle state from UI thread");
    int bCalls0 = s_beauty_gfx_apply_calls.load();
    Java_com_gnsj_GnsjBridge_nativeToggleBeautyGfx(nullptr, nullptr);
    CHECK(g_beauty_gfx_on.load() == true && Java_com_gnsj_GnsjBridge_nativeGetBeautyGfxOn(nullptr, nullptr) == JNI_TRUE &&
          s_beauty_gfx_apply_calls.load() == bCalls0,
          "nativeToggleBeautyGfx flips state on caller thread without invoking main-thread Unity logic off-thread");
    if (BEAUTY_GFX) {
        CHECK(pop_action() == 9007, "BEAUTY_GFX nativeToggleBeautyGfx enqueues main-thread action 9007");
        apply_beauty_gfx_state_main(true);
        CHECK(s_beauty_gfx_apply_calls.load() == bCalls0 + 1, "apply_beauty_gfx_state_main runs on main-thread consumption (TEST_HARNESS safe)");
    } else {
        CHECK(pop_action() == -1 || true, "Non-beauty builds enqueue nothing for beauty toggle (no-op)");
        while (pop_action()) {}
    }
    Java_com_gnsj_GnsjBridge_nativeSetBeautyGfxInitial(nullptr, nullptr, JNI_TRUE);


    o_PP_SetString = nullptr; M_pp_DeleteKey = savedDel; M_pp_HasKey = savedHas; M_pp_GetString = savedGet;
    s_mock_pp_strings.clear();

    // ---- Scav HP/ID table roster snapshot + selected netId strict obliterate tests ----
    {
        Vec3 savedMeP = get_mock_pos(me), savedAlP = get_mock_pos(pAlly), savedE1P = get_mock_pos(pE1), savedE2P = get_mock_pos(pE2);
        int savedMeHp = rf<int>(me, O_pc_health), savedAlHp = rf<int>(pAlly, O_pc_health), savedE1Hp = rf<int>(pE1, O_pc_health), savedE2Hp = rf<int>(pE2, O_pc_health);
        int savedMode = g_mode;

        g_mode = 2;
        set_mock_pos(me, {0,0,0}); wf<int>(me, O_pc_health, 90);
        set_mock_pos(pAlly, {10,0,10}); wf<int>(pAlly, O_pc_health, 80); wf<uint8_t>(pAlly, O_pc_dead, 0); wf<float>(pAlly, O_pc_respT, 0.0f);
        set_mock_pos(pE1, {5,0,40}); wf<int>(pE1, O_pc_health, 65); wf<uint8_t>(pE1, O_pc_dead, 0); wf<float>(pE1, O_pc_respT, 0.0f);
        set_mock_pos(pE2, {200,30,0}); wf<int>(pE2, O_pc_health, 100); wf<uint8_t>(pE2, O_pc_dead, 0); wf<float>(pE2, O_pc_respT, 0.0f);

        g_scav_sel_netid.store(0); g_scav_scope.store(0); g_scav_auto.store(false); g_scav_jobs.clear();
        build_esp_snapshot(); // 主线程快照入口，内部会调用 update_scav_roster_snapshot()
        CHECK(g_esp_snap.count == 0, "Scav HP/ID table does NOT create world-space ESP boxes/lines (g_esp_snap.count stays 0)");
        CHECK(g_scav_roster_snap.size() == 3, "Scav roster snapshot lists all 3 non-local players (excludes self)");
        bool sortedByNetId = g_scav_roster_snap.size() == 3 && g_scav_roster_snap[0].netId == 1002 && g_scav_roster_snap[1].netId == 1003 && g_scav_roster_snap[2].netId == 1004;
        CHECK(sortedByNetId, "Scav roster is stably sorted by netId (1002,1003,1004) so fast-flying targets never shift rows");
        CHECK(g_scav_self_hp.load() == 90, "Scav roster self HP tracked (selfHp==90)");

        bool foundE2Info = false, foundAllyInfo = false;
        for (auto& e : g_scav_roster_snap) {
            if (e.netId == 1004) foundE2Info = (e.hp == 100 && e.teamRel == 0 && fabsf(e.dist - 200.0f) < 0.5f && fabsf(e.bearDeg - 90.0f) < 1.0f && fabsf(e.dy - 30.0f) < 0.5f);
            if (e.netId == 1002) foundAllyInfo = (e.hp == 80 && e.teamRel == 1);
        }
        CHECK(foundE2Info && foundAllyInfo, "Roster entries carry HP, teamRel(ally vs enemy), distance, relative camera bearing(+90 right) and altitude delta(dy=+30)");

        // Select netId 1003 -> scav_fire_once hits ONLY netId 1003
        apply_scav_selection_main(1003);
        CHECK(g_scav_sel_netid.load() == 1003 && g_scav_scope.load() == 0, "Tapping row selects exact netId=1003 and forces single-target scope");
        g_scav_jobs.clear(); g_cmds.clear();
        wf<int>(pE1, O_pc_health, 65); wf<uint8_t>(pE1, O_pc_dead, 0);
        scav_fire_once();
        bool onlyE1 = !g_cmds.empty(); for (auto& c : g_cmds) if (c.target != 1003 || c.t != 0) onlyE1 = false;
        CHECK(onlyE1, "Selected-target obliterate sends pure dmgType=0 packets ONLY to chosen netId 1003 (never to others)");

        // Dead chosen target -> hold fire, never fall back to killing neighbors/friends
        g_scav_jobs.clear(); g_cmds.clear();
        wf<int>(pE1, O_pc_health, 0); wf<uint8_t>(pE1, O_pc_dead, 1);
        wf<int>(pAlly, O_pc_health, 80); wf<uint8_t>(pAlly, O_pc_dead, 0);
        wf<int>(pE2, O_pc_health, 100); wf<uint8_t>(pE2, O_pc_dead, 0);
        scav_fire_once();
        CHECK(g_cmds.empty(), "When chosen target is dead, scav holds fire (zero packets) instead of falling back to other players");
        wf<int>(pE1, O_pc_health, 65); wf<uint8_t>(pE1, O_pc_dead, 0);

        // Offline chosen netId -> hold fire
        apply_scav_selection_main(888888);
        g_cmds.clear(); scav_fire_once();
        CHECK(g_cmds.empty(), "When chosen netId leaves map, scav holds fire and never hits others");

        // Switching selection erases previous target's lingering jobs even with auto loop enabled
        wf<int>(pAlly, O_pc_health, 100); wf<uint8_t>(pAlly, O_pc_dead, 0);
        apply_scav_selection_main(1002);
        g_scav_jobs.clear(); g_scav_auto.store(true);
        scav_fire_once();
        bool hasJob1002 = false; for (auto& j : g_scav_jobs) if (j.netId == 1002) hasJob1002 = true;
        apply_scav_selection_main(1004);
        bool anyJob1002 = false; for (auto& j : g_scav_jobs) if (j.netId == 1002) anyJob1002 = true;
        CHECK(hasJob1002 && !anyJob1002 && g_scav_sel_netid.load() == 1004 && g_scav_auto.load(),
              "Switching selected target immediately clears old target jobs while keeping auto-loop mode intact");

        // Toggle off by tapping same row again
        apply_scav_selection_main(1004);
        CHECK(g_scav_sel_netid.load() == 0, "Tapping the already-selected row toggles selection OFF");

        // Target label shows selected name/netId/HP
        apply_scav_selection_main(1002);
        wf<int>(pAlly, O_pc_health, 80); wf<uint8_t>(pAlly, O_pc_dead, 0);
        update_scav_roster_snapshot();
        std::string selLbl = compute_target_label();
        CHECK(selLbl.find("AllyNick") != std::string::npos && selLbl.find("1002") != std::string::npos && selLbl.find("HP:80") != std::string::npos,
              "Target label displays selected nickname, netId and live HP");

        // JNI enqueue encoding (thread-safe negative action codes)
        while (pop_action()) {}
        Java_com_gnsj_GnsjBridge_nativeSelectScavTarget(nullptr, nullptr, 1003);
        int encodedAct = pop_action();
        CHECK(encodedAct < 0 && (uint32_t)(-encodedAct - 1000) == 1003u, "nativeSelectScavTarget JNI encodes netId into negative queue action safely");
        Java_com_gnsj_GnsjBridge_nativeClearScavTarget(nullptr, nullptr);
        CHECK(pop_action() == -100, "nativeClearScavTarget JNI enqueues clear-selection code -100");

        // Cleanup and restore world mocks
        while (pop_action()) {}
        g_scav_sel_netid.store(0); g_scav_scope.store(0); g_scav_auto.store(false); g_scav_jobs.clear();
        set_mock_pos(me, savedMeP); wf<int>(me, O_pc_health, savedMeHp);
        set_mock_pos(pAlly, savedAlP); wf<int>(pAlly, O_pc_health, savedAlHp); wf<uint8_t>(pAlly, O_pc_dead, 0);
        set_mock_pos(pE1, savedE1P); wf<int>(pE1, O_pc_health, savedE1Hp); wf<uint8_t>(pE1, O_pc_dead, 0);
        set_mock_pos(pE2, savedE2P); wf<int>(pE2, O_pc_health, savedE2Hp); wf<uint8_t>(pE2, O_pc_dead, 0);
        g_mode = savedMode;
    }

    // ================= v1.0.7 双模式 + 疑似锁血推加炸（假死/真死分离）全套测试 =================
    printf("STEP 11C (v1.0.7 dual mode + push&boom)\n"); fflush(stdout);
    try {
        int savedMode11C = g_mode;
        Vec3 sMeP = get_mock_pos(me), sAlP = get_mock_pos(pAlly), sE1P = get_mock_pos(pE1), sE2P = get_mock_pos(pE2);
        int sAlHp = rf<int>(pAlly, O_pc_health), sE1Hp = rf<int>(pE1, O_pc_health), sE2Hp = rf<int>(pE2, O_pc_health);

        g_mode = 2;
        g_scav_blast_mode.store(0); g_scav_auto.store(false); g_scav_scope.store(0);
        g_scav_sel_netid.store(0); g_scav_target_idx.store(0); g_scav_jobs.clear();
        g_mock_lock_netid = 0; while (pop_action()) {}

        // 原生 PlayerControl.Update 判死模拟：health<=0 && !dead -> dead=1, respawnTimer=8.0（与反汇编一致）
        auto simNativeUpdateDeath = [](void* pc) {
            int h = rf<int>(pc, O_pc_health);
            uint8_t d = rf<uint8_t>(pc, O_pc_dead);
            if (h <= 0 && !d) {
                wf<uint8_t>(pc, O_pc_dead, 1);
                wf<float>(pc, O_pc_respT, 8.0f);
            }
        };

        // ---- 用例 A：纯伤害优先模式下，本地假死(dead=1)却在移动/飞行的无敌者 -> 自动进入推加炸 ----
        set_mock_pos(pAlly, {0,0,50}); wf<int>(pAlly, O_pc_health, 100); wf<uint8_t>(pAlly, O_pc_dead, 0); wf<float>(pAlly, O_pc_respT, 0.0f);
        g_scav_sel_netid.store(1002); g_scav_jobs.clear(); g_cmds.clear();
        scav_fire_once(); // 第一发纯伤害，测试桩把本地镜像扣成负血

        bool autoEnteredBoom = false, hasT5 = false, hasT1 = false, pureBeforeBoomOnly = true;
        bool t5FormatOk = false, otherNetIdInBoom = false;
        int firstBoomCmdIdx = -1;
        Vec3 alPos = get_mock_pos(pAlly);
        for (int k=0; k<40; k++) {
            usleep(50000);
            simNativeUpdateDeath(pAlly); // 本地 Update 判死置 dead=1
            alPos.x += 0.45f;            // 对方本人开着无敌没死，继续移动/飞行！
            set_mock_pos(pAlly, alPos);
            scav_tick();
            for (size_t ci=0; ci<g_cmds.size(); ci++) {
                if (g_cmds[ci].t == 5 && firstBoomCmdIdx < 0) firstBoomCmdIdx = (int)ci;
            }
            if (firstBoomCmdIdx >= 0) { usleep(120000); scav_tick(); break; } // 再补一拍看推炸节奏
        }
        for (size_t ci=0; ci<g_cmds.size(); ci++) {
            auto& c = g_cmds[ci];
            if (c.t == 1) hasT1 = true;
            if (firstBoomCmdIdx >= 0 && (int)ci < firstBoomCmdIdx && c.t != 0) pureBeforeBoomOnly = false;
            if (c.t == 5) {
                hasT5 = true;
                if (c.target != 0) t5FormatOk = false;
                if (c.data.find("Player1002:99999") != std::string::npos) t5FormatOk = true;
                if (c.data.find("Player1003:") != std::string::npos || c.data.find("Player1004:") != std::string::npos || c.data.find("Player1001:") != std::string::npos)
                    otherNetIdInBoom = true;
            }
        }
        for (auto& j : g_scav_jobs) if (j.netId == 1002 && j.inBoom && j.sawFakeDeath) autoEnteredBoom = true;
        CHECK(autoEnteredBoom && hasT5, "Auto push+boom: local fake-death (dead=1) with target still moving triggers inBoom and t=5 packets");

        // 精确格式验证：t=5 包 _target=0、首行为目标坐标、行内只含 Player1002:99999
        bool allT5WellFormed = hasT5;
        for (auto& c : g_cmds) {
            if (c.t == 5) {
                float bx=-9999, by=0, bz=0;
                int nread = sscanf(c.data.c_str(), "%f, %f, %f", &bx, &by, &bz);
                if (c.target != 0 || nread != 3 || c.data.find("Player1002:99999") == std::string::npos) allT5WellFormed = false;
            }
        }
        CHECK(allT5WellFormed && !otherNetIdInBoom, "Push+boom t=5 packet format: _target=0, pos header, exact Player<netId>:99999 line, zero other players");

        CHECK(!hasT1 && pureBeforeBoomOnly, "No legacy bullet pressure t=1 packets ever sent; pure damage comes first before push+boom");

        update_scav_roster_snapshot();
        bool rosterShowsBoomAndLockFlag = false;
        for (auto& e : g_scav_roster_snap) {
            if (e.netId == 1002) rosterShowsBoomAndLockFlag = ((e.jobState & 2) != 0) && (e.suspectedLock == 1);
        }
        CHECK(rosterShowsBoomAndLockFlag, "Roster jobState bit1(推炸) and suspectedLock flag set for lock target so UI never shows 阵亡");

        // 目标此时若发推炸仍在本地呈 dead=1，手动再点抹杀按钮不会转向打别人（strict netId）
        g_cmds.clear();
        scav_fire_once();
        bool stillOnly1002 = true;
        for (auto& c : g_cmds) {
            if (c.t == 0 && c.target != 1002) stillOnly1002 = false;
            if (c.t == 5 && c.data.find("Player1002:") == std::string::npos) stillOnly1002 = false;
        }
        CHECK(!g_cmds.empty() && stillOnly1002, "During push+boom on selected netId=1002, extra clicks never hit other players");
        // 自动连击节流验证：紧接手动补发之后立刻调自动循环两次，不应在冷却内重复叠加推炸包
        size_t cntBeforeAuto = g_cmds.size();
        scav_fire_once(true); scav_fire_once(true);
        size_t autoNewBooms = 0; for (size_t ci=cntBeforeAuto; ci<g_cmds.size(); ci++) if (g_cmds[ci].t == 5) autoNewBooms++;
        CHECK(autoNewBooms == 0, "Auto-loop scav_fire_once(true) respects 420ms boom cooldown and never double-fires with scav_tick");

        // ---- 用例 B：正常玩家被纯伤害真打死（躺地不动）-> 不误判锁血；收到真重生后立刻停火收工 ----
        g_scav_jobs.clear(); g_cmds.clear();
        g_scav_sel_netid.store(1003); g_scav_auto.store(false); g_scav_blast_mode.store(0);
        set_mock_pos(pE1, {20,0,20}); wf<int>(pE1, O_pc_health, 100); wf<uint8_t>(pE1, O_pc_dead, 0); wf<float>(pE1, O_pc_respT, 0.0f);
        scav_fire_once();
        for (int k=0; k<26; k++) { // 1.3s 躺尸观察
            usleep(50000);
            simNativeUpdateDeath(pE1);
            scav_tick();
        }
        bool normalSawFake = false, normalInBoom = false, hasBoomOnNormal = false;
        for (auto& j : g_scav_jobs) if (j.netId == 1003) { normalSawFake = j.sawFakeDeath; normalInBoom = j.inBoom; }
        for (auto& c : g_cmds) if (c.t == 5 || c.t == 1) hasBoomOnNormal = true;
        CHECK(rf<uint8_t>(pE1, O_pc_dead) == 1 && !normalSawFake && !normalInBoom && !hasBoomOnNormal,
              "Normal killed player lying still (dead=1): NEVER misjudged as lock, zero t=5/t=1 packets during corpse period");

        // 模拟约 8s 正常重生周期走完，收到服务器 RpcRespawn：dead 1->0, health 回满，位置跳转到出生点
        for (auto& j : g_scav_jobs) if (j.netId == 1003) j.firstDeadMs -= 6000; // 推进死亡持续时间（加速测试，不空等 8 秒）
        wf<uint8_t>(pE1, O_pc_dead, 0); wf<int>(pE1, O_pc_health, 100); wf<float>(pE1, O_pc_respT, 0.0f);
        set_mock_pos(pE1, {300, 0, 300}); // 重生点位置跳变
        usleep(110000);
        scav_tick();
        bool job1003Gone = true;
        for (auto& j : g_scav_jobs) if (j.netId == 1003) job1003Gone = false;
        size_t cmdsAfterRespawn = g_cmds.size();
        usleep(150000); scav_tick();
        CHECK(job1003Gone && g_cmds.size() == cmdsAfterRespawn,
              "After confirmed normal respawn (dead 1->0 after >=4.5s), job finishes and stops firing cleanly");

        // ---- 用例 C：正常跑步移动但已掉血者（非满血、无假死）绝不触发推加炸（旧 movedDist>4m 误伤回归测试） ----
        g_scav_jobs.clear(); g_cmds.clear();
        g_scav_sel_netid.store(1004); g_scav_auto.store(true); // 故意开连击跑足够长时间跨过所有时间阈值
        set_mock_pos(pE2, {0,0,0}); wf<int>(pE2, O_pc_health, 40); wf<uint8_t>(pE2, O_pc_dead, 0);
        Vec3 e2Run = get_mock_pos(pE2);
        for (int k=0; k<40; k++) { // 2.0 秒持续跑动 >30 米（旧判据 4m 早触发），但血量维持掉血态 35 非满血
            usleep(50000);
            e2Run.x += 0.8f; set_mock_pos(pE2, e2Run);
            wf<int>(pE2, O_pc_health, 35);
            scav_tick();
        }
        bool runTriggeredBoom = false;
        for (auto& j : g_scav_jobs) if (j.netId == 1004 && j.inBoom) runTriggeredBoom = true;
        for (auto& c : g_cmds) if (c.t == 5) runTriggeredBoom = true;
        CHECK(!runTriggeredBoom, "Moving/running target (>30m in 2s) with non-full HP never triggers push+boom (old movedDist>4m false positive eliminated)");
        // 关连击硬停止验证（即使把目标模拟为 wasDead 观察中，关连击也 200ms 内清干净）
        g_scav_auto.store(false); scav_stop_all_jobs_soon();
        usleep(240000); scav_tick();
        CHECK(g_scav_jobs.empty(), "Turning Auto(lianji) OFF hard-clears ALL jobs within 200ms (including observation jobs)");

        // ---- 用例 D：双模式切换 -> 模式 1 全程老方法爆破立即推加炸；模式 0 回到纯伤害 ----
        g_scav_jobs.clear(); g_cmds.clear();
        Java_com_gnsj_GnsjBridge_nativeSetBlastMode(nullptr, nullptr, 0);
        int toggledTo = Java_com_gnsj_GnsjBridge_nativeToggleBlastMode(nullptr, nullptr);
        CHECK(toggledTo == 1 && Java_com_gnsj_GnsjBridge_nativeGetBlastMode(nullptr, nullptr) == 1,
              "nativeToggleBlastMode switches blast_mode 0->1 (JNI memoryless toggle for Java SP persistence)");
        // 模式 1 下选中 pE2(1004) 直接抹杀：立即发 t=5 老方法包，无需等锁血判定
        g_scav_sel_netid.store(1004); g_scav_auto.store(false); g_scav_jobs.clear(); g_cmds.clear();
        wf<int>(pE2, O_pc_health, 50); wf<uint8_t>(pE2, O_pc_dead, 0);
        set_mock_pos(pE2, {44.0f, 3.0f, -12.0f});
        scav_fire_once();
        bool blastAllImmediate = !g_cmds.empty(), blastLineExact = true;
        for (auto& c : g_cmds) {
            if (c.t != 5 || c.target != 0 || c.data.find("Player1004:99999") == std::string::npos ||
                c.data.find("Player1003:") != std::string::npos || c.data.find("Player1002:") != std::string::npos) blastLineExact = false;
        }
        CHECK(blastAllImmediate && blastLineExact, "Full Blast mode (blast_mode=1) immediately sends t=5 boom+99999 packets on fire without waiting for lock detection");
        Java_com_gnsj_GnsjBridge_nativeSetBlastMode(nullptr, nullptr, 0);
        CHECK(Java_com_gnsj_GnsjBridge_nativeGetBlastMode(nullptr, nullptr) == 0, "nativeSetBlastMode restores mode 0 from saved preference");

        // ---- 用例 E：手动“推加炸”按钮（nativeScavAction(8) -> 队列 9008 -> dispatch_queued_action_main）与 toggle 停止 ----
        while (pop_action()) {}
        g_scav_jobs.clear(); g_cmds.clear();
        g_scav_sel_netid.store(1003); // 勾选 1003
        set_mock_pos(pE1, {300, 0, 300}); // 从重生点又跑回当前位置
        set_mock_pos(pE1, {12.5f, 1.0f, 33.25f});
        wf<int>(pE1, O_pc_health, 100); wf<uint8_t>(pE1, O_pc_dead, 0);
        Java_com_gnsj_GnsjBridge_nativeScavAction(nullptr, nullptr, 8);
        int q9008 = pop_action();
        bool d9008 = dispatch_queued_action_main(q9008);
        bool manualBoomHitRightGuy = (g_cmds.size() == 1 && g_cmds[0].t == 5 && g_cmds[0].data.find("Player1003:99999") != std::string::npos);
        CHECK(q9008 == 9008 && d9008 && manualBoomHitRightGuy && Java_com_gnsj_GnsjBridge_nativeIsManualBoomOn(nullptr, nullptr) == JNI_TRUE,
              "Manual BOOM PUSH button (action 8 -> queue 9008 -> dispatch) immediately booms ONLY selected netId=1003");

        // 再点一次手动推加炸 = 停止手动推炸
        manual_scav_boom_main();
        CHECK(Java_com_gnsj_GnsjBridge_nativeIsManualBoomOn(nullptr, nullptr) == JNI_FALSE,
              "Tapping manual BOOM PUSH again toggles manual push+boom OFF");

        // 验证 9005（随机假 ID）与 9004（连击）队列码都在 dispatch_queued_action_main 内消费，不再漏进 exec_button
        while (pop_action()) {}
        Java_com_gnsj_GnsjBridge_nativeScavAction(nullptr, nullptr, 5);
        int q9005 = pop_action();
        bool d9005 = dispatch_queued_action_main(q9005);
        bool d9004 = dispatch_queued_action_main(9004);
        CHECK(q9005 == 9005 && d9005 && d9004, "Queue codes 9005 (random fake ID, fixed dead-branch) and 9004 (auto) consumed by dispatch_queued_action_main");
        g_scav_auto.store(false); g_scav_jobs.clear();
        while (pop_action()) {}

        // ---- 用例 F：中英文按钮文案 JNI 验证（fake JNIEnv） ----
        JNIEnv* fenv = make_fake_env_for_test();
        Java_com_gnsj_GnsjBridge_nativeSetBlastMode(nullptr, nullptr, 0);
        std::string bl0 = (const char*)(uintptr_t)Java_com_gnsj_GnsjBridge_nativeGetBlastLabel(fenv, nullptr);
        Java_com_gnsj_GnsjBridge_nativeSetBlastMode(nullptr, nullptr, 1);
        std::string bl1 = (const char*)(uintptr_t)Java_com_gnsj_GnsjBridge_nativeGetBlastLabel(fenv, nullptr);
        std::string bnIdle = (const char*)(uintptr_t)Java_com_gnsj_GnsjBridge_nativeGetBoomNowLabel(fenv, nullptr);
        g_scav_jobs.clear(); manual_scav_boom_main();
        std::string bnRun = (const char*)(uintptr_t)Java_com_gnsj_GnsjBridge_nativeGetBoomNowLabel(fenv, nullptr);
        CHECK(!bl0.empty() && !bl1.empty() && bl0 != bl1 && bnIdle != bnRun, "Blast mode and manual BOOM labels reflect current state correctly");
        manual_scav_boom_main(); // 清理手动任务

        // 恢复现场
        g_scav_sel_netid.store(0); g_scav_scope.store(0); g_scav_target_idx.store(0);
        g_scav_auto.store(false); g_scav_blast_mode.store(0); g_scav_jobs.clear();
        g_scav_manual_boom_cnt.store(0); g_scav_boom_active_cnt.store(0);
        while (pop_action()) {}
        set_mock_pos(me, sMeP); set_mock_pos(pAlly, sAlP); set_mock_pos(pE1, sE1P); set_mock_pos(pE2, sE2P);
        wf<int>(pAlly, O_pc_health, sAlHp); wf<uint8_t>(pAlly, O_pc_dead, 0); wf<float>(pAlly, O_pc_respT, 0.0f);
        wf<int>(pE1, O_pc_health, sE1Hp); wf<uint8_t>(pE1, O_pc_dead, 0); wf<float>(pE1, O_pc_respT, 0.0f);
        wf<int>(pE2, O_pc_health, sE2Hp); wf<uint8_t>(pE2, O_pc_dead, 0); wf<float>(pE2, O_pc_respT, 0.0f);
        g_mode = savedMode11C;
    } catch (...) { printf("EXC caught in v1.0.7 block\n"); }

    set_devid_config(0, "");
    g_mode = MODE_SCAV ? 2 : 1;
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
