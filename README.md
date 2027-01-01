# 清道夫 1.0.6 美化版 v1.0.6-beauty（独立包名 `com.gnsj.scavskin` · 可与普通清道夫共存）

- GitHub Release：<https://github.com/74267364484/gongneng-shijie/releases/tag/v1.0.6-beauty>
- 固定直连下载页（含美化版、普通清道夫 1.0.6、菜单汉化 1.0.5）：<https://a53a3e7cab05ad203.app.workbuddy.host/?sharecode=LNJ37JLGKS>
- 包名 `com.gnsj.scavskin`，label `清道夫美化版`，所有 Provider authorities 前缀 `com.gnsj.scavskin.*`；`versionName="0.7.6"`、`versionCode=106`，证书与 `com.gnsj.scavzh` 相同但数据目录完全独立，可并排安装。
- native 编译参数：`MODE_SCAV=1 MENU_ZH=1 ENABLE_ZH=1 BEAUTY_GFX=1`（普通包 `BEAUTY_GFX=0`，代码在 `#if BEAUTY_GFX` 内完全隔离）。

## v1.0.7.rc1 更新（2027-01-01）：4K PBR 写实 + 仿真士兵建模（独立共存包）

新增独立包名 `com.gnsj.scavskinrc1`（桌面名「功能世界·写实RC1」，`versionName="0.7.6"`、`versionCode=1071`、同签名、与普通清道夫 1.0.7 和 `com.gnsj.scavskin` 美化版三包共存）。清道夫 1.0.7 双模式 + 疑似锁血自动/手动推加炸、HP/ID 表全部保留。

- **4K/8K CC0 照片扫描 PBR**：168 张贴图升级（军服/坦克/建筑/主力枪械/地形 4096 或 2048、3 张天空 4096×2048 4K HDRI+ACES），143 个材质调校 `_Metallic`/`_Glossiness`/`_BumpScale`，后处理颗粒 0.25→0.38，光影开关拉满 16x 各向异性过滤与 150m 阴影距离。
- **仿真士兵替换方块小人**：CC0 二战仿真士兵高模（德军迷彩钢盔 14,591 顶点 / 美军防毒面具风衣 16,095 顶点，2K PBR 颜色/法线/ORM），按身体 6 部位（Head/Spine2/LeftArm/RightArm/LeftUpLeg/RightUpLeg）切分，用 `inv(骨骼世界矩阵)` 精确挂到原版 22 根 Mixamo 骨骼下（共 3 套骨架 × 6 部位 = 18 个视觉子物体）；12 个原方块小人 `SkinnedMeshRenderer` 仅 `m_Enabled=false`，保留全部骨骼/动画/碰撞体。零蒙皮数据修改、动画 100% 联动、零崩溃风险。
- **战术 HUD**：大厅缩略图、UI 按钮、菜单、悬浮面板与 HP/ID 表改深炭黑+银灰+琥珀/红点缀；图标换钢灰琥珀战术风；`HQ_RC1` 宏让光影按钮文案显示「写实光影: 开/关」。
- **零结构改动**：Collider/Rigidbody/MonoBehaviour/SkinnedMeshRenderer/Animator/AnimationClip 数量与 1.0.6 逐项一致；367 张真实贴图全新重载 0 解码失败（5 张 0×0 动态字体占位跳过）；18 个士兵部位跨文件 PPtr（`level1` externals[2]=`sharedassets1.assets`）0 错误。
- **体积**：`data_hq_rc1.unity3d` 306.72 MB，APK 约 473 MB（STORED）。管线：`beauty/patch_hq_rc1.py`（输入 1.0.6 成品，输出 `beauty_dist/data_hq_rc1.unity3d`），资产合成 `beauty/hq_assets.py`，对比样张 `beauty/hq_preview.py`。
- **测试**： qemu-aarch64 + 真 `libil2cpp.so` 六配置全过 0 失败（写实 RC1 115/115、清道夫美化 115/115、清道夫汉化 113/113、清道夫英文 105/105、菜单汉化 119/119、菜单英文 111/111）；0 新增玩法 hook。

## v1.0.7 更新（2027-01-01）：清道夫双模式 + 疑似锁血自动/手动「推加炸」（废除旧强压）

本次只更新三个清道夫包：`scav_zh`（`com.gnsj.scavzh` 清道夫汉化）、`scav_en`（`com.gnsj.scav` 英文按钮）、`scav_beauty`（`com.gnsj.scavskin` 美化共存版，保留全部 CC0 美术资源与光影按钮）。菜单汉化继续沿用 v1.0.5。

- `versionName="0.7.6"`（联机匹配要求不变）、`versionCode=107`、签名证书与旧版一致（同包名可直接覆盖升级；美化版仍为独立包名可共存）。

