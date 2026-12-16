# 09 · Mappack（地图包）详解

> 本篇只讲**能从安装包、热更目录和下载到的包里核对**的实现：文件格式、目录结构、状态文件、加载流程、公开 API 行为。
> 项目内部的发布命令、频道配置与私有工具不在本文范围；只需要知道概念，见 [06](06-发布机制简介.md)。
> 与 mod 包的对照见 [10 · Modpack 详解](10-Modpack详解.md)。

## 1. 概念定义

### 什么是 Mappack

**Mappack（地图包）本质是一个 ZIP 归档**（`.mappack` 或 `.zip`），里面装着：

- `manifest.json`：包级元信息与 DLL 选择信息。
- `libs/*.dll`：地图逻辑代码，运行时反射寻找 `MapBase` 子类注册为地图。
- `assets/<地图名>/*.scene` 及其 `.assets` / `.txt` / `.mdata` / 缩略图：关卡资源。
- `thumbnail.png`（可选）：包级缩略图。

框架只把它当**地图与资源的分发容器**；它不负责改游戏本体 `Assembly-CSharp.dll`，也不写 APK。包里的 `.scene` 是 Unity AssetBundle，不是普通场景文件。

### 三种地图来源

| 来源 | 外部形态 | 注册方式 | 适用场景 |
|---|---|---|---|
| 内置地图 | `DefaultMap`（框架内建） | 编译进 `MGCModpack.dll` | 原版地图兜底，随框架热更 |
| 文件夹地图 | `<ActiveRoot>/Maps/<名字>/` 下的 `.scene` | `FolderMapProvider` 扫描一级子目录 | 开发者调试、手工放场景、不需要打包 |
| 地图包 | `Maps/*.mappack` / `Maps/*.zip` | `MapPackManager` 扫描 ZIP，从 DLL 反射注册 | 正式分发、多地图打包、可版本门禁 |

### 适用场景

- 要把自制关卡交给别人：打成 `.mappack`，玩家放进 `Maps/` 并在地图页启用。
- 要同时分发多个地图和一份缩略图/描述：用地图包。
- 只是本地试一个 `.scene`：文件夹地图更快，不需要打包。

## 2. 目录与文件结构

### 2.1 ActiveRoot：公共与私有根同构

`ActiveRoot` 是当前生效的数据根，由玩家在设置页选择：

- 公共模式：设备内部存储 `/MGCModpack`（运行时从 `persistentDataPath` 推导，不依赖直接申请存储权限）。
- 私有模式：应用私有目录 `files/MGCModpack`。

公共和私有的**目录结构完全一样**；下文统一写成 `<ActiveRoot>/...`。存储模式记录在 `PlayerPrefs["MGC_StorageMode"]`，默认公共。公共目录建目录失败时会回退私有。

> 地图包与文件夹地图扫描时会同时看公共根和私有根（公共优先），所以老包不会因为切换存储模式立刻消失（Mod 包不同：只读取 `ActiveRoot/Mods`）。

### 2.2 原始包放哪

| 用途 | 路径 |
|---|---|
| 地图包原件 | `<ActiveRoot>/Maps/*.mappack`、`<ActiveRoot>/Maps/*.zip` |
| 文件夹地图 | `<ActiveRoot>/Maps/<地图名>/*.scene`（必须放在子目录，直接放 `Maps/` 根下扫描不到） |
| 包启用状态 | `<ActiveRoot>/Maps/MapPackState/MapPackState.xml` |
| 单张地图的“下次启用” | `<ActiveRoot>/Maps/<地图名>/<地图名>.xml`，键 `WillBeEnabled` |

同名包按 `manifest.name` 去重（大小写不敏感），公共根先扫到就保留公共那份；另一份会被忽略并记录日志。

### 2.3 ZIP 内部结构

扫描时框架只读 ZIP 根目录的 `manifest.json`；找不到会记录条目列表帮助排查，然后跳过该包。

典型结构：

```text
MyMaps.mappack
├── manifest.json
├── thumbnail.png                 包级缩略图（可选）
├── libs/
│   └── MyMaps.dll                地图逻辑，可多个
└── assets/
    └── MyLevel/
        ├── MyLevel.scene         关卡 AssetBundle
        ├── MyLevel.assets        同基名伴生资源包（可选）
        ├── MyLevel.txt           元数据（可选，也可用 .mdata）
        └── thumbnail.png         地图级缩略图（可选）
```

