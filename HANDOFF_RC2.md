# 先看这里：公网交接包下载（新平台直接访问）

- **本文网页版（在线阅读）**：https://github.com/74267364484/gongneng-shijie/blob/main/HANDOFF_RC2.md
- **所有附件下载页（Release）**：https://github.com/74267364484/gongneng-shijie/releases/tag/v1.0.7-rc2-handoff
  - 美化 bundle（已修好闪退层级，直接打包用）：https://github.com/74267364484/gongneng-shijie/releases/download/v1.0.7-rc2-handoff/data_hq_rc2.unity3d
  - 源码/脚本/测试/签名密钥压缩包：https://github.com/74267364484/gongneng-shijie/releases/download/v1.0.7-rc2-handoff/handoff_rc2_src.zip
  - 交接文档本体：https://github.com/74267364484/gongneng-shijie/releases/download/v1.0.7-rc2-handoff/HANDOFF_RC2.md
- GitHub 直连慢时可在下载链接前加加速前缀 `https://ghproxy.net/` 或 `https://gh-proxy.com/`（前缀 + 完整 https 链接）。
- **原版底包 `Polyfield-0.7.6.apk`**：体积大未上传，用你自己手机/原版渠道里的 0.7.6 原版安装包（原包名 `com.MA.Polyfield`，`versionName=0.7.6`）；签名用压缩包里的 `gn.keystore`（密码 `gongneng123`，别名 `gnsj`），和新包名互不冲突即可。
- **新平台落地步骤**：把 `data_hq_rc2.unity3d` 和 `handoff_rc2_src.zip` 下到新机器同一目录（如 `/workspace/rc2/`），解压 zip；把下文所有 `$ROOT` 理解为你放置这些文件的根目录（源码对应放回 `gnsj/cpp/`、`gnsj/scripts/` 等，或直接按文档路径引用）。**bundle 已修好层级，不要再重跑 `patch_hq_rc2.py` 生成，否则会再次引入闪退孤儿节点。**

---

# 清道夫 / 原版美化 1.0.7.rc2 —— 跨平台交接文档

> 写于 2027-01-01 09:50（GMT+8）。原 WorkBuddy 沙箱额度用尽，交接给其他平台继续。
> **最重要的好消息：rc1 闪退的核心根因已经实锤定位，且 rc2 美化 bundle 已经修好并原地保存完毕，不需要重新生成贴图/模型管线（省 2 分钟且避免旧脚本 bug）。**
> 剩下要做的事只有 4 件：**①给用户看一张比 rc1 好的样例图 → ②打两个 APK → ③验证 → ④发布**。

---

## 0. 一分钟看懂当前状态

| 项目 | 状态 | 位置 / 说明 |
|---|---|---|
| **rc2 美化 bundle（已修好层级 bug）** | ✅ **可用，直接打包用** | `$ROOT/gnsj/beauty_dist/data_hq_rc2.unity3d`（**106.51 MB**，VRAM 估算 **128.1 MB**，168 贴图升级、143 材质调校，24 个仿真士兵部件父子双向一致已验证） |
| rc1 bundle | ❌ **已废弃，勿打包** | `data_hq_rc1.unity3d`（含同样的孤儿节点 bug，且纹理显存约 377.6MB；`*.bak_before_hierfix` 是其原始备份） |
| **rc2 清道夫版 APK**（带菜单+清道夫技能） | ⏳ **未打** | 方案见第 3 节 A |
| **rc2 原版美化 APK**（无菜单、无清道夫技能） | ⏳ **未打** | 方案见第 3 节 B |
| **rc2 样例图** | ⏳ **未产出** | 用户要求**先给看图，得比 rc1 好**，见第 2 节（附 5 分钟出图法与现成素材） |
| 真机/图形安卓模拟器验证 | ⚠️ **未做成** | 本机无 `/dev/kvm`，ARM64 图形安卓没跑起来，见第 5 节（**严禁对用户谎称已在模拟器实测通过**） |
| GitHub 发布 / 下载页更新 | ⏳ **未做** | 见第 6 节（注意：下载页 `app.workbuddy.host` 链接绑定旧沙箱，换平台后需处理） |

**环境根目录**：下文所有 `$ROOT` 均指
```
/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000
```
> 若换平台后沙箱文件不互通，至少要把这些文件/目录拷走：`gnsj/beauty_dist/data_hq_rc2.unity3d`、`beauty/fix_soldier_hierarchy.py`、`beauty/hq_src/`、`beauty/sky_src/`、`beauty/soldier_src/`、`beauty/model_io.py`、`beauty/hdr_io.py`、`beauty/rc2_assets/`、`gnsj/cpp/gongneng.cpp`、`gnsj/java/com/gnsj/GnsjBridge.java`、`gnsj/scripts/`、`base076/Polyfield-0.7.6.apk`、`keystore/gn.keystore`、`tools/apktool.jar`、`toolchain/`、`dobby_old/`、`gnsj/dist/`、`gnsj/out/`。

