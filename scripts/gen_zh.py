#!/usr/bin/env python3
# 生成 cpp/zh_dict.hpp —— 整个游戏界面文本（UnityEngine.UI.Text）的中文字典
import json, sys

exact = {}

def add(en, zh):
    en = en.strip('\x00')
    if en:
        exact[en] = zh

# ---------- 主菜单 / 大厅 (level1 实测词条 + 常见变体) ----------
menu_pairs = [
    ("PLAY", "开始游戏"), ("Play", "开始游戏"), ("QUIT", "退出游戏"), ("Quit", "退出游戏"),
    ("CUSTOM", "自定义"), ("Custom", "自定义"), ("Back", "返回"), ("BACK", "返回"),
    ("Ammo", "弹药"), ("AMMOP", "弹药"), ("Aim", "瞄准"), ("Sight", "瞄具"), ("Optics", "瞄具"), ("OPTICS", "瞄具"),
    ("Health", "生命值"), ("Gadget", "道具"), ("GADGET", "道具"), ("Weapon", "武器"), ("Weapons", "武器"),
    ("Graphics", "画面设置"), ("GRAPHICS", "画面设置"), ("Crouch", "蹲下"), ("CROUCH", "蹲下"),
    ("Reload", "换弹"), ("RELOAD", "换弹"), ("Shoot", "射击"), ("SHOOT", "射击"), ("Run", "奔跑"), ("RUN", "奔跑"),
    ("Grenade", "手雷"), ("GRENADE", "手雷"), ("Mag", "弹匣"), ("Bolt", "枪栓"), ("Belt", "弹链"),
    ("About", "关于"), ("ABOUT", "关于"), ("Control", "控制"), ("Control Settings", "操控设置"),
    ("Sound", "音效"), ("SOUND", "音效"), ("MUSIC", "音乐"), ("Music", "音乐"), ("SFX", "音效"),
    ("Start", "开始"), ("START", "开始"), ("Score", "得分"), ("SCORE", "分数"), ("Version", "版本"), ("Credits", "制作人员"),
    ("SETTING", "设置"), ("SETTINGS", "设置"), ("Settings", "设置"), ("CUSTOMIZE", "自定义"), ("Modify", "修改"), ("MODIFY", "修改"),
    ("CROSSHAIR", "准星"), ("Crosshair", "准星"), ("NPC DIFFICULTY", "NPC 难度"), ("DAMAGE FACTOR", "伤害倍率"),
    ("GYRO LOOK", "陀螺仪视角"), ("HUD OPACITY", "界面不透明度"), ("NATIVE", "原生分辨率"),
    ("assault", "突击兵"), ("Assault", "突击兵"), ("ASSAULT", "突击兵"),
    ("medic", "医疗兵"), ("Medic", "医疗兵"), ("MEDIC", "医疗兵"),
    ("support", "支援兵"), ("Support", "支援兵"), ("SUPPORT", "支援兵"),
    ("scout", "侦察兵"), ("Scout", "侦察兵"), ("SCOUT", "侦察兵"),
    ("tanker", "坦克兵"), ("Tanker", "坦克兵"), ("TANKER", "坦克兵"),
    ("CROSS-PLAY", "跨平台联机"), ("CHOOSE MAP", "选择地图"), ("FISHEYE LENS", "鱼眼镜头"),
    ("MATCH TYPE", "比赛模式"), ("MANUAL BOLT-ACTION", "手动拉栓"), ("MAX SCORE", "胜利所需分数"),
    ("SEARCHING...", "搜索中..."), ("AUTO-SPRINT", "自动冲刺"), ("CREATE MATCH", "创建比赛"),
    ("CONNECT", "连接"), ("Connect", "连接"), ("LAN MATCH", "局域网联机"), ("TEAM MATCH", "团队模式"),
    ("CUSTOM MATCH", "自定义比赛"), ("FRIENDLY FIRE", "友军伤害"), ("FRIENDLY FIRE:", "友军伤害:"),
    ("JOYSTICK LEAN", "摇杆侧身倾斜"), ("Make your own maps!", "制作属于你自己的地图！"),
    ("SECONDARY", "副武器"), ("Secondary", "副武器"), ("HUD CUSTOMIZATION", "HUD 自定义布局"),
    ("ONLINE MATCH", "在线对局"), ("GYRO ADS", "开镜陀螺仪"), ("NORMAL", "普通"), ("Normal", "普通"),
    ("MAP DESTRUCTION", "地形与地图破坏"), ("PRIMARY", "主武器"), ("Primary", "主武器"),
    ("COMMUNITY MAPS", "社区地图"), ("community maps", "社区地图"), ("STATIC JOYSTICK", "固定位置摇杆"),
    ("FRAME RATE", "帧率设置"), ("OK", "确定"), ("ENABLED", "已启用"), ("Enabled", "已启用"),
    ("DISABLED", "已禁用"), ("Disabled", "已禁用"), ("Find your friend's local game.", "查找好友在同一局域网内的游戏。"),
    ("ADS SENS", "开镜灵敏度"), ("SAVE", "保存"), ("Save", "保存"), ("Save&Exit", "保存并退出"),
    ("RESOLUTION", "分辨率"), ("NPC AMOUNT", "NPC 数量"), ("1.00x MAGNIFICATION", "1.00倍 放大倍率"),
    ("MAX VEHICLE", "载具数量上限"), ("15 MINUTES", "15 分钟"), ("WAIT <color=orange>(24)</color> HOURS", "等待 <color=orange>(24)</color> 小时"),
    ("15 FPS", "15 帧/秒"), ("25 FPS", "25 帧/秒"), ("30 FPS", "30 帧/秒"), ("45 FPS", "45 帧/秒"), ("60 FPS", "60 帧/秒"), ("90 FPS", "90 帧/秒"), ("120 FPS", "120 帧/秒"),
    ("CONTROLS OPACITY", "按键不透明度"), ("FILM GRAIN", "胶片噪点"), ("LAN BROWSER", "局域网服务器浏览器"),
    ("player name...", "输入玩家昵称..."), ("CANCEL", "取消"), ("Cancel", "取消"), ("MOTION BLUR", "动态模糊"),
    ("DOWNLOAD", "下载"), ("Download", "下载"), ("TIME LIMIT", "对局时长限制"), ("FOV", "视野角度"),
    ("BLOOM", "泛光效果"), ("LOOK SENSITIVITY", "视角灵敏度"), ("LOADING MAPS..", "正在加载地图列表.."),
    ("VEHICLE", "载具"), ("Vehicle", "载具"), ("SCOPE DIRT", "瞄准镜污渍"), ("Error Title", "错误提示"),
    ("Error Reason", "错误详情"), ("WATCH AN AD", "观看广告领取"), ("ONLINE BROWSER", "在线服务器列表"),
    ("ip address...", "输入服务器 IP 地址..."),
    ("Bolts are tickets used to enter multiplayer matches, You can get more by watching an ad or waiting a few hours to claim extra.",
     "螺栓(Bolts)是进入多人对局的门票。你可以通过观看广告获得更多，或每隔数小时免费领一次额外奖励。"),
    ("Join online match through the server browser.", "通过服务器列表加入在线多人对局。"),
    ("Make your own custom match to play over local network.", "在本地局域网上创建你自己的自定义比赛。"),
    ("Loading ads..", "正在加载广告.."), ("REAL-TIME SHADOWS", "实时阴影"), ("HEAD-BOB", "视角呼吸晃动"),
    ("LOW", "低"), ("Low", "低"), ("MED", "中"), ("Med", "中"), ("HIGH", "高"), ("High", "高"), ("ULTRA", "极高"),
    ("MAP EDITOR", "地图编辑器"), ("LENS ABERRATION", "镜头色散"), ("RESET", "重置"), ("Reset", "重置"),
    ("BAKE SHADOWS", "烘焙阴影"), ("DO YOU WANT TO EXIT?", "确定要退出游戏吗？"),
    ("YES", "是"), ("Yes", "是"), ("NO", "否"), ("No", "否"), ("DEPLOY", "部署出击"), ("Deploy", "部署"),
    ("SWITCH", "切换"), ("Switch", "切换"), ("DISCONNECT", "断开连接"), ("Disconnect", "断开连接"),
    ("ENEMY KILLED +100", "击杀敌人 +100"), ("KICK", "踢出"), ("Kick", "踢出"), ("BAN", "封禁"), ("Ban", "封禁"),
    ("Ambience", "环境音量"), ("Volume", "音量"), ("Sensitivity", "灵敏度"), ("HipFire Sensitivity", "腰射灵敏度"),
    ("Gyroscope", "陀螺仪"), ("Crosshair Color", "准星颜色"), ("Language", "语言"), ("Graphics Quality", "画质等级"),
    ("Shadow Quality", "阴影质量"), ("Grass Quality", "草地质量"), ("Render Distance", "渲染距离"),
    ("Clouds", "云层"), ("Grass", "草地"), ("Buildings", "建筑"), ("Gun", "枪械"), ("Background", "背景"),
]
for a, b in menu_pairs: add(a, b)

