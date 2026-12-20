# 10 · Modpack（mod 包）详解

> 本篇只讲**能从安装包、热更目录和下载到的包里核对**的实现：文件格式、目录结构、状态文件、加载流程、公开 API 行为。
> 项目内部的发布命令、频道配置与私有工具不在本文范围；只需要知道概念，见 [06](06-发布机制简介.md)。
> 与地图包的对照见 [09 · Mappack 详解](09-Mappack详解.md)；怎么写 mod 代码见 [04](04-Mod开发契约.md)。

## 1. 概念定义

### 什么是 Modpack

**Modpack（mod 整合包）是一个 ZIP 归档**，扩展名 `.modpack`。它把一个或多个 mod DLL 和资源打包在一起：

```text
MyMods.modpack
├── manifest.json             包元信息
├── libs/
│   ├── TimerMod.dll
│   └── OtherMod.dll
└── assets/
    └── shortcuts/timer.png   图标等资源
```

- `manifest.json` 反序列化为 `ModpackConfig`，`name` 是包的身份（不是文件名）。
- `libs/*.dll` 由 `Assembly.Load(byte[])` 载入内存，反射寻找 `ModBase` 子类并注册为 mod。
- `assets/` 等非 DLL 文件写入缓存目录，供图标、贴图等运行时读取。
- 明文 ZIP 直接可用；也可以套一层 `MGCE` 加密信封（见 §2.4）；
- 可选在 `assets/Language/*.language` 放 mod 专属语言包（见 §8），官方整合包当前版本 `1.2.26` 即自带 520 条英文词条。

### 与 Mappack 的区别

| 维度 | Modpack | Mappack |
|---|---|---|
| 扩展名 | `.modpack` | `.mappack` / `.zip` |
| 内容 | `libs/*.dll` + `assets/` + `manifest.json` | `libs/*.dll` + `assets/<地图>/*.scene` + `manifest.json` |
| 注册类型 | `ModBase` 子类 | `MapBase` 子类（也会顺带注册 `ModBase`） |
| 状态 | `<ActiveRoot>/Mods/ModpackState/ModpackState.xml` | `<ActiveRoot>/Maps/MapPackState/MapPackState.xml` |
| 解压缓存 | `<ActiveRoot>/Mods/Cache/<包名>`，DLL 不落盘 | `<ActiveRoot>/Maps/Cache/<包名>`，全部资源落盘 |
| 入口 DLL | 运行时**遍历所有 `libs/*.dll`**，`entryDll` 不读取 | `entryDll` 优先，再退回 `dlls[]` / 全扫 |
| 加密 | 可选 `MGCE` 信封 | 不走 MGCE，直接 ZIP |
| 影响 | 功能、UI、快捷键、RKS 白名单 | 地图、场景、分段计时、相机 |

### 适用场景

- 分发一个整合包：把多个 mod DLL 和资源打进同一个 `.modpack`。
- 只做单个 mod：仍然可以打成一个 `.modpack`，这是游戏内安装和版本门禁的基本单位。
- 需要图标等包内资源：放进 `assets/`，代码里用相对路径 `assets/shortcuts/xxx.png` 引用。
- 需要加密分发：由项目维护者用私有工具生成 `MGCE` 信封，普通开发者不需要。

## 2. 目录与文件结构

### 2.1 ActiveRoot 与扫描根

`ActiveRoot` 是当前生效的数据根，由玩家在设置页选择：

- 公共模式：设备内部存储 `/MGCModpack`。
- 私有模式：应用私有目录 `files/MGCModpack`。

结构完全相同；下文统一写 `<ActiveRoot>/...`。

**当前代码事实（2026-12 核对）**：

- Mod 包的扫描、读取、启用与删除**只认 `<ActiveRoot>/Mods/`**，不再同时扫描私有根。
- 游戏内下载的临时落点是**私有根** `<私有根>/Mods/`（`MGCStorage.Root/Mods`）；下载完成并校验通过后 `ModpackDownloader.MoveToPublic()` 把成品移动到 `<ActiveRoot>/Mods/`（私有模式下两者相同），随后清理缓存并重扫。
- 手动安装公共版 modpack 直接放进 `<ActiveRoot>/Mods/` 即可；私有根 `Mods/` 是下载缓冲区，手工放在那里的包不会被扫描到。