### 1. 为什么废除旧「强压」（反汇编实锤）
- 旧强压交替发 `dmgType=0` 与 `dmgType=1`（子弹 `GotHitFrom`）包，二者**都必须先通过目标客户端的 `ClientKillLogics`** 才会扣血或产生受击反馈。而大家勾的「无敌」正是在这一层拦截伤害——开无敌时两个包一起被拦，逻辑上自相矛盾。
- 更关键的实测「打不死」根因：`CmdDamageEntities` 服务端只原样转发 `RpcDamageEntities`，伤害在**每个客户端本地结算**。纯清道夫客户端无 `h_CKL` 拦截，发出的 `dmgType=0` 会在**我们自己手机本地**把目标镜像 `health(+0x80)` 扣成负数，下一帧本地 `Update` 把 `dead(+0x88)` 置 1 并触发 `Death()` 把 `respawnTimer(+0x7c)` 设为 `8.0`。
  - 远端玩家的 `respawnTimer` **只在 `isLocalPlayer` 分支递减**，`dead(+0x88)` **只在服务器下发 `RpcRespawn` 时由 `Respawn` 协程清 0**。
  - 对方开无敌本人没死 → 不会请求重生 → 服务器不发 `RpcRespawn` → 我们本地镜像一直卡在 `dead=1 / respT≈8`，而旧 `scav_tick` 看到 `respT > 0.05` 就误判「已死亡进入重生」清任务停火！
  - 旧判据还有 `movedDist > 4m` 累计位移阈值：正常跑步 0.9 秒即可超过 4 米，导致正常跑动者和飞行者被误判成锁血。

### 2. 双模式 + 智能/手动推加炸
- **手动双模式切换按钮（SP 文件 `gnsj_scav_modes` 键 `blast_mode` 持久化记忆）**：
  - `模式:智能推炸`（模式 0，默认，按钮蓝青）：平时只发 `dmgType=0`（伤害 255，`_data=""`）纯伤害，**不爆炸不挖坑**；只要检测到目标疑似锁血就自动对该目标开启「推加炸」。
  - `模式:全程爆破`（模式 1，按钮橙红）：抹杀时直接持续使用老方法推加炸，不等锁血判定。
- **手动「推加炸」橙色按钮（紧邻模式切换钮）**：
  - 立即对当前勾选目标（优先 `g_scav_sel_netid`，未勾选则按 `scope`/`target_idx`）开启 **8 秒推加炸窗口**；**再点一次立即停止全部手动推炸**（按钮文字同步变为「推炸中(再点停)」/「BOOM(STOP)」）。
  - UI 线程只调 `nativeScavAction(8)` → `push_action(9008)` → Unity 主线程 `manual_scav_boom_main()` 执行；绝不跨线程调 Unity/IL2CPP API。
- **推加炸包原语（`send_scav_boom_packet`，恢复老方法 `dmgType=5` 核心）**：
  - 调用 `CmdDamageEntities(dmgType=5, weaponID=0, dmg=0, _target=0, isNPC=0, data="<x, y, z>\nPlayer<netId>:99999\n")`。
  - `PlayersManager` 底层字典 key 已核实为 `"Player"+netId`（`GetPlayerById` 同样拼接 `"Player"+netId` 查询，`RegisterPlayer` 以此注册），因此按 `Player<netId>` 点名**全局唯一、不重名、严格只点该 netId**；伤害为 int `99999`（不受 byte 255 上限），`_target=0` 使 `issuedPlayer=null` 走无攻击者分支跳过友伤检查。
  - `HandleDamageRPC` 在 `dmgType=5` 分支循环后**独立调用 `GameUtility.CreateExplosion`** 产生真实爆炸冲击波物理推力——**不经过 `ClientKillLogics`**，即便对方无敌把扣血全拦，爆炸推力照样把锁血者炸飞、炸停、打断飞行与炸图。
  - 推加炸发包间隔 **420ms**，首行坐标每次取目标**实时位置** `obj_pos(target)`，移动/飞行目标也能追着炸。
- **疑似锁血判定（5 条铁证，全部围绕血量/死亡状态，彻底删除 `movedDist` 位移判据）**：
  1. **本地假死移动**：本地 `dead=1` 持续 0.3s 后累计水平位移 `> 1.0m`（纯伤害无推力，真尸体不会自己走 1m）；
  2. **卡死不重生**：本地 `dead=1` 持续超过 **11.5s**（正常约 8s + 3.5s 延迟余量）未收到 `RpcRespawn`；
  3. **超速回血复活**：`dead` 1→0 时距本轮首次 `dead=1` 不足 **4.5s** 且 `hp>20`（未经历正常 8 秒躺尸周期）；
  4. **无死亡标志血量正负回弹**：`dead=0` 下 `prevHp<=0` 到 `hp>0` 且间隔 <1.5s 的异常回弹累计 `>=2` 次；
  5. **高伤满血不掉**：纯伤害发出 `>=14` 发（≥255 伤害/发）、持续 `>=1.8s`，从未进入 `dead` 且 `>=90%` 采样点 `hp>=85`。
  - **自动推加炸窗口**：触发后持续 **6s**（用户手动再点抹杀可续期 `+6s`）；开着「连击」时自动推炸窗口到期会退回纯伤害重新探测；关「连击」通过 `forceStopMs` 硬截止时间 **200ms 内无条件清空全部任务**（含 `wasDead` 观察期任务）。
- **真死判定与绝不误伤**：
  - 目标本地 `dead=1` 但躺地不动（无位移）视为正常死亡躺尸期：纯伤害暂停补刀观察，不判锁血、不推炸，等待服务器 `RpcRespawn`。
  - 一旦 `dead` 由 1 变 0 且本轮躺尸时长 `>=4.5s`：确认目标**真正走完正常死亡重生**，本轮抹杀任务**立即收工清除**（开「连击」时由外层连击决定是否打新一轮）。
  - 勾选了具体 `netId` 时，找人与发包严格锁定该 `netId`（含其本地假死状态），目标离场找不到则宁停火也绝不回退打别人；切勾别人立即清除其他人的任务。
  - 手动点大红「抹杀」立即补一发响应，外层自动连击循环 `scav_fire_once(true)` 走节流避免与 `scav_tick` 双包叠加。