- `.scene`：必有的关卡 AB。包内取 `assets/<地图名>` 下第一个按序数排序的 `.scene`。
- `.assets`：存在才加载，与 `.scene` 同基名；不是必需。
- `.txt` / `.mdata`：与 `.scene` 同基名的 `key=value` 元数据，键大小写不敏感。
- 缩略图：地图级优先 `<scene 基名>.png` → `.jpg` → `.thumb` → 目录内 `thumbnail.png`；包级读 ZIP 根目录 `thumbnail.png`。

### 2.4 解压缓存目录

首次真正解压后的文件落在：

```text
<ActiveRoot>/Maps/Cache/<包名>/
├── .extracted                    内容指纹标记
├── thumbnail.png                 包级缩略图缓存
└── assets/<地图名>/...           从 ZIP 解出的资源
```

- 老版本路径 `<ActiveRoot>/Cache/Maps/<包名>` 的有效缓存会自动迁移到新路径，避免升级后重解一次。
- 资源目录查找顺序：`Cache/<包名>/assets/<地图名>` → `Cache/<包名>/assets` → `Cache/<包名>`。
- `.extracted` 内容是明文指纹字符串，不是密码学哈希；格式由 ZIP 中央目录逐条拼出：`条目名|size|压缩size|CRC;`，末尾追加 `#count=<条目数>#bytes=<zip 字节数>`。
- **绝不能用文件 mtime 当指纹**：公共目录 FUSE 回读不稳定，实测会误判变化导致每次重解 38MB。

### 2.5 manifest.json 字段

地图包模型是 `MapPackConfig`，字段如下：

| 字段 | 当前是否读取 | 用途 |
|---|---|---|
| `name` | 是 | 包身份，决定去重、缓存目录名、状态键；为空时回退文件名 |
| `version` | 是 | 与站点清单/频道 pin 比对，过期包拒绝加载 |
| `author` / `description` | 是 | 列表与详情显示；详情优先直接读 ZIP 里的 `description` |
| `dlls` | 是 | 候选 DLL 列表 |
| `entryDll` | 是 | 优先加载的入口 DLL；未命中时退回 `dlls[]`，再退回 `libs/*.dll` 全扫 |
| `minModpackVersion` | 否 | 字段存在，但当前运行时代码未读取，不要依赖它做兼容门禁 |

地图包**不走** mod 包的 `MGCE` 加密信封；扫描和解缩略图都是直接按 ZIP 读。

## 3. 配置与状态

| 状态 | 存储位置 | 键 / 值 |
|---|---|---|
| 包启用/停用 | `<ActiveRoot>/Maps/MapPackState/MapPackState.xml` | `<Entry Key="<包名>" Value="1"/"0">` |
| 当前选中地图 | `<ActiveRoot>/Maps/<地图名>/<地图名>.xml` | `WillBeEnabled`；切换只写这里，**下次启动生效** |
| 解压有效性 | `<ActiveRoot>/Maps/Cache/<包名>/.extracted` | 内容指纹字符串 |
| 下载更新判定 | 加载器落盘的 `index.json` | `sha256` + 本地文件大小/时间缓存；下载中转用 `.part` |

`MarkExternalMapsDirty()` 会把“包变化”广播给地图页：**只有下载成功、启用、停用、删除**才会打脏；进地图页时只有脏了才重扫，避免每次翻页都扫一遍。

## 4. 加载与触发流程

### 4.1 启动扫描

1. 框架初始化：`AutoUpdateManager.Boot()` 必须先跑完，等版本清单落盘。
2. `MapManager.Initialize()`：加载内置 `DefaultMap`，扫描文件夹地图。
3. 自动更新就绪后：`ScanAllMapPacks()` 读取所有 `.mappack` / `.zip` 的 `manifest.json` → `LoadEnabledMapPacks()` 对启用包做版本门禁。
4. 从包内 DLL 反射实例化 `MapBase` 子类并注册为外部地图，同时注册包里的 `ModBase` 子类。
5. 等主菜单出现 + 30 帧后，再重新应用用户选中的地图。

> 启动早期禁止同步 `LoadMap()`：在自动更新回调里直接加载包内图曾触发 native SIGSEGV，所以改成协程延迟。

### 4.2 首次进地图页解压

- `MapUIManager.Update()` 每帧驱动 `MapPackManager.TickPendingExtractions()`。
- 地图页从隐藏变可见时，调用 `EnsureEnabledPacksExtractedOnMapPage()`，**每个进程只做一次**。
- 对每个已启用且已加载的包：
  - `.extracted` 指纹一致 → 直接标记已解压，秒过。
  - 指纹无效 → 排进后台线程池队列，**不阻塞进页面**。