| 用途 | 路径 |
|---|---|
| 已安装包（扫描/读取/删除） | `<ActiveRoot>/Mods/*.modpack` |
| 下载缓冲区 | `<私有根>/Mods/*.modpack`（下载成功后移入 ActiveRoot） |
| 包资源缓存 | `<ActiveRoot>/Mods/Cache/<包名>/`（含 `.stamp`） |
| 持久化解密缓存 | `<ActiveRoot>/Mods/DecryptedCache/<hash>.bin`、`ManifestIndex.enc` |
| 缓存加密密钥 | `<私有根>/Cache/ModsCacheKey.bin`（不随公共目录走） |
| 包启用状态 | `<ActiveRoot>/Mods/ModpackState/ModpackState.xml` |
| 加密密钥 | `<ActiveRoot>/Mods/keys/device_public.xml`、`device_private.dat` |
| 单 mod 配置 | `<ActiveRoot>/Mods/<mod 名>/<mod 名>.xml` |
| 快捷键布局 | `<私有根>/state/shortcuts_v1.json`（注意：不是 ActiveRoot） |

> 公共模式下读取只认 `/sdcard/MGCModpack/Mods/`，私有模式只认私有根；切换存储模式不会自动搬运已有包。

### 2.2 缓存目录

`ModpackManager.CacheDir = <ActiveRoot>/Mods/Cache`。

- 启动时 `PrepareCache()` **只确保目录存在并清空进程内缓存**，不再删除整个 `Cache/`；每个包按 stamp 单独判断是否复用已有资源。
- stamp = 源包的 `Length:LastWriteTimeUtc.Ticks`，记录在 `Cache/<清洗后的包名>/.stamp`；stamp 相同就跳过重写 `assets/`，不同才重建该包目录并更新 `.stamp`。
- 每个包解压到 `Cache/<清洗后的包名>/`；包名里的非法路径字符会被替换。
- **`libs/*.dll` 不落盘**，只留在内存字典 `_packCache`，供装配解析和反射加载。
- 非 DLL 条目（如 `assets/shortcuts/*.png`）写入缓存目录；`GetCachedAssetPath(packName, relativePath)` 从这里解析绝对路径。
- 写缓存有目录穿越校验：含 `..` 或逃出根目录的路径直接拒绝，返回 `null`。
- 下载/替换包后调用的 `InvalidateAllCaches()` 会清空内存缓存、删除 `DecryptedCache/*` 与 `Cache/*` 各包子目录（保留 `ModsCacheKey.bin` 与 `HotUpdate/`），下次扫描重建。

**跨启动加密缓存（v2）**：

- `DecryptedCacheDir = <ActiveRoot>/Mods/DecryptedCache`，缓存文件名为 `sha256(包绝对路径)` 前 32 位十六进制 + `.bin`。
- 内容为 `AES-256-CBC + HMAC-SHA256` 加密信封（magic `MGCC`），内部只保存压缩后的 ZIP（含 `PlayerDeviceId` / `AuthorMark`），解压仍在内存完成。
- 缓存内绑定源包 stamp 与 **7 天 TTL**；stamp 变化、过期、MAC/格式校验失败或版本不符都会按正常流程重建。
- 密钥为随机 32 字节，首次运行生成在 `<私有根>/Cache/ModsCacheKey.bin`；密钥丢失/长度异常会重新生成，旧缓存自然失效。
- `ManifestIndex.enc` 用同一机制缓存 manifest 解析结果。

### 2.3 manifest.json 字段与运行时读取情况

模型类 `ModpackConfig` 的字段如下。**“是否读取”一栏是当前运行时代码的真实情况**：

| 字段 | 示例 | 当前是否读取 | 实际作用 |
|---|---|---|---|
| `name` | `"我的第一个mod"` | 是 | 包身份；去重、缓存目录名、状态键都按它 |
| `version` | `"1.0.0"` | 是 | 与站点清单/频道 pin 比对，判定旧包拒绝加载 |
| `author` | `"你的昵称"` | 是 | 列表/详情展示 |
| `description` | `"点按钮打印日志"` | 是 | 列表/详情展示 |
| `encrypted` | `false` | **否** | 字段存在但运行时不读取；是否加密由文件头 `MGCE` 判定 |
| `entryDll` | `"MyFirstMod.dll"` | **否** | 字段存在但运行时不读取；实际遍历 `libs/*.dll` 全部加载 |
| `minModpackVersion` | `"1.28.0"` | **否** | 字段存在但运行时不读取；不要依赖它做兼容门禁 |