- **HP/ID 表显示升级**：
  - 行状态位 `jobState bit1` 改为「推加炸中」，`rbuf[b+9]` 传 `suspectedLock` 标志。
  - 第二行标签优先显示真实战斗状态：`推炸`（橙红）/ `打击`（黄）/ `锁血?`（橙）/ `已选`（金），可组合为 `推炸·已选` 等，不再被「已选」遮住正在推炸的状态。
  - 假死锁血目标即使本地 `hp<=0 / dead=1`，也显示橙色 `假死锁血` 与橙色血条而**不再误导显示「阵亡」**。
- **顺带修复「随机假ID」悬浮钮死分支**：原队列分发条件 `a >= 9001 && a <= 9004` 导致 `nativeScavAction(5)` 压入的 `9005` 落到不认识的 `exec_button(9005)` 空转。现抽出 `dispatch_queued_action_main(int a)`，放行 `9001..9005` 并单独处理 `9008`（手动推加炸），离线测试直接端到端验证分发。

### 3. 已知副作用如实说明
- 推加炸使用的是游戏原生 `dmgType=5` 分支，每个客户端本地都会在落点执行 `CreateExplosion`（爆炸特效+物理推力）和 `TerrainManager.DeformTerrain`（地形坑）以及地形坑同步字符串记录。由于包在所有客户端本地执行，**无法仅靠改包格式实现“别人手机只挨炸不挖坑”**。因此平时用默认「智能推炸」模式可保持纯伤害零挖坑，只有锁血目标触发或手动点「推加炸」时才产生局部爆破；爆炸物理推力在爆点附近对周围刚体也有推开作用（单体行内点名伤害严格只算勾选 `netId`）。

### 4. 离线验证（qemu-aarch64 + 真 `libil2cpp.so`）
- 五配置全部 **0 失败**：菜单英文 `111/111`、菜单汉化 `119/119`、清道夫英文按钮 `105/105`、清道夫汉化 `113/113`、清道夫美化版 `115/115`。
- 清道夫版 `g_hook_ok` 仍为 `ENABLE_ZH ? 6 : 5`、`g_hook_fail=0`（**0 新增 Dobby hook**），0 透视方框。
- 测试覆盖：本地假死移动自动推炸且先于推炸只发纯伤害、推炸包格式与唯一 `netId` 点名、旧 `t=1` 包为 0、正常死亡躺尸不误判与真重生停火、跑步 30m 掉血不误判、关连击 200ms 硬清理、双模式切换与立即爆破、手动推炸 9008 队列端到端与 toggle 停止、9005 死分支修复、中英文按钮文案 JNI、HP/ID 表 `suspectedLock`/`jobState` 快照。

## 美术替换与管线
- **`beauty/patch_assets.py`**：基于 UnityPy 从干净 `data.unity3d` 读取并生成 `gnsj/beauty_dist/data.unity3d`。
  - 使用 `lz4hc` 并修复 UnityPy `chunk_based_compress` 累计长度比较的官方 bug（否则第二块后全部退化为未压缩）。
  - 修改后的贴图像素写入原 `.resS` 槽位（放不下才 16 字节对齐追加），`image_data` 置空恢复 `m_StreamData`；新贴图也放 `.resS`。最终 bundle 仅 **100.17 MB**（原版 99.83 MB），消除 154MB 死 `.resS` 残留。
  - 注入 36 个新视觉子物体 `GNSJ_BeautyVisual`（17 类枪械 `_Prefab`+`_Prop`、手榴弹 M24/MK2）：新 `Mesh`（pos/norm/tan/uv0 stride 48 顶点流 + 16bit index + 多 submesh `baseVertex=0` + `firstByte` 偏移）与新 `Material`（共享材质池，贴图同文件 `m_FileID=0` 引用）。旧非手部 `MeshRenderer.m_Enabled=false`（保留手部和可选 bipod），**不删任何 GameObject/Transform，不碰任何 Collider**。
  - 新模型枪口沿 +Z，按原版枪口尖（最前 3% Z 顶点均值）与 Z 前端精确对齐，保证管口位置与轴线不漂移。
  - 人物/坦克/房屋/地形/天空/军服法线与贴图精修详见 `gnsj/beauty_dist/gnsj_beauty_credits.txt`（已打进 APK `assets/`）。
- **`beauty/verify_bundle.py`**：全新重载成品 bundle，全量 368 张贴图解码 0 失败，对照组未改贴图逐像素 bit 不变，36 个新视觉模型索引/材质槽/贴图解析全部合法，Collider/Rigidbody/MonoBehaviour 等数量不变，并从成品渲染模型画廊。
- 素材来自 GitHub 上 CC0 仓库（`zuujis-cc0` 的 Poly Haven / ambientCG CC0 镜像、OpenGameArt CC0 条目镜像），脚本不内置二进制素材，按需用 `ghutil.get_raw_cached` 拉取。