- 后台线程只做纯文件 IO（删目录 + 解 ZIP），不碰 Unity API、不打日志。
- 主线程每帧收完成项：写 `.extracted`、标记 `Extracted`、清缩略图缓存、页面可见则重画。

### 4.3 选图与场景加载

- 玩家在地图页点卡片 → 只写 `WillBeEnabled` 并落盘，提示“下次启动生效”。
- 下次启动 `LoadEnabledMap()` 或包注册完成后的重应用流程，才真正 `LoadMap(name)`。
- `LoadMap()` 顺序：卸载旧图 → `EnsurePackExtracted()` → `Map.Load()` → 应用相机策略 → 写内存当前地图 → 重刷框选 → 若实现 `ISegmentProvider` 则初始化分段计时。
- `MapSceneLoader.Load()`：`Time.timeScale=0`、暂停 2D 物理 → 加载 `.scene`（和可选 `.assets`）→ Additive 加载场景 → 挂 `PlayerStart` → 等 `Props`/`Player` 最多 10 秒 → 回调 `onDone` → 恢复物理。
- 外部地图会在回调里清掉原版场景；相机策略：内置图不动相机，`Pogostuck` 不开树视角，其余外部图打开 TreeCam。

### 4.4 下载与更新

- `MappackDownloader` 从加载器落盘的 `index.json` 按频道 pin 过滤 `kind == "map"` 条目；`GetIndex()` 只读缓存，不主动加载。
- `Kick(done)` 后台读索引并回调；`Download()` 2MB 分块 + Range 续传，失败保留 `.part`。
- 校验 SHA-256；成功后打脏 `ExternalMapsDirty()`，地图页下次进入重扫。
- 官方地图包已从站点下架，改由 QQ 群分发；下载器代码仍支持索引里出现 `kind=map` 的条目。详见 [05 §4](05-AB资源包.md#4-与-mappack-的区别)。

### 4.5 缩略图

- 启动后逐帧预热：`WarmThumbnailCacheRoutine()` 一帧读一张，最多等 12 秒；**不在进地图页那一帧同步读全部**（实测卡 4.6 秒）。
- 包级缩略图优先读缓存 `Cache/<包名>/thumbnail.png`，缺失才回退 ZIP。
- 地图级缩略图走 `GetMapAssetDirectory(name, ensureExtracted:false)`，绝不触发解压。
- 后台解压期间禁止读缓存缩略图文件：`IsExtractionPendingForMap/ForPack` 守卫，否则真机出现过 `Sharing violation` 闪退。解压完成会清缓存再补图。

## 5. 功能逐项说明

### MapPackManager

| 方法 | 做什么 | 触发条件 / 参数 | 依赖 | 影响范围与坑 |
|---|---|---|---|---|
| `ScanMapPacks(dir[, clear])` | 扫 `.zip` + `.mappack`，读根 `manifest.json`，建包列表 | 启动就绪、重扫；`clear:false` 用于多根累加 | `ConfigService`、`ZipHelper` | 同名先到先得；缺 manifest 跳过 |
| `LoadEnabledMapPacks()` | 版本门禁后从 ZIP 加载 DLL 并注册地图 | 启动就绪 | `AutoUpdateManager`、`MapManager` | 异常只记日志；过期包跳过 |
| `EnsureEnabledPacksExtractedOnMapPage()` | 首次进地图页校验所有启用包缓存 | 地图页可见；每进程一次 | 后台解压队列 | 指纹有效秒过；无效才排队 |
| `TickPendingExtractions()` | 主线程收后台解压结果、写标记、刷 UI | `MapUIManager.Update()` 每帧 | 文件系统、缩略图缓存 | 漏调则地图一直不标记已解压 |
| `ResetMapPageExtractionFlag()` | 重置“本次进程已检查”标志 | 包下载/启用/停用/删除 | — | 非地图页改包状态必须调，否则不走解压 |
| `EnsurePackExtracted(mapName)` | 按地图名同步解压到缓存 | `LoadMap()` 前 | `ExtractPackIfNeeded()` | 后台正在解压时跳过，避免双写 |
| `EnsurePackExtractedByPackName(packName)` | 按包名同步解压 | 要求包已启用 | 同上 | 禁用包不会解压 |
| `GetMapAssetDirectory(name[, ensureExtracted])` | 返回该地图的资源目录 | 缩略图必须传 `false` | `ExtractedDir` | 默认重载会触发解压，画缩略图别用默认值 |
| `GetMapPackThumbnail(packName)` | 包级缩略图：内存缓存 → 缓存文件 → ZIP | 列表渲染 | `thumbnail.png` | 解压中跳过缓存目录读 |
| `ReadDescriptionFromZip(zipPath)` | 直接按 ZIP 读 `manifest.description` | 社区详情 | `manifest.json` | 不用内存里的 `Description`，避免索引名与包名不一致 |
| `EnableMapPack(pack)` / `DisableMapPack(pack)` | 写启用状态、重置解压标记、打脏 | 玩家点启停 | `ConfigService`、`MapManager` | 真正注册/撤销地图要等下次进地图页重扫；停用不删缓存 |
| `IsExtractionPendingForMap/ForPack` | 查询后台解压队列 | UI 读缓存文件前 | — | 不查就会踩 `Sharing violation` |

### MapManager / MappackDownloader / 场景加载

| 方法 | 做什么 | 触发条件 / 参数 | 影响范围 |
|---|---|---|---|
| `MapManager.LoadMap(name)` | 激活地图、应用相机、初始化分段 | 启动、重应用 | 切换写的是下启动生效；启动早期禁止同步调用 |
| `MapManager.RescanExternalMaps()` | 重扫文件夹地图 + 包内地图 | 打脏后进地图页 | 整体 try/catch，失败只记日志 |
| `MappackDownloader.GetIndex()` | 取缓存索引（无参） | 只读；不启动加载 | 首启本地无索引时可能返回 null |
| `MappackDownloader.Kick(done)` | 后台读索引并回调 | 页面需要云端列表 | 用回调，不要假设索引已就绪 |
| `MappackDownloader.Download(e, done)` | 断点续传下载 + SHA-256 校验 | 玩家点下载/更新 | 2MB 分块，失败留 `.part`；同一 key 不并发 |
| `MapBundleLoader.LoadFromPath/UnloadPath` | 按路径加载/卸载关卡 AB | `MapSceneLoader` 调用 | 按路径大小写不敏感缓存 |
| `MapSceneLoader.Load/Unload` | Additive 加载场景、挂 `PlayerStart`、恢复物理 | `Map.Load()` | 重入时回调 `(null, default(Scene))` |
| `MapApplyOptions.ApplyFromScene` | 读 `.txt/.mdata` 应用相机/雾/阴影/分段 | 场景加载时 | 键大小写不敏感，缺文件不报错 |

## 6. 常见操作

| 操作 | 做法 |
|---|---|
| 安装地图包 | 把 `.mappack` / `.zip` 放进 `<ActiveRoot>/Maps/`，进地图页，启用包 |
| 本地调试单个场景 | 放到 `<ActiveRoot>/Maps/<地图名>/xxx.scene`，不要直接放 `Maps/` 根 |
| 切换地图 | 地图页点卡片；**下次启动生效** |
| 停用/启用包 | 地图包页开关；包内地图下次进地图页才重扫注册 |
| 下载/更新 | 社区/资源页的地图条目按钮；下载校验 SHA-256 |
| 缓存不生效 | 检查 `.extracted` 指纹；换机/改包内容会重解，正常 |

## 7. 注意事项

1. `.mappack` 和 `.zip` 都扫；源码里没有 `.mapack`（少一个 p）这种格式。[05](05-AB资源包.md) 中旧写法已更正。
2. 地图包是 ZIP，但**不走 mod 包的 MGCE 加密**；直接按 ZIP 读。
3. `entryDll` 在地图包里有效（优先于 `dlls[]` 和 `libs/*.dll` 全扫）；这与 mod 包不同。
4. `minModpackVersion` 字段存在但运行时未读取，不要依赖它。
5. 缓存路径是 `<ActiveRoot>/Maps/Cache/<包名>`；旧文档/cache 目录里的 `Cache/Maps` 是历史路径，会自动迁移。
6. 页面切换动画保持原样；框架没有为了“看起来像加载”取消地图页动画。
7. 启动早期不要同步 `LoadMap()`；包内图要等 MainMenu + 30 帧。
8. 缩略图预热是逐帧的；强行同步预热会卡住主线程。
9. 包内 DLL 也会注册 `ModBase` 子类，所以地图包可以夹带 mod；这会同时影响 RKS 白名单判定。
10. 外部可核对：反编译 `MGCModpack.dll` 的 `MGC.MapSystem.MapPackManager` / `MGC.MapSystem.LevelImporter.MapSceneLoader`；用 ZIP 工具直接打开 `.mappack` 看 `manifest.json` 和 `assets/`。