以下字段带 `[NonSerialized]`，只存在于运行时：

| 字段 | 来源 |
|---|---|
| `isEnabled` | `ModpackState.xml` |
| `installPath` | 扫描到的包路径 |
| `loadedModNames` | 本次加载成功的 mod 名列表 |
| `PlayerDeviceId` | 加密包公钥水印里的 `PlayerId:`；明文包为空 |
| `AuthorMark` | `MGCE` 信封里的作者标记；明文包为空 |

> 打包工具可能仍会写入 `entryDll` / `encrypted` / `minModpackVersion`。建议保留字段以兼容工具链和旧包，但不要以为改它们就能影响当前运行时行为。

### 2.4 MGCE 加密信封（可选）

非加密包前 4 字节不是 `MGCE`，`DecryptModpack()` 原样返回。加密包结构：

```text
"MGCE"
int32 作者标记长度 + UTF-8 作者标记
int32 密钥块长度 + RSA(AES key)
16 字节 IV
AES-256-CBC 密文（即原始 ZIP 字节）
```

- 私钥存在 `Mods/keys/device_private.dat`，用设备指纹派生的 AES 密钥加密；公钥在 `device_public.xml`，带 `PlayerId:` / `DeviceFingerprint:` / `Generated:` 水印。
- 解密时**不校验玩家身份**，只提取 `PlayerId:` 回传给 mod 的 `PlayerDeviceId`；`AuthorMark` 来自信封。
- 只有公钥或只有私钥、或私钥解不开时：代码会丢弃旧密钥并重新生成，打警告但不中断初始化；旧加密包需要重新加密。
- 想清空密钥：删掉整个 `Mods/keys/` 后重启，框架会重新生成。

## 3. 配置与状态

| 状态 | 存储位置 | 键 / 值 |
|---|---|---|
| 包启用/停用 | `<ActiveRoot>/Mods/ModpackState/ModpackState.xml` | `<Entry Key="<包名>" Value="1"/"0">` |
| 单 mod 开关 | `<ActiveRoot>/Mods/<mod 名>/<mod 名>.xml` | `WillBeEnabled`；`Enabled` 只在内存 |
| mod 自有配置 | 同上 mod 配置 XML | 通过 `SetConfig()` / `CollectConfig()` 写入 |
| 快捷键 | `<私有根>/state/shortcuts_v1.json` | `OwnerMod` + `OwnerKey` 稳定身份 |
| 框架版本 | `<私有根>/HotUpdate/dll/version.txt` | mod 兼容门禁读它，只取主版本第一段 |
| 密钥 | `<ActiveRoot>/Mods/keys/` | `device_public.xml` / `device_private.dat` |

包被移除后，残留的 `ModpackState` 键会被 `PruneMissingModpackState()` 清理。

## 4. 加载与触发流程

### 4.1 启动扫描 → 解压 → 注册

1. 框架初始化：`MGCStorage.EnsureDirs()` → `AutoUpdateManager.Boot()` → UI 初始化 → `ModManager.Initialize()`。
2. `ModManager.Initialize()` 先处理内置 `ModBase` 类型，再调 `ModpackManager.Initialize(this, loadEnabled:false)`，并注册 `AutoUpdateManager.WhenReady` 回调。
3. `ModpackManager.Initialize()`：
   - 确保密钥对；
   - `PrepareCache()` 确保 `Mods/Cache` 存在并清内存缓存（不删盘上各包缓存）；
   - `ScanInstalledModpacks()` 只扫 `<ActiveRoot>/Mods/*.modpack`，读 manifest（优先命中 `ManifestIndex.enc`），按 `name` 去重，读启用状态；
   - `PruneMissingModpackState()` 清失效状态；
   - `ExtractAllToMemory()`：优先命中 `DecryptedCache`；未命中则解密 → `ZipHelper.ExtractToMemory` → 写加密缓存；非 DLL 资源按 `.stamp` 写入 `Cache/<包名>/`；
   - 可选 `LoadEnabledModpacks()`。