## 本地光影开关 `BEAUTY_GFX`
- 纯本地 `QualitySettings.set_anisotropicFiltering(2)`、`set_shadowDistance(95)`、`set_shadowResolution(2)` 与方向光 `Light.set_intensity` / `Light.set_color_Injected(Color*)`（经反汇编确认 `_Injected` 为 `ref/out Color` 指针 ABI）。
- 按 Light 实例去重只在首次出现时应用一次，避免周期性脏化阴影贴图；关闭按钮立即恢复原版精确值（aniso Enable=1、shadowDist 50、shadowRes Medium=1、平行光原强度原色）。
- UI 为 `GnsjBridge` 左上新金按钮（仅 `nativeBeautySupported()==true` 时显示），SharedPreferences `gnsj_beauty_gfx` 记忆开关；JNI 只翻转原子状态并压 `9007` 队列动作，Unity 主线程执行。

## 验证
- 5 配置 qemu + 真 `libil2cpp.so` 全过 0 失败：菜单英 95/95、菜单汉 103/103、清道夫英 89/89、清道夫汉 97/97、清道夫美化 **99/99**（`hook_ok=6, hook_fail=0` 与普通清道夫汉化完全一致，0 新增 Dobby hook）。

---

# v1.0.6（清道夫专属更新：玩家 HP/ID 表 + 勾选指定抹杀）

- GitHub Release：<https://github.com/74267364484/gongneng-shijie/releases/tag/v1.0.6>
- 固定直连下载页：<https://a53a3e7cab05ad203.app.workbuddy.host/?sharecode=LNJ37JLGKS>
- 本次只更新两个清道夫包：`scav_zh`（`com.gnsj.scavzh`，清道夫汉化）与 `scav_en`（`com.gnsj.scav`，英文按钮）。菜单汉化继续沿用 v1.0.5。
- `versionName="0.7.6"`，`versionCode=106`，证书签名与旧版一致可直接覆盖。

## 新增玩家 HP / ID 表
- 屏幕右侧可折叠面板（纯 Canvas UI 列表，**不是世界透视框**，`g_esp_snap.count` 在清道夫模式仍恒为 0；**0 新增 Dobby hook**，清道夫 hook 数仍仅 5/6）。
- 每行：单选圈、昵称（队友/敌方配色）、`#netId`、彩色血条+HP 数值/阵亡、状态标签（已选/强压/打击）、水平距离+相对镜头方位（如 `右45°`）、队伍与高度差（如 `上+32m`）；表头下方显示自己 HP。
- 按当局固定 `netId` 升序排序，飞行目标距离变化不会导致行跳动；支持上一页/下一页按钮、手指上下滑动翻页、页码按钮定位已选所在页。
- 点行勾选指定 `netId`（自动切单体 scope、清除其它 netId 的 `ScavJob` 任务，再点一次或「取消勾选」按钮取消）；`scav_fire_once` 在 `g_scav_sel_netid != 0` 时严格按该 `netId` 查字典发纯伤害，目标不存在/阵亡/重生时**宁可停火也绝不回退打别人**。
- UI 线程 JNI 仅读快照或压负数动作码（`-(netId+1000)` 选人、`-100` 清空），不跨线程调用 Unity/IL2CPP API。

## 验证
- 四配置 qemu + 真 `libil2cpp.so` 测试 0 失败：菜单英文 91/91、菜单汉化 99/99、清道夫英文 85/85、清道夫汉化 93/93。

---

# v1.0.5（本次只发布两个汉化包：菜单汉化 `menu_zh` + 纯抹杀汉化 `scav_zh`）

- GitHub Release：<https://github.com/74267364484/gongneng-shijie/releases/tag/v1.0.5>
- 固定直连下载页：<https://a53a3e7cab05ad203.app.workbuddy.host/?sharecode=LNJ37JLGKS>
- 版本：`versionName="0.7.6"`（联机版本匹配）/ `versionCode=105`，签名证书与 v1.0.4 相同，可直接覆盖安装。

## 核心修复与新增
1. **悬浮「解封 / 刷新联机」按钮（免进单机局）**：
   - 菜单汉化：右上角小绿钮（菜单「地图与网络」内也有同名按钮）；清道夫汉化：左上按钮组底部绿钮。
   - 原理：原版 `MenuControl.Update` 自带隐藏重置（`H` 键删 `ImHakar` 后调 `SceneManager.LoadScene(0)`）。仅恢复 `interactable` 不够，因为封禁分支还会禁用并清空 `ipInput` 并调 `ApplyIpAndPort` 改地址端口、改灰按钮长英文文本。
   - 实现：UI 线程只入队动作（`9006` 或 `B_ONLINE_REFRESH`），Unity 主线程清 `ImHakar`/`ErrorTitle`/`ErrorReason` 并 `PlayerPrefs.Save()`（保留 `IpAddress`/`Username`），停掉活跃 `NetworkManager` 连接、恢复 `timeScale=1`，调精确重载解析的 `SceneManager.LoadScene(int 0)`；待新 `MenuControl.Start` 完成后自动调用原生 `onlinePanelButton.onClick.Invoke()` 并触发 `GetServers` 拉取列表。