---

## 1. 用户需求（必须严格对齐，别再跑偏）

1. **做两个 rc2**（用户原话）：
   - “一个是清道夫版的” → 保留清道夫菜单与清道夫技能，带写实美化。
   - “一个是原版（没有菜单和清道夫技能）的” → **纯净 v0.7.6 原游戏**，只换美术资源，**绝不注入菜单/清道夫/GnsjBridge**。
2. **先看图像样例，得比 rc1 好**（用户原话：“先给我看看图像事例，得比 rc1 好” → “直接给我看看吧，别废这么多事”）。用户认可后再全量打包（也可以打包并行做，但**图一定要先发给用户看到**）。
3. 历史偏好红线：
   - 要 **使命召唤级别的写实精度 + PBR 材质质感**，不要黑白红胶片滤镜等风格化方向（`preview_noir_rc1.png` 那方向已被否）。
   - 人物建模**不要方块小人**，要**仿真建模**。
   - **图必须展示给用户看**（用户原话：“图也要给我看看哇！别光自己看了”）。换平台后直接把 PNG 图片输出到对话里。
   - 讨厌磨蹭、讨厌虚假验证（“不是让你安装了个模拟器检验能不能正常进入吗？！”——实际上 rc1 没做过模拟器实机验证，只做了静态检查和 qemu 用户态逻辑测试）。

---

## 2. rc1 闪退根因（已实锤）与 rc2 已做的修复

### 2.1 根因一（直接 native 崩溃元凶）：注入士兵的父子 Transform 双向不一致（孤儿节点）
用 `read_typetree()` 检查原 `data_hq_rc1.unity3d` 和未修的 `data_hq_rc2.unity3d`，发现**确定性的孤儿节点**：
- 以 `GNSJ_RealSoldier_USA_Head` 为例：它的 Transform 的 `m_Father` 指向某根骨骼（如 `mixamorig:Head` pid=2244），但 **`mixamorig:Head` 的 `m_Children` 里没有这个 Transform**（children 里只有 GER 的部件 4696）。
- rc1 每文件 6 个这种孤儿，rc2 每文件 6 个（`sharedassets1.assets` 与 `level1` 各 6 个，共 12 个）。
- 后果：Unity 加载关卡/prefab 构建 Transform 树时，`m_Father` 与父 `m_Children` 不互逆，直接触发 native 层错误/崩溃 → **一进场景就闪退**。另外 USA 部件还错误挂到了别的骨架骨骼下。

**为什么会写坏**（`beauty/patch_hq_rc2.py` 原 650 行附近）：
1. 骨骼查找 `bone_pid = [pid for pid ... if go.m_Name == bname][0]` 在**全文件**找第一个同名骨骼。文件里有 `PolySoldier_USA` 和 `PolySoldier_GER` 两套骨架，都有 `mixamorig:Head` 等同名骨骼，`[0]` 导致 USA 部件也匹配到第一套骨骼（日志确认 root 名分别是 `PolySoldier_USA` 和 `PolySoldier_GER`，共 4 套 Hips：2 文件 × 2 variant）。
2. 挂载代码：
   ```python
   bt = tmap_file[sf_name][bone_pid][0].read_typetree()
   bt['m_Children'].append({'m_FileID': 0, 'm_PathID': new_tr.path_id})
   tmap_file[sf_name][bone_pid][0].save_typetree(bt)
   ```
   循环里对**同一个 `bone_pid`** 反复 `read_typetree → append → save_typetree`，第二次 `read_typetree()` 读到的是旧树（UnityPy 读取/缓存机制），把第一次 append 覆盖掉 → `children` 只剩最后一个孩子（长度 1）。

### 2.2 根因二（显存/内存预算过高）：4K 贴图把显存推到 377.6 MB
- rc1 大量贴图换成 4K，按格式与 mip 估算**纹理显存约 377.6 MB**（还不含 il2cpp/Unity 引擎本体内存和场景加载峰值），手机上极易 OOM/卡顿。
- rc2 已改为**移动端安全预算**：最大贴图 ≤2048（天空 2K、士兵 diffuse 1K、法线多为 512、枪械/装甲/建筑 1024、Normal 512），`aniso=4`；bundle 体积 **106.51 MB**（比原版 `data.unity3d` 的 100.16MB 略大，打出来 APK 约 280MB，而不是 rc1 的 473MB）。