4. 自动更新就绪后 `RefreshScan()`：重扫 + 清状态 + 重解压（命中缓存）+ 加载启用包；不触发 `modpacks.changed`。
5. `LoadDllAndRegisterMods()`：`Assembly.Load(byte[])` → `GetTypes()`（容忍 `ReflectionTypeLoadException`）→ 反射找 `ModBase` 子类 → 注入 `PlayerDeviceId` / `AuthorMark` / `SourcePackName` → `RegisterMod()`。
6. `RegisterMod()` 按 `mod.Name` 去重：读配置、建设置 UI；若 `WillBeEnabled` 则 `Load()` 并创建 mod UI。

### 4.2 版本门禁（两层）

| 层级 | 判定 | 触发 |
|---|---|---|
| mod 级 | `SupportedModpackVersion` 与 `MGCConfig.Version` **只比第一段**；空字符串不兼容 | 内置 `ModBase` 类型注册时（`LoadMods()`） |
| 包级 | `AutoUpdateManager.IsOutdated("mod", packName, manifest.version)` | `LoadEnabledModpacks()` 跳过旧包 |

坑：

- 包内 DLL 注册的 mod 走 `ModpackManager.LoadDllAndRegisterMods()`，**不经过 mod 级 `IsCompatible()`**；包级门禁才是它的版本保护。
- `EnableModpack()` 直接加载 DLL，**不经过包级 `IsOutdated()`**；只有启动/刷新的 `LoadEnabledModpacks()` 检查。
- 关闭自动更新会让 `IsOutdated()` 恒为 false，旧包门禁失效。

### 4.3 下载、更新、删除

- 索引来自加载器落盘的 `<私有根>/HotUpdate/index.json`，按频道 pin 选版本；社区包另来自 `community/index.json`。
- 解密/解压缓存失效或手动调用 `InvalidateAllCaches()` 时，清的是 `DecryptedCache/` 与 `Cache/*/`，不会删 `Mods/*.modpack` 本体。
- `GetIndex(type)` 只读内存/本地缓存；首启没有索引时会异步请求并返回 `null`，要用 `Kick(done)` 等回调。
- `Download()` 先下到私有根 `Mods/` 缓冲区，用 2MB 分块 + Range 续传，失败保留 `.part`；SHA-256 校验；同一 `type/LocalName` 不并发。
- 下载成功后 `MoveToPublic()` 把成品移到 `<ActiveRoot>/Mods/`，`InvalidateAllCaches()` 清缓存，UI 调 `RefreshScan()` 重新扫描并加载。
- 自动更新只更新“已安装且哈希不一致”的包（不自动下载从未安装的包）；来源包括官方索引与 `community/index.json` 社区清单。启动时先等社区列表就绪（最多 12 秒）再检查，所有下载落盘（最多等 120 秒）后才放行 `WhenReady` 回调；晚到落盘的社区包会补一次 `RefreshScan()`。
- `MoveToPublic` / 删除都作用于 `<ActiveRoot>/Mods/`；私有根缓冲区的残留文件不影响扫描。

### 4.4 启用 / 禁用 / 热重载

- `EnableModpack(info)`：加载 DLL → 写启用状态 → 触发 `HookSites.ModpacksChanged`；异常只记日志并返回 false。
- `DisableModpack(info)`：逐个 `DisableMod` + `UnregisterMod` → 清 `loadedModNames` → 关状态 → 触发同一个 hook。
- `modpacks.changed` 的订阅方：`ModUIManager`（刷新模组列表）、`RKSWhitelistManager`（重算成绩白名单）、诊断组件。
- `RefreshScan()` **不触发** `modpacks.changed`。
- `HotReload=true` 的 mod 可以 `Unload()` 后重新加载；`HotReload=false` 时 `EnableMod/DisableMod` 只写 `WillBeEnabled` 并返回 false，不做 Unload/场景重载，通常需要重启生效。
- `ModBase.Unload()` 顺序：`UnregisterEvents()` → `OnUnload()` → `ModActionRegistry.UnregisterAllOf(Name)` → `ShortcutManager.UnregisterModShortcuts(this)` → `SaveConfig()`；每步 try/catch。

## 5. 功能逐项说明

### ModpackManager