2. **源头封禁拦截**：`Start` 封禁分支前提是 `HasKey("ErrorTitle")` 且 `errorTitle` 小写含 `"banned"`（唯一写入方 `GameUtility.SetErrorScreen`）。`h_PP_SetString` 拦截含 `banned` 的 `ErrorTitle` 写入并删除相关键；每次 `Start` 前后清理并恢复 `onlinePanelButton`/`ipInput`，修复 `s_pending_online_btn_restore` 只生效一次的问题。
3. **修「跑不动只能飞」**：
   - 根因：菜单壳 `loadPrefInt` 在无 SP key 时返回 0 并调 `Changes` 把 native `g_int` 滑条默认值（如 `S_SPEED=150`）覆盖为 0，UI 却又显示 `min=150` → 开加速变 5% 龟速而飞天 16m/s 正常；`FOV` 滑条也被清成 0 压成 50 度。另有 `F_SINK` 钻地关了不恢复 `useGravity`、`F_VEHFLY` 关了不恢复载具重力的问题。
   - 修复：`loadPrefInt`/`loadPrefString` 改为纯 SP 读取（不回写 `Changes`），启动补齐缺失 SP 默认项（不覆盖用户存档），native `Changes` 对 SeekBar 钳制 `[minV,maxV]`；去掉 `Movement` hook 改 `playerSpeed` 字段，改为在原生 `FixedUpdate` 后只缩放水平速度 `x/z`（不动 `v.y`）；按 `Rigidbody` 指针跟踪被关过 `useGravity` 的对象并在关开关/换实例/上下车时精确恢复。
- 验证：四 native 库编译通过；qemu + 真 `libil2cpp.so` 测试菜单英文 77/77、菜单汉化 85/85、清道夫英文 71/71、清道夫汉化 79/79（全部 0 失败；清道夫保持 0 玩法 hook）。

---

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


## v1.0.2 修复与新增（2027-01-01）
1. **根治“抹杀/群杀/秒杀把人炸出世界、挖地形，关掉菜单还掉”**：
   - 根因：此前使用 `dmgType=5`（vehicleExplosion）通道，而 `HandleDamageRPC` 在 2..5 爆炸分支中**在每个客户端无条件调用 `CreateExplosion`（含 `ExplosionForce` 刚体爆炸推力）和 `TerrainManager.DeformTerrain`（永久挖掘地形弹坑）**；且 `do_mass_kill` 把爆炸中心设在本地玩家头顶 +2 米，导致玩家自己被炸飞/掉进自己脚下弹坑；地形形变与已被 `F_AIRRES` 累加改写的 `choosenSpawnPos` 在关开关后不会复原。
   - 修复：抹杀、一键群杀/清场/自动群杀、秒杀补刀全部改用 **`dmgType=0`（DamageType.accident）纯伤害包**（`_target=目标数字 netId`、`_dmg=255`、`_data=""` 非空空串）。已核实 `dmgType=0` 分支在 `ClientKillLogics(issuedPlayer=null, ...)` 中直接扣血（无友伤判断），随后检查 `_data.Length<1` 直接 `ret`（`0x123bc18`），**0 爆炸、0 地形形变**。
2. **清道夫抹杀采用“打死为主，检测锁血再强压”**：
   - 默认纯伤害打击窗口约 1.3s，正常目标死亡/进入重生即停止；开启“连击”则按间隔持续。
   - 锁血判定（主线程采样）：目标本地血量被扣空后无重生计时又回满 ≥2 次（对方客户端 `RpcUpdateHealth` 心跳回传高血量），或承受 ≥6 轮纯伤害后窗口内仍持续移动 >4m。判定后进入 6s 强压模式，交替发 `dmgType=0` 纯伤害与 `dmgType=1` 子弹头（`_data="1"`）触发 `GotHitFrom` 受击反馈，**绝不发送 2..5 爆炸包**。关闭“连击”立即停止所有打击任务。
3. **菜单危险项默认全关与即时恢复**：
   - `F_WALLCLIP`（穿墙）、`F_MODELCLIP`（改为“穿人”）、`F_FLY`（飞天）、`F_LOWG`（低重力）、`F_VEHFLY`（飞车）、`F_AIRRES`（空中复活）默认全部改为关。
   - 穿墙关闭碰撞体绑定具体对象指针，关开关下一帧立即 `SetPlayerColliders(true)`。
   - 穿人不再调用 `SetPlayerColliders` 禁用别人的物理胶囊（`controllerColliders`），改用 `Physics.IgnoreCollision(myCapsule, otherCapsule, true/false)` 只忽略玩家之间的碰撞，关闭时逐对恢复。
   - 空中复活只读重生后坐标临时 +80m 并锁定若干帧，**绝不写回 `choosenSpawnPos` 原字段**；关闭开关立即清空覆盖帧。
4. **两种假设备 ID 功能，菜单版与清道夫版均有**：
   - 原理：hook `PlayerControl.CmdSyncPlayersData(string,int,string)` 替换第 3 个参数（默认关闭时纯透传）。服务端仅在首次 `deviceID` 为 `"null"` 时接收绑定，并用 `CleanString` 去 `/|<>*` 与 Trim，无加密校验；空串/`"n/a"` 会被服务端写成 `"null"`，因此本地清洗后为空时自动回退到 32 位随机 hex。
   - 模式一“每局随机假 ID”：同一 `PlayerControl` 对象（同一局）保持同一个 32 位 hex 随机串，新 `PlayerControl` 对象（新局/重连）自动生成新随机串。
   - 模式二“自定义固定假 ID”：使用用户指定字符串（非空才生效）。
   - 菜单版入口：`Map & Network` 分类下 `伪造上报设备ID` 开关 + `设备ID模式` 下拉（Random Each Match / Custom Fixed）+ `自定义设备ID字符串` 输入框。
   - 清道夫版入口：左上角抹杀面板新增 `随机假ID` 开关按钮（切换关/每局随机）和 `自定义ID` 按钮（弹出原生输入框输入固定假 ID、或恢复真实 ID），配置持久化在 `SharedPreferences`（`gnsj_scav_devid`），跨局跨重启保留，每局首次上报自动替换。