### 2.3 已完成的修复（可直接信任，已通过独立复检）
- 新增脚本：`$ROOT/beauty/fix_soldier_hierarchy.py`（内置了正确的 `fixed_chunk_based_compress` monkey-patch，见 2.4）。
  - 从每个 `mixamorig:Hips` 沿父链向上确认所属根 GameObject 名（`PolySoldier_USA` → variant `USA`，`PolySoldier_GER` → variant `GER`），在该**骨架子树内**找 22 根骨骼。
  - 先从所有骨骼的 `m_Children` 中清除旧 GNSJ 子引用，再把 24 个 `GNSJ_RealSoldier_{VAR}_{PART}`（每文件 12 个：Head/Spine2/LeftArm/RightArm/LeftUpLeg/RightUpLeg × GER/USA）**一对一挂到同 variant 骨架对应骨骼**，内存里统一改完后**每个对象只 `save_typetree` 一次**，彻底解决 append 覆盖问题。
  - 已对 `data_hq_rc2.unity3d` 执行完成，并**重新打开文件独立复检通过**：所有 GNSJ 部件 `m_Father` 与父 `m_Children` 100% 互逆、每套骨架 12 个槽位精确匹配、贴图抽样解码正常。
- 附带检查（原始 bundle 自带的 4 个 stripped 引用如 `pid=4216` 属于原版 Prefab 正常现象，校验脚本只对 `GNSJ_RealSoldier_` 相关引用做严格断言，勿把原版 stripped 引用当 bug 误改）。

### 2.4 UnityPy 相关的大坑（接手者必读，血泪教训）
1. **`chunk_based_compress` 累计长度 bug**：UnityPy 自带函数里写的是 `if len(compressed_data) >= chunk_size:`（判断**累计已压缩总字节数**是否超过 128KB 块大小），导致只有前 ~128KB 压缩产物正常压缩、后面全按未压缩存储，体积翻倍（106MB 变 213MB）。**必须 monkey-patch 成按当前块 `len(compressed_chunk)` 判断**——正确实现已放在 `fix_soldier_hierarchy.py` 和 `patch_hq_rc2.py` 第 64–84 行。**任何独立脚本 `bf.save(packer='lz4hc')` 前都必须先执行这段 monkey-patch。**
2. **不要用 `o.path_id` 或 `o.read()` 校验父子树**：`o.path_id` 属性与 `sf.objects` 的真实 key（落盘 path_id）在 `clone/save_typetree` 后可能不一致；`o.read()` 有缓存。**校验父子关系一律用 `sf.objects` 的 `(file_name, pid_key)` + `o.read_typetree()`**。之前 `patch_hq_rc2.py` 自带的 `validate_bundle` 因为用了 `o.read()` 缓存和 `o.path_id`，自报 `transform_mismatch: 0` 是**假绿**，不可信。
3. `patch_hq_rc2.py` 末尾在 `validate_bundle` 定义之前就调用它（会 `NameError`），仅影响收尾，bundle 文件在调用前已保存。
4. **若要重跑 `patch_hq_rc2.py` 重新生成 bundle**（正常情况**不要重跑**，直接用修好的 bundle 即可）：必须先改两处，否则重跑会再次产生孤儿：
   - 用 `bone_world_matrices` 向下 DFS 时顺带记录该骨架子树的 `{骨骼名: pid}`，**在该子树内**查 `bone_pid`（不要全文件搜 `[0]`）；
   - `m_Children` 改为收集所有待加子节点后，对每个骨骼只 `read_typetree()` 一次、一次性 extend 全部子节点、`save_typetree()` 一次。

---

## 3. 打两个 APK 的具体做法