| 方法 | 做什么 | 触发条件 / 参数 | 依赖 | 影响范围与坑 |
|---|---|---|---|---|
| `Instance` / `Modpacks` / `CacheDir` | 单例、包列表、缓存目录 | 只读访问 | — | `Modpacks` 返回内部列表引用，别改 |
| `Initialize(modManager[, loadEnabled])` | 密钥 → 清缓存 → 扫描 → 清状态 → 解压 → 可选加载 | 框架启动 | `ModpackEncryption`、`ConfigService` | `loadEnabled:false` 专供自动更新等待场景 |
| `RefreshScan()` | 重扫 + 清状态 + 重解压 + 加载启用包 | 下载成功、列表刷新按钮 | 同上 | 不调用 `PrepareCache()`，不触发 `modpacks.changed` |
| `EnableModpack(info)` / `DisableModpack(info)` | 启停整包 | 玩家点开关 | `ModManager`、`ConfigService` | 失败只返回 false，不抛；会触发 `modpacks.changed` |
| `LoadEnabledModpacks()` | 加载所有启用且不过期的包 | 启动/刷新 | `AutoUpdateManager` | public 且无重入保护；重复调用会重复 `Assembly.Load` |
| `GetCachedAssetPath(packName, rel)` | 把包内相对路径解析成缓存绝对路径 | 图标等资源加载 | 缓存目录 | 含 `..` 或逃逸返回 null；旧包无 `SourcePackName` 会落空 |
| `ReadManifestFromModpack(path)` | 解密 + 解 ZIP + 读 `manifest.json` | 扫描 | `MGCE`、`ZipHelper` | 严格匹配 key `manifest.json`，区分大小写 |
| `PrepareCache()` | 确保 `Mods/Cache` 存在并清内存缓存 | 仅 `Initialize()` | 文件系统 | 不删各包盘上缓存，由 `.stamp` 判断复用/重建 |
| `InvalidateAllCaches()` | 清内存缓存 + `DecryptedCache/*` + `Cache/*` 各包子目录 | 下载落盘后 / 手动刷新 | 文件系统 | 保留 `ModsCacheKey.bin` 与 `HotUpdate/` |

### ModManager / ModBase / ModpackDownloader

| 方法 | 做什么 | 触发条件 / 参数 | 影响范围 |
|---|---|---|---|
| `RegisterMod(mod)` | 按 `mod.Name` 注册，读配置、建设置 UI、按需 `Load()` | 包加载时 | 重复名字直接忽略；`ModUIRoot` 为空则不建 UI |
| `IsCompatible(mod)` | 只比主版本第一段 | 内置 mod 注册 | 包内 mod 不走这条 |
| `EnableMod(name)` / `DisableMod(name)` | 改开关，按 `HotReload` 决定是否立即卸载 | 玩家开关 mod | 返回 false 也可能是“已记下，等重启” |
| `UnregisterMod(mod)` | 从字典移除并标脏 | 禁用包时 | 不调用 `Unload()`，顺序不能和 `DisableMod` 反 |
| `Load()` / `Unload()` | 生命周期：`WillBeEnabled` 才 Load；Unload 对称清理 | 启停/热重载 | `Unload` 每步 try/catch，尽量清干净 |
| `RegisterAction` / `RegisterShortcut` | 注册动作与快捷键 | `OnLoad()` | id 用 `命名空间.动作`；图标传包内相对路径 |
| `SaveConfig()` / `CollectConfig()` | 配置落盘 | `Unload` 自动调 | **不要 override `SaveConfig`**，用 `CollectConfig` |
| `ModpackDownloader.GetIndex/type` | 取缓存索引 | 只读 | 首启可能返回 null |
| `ModpackDownloader.Kick(done)` | 后台读索引并回调 | 页面需要云端列表 | 用回调，别假设索引已就绪 |
| `ModpackDownloader.Download(e, done)` | 断点续传 + SHA-256 校验 | 玩家点下载 | 2MB 分块，失败留 `.part` |
| `ModpackDownloader.Delete(e)` | 删 `<ActiveRoot>/Mods/` 里的包文件 | 玩家点删除 | 下载缓冲区在私有根，成功后才会移入 ActiveRoot |
| `ModpackDownloader.MoveToPublic` / `HasLocalFile` / `IsUpdateAvailable` | 移入活动根 / 判断本地存在与更新 | 下载完成 / 自动更新 | 读取只认 ActiveRoot |

### 来源与事件