# ---------- 地图编辑器 (level2) ----------
editor_pairs = [
    ("MODE: ADD", "模式: 添加"), ("TERRAIN LEVEL:", "地形层级:"), ("TERRAIN SIZE:", "地形大小:"),
    ("TERRAIN HEIGHT:", "地形高度:"), ("TERRAIN CONDITION:", "地形状态:"), ("SIZE", "尺寸"),
    ("CLOUD COVERAGE:", "云层覆盖率:"), ("CLOUD SOFTNESS:", "云层柔和度:"), ("LOAD", "加载"),
    ("DELETE", "删除"), ("ROTATE", "旋转"), ("MAP NAME:", "地图名称:"), ("DELETE ALL TREES", "清除所有树木"),
    ("CREATE", "创建"), ("WEATHER CONDITION:", "天气状况:"), ("GENERATE FOREST:", "生成森林密度:"),
    ("PRECISION 0.1", "微调精度 0.1"), ("sculpt", "雕刻地形"), ("paint", "地表涂装"), ("logic", "逻辑对象"),
    ("HGT", "高度"), ("STR", "强度"), ("MODE", "模式"), ("TERRAIN", "地形"), ("WEATHER", "天气"),
]
for a, b in editor_pairs: add(a, b)

# ---------- HUD / 状态提示（代码字符串字面量） ----------
hud_pairs = [
    (">Reloading<", ">换弹中<"), (">Repairing<", ">修理中<"), (">Running<", ">奔跑中<"),
    (">Shooting<", ">射击中<"), (">Stuck<", ">受阻中<"), (">Target too far<", ">目标太远<"),
    (">Trying<", ">尝试中<"), (">Moving in<", ">正在移动<"), (">Can't Shoot<", ">无法射击<"),
    ("Reloading", "换弹中"), ("Repairing", "修理中"), ("Running", "奔跑中"), ("Shooting", "射击中"),
    ("Target too far", "目标太远"), ("Can't Shoot", "无法射击"), ("[DEAD]", "[阵亡]"),
    ("Admin commands", "管理员指令"), ("Server", "服务器"), ("Server:", "服务器:"),
    ("Player Name", "玩家昵称"), ("Player name", "玩家昵称"), ("PLAYER NAME", "玩家昵称"),
    ("Players", "玩家列表"), ("Name", "名字"), ("Ping", "延迟"), ("LATENCY", "延迟"), ("Map", "地图"),
    ("Mode", "模式"), ("Damage", "伤害"), ("Speed", "速度"), ("Range", "射程"), ("Magazine", "弹匣容量"),
    ("Single", "单发"), ("Semi", "半自动"), ("SemiAuto", "半自动"), ("FullAuto", "全自动"), ("Auto", "自动"),
    ("Red", "红队"), ("Blue", "蓝队"), ("RED", "红队"), ("BLUE", "蓝队"),
    ("Team", "队伍"), ("Class", "兵种"), ("Kills", "击杀"), ("Deaths", "死亡"), ("Kill", "击杀"),
    ("GER", "德军"), ("UK", "英军"), ("Germany", "德国"), ("Britain", "英国"), ("Normandy", "诺曼底"),
    ("High Explosive", "高爆弹"), ("Armor Piercing", "穿甲弹"), ("Smoke", "烟雾弹"), ("HE", "高爆"),
    ("Gunner", "炮手"), ("Driver", "驾驶员"), ("Passenger", "乘员"), ("Commander", "车长"),
    ("Exit Vehicle", "下车"), ("Enter Vehicle", "上车"), ("Vehicle View", "载具视角"),
    ("Day", "白天"), ("Night", "夜晚"), ("Clear", "晴朗"), ("Rain", "雨天"), ("Snow", "雪地"), ("Fog", "雾天"),
    ("Conquest", "征服模式"), ("Team Deathmatch", "团队死斗"), ("CONQUEST", "征服模式"),
    ("FPS", "帧率"), ("MB", "MB"), ("High Ping!", "延迟过高！"),
    ("<color=grey><size=12>HIGH PING!</size></color>", "<color=grey><size=12>网络延迟过高！</size></color>"),
    ("Reloading...", "换弹中..."), ("Connecting...", "正在连接..."), ("Connecting", "正在连接"),
    ("Disconnected", "已断开连接"), ("Disconnected from server", "与服务器断开连接"),
    ("Connection lost", "连接已丢失"), ("Connection failed", "连接失败"), ("Server is full", "服务器已满"),
    ("Invalid password", "密码错误"), ("Map not found", "未找到地图"), ("Loading...", "加载中..."),
    ("Loading", "加载中"), ("Generating terrain...", "正在生成地形..."), ("Waiting for players...", "等待其他玩家..."),
    ("Match starting...", "比赛即将开始..."), ("Match ended", "比赛已结束"), ("Victory", "胜利"), ("Defeat", "失败"), ("Draw", "平局"),
    ("Draw!", "平局！"), ("Victory!", "胜利！"), ("Defeat!", "失败！"),
]
for a, b in hud_pairs: add(a, b)