### 通用参数与工具路径
- `$ROOT = /root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000`
- 原版底包：`$ROOT/base076/Polyfield-0.7.6.apk`（247 MB，原始包名 **`com.MA.Polyfield`**，原版 `versionName="0.7.6"`；`$ROOT/base076/` 下还有 `config.arm64_v8a.apk` 与 `config.armeabi_v7a.apk` split 包）。
- 打包脚本参考：`$ROOT/gnsj/scripts/build_packages.py`（重要常量都在前 40 行与 220–320 行）。
- **联机铁律：`versionName` 必须保持 `"0.7.6"`**（游戏用 `Application.version` 做服务器 JOIN 校验，改成 `1.0.7` 会导致连不上服；`build_packages.py` 也是这么做的）。APK 文件名和桌面显示名可以带 rc2。
- apktool：`java -jar $ROOT/tools/apktool.jar`
- build-tools（含 `zipalign`、`apksigner`、`aapt2`）：`$ROOT/toolchain/android-15`
- 签名：`--ks $ROOT/keystore/gn.keystore --ks-key-alias gnsj --ks-pass pass:gongneng123 --key-pass pass:gongneng123`
- 包内 bundle 路径：`assets/bin/Data/data.unity3d`，**必须为 STORED（不压缩，`compress_type == 0`）**！`build_packages.py` 里有硬断言 `du_info.compress_type == 0`。如果 `apktool b` 后它变成了 deflate，需要在 `apktool.yml` 的 `doNotCompress` 里加上 `data.unity3d`（或 `- assets/bin/Data/data.unity3d`），再用 `zip`/`zipalign` 保证无压缩存储后重新签名（注意先 `zipalign -P 16` 再 sign，改 zip 后必须重签名）。打包后务必用 `zipfile` 断言 `compress_type == 0` 且 `sha256` 与源 bundle 一致。
- 美化 credits 文件：`$ROOT/gnsj/beauty_dist/gnsj_beauty_credits.txt` → 放入 APK `assets/gnsj_beauty_credits.txt`（CC0 素材署名清单，建议保留并追加新用到的 CC0 条目）。

### A. 清道夫版 rc2（有菜单、有清道夫技能）
最快做法：复制/修改 `gnsj/scripts/build_packages.py` 加一个变体，不要动已有变体：
1. `ALL_VARIANTS` 增加：
   `('scav_hq_rc2', 'com.gnsj.scavskinrc2', '功能世界·写实RC2', '0.7.6', 'scav_hq_rc2', 2)`
   - 独立包名 `com.gnsj.scavskinrc2` 可与原版、清道夫旧版共存（若想覆盖 rc1 可直接用 `com.gnsj.scavskinrc1`，同 keystore 签名可覆盖安装）。
   - `versionCode` 设为 `1072`（`build_packages.py` 里 `1071` 硬编码的几处：`78` 行附近、`254` 行、`295` 行，都要同步适配 `1072`，或改成按 key 映射的 dict 更干净）。
   - 文件名逻辑 `APP_VER_RC1 if key == 'scav_hq_rc1' else APP_VER` 需改为对 `scav_hq_rc2` 使用 `'1.0.7.rc2'`。
2. 编译 native `so`：
   - 源码：`$ROOT/gnsj/cpp/gongneng.cpp`（清道夫 v1.0.7 全部逻辑已在其中：双模式智能推炸/全程爆破、手动推加炸、5 条锁血铁证等）。
   - NDK：`$ROOT/toolchain/android-ndk-r27c`（`NDK` 环境变量指这里，`repo/scripts/build_native.sh` 默认找 `/opt/android-ndk-r27c`，注意传 `NDK=$ROOT/toolchain/android-ndk-r27c`）。
   - Dobby：`$ROOT/dobby_old/include` 与 `$ROOT/dobby_old/build/libdobby.a`（`DOBBY_INC`、`DOBBY_LIB`）。
   - 参考编译命令（与 `build_native.sh` 一致，额外加 `-DHQ_RC1=1`）：
     ```bash
     NDKB=$ROOT/toolchain/android-ndk-r27c/toolchains/llvm/prebuilt/linux-x86_64/bin
     $NDKB/aarch64-linux-android24-clang++ -shared -fPIC -O2 -std=c++17 -D_GNU_SOURCE \
       -DMODE_SCAV=1 -DMENU_ZH=1 -DENABLE_ZH=1 -DBEAUTY_GFX=1 -DHQ_RC1=1 \
       -I $ROOT/dobby_old/include -I $ROOT/gnsj/cpp \
       -o $ROOT/gnsj/out/lib_scav_hq_rc2.so \
       $ROOT/gnsj/cpp/gongneng.cpp $ROOT/dobby_old/build/libdobby.a -llog -ldl -static-libstdc++
     ```
   - 注意：`gongneng.cpp` 里 `#if HQ_RC1` 两处（约第 2272 行、3821 行）会把画质设为 `aniso=16, shadowDist=150`（或阴影距离 150）。**移动端安全起见，建议把 rc2 的这两处改为 `aniso=4`、`shadowDist` 调低（如 80~100）**，或新增宏 `HQ_RC2` 与 `-DHQ_RC2=1`。若改动 `gongneng.cpp`，跑一下逻辑测试（见第 4 节）确认编译无误。
