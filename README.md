# 功能世界 (Polyfield 0.7.6) — 功能世界 / 清道夫

基于 **官方 Google Play Polyfield 0.7.6**（`com.MA.Polyfield`，Unity 2022.3.62f3 + IL2CPP，arm64-v8a）从零实现，不依赖任何 LITEAPKS 原版菜单库，Dobby 静态链接，菜单壳仅复用 9MOD Java 布局（`uk.lgl`）。

## 四个 APK（v1.0.0，可同时安装）

| 包名 | 图标名 | 菜单 | 清道夫技能 | 菜单语言 | 整个游戏汉化 |
|---|---|---|---|---|---|
| `com.gnsj.menu` | 功能世界-菜单版 | 有 | 无 | English | 否 |
| `com.gnsj.menuzh` | 功能世界-菜单汉化 | 有 | 无 | 中文 | 是 |
| `com.gnsj.scav` | 功能世界-纯抹杀 | 无 | 左上角抹杀面板（仅此一项功能） | —（按钮英文） | 否 |
| `com.gnsj.scavzh` | 功能世界-纯抹杀汉化 | 无 | 左上角抹杀面板（仅此一项技能） | —（按钮中文） | 是（仅界面翻译） |

- 四个包使用独立包名与独立 provider `authorities`，互相之间、以及与官方 `com.MA.Polyfield` 之间都**可同时安装互不覆盖**。
- 签名：自签证书 `CN=GongNengShiJie`（v2/v3）。
- **菜单版**功能开关默认全开（少数毁图/自伤循环项默认关）。**纯清道夫版**除了“抹杀”以外**没有任何其它功能**：不安装任何玩法 DobbyHook、所有 `g_on` 恒为 false、不画任何透视框线血条，只保留抹杀按钮、目标切换、范围（单体/全体敌人/全体玩家）和连击开关。

## 版本兼容性注意（v1.0.1 重要修复）
游戏 `MenuControl.GetServers` 会把服务器列表里每个房间的版本号 `v` 与 Unity `Application.version`（即 AndroidManifest 的 `versionName`）做 `String::op_Inequality` 比较；不一致时执行 `Selectable.set_interactable(false)` 把 `JOIN` 按钮禁用并显示 `UPDATE`。因此本修改版**必须保持 `versionName="0.7.6"`**，`versionCode` 设为 101 以便直接覆盖安装旧包。

## 实现架构

### 1. 启动与初始化（无 `il2cpp_domain_get` 早期调用崩溃）
- 入口在 `UnityPlayerActivity.onCreate`：
  - 菜单版：`uk.lgl.Main.StartWithoutPermission(p0)` + `GnsjBridge.start(p0, 1)`。
  - 清道夫版：不启动 `uk.lgl`，只调 `GnsjBridge.start(p0, 2)`（内部先 `System.loadLibrary("LITEAPKS.COM")`）。
- native `JNI_OnLoad`：注册 `uk.lgl.Menu` 7 个 native 方法和 `Preferences.Changes`（全部用中文/英文菜单字符串动态生成），启动 worker 线程。
- worker 线程只等 `libil2cpp.so` 映射并用 Dobby 挂钩导出的 `il2cpp_init`；在 `il2cpp_init` 返回（或 8 秒兜底）后挂 `EventSystem.Update`。
- **所有类/字段偏移/方法地址解析和 23 个游戏方法 + 1 个汉化方法的 DobbyHook 安装都在 `EventSystem.Update` 第一次回调（Unity 主线程）里执行**：
  - 字段偏移用 `il2cpp_class_get_field_from_name` + `il2cpp_field_get_offset` 动态取（不写死偏移）。
  - 方法地址用 `il2cpp_class_get_method_from_name` 沿父类链取 `MethodInfo->methodPointer`。
  - 容器遍历：实测 `Dictionary` 的 `_entries`@24、`_count`@32、项步长 24、value@+16（跳过 `hashCode<0` 的已删槽位）；`List` 的 `_items`@16、`_size`@24、元素从 `+0x20` 起。

### 2. 伤害与无敌（基于 0.7.6 逆向确认的真实机制）
- 0.7.6 的 `UserCode_CmdDamageEntities` 仅 `b RpcDamageEntities`，服务端只转发广播；客户端在 `HandleDamageRPC` 中处理并在 `ClientKillLogics` 扣血，血量与死亡在各客户端本地结算。
- `ClientKillLogics`（10 个机器参数，第 9 个 `vehID` 栈传，ABI 已实测）hook 中：
  - `F_GOD` 时跳过 `targetPlayer == localPlayer` 的伤害，并在 `Update` 写 `health=100, dead=0`。
  - `F_VEHGOD` 时跳过 `vehID == 当前载具 currentVehicleId` 的伤害。