# ---------- 带标签/占位符整句精确匹配 ----------
tag_pairs = [
    ("<i><color=#A5A5A5>drowned.</color></i>", "<i><color=#A5A5A5>溺水身亡</color></i>"),
    ("<i><color=#A5A5A5>fell off the world.</color></i>", "<i><color=#A5A5A5>坠出了世界</color></i>"),
    ("<i><color=#A5A5A5>tried to escape.</color></i>", "<i><color=#A5A5A5>试图逃离战场</color></i>"),
    ("<i><color=#A5A5A5>was desyned.</color></i>", "<i><color=#A5A5A5>与服务器失去同步</color></i>"),
    (" committed suicide.</i>", " 自杀身亡</i>"),
    (" committed suicide.", " 自杀身亡"),
    ("You can't vote kick the host or an admin.", "不能投票踢出房主或管理员。"),
    ("You can't vote kick yourself.", "你不能投票踢出自己。"),
    ("Vote kick is disabled on this server.", "此服务器未开启投票踢出功能。"),
    ("You already started a vote kick.", "你已经发起过一个投票了。"),
    ("A vote kick is already running.", "当前已有正在进行的投票踢出。"),
    ("Fly camera is disabled on this server.", "此服务器已禁用飞行视角。"),
    ("/kill - kill yourself", "/kill - 击杀你自己"),
    ("/kick id reason - kick a player", "/kick id 原因 - 踢出指定玩家"),
    ("/ban id reason - ban a player", "/ban id 原因 - 封禁指定玩家"),
    ("/votekick id - vote to kick a player", "/votekick id - 发起投票踢出玩家"),
    ("/debug - show or hide the debug log", "/debug - 显示或隐藏调试日志"),
    ("/freecam - toggle the fly camera", "/freecam - 开关自由飞行视角"),
    ("/grass - show or hide grass", "/grass - 显示或隐藏草地"),
    ("/hud - show or hide the HUD", "/hud - 显示或隐藏 HUD"),
    ("/inspect id - see anti-cheat flags", "/inspect id - 查看反作弊标记"),
    ("/timescale 0.1-10 - game speed", "/timescale 0.1-10 - 游戏时间流速"),
    ("/help - show this list", "/help - 显示本帮助列表"),
    ("Game Engine: <color=grey>Unity x</color>", "游戏引擎: <color=grey>Unity</color>"),
    ("  - CONQUEST", "  - 征服模式"), (" - TEAM DEATH-MATCH", " - 团队死斗"),
    (" - DAMAGE ", " - 伤害 "), (" - FRIENDLY FIRE", " - 友军伤害"), (" - MAX PING ", " - 最大延迟 "),
    ("Version: <color=grey>v0.0.0</color>", "版本: <color=grey>v0.7.6</color>"),
]
for a, b in tag_pairs: add(a, b)