3. 打包时 bundle 分支（`build_packages.py` 238 行附近）：
   - 对 `scav_hq_rc2`：`copy_fresh(ROOT + '/gnsj/beauty_dist/data_hq_rc2.unity3d', b_bundle_dst)`
   - 图标用 `$ROOT/gnsj/beauty_dist/icons_rc1`（已生成的写实图标目录，可直接复用，见 239–251 行 beauty 分支如何处理 `icons` 与 `credits`）。
   - 注入 so 目标是 `BUILD/lib/arm64-v8a/libLITEAPKS.COM.so`（沿用 `scav_hq_rc1` 的机制）。
   - `patch_activity(mode=2)` 注入 `GnsjBridge.start(..., 2)`（清道夫模式，无全功能菜单或纯抹杀菜单，按现有 `scav_hq_rc1` 行为即可，与 v1.0.7 清道夫版一致）。

### B. 原版美化 rc2（无菜单、无清道夫技能）
**不要**用 `build_packages.py`（它会注入 `GnsjBridge`、菜单 smali、`libLITEAPKS.COM.so`）。用**原始未修改 APK 全新解包**做底：

1. 全新解包（最干净，避免 `base076/src` 里残留的注入目录污染）：
   ```bash
   java -jar $ROOT/tools/apktool.jar d -f $ROOT/base076/Polyfield-0.7.6.apk -o $ROOT/orig_rc2_src
   ```
   检查：
   - `unzip -l $ROOT/base076/Polyfield-0.7.6.apk | grep 'lib/arm64-v8a/libil2cpp.so'`：确认 base APK 自带 arm64 库（若 libil2cpp 在 `config.arm64_v8a.apk` split 里，则 base 解包后 `lib/arm64-v8a` 可能缺库——务必检查！若缺，从 `base076/config.arm64_v8a.apk` 把 `lib/arm64-v8a/` 拷进解包树 `lib/arm64-v8a/`，保证单 APK 能装能跑；并确认 `smali` 目录里没有注入痕迹）。
   - 原版包名 `com.MA.Polyfield`。
2. 替换美术资源：
   - 复制 `$ROOT/gnsj/beauty_dist/data_hq_rc2.unity3d` → `$ROOT/orig_rc2_src/assets/bin/Data/data.unity3d`（先确认目标文件存在；清道夫版与原版**共用同一个美化 bundle**，因为动画控制器/模型引用/场景贴图槽位都是原版结构，12 个方块小人 SkinnedMeshRenderer 在 sharedassets1/level1 里也已在美化 bundle 中禁用并替换成仿真士兵）。
   - 如果只想给原版做更保守的处理，也可以复用同一 bundle——它是基于原版 1.0.6 美化版 `data.unity3d` 做的，不改玩法、碰撞体、刚体、脚本数量（已核对）。
3. 改 `AndroidManifest.xml`（独立共存）：
   - `package="com.MA.Polyfield"` → `package="com.polyfield.hqrc2"`（或 `com.MA.Polyfield.hqrc2`，只要与正版和其它变体不冲突）。
   - `android:label` 改为 `Polyfield 写实RC2`（可保持 `@string/app_name` 并改 `res/values/strings.xml` 里的 `app_name`，或参照 `patch_manifest` 直接写字面量 label，注意 `@string/` 引用一致性）。
   - `android:versionName="0.7.6"` **保持不变**；`versionCode` 可保持原值或改 `1072`。
   - 所有 `android:authorities="...com.MA.Polyfield..."` 把里面的 `com.MA.Polyfield` 替换为新包名（与 `build_packages.py` 的 `repl_auth` 逻辑一致，防止 Provider authority 与原版冲突导致安装失败）。
4. 检查 `apktool.yml` 的 `doNotCompress` 包含 `data.unity3d`（确保 STORED）。
5. 回编译、对齐、签名、校验：
   ```bash
   java -jar $ROOT/tools/apktool.jar b $ROOT/orig_rc2_src -o /tmp/rc2_orig_raw.apk
   BT=$ROOT/toolchain/android-15
   $BT/zipalign -f -P 16 4 /tmp/rc2_orig_raw.apk /tmp/rc2_orig_aligned.apk
   $BT/apksigner sign --ks $ROOT/keystore/gn.keystore --ks-key-alias gnsj \
     --ks-pass pass:gongneng123 --key-pass pass:gongneng123 \
     --out $ROOT/gnsj/dist/gongneng-orig_hq_rc2-1.0.7.rc2.apk /tmp/rc2_orig_aligned.apk
   $BT/apksigner verify $ROOT/gnsj/dist/gongneng-orig_hq_rc2-1.0.7.rc2.apk
   ```
   - 清道夫版预期输出名（与 `build_packages.py` 命名风格一致）：`gongneng-scav_hq_rc2-1.0.7.rc2.apk`。
   - **最终校验清单**（用 Python `zipfile` + `aapt2 dump xmltree`）：
     - 两个包的 `versionName` 都是 `0.7.6`；包名互不相同且不与正版 `com.MA.Polyfield` 冲突（原版美化版用自己的新包名）。
     - 两个包内 `assets/bin/Data/data.unity3d` 的 `compress_type == 0`（STORED），SHA-256 == `data_hq_rc2.unity3d` 文件 SHA-256。
     - **原版美化包**内不含注入的 `com/gnsj/GnsjBridge` smali、不含 `GnsjBridge.start` 调用、不含 `lib/arm64-v8a/libLITEAPKS.COM.so`（若原版自身无此 so）；**清道夫版**包含 `libLITEAPKS.COM.so` 且与编译产物字节一致。
     - `unzip -l` 确认两个包都有 `lib/arm64-v8a/libil2cpp.so`（能独立安装运行，不依赖 split config）。

