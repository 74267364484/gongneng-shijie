#pragma once
#include <cstdint>

// 控件类型（内部标记，不直接暴露给菜单模板）
enum CtrlType { CT_TOGGLE = 1, CT_SEEK = 2, CT_BUTTON = 3, CT_SPINNER = 4, CT_INPUT = 5 };

// 功能 ID（与菜单 id 一致；号段本身也可辅助判断类型）
enum FID {
    // 移动
    F_SPEED = 1001, F_SLOW = 1002, F_SLIDE = 1003, F_INFJUMP = 1004, F_LOWG = 1005,
    F_FLY = 1006, F_WALLCLIP = 1007, F_MODELCLIP = 1008, F_SINK = 1009,
    F_CUSTRES = 1010, F_AIRRES = 1011,
    S_SPEED = 2001,
    T_TPXYZ = 5001, T_RESPAWNXYZ = 5002,
    B_TPXYZ = 3001, B_TP_FWD = 3002, B_SETRESPAWNHERE = 3003, B_SINKNOW = 3004,

    // 透视与瞄准
    F_ESP = 1101, F_ESPLINE = 1102, F_ESPBONE = 1103, F_ESPHP = 1104, F_ESPDIR = 1105,
    F_ESPALLY = 1106, F_ESPNPC = 1107, F_ESPVEH = 1108,
    F_SILENTAIM = 1109, F_AIMHEAD = 1110, F_AIMNPC = 1111, F_AUTOFIRE = 1112,
    F_WIDEFOV = 1113, F_NOSCOPETUNNEL = 1114, F_NORECOIL = 1115, F_NOSPREAD = 1116,
    F_NOSHAKE = 1117, F_NOSUPPRESS = 1118,
    S_AIMFOV = 2002, S_FOV = 2003,

    // 战斗
    F_GOD = 1201, F_ONEHIT = 1202, F_DMGMUL = 1203, F_NODIST = 1204, F_AUTOAOK = 1205,
    F_AOE_NPC = 1206, F_AOE_VEH = 1207, F_FASTHEAL = 1208, F_HEALNOCd = 1209,
    F_INSTREPAIR = 1210, F_VEHGOD = 1211, F_SKIPDEPLOY = 1212,
    S_DMGMUL = 2004, S_AOK_INT = 2009,
    B_AOKNOW = 3014, B_NUKEALL = 3015,

    // 武器道具
    F_INFAMMO = 1301, F_NORELOAD = 1302, F_RAPIDFIRE = 1303, F_NOOVERHEAT = 1304,
    F_CROSSCLASS = 1305, F_CROSSTEAM = 1306, F_INFGRENADE = 1307, F_AUTOGRENADE = 1308,
    F_EXPSPAM = 1309, F_ITEMABUSE = 1310,
    S_FIRERATE = 2005, S_GRENADEINT = 2006, S_EXPINT = 2007,
    B_TEAMRED = 3016, B_TEAMBLUE = 3017, B_APPLYCLASS = 3018, B_GIVEWEAPON = 3019,
    B_PICKNEARWEAPON = 3020, B_THROWGRENADE = 3021, B_GRENADE10 = 3022, B_EXPNOW = 3023,
    S_CLASSSEL = 4001, S_WEAPONSEL = 4002,

    // 载具
    F_ANYSEAT = 1401, F_TURRETAIM = 1402, F_TANKFIRE = 1403, F_VEHFLY = 1404,
    S_TANKINT = 2008,
    B_ENTERNEARVEH = 3025, B_VEHTPXYZ = 3026, B_VEHTPFWD = 3027,

    // 地图与网络
    F_ANTIKICK = 1501,
    F_DEVID_FAKE = 1502,
    F_AUTORESCUE = 1601,
    S_DEVID_MODE = 4003,
    T_DEVID_STR = 5005,
    T_MAPDATA = 5003, T_SPAWNSTR = 5004,
    B_INJECTMAP = 3028, B_SPAWNOBJ = 3029, B_COVERING = 3030, B_DUMPPREFABS = 3031, B_SPAWNVEH = 3032,
    B_ONLINE_REFRESH = 3033,
};

struct MenuRow {
    int id;            // 负数表示 Category 头（cat 索引在 cat 字段）
    int type;          // CtrlType（Category 行为 0）
    int cat;           // 分类编号 0..5
    int defB;          // Toggle 默认值
    int minV;          // SeekBar min（也是默认值）/ Spinner 默认索引（0）
    int maxV;          // SeekBar max
    const char* en;    // 英文标签（不能含 '_'）
    const char* zh;    // 中文标签（不能含 '_'）
    const char* opts;  // Spinner 选项（逗号分隔，不能含 '_'），其他为 nullptr
    const char* defStr;// InputText 默认字符串，其他为 nullptr
};