| 对象 | 做什么 | 影响 |
|---|---|---|
| `PackSource.Candidates(file, fallbackUrl)` | 生成下载地址候选 | 站点根 → Pages → 兜底 URL → 新结构路径 |
| `CommunitySource.Merged()` | 官方在前、同名社区条目丢弃 | key = `kind + ":" + name` |
| `NetdiskSource` | 从 `netdisk.json` 取备用链接 | 服务器不可用时展示 |
| `HookSites.ModpacksChanged` | `"modpacks.changed"` | 只有 `EnableModpack`/`DisableModpack` 会触发 |

## 6. 常见操作

| 操作 | 做法 |
|---|---|
| 手工安装 | 把 `.modpack` 放进 `<ActiveRoot>/Mods/`，重启游戏或在 Mod 管理页刷新 |
| 启用/禁用整包 | Mod 管理 → Modpack 列表开关；会触发 `modpacks.changed` 与白名单重算 |
| 启用/禁用单个 mod | 在 mod 列表里开关；`HotReload=false` 的通常要重启 |
| 下载/更新/删除 | 社区/资源页的按钮；下载有 SHA-256 校验与 `.part` 续传 |
| 刷新列表 | Mod 管理页“刷新 Modpack 列表”按钮 → `RefreshScan()` |
| 更换加密密钥 | Mod 管理页可导出公钥/重新生成；或删 `Mods/keys/` 后重启，旧加密包需重新加密 |

## 7. 注意事项

1. **包身份是 `manifest.name`，不是文件名**。改名等于新包，旧状态不会迁移。
2. 当前运行时不读 `entryDll`：`libs/*.dll` 全部会被加载。若包里有不想注册的 DLL，不要放进去。
3. 当前运行时不读 `encrypted` / `minModpackVersion`；加密只看 `MGCE` 文件头。
4. `libs/*.dll` 不落盘，只进内存；非 DLL 资源按 `.stamp` 写到 `Mods/Cache/<包名>/`；解密结果另存 `Mods/DecryptedCache/` 的加密缓存（v2，7 天 TTL，缺失/过期自动重建）。
5. 不要把 `MGCModpack.dll` / `Assembly-CSharp.dll` / `UnityEngine*.dll` 打进自己的包，也不要随 mod 复制这些引用。
6. 图标路径用包内相对路径 `assets/shortcuts/xxx.png`；含 `..` 会被安全校验拒绝。
7. `Name` 是 mod 身份：白名单、配置目录、mod 间查找都按它；改名等于新 mod。
8. `SupportedModpackVersion` 只比第一段；包级门禁还看 `manifest.version` 与站点 pin。
9. 不通过白名单的 mod 会否决 `BestTime` 写入；`modpacks.changed` 会重算白名单。
10. `ModpackUIManager` 的键列表行数不要拿 `childCount` 判空（模板恒占 3 个）；框架内部有专门刷新入口。
11. 外部可核对：反编译 `MGCModpack.dll` 的 `MGC.ModSystem.ModpackManager` / `ModpackEncryption`；用 ZIP 工具直接打开 `.modpack` 看 `manifest.json` 与 `libs/`、`assets/`。

## 8. 在 Modpack 里带语言包

`.modpack` 可以把自身 UI 的翻译放进 `assets/Language/*.language`（ZIP 根目录含 `manifest.json` + `strings.json`/`strings.txt`，格式见 [12 · 语言包](12-语言包.md)）：

```text
MyMod.modpack
├── manifest.json
├── libs/MyMod.dll
└── assets/Language/
    └── en-US.language      # 原生中文 mod 的英文翻译；原生英文 mod 可放 zh-CN.language
```