---

## 4. 样例图（先给用户看！）与逻辑测试

### 4.1 样例图——最快出好图的方法（别再写半小时光线追踪）
之前两次试图写复杂的逐像素光线追踪场景渲染器，文件还没写完就被用户打断了（用户只想快点看到图，不要过程）。**不要重走弯路。**

**现成可复用的东西：**
1. `beauty/hq_preview.py`（203 行，**能直接跑**，rc1 样张 `/workspace/gnsj-dl/preview_hq_pbr.png` 就是它生成的）：
   - 里面的 `pbr_shade(color, normal, rough, metal, ao, size)` 是**已验证好用的 GGX + 法线扰动 + ACES 光照函数**，可直接 `from hq_preview import pbr_shade` 复用（ import 不会触发 `main()`）。
2. 已提取好的 **rc2 包内真实贴图**：持久目录 `$ROOT/beauty/rc2_assets/tex/`（16 张 PNG，包括 `GNSJ_Soldier_GER_Diffuse.png`、`GNSJ_Soldier_USA_Diffuse.png`、`Sherman_Albedo.png`、`metal_seamless_rust_by_jojo_ojoj.png`、`Village1_Texture.png` 等），同目录还有 **`old_soldier.obj`**（原版方块小人真实网格，520 顶点/354 面，配贴图 `tex/PolySolider_GermanHD_Edited.png`）。
3. CC0 4K 源贴图：`beauty/hq_src/`（`Ground037`、`Metal025`、`Fabric013`、`MetalPlates001`、`Wood066`、`Concrete034`、`Rust006`、`Rock030` 等，文件名规则 `{id}_4K-JPG_Color.jpg` / `_NormalGL.jpg` / `_Roughness.jpg` / `_AmbientOcclusion.jpg`）。
4. 天空 HDRI：`beauty/sky_src/kloofendal_48d_partly_cloudy_puresky.hdr` 等，用 `beauty/hdr_io.py` 的 `hdr_to_sky_pil(path, w, h)` 一行转成图。
5. 仿真士兵 glb：`beauty/soldier_src/world-war-ii-soldier.glb`（GER，19348 面）、`soldier-in-gas-mask.glb`（USA，19838 面），用 `model_io.load_model_parts(path)` 加载（需 `trimesh`，环境里已有）。枪 gltf 在 `beauty/models_src/polyhaven-models-weapons/bolt_action_rifle_7_62/`。
   - 注意：`model_io.render_model_tile` 光照偏平偏暗（rc1 第 9 行枪很暗就是它的锅），用它可以，但最好自己包一层提亮/对比，或用 `hq_preview` 风格的光照。