## 离线验证（v1.0.2）
四种构建在 qemu-user + 真 `libil2cpp.so` 下全部通过：**菜单英文 41/41、菜单汉化 49/49、纯清道夫英文 42/42、纯清道夫汉化 50/50，0 失败**。新增断言覆盖：纯伤害群杀仅含 `dmgType=0` 且排除队友/自己/target=0、秒杀补刀仅纯伤害且限流、穿墙立即恢复碰撞、穿人只调用 `IgnoreCollision` 且成对恢复、空中复活不改 `choosenSpawnPos`、清道夫普通目标按时停止打击、锁血目标进入强压仍 0 个 `2..5` 包且关连击清空任务、假 ID 开关透传/随机稳定与跨对象变化/自定义/空值回退。


## v1.0.3 修复（菜单记忆、防掉出地图、IP 验证机制说明与假 ID 补长）

### 1. 服务端 IP 与设备号验证机制（反汇编结论）
- 服务端 `_ip` 来自 `connectionToClient.get_address`（`KcpTransport.ServerGetClientAddress` -> `KcpServer.GetClientEndPoint` -> `Extensions.PrettyAddress`），为 socket 真实对端 **纯 IP 字符串（不含端口）**，客户端参数或 hook 无法伪造。
- 封禁/踢出匹配 `ServerLocalUsers.IsSameOffender(user, ip, deviceID)`（`0x1202a68`）：`(user.ip == ip) || (IsUniqueDeviceID(deviceID) && user.deviceID == deviceID)`——**IP 相等 OR 有效设备号相等**，任一命中即算同一人；被 `GetUserState`、心跳 `CmdHeartBeat`、`SlowUpdate` 调用。因此只改 deviceID 无法绕过 IP 封禁（需网络层更换出口 IP），改 IP 不在客户端能力范围内。
- `IsUniqueDeviceID`（`0x1202cac`）：非空、非 `"null"` 且长度 **24..64** 字符才返回 true。自定义假 ID 短于 24 字符时 v1.0.3 会确定性补齐到 32 字符（保留前缀，后缀由输入串的 FNV-1a/xorshift 确定性生成，同一输入每次补全相同），确保被服务端视为有效 deviceID。
- `IsSameAdmin`（`0x1202d30`）：生效条件为 `user.deviceID == deviceID && IsUniqueDeviceID(deviceID)`（IP 兜底为不可达分支），只认有效 deviceID；开启随机假 ID 会使自身管理员身份失效（若原本有）。

### 2. 修复菜单不记忆选择（菜单英文版与菜单汉化版）
- 根因：Java `changeFeatureBool` 虽写了 SharedPreferences（文件名 `<包名>_preferences`，key 为 `String.valueOf(id)`），但读取函数 `loadPrefBool`/`loadPrefInt`/`loadPrefLong`/`loadPrefString` 只有在静态变量 `Preferences.loadPref == true` 时才采用读取结果，而 `loadPref` 默认 false 且从不被置 true。它们随后还会把默认值通过 `Changes` 回调发给 native 覆盖 `g_on/g_int/g_str`——导致每次展开菜单或切换分类时所有控件都弹回默认（滑条弹回 min、文本弹回空），重启也记不住。
- 修复：
  1. `scripts/build_packages.py` 在菜单版回编译前用 `patch_preferences_smali()` 把 `Preferences.smali` 中 4 处 `sget-boolean vX, ...->loadPref:Z` 替换为 `const/4 vX, 0x1`，强制 4 个 `loadPref*` 始终从 SharedPreferences 读取并回调 `Changes` 同步给 native。
  2. native `JNI_OnLoad` 在 `init_feature_defaults()` 后立即调用 `restore_saved_prefs(env)`：通过 JNI 读取 `<包名>_preferences` 中 `contains(key)` 为 true 的项（仅恢复用户显式改过的项；SeekBar 值限制在 `[minV,maxV]` 内），重启进程未开菜单时也立即按用户设置生效。
  3. `j_GetFeatureList` 的 Toggle `_True` 后缀改为根据当前 `g_on[r.id]` 实际状态生成。

### 3. 根治“还是会掉出地图”（菜单版）
- 根因（反汇编 `PlayerControl.Update` `0x1227720`–`0x12278fc` 与 `Respawn` 协程确认）：
  - 游戏自救机制：环境/溺水计时耗尽时本地对自己发 `CmdDamageEntities(dmgType=0, dmg=15, target=自己netId, _data="drown")`，`health<=0 && dead==0` 时置 `dead=1` 并 `StartCoroutine(Death())` → `Respawn` 协程拉回地面；`SafeToDeploy(pos)` 全游戏唯一调用点在 `Respawn` 协程（`0x1234654`），返回 false 时自动换安全落点（日志 `"not safe to deploy switching position.."`）。
  - 旧版默认开 `F_GOD` 每帧硬写 `health=100, dead=0` 且 `h_CKL` 拦截一切伤害 → `drown` 被挡，玩家在地图外死不了也触发不了重生；`F_SKIPDEPLOY` 把 `SafeToDeploy` 恒改为 true → 绕过唯一安全落点保险；`F_ONEHIT` 把对自己 `netId` 发的 `drown` 伤害从 15 放大到 255。