- 秒杀 / 群杀 / 清道夫技能：
  - 普通子弹经 `CmdDamageEntities` 时 `_dmg` 字节改 255，并额外发送补刀包。
  - 补刀/群杀包使用 **`_dmgType = 5`（vehicle 类型，落在 2..5 爆炸处理分支）+ `_target = 0`（使攻击者为 null）**：`ClientKillLogics` 对 `dmgType==5` 的无攻击者分支（`0x123c150`）**不检查友伤/friendlyFire、不检查距离，伤害来自 `Int32.Parse` 不受 255 上限限制**。
  - `_data` 格式（逐字节核对过反汇编下标）：首行 `"x, y, z"` 坐标（逗号分隔，与 `GetStringVector` 的 `0x2c` 一致），后续每行 `"<gameObject.name>:<伤害>"`（`Player...` 走 `GetPlayer`、含 `NPC` 走 `GetNpc`、含 `Vehicle` 走 `GetVehicleByString`）。
- **清道夫技能即使对方全功能（含无敌锁血）也生效的原理**：除了致命包外，爆炸分支还会在被炸者客户端按其位置执行 `CreateExplosion` 物理推力与地形改变，持续打击时把目标反复炸飞/炸入地形，让其无法游戏。
- 清道夫面板：
  - 大红按钮：立即打击当前所选目标（一次 3 波）。
  - `目标: ...`：按距离远近循环切换目标，显示谁就打谁（共用同一份距离排序快照，取模索引）。
  - `范围`：单体 → 全体敌人 → 全体非本地玩家 循环切换。
  - `连击`：开关自动连续打击（每 180ms 一轮）。非按钮区域触摸直接 `return false` 穿透给游戏。

### 3. 全图透视（自绘 Android Canvas 悬浮层）
- Java `OverlayView` 挂在 Activity `android.R.id.content` 上，不需要悬浮窗权限。
- 数据由 native 在主线程 `EventSystem.Update` 中以 30Hz 生成快照（加锁拷贝），Java `onDraw` 只读纯 C++ 快照并调 `Canvas.draw*` 绘制：
  - 方框（红=敌人、绿=队友、橙=NPC、青=载具）、透视连线、骨骼线（`Animator.GetBoneTransform` + `headBone`）、血条、昵称（`_playerID`）+血量+距离、朝向线、自瞄范围圈。
  - 坐标用 `Camera.WorldToScreenPoint` 投影并把 Unity 左下原点 Y 换算为 Android 左上原点。

### 4. 游戏整体汉化（仅 `ENABLE_ZH` 构建）
- 游戏 UI 全部使用 `UnityEngine.UI.Text`（无 TMP），但部分按钮用了静态字体 `Bebas`（不含中文字形）。
- 做法：
  - Hook `Text.set_text` 翻译新赋值文本。
  - 在 `EventSystem.Update`（大厅、编辑器、对局都有）每 1.2 秒通过 `Resources.FindObjectsOfTypeAll(typeof(Text))` 扫描所有 `Text`（含未激活面板预置文本），对未含中文且命中字典的文本调用原 `set_text` 写入中文。
  - 翻译后若该 `Text.font.dynamic == false`，替换为中文动态字体（优先 `Resources.GetBuiltinResource(typeof(Font), "LegacyRuntime.ttf")`，失败则从现有动态字体回退；用 `il2cpp_gchandle_new` 加 GC 根钉住防回收）。
  - 字典：`scripts/gen_zh.py` 生成 `cpp/zh_dict.hpp`，包含 360 个精确词条（覆盖 level1/2/3 场景提取的全部真实菜单/编辑器/HUD 文本及代码内提示）和 33 条安全多词短语子串规则（带字母边界检查，跳过标签内部，不翻译玩家昵称与逻辑字符串）。

## 离线验证（沙箱无 KVM，用 qemu-user + 真 bionic 库 + 真 `libil2cpp.so` 测试）
- 在 qemu-user 中完整初始化 `il2cpp_init`（加载 62 个程序集成功）。
- 调用 `do_main_init`：**112 个必需字段偏移全部解析成功，44 个方法指针全部解析成功，24 个 DobbyHook（23 个游戏方法 + Text.set_text）在真实 `libil2cpp.so` 上全部返回 0（失败 0）**。
- 用真实 `il2cpp` Dictionary 装入测试实体、mock Unity 原生层后运行 **33 项功能断言全部通过**（含无敌/载具无敌、弹药与关闭恢复、无后坐/散布、秒杀补刀包、群杀包排除队友、自瞄方向与局部隔离、传送、自定义复活点覆盖、ESP 昵称标签、清道夫技能、8 项汉化边界断言）。
- 另实测了 10 参数（含栈传参）函数经 DobbyHook 的参数传递与跳板调用完全正确。

## 目录结构
- `cpp/gongneng.cpp`、`cpp/features.hpp`、`cpp/zh_dict.hpp`：native 核心
- `java/com/gnsj/GnsjBridge.java` 与 `java_smali/`：ESP/技能悬浮层 Java 源码及 baksmali 后的 smali（放入 `smali_classes15/com/gnsj` 编进 `classes15.dex`）
- `scripts/`：native 编译、字典生成、APK 回编译签名脚本
- `tests/test_core.cpp`：qemu-user 集成测试

## 已知限制
- 沙箱无法在 KVM 下运行完整游戏对局（官方模拟器只能走 TCG 纯软件加速 + ARM 翻译层，应用 attach 超时），因此实机表现仍建议在真机确认。
- 与联网权威校验相关的项目（如高倍率手雷/群杀在特别严格的服务端插件下被丢弃）取决于私服服务端策略。