**5–10 分钟出一张高质量样张的建议排版**（宽 1500px 左右，一张图讲完）：
- **第 1 行：材质球特写矩阵（8 个球，比平面贴图立体得多）**：对一个半径 R 的圆内每个像素，球面法线 `N=(x, y, sqrt(R²-x²-y²))/R`，法线贴图采样后在该像素的切空间混合扰动 `N`，用 GGX（方向光 + 环境色 + 高光）+ 球底部接触阴影暗角渲染成球 → 一排 4 个或两排 4 个（枪钢 Metal025、装甲 MetalPlates001、军服 Fabric013、木纹 Wood066、混凝土 Concrete034、锈蚀 Rust006、岩石 Rock030、地面 Ground037）。材质球 + 地面色背景 + 简洁标题，质感会碾压 rc1 的平面截图。
- **第 2 行：仿真士兵 vs 旧方块小人**：左 tile 渲染 `old_soldier.obj`（贴图 `PolySolider_GermanHD_Edited.png`），中 tile 渲染 `world-war-ii-soldier.glb`（贴图用包内提取的 `GNSJ_Soldier_GER_Diffuse.png` 或 glb 自带贴图），右 tile 渲染 `soldier-in-gas-mask.glb`。标注“左：已替换掉的旧方块小人｜中/右：rc2 仿真士兵（包内真实贴图渲染）”。渲染可用 `model_io._raster_part` 但把其中的 `L` 主光方向和 `diff` 提亮（`diff = 0.45 + 0.65*lam`）或渲染后 `ImageEnhance.Brightness/Contrast` 调到清晰明亮，配 `hdr_to_sky_pil` 做的天空渐变背景。
- **第 3 行（可选）：天空 + 4K 地表/材质细节局部放大**，标明“全部贴图已按移动端安全预算压入包内（VRAM 128MB，防闪退），不是原样照搬 4K”。
- 字体：`/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc`。
- 输出路径建议：`/workspace/gnsj-dl/preview_rc2.png`，**生成后必须立刻通过对话附件/图片方式发给用户看**，并简短说明“这版既提升了材质立体感，又修掉了导致闪退的士兵层级问题并把显存预算压到 1/3”。

### 4.2 Native 逻辑测试（用 qemu 用户态）
- 测试源码：`$ROOT/gnsj/test/test_core.cpp`（含 v1.0.7 A–F 用例）。编译好的历史测试二进制在 `$ROOT/gnsj/test/t107_scav_hq_rc1`（aarch64 ELF）。
- 编译/运行方式：先 `head -40 $ROOT/gnsj/test/test_core.cpp` 看文件头是否记录了编译命令；若没有，用 `/usr/bin/qemu-aarch64-static` 跑 aarch64 可执行文件（动态链接的需 `-L $ROOT/sysroot` 或静态链接 `-static`，也可在历史记录 `/root/.codebuddy/projects/workspace/2f8a7d30-9c21-4f0b-1dae-069850576000.jsonl` 里搜 `t107_` 与 `test_core.cpp` 找到上次完整编译命令）。**若工具链/依赖一时配不起来，别在这上面卡超过 15 分钟**——本次主要是美术与打包改动，`gongneng.cpp` 玩法逻辑未动（除非你改了 `HQ_RC1` 宏的 aniso/shadowDist）。

---

## 5. 验证（用户对“模拟器检验能不能正常进入”极度在意）

**诚实的现状（必须转告用户或如实说明，绝不能编）：**
- 本沙箱 **`/dev/kvm` 不存在**（无硬件虚拟化），`grep flags /proc/cpuinfo` 无 vmx/svm。
- x86_64 AVD（`x86`、`x86g`）无法启动。
- `android-30/default/arm64-v8a` 镜像已下载在 `$ROOT/sdk/system-images/...`，但：
  - Android `emulator` 直接拒绝 x86_64 主机跑 arm64（提示 `CPU Architecture 'arm64' is not supported ...`，`ANDROID_I_WANT_MY_TCG=yes` 对该新版 emulator 无效）。
  - 内置 `qemu-system-aarch64-headless`（加 `LD_LIBRARY_PATH=$ROOT/sdk/emulator/lib64` 与 `ANDROID_I_WANT_MY_TCG=yes`）报音频/参数错误（exit 138）。
  - 用 apt 装的系统 `qemu-system-aarch64 -M virt` 直接加载 `kernel-ranchu` 能进内核，但因 Android 11 动态分区（super）在 ramdisk 挂载阶段卡住/重启，未进入桌面（日志在 `/tmp/qemu_full.log`，进程现已全部退出，无残留后台任务）。
  - `sdkmanager` 下载 `system-images;android-28;default;arm64-v8a` 失败（cmdline-tools 路径/网络源问题），清华镜像目录列表未返回有效包。
- 所以：**rc1 闪退没有在图形模拟器里复现过**，上面的根因是通过**直接解析 rc1 bundle 结构**找到的铁证（孤儿 Transform 层级 + 377MB 纹理显存）。

**接手后建议的验证路径（按可靠性排序）：**
1. **如果新平台有真 Android 手机、KVM 云机、MuMu/雷电/蓝叠模拟器或 Waydroid**：把两个 rc2 APK 传过去**真装真跑**：
   - 安装后启动 → 进主界面 → **开一局本地地图（重点！rc1 就是这里闪退）** → 观察仿真士兵是否正常显示（有无紫块/粉块/模型乱飞/缺部件）→ 帧率是否正常。
   - 清道夫版再测菜单呼出与技能；原版美化包确认**没有任何菜单和清道夫功能**、与原版联机协议一致。
   - 若崩：`adb logcat -b crash -d` 或 `adb shell cat /data/tombstones/*` 抓 tombstone 回来看 native backtrace。