- 修复（按确认方案）：
  1. `h_CKL` 中 `F_GOD` 只拦截 `dmgType != 0`（子弹 `1` 和爆炸 `2..5`），放行 `dmgType == 0` 的意外/溺水伤害；`F_VEHGOD` 同理。
  2. `h_PC_Update` 的 `F_GOD` 彻底不再硬写 `health`、`dead`、`hcCd`；`F_SKIPDEPLOY`、`F_FASTHEAL`、`F_HEALNOCd` 默认全部改为 **关**（避免回血抵消 drown 扣血）；`F_GOD`（挡子弹爆炸）和新增 `F_AUTORESCUE`（防掉出地图自动拉回）默认 **开**。
  3. `h_CmdDamage` 仅在 `target != get_netid(me)`（目标是别人）时才修改伤害字节或追加补刀，打向自己的 `drown` 包原样透传 15 点伤害。
  4. 新增 `F_AUTORESCUE`（菜单“移动”分类，默认开）：每 1.5 秒在原生 `IsGrounded` 且非穿墙/飞天/钻地状态下缓存安全地面坐标与平滑基准高度；当玩家低于该基准 80 米以上并持续满 3 秒未恢复时，自动 `teleport_local` 拉回最近安全地面（+2m）并清零速度恢复重力，输出 `AutoRescue` 日志。

## 离线验证（v1.0.3）
四种构建全部 0 失败：**菜单英文 50/50、菜单汉化 58/58、纯清道夫英文 47/47、纯清道夫汉化 55/55**。新增断言覆盖：God 不硬写 health/dead、只挡 dmgType=1/5 放行 dmgType=0、drown 自伤包保持 15 不被 OneHit 放大、自定义短假 ID 确定性补齐 32 且长串原样发、AutoRescue 3 秒宽限后拉回安全地面、开关默认值符合预期。


## v1.0.4 重要纠正与修复（基于用户实测反馈重新反汇编）

### 1. 纠正“封禁是 IP 级”的错误推断：实为本地 PlayerPrefs["ImHakar"]
- 用户实测“删除重下封禁消失、能照常进”。复查反汇编证实用户判断正确：
  - `MenuControl.Start`（`0x11f01e8`–`0x11f06c0`）在主菜单本地读取 `PlayerPrefs`：
    - 若 `PlayerPrefs["ErrorReason"]`（`0x11f0264` 读取）小写后包含 `"banned"`，则执行 `DateTime.Today.AddDays(4)` 并 `ToShortDateString` 写入 **`PlayerPrefs.SetString("ImHakar", ...)`**（`0x11f0318`，封 4 天）并立即对 `onlinePanelButton`（字段偏移 `0x50`）调用 `Selectable.set_interactable(false)`。
    - 随后（`0x11f03ac`–`0x11f0474`）若 `HasKey("ImHakar")` 且到期日期减 `Today` 的 `TotalDays > 0`，显示 `"Unfortunately you've been <color=red>banned</color> and you can't access the online tab for ... days"` 并把 `onlinePanelButton` 置灰禁用。
  - 因此这是**纯客户端本地存档封禁**（卸载/清数据重装清空 `PlayerPrefs` 立即解封），与服务端 IP 无关。且只删 `ImHakar` 不清 `ErrorReason` 会被重新写入，故需拦截写入本身。
- 修复（四版默认启用）：
  - hook `PlayerPrefs.SetString`（RVA `0x25bcd2c`）：当 key 为 `"ImHakar"` 时拦截不写入并 `DeleteKey("ImHakar")`。
  - hook `MenuControl.Start`（`0x11ee0c4`）：调用原函数前先 `PlayerPrefs.DeleteKey("ImHakar")`，使原生 `Start` 不进入封禁分支。
  - 在 `EventSystem.Update` 主线程每 2 秒执行 `clear_local_ban_and_restore_online()`：清 `ImHakar` 并通过 `Resources.FindObjectsOfTypeAll(typeof(MenuControl))` 找到 `onlinePanelButton` 调用 `Selectable.set_interactable(true)`（RVA `0x27cdcb0`）恢复点亮——装后无需卸载或重进游戏即可恢复在线入口。

### 2. 假设备 ID 前移到网络连接认证阶段并保持一致
- 新发现：客户端在连接认证时由 `DeviceAuthenticator.OnClientAuthenticate`（`0x1ca3db4`，`Mirror.Authenticators` 命名空间）发送 `AuthRequestMessage.clientDeviceID`（值为 `SystemInfo.deviceUniqueIdentifier`，当且仅当其等于 `"n/a"` 时才从 `PlayerPrefs["deviceUniqueIdentifier"]` 读取兜底 GUID），服务端存入连接对象 `conn+0x18`。这比进对局后的 `CmdSyncPlayersData` 早得多。
- 修复：新增 hook `SystemInfo.get_deviceUniqueIdentifier`（RVA `0x25c7d68`）与 `DeviceAuthenticator.OnClientAuthenticate`（RVA `0x1ca3db4`）：
  - 开启随机假 ID 时，每次连接认证前刷新生成新 32 位 hex 随机串存入 `g_shared_fake_id`，认证包与后续 `CmdSyncPlayersData`（服务端写入 `PlayerControl.deviceID` 供心跳校验）统一返回同一个假 ID；同连接内稳定。
  - 自定义假 ID 实时按最新输入计算（短于 24 字符确定性补齐到 32 位，空/非法回退稳定随机 32 hex，24~64 原样发），任何时刻修改立即生效。默认仍为关闭（不开启时 `get_deviceUniqueIdentifier` 与 `CmdSyncPlayersData` 原样透传）。