static const char* const kCatEN[] = {
    "Movement", "ESP & Aim", "Combat", "Weapons & Items", "Vehicles", "Map & Network"
};
static const char* const kCatZH[] = {
    "移动", "透视与瞄准", "战斗", "武器道具", "载具", "地图与网络"
};

// 注意：所有 en/zh 标签内严禁包含下划线 '_'，严禁包含字符串 "_True"
static const MenuRow kMenu[] = {
    // ---- 移动 ----
    { -1, 0, 0, 0,0,0, "", "", nullptr, nullptr },
    { F_SPEED, CT_TOGGLE, 0, 0,0,0, "Speed Boost", "加速", nullptr, nullptr },
    { S_SPEED, CT_SEEK, 0, 0,150,1000, "Speed Mult (%) min=150", "加速倍率%", nullptr, nullptr },
    { F_SLOW, CT_TOGGLE, 0, 0,0,0, "Slow Down (use without Speed)", "减速(关闭加速后生效)", nullptr, nullptr },
    { F_SLIDE, CT_TOGGLE, 0, 0,0,0, "Slide Boost", "滑步加速", nullptr, nullptr },
    { F_INFJUMP, CT_TOGGLE, 0, 0,0,0, "Infinite Jump", "无限跳", nullptr, nullptr },
    { F_LOWG, CT_TOGGLE, 0, 0,0,0, "Low Gravity", "低重力", nullptr, nullptr },
    { F_FLY, CT_TOGGLE, 0, 0,0,0, "Fly (hover when idle)", "飞天(松手悬浮/方向键飞)", nullptr, nullptr },
    { F_WALLCLIP, CT_TOGGLE, 0, 0,0,0, "Wall Noclip (disables collision)", "穿墙(关碰撞体慎用)", nullptr, nullptr },
    { F_MODELCLIP, CT_TOGGLE, 0, 0,0,0, "Pass Through Players Only", "穿人(只穿玩家不穿地形)", nullptr, nullptr },
    { F_SINK, CT_TOGGLE, 0, 0,0,0, "Ground Sink Mode", "钻地模式(持续下潜)", nullptr, nullptr },
    { B_SINKNOW, CT_BUTTON, 0, 0,0,0, "Sink Down 8m Now", "立即下钻8米", nullptr, nullptr },
    { T_TPXYZ, CT_INPUT, 0, 0,0,0, "Teleport XYZ (x,y,z)", "瞬移坐标x,y,z", nullptr, "0,30,0" },
    { B_TPXYZ, CT_BUTTON, 0, 0,0,0, "Teleport to XYZ", "瞬移到指定坐标", nullptr, nullptr },
    { B_TP_FWD, CT_BUTTON, 0, 0,0,0, "Teleport Forward 30m", "瞬移到前方30米", nullptr, nullptr },
    { F_CUSTRES, CT_TOGGLE, 0, 0,0,0, "Custom Respawn Point", "任意点复活(自定义坐标)", nullptr, nullptr },
    { T_RESPAWNXYZ, CT_INPUT, 0, 0,0,0, "Respawn XYZ (x,y,z)", "复活点坐标x,y,z", nullptr, "0,50,0" },
    { B_SETRESPAWNHERE, CT_BUTTON, 0, 0,0,0, "Save Current Pos as Respawn", "把当前位置设为复活点", nullptr, nullptr },
    { F_AIRRES, CT_TOGGLE, 0, 0,0,0, "Air Respawn (+80m once)", "空中复活(重生抬高80米)", nullptr, nullptr },
    { F_AUTORESCUE, CT_TOGGLE, 0, 1,0,0, "Anti-Fall-Out Auto Rescue", "防掉出地图(异常坠落拉回安全点)", nullptr, nullptr },

    // ---- 透视与瞄准 ----
    { -1, 0, 1, 0,0,0, "", "", nullptr, nullptr },
    { F_ESP, CT_TOGGLE, 1, 1,0,0, "Full Map ESP", "全图透视总开关", nullptr, nullptr },
    { F_ESPLINE, CT_TOGGLE, 1, 1,0,0, "ESP Snap Lines", "透视连线", nullptr, nullptr },
    { F_ESPBONE, CT_TOGGLE, 1, 1,0,0, "ESP Skeleton", "骨骼透视", nullptr, nullptr },
    { F_ESPHP, CT_TOGGLE, 1, 1,0,0, "ESP HP & Distance", "显示血量和距离", nullptr, nullptr },
    { F_ESPDIR, CT_TOGGLE, 1, 1,0,0, "ESP Facing Direction", "显示朝向", nullptr, nullptr },
    { F_ESPALLY, CT_TOGGLE, 1, 1,0,0, "ESP Show Allies", "透视显示队友", nullptr, nullptr },
    { F_ESPNPC, CT_TOGGLE, 1, 1,0,0, "ESP Show NPCs", "透视显示NPC", nullptr, nullptr },
    { F_ESPVEH, CT_TOGGLE, 1, 1,0,0, "ESP Show Vehicles", "透视显示载具", nullptr, nullptr },
    { F_SILENTAIM, CT_TOGGLE, 1, 1,0,0, "Silent Aimbot", "静默自瞄", nullptr, nullptr },
    { F_AIMHEAD, CT_TOGGLE, 1, 1,0,0, "Aim at Head (off=Chest)", "自瞄瞄头(关则瞄胸)", nullptr, nullptr },
    { F_AIMNPC, CT_TOGGLE, 1, 1,0,0, "Aimbot Includes NPC", "自瞄包含NPC", nullptr, nullptr },
    { S_AIMFOV, CT_SEEK, 1, 0,150,600, "Aimbot FOV Radius px", "自瞄范围半径(像素)", nullptr, nullptr },
    { F_AUTOFIRE, CT_TOGGLE, 1, 0,0,0, "Aimbot Auto Fire", "自瞄自动开火", nullptr, nullptr },
    { F_WIDEFOV, CT_TOGGLE, 1, 1,0,0, "Wide FOV (Super Wide Angle)", "超广角视野", nullptr, nullptr },
    { S_FOV, CT_SEEK, 1, 0,100,170, "FOV Angle deg", "视野角度FOV", nullptr, nullptr },
    { F_NOSCOPETUNNEL, CT_TOGGLE, 1, 1,0,0, "Remove Scope Limits", "去除瞄准镜限制", nullptr, nullptr },
    { F_NORECOIL, CT_TOGGLE, 1, 1,0,0, "No Recoil", "无后坐力", nullptr, nullptr },
    { F_NOSPREAD, CT_TOGGLE, 1, 1,0,0, "No Spread", "无散布", nullptr, nullptr },
    { F_NOSHAKE, CT_TOGGLE, 1, 1,0,0, "No Camera Shake", "无镜头抖动", nullptr, nullptr },
    { F_NOSUPPRESS, CT_TOGGLE, 1, 1,0,0, "No Suppression", "无压制效果", nullptr, nullptr },

    // ---- 战斗 ----
    { -1, 0, 2, 0,0,0, "", "", nullptr, nullptr },
    { F_GOD, CT_TOGGLE, 2, 1,0,0, "God Mode (Blocks Bullets/Blasts)", "无敌(挡子弹爆炸·坠亡可重生)", nullptr, nullptr },
    { F_ONEHIT, CT_TOGGLE, 2, 1,0,0, "One Hit Kill", "秒杀", nullptr, nullptr },
    { F_DMGMUL, CT_TOGGLE, 2, 1,0,0, "Damage Multiplier", "伤害倍增", nullptr, nullptr },
    { S_DMGMUL, CT_SEEK, 2, 0,200,1000, "Damage Mult (%) min=200", "伤害倍率%", nullptr, nullptr },
    { F_NODIST, CT_TOGGLE, 2, 1,0,0, "Ignore Distance", "无视距离", nullptr, nullptr },
    { B_AOKNOW, CT_BUTTON, 2, 0,0,0, "Mass Kill Enemies NOW", "一键全图群杀敌人", nullptr, nullptr },
    { B_NUKEALL, CT_BUTTON, 2, 0,0,0, "Kill All Non-Local Players+NPC", "一键清场(非本地玩家和NPC)", nullptr, nullptr },
    { F_AUTOAOK, CT_TOGGLE, 2, 0,0,0, "Auto Mass Kill Loop", "自动群杀(按间隔)", nullptr, nullptr },
    { S_AOK_INT, CT_SEEK, 2, 0,30,200, "Auto Kill Interval (0.1s)", "自动群杀间隔(0.1秒)", nullptr, nullptr },
    { F_AOE_NPC, CT_TOGGLE, 2, 1,0,0, "Hit NPCs in AoE", "群杀包含打NPC", nullptr, nullptr },
    { F_AOE_VEH, CT_TOGGLE, 2, 1,0,0, "Hit Vehicles in AoE", "群杀包含打载具", nullptr, nullptr },
    { F_FASTHEAL, CT_TOGGLE, 2, 0,0,0, "Fast Health Regen", "快速回血", nullptr, nullptr },
    { F_HEALNOCd, CT_TOGGLE, 2, 0,0,0, "No Heal Cooldown", "回血无冷却", nullptr, nullptr },
    { F_INSTREPAIR, CT_TOGGLE, 2, 1,0,0, "Instant Vehicle Repair", "秒修车", nullptr, nullptr },
    { F_VEHGOD, CT_TOGGLE, 2, 1,0,0, "Vehicle God Mode", "载具无敌", nullptr, nullptr },
    { F_SKIPDEPLOY, CT_TOGGLE, 2, 0,0,0, "Skip Safe Deploy Timer (Risky)", "无视安全部署倒计时(慎用)", nullptr, nullptr },

    // ---- 武器道具 ----
    { -1, 0, 3, 0,0,0, "", "", nullptr, nullptr },
    { F_INFAMMO, CT_TOGGLE, 3, 1,0,0, "Infinite Ammo", "无限弹药", nullptr, nullptr },
    { F_NORELOAD, CT_TOGGLE, 3, 1,0,0, "No Reload Needed", "无需换弹", nullptr, nullptr },
    { F_RAPIDFIRE, CT_TOGGLE, 3, 1,0,0, "Rapid Fire (Insta Shoot)", "秒射(极速射击)", nullptr, nullptr },
    { S_FIRERATE, CT_SEEK, 3, 0,200,2000, "Fire Rate Mult (%)", "射速倍率%", nullptr, nullptr },
    { F_NOOVERHEAT, CT_TOGGLE, 3, 1,0,0, "No Overheat", "无过热", nullptr, nullptr },
    { F_CROSSCLASS, CT_TOGGLE, 3, 1,0,0, "Any Weapon (Cross Class)", "任意武器跨职业拿装备", nullptr, nullptr },
    { F_CROSSTEAM, CT_TOGGLE, 3, 1,0,0, "Cross Team Equipment", "跨阵营拿装备", nullptr, nullptr },
    { B_TEAMRED, CT_BUTTON, 3, 0,0,0, "Switch Team to Red", "切换到红队(Red)", nullptr, nullptr },
    { B_TEAMBLUE, CT_BUTTON, 3, 0,0,0, "Switch Team to Blue", "切换到蓝队(Blue)", nullptr, nullptr },
    { S_CLASSSEL, CT_SPINNER, 3, 0,0,0, "Class Select", "选择职业", "Assault,Medic,Support,Scout,Tanker", nullptr },
    { B_APPLYCLASS, CT_BUTTON, 3, 0,0,0, "Apply Selected Class", "应用选中的职业", nullptr, nullptr },
    { S_WEAPONSEL, CT_SPINNER, 3, 0,0,0, "Weapon Model Select", "选择武器型号", "M1915,M1 Garand,MP40,Kar98k,STG 44,MG42,Sten,MG34,M2 Browning,Welrod,Thompson M1A1,M3 Grease Gun,Walther P38,BAR 1918A2,VG15,Mosin Nagant,Lee Enfield I,PPSh 41,Lee Enfield IV", nullptr },
    { B_GIVEWEAPON, CT_BUTTON, 3, 0,0,0, "Give Selected Weapon Now", "发放选中的任意武器", nullptr, nullptr },
    { B_PICKNEARWEAPON, CT_BUTTON, 3, 0,0,0, "Pick Up Nearest Dropped Weapon", "捡起地上最近武器", nullptr, nullptr },
    { F_INFGRENADE, CT_TOGGLE, 3, 1,0,0, "Infinite Grenades", "无限手雷", nullptr, nullptr },
    { B_THROWGRENADE, CT_BUTTON, 3, 0,0,0, "Throw Grenade Now", "立即丢一颗雷", nullptr, nullptr },
    { F_AUTOGRENADE, CT_TOGGLE, 3, 0,0,0, "Auto Grenade Throw Loop", "手雷连丢(按间隔)", nullptr, nullptr },
    { S_GRENADEINT, CT_SEEK, 3, 0,250,2000, "Grenade Loop Interval ms", "连丢间隔(毫秒)", nullptr, nullptr },
    { F_EXPSPAM, CT_TOGGLE, 3, 0,0,0, "Explosion Spam Loop (Digs Ground)", "爆炸刷屏(会炸地形慎用)", nullptr, nullptr },
    { S_EXPINT, CT_SEEK, 3, 0,250,2000, "Explosion Spam Interval ms", "爆炸刷屏间隔(毫秒)", nullptr, nullptr },
    { B_EXPNOW, CT_BUTTON, 3, 0,0,0, "Explosion Fireworks (Digs Ground)", "引爆烟花(会炸地形慎用)", nullptr, nullptr },
    { F_ITEMABUSE, CT_TOGGLE, 3, 1,0,0, "Item & Pickup Abuse", "道具和拾取物滥用", nullptr, nullptr },

    // ---- 载具 ----
    { -1, 0, 4, 0,0,0, "", "", nullptr, nullptr },
    { F_ANYSEAT, CT_TOGGLE, 4, 1,0,0, "Any Vehicle Seat (Steal Seat)", "任意上车/任意座位/抢座", nullptr, nullptr },
    { B_ENTERNEARVEH, CT_BUTTON, 4, 0,0,0, "Enter Nearest Vehicle Any Seat", "立刻上最近的载具(任意座位)", nullptr, nullptr },
    { F_TURRETAIM, CT_TOGGLE, 4, 1,0,0, "Turret Aimbot", "炮塔自瞄", nullptr, nullptr },
    { F_TANKFIRE, CT_TOGGLE, 4, 1,0,0, "Infinite Cannon Fire (Fast)", "无限炮击秒射", nullptr, nullptr },
    { S_TANKINT, CT_SEEK, 4, 0,120,1000, "Cannon Fire Interval ms", "炮击间隔(毫秒)", nullptr, nullptr },
    { F_VEHFLY, CT_TOGGLE, 4, 0,0,0, "Vehicle Fly (Hover when idle)", "飞车(悬浮加方向飞行)", nullptr, nullptr },
    { B_VEHTPXYZ, CT_BUTTON, 4, 0,0,0, "Teleport Vehicle to XYZ Input", "载具瞬移到输入坐标", nullptr, nullptr },
    { B_VEHTPFWD, CT_BUTTON, 4, 0,0,0, "Teleport Vehicle Forward 30m", "载具瞬移到前方30米", nullptr, nullptr },

    // ---- 地图与网络 ----
    { -1, 0, 5, 0,0,0, "", "", nullptr, nullptr },
    { B_ONLINE_REFRESH, CT_BUTTON, 5, 0,0,0, "Unban and Refresh Online (No Local Match)", "解封并刷新联机(免进单机)", nullptr, nullptr },
    { F_ANTIKICK, CT_TOGGLE, 5, 1,0,0, "Anti-Kick & Rate Guard", "防踢与反检测保护", nullptr, nullptr },
    { F_DEVID_FAKE, CT_TOGGLE, 5, 0,0,0, "Fake Device ID (Network Report)", "伪造上报设备ID", nullptr, nullptr },
    { S_DEVID_MODE, CT_SPINNER, 5, 0,0,0, "Device ID Mode", "设备ID模式", "Random Each Match,Custom Fixed", nullptr },
    { T_DEVID_STR, CT_INPUT, 5, 0,0,0, "Custom Device ID String", "自定义设备ID字符串", nullptr, "" },
    { T_MAPDATA, CT_INPUT, 5, 0,0,0, "Custom Map Data (use ; between rows)", "自定义图数据(行用分号分隔)", nullptr, "" },
    { B_INJECTMAP, CT_BUTTON, 5, 0,0,0, "Inject Custom Map Data", "注入自定义图数据", nullptr, nullptr },
    { T_SPAWNSTR, CT_INPUT, 5, 0,0,0, "Object Name or Name,x,y,z", "物体名 或 名称,x,y,z", nullptr, "House_A" },
    { B_SPAWNOBJ, CT_BUTTON, 5, 0,0,0, "Spawn Object Ahead / at XYZ", "在准星前方或坐标生成物体", nullptr, nullptr },
    { B_COVERING, CT_BUTTON, 5, 0,0,0, "Spawn Ring of Cover Objects", "在周围生成一圈掩体", nullptr, nullptr },
    { B_DUMPPREFABS, CT_BUTTON, 5, 0,0,0, "Log Available Object Names", "导出可用物体名到日志", nullptr, nullptr },
    { B_SPAWNVEH, CT_BUTTON, 5, 0,0,0, "Spawn Tank Nearby", "在前方生成一辆坦克", nullptr, nullptr },
};

static constexpr int kMenuCount = sizeof(kMenu) / sizeof(kMenu[0]);