2. **如果新平台仍然是无 KVM 的 Linux 沙箱**：
   - 直接告诉用户实情：“本环境无硬件虚拟化，跑不了 ARM64 图形安卓模拟器；这次把闪退根因（士兵骨骼父子层级损坏 + 4K 显存超标）从包结构层面修掉并做了严格静态校验，请你装上先开一局本地试试，若有问题把崩溃日志发我立刻修。” **宁可坦诚，也不要再说“已在模拟器检验正常进入”。**
   - 静态校验清单（必须全过再交付）：
     - `read_typetree()` 校验所有 `GNSJ_RealSoldier_` 部件父子互逆、挂到对应 variant 骨骼、骨骼各挂 1 个。
     - 全部 12 个 `GNSJ_RealSoldier_*_Mesh` 索引不越界（`max(index) < vertexCount`）、顶点流长度足够。
     - 纹理尺寸 ≤2048、显存估算 <150MB、所有 `m_StreamData` 偏移+大小不超出对应 `.resS`。
     - 对比原版 `base076/src/assets/bin/Data/data.unity3d`（或原版 `data.unity3d`）：**碰撞体（BoxCollider/MeshCollider/CapsuleCollider 等）、Rigidbody、MonoBehaviour、AnimationClip/AnimatorController 数量一致**（保证不改玩法物理与联机）。
     - 两个 APK 签名校验通过、`.so` 与 bundle SHA 匹配、`versionName=0.7.6`、原版美化包无任何菜单/技能注入。
     - 可选：在 bundle 上用 UnityPy 完整解码全部 Texture2D（跳过 0×0 动态字体占位，之前 5 张 0×0 解码失败属正常）。

---

## 6. 发布与分发

1. **GitHub**：
   - 仓库：`74267364484/gongneng-shijie`（私有/公开见现有配置，`gh` 与 git 凭据在原沙箱已登录；历史 release `v1.0.7`、`v1.0.7-rc1`，commit `fd9ae94`、`1c07080`）。
   - 建议 tag：`v1.0.7-rc2`，上传两个 APK 附件。
   - **历史坑**：GitHub Release 直接 PATCH 发布接口曾返回 502；解决办法：先用 REST API 创建 draft release → 上传 assets → 重试 PATCH 发布（把 `draft:false` 在创建时设好也可，或重试机制）。
   - 如果换平台后没有 GitHub token，让用户提供或只用下载页/GitHub 网页手动传。
2. **下载页**：
   - 文件：`/workspace/gnsj-dl/index.html`（把两个 rc2 入口放最顶上，写明 SHA-256、包名、能否共存、修复说明、样例图）。
   - **重要**：旧分享链接 `https://a53a3e7cab05ad203.app.workbuddy.host/?sharecode=LNJ37JLGKS`（含 `?sharecode=` 参数直链）是由旧 WorkBuddy 沙箱托管的。换平台后：
     - 若还在原 WorkBuddy 沙箱运行，更新 `index.html` 并用 `cp`/`ln`（**用 `cp`，硬链接跨设备会失败或占空间注意**）把 APK 放进 `/workspace/gnsj-dl/` 即可沿用；
     - 若换到完全外部平台，无法更新该链接内容，只能引导用户去 **GitHub Release 下载**（或新平台自己的托管），文档和回复里务必向用户说明清楚。

---

## 7. 建议的执行顺序（照做最稳，少返工）

1. **先出样例图**（第 4.1 节 5–10 分钟法），直接发给用户看，告诉他：
   - 闪退根因已查到并修好（士兵骨骼层级损坏 + 显存从 377MB 压到 128MB）；
   - rc2 有两个包（清道夫版 + 无菜单无技能的原版美化）。
2. 用户看图的同时（或若用户催就直接并行）按第 3 节打出两个 APK（先备份 `data_hq_rc2.unity3d` 一份到安全处，防止打包脚本误覆盖源 bundle——`build_packages.py` 是 `copy_fresh` 拷到 `build_tree`，不会改源文件，但自己写脚本时注意）。
3. 跑第 5 节静态校验（必过）+ 有环境就真装实测。
4. 算 SHA-256、传 GitHub Release / 更新下载页，把两个 APK 直链 + 校验信息发给用户。
5. 若重跑了 `patch_hq_rc2.py`（不推荐），必须跑 `python3 beauty/fix_soldier_hierarchy.py <输出bundle>` 再过一遍层级修复与断言（脚本自带压缩修复补丁，幂等可重复跑；注意它会先备份为 `.bak_before_hierfix` 再覆盖写回）。