### 3. 单机地图也会掉出地图的根因与修复
- 反汇编确认的状态机：
  - `PlayerControl.ready` 字段位于 `+0x78`（`safeToDeploy` 位于 `+0x79`，`spawnPos` 位于 `+0x1cc`）。`ready==false`（未部署/死亡等待重生）时，`SceneControl` 隐藏角色模型、启用 FlyCam，并把角色 `transform.position` 设为 **`Vector3.upVector * 999.0 = (0, +999, 0)`（高空待命隐藏点）**（`Vector3` 静态块 `upVector` 在 `+0x18`，乘常量 `999.0` @ `0x67e788`，由 `0x1227fe8` `set_position` 执行）。
  - 全 so 唯一把 `ready` 置 true 的位置在 `Respawn` 协程 `0x123452c`：协程只有在 `safeToDeploy` 为 true（若 false 则调 `SafeToDeploy(spawnPos)` 检测，不安全打印 `"not safe to deploy switching position.."` 换点）后才执行 `0x12342ac Transform.set_position(spawnPos)` 落地并设 `ready=1`。
  - 出界自救伤害：联机时 `UserCode_CmdHeartBeat`（`0x122fd40`–`0x122fdc8`）在 `ready==true` 且 `y < -5.0` 或 `y > 1010.0`（常量 `1010.0` @ `0x67e70c`）时发 `dmg=100, dmgType=0, _data="world"` 的 `RpcDamageEntities` 让玩家摔死重生；水下另有 `drown`（`dmgType=0, dmg=15`）。**单机地图不走网络服务端心跳，无此 `"world"` 出界扣血保护。**
- 根因：旧版菜单默认开加速 `F_SPEED`、滑步 `F_SLIDE`（每物理帧把水平速度乘 1.1 至 20 m/s，易隧穿地形缝隙）、无限跳 `F_INFJUMP`（`IsGrounded` 短路返回 true 跳过原生地面射线更新，污染 `grounded` 字段 `+0xad`），以及无敌 `F_GOD` 拦截了 `dmgType=0` 的 `"world"`/`"drown"` 自救伤害，加上 `F_SKIPDEPLOY` 每帧强写 `safeToDeploy=1` 让 `Respawn` 跳过安全落点检查。一旦在单机里穿模掉出地形便无机制救回。
- 修复：
  1. **默认关闭一切改变移动物理的开关**：`F_SPEED`、`F_SLIDE`、`F_INFJUMP` 默认改为关（其余危险移动项早已默认关），默认状态下角色移动物理与官方原版完全一致；并对 SharedPreferences 做一次性迁移（键 `gnsj_mig_v104_done` 不存在时清理旧的移动类开关存档并写回 false，之后用户手动开启的选择正常永久记忆）。
  2. `h_PC_IsGrounded` 改为**先调原函数 `o_PC_IsGrounded`** 让它正常更新内部 `grounded` 字段，仅在原函数返回 false 且无限跳开关开启时返回 true。
  3. `F_GOD` 维持只拦子弹（dmgType=1）与爆炸（2..5），放行 `dmgType=0` 环境自救伤害，绝不硬写 `health/dead`。
  4. `h_PC_RpcRespawn` 改为纯透传（删除原先在协程未落地时读取当前坐标写覆盖的逻辑——且旧 `g_respawn_override_pos` 实际为死变量未被读取）。
  5. `F_CUSTRES`（自定义复活点）与 `F_AIRRES`（空中复活）改为在原生 `ready` 从 `0->1` 上升沿（即原生协程已完成落地）后触发一次 `teleport_local`，绝不写 `choosenSpawnPos`、绝不捕获待命点坐标，且两者默认关。
  6. `AutoRescue`（默认开）重写：绑定 `local_player` 实例指针（`s_safe_owner`，换地图/新对局对象改变立即清空旧缓存，杜绝跨地图拉旧坐标）；仅在 `ready==1` 且原生 `IsGrounded` 站稳且不低于上次安全点 25 米时采样；触发条件为 `ready==1`、比最后安全地面低 40 米以上且连续 2.2 秒未踩到地面（再过 0.5 秒宽限，总约 2.7 秒）时拉回安全地面 +2m 并清零速度恢复重力。

## 离线验证（v1.0.4）
- 非测试真机编译 `gongneng.cpp` 通过；4 种构建在真实 `libil2cpp.so` 上 DobbyHook 全部 0 失败安装。
- 集成测试 4 种配置全部 0 失败：**菜单英文 59/59、菜单汉化 67/67、纯清道夫英文 55/55、纯清道夫汉化 63/63**（含 `ImHakar` 删除与 `SetString` 拦截单测、纯透传重生、ready 上升沿自定义/空中复活、新版 AutoRescue 2.2s 判定与跨实例重置、假 ID 认证共享一致性与自定义实时响应测试）。