- mod 在 `ModBase` 里 override `NativeLanguage`（默认 `"zh-CN"`，原生英文 mod 写 `"en-US"`）；当前语言 == 原生语言时框架不替换 mod 文字。MGCModpack 自身原生语言同样是中文（`zh-CN`），没有内置中文语言包。
- **.modpack 激活时**（`ModManager.RegisterMod` → `ModBase.EnsureLanguageRegistered`）自动扫描并注册包内 `assets/Language/`、`assets/language/`、`Language/` 下的 `*.language`，即使 mod 当前未开启也生效；包停用/移除时注销。
- MGC 设置页里该 mod 的设置区会自动带 `ModTextScope`，`UIControls` 创建的文字按该 mod 自己的语言层翻译（代码层，无运行时扫描）；自建 UGUI 用 `AttachLanguageScope(root)` + `UIControls`，IMGUI/直接写 Text 由 mod 作者调用 `Translate/TranslateFormat/TranslateDynamic`。
- 当前语言与原生语言不同且 mod 没有对应语言层时，保留 mod 原生文字，不会套用 MGCModpack 自己的词条。
- 完整说明、示例与排查见 [12 · 语言包 §6](12-语言包.md#6-外部-mod--modpack-如何带自己的专属语言包原生语言机制)。

---

## 9. 制作与打包 `.modpack`：完整步骤与自检清单

### 9.1 目录准备

从你编译好的 mod DLL 开始，建立如下临时打包目录（示例名 `package/`）：

```text
package/
├── manifest.json
├── libs/
│   ├── MyMod.dll
│   └── （可选的运行时依赖 DLL，不要放框架/Unity 程序集）
└── assets/
    ├── shortcuts/（可选：快捷键图标，使用包内相对路径引用）
    └── Language/
        └── en-US.language（可选：mod 自带语言包）
```

`manifest.json` 建议包含：

```json
{
  "name": "MyMod",
  "version": "1.0.0",
  "author": "YourName",
  "description": "示例 mod",
  "entryDll": "MyMod.dll",
  "encrypted": false,
  "minModpackVersion": "1.28.0"
}
```

- `name` 是包身份（去重、状态键、缓存目录名都按它），不要随语言切换改 `name`；
- `version` 是版本门禁/自动更新判断依据，每次改动必须递增；
- 当前运行时实际**不读取** `entryDll` / `encrypted` / `minModpackVersion`，但建议保留以兼容旧包和工具链。

### 9.2 打包命令

PowerShell（注意 `package\*` 保证 manifest 在 zip 根目录，不额外套一层目录）：

```powershell
$ver = "1.0.0"
$out = "MyMod-$ver.modpack"
if (Test-Path $out) { Remove-Item $out }
Compress-Archive -Path "package\*" -DestinationPath "MyMod.zip" -Force
Move-Item "MyMod.zip" $out -Force
```

Python：

```python
import os, zipfile

with zipfile.ZipFile("MyMod-1.0.0.modpack", "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk("package"):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, "package").replace("\\", "/")
            z.write(full, arc)
```

### 9.3 打包前自检（逐条）

- [ ] ZIP 根目录有 `manifest.json`，JSON 合法（UTF-8），`name` / `version` 非空；
- [ ] `libs/` 里只有自己的 DLL 与运行时依赖，没有 `MGCModpack.dll` / `Assembly-CSharp.dll` / `UnityEngine*.dll`；
- [ ] 所有 `assets/` 路径不含 `..`（会被安全校验拒绝）；图标/语言包用包内相对路径 `assets/...` 引用；
- [ ] 若带语言包：`assets/Language/en-US.language` 是合法 zip，根目录有 `manifest.json` + `strings.json`，`manifest.id` 与文件名一致；
- [ ] 修改了语言包/DLL 后版本号已 bump（同版本不会触发自动更新，站点门禁也会拦住旧版本）；
- [ ] 测试机安装/刷新后，日志确认包被扫描、DLL 加载、`[Language] mod「...」自动注册 ...`；
- [ ] 在设置 →「语言」切 English / 中文（原文）验证 mod 名称、简介、设置项、HUD/IMGUI；
- [ ] 若 mod 不支持热重载，修改后重启游戏验证生效。

### 9.4 常见打包错误

| 现象 | 原因 |
|---|---|
| 扫描不到包 / `manifest.json` 读取失败 | zip 内多套了一层文件夹，或 manifest 非 UTF-8/JSON 语法错误 |
| 加载时 `TypeLoadException` / 崩溃 | 打进了框架/Unity DLL，或使用了 C# 8+/.NET 4.x API |
| Mod 列表出现但设置页空白 | `OnCreateModSettingUI` 抛异常（看日志）或 UI prefab/依赖缺失 |
| 改完包不生效 | `manifest.version` 未递增被版本门禁拒绝；或自动更新/站点旧包覆盖；缓存未刷新 |
| 图标 404/不显示 | 图标没打进 `assets/`；路径写成绝对路径或包含 `..`；使用了框架冻结层 `Icons/` |
| 语言包不生效 | 当前语言等于原生语言；路径不在 `assets/Language/`；zip 根目录缺 manifest；key 与界面原文不一致 |