# 记分板头部两种拼写（游戏内 FRIEDNLY 是原版拼写错误）
add("                 # ENEMY FORCES                                              K          D      LATENCY",
    "                 # 敌方兵力                                            击杀       死亡      延迟")
add("                 # ENEMY FORCES                                         K       D      LATENCY",
    "                 # 敌方兵力                                       击杀    死亡    延迟")
add("                 # FRIEDNLY FORCES                                     K       D      LATENCY",
    "                 # 友方兵力                                       击杀    死亡    延迟")
add("                 # FRIENDLY FORCES                                         K          D      LATENCY",
    "                 # 友方兵力                                            击杀       死亡      延迟")

# ---------- 多词短语子串替换（仅含空格或带标点的短语，带字母边界检查，避免破坏昵称） ----------
sub_rules = [
    ("ENEMY FORCES", "敌方兵力"),
    ("FRIEDNLY FORCES", "友方兵力"),
    ("FRIENDLY FORCES", "友方兵力"),
    ("LATENCY", "延迟"),
    ("committed suicide", "自杀身亡"),
    ("team is full!", "队伍已满！"),
    ("team is full", "队伍已满"),
    ("tried to enter enemy team", "试图进入敌方队伍"),
    ("is banned", "已被封禁"),
    ("has been banned", "已被封禁"),
    ("has been kicked", "已被踢出"),
    ("was kicked", "已被踢出"),
    ("the host or admin", "房主或管理员"),
    ("you can't kick", "你不能踢出"),
    ("You can't kick", "你不能踢出"),
    ("Usage: ", "用法: "),
    ("Only admins can use ", "仅管理员可用 "),
    ("too many code tries", "尝试密码次数过多"),
    ("tried admin code", "尝试管理员密码"),
    ("got admin with code", "通过密码获得管理员权限"),
    ("password wrong", "密码错误"),
    ("password correct", "密码正确"),
    ("Vote by: ", "投票发起人: "),
    ("MINUTES", "分钟"),
    ("MAGINFICATION", "倍放大"),
    ("MAGNIFICATION", "倍放大倍率"),
    ("You can't vote kick", "你不能投票踢出"),
    ("You can't ", "你不能"),
    ("tried to escape", "试图逃跑"),
    ("fell off the world", "掉出了世界"),
    ("was desyned", "失去同步"),
    ("drowned", "溺水身亡"),
    ("Not found.", "未找到。"),
    ("doesn't exist.", "不存在。"),
    ("team.", "队伍。"),
    ("switched to ", "切换到了 "),
    ("kicked ", "踢出了 "),
    ("banned ", "封禁了 "),
    ("yourself.", "你自己。"),
]
# 注意：子串规则只选真正多词或很明确的词，移除可能误伤独立单词的宽泛词
sub_rules = [(a, b) for a, b in sub_rules if ' ' in a or a in ('Usage: ', 'LATENCY')]

def cpp_str(s):
    # 输出 C++ UTF-8 字符串字面量（用 JSON 的转义规则对 ASCII 双引号与反斜杠，中文保留 UTF-8 原样，避免 \u 歧义）
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r') + '"'

out_hpp = []
out_hpp.append('#pragma once\n#include <utility>\n')
out_hpp.append(f'static const std::pair<const char*, const char*> kZhExact[{len(exact)}] = {{\n')
for k, v in sorted(exact.items(), key=lambda kv: kv[0]):
    out_hpp.append('    {%s, %s},\n' % (cpp_str(k), cpp_str(v)))
out_hpp.append('};\n\n')
out_hpp.append(f'static const std::pair<const char*, const char*> kZhSub[{len(sub_rules)}] = {{\n')
for a, b in sub_rules:
    out_hpp.append('    {%s, %s},\n' % (cpp_str(a), cpp_str(b)))
out_hpp.append('};\n')

open(sys.argv[1] if len(sys.argv) > 1 else 'zh_dict.hpp', 'w', encoding='utf-8').write(''.join(out_hpp))
print('wrote exact=', len(exact), 'sub=', len(sub_rules))
