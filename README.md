# 功能世界 (Polyfield 0.7.5 / com.gongneng.shijie)

自研 native 菜单，基于 Polyfield 0.7.5（Unity 2022.3.62f3 + IL2CPP，arm64-v8a）。
包内的 Java 菜单壳沿用 LGLTeam/9MOD 模板（`uk.lgl.*`，未改动），native 端全部重写。

## 当前版本

- **v0.7.6-B3（推荐，已修启动闪退）**：versionCode 30，11 个中文开关默认全开
  - **闪退根因**：worker 在 il2cpp 初始化前循环调用 `il2cpp_domain_get()`。0.7.6 中该函数首次调用会走“懒创建 domain”分支，解引用未初始化的全局指针导致 SIGSEGV。
    已在 qemu-user（bionic 环境）中加载真实 libil2cpp.so 验证：未 init 时调用一次即报 `Fatal signal 11 (SIGSEGV), fault addr 0x135`。
  - **修复**：去掉所有 il2cpp API 调用，只等 libil2cpp.so 映射后固定等待 4 秒再执行 DobbyHook（纯补丁操作不依赖运行时状态）。
  - **离线验证**：hook 逻辑 16 项单测（ARM64 + bionic + qemu-user）全过；真实 libil2cpp.so 上 8 个目标 DobbyHook 安装/恢复全过；Dobby 跳板+hook 串联测试通过。
  - 注：保留文件日志（`/storage/emulated/0/Android/data/com.MA.Polyfield/files/gnsj_log.txt`）。

- **0.7.6-A（仅菜单，无 hook）/ 0.7.6-B（全功能）**：基于官方 Polyfield 0.7.6（`com.MA.Polyfield`）从零重做
  - base APK + arm64 config split 合并为单包；manifest 去掉 requiredSplitTypes / vending.splits
  - 注入 `uk.lgl` 菜单 smali（classes15.dex）+ UnityPlayerActivity.onCreate 调 `Main.StartWithoutPermission`
  - native 地址/字段偏移按 0.7.6 的 Il2CppDumper 结果更新

- **v0.8.0-m2（菜单版，修复启动闪退的改动）**：`gongneng-shijie-menu-0.8.0-m2.apk`
  - versionCode 26；Dobby 改为自编译静态链接（不再依赖旧 LITEAPKS 库 / 不再 dlopen libdobby.so）
  - 等 `il2cpp_domain_get()` 有值后再等 1.5s 才挂钩，避免在 Unity 初始化期间改代码
- m1 已废弃（点图标即退，怀疑 dlopen 旧库触发）

- **v0.8.0-m1（菜单版，真机待测）**：`功能世界-菜单版-0.8.0-m1.apk`
  - 包名 `com.gongneng.shijie`，versionCode 25，仅 arm64-v8a
  - 菜单 11 个开关，**默认全部开启**，可随意关闭；中文界面
  - 签名：自签证书 CN=GongNengShiJie（v2/v3）

## 功能开关（全部默认开）

| id | 开关 | 实现位置 |
|---|---|---|
| 101 | 无敌 | `PlayerControl.Update` 每帧回血 100 + `RpcUpdateHealth` 拦掉掉血 |
| 102 | 秒杀 | `PlayerControl.CmdDamageEntities` 伤害字节改成 255 |
| 103 | 伤害倍增 | 同上，伤害字节 ×2（秒杀开时优先秒杀） |
| 104 | 无限弹药 | `Weapon.Update` 后把 ammo/mag 写 999 |
| 105 | 免换弹 | `Weapon.WeaponReload` 直接补满并跳过换弹 |
| 106 | 无后坐力 | `PlayerCombat.UpdateCombat` 后清 weaponKick/swayZ/recoilSpring |
| 107 | 无散布 | `PlayerCombat.UpdateCombat` 后 accuracy = 1 |
| 108 | 加速 | `PlayerControl.Movement` 里临时把 playerSpeed ×1.8（默认 5.0） |
| 109 | 无限跳 | `PlayerControl.Update` 后 grounded = 1 |
| 110 | 无视部署倒计时 | `PlayerControl.Update` 后 safeToDeploy=1、respawnTimer=0 |
| 111 | 超广角 | `PlayerControl.LateUpdate` 后 camFov=100 并写 Camera.fieldOfView |

## 实现方式

- `libLITEAPKS.COM.so` 是自研 native 核心（`modsrc/gongneng.cpp`）：
  - 注册 `uk.lgl.Menu` 的 7 个 native 方法（GetFeatureList / Icon / IconWebViewData / Init / IsGameLibLoaded / MiscList / SettingsList）
  - 注册 `uk.lgl.Preferences.Changes`，接收开关变化
  - 等 `libil2cpp.so` 加载后，用 DobbyHook 挂钩 8 个 il2cpp 方法（地址 = 基址 + Il2CppDumper 的 RVA）
- Dobby 从源码（2023 年重构前的 master，commit a588a0d~1，修了 logging.h 的 inline 问题）用 NDK r27c 编译为静态库链接进 libLITEAPKS.COM.so；包里不再有旧 LITEAPKS 库
- 菜单格式：`<id>_CollapseAdd_Toggle_<中文名>_True`（`_True` = 默认开）

## 目录

```
modsrc/gongneng.cpp       native 核心源码
scripts/build_native.sh   用 NDK r27c 编 native
```

## 已知限制 / 待验证

- 所有 hook 都**没有经过真机验证**（沙箱无 KVM，起不了模拟器），有崩溃风险
- 游戏内文本汉化、清道夫版（左上角技能）尚未做，等菜单版真机跑通后再基于同一套核心派生
