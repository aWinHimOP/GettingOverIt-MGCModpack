# 02 · MGCModpack.dll API 参考



> 界面语言包（`.language`）与 mod 自定义语言包接口见 [12-语言包](12-语言包.md)。

> 框架层完整 API。本文的类型/签名由 Mono.Cecil 从实际 `MGCModpack.dll` 反射导出，覆盖全部公开类型（随版本增删，以当前 DLL 为准）。
> 命名空间前缀统一为 `MGC.`。**mod 只需要引用这一个框架 DLL**（+ Unity 官方程序集 + `Assembly-CSharp.dll`）。

## 阅读方式

- 上半部分是**按功能分组的导览**：每个具体类型一条，写清它是什么、什么时候用、关键 API 和坑。
- 末尾[附录 A](#附录-a完整类型签名索引)是**完整签名索引**：公开类型逐类列出字段/属性/方法，查某个方法到底叫什么、几个参数时看这里。
- 所有 `public static` 方法可以直接调；`protected` 方法只在 `ModBase` 子类里能调（见 [04](04-Mod开发契约.md)）。
- 想按名字反查类型，用附录的 `### 类型名` 标题；想按用途找，用下面的目录。

---

## 目录

- [一、核心入口](#核心入口)
  - [MGCInitializer](#mgcinitializer) · [MGCConfig](#mgcconfig) · [MGCState](#mgcstate) · [MGCSelfTestRunner](#mgcselftestrunner)
- [二、日志](#日志)
  - [DebugLogger](#debuglogger) · [Logging 命名空间](#logging-命名空间) · [LogEntry / LogRegistry / LogCategoryInfo](#logentry-logregistry-logcategoryinfo) · [UnityLogHook](#unityloghook) · [XmlDiag](#xmldiag)
- [三、Mod 系统](#mod-系统)
  - [IMod / ModBase](#imod-modbase) · [ModHelper](#modhelper) · [ModManager](#modmanager) · [ModAction / ModActionRegistry](#modaction-modactionregistry) · [ModActionGate](#modactiongate) · [ModpackManager / ModpackConfig / ModpackDownloader](#modpackmanager-modpackconfig-modpackdownloader) · [ModpackEncryption](#modpackencryption) · [PackSource / CommunitySource / NetdiskSource](#packsource-communitysource-netdisksource)
- [四、快捷键](#快捷键)
  - [ShortcutManager](#shortcutmanager) · [ModShortcutHandle](#modshortcuthandle) · [ShortcutItem / ShortcutLayout / ShortcutStorage](#shortcutitem-shortcutlayout-shortcutstorage) · [ShortcutCatalog / ShortcutActionInfo](#shortcutcatalog-shortcutactioninfo) · [ShortcutOverlay / ShortcutButtonView / ShortcutEditor](#shortcutoverlay-shortcutbuttonview-shortcuteditor) · [ShortcutUIKit](#shortcutuikit)
- [五、Hook 系统](#hook-系统)
  - [HookBus](#hookbus) · [HookSites](#hooksites) · [HookContext / HookHandler](#hookcontext-hookhandler) · [FastReflect](#fastreflect) · [GameHookBridge](#gamehookbridge)
- [六、存储](#存储)
  - [MGCStorage](#mgcstorage)
- [七、分段计时](#分段计时)
  - [SegmentTimerManager](#segmenttimermanager) · [SegmentTimerData / SegmentProgress](#segmenttimerdata-segmentprogress) · [BestRecords / RunRecord / SegmentTimerStorage](#bestrecords-runrecord-segmenttimerstorage) · [RunSplitsSnapshot / RunSplitsArchive](#runsplitssnapshot-runsplitsarchive) · [ISegmentProvider](#isegmentprovider) · [SplitsTimerView](#splitstimerview)
- [八、地图系统](#地图系统)
  - [IMap / MapBase / MapConfig](#imap-mapbase-mapconfig) · [MapManager](#mapmanager) · [ExternalMap / FolderMap](#externalmap-foldermap) · [MapPackManager](#mappackmanager) · [MappackDownloader](#mappackdownloader) · [LevelImporter 子命名空间](#levelimporter-子命名空间) · [MapLoadScreen](#maploadscreen) · [DefaultMap](#defaultmap)
- [九、UI 与主题](#ui-与主题)
  - [ThemeManager](#thememanager) · [UIRegistry](#uiregistry) · [UIInitializer](#uiinitializer) · [ToastStack](#toaststack) · [VersionBadge / RewardBadge / RewardWinLock](#versionbadge-rewardbadge-rewardwinlock) · [UserInfoPanelView / UserInfoManager](#userinfopanelview-userinfomanager) · [新游戏锁](#新游戏锁) · [ShellBinder / UIGraphic](#shellbinder-uigraphic) · [SplitsTableView](#splitstableview) · [MGCWatermark](#mgcwatermark) · [UI 控件库](#ui-控件库)
- [十、Managers](#managers)
  - [成绩与统计](#成绩与统计) · [设置与页面](#设置与页面) · [系统服务](#系统服务) · [Diagnostics 子命名空间](#diagnostics-子命名空间)
- [十一、服务与工具](#服务与工具)
  - [ConfigService](#configservice) · [AssetBundleLoader](#assetbundleloader) · [IconLoader / ImageCache](#iconloader-imagecache) · [GoldPotFix](#goldpotfix) · [IServices](#iservices) · [MemoryCacheManager](#memorycachemanager)
  - [Utils 工具](#utils-工具) · [Structure](#structure)
- [附录 A：完整类型签名索引](#附录-a完整类型签名索引)

---

## 核心入口

### MGCInitializer

启动总入口（`MonoBehaviour`）。mod 开发者**不需要**调它，框架自动执行。要知道的顺序约束：

- `AutoUpdateManager.Boot()` 必须先于 `UIInitializer.Initialize()`。
- UI 初始化后才调 `ShortcutManager.Initialize()` 与各 Manager 初始化。

### MGCConfig

全局配置（版本、频道、白名单等）。常用静态字段：

```csharp
string ver = MGCConfig.Version;                    // 完整版本，如 1.28.0-beta.4(125)
string[] wl = MGCConfig.DefaultWhitelistMods;      // 默认计成绩白名单 12 项
string type = MGCConfig.VersionType;               // beta / stable
string panelImg = MGCConfig.PanelImageName;        // 远程面板图
double alpha = MGCConfig.PanelAlpha;               // 面板透明度
```

实例属性：`DisplayVersion` / `RKSWhitelistMods` / `RKSNeutralMods` / `ServerConfigPath` / `ServerMainPanelPath`。

> `Version` 来自加载器写的 `dll/version.txt`（不硬编码）。改版本不要改源码常量。
> `DefaultWhitelistMods` 与站点 `config/rks.json` 必须同步，改名两边同改。

### MGCState

暴露给 mod 的全局状态。目前只有静态字段 `IsRightHanded`（是否左手模式）。字段少但会随版本增加，具体看[附录](#mgcstate)。

### MGCSelfTestRunner

框架自检脚本（MonoBehaviour），仅内部使用，mod 不用。

---

## 日志

### DebugLogger

环形缓冲 + 分级日志，游戏内调试面板可查，同时落盘到 `Logs/session_*.log`。

```csharp
DebugLogger.Log("我的mod", "普通信息");
DebugLogger.LogWarning("我的mod", "警告");
DebugLogger.LogError("我的mod", "错误");
DebugLogger.LogException("我的mod", ex);
```

关键 API：

| 方法 | 用途 |
|---|---|
| `Log(msg)` / `Log(category, msg)` / `Log(level, category, msg)` | 写日志 |
| `LogStack(...)` / `LogBulk(...)` / `LogException(category, msg, ex)` | 带堆栈 / 批量 / 异常 |
| `SetLevelEnabled(level, bool)` / `IsLevelEnabled(level)` | 级别开关 |
| `SetCapacity(int)` | 环形缓冲容量（默认 5000，上限 200000） |
| `SetRateLimit(perCategoryPerSecond, totalPerSecond)` | 限流，防刷屏 |
| `Snapshot()` / `GetAt(i)` / `Count` | 读取缓冲 |
| `SaveToString()` / `SaveToFile(path)` | 导出 |

静态字段：`GeneralCategory=General` / `DefaultCapacity=5000` / `CapacityCeiling=200000` / `CaptureCaller` / `EchoToUnityConsole` / `LogFromBackgroundThreads` / `DedupeWindowSeconds` / `MaxPerCategoryPerSecond` / `MaxPerSecond` / `LogDirectory` / `LastSessionCrashed` / `LastCrashLogPath`。

**坑**：频繁在 `Update` 里 `Log` 会被限流丢弃；调试用一次性日志或 `LogBulk`。`category` 用 mod 名固定短标签，别每帧拼字符串。后台线程日志默认不开（`LogFromBackgroundThreads=false`）。

### Logging 命名空间

`LogLevel`（枚举）、`LogEntry`（单条）、`LogRegistry`（分类注册）、`DebugLogView`（游戏内日志面板）、`UnityLogHook`（拦截 Unity 日志）。一般只读，不直接用。

### LogEntry / LogRegistry / LogCategoryInfo

- `LogEntry`：一条日志，字段 `Index / Time / Frame / Level / Category / Message / StackTrace / TimestampTicks / ThreadId / Caller / MainThread`，属性 `HasStack / HasCaller / WallClock`。
- `LogRegistry`：分类与级别的注册表。`RegisterCategory(name, color, enabled)` / `GetOrRegister` / `SetLevelName` / `SetLevelColor` / `GetCategoryColor` / `IsCategoryEnabled`；`MaxCategories=128`。
- `LogCategoryInfo`：一个分类的 `Name / Color / Enabled`。
- `DebugLogView`：游戏内面板的 `ScrollRect`、行高、字号、斑马纹颜色、搜索文本等序列化字段。

### UnityLogHook

把 Unity 的 `Debug.Log` / 异常 / 断言拦截进环形缓冲，分类 `Unity` / `Unity/Exception` / `Unity/Assert`。属性 `IsInstalled` / `CapturedCount`；`Install()` / `Uninstall()`。框架自动装，mod 不用管。

### XmlDiag

存档 XML 诊断探针（saviour 双重 URL 编码修复相关）。internal 类型，mod 拿不到，了解即可。见 [03](03-Assembly-CSharp-API.md#5-saviour-savestate-存档)。

---

## Mod 系统

### IMod / ModBase

**写 mod 必读**。接口定义完整生命周期；mod 一律继承 `ModBase`（已实现 `IMod` 全部方法，只 override 需要的）。

```csharp
public class MyMod : ModBase
{
    public override string Name { get { return "我的mod"; } }
    public override string ModVersion { get { return "1.0.0"; } }
    public override string SupportedModpackVersion { get { return "1.28.0"; } }
    public override string Description { get { return "..."; } }
    protected override void OnLoad() { /* 注册动作/快捷键/事件 */ }
    protected override void OnUnload() { /* 清理 */ }
}
```

- 属性：`Name` / `ModVersion` / `SupportedModpackVersion` / `Description` / `HotReload` / `Enabled` / `WillBeEnabled`；`ModBase` 另有 `SourcePackName` / `PlayerDeviceId` / `AuthorMark`。
- 生命周期：`Load()` / `Unload()` / `OnModEnabled()` / `OnModDisabled()`。
- 帧回调：`Update(dt, player)` / `FixedUpdate(dt, player)` / `LateUpdate(dt, player)` / `OnGUI(dt, player)` / `OnSceneLoaded(scene, mode)`。
- UI：`OnCreateModSettingUI(parent)` / `OnCreateModUI(parent)`；配置：`SaveConfig()` / `LoadConfig()`。
- 注册便捷方法：`RegisterAction` / `RegisterShortcut` / `SetShortcutsHidden` / `SetConfig` / `GetConfig`。

**版本门禁**：`SupportedModpackVersion` 只比第一段（如 `1.28.0`），写错会让 mod 被禁。**`Name` 是身份**：白名单、配置目录都按它识别，改名等于新 mod。完整规则见 [04-mod 开发契约](04-Mod开发契约.md#生命周期)。

### ModHelper

静态便捷 API，mod 之间互查/互控：

```csharp
bool on = ModHelper.IsModEnabled("游戏计时器");
bool exists = ModHelper.IsModExists("存档");
var timer = ModHelper.GetMod<TimerMod>("游戏计时器");
ModHelper.EnableMod("xxx");     // 会写启用状态，慎用
ModHelper.GetAllMods();
```

方法：`IsModEnabled` / `IsModExists` / `GetMod`（泛型和非泛型） / `EnableMod` / `DisableMod` / `ToggleMod` / `GetAllMods`。

### ModManager

Mod 容器（MonoBehaviour）。`Instance` 取单例；`ModSettingUIRoot`（设置页列表父节点）、`ModUIRoot` / `ModUIRootStatic`（各 mod UI 父节点）。`Initialize()` / `RegisterMod` / `RegisterModType` / `EnableMod` / `DisableMod` / `GetMod` / `GetAllMods` / `IsModEnabled` / `IsModExists`。

> **绝不整体 `ModUIRoot.SetActive(false)`**——会藏掉设置页列表。显隐只用 `ModActionGate` 守卫（见 [04](04-Mod开发契约.md#mod-ui-显隐铁律)）。

### ModAction / ModActionRegistry

动作注册表——快捷键/侧栏/手势共用的动作，`RegisterAction` 底层写这里。

- `ModAction`：`Id` / `Title` / `Category` / `IconPath` / `Owner` / `Handler`。
- `ModActionRegistry`：`Register(action)` / `Unregister(id)` / `UnregisterAllOf(ownerName)` / `Find(id)` / `GetAll()` / `Invoke(id)` / `Version`（Unload 框架自动调 `UnregisterAllOf(Name)`）。

### ModActionGate

**显隐铁律核心**：菜单/通关页等屏蔽源统一通知守卫，mod 只藏自己的 uiRoot。

```csharp
ModActionGate.RegisterMenuGuard("我的mod");                    // 只登记，框架按约定找 uiRoot
ModActionGate.RegisterMenuGuard("我的mod", on => { if (uiRoot) uiRoot.SetActive(!on); });
bool blocked = ModActionGate.IsBlocked("我的mod");              // 菜单/通关页/手动屏蔽
ModActionGate.SetBlocked("我的mod", true);                      // 手动屏蔽（通用）
bool menuOpen = ModActionGate.IsMenuOpen;
```

`InstallSceneHook()` / `SetRewardScene(bool)` 由框架调。**与 `SetShortcutsHidden` 同源**：后者底层也走它，只是 requester 是"快捷键"。

### ModpackManager / ModpackConfig / ModpackDownloader

- `ModpackManager`：整合包管理。`Instance` / `Modpacks` / `CacheDir`；`Initialize(modManager[,loadEnabled])` / `LoadEnabledModpacks()` / `RefreshScan()` / `EnableModpack(info)` / `DisableModpack(info)` / `GetCachedAssetPath(packName, relativePath)` / `InvalidateAllCaches()`（下载落盘后清缓存）。
- `ModpackConfig`：`name / version / author / description / encrypted / entryDll / minModpackVersion / isEnabled / installPath / loadedModNames / PlayerDeviceId / AuthorMark`。
- `ModpackDownloader`：下载栈。`MOD` / `MAP` / `BASE_URL` / `TIMEOUT_SEC`；`GetIndex(type)` / `Kick(done)` / `RefreshIndex` / `IsDownloaded` / `IsDownloading` / `Progress` / `FailReason` / `LocalDir(type)` / `IndexUrl(type)` / `MoveToPublic(type, localName)` / `HasLocalFile(e)` / `IsUpdateAvailable(e)`。扫描只认 ActiveRoot，下载缓冲区在私有根，成功后 `MoveToPublic` 移入并清缓存。

版本不同拒绝加载旧包。字段读取情况与完整加载流程见 [10 · Modpack 详解](10-Modpack详解.md)，概念见 [06-发布机制简介](06-发布机制简介.md)。

### ModpackEncryption

RSA/AES 包加解密，配合 `DeviceIdentifier` 派生密钥。`HasKeyPair()` / `GetPublicKeyContent()` / `EnsureKeyPair()` / `ClearPrivateKeyCache()` / `DecryptModpack(data, out playerDeviceId, out authorMark)`。普通 mod 开发者用不到，除非做加密分发（内部文档 `IL加密方案.md`）。

### PackSource / CommunitySource / NetdiskSource

modpack 的三种来源抽象（各带 `*Host` MonoBehaviour）：

- `PackSource`：`PagesBase`（站点根）、`Candidates(file, fallbackUrl)` / `NewStructurePath(file)` / `Kick([force])` / `Describe`。
- `CommunitySource`：`Packs` / `Merged()` / `ForceRefresh()` / `Kick()` / `CachedPacksForUpdate()`（供自动更新检查已安装社区包的 sha）；社区投稿清单。
- `NetdiskSource`：`Items` / `Kick()`；网盘备用渠道。

三者都带 `Loaded / Loading / LastError / OnUpdated`，供下载页展示。

---

## 快捷键

> 命名空间 `MGC.Shortcuts`。**默认关闭**，用户要在设置页手动打开「显示快捷键」。UGUI 渲染，非 OnGUI；只在 dirty / 目录版本 / 屏幕变化才 Rebuild，不每帧重建。

### 典型用法（三种显示控制）

```csharp
// ① 注册时就挂显示条件（回调 false 自动收起，翻转时浮层重建）
RegisterShortcut("my.main", "my.action", (Func<bool>)delegate { return Enabled && 有目标(); }, 72f, 400f);

// ② 拿句柄后续控制
ModShortcutHandle h = RegisterShortcut("my.main", "my.action", 72f, 400f);
h.SetVisible(false);
h.SetVisibleWhen(() => 有目标());
h.ClearVisibleCondition();
h.SetPosition(100f, 200f);
h.SetAction("my.other");
h.SetVisualState(true);              // 临时绿底打勾（待确认外观，不落盘）
h.SetLongPress(delegate { ... });    // 长按约 0.6 秒触发，传 null 清除

// ③ 显示自己 UI 时隐藏所有快捷键
SetShortcutsHidden(true);      // ModBase 封装，按 mod 名引用计数
SetShortcutsHidden(false);     // 关闭 UI 时恢复（Unload 自动撤销）
```

> **图标怎么安排**：`RegisterAction(..., iconPath)` 的路径分两种——mod 自己的图标写 **`.modpack` 包内相对路径**（如 `assets/shortcuts/splits.png`，图片要真的打进包里）；框架内置图标写 `Icons/xxx.png`（在 APK 冻结层，不随热更）。路径含 `..` 会被安全校验拒绝。完整规则、尺寸建议与常见坑见 [04 契约 · 快捷键图标](04-Mod开发契约.md#快捷键图标怎么安排最常问)。

### ShortcutManager

核心管理器。

| API | 用途 |
|---|---|
| `RegisterModShortcut(owner, key, actionId, hasPosition, x, y)` | 注册（mod 一般走 `ModBase.RegisterShortcut`） |
| `SetModKeyVisible(mod, key, bool)` / `SetModKeyVisibleCondition(mod, key, Func<bool>)` | 运行时显隐（不落盘） |
| `SetModKeyVisualState(mod, key, bool)` / `GetVisualState(number)` | 临时外观态：绿底打勾（不落盘） |
| `SetModKeyLongPress(mod, key, Action)` / `OnRuntimeLongPress(number)` | 长按回调（约 0.6 秒，不落盘） |
| `EvaluateModKeyConditions()` | 每帧求值条件、翻转时返回 true（浮层内部用） |
| `SetAllShortcutsHidden(requesterKey, bool)` / `AllShortcutsHidden` | 全局隐藏（引用计数） |
| `SetModKeyPosition` / `SetModKeyAction` | 移动/改绑（落盘） |
| `EnsureBaseline` / `DisplaySize` / `DisplayPosition` / `MoveDisplayItem` | 基准分辨率换算与显示坐标（编辑器/浮层内部用） |
| `UnregisterModShortcuts(owner)` | 卸载清理（mod Unload 自动调） |
| `SetEnabled` / `ResetLayout` / `OpenEditor` / `CloseEditor` | 设置/编辑 |
| `Initialize` / `EnsureLayout` / `Save` / `NotifyChanged(persist)` | 生命周期/落盘 |
| `CountItems` / `FindItem` / `AddItem` / `DeleteItem` | 条目操作 |
| `Layout` / `EditorOpen` / `HasModKeyConditions` / `GuardName=快捷键` | 查询 |

**坑**：显示条件每帧求值，**回调里只做轻量判断**，异常按"不显示"处理并告警；条件与 `_modKeyVisible` 是「与」关系；多 mod 各自 `SetAllShortcutsHidden` 互不覆盖；`sortingOrder` 16 位有符号，顶到最高别超 32767。

### ModShortcutHandle

注册返回的句柄：`OwnerMod` / `Key` / `ActionId` / `Created`；`SetVisible(bool)` / `SetVisibleWhen(Func<bool>)` / `ClearVisibleCondition()` / `SetPosition(x,y)` / `SetAction(actionId)` / `SetVisualState(bool on)` / `SetLongPress(Action handler)`。位置与动作落盘；显隐、条件、外观态与长按回调都不落盘。

### ShortcutItem / ShortcutLayout / ShortcutStorage

- `ShortcutItem`：`Number / ActionId / X / Y / Size / Alpha / Color / ShowIcon / Visible / ConfirmTap / OwnerMod / OwnerKey`。
- `ShortcutLayout`：`Version / LastScreenW / LastScreenH / Enabled / ClaimedKeys[] / Items[]`（落盘 `state/shortcuts_v1.json`）。
- `ShortcutStorage`：`CurrentVersion=5` / `DefaultSize=104` / `DefaultAlpha=0.5` / `DefaultX=72` / `DefaultY=280` / `DefaultColor=#23262E`；`Load()` / `Save(layout)` / `CreateDefault()` / `Normalize(layout)` / `FilePath`。v5 起 `LastScreenW/H`（默认 1920×1080）作为坐标/尺寸基准持久化，当前分辨率只派生显示坐标。

**坑**：`CreateDefault` 与 `Parse` 兜底都把 `Enabled=false`（用户要求默认关闭）；用户删掉的键进 `ClaimedKeys` 不再自动重建。

### ShortcutCatalog / ShortcutActionInfo

- `ShortcutCatalog`：动作目录。`CategoryBuiltin=MGCModpack` / `CategoryMod=模组功能` / `ActionNewGame=builtin.newgame`；`GetAll()` / `Find(id)` / `Invoke(id)` / `GetIcon(info)` / `Invalidate()`。
- `ShortcutActionInfo`：`Id / Title / Category / IconPath / Owner / Builtin / Handler / Icon`。

### ShortcutOverlay / ShortcutButtonView / ShortcutEditor

渲染与编辑层，mod 一般不直接用：

- `ShortcutOverlay`：浮层，`MarkDirty()` / `SetConfirmDimmed(number, bool)` / `SetVisualState(number, bool)`。
- `ShortcutButtonView`：`Create(parent, name)` / `Apply(item, icon, editor, displaySize)` / `SetVisualState(on)` / `SetDimmed` / `SetPosition` / `SetHighlight`，事件 `Clicked / DoubleClicked / Dragged / DragEnded`（长按由浮层计时触发）。
- `ShortcutListRow`：设置页列表行，`SingleClicked / DoubleClicked`。
- `ShortcutEditor` / `ShortcutDragWindow`：编辑模式与拖拽窗口。
- `ShortcutToast`：`Show(message)` 轻量提示。

### ShortcutUIKit

internal 工具类，颜色常量与快捷建 UI 的方法（`Node` / `RT` / `Stretch` / `TopCanvasOrder(minimum, margin)`）。**`TopCanvasOrder` 已把 sortingOrder 钳到 ≤32767**，mod 想置顶调用它即可，别自己写 33000（会溢出成负数）。

---

## Hook 系统

> 命名空间 `MGC.Hooks`。订阅游戏侧事件（如 `win.check` 通关判定）。事件回调里别做重活。

### HookBus

```csharp
HookBus.On("win.check", delegate(HookContext ctx)
{
    // ctx.target: 目标对象；ctx.o1 / f1/f2/f3 / i1 / b1 / s1: 事件参数
});
HookBus.Off("win.check", handler);
```

| API | 用途 |
|---|---|
| `On(site, handler)` / `Off(site, handler)` / `OffAll(site)` / `Clear()` | 订阅/退订 |
| `Sites()` / `Has(site)` / `Count(site)` / `Any` | 查站点 |
| `Fire(site, target, o1, f1, f2, f3, i1, b1)` | 触发（框架/游戏侧） |
| `FireCountOf(site)` / `FireCount` / `HandlerCallCount` / `ThrowCount` | 诊断 |
| `ValueSocketInstalled` | 值 socket 是否装好 |

**坑**：退订要在 `OnUnload` 里做（或用 `UnsubscribeAll()`），否则 mod 卸载后回调还在 → 空引用。`win.check` 在主线程关键路径，别阻塞。

### HookSites

全部站点名常量（用常量别硬编码字符串）：

| 常量 | 值 | 时机 |
|---|---|---|
| `WinCheck` / `WinDone` | `win.check` / `win.done` | 通关判定 / 完成 |
| `PoseOpening` / `GravityWin` | `pose.opening` / `gravity.win` | 开场姿态 / 重力通关 |
| `PlayerCursor` / `PlayerTouch` / `PlayerHinge` | `player.*` | 光标 / 触摸 / 铰链 |
| `MenuToggled` | `menu.toggled` | 菜单开关 |
| `SubtitlesToggle` | `subtitles.toggle` | 字幕开关 |
| `ModpacksChanged` | `modpacks.changed` | 整合包增删启用 |
| `RewardBadgeShow` / `RewardBestTime` | `reward.*` | 通关徽章 / 最佳时间 |
| `ScreenMode` | `screen.mode` | 屏幕模式 |
| `MGCReady` | `mgc.ready` | 框架就绪 |

### HookContext / HookHandler

`HookContext`（struct）：`Target / O1 / F1 / F2 / F3 / I1 / B1 / S1 / Handled / Site / Frame / Flags`——事件参数与回写位。`HookHandler`：回调委托 `void (ref HookContext ctx)`。

### FastReflect

零分配反射缓存：`FindMethod` / `HasMethod` / `Invoke`（泛型/非泛型） / `Call` / `Bind`（委托） / `BindStatic` / `FindField`；诊断 `CacheHits / CacheMisses / BindFailures / LastBindError`。框架 hook 用，mod 少用。

### GameHookBridge

把游戏侧事件引到 HookBus 的底层桥：`Install()` / `Uninstall()` / `Emit(site, target, payload, f1, f2, f3, i1, b1)`；`ForwardCount`。框架自动装。

---

## 存储

### MGCStorage

mod 的文件读写**一律走这里**，不要自己拼 `/sdcard/...` 路径。玩家可选公共根 `/sdcard/MGCModpack` 或私有目录，框架自动跟 `ActiveRoot`。

```csharp
string text = MGCStorage.ModReadText("我的mod", "config.json");
MGCStorage.ModWriteTextAtomic("我的mod", "config.json", json);   // 原子写
MGCStorage.ModAppendText("我的mod", "log.txt", "line\n");
string dir  = MGCStorage.ModDir("我的mod");
string path = MGCStorage.ModPath("我的mod", "data.bin");
```

关键属性：

| 属性 | 含义 |
|---|---|
| `Root` / `ActiveRoot` | `Root` = 私有根（固定，`HotUpdate/`、`state/`、缓存密钥在此）；`ActiveRoot` = 当前生效根（公共或私有） |
| `PublicRoot` / `UsePublicStorage` | 公共根与开关 |
| `ModsDir` / `MapsDir` / `SharedDir` / `MGCModpackDir` | 各数据目录（跟随 ActiveRoot） |
| `DataScanRoots` | 通用数据扫描根（公共优先的双根；Mod 包读取只认 `ActiveRoot/Mods`） |
| `PublicRootFallback` | 公共目录无权限时回退私有 |

安全边界：`GetModDir/GetMapDir` 经 `SafeChildPath` 清洗 `../` 并校验仍在 `ActiveRoot` 内；越界写入被 `ModWriteGuard` 拦截（`ModWriteGuardReject` / `OutOfScopeCount` / `LastOutOfScopePath`）。

**坑**：公共模式需 Android 11+「所有文件访问」权限，没权限回退私有，别假设一定在公共根；用原子写而非 `File.WriteAllText`；文件名别带 `.. / \ :`（会被清洗成 `_`）。详见 [04-文件存储契约](04-Mod开发契约.md#文件存储契约)。

---

## 分段计时

> 命名空间 `MGC.Timer`。游戏计时器 mod 的分段表底座；其他 mod 可复用分段数据。

### SegmentTimerManager

自驱采样（MonoBehaviour，`SelfDrive=true`）：用时=`Narrator.timePlayedThisGame`，位置=`ModManager.PlayerCached()`，provider 由 `MapManager.ActivateMap` 初始化。

- 属性：`Instance` / `SelfDrive` / `IsRunScored` / `IsVanillaMode` / `SegmentProvider` / `BestData` / `IsRunDirty` / `RunDirtyReason`。
- 静态：`LastRunBrokeRecord` / `LastRunTotal` / `LastRunKey`。
- 方法：`Initialize(provider)` / `CaptureArchive(ended)` / `FinalizeRunAtWin(totalTime)`。
- `UpdateTimer` 开头同帧去重（`_drivenFrame==Time.frameCount`）。收集逻辑不塞回 TimerMod。

### SegmentTimerData / SegmentProgress

- `SegmentTimerData`：`BestSplits / BestSegments / BestRunTotal / BestRunSplits / BestRunSegments`。
- `SegmentProgress`（struct）：`CurrentSegmentIndex / IsStarted / IsFinished / Splits[] / Segments[]`。

### BestRecords / RunRecord / SegmentTimerStorage

- `BestRecords`：`BestSplits / BestSegments / BestRunTotal / BestRunSplits / BestRunSegments` + 三套基线 `RunBaselineSplits / RunBaselineSegments / RunBaselineBestSegments / RunBaselineBestSplits` + `HasRunBaseline / UseBestSegmentBaseline`。
- `RunRecord`（落盘）：上面各字段 + `ClearCount / BestTime / LastClearTicks / Version`。
- `SegmentTimerStorage`：`EnsureDir()` / `GetRecordPath(runKey)` / `Load(runKey)` / `Save(runKey, record)` / `Delete(runKey)` / `Root`。

### RunSplitsSnapshot / RunSplitsArchive

- `RunSplitsSnapshot`：`MapName / Names[] / Splits[] / Segments[] / BestSplits[] / BestSegments[] / BaselineSplits[] / BaselineSegments[] / BaselineBestSegments[] / BaselineBestSplits[] / HasBaseline / UseBestSegmentBaseline / Scored / BestRunTotal`。
- `RunSplitsArchive`：快照管理与回档。`Install()` / `Capture(provider, splits, segments, currentIndex, started, finished, best, ended, baselineSplits, baselineSegments, hasBaseline, scored)` / `ForRewardPage()` / `NormalizeForDisplay(s, out usedPbFallback)` / `Best()` / `DisplayProgress(s)` / `IsUsable(s)` / `HasAnyPositive(a)` / `ResetMemory()`；`Working / Last / FilePath`；`FormatVersion=1`。

**回档局不计成绩**：`Capture` 的 `scored` 参数把关，回档快照不提升 `Last`、不落盘。

### ISegmentProvider

分段来源接口：`SegmentCount` / `IsPlayerInStartArea(pos)` / `IsPlayerInSegment(pos, index)`。地图实现它来告诉计时器"玩家在第几段"。

### SplitsTimerView

分段表渲染（游戏内单例 + 通关页 `forceNew` 独立副本，共用同一个类）。

- 常量：`BundleName=ui_splitstimer` / `PrefabPath=Assets/Prefab/SplitsTimer.prefab` / `RefHeight=1080`。
- 属性：`Instance` / `IsCreated` / `Root` / `Panel` / `Height` / `Scale` / `UsePbRunBaseline` / `UseSegmentPb` / `ShowDeltas` / `FontScale` / `RowScale`。
- 静态 helper 在 `SplitsTableView`（见 [九](#splitstableview)）：`BestSplit` / 各颜色，别删。

**口径要点**（写计时相关 mod 必知）：

- 金色判据用**冻结基线**：Segment↔`RunBaselineBestSegments`，Time↔`RunBaselineBestSplits`，差值↔`RunBaselineSplits`。
- 颜色只是显示反馈；"算不算成绩"由 `IsRunScored` 独立控制，两者解耦。
- PB 落盘按可比性拆：`BestSegments` 任何时候写，`BestSplits` 只计成绩局写。
- 两张分段表共用同一个 `SplitsTimerView`，改一处两张生效。通关页 `ShowSnapshot` 先 `UsePbRunBaseline=false; UseSegmentPb=false`。

---

## 地图系统

> 命名空间 `MGC.MapSystem` + `MGC.Mappack`。写自定义地图 / 地图包时用；文件格式与加载流程见 [09 · Mappack 详解](09-Mappack详解.md)。

### IMap / MapBase / MapConfig

- `IMap`（接口）：`Name / Splitsname[] / Splitsrule[] / Author / Version / Description / ReleaseDate / Thumbnail / SupportedModpackVersion / CustomConfig / enabled / willbeenabled / Teleportsavestates[]` + `Load()`。
- `MapBase`（抽象基类）：实现上面属性 + `SegmentCount`。自定义地图继承它，`override Load()` / `Unload()`。
- `MapConfig`：`name / author / version / description / releaseDate / supportedModpackVersion / customConfig / splits[]`（地图包内的 config.json 模型）。
- `MapPackConfig`：`name / version / author / description / dlls[] / entryDll / minModpackVersion`。

```csharp
public class MyMap : MapBase
{
    public override string Name { get { return "我的地图"; } }
    // override Load()/Unload()，填 Splitsname/Splitsrule
}
```

### MapManager

地图注册与激活（MonoBehaviour）：`Instance` / `CurrentMap` / `ExternalMapsDirty`；`Initialize()` / `RegisterMap` / `UnloadMap(name)` / `LoadMap(name)` / `GetAllMaps()` / `GetMap(name)` / `GetMap<T>()` / `RescanExternalMaps()` / `MarkExternalMapsDirty()` / `MarkAsExternal(name)`。

**坑**：地图切换「下次启动生效」；启动早期别同步 `LoadMap`（包内图要等 MainMenu + 30 帧，否则 SIGSEGV）；`OnMapPageShown` 只在 dirty 时才 `RescanExternalMaps`。

### ExternalMap / FolderMap

- `ExternalMap`：`ctor(MapConfig, zipPath)` / `EnsureExtracted()` / `GetExtractedDir()`——地图包条目。
- `FolderMap`：`ctor(mapName, mapDir, scenePath)`——文件夹地图，**`.scene` 必须放 `Maps/<名字>/` 子目录**（provider 只扫子目录）。
- `FolderMapProvider`：`ScanAndRegister(rootDir)`——扫描注册文件夹地图。

### MapPackManager

地图包扫描 / 真解压 / 缓存判据：

| API | 用途 |
|---|---|
| `ScanMapPacks(dir[, clear])` / `LoadEnabledMapPacks()` | 扫描 / 加载启用包 |
| `EnsureEnabledPacksExtractedOnMapPage()` / `ResetMapPageExtractionFlag()` | 首次进地图页解压启用包 |
| `EnsurePackExtracted(mapName)` / `EnsurePackExtractedByPackName(packName)` | 按地图 / 按包名解压 |
| `GetMapAssetDirectory(mapName[, ensureExtracted])` | 取资源目录（缩略图传 `false` 只读不触发解压） |
| `EnableMapPack(packName)` / `DisableMapPack(packName)` | 启停 |
| `GetDiscoveredPacks()` / `GetMapPackThumbnail(packName)` / `ReadDescriptionFromZip(zipPath)` | 查询 |

**坑**：包只在**启用 + 首次进地图页**时解压；只有内容变化（指纹=条目名|size|压缩size|CRC）才清空重解；缓存目录 `<ActiveRoot>/Maps/Cache/<pack>/.extracted`，**不用 mtime**（公共目录 FUSE 回读不稳）。后台解压由 `TickPendingExtractions()` 收尾，完整流程见 [09 · Mappack 详解](09-Mappack详解.md#42-首次进地图页解压)。

### MappackDownloader

地图包下载：`KIND=map`；`GetIndex()` / `Kick(onReady)` / `Reload()` / `IsDownloaded` / `IsUpdateAvailable` / `IsDownloading` / `Progress` / `FailReason` / `ClearFail` / `FormatSize(bytes)` / `MapsDir` / `Ready`。官方地图包已下架站点，改 QQ 群分发，玩家放 `/sdcard/MGCModpack/Maps/`。

### LevelImporter 子命名空间

关卡导入（自定义 .unity3d 地图的核心）：

| 类型 | 用途 |
|---|---|
| `LevelMetadata` | 元数据：`LevelName / Author / Description / ReplacementMap / settings / CameraMode / StartScene / ReplaceSky / Fog / Farplane / zPlane / HideShadow / FixHammerMaterial / hasThumbnail` |
| `LevelRuntime` | 运行时状态：`CurrentMetadata / CurrentLevelPath / IsDefault`；`Reset()` / `Set(metadata, path)` |
| `LevelSegmentProvider` | 分段判定：`SegmentCount` / `IsPlayerInStartArea(pos)` / `IsPlayerInSegment(pos, index)` |
| `MapApplyOptions` | 应用元数据：`ApplyFromScene(sceneAbsPath, player)` / `Apply(metadata, player)` |
| `MapBundleLoader` | AB 加载：`LoadFromPath` / `UnloadPath` / `EnumerateSceneFiles` / `FindSceneFile` / `ReadMetadata` / `LoadThumbnail` / `GetMetadataPath` / `GetThumbnailPath` |
| `MapSceneLoader` | 场景加载：`Load(sceneAbsPath, onDone[, waitSceneRoutine])` / `Unload(bundle, scene)` / `LoadBundle` / `ReleaseAllBundles` / `ForceReset` |
| `MapSceneRoutineWaiter` | 协程等待：`EnsureSubscribed()` / `WaitForNext()` / `Reset()` / `Unsubscribe()` |

### MapLoadScreen

加载遮罩：`IsActive` / `Begin()` / `Finish()` / `Tick()`。

### DefaultMap

内置默认地图（`MGC.Mappack.DefaultMap`，继承 `MapBase`）——不要改它，也不要给它碰相机。

---

## UI 与主题

> 命名空间 `MGC.UI` + `MGC.UI.Controls`。UI 资源来自 AB 包，见 [05-AB资源包](05-AB资源包.md)。

### 主题铁律（用户反复强调）

- 默认浅色主题常规 UI 走白字；深色/翡翠主题激活项才深墨字。**主页统计文字是例外**：经典冰蓝黑字+白描边、夜间白字+黑描边、赛博绿绿字+黑描边，只作用于 6 个统计节点。
- 海报/插画**不染色**；顶部按键不跟主题。
- 公告面板底板完全不透明；右上红退出键里 ✕ 深色；左列薄荷药丸字深墨色。
- UI 形状都是 `RoundedRect`；同形状遮罩要 `AddComponent<RoundedRect>()` 抄参数。
- 通关页留白 60px；`Canvas.sortingOrder` 顶到最高 ≤32767。

### ThemeManager

主题色定义与每块 UI 染色。`CurrentThemeName` / `Current` / `IsThemed`；`RegisterTheme` / `GetAllThemes` / `Initialize` / `ApplyTheme(name[,save])` / `ApplyThemeToMainMenu` / `ApplyThemeToAnnouncementPanel` / `EnsureAnnouncementTicker`；取色 `ThemedTextPrimary(fallback)` / `ThemedTextSecondary` / `ThemedHighlight` / `ThemedCardBg`。mod 自定义 UI 想吃主题，用这些取色入口。

### UIRegistry

面板注册表：`MainMenu` / `MainPanel` / `MainMenu_GameSetting` / `PauseButton` / `MainMenu_MainPanel` / `NewGameButton` / `SkipCreditsButton` / `ExitGameButton` / `ModPanel` / `DebugPanel` / `MapPanel` / `AnnounceMentPanel` / `MGCSettingPanel` / `AboutPanel`（均为 `GameObject`）。

**坑**：`UIRegistry.Get` 在对象销毁时移除并返回 null，调用方仍要判空；引用失效可从 `ModPanel` 重解析，失效就 `RelocatePanel()` 全场景找。

### UIInitializer

UI 初始化（`Initialize()`）：从 AB 包加载 MainMenu/Pause 等面板并注册。`SkipCredits()` / `NewGame()` / `ExitGame()` / `ToggleSubtitles()` / `RefreshGameInfo()`。mod 一般只读，不主动调。

### ToastStack

轻量提示条：`Instance` / `EnsureExists()` / `Show(text[,duration,fontSize,textColor])` / `ShowLoadedMods()`。mod 想弹一句提示用它，别自己搭 UI。

### VersionBadge / RewardBadge / RewardWinLock

- `VersionBadge`：版本号角标。`Instance` / `Refresh()` / `Show()` / `Hide()` / `SetExtra(text)` / `ClearExtra()` / `EnsureExists()`；`BuildModLine/MapLine/ModpackLine/MapPackLine(dim)` / `AccumulateSession()`。读 `dll/version.txt` 显示完整版本（含 build）。
- `RewardBadge`：通关页徽章。`Instance` / `EnsureExists()` / `Show()` / `Hide()` / `Refresh()` / `AddExtraLine(text)` / `SetExtraLine(key, text)` / `ClearExtraLine(key)` / `ClearExtraLines()` / `ClearSnapshot()`。留白 60px；`[附加]` 区由 `SetExtraLine` 管理。
- `RewardWinLock`：破纪录锁与截图。`IsNewRecord` / `ShotSaved` / `LastShotPath`；`Begin(target)` / `NotifyGameBest(broke)`。截图前透明折叠面板护住、必须裁黑边。

### UserInfoPanelView / UserInfoManager

- `UserInfoPanelView`：通关页右上角用户面板（从 `ui_mainmenu` 的 MainMenu 预制体复制）。`Instance` / `Ensure()` / `Create()` / `Root` / `IsCreated` / `RefreshValues()` / `CacheLiveAvatar()` / `LivePanelVisible()` / `SetActive(on)` / `Destroy()` / `InstallSceneHook()`。留白 `MarginX/MarginY=60`。
- `UserInfoManager`：主菜单用户信息（头像/昵称）。`userInfoPanel / userHeadImage / userNameText / defaultAvatar / DefaultNickname=Player`；`SetAvatar` / `GetUserId` / `GetNickname` / `GetAvatarURL` / `GetAvatarSprite` / `LoadFromPrefs`。

### 新游戏锁

主菜单「新游戏」破纪录锁：

- `MainMenuRecordGuard`：`UnlockHoldSeconds=1.5` / `UnlockedForThisRun`；`MarkUnlocked()` / `EnsureTicker()` / `Apply()` / `Release()`。半透明黑 Image 吃点击，长按校验手指仍按着。
- `NewGameGuard`（internal，MonoBehaviour）：点击/按下/抬起事件。
- `RecordGuardTicker`（internal）：定时校验。

### ShellBinder / UIGraphic

- `ShellBinder`：`ShellTypeName=MGC.UI.MGCScriptShell` / `Bind(root)`——AB 打包时自定义组件换成壳，实例化后必须还原成真组件。自己 `LoadAsset+Instantiate` 时手动调（见 [05](05-AB资源包.md#32-实例化后必须绑定壳组件shellbinder)）。
- `UIGraphic`：`HasFill(tr)` / `GetColor(tr)` / `SetColor(tr, color)` / `SetOpaque(tr, color)` / `CollectFills(root, includeInactive)` / `GetRect(tr)`——按 Transform 走查并改 UI 颜色（主题染色底层）。

### SplitsTableView

旧建表类，**建表已弃用**（用 `SplitsTimerView`），但静态 helper 仍用，**别删**：

- 颜色：`GreenColor / RedColor / DeepRedColor / DeepGreenColor / GoldColor / DimColor / RowBgA / RowBgB / PanelBgColor`。
- 静态：`BestSplit(...)` / `DefaultFontResource=Arial.ttf` / `RefHeight=1080`。
- 实例：`Root / Panel / IsCreated`（仅供老代码读取）。

### MGCWatermark

> 独立组件 `01_源码/通用组件/MGCWatermark.cs`，**不在 DLL 里**——mod 用 csproj `<Compile Include=... Link=...>` 链接源码复用。

```csharp
MGC.UI.MGCWatermark.Show("myMod", "玩家昵称");   // 默认左下角，DDOL；颜色由 style.Color 决定
MGC.UI.MGCWatermark.SetText("myMod", "新昵称");
MGC.UI.MGCWatermark.HideAll();
```

API：`Show(key, text[, style])` / `SetText` / `SetColor` / `Hide` / `HideAll`。四角、key 隔离、自建 Canvas sortingOrder 钳 32767。**每个方法带 try/catch + 局部变量**，否则被 IL 方法级加密空壳化。

### UI 控件库

`MGC.UI.Controls.*`——搭设置页/自定义面板的积木：

| 类型 | 用途 |
|---|---|
| `UIControls` | 工厂：`CreateLabel` / `CreateCategoryTitle` / `CreateValueContentVertical/Horizontal` / `CreateContentText` / `CreateButton` / `CreateInputField` / `CreateDropdown` / `CreateFoldout` / `CreateToggle` / `Initialize` |
| `RoundedRect` | 圆角底（用户要求所有 UI 形状都是它）：`TextColor / IconColor / Expandable / ExpandRight / Easing / Duration / AutoWidth` 等 |
| `UIFill` / `UIPalette` | 纯色/渐变填充（struct）、`Active / Idle` 配色 |
| `AccordionItem` | 手风琴项：`labelContent / valueContent / collapsedHeight / expandedHeight`；`Toggle()` / `RefreshHeight()` |
| `AutoLayoutHeight` / `AutoLayoutHeightForControl` / `ContentHeightUpdater` / `TextHeightUpdater` | 自适应高度（按按钮数算，别靠 `content.rect.height`） |
| `CustomDropdown` / `FoldoutControl` | 下拉 / 折叠选择：`SetOptions` / `Value` / `onValueChanged` |
| `DoubleClickConfirmButton` | 二次确认按钮：`dimmedAlpha / timeoutSeconds / onConfirmed` / `ResetImmediately()` |
| `PanelLink` / `PanelTransition` / `ShapeMorph` | 面板切换动画：`Open/Close/Toggle` / `PlaySlideDown/Up` / `Prewarm` |
| `PolygonGraphic` | 多边形绘制：`SetPolygon(points)` |
| `ButtonClickFeedback` | 按钮点击反馈 |

---

## Managers

> `MGC.Managers.*`——各功能页 / 系统管理器，mod 一般只读或间接使用。按用途分组列出。

### 成绩与统计

- `RKSManager`：`Instance` / `SlotCount` / `MaxSingleScore`；`RecordClear(segmentTimes[,totalTime])` / `GetLongTermRKS` / `GetShortTermRKS` / `GetBestRKS` / `GetPeakRKS` / `GetDisplayRKS` / `GetClearCount` / `GetRankedRecords` / `ClearAllRecords` / `InitializeUI(root)`。成绩记录与 RKS 计算。
- `RKSWhitelistManager`：`BlockWinOnFail` / `RequireOfficialMap` / `IsClean / FailReason / ViolatingMods / LastRunVerified`；`IsWhitelisted(name)` / `EvaluateMods(out reason, out violating)` / `EvaluateRun(...)` / `GetCurrentRunKey()` / `Refresh()` / `DescribeState()`。计成绩白名单判定；`ToolNeutral`（如"存档"）只在 `GetCurrentRunKey()` 排除，回档局不计成绩。
- `PlayStatisticsManager`：`Instance`；`GetTotalClearCount` / `GetTodayClearCount` / `GetTotalPlayTime` / `GetTodayPlayTime` / `GetTotalRestartCount` / `GetTodayRestartCount` / `GetDailyPlayCounts` / `RebuildHeatMap` / `RegisterGameStart` / `FormatTimeSpan`。通关/重开/时长统计与热力图。

### 设置与页面

- `MGCSettingManager`（设置页）：`Initialize(panelObj)` / `RefreshListItemColors()` / `ResetToDefaultNickname()` / `ApplyRemoteUI()` / `StartRemoteUIRoutine()`。
- `GameSettingManager`（游戏设置页）：`MouseSensitivitySlider` / `SubtitlesEnabled`；`Initialize(panel)` / `ToggleSubtitles()` / `InstallScreenModeHook()` / `ReapplySavedUnlock()` / `CaptureNativeSize()`。
- `SelectPanelManager`（左侧分类列表）：`Initialize(mainPanel)` / `AddButton(name, active, icon)` / `RegisterPanel(button, panel, active, icon)` / `SetButtonActive` / `SetButtonAction` / `SetButtonIcon` / `GetAllButtonNames` / `RemoveButton` / `ApplyTheme`。**设置页「存储」按钮就是这里加的**（跟通用平级，不是通用页里的按钮）。
- `TopPanelManager`（顶栏）：`Initialize()` / `AddButton(name,label,icon,action)` / `RemoveButton` / `SetIcon` / `SetLabel` / `PollClicks` / `Reset`。
- `ModUIManager` / `ModpackUIManager`：mod 列表与整合包按钮。`ModUIManager.EnsureBindingsAndRefresh(force)` 是列表刷新统一入口；判空数 `_ListItem` 行不是 childCount（恒有 Example+2 管理按钮=3）。
- `MapUIManager`：`RefreshCurrentMap()` / `SetMapPanelSetting(root)` / `Initialize(mapManager)`；进地图页触发启用包解压。
- `HomePanelManager` / `AboutPageManager` / `AnnouncementManager` / `CommunityManager`：主页海报 / 关于页 / 公告页 / 社区页。`AnnouncementManager` 底板不透明 + 0.3s 主题 ticker；`CommunityManager` 已下载只用文字不刷蓝底。`CommunityManager.Channel.Rank` 走**原生 UGUI 榜单**（`RankPanelManager`），不再开系统浏览器；老 bundle 无面板时回退 `RankUrl`。
- `RankPanelManager`（社区页「排行榜」原生榜单）：`Initialize(parent, runner)` / `Show()` / `Hide()` / `IsReady`；`DataUrl` / `WebUrl`。纯代码搭 UGUI（无 WebView），从 `DataUrl` 拉 `data.json` 缓存在 `<ActiveRoot>/Cache/ranking_data.json`；复刻网页的展平→平台归一→屏蔽特殊版本→按玩家取最好→按时间排序；平台药丸（全部/PC/安卓/iOS/移动端）、排序轮转（时间↑↓/日期↑↓）、刷新；只渲染前 100 行（低内存设备保护）。关联：`CommunityManager.Select(Channel.Rank)` 调 `Show()`，切回资源页调 `Hide()`；`ApplyTheme()` 由社区页主题重刷转发。详见 [08 方法详解](08-方法功能详解.md#十二社区排行榜rankpanelmanager)。

### 系统服务

- `AutoUpdateManager` / `AutoUpdateHost`：`IsOutdated(kind, packName, localVersion)` / `Boot()` / `WhenReady(cb)` / `SetEnabled(on)` / `Enabled` / `CheckCommunityUpdates()`。`Boot()` 必须先于 `UIInitializer.Initialize()`；版本门禁对比本频道 index pin，后台更新同时覆盖已安装的社区包（启动最多等社区列表 12 秒、等下载落盘 120 秒）。
- `SaveGameGuard`：`Tick()` / `Flush()`——saviour 存档双重 URL 编码修复（自动生效）。
- `DpiManager`：`MinDpi / MaxDpi / CustomDpi / HasOverride / OriginalDpi / DisplayValue`；`DpiToDisplay` / `DisplayToDpi` / `SetCustomDisplay` / `SetCustomDpi` / `RestoreOriginal`。
- `PauseButtonManager`：`HideOnRewardScreen` / `ForceHide`；`ToggleMenu()` / `OnPointerDown/Up/Exit`。
- `AvatarManager`：`LoadLocalAvatarSprite(path)` / `LoadLocalAvatarSpriteCached` / `BuildApkAssetUrl` / `StartAvatarInit`。
- `DebugPanelManager` / `DiagnosticsRecorder`：调试面板 / 问题复现记录器（见下）。

### Diagnostics 子命名空间

`MGC.Managers.Diagnostics.*`——问题复现与导出：

| 类型 | 用途 |
|---|---|
| `DiagnosticsRecorder` | `Install()` / `SetEnabled(on)` / `Tick()` / `Watch(go)` / `CaptureLog` / `NoteAnnouncement` / `NoteModAction` / `NoteConfigChange` / `NoteSaveLoad`；`LastExportPath / Enabled / BufferedCount` |
| `DiagEventRing` | 环形事件缓冲，类型常量 `TypeInput/Click/UiChange/Scene/Mod/Announce/Config/Error/Perf/Stall/Lifecycle/Menu/HotUpdate/SaveLoad` |
| `DiagLogRing` | 环形日志：`SlotCount=2000 / CategoryChars=24 / TextChars=200 / WindowSeconds=60`；`Append` / `AppendTail` / `AppendWindow` |
| `ReportZipper` | `Pack(zipPath, entries, out error)` / `ListEntries(zipPath)` |
| `SystemProbe` | `AccessibilityServices()` / `AccessibilityEnabled()` |

---

## 服务与工具

> 命名空间 `MGC.Services` + `MGC.Utils` + `MGC.Structure`。

### ConfigService

站点配置读取（`MGC.Services.ConfigService`）：`Get(category, owner, key, def)` / `Set(...)` / `Has` / `Delete` / `Keys(owner)` / `FlushAll()`，四类型重载（string/int/float/bool）。`ConfigCategory` 是分类枚举。远程 UI / 面板图 / 公告等配置都从这里读。

### AssetBundleLoader

AB 资源包加载——框架 UI 预制体的入口（详见 [05-AB资源包](05-AB资源包.md)）：

| 方法 | 用途 |
|---|---|
| `LoadFromStreamingAssets(name)` | 按包名加载 AB（热更优先、APK 兜底） |
| `LoadGameObjectFromStreamingAssets(name, asset)` | 取预制体 + 实例化 + 自动 `ShellBinder.Bind` |
| `LoadAssetFromStreamingAssets<T>(name, asset)` | 取任意 UnityEngine.Object |
| `LoadFromFile(path)` / `LoadGameObjectFromFile(path, asset)` | 从绝对路径加载（地图包常用） |
| `UnloadBundle(name[,unloadLoadedObjects])` / `ClearAll()` | 卸载缓存 |

### IconLoader / ImageCache

- `IconLoader`：图标资源。`DEFAULT_ICON_PATH=Icons`；`LoadSprite(name[,subPath])` / `LoadSpriteTinted(name, tint[,subPath])` / `LoadTexture2D` / `Exists` / `Preload` / `PreloadBatch` / `ClearCache` / `GetLastLoaded` / `GetCacheStats`。
- `ImageCache`：图片缓存目录 `ImageCacheDir`。

### GoldPotFix

**金罐修复**（`MGC.Services.GoldPotFix`）——游戏里金罐相关状态的自动修正。只有两个 API：

```csharp
IEnumerator Watch()   // 框架协程：持续监视并在需要时修复
bool EnsureGold()     // 立即执行一次修复，返回是否做了修正
```

框架自动挂 `Watch()`，mod 一般不用管；若你在自定义地图/存档里遇到金罐状态异常，可主动调 `EnsureGold()`。**注意**：它是"修正游戏状态"，与成绩/存档可能相关，别在计时关键路径频繁调用。

### IServices

泛型服务定位器 + 事件总线：`Register<TService>()` / `Unregister<TService>()` / `Get<TService>()` / `TryGet<TService>(out)`；`Subscribe<TEvent>(handler)` / `Unsubscribe<TEvent>` / `Publish<TEvent>(data)` / `SubscriberCount<TEvent>()`；`UnsubscribedEventCounts`。框架内部服务解耦用。

### MemoryCacheManager

通用内存缓存（MonoBehaviour）：`Instance`；`Set<T>(key, value[, expiration])` / `Get<T>(key)` / `Contains` / `Remove` / `Clear([disposeResources])` / `GetStats()` / `CleanupExpired()`。带过期时间与资源释放。

### Utils 工具

`MGC.Utils.*`——按用途分组：

| 类别 | 类型 | 用途 |
|---|---|---|
| 设备 | `DeviceChannel` | `Id / ShortId / Model / Name / DisplayName`；`MatchKeys()` / `Hook()` / `EscapeRichText` |
| 设备 | `DeviceIdentifier` | `GetDeviceId()` / `DeriveKey()`——加密分发的设备指纹与密钥派生 |
| JSON | `JsonHelper` / `MiniJson` | `Parse` / `AsDict` / `AsList` / `GetStr/GetNum/GetBool`（Unity 2017 JsonUtility 丢嵌套数组，故手写） |
| 网络 | `HttpUtil` | `Exists` / `GetBytes` / `GetText` / `GetTexture` / `GetAssetBundle` / `FetchBytes/Text/Texture`（协程版） |
| 下载 | `HttpFileDownloader` / `ResumableDownload` / `SocketDownloader` / `StreamDownloadHandler` | 断点续传（`Run(urls, part, final, size, sha256, progress, cancel, done)`）、socket 下载、流式落盘 |
| 清单 | `IndexFile` / `IndexFileCache` | `Parse(json)` / `GetAsset(name)` / `PickAsset(name)` / `AssetUrl(name)` / `ArtifactUrl(id, version)` |
| 压缩 | `ZipHelper` | `ExtractToDirectory` / `ExtractToMemory` / `ExtractEntryToMemory` / `ComputeContentFingerprint(zipPath)`（地图包内容指纹） |
| 纹理 | `TextureUtil` | `Decode` / `FromFile` / `ToSprite` / `DecodeSprite` / `SpriteFromFile` |
| 文本 | `AnnounceMentTextLoader` | `Load(file[,subPath])` / `Preload` / `FormatText` / `Exists` / `ClearCache` |
| 诊断 | `PerfProbe` / `ObjectTracer` / `ObjectTracerMono` | 逐 mod 堆分配探针；对象创建/销毁追踪（`Watch` / `WatchChildren` / `FindByPath`） |
| 布局 | `UiHelper` | UI 辅助（空壳，保留兼容） |

### Structure

`MGC.Structure.ModpackSaveState`——整合包存档状态（地图传送点用）：`hingePos / hingeVel / sliderPos / sliderVel / camPos / playerPos / playerRot / rbLinearVelocities[] / rbAngularVelocities[] / rbPositions[] / rbAngles[]`。`IMap.Teleportsavestates[]` 就是它。

---

## 附录 A：完整类型签名索引

> 由 Mono.Cecil 从 `MGCModpack.dll` 反射导出，覆盖全部公开类型。
> 记号：`FIELD`/`PROP`/`METHOD` 后为可见性 + 类型 + 名 + 参数；`ENUM` 为枚举值。
> 注：公开类型数量随版本增删，以当前 DLL 反射结果为准；内部类型与编译器生成类型不列出。


ASSEMBLY: MGCModpack 0.0.0.0
SOURCE: 01_源码/程序集/MGCModpack.dll
TYPES: 170
### MGC.DebugLogger [public abstract class] base=object

```text
  FIELD public static string GeneralCategory = General
  FIELD public static int DefaultCapacity = 5000
  FIELD public static int MinCapacity = 100
  FIELD public static int CapacityCeiling = 200000
  FIELD public static bool CaptureCaller
  FIELD public static bool EchoToUnityConsole
  FIELD public static bool LogFromBackgroundThreads
  FIELD public static float DedupeWindowSeconds
  FIELD public static int MaxPerCategoryPerSecond
  FIELD public static float RateWindowSeconds
  FIELD public static int MaxPerSecond
  FIELD public static string LogDirectory
  FIELD public static bool LastSessionCrashed
  FIELD public static string LastCrashLogPath
  FIELD public static int AutoFlushEveryEntries
  FIELD public static float AutoFlushIntervalSeconds
  PROP public bool SessionReady {get}
  PROP public int Count {get}
  PROP public long NextIndex {get}
  PROP public int Capacity {get}
  PROP public int MainThreadId {get}
  PROP public bool IsMainThread {get}
  PROP public int MinEnabledLevel {get}
  PROP public long WarnErrorCount {get}
  PROP public float ElapsedSeconds {get}
  PROP public string SessionLogPath {get}
  PROP public int SuppressedCount {get}
  PROP public long RateLimitedCount {get}
  METHOD public static void Log(string msg)
  METHOD public static void SetCapacity(int cap)
  METHOD public static void Log(LogLevel lv, string msg)
  METHOD public static void Log(string category, string msg)
  METHOD public static void Log(LogLevel lv, string category, string msg)
  METHOD public static void LogStack(string msg, string stack)
  METHOD public static void LogStack(LogLevel lv, string msg, string stack)
  METHOD public static void LogStack(string category, string msg, string stack)
  METHOD public static void LogStack(LogLevel lv, string category, string msg, string stack)
  METHOD public static LogEntry GetAt(int i)
  METHOD public static void Clear()
  METHOD public static string SaveToString()
  METHOD public static bool SaveToFile(string path)
  METHOD public static string FormatTime(float t)
  METHOD public static void Init()
  METHOD public static void SetLevelEnabled(LogLevel lv, bool enabled)
  METHOD public static bool IsLevelEnabled(LogLevel lv)
  METHOD public static void SetRateLimit(int perCategoryPerSecond, int totalPerSecond)
  METHOD public static void LogException(Exception e)
  METHOD public static void LogException(string category, Exception e)
  METHOD public static void LogException(string category, string msg, Exception e)
  METHOD public static void LogWarning(string category, string msg)
  METHOD public static void LogError(string category, string msg)
  METHOD public static void LogBulk(LogLevel lv, string category, string[] messages)
  METHOD public static void Tick()
  METHOD public static LogEntry[] Snapshot()
  METHOD public static LogEntry[] Snapshot(LogEntry[] reuse)
  METHOD public static void SnapshotInto(List<LogEntry> dest)
  METHOD public static string FormatEntry(LogEntry e)
  METHOD public static string SaveToCompactString()
  METHOD public static bool SaveToFileAsync(string path)
  METHOD public static void BeginSession(string logDir)
  METHOD public static void FlushTick()
  METHOD public static void FlushNow()
  METHOD public static void EndSession()
```

### MGC.LogLevel [public enum] base=Enum

```text
  ENUM Debug = 0
  ENUM Info = 1
  ENUM Warn = 2
  ENUM Error = 3
```

### MGC.MGCConfig [public abstract class] base=object

```text
  FIELD public static readonly string Name
  FIELD public static string Version
  FIELD public static readonly string Author
  FIELD public static string VersionType
  FIELD public static string PanelImageName
  FIELD public static string PanelColor
  FIELD public static double PanelAlpha
  FIELD public static bool PanelPreserveAspect
  FIELD public static string AboutIconName
  PROP public string DisplayVersion {get}
  PROP public string[] RKSWhitelistMods {get}
  PROP public string[] RKSNeutralMods {get}
  PROP public string ServerConfigPath {get}
  PROP public string ServerMainPanelPath {get}
  PROP public string ServerRksPath {get}
```

### MGC.MGCInitializer [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.MGCSelfTestRunner [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.MGCState [public abstract class] base=object

```text
  FIELD public static bool IsRightHanded
```

### MGC.MGCStorage [public abstract class] base=object

```text
  FIELD public static bool ModWriteGuard
  FIELD public static bool ModWriteGuardReject
  FIELD public static int OutOfScopeCount
  FIELD public static string LastOutOfScopePath
  PROP public string Root {get}
  PROP public bool PublicRootFallback {get}
  PROP public string ActiveRoot {get}
  PROP public string PublicRoot {get}
  PROP public bool UsePublicStorage {get}
  PROP public string[] DataScanRoots {get}
  PROP public string ModsDir {get}
  PROP public string MapsDir {get}
  PROP public string SharedDir {get}
  PROP public string MGCModpackDir {get}
  PROP public string RecordDataDir {get}
  PROP public string ScreenshotsDir {get}
  PROP public string CurrentModScope {get}
  METHOD public static void SetUsePublicStorage(bool publicMode)
  METHOD public static string FindDataFile(string subDir, string fileName)
  METHOD public static void WriteAllTextAtomic(string path, string text, Encoding encoding)
  METHOD public static void EnsureDirs()
  METHOD public static string GetModDir(string modName)
  METHOD public static string GetMapDir(string mapName)
  METHOD public static string ModDir(string modName)
  METHOD public static string ModPath(string modName, string fileName)
  METHOD public static string ModReadText(string modName, string fileName)
  METHOD public static bool ModWriteTextAtomic(string modName, string fileName, string text)
  METHOD public static bool ModWriteTextAtomic(string modName, string fileName, string text, Encoding encoding)
  METHOD public static bool ModAppendText(string modName, string fileName, string text)
  METHOD public static void EnterModScope(string modName)
  METHOD public static void LeaveModScope()
  METHOD public static bool CheckOutOfScope(string path)
  METHOD public static void AuditOutOfScope()
  METHOD public static void InstallBridgeCompat()
```

### MGC.XmlDiag [internal abstract class] base=object

```text
```

### MGC.Hooks.FastReflect [public abstract class] base=object

```text
  PROP public int CacheHits {get}
  PROP public int CacheMisses {get}
  PROP public int BindFailures {get}
  METHOD public static MethodInfo FindMethod(object target, string name, int argCount)
  METHOD public static MethodInfo FindMethod(Type type, string name, int argCount)
  METHOD public static bool HasMethod(object target, string name, int argCount)
  METHOD public static object Invoke(object target, string name, object[] args)
  METHOD public static T Invoke(object target, string name, object[] args)
  METHOD public static void Call(object target, string name)
  METHOD public static TDelegate Bind(object target, string method)
  METHOD public static TDelegate BindStatic(Type type, string method)
  METHOD public static string LastBindError(object target, Type delegateType, string method)
  METHOD public static FieldInfo FindField(object target, string name)
  METHOD public static FieldInfo FindField(Type type, string name)
  METHOD public static object GetField(object target, string name)
  METHOD public static T GetField(object target, string name)
  METHOD public static bool SetField(object target, string name, object value)
  METHOD public static string Describe(object target)
  METHOD public static void DumpStats()
  METHOD public static void Clear()
```

### MGC.Hooks.GameHookBridge [public abstract class] base=object

```text
  PROP public int ForwardCount {get}
  METHOD public static void Install()
  METHOD public static void Uninstall()
  METHOD public static void Emit(string site, object target, object payload, float f1, float f2, float f3, int i1, bool b1)
```

### MGC.Hooks.HookBus [public abstract class] base=object

```text
  PROP public bool Any {get}
  PROP public int FireCount {get}
  PROP public int HandlerCallCount {get}
  PROP public int ThrowCount {get}
  PROP public bool ValueSocketInstalled {get}
  METHOD public static int FireCountOf(string site)
  METHOD public static void On(string site, HookHandler handler)
  METHOD public static void Off(string site, HookHandler handler)
  METHOD public static void OffAll(string site)
  METHOD public static void Clear()
  METHOD public static int Count(string site)
  METHOD public static bool Has(string site)
  METHOD public static string[] Sites()
  METHOD public static void Fire(string site, object target, object o1, float f1, float f2, float f3, int i1, bool b1)
  METHOD public static void Fire(string site, object target, object o1, float f1, float f2, float f3, int i1, bool b1, int flags)
  METHOD public static void FireSnapshot(string site, object target, object o1, float f1, float f2, float f3, int i1, bool b1)
  METHOD public static HookContext FireContext(HookContext ctx)
  METHOD public static bool FireAndRead(string site, object target, object o1, float f1, float f2, float f3, int i1, bool b1)
  METHOD public static void InstallIntoSocket()
  METHOD public static void UninstallFromSocket()
  METHOD public static bool Sink(string site, object target)
  METHOD public static bool SinkValue(string site, object target, float& f1, float& f2, float& f3)
  METHOD public static void DumpStats()
  METHOD public static void ReportUnfired()
```

### MGC.Hooks.HookContext [public struct] base=ValueType

```text
  FIELD public object Target
  FIELD public object O1
  FIELD public float F1
  FIELD public float F2
  FIELD public float F3
  FIELD public int I1
  FIELD public bool B1
  FIELD public string S1
  FIELD public bool Handled
  FIELD public string Site
  FIELD public int Frame
  FIELD public int Flags
```

### MGC.Hooks.HookHandler [public sealed class] base=MulticastDelegate

```text
  METHOD public void .ctor(object object, IntPtr method)
  METHOD public virtual void Invoke(HookContext& ctx)
  METHOD public virtual IAsyncResult BeginInvoke(HookContext& ctx, AsyncCallback callback, object object)
  METHOD public virtual void EndInvoke(HookContext& ctx, IAsyncResult result)
```

### MGC.Hooks.HookSites [public abstract class] base=object

```text
  FIELD public static string PoseOpening = pose.opening
  FIELD public static string GravityWin = gravity.win
  FIELD public static string PlayerCursor = player.cursor
  FIELD public static string PlayerTouch = player.touch
  FIELD public static string PlayerHinge = player.hinge
  FIELD public static string WinCheck = win.check
  FIELD public static string WinDone = win.done
  FIELD public static string MenuToggled = menu.toggled
  FIELD public static string SubtitlesToggle = subtitles.toggle
  FIELD public static string ModpacksChanged = modpacks.changed
  FIELD public static string RewardBadgeShow = reward.badge
  FIELD public static string RewardBestTime = reward.besttime
  FIELD public static string ScreenMode = screen.mode
  FIELD public static string MGCReady = mgc.ready
  FIELD public static string MapLoaded = map.loaded
  FIELD public static string ModLoaded = mod.loaded
```

### MGC.Logging.DebugLogView [public class] base=MonoBehaviour

```text
  FIELD public ScrollRect scrollRect
  FIELD public RectTransform contentRoot
  FIELD public float itemHeight
  FIELD public int bufferRows
  FIELD public int fontSize
  FIELD public string fontResourceName
  FIELD public Color rowBgEven
  FIELD public Color rowBgOdd
  FIELD public Color timeColor
  FIELD public Color frameColor
  FIELD public Color stackColor
  FIELD public int stackMaxLines
  FIELD public int FilterMinLevel
  FIELD public string SearchText
  FIELD public float rebuildDebounce
  FIELD public bool followTail
  FIELD public bool highlightSearch
  FIELD public bool ShowThreadId
  FIELD public Color messageColor
  FIELD public Color highlightColor
  METHOD public void MarkDirty()
  METHOD public void SetMinLevel(int lv)
  METHOD public void SetSearch(string txt)
  METHOD public void SetCategoryEnabled(string name, bool enabled)
  METHOD public bool IsCategoryEnabled(string name)
  METHOD public void .ctor()
```

### MGC.Logging.LogCategoryInfo [public class] base=object

```text
  FIELD public string Name
  FIELD public Color Color
  FIELD public bool Enabled
  METHOD public void .ctor()
```

### MGC.Logging.LogEntry [public class] base=object

```text
  FIELD public long Index
  FIELD public float Time
  FIELD public int Frame
  FIELD public LogLevel Level
  FIELD public string Category
  FIELD public string Message
  FIELD public string StackTrace
  FIELD public long TimestampTicks
  FIELD public int ThreadId
  FIELD public string Caller
  FIELD public bool MainThread
  PROP public bool HasStack {get}
  PROP public bool HasCaller {get}
  PROP public DateTime WallClock {get}
  PROP public string WallClockShort {get}
  METHOD public void .ctor()
```

### MGC.Logging.LogRegistry [public abstract class] base=object

```text
  FIELD public static int MaxCategories = 128
  FIELD public static string DefaultCategory = General
  FIELD public static string MainThreadLabel = M
  PROP public List<LogCategoryInfo> AllCategories {get}
  PROP public int CategoryCount {get}
  METHOD public static void SetLevelName(LogLevel lv, string name)
  METHOD public static void SetLevelColor(LogLevel lv, Color color)
  METHOD public static string GetLevelName(LogLevel lv)
  METHOD public static Color GetLevelColor(LogLevel lv)
  METHOD public static LogCategoryInfo RegisterCategory(string name, Color color, bool enabled=True)
  METHOD public static LogCategoryInfo RegisterCategory(string name)
  METHOD public static LogCategoryInfo GetOrRegister(string name)
  METHOD public static Color GetCategoryColor(string name)
  METHOD public static bool IsCategoryEnabled(string name)
  METHOD public static void SetCategoryEnabled(string name, bool enabled)
  METHOD public static string ToHex(Color c)
  METHOD public static void EnableAllCategories()
  METHOD public static string ThreadLabel(LogEntry e)
```

### MGC.Logging.UnityLogHook [public abstract class] base=object

```text
  FIELD public static string CategoryLog = Unity
  FIELD public static string CategoryException = Unity/Exception
  FIELD public static string CategoryAssert = Unity/Assert
  FIELD public static bool CaptureStackTrace
  FIELD public static bool SuppressMGCConsoleDuplicates
  PROP public bool IsInstalled {get}
  PROP public int CapturedCount {get}
  METHOD public static void Install()
  METHOD public static void Uninstall()
```

### MGC.Managers.AboutPageManager [public abstract class] base=object

```text
  METHOD public static void DumpAboutTexts()
```

### MGC.Managers.AnnouncementManager [public abstract class] base=object

```text
  PROP public string PopupStatePath {get}
  PROP public string AnnouncementCachePath {get}
  METHOD public static void SelectAnnouncementCategory(int catIndex)
  METHOD public static void EnsureAnnouncementReady()
  METHOD public static void ToggleAnnouncementPanel()
```

### MGC.Managers.AutoUpdateHost [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.Managers.AutoUpdateManager [public abstract class] base=object

```text
  PROP public bool Enabled {get}
  METHOD public static bool IsOutdated(string kind, string packName, string localVersion)
  METHOD public static void Boot()
  METHOD public static void WhenReady(Action callback)
  METHOD public static void SetEnabled(bool on)
  METHOD public static int CheckCommunityUpdates()
```

### MGC.Managers.AvatarManager [public abstract class] base=object

```text
  METHOD public static Sprite LoadLocalAvatarSprite(string path)
  METHOD public static Sprite LoadLocalAvatarSpriteCached(string path)
  METHOD public static string BuildApkAssetUrl(string subPath, string fileName)
  METHOD public static void StartAvatarInit()
```

### MGC.Managers.CommunityManager [public class] base=MonoBehaviour

```text
  FIELD public static string TabName = 社区/资源
  FIELD public static CommunityManager Instance
  FIELD public static string RankUrl = https://awinhimop.github.io/CGOIRankList/index.html
  PROP public bool IsReady {get}
  METHOD public static bool Initialize(GameObject root)
  METHOD public static void Select(Channel channel)
  METHOD public static void Refresh()
  METHOD public void .ctor()
```

### MGC.Managers.DebugPanelManager [public class] base=MonoBehaviour

```text
  FIELD public static DebugPanelManager Instance
  FIELD public string contentPath
  FIELD public string fontResourceName
  FIELD public string logScrollName
  FIELD public float leftRatio
  FIELD public float spacing
  FIELD public float searchBarHeight
  FIELD public float titleHeight
  FIELD public string[] actionButtons
  FIELD public float scrollbarWidth
  FIELD public float scrollbarSpacing
  FIELD public Color scrollbarBgColor
  FIELD public Color scrollbarHandleColor
  FIELD public float buttonHeight
  FIELD public int buttonMaxFontSize
  FIELD public int buttonMinFontSize
  FIELD public float toggleHeight
  FIELD public int toggleMaxFontSize
  FIELD public int toggleMinFontSize
  FIELD public bool useRoundedSprite
  FIELD public Color logPanelColor
  FIELD public bool showSearchBackground
  PROP public DebugLogView LogView {get}
  METHOD public static void Initialize(GameObject panel)
  METHOD public void RefreshCategoryPanel()
  METHOD public static void ManualRefresh()
  METHOD public static void OnCloudRecheckClicked()
  METHOD public void .ctor()
```

### MGC.Managers.DiagnosticsRecorder [public abstract class] base=object

```text
  FIELD public static string LastExportPath
  PROP public bool Enabled {get}
  PROP public int BufferedCount {get}
  PROP public string ReportFormat {get/set}
  METHOD public static void Install()
  METHOD public static void SetEnabled(bool on)
  METHOD public static void Tick()
  METHOD public static void Watch(GameObject go)
  METHOD public static void RebuildWatchList()
  METHOD public static void CaptureLog(LogLevel level, string category, string text)
  METHOD public static void NoteAnnouncement(string state)
  METHOD public static void NoteModAction(string verb, string modName, string detail)
  METHOD public static void NoteConfigChange(string category, string owner, string key, string oldValue, string newValue)
  METHOD public static void NoteSaveLoad(string action, string detail)
  METHOD public static void NoteHotUpdate(string stage, string detail)
  METHOD public static void NoteScript(string module, string detail)
  METHOD public static void NoteLifecycle(string text)
  METHOD public static string Export()
  METHOD public static string AutoExportCrashReport()
```

### MGC.Managers.DpiManager [public abstract class] base=object

```text
  FIELD public static float MaxDisplayValue = 100000
  PROP public float MinDpi {get}
  PROP public float MaxDpi {get}
  PROP public float CustomDpi {get}
  PROP public bool HasOverride {get}
  PROP public float OriginalDpi {get}
  PROP public float OriginalDisplay {get}
  PROP public float DisplayValue {get}
  PROP public float CurrentDisplay {get}
  METHOD public static float DpiToDisplay(float dpi)
  METHOD public static float DisplayToDpi(float display)
  METHOD public static void SetCustomDisplay(float display)
  METHOD public static void SetCustomDpi(float dpi)
  METHOD public static void RestoreOriginal()
  METHOD public static void Apply()
  METHOD public static void Install()
  METHOD public static void Uninstall()
```

### MGC.Managers.GameSettingManager [public class] base=MonoBehaviour

```text
  PROP public Slider MouseSensitivitySlider {get}
  PROP public bool SubtitlesEnabled {get}
  METHOD public static void CaptureNativeSize()
  METHOD public static void ReapplySavedUnlock()
  METHOD public static void InstallScreenModeHook()
  METHOD public static IEnumerator BootUnlockApply(MonoBehaviour runner)
  METHOD public static void Initialize(GameObject panelObject)
  METHOD public static void ToggleSubtitles()
  METHOD public void .ctor()
```

### MGC.Managers.HomePanelManager [public abstract class] base=object

```text
  METHOD public static void ApplyHomePanelEarly()
```

### MGC.Managers.MapUIManager [public class] base=MonoBehaviour

```text
  PROP public MapUIManager Instance {get}
  METHOD public static void ClearThumbnailCache()
  METHOD public static void RefreshCurrentMap()
  METHOD public static void SetMapPanelSetting(GameObject mapPanelRootObj)
  METHOD public static void Initialize(MapManager manager)
  METHOD public static void RefreshCurrentViewIfMapPageVisible(string why)
  METHOD public void .ctor()
```

### MGC.Managers.MGCSettingManager [public abstract class] base=object

```text
  METHOD public static void Initialize(GameObject panelObj)
  METHOD public static void RefreshShortcutPageIfActive()
  METHOD public static void RefreshListItemColors()
  METHOD public static void ResetToDefaultNickname()
  METHOD public static void ApplyRemoteUI()
  METHOD public static void StartRemoteUIRoutine()
```

### MGC.Managers.ModpackUIManager [public class] base=MonoBehaviour

```text
  PROP public ModpackUIManager Instance {get/set}
  METHOD public void CreateModPanelButtons(Transform modListContent)
  METHOD public void .ctor()
```

### MGC.Managers.ModUIManager [public class] base=MonoBehaviour

```text
  PROP public GameObject InputFieldPrefab {get}
  PROP public GameObject TogglePrefab {get}
  PROP public GameObject ButtonPrefab {get}
  PROP public GameObject ContentTextPrefab {get}
  PROP public GameObject LabelContentPrefab {get}
  PROP public GameObject ValueContentVerticalPrefab {get}
  PROP public GameObject ValueContentHorizontalPrefab {get}
  PROP public Color HighlightColor {get}
  PROP public Color DefaultBgColor {get}
  METHOD public static void Initialize(ModManager manager)
  METHOD public static void SetModPanelSetting(GameObject modPanelRoot)
  METHOD public static Transform GetSettingsContent()
  METHOD public static void ClearSettingsForExternal()
  METHOD public static void RefreshModList()
  METHOD public static void EnsureBindingsAndRefresh(bool force)
  METHOD public static void EnsureTicker()
  METHOD public void .ctor()
```

### MGC.Managers.PauseButtonManager [public class] base=MonoBehaviour

```text
  implements: IPointerDownHandler, IEventSystemHandler, IPointerUpHandler
  FIELD public static bool HideOnRewardScreen
  FIELD public static bool ForceHide
  METHOD public virtual void OnPointerDown(PointerEventData eventData)
  METHOD public virtual void OnPointerUp(PointerEventData eventData)
  METHOD public void OnPointerExit(PointerEventData eventData)
  METHOD public void ToggleMenu()
  METHOD public void .ctor()
```

### MGC.Managers.PlayStatisticsManager [public class] base=MonoBehaviour

```text
  PROP public PlayStatisticsManager Instance {get}
  METHOD public void Initialize(Transform mainPanelTransform)
  METHOD public void RebuildHeatMap()
  METHOD public void RefreshAllDisplay()
  METHOD public string FormatTimeSpan(double seconds)
  METHOD public int GetTotalClearCount()
  METHOD public int GetTodayClearCount()
  METHOD public int[] GetDailyPlayCounts()
  METHOD public void .ctor()
  METHOD public float GetTotalPlayTime()
  METHOD public float GetTodayPlayTime()
  METHOD public int GetTotalRestartCount()
  METHOD public int GetTodayRestartCount()
  METHOD public void RegisterGameStart()
  METHOD public void BuildLeaderboard(MonoBehaviour host)
```

### MGC.Managers.RankPanelManager [public abstract class] base=object

```text
  FIELD public static string DataUrl = https://awinhimop.github.io/CGOIRankList/data.json
  FIELD public static string WebUrl = https://awinhimop.github.io/CGOIRankList/index.html
  PROP public bool IsReady {get}
  METHOD public static bool Initialize(GameObject parent, MonoBehaviour runner)
  METHOD public static void Show()
  METHOD public static void Hide()
```

### MGC.Managers.RKSManager [public class] base=MonoBehaviour

```text
  FIELD public static Text rksText
  FIELD public static string rksPrefixText
  PROP public RKSManager Instance {get}
  PROP public int SlotCount {get}
  PROP public float MaxSingleScore {get}
  PROP public float MaxSlotContribution {get}
  METHOD public void RecordClear(float[] segmentTimes)
  METHOD public void RecordClear(float[] segmentTimes, float totalTime)
  METHOD public float GetLongTermRKS()
  METHOD public float GetShortTermRKS()
  METHOD public int GetClearCount()
  METHOD public ClearRecordData GetRecordAtRank(int rank)
  METHOD public List<ClearRecordData> GetRankedRecords()
  METHOD public float GetBestRKS()
  METHOD public float GetWorstRKS()
  METHOD public void ClearAllRecords()
  METHOD public string GetRecordsDebugInfo()
  METHOD public static void InitializeUI(GameObject userInfoPanelRoot)
  METHOD public void UpdateRKSDisplay(string rksValue)
  METHOD public float GetPeakRKS()
  METHOD public float GetDisplayRKS()
  METHOD public static void SelfTest()
  METHOD public void .ctor()
```

### MGC.Managers.RKSWhitelistManager [public class] base=MonoBehaviour

```text
  FIELD public static bool BlockWinOnFail
  FIELD public static bool RequireOfficialMap
  PROP public RKSWhitelistManager Instance {get}
  PROP public bool IsClean {get/set}
  PROP public string FailReason {get/set}
  PROP public List<string> ViolatingMods {get/set}
  PROP public bool LastRunVerified {get/set}
  PROP public string LastRunFailReason {get/set}
  PROP public int LastVerdictFrame {get/set}
  METHOD public static void EnsureCreated()
  METHOD public static bool IsWhitelisted(string modName)
  METHOD public static bool EvaluateMods(string& reason, List<string>& violating)
  METHOD public static bool EvaluateRun(string& reason, List<string>& violating)
  METHOD public static void Refresh()
  METHOD public static string DescribeState()
  METHOD public static string GetCurrentRunKey()
  METHOD public void .ctor()
```

### MGC.Managers.SaveGameGuard [public abstract class] base=object

```text
  METHOD public static void Tick()
  METHOD public static void Flush()
```

### MGC.Managers.SelectPanelManager [public class] base=MonoBehaviour

```text
  METHOD public static void Initialize(GameObject mainPanelObject)
  METHOD public static void SetButtonActive(string buttonName, bool isActive)
  METHOD public static void ApplyTheme()
  METHOD public static void SetAllButtonsInactive()
  METHOD public static GameObject GetButton(string buttonName)
  METHOD public static void ClearButtons()
  METHOD public static void SetButtonAction(string buttonName, UnityAction action)
  METHOD public static Button GetButtonComponent(string buttonName)
  METHOD public static string[] GetAllButtonNames()
  METHOD public static void RemoveButton(string buttonName)
  METHOD public static bool AddButton(string buttonName, bool defaultActive, Sprite icon=)
  METHOD public static bool SetButtonIcon(string buttonName, Sprite icon)
  METHOD public static Image GetButtonIcon(string buttonName)
  METHOD public static void RegisterPanel(string buttonName, GameObject panelObj, bool defaultActive, Sprite icon=)
  METHOD public static void SwitchPanel(string buttonName)
  METHOD public static GameObject GetCurrentPanel()
  METHOD public void .ctor()
```

### MGC.Managers.ThemeManager [public abstract class] base=object

```text
  PROP public string CurrentThemeName {get/set}
  PROP public ThemeColors Current {get/set}
  PROP public bool IsThemed {get}
  METHOD public static void RegisterTheme(ThemeColors theme)
  METHOD public static List<ThemeColors> GetAllThemes()
  METHOD public static void Initialize()
  METHOD public static void EnsureAnnouncementTicker()
  METHOD public static void ApplyTheme(string themeName, bool save=True)
  METHOD public static void ApplyThemeToMainMenu()
  METHOD public static void ApplyThemeToAnnouncementPanel()
  METHOD public static Color ThemedTextPrimary(Color fallback)
  METHOD public static Color ThemedTextSecondary(Color fallback)
  METHOD public static Color ThemedHighlight(Color fallback)
  METHOD public static Color ThemedCardBg(Color fallback)
  METHOD public static Color ThemedToggleOn(Color fallback)
  METHOD public static Color ThemedToggleOff(Color fallback)
  METHOD public static void ReapplyLightBackgroundTint()
  METHOD public static void ReapplyMainMenuTextColors()
  METHOD public static Color ThemedHomeTextColor(Color themedFallback)
  METHOD public static Color ThemedTextOnBackdrop(Transform textTransform, Color themedFallback)
  METHOD public static void TakeOriginalSnapshot()
```

### MGC.Managers.TopPanelManager [public abstract class] base=object

```text
  PROP public bool IsReady {get}
  METHOD public static bool Initialize()
  METHOD public static GameObject AddButton(string name, string label, Sprite icon, Action action)
  METHOD public static void RemoveButton(string name)
  METHOD public static GameObject GetButton(string name)
  METHOD public static bool SetIcon(string name, Sprite icon)
  METHOD public static bool SetLabel(string name, string label)
  METHOD public static bool PollClicks()
  METHOD public static void Reset()
```

### MGC.Managers.UserInfoManager [public class] base=MonoBehaviour

```text
  FIELD public bool autoLoadOnStart
  FIELD public static GameObject userInfoPanel
  FIELD public static Image userHeadImage
  FIELD public static Text userNameText
  FIELD public static Sprite defaultAvatar
  FIELD public static string DefaultNickname = Player
  PROP public UserInfoManager Instance {get}
  METHOD public void SetAvatar(Sprite avatar)
  METHOD public string GetUserId()
  METHOD public string GetNickname()
  METHOD public string GetAvatarURL()
  METHOD public Sprite GetAvatarSprite()
  METHOD public bool IsInitialized()
  METHOD public void LoadFromPrefs()
  METHOD public void SaveToPrefs()
  METHOD public void ClearPrefs()
  METHOD public void SetNickname(string nickname, bool autoSave=True)
  METHOD public void SetUserId(string userId, bool autoSave=True)
  METHOD public void SetAvatarURL(string url, bool autoSave=True)
  METHOD public bool HasData()
  METHOD public static void SetUserInfoPanelSetting(GameObject userInfoPanelRoot)
  METHOD public void SetAvatarFromURL(string url)
  METHOD public void SetUserInfo(string nickname, string avatarURL=, string userId=)
  METHOD public void StartRemoteUISetup()
  METHOD public void .ctor()
```

### MGC.Managers.Diagnostics.DiagEventRing [public sealed class] base=object

```text
  FIELD public static byte TypeInput = 1
  FIELD public static byte TypeClick = 2
  FIELD public static byte TypeUiChange = 3
  FIELD public static byte TypeScene = 4
  FIELD public static byte TypeMod = 5
  FIELD public static byte TypeAnnounce = 6
  FIELD public static byte TypeConfig = 7
  FIELD public static byte TypeError = 8
  FIELD public static byte TypePerf = 9
  FIELD public static byte TypeStall = 10
  FIELD public static byte TypeLifecycle = 11
  FIELD public static byte TypeMenu = 12
  FIELD public static byte TypeHotUpdate = 13
  FIELD public static byte TypeSaveLoad = 14
  FIELD public static byte TypeScript = 15
  FIELD public static int PayloadChars = 64
  PROP public int Capacity {get}
  PROP public int Count {get}
  METHOD public void .ctor(int capacity)
  METHOD public void Clear()
  METHOD public void Add(int tick, float time, byte type, int num1, int num2, int actionId, string payload)
  METHOD public int CountOf(byte type)
  METHOD public static string TypeName(byte type)
  METHOD public void ForEachInWindow(float from, float to, Action<byte,int,int> visitor)
  METHOD public void AppendEventsInWindow(StringBuilder sb, float from, float to, int maxLines, int& written)
  METHOD public void AppendTimeline(StringBuilder sb, int maxLines)
```

### MGC.Managers.Diagnostics.DiagLogRing [public sealed class] base=object

```text
  FIELD public static int SlotCount = 2000
  FIELD public static int CategoryChars = 24
  FIELD public static int TextChars = 200
  FIELD public static float WindowSeconds = 60
  PROP public int Count {get}
  METHOD public void Clear()
  METHOD public void Append(float time, byte level, int frame, string category, string text)
  METHOD public string CategoryOf(int slot)
  METHOD public string TextOf(int slot)
  METHOD public float TimeOf(int slot)
  METHOD public byte LevelOf(int slot)
  METHOD public int FrameOf(int slot)
  METHOD public int AppendWindow(StringBuilder sb, float from, float to, string prefix)
  METHOD public void AppendTail(StringBuilder sb, int lines)
  METHOD public static string LevelName(byte level)
  METHOD public void .ctor()
```

### MGC.Managers.Diagnostics.ReportZipper [public abstract class] base=object

```text
  FIELD public static Action<string> Log
  METHOD public static int Pack(string zipPath, List<Entry> entries, string& error)
  METHOD public static string[] ListEntries(string zipPath)
```

### MGC.Managers.Diagnostics.SystemProbe [public abstract class] base=object

```text
  FIELD public static string Unknown = (unknown)
  METHOD public static string AccessibilityServices()
  METHOD public static string AccessibilityEnabled()
```

### MGC.Mappack.DefaultMap [public class] base=MapBase

```text
  PROP public string Name {get/set}
  PROP public string Author {get}
  PROP public string Version {get}
  PROP public string Description {get}
  PROP public string ReleaseDate {get}
  PROP public Texture2D Thumbnail {get}
  PROP public string SupportedModpackVersion {get}
  PROP public string CustomConfig {get}
  PROP public string[] Splitsname {get}
  PROP public Rect[] Splitsrule {get}
  PROP public ModpackSaveState[] Teleportsavestates {get}
  METHOD public override void Load()
  METHOD public override void Unload()
  METHOD public void .ctor()
```

### MGC.MapSystem.ExternalMap [public class] base=MapBase

```text
  PROP public string Name {get/set}
  PROP public string Author {get}
  PROP public string Version {get}
  PROP public string Description {get}
  PROP public string ReleaseDate {get}
  PROP public Texture2D Thumbnail {get}
  PROP public string SupportedModpackVersion {get}
  PROP public string CustomConfig {get}
  PROP public string[] Splitsname {get}
  PROP public Rect[] Splitsrule {get}
  PROP public ModpackSaveState[] Teleportsavestates {get}
  METHOD public void .ctor(MapConfig config, string zipPath)
  METHOD public void EnsureExtracted()
  METHOD public string GetExtractedDir()
  METHOD public override void Load()
  METHOD public override void Unload()
```

### MGC.MapSystem.FolderMap [public class] base=MapBase

```text
  PROP public string Name {get/set}
  PROP public string Author {get}
  PROP public string Version {get}
  PROP public string Description {get}
  PROP public string ReleaseDate {get}
  PROP public string SupportedModpackVersion {get}
  PROP public string CustomConfig {get}
  PROP public string[] Splitsname {get}
  PROP public Rect[] Splitsrule {get}
  PROP public ModpackSaveState[] Teleportsavestates {get}
  PROP public Texture2D Thumbnail {get}
  METHOD public void .ctor(string mapName, string mapDir, string scenePath)
  METHOD public override void Load()
  METHOD public override void Unload()
```

### MGC.MapSystem.FolderMapProvider [public abstract class] base=object

```text
  METHOD public static List<IMap> ScanAndRegister(string rootDir)
```

### MGC.MapSystem.IMap [public interface] base=-

```text
  PROP public string Name {get/set}
  PROP public string[] Splitsname {get}
  PROP public Rect[] Splitsrule {get}
  PROP public string Author {get}
  PROP public string Version {get}
  PROP public string Description {get}
  PROP public string ReleaseDate {get}
  PROP public Texture2D Thumbnail {get}
  PROP public string SupportedModpackVersion {get}
  PROP public string CustomConfig {get}
  PROP public bool enabled {get/set}
  PROP public bool willbeenabled {get/set}
  PROP public ModpackSaveState[] Teleportsavestates {get}
  METHOD public virtual abstract void Load()
  METHOD public virtual abstract void update(float deltaTime, float GameTime, GameObject player)
  METHOD public virtual abstract void Unload()
  METHOD public virtual abstract void SaveConfig()
  METHOD public virtual abstract void LoadConfig()
```

### MGC.MapSystem.MapBase [public abstract class] base=object

```text
  implements: IMap, ISegmentProvider
  PROP public string Name {get/set}
  PROP public string Author {get}
  PROP public string Version {get}
  PROP public string Description {get}
  PROP public string ReleaseDate {get}
  PROP public Texture2D Thumbnail {get}
  PROP public string SupportedModpackVersion {get}
  PROP public string CustomConfig {get}
  PROP public string[] Splitsname {get}
  PROP public Rect[] Splitsrule {get}
  PROP public ModpackSaveState[] Teleportsavestates {get}
  PROP public bool enabled {get/set}
  PROP public bool willbeenabled {get/set}
  PROP public int SegmentCount {get}
  METHOD public virtual void Load()
  METHOD public virtual void Unload()
  METHOD public virtual void update(float deltaTime, float GameTime, GameObject player)
  METHOD public virtual void SaveConfig()
  METHOD public virtual void LoadConfig()
  METHOD protected void SetConfig(string key, int value)
  METHOD protected void SetConfig(string key, float value)
  METHOD protected void SetConfig(string key, bool value)
  METHOD protected void SetConfig(string key, string value)
  METHOD protected int GetConfig(string key, int defaultValue=0)
  METHOD protected float GetConfig(string key, float defaultValue=0)
  METHOD protected bool GetConfig(string key, bool defaultValue=False)
  METHOD protected string GetConfig(string key, string defaultValue=)
  METHOD public virtual bool IsPlayerInStartArea(Vector2 playerPosition)
  METHOD public virtual bool IsPlayerInSegment(Vector2 playerPosition, int segmentIndex)
  METHOD public virtual void ChangeTreeCamera(bool isOn)
  METHOD public virtual void ClearOriginalMap()
  METHOD protected void .ctor()
```

### MGC.MapSystem.MapConfig [public class] base=object

```text
  FIELD public string name
  FIELD public string author
  FIELD public string version
  FIELD public string description
  FIELD public string releaseDate
  FIELD public string supportedModpackVersion
  FIELD public string customConfig
  FIELD public List<SplitConfig> splits
  METHOD public void .ctor()
```

### MGC.MapSystem.MapLoadScreen [public abstract class] base=object

```text
  PROP public bool IsActive {get}
  METHOD public static void Begin()
  METHOD public static void Finish()
  METHOD public static void Tick()
```

### MGC.MapSystem.MapManager [public class] base=MonoBehaviour

```text
  PROP public bool ExternalMapsDirty {get}
  PROP public MapManager Instance {get}
  PROP public IMap CurrentMap {get}
  METHOD public void MarkExternalMapsDirty()
  METHOD public void RegisterMap(IMap map)
  METHOD public void UnloadMap(string mapName)
  METHOD public void LoadMap(string mapName)
  METHOD public List<IMap> GetAllMaps()
  METHOD public void RescanExternalMaps()
  METHOD public IMap GetMap(string mapName)
  METHOD public T GetMap()
  METHOD public void Initialize()
  METHOD public void .ctor()
  METHOD public void MarkAsExternal(string mapName)
  METHOD public bool IsExternalMap(string mapName)
  METHOD public static MapManager EnsureExists()
```

### MGC.MapSystem.MapPackConfig [public class] base=object

```text
  FIELD public string name
  FIELD public string version
  FIELD public string author
  FIELD public string description
  FIELD public string[] dlls
  FIELD public string entryDll
  FIELD public string minModpackVersion
  METHOD public void .ctor()
```

### MGC.MapSystem.MappackDownloader [public abstract class] base=object

```text
  FIELD public static string KIND = map
  FIELD public static Boolean modreq(System.Runtime.CompilerServices.IsVolatile) RefreshPending
  PROP public string MapsDir {get}
  PROP public bool Ready {get}
  METHOD public static List<PackEntry> GetIndex()
  METHOD public static void Kick(Action onReady)
  METHOD public static void Reload()
  METHOD public static bool IsDownloaded(PackEntry e)
  METHOD public static bool IsUpdateAvailable(PackEntry e)
  METHOD public static bool IsDownloading(PackEntry e)
  METHOD public static float Progress(PackEntry e)
  METHOD public static string FailReason(PackEntry e)
  METHOD public static void ClearFail(PackEntry e)
  METHOD public static string FormatSize(long bytes)
  METHOD public static void Download(PackEntry e, Action<bool,string> done)
  METHOD public static bool Delete(PackEntry e)
```

### MGC.MapSystem.MappackDownloaderHost [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.MapSystem.MapPackManager [public abstract class] base=object

```text
  METHOD public static void ResetMapPageExtractionFlag()
  METHOD public static void EnsureEnabledPacksExtractedOnMapPage()
  METHOD public static void TickPendingExtractions()
  METHOD public static void EnsurePackExtracted(string mapName)
  METHOD public static void EnsurePackExtractedByPackName(string packName)
  METHOD public static string GetMapAssetDirectory(string mapName)
  METHOD public static string GetMapAssetDirectory(string mapName, bool ensureExtracted)
  METHOD public static void ScanMapPacks(string mapsDirectory)
  METHOD public static void ScanMapPacks(string mapsDirectory, bool clear)
  METHOD public static void LoadEnabledMapPacks()
  METHOD public static bool EnableMapPack(string packName)
  METHOD public static bool DisableMapPack(string packName)
  METHOD public static List<MapPackInfo> GetDiscoveredPacks()
  METHOD public static Texture2D GetMapPackThumbnail(string packName)
  METHOD public static string ReadDescriptionFromZip(string zipPath)
  METHOD public static void ClearLoadedPacksCache()
```

### MGC.MapSystem.LevelImporter.LevelMetadata [public class] base=object

```text
  PROP public string LevelName {get/set}
  PROP public string Author {get/set}
  PROP public string Description {get/set}
  PROP public bool hasThumbnail {get/set}
  PROP public bool ReplacementMap {get/set}
  PROP public Dictionary<string,string> settings {get/set}
  PROP public int CameraMode {get/set}
  PROP public string StartScene {get/set}
  PROP public bool ReplaceSky {get/set}
  PROP public string Fog {get/set}
  PROP public float Farplane {get/set}
  PROP public float zPlane {get/set}
  PROP public bool HideShadow {get/set}
  PROP public bool FixHammerMaterial {get/set}
  PROP public bool CenterCamera {get/set}
  METHOD public void .ctor(string levelName, Dictionary<string,string> settings, byte[] thumbnail, byte thumbnailFormat)
  METHOD public Texture2D GetThumbnail()
```

### MGC.MapSystem.LevelImporter.LevelRuntime [public abstract class] base=object

```text
  FIELD public static LevelMetadata CurrentMetadata
  FIELD public static string CurrentLevelPath
  FIELD public static bool IsDefault
  METHOD public static void Reset()
  METHOD public static void Set(LevelMetadata metadata, string levelPath)
```

### MGC.MapSystem.LevelImporter.LevelSegmentProvider [public class] base=object

```text
  implements: ISegmentProvider
  PROP public int SegmentCount {get}
  METHOD public void .ctor(LevelMetadata meta)
  METHOD public virtual bool IsPlayerInStartArea(Vector2 playerPosition)
  METHOD public virtual bool IsPlayerInSegment(Vector2 playerPosition, int segmentIndex)
```

### MGC.MapSystem.LevelImporter.MapApplyOptions [public abstract class] base=object

```text
  METHOD public static LevelMetadata ApplyFromScene(string sceneAbsPath, GameObject player)
  METHOD public static void Apply(LevelMetadata metadata, GameObject player)
```

### MGC.MapSystem.LevelImporter.MapBundleLoader [public abstract class] base=object

```text
  METHOD public static AssetBundle LoadFromPath(string absPath)
  METHOD public static void UnloadPath(string absPath, bool unloadAllLoadedObjects=True)
  METHOD public static string[] EnumerateSceneFiles(string rootDir, bool recursive=True)
  METHOD public static string FindSceneFile(string rootDir, string sceneName)
  METHOD public static string GetMetadataPath(string sceneAbsPath)
  METHOD public static string GetThumbnailPath(string sceneAbsPath)
  METHOD public static Dictionary<string,string> ReadMetadata(string metadataAbsPath)
  METHOD public static Texture2D LoadThumbnail(string sceneAbsPath)
```

### MGC.MapSystem.LevelImporter.MapSceneLoader [public abstract class] base=object

```text
  METHOD public static IEnumerator Load(string sceneAbsPath, Action<AssetBundle,Scene> onDone)
  METHOD public static void Unload(AssetBundle bundle, Scene scene)
  METHOD public static IEnumerator Load(string sceneAbsPath, Action onSceneLoaded, Action<AssetBundle,Scene> onDone)
  METHOD public static AssetBundle LoadBundle(string path)
  METHOD public static void ReleaseAllBundles()
  METHOD public static void ReleaseBundle(string path)
  METHOD public static IEnumerator Load(string sceneAbsPath, Action<AssetBundle,Scene> onDone, bool waitSceneRoutine)
  METHOD public static IEnumerator Load(string sceneAbsPath, Action onSceneLoaded, Action<AssetBundle,Scene> onDone, bool waitSceneRoutine)
  METHOD public static void ForceReset()
```

### MGC.MapSystem.LevelImporter.MapSceneRoutineWaiter [public abstract class] base=object

```text
  METHOD public static void EnsureSubscribed()
  METHOD public static IEnumerator WaitForNext()
  METHOD public static void Reset()
  METHOD public static void Unsubscribe()
```

### MGC.ModSystem.CommunitySource [public abstract class] base=object

```text
  FIELD public static readonly List<Pack> Packs
  FIELD public static bool Loaded
  FIELD public static bool Loading
  FIELD public static Action OnUpdated
  FIELD public static string LastError
  FIELD public static int LastCount
  FIELD public static float MinFetchInterval = 60
  METHOD public static void ForceRefresh()
  METHOD public static void Kick()
  METHOD public static List<Pack> CachedPacksForUpdate()
  METHOD public static List<Row> Merged()
```

### MGC.ModSystem.CommunitySourceHost [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.ModSystem.IMod [public interface] base=-

```text
  PROP public string Name {get}
  PROP public string ModVersion {get}
  PROP public string SupportedModpackVersion {get}
  PROP public string Description {get}
  PROP public bool HotReload {get}
  PROP public bool Enabled {get/set}
  PROP public bool WillBeEnabled {get/set}
  METHOD public virtual abstract void Load()
  METHOD public virtual abstract void Unload()
  METHOD public virtual abstract void OnModEnabled()
  METHOD public virtual abstract void OnModDisabled()
  METHOD public virtual abstract void Update(float deltaTime, GameObject player)
  METHOD public virtual abstract void FixedUpdate(float deltaTime, GameObject player)
  METHOD public virtual abstract void OnGUI(float deltaTime, GameObject player)
  METHOD public virtual abstract void OnSceneLoaded(Scene scene, LoadSceneMode mode)
  METHOD public virtual abstract void OnCreateModSettingUI(Transform parent)
  METHOD public virtual abstract void OnCreateModUI(Transform parent)
  METHOD public virtual abstract void SaveConfig()
  METHOD public virtual abstract void LoadConfig()
  METHOD public virtual abstract void LateUpdate(float deltaTime, GameObject player)
```

### MGC.ModSystem.ModAction [public class] base=object

```text
  FIELD public string Id
  FIELD public string Title
  FIELD public string Category
  FIELD public string IconPath
  FIELD public ModBase Owner
  FIELD public Action Handler
  METHOD public void .ctor()
```

### MGC.ModSystem.ModActionGate [public abstract class] base=object

```text
  PROP public bool IsMenuOpen {get}
  METHOD public static void SetRewardScene(bool value)
  METHOD public static void InstallSceneHook()
  METHOD public static void RegisterMenuGuard(string modName)
  METHOD public static void RegisterMenuGuard(string modName, Action<bool> onBlockChanged)
  METHOD public static void SetBlocked(string modName, bool blocked)
  METHOD public static bool IsBlocked(string modName)
```

### MGC.ModSystem.ModActionRegistry [public abstract class] base=object

```text
  PROP public int Version {get}
  METHOD public static bool Register(ModAction action)
  METHOD public static bool Unregister(string id)
  METHOD public static void UnregisterAllOf(string ownerName)
  METHOD public static ModAction Find(string id)
  METHOD public static List<ModAction> GetAll()
  METHOD public static bool Invoke(string id)
```

### MGC.ModSystem.ModBase [public abstract class] base=object

```text
  implements: IMod
  PROP public string SourcePackName {get/set}
  PROP public string Name {get}
  PROP public string ModVersion {get}
  PROP public string SupportedModpackVersion {get}
  PROP public string Description {get}
  PROP public bool HotReload {get}
  PROP public bool Enabled {get/set}
  PROP public bool WillBeEnabled {get/set}
  PROP public string PlayerDeviceId {get/set}
  PROP public string AuthorMark {get/set}
  METHOD public virtual void Load()
  METHOD public virtual void Unload()
  METHOD public virtual void OnModEnabled()
  METHOD public virtual void OnModDisabled()
  METHOD public virtual void Update(float deltaTime, GameObject player)
  METHOD public virtual void FixedUpdate(float deltaTime, GameObject player)
  METHOD public virtual void OnGUI(float deltaTime, GameObject player)
  METHOD public virtual void OnSceneLoaded(Scene scene, LoadSceneMode mode)
  METHOD public virtual void OnCreateModSettingUI(Transform parent)
  METHOD public virtual void OnCreateModUI(Transform parent)
  METHOD protected bool RegisterAction(string id, string title, Action handler)
  METHOD protected bool RegisterAction(string id, string title, Action handler, string iconPath)
  METHOD protected bool RegisterAction(string id, string title, Action handler, string iconPath, string category)
  METHOD protected void UnregisterAction(string id)
  METHOD protected ModShortcutHandle RegisterShortcut(string key, string actionId)
  METHOD protected ModShortcutHandle RegisterShortcut(string key, string actionId, float x, float y)
  METHOD protected ModShortcutHandle RegisterShortcut(string key, string actionId, Func<bool> visibleWhen)
  METHOD protected ModShortcutHandle RegisterShortcut(string key, string actionId, Func<bool> visibleWhen, float x, float y)
  METHOD protected bool SetShortcutVisible(string key, bool visible)
  METHOD protected void SetShortcutsHidden(bool hidden)
  METHOD protected bool SetShortcutPosition(string key, float x, float y)
  METHOD protected bool SetShortcutAction(string key, string actionId)
  METHOD protected virtual void OnLoad()
  METHOD protected virtual void OnUnload()
  METHOD protected virtual void RegisterEvents()
  METHOD protected virtual void UnregisterEvents()
  METHOD public virtual void SaveConfig()
  METHOD protected virtual void CollectConfig()
  METHOD public virtual void LoadConfig()
  METHOD protected void SetConfig(string key, int value)
  METHOD protected void SetConfig(string key, float value)
  METHOD protected void SetConfig(string key, bool value)
  METHOD protected void SetConfig(string key, string value)
  METHOD protected int GetConfig(string key, int def=0)
  METHOD protected float GetConfig(string key, float def=0)
  METHOD protected bool GetConfig(string key, bool def=False)
  METHOD protected string GetConfig(string key, string def=)
  METHOD public void UnsubscribeAll()
  METHOD public void ResubscribeAll()
  METHOD public virtual void LateUpdate(float deltaTime, GameObject player)
  METHOD protected void .ctor()
```

### MGC.ModSystem.ModHelper [public abstract class] base=object

```text
  METHOD public static bool IsModEnabled(string modName)
  METHOD public static bool IsModExists(string modName)
  METHOD public static T GetMod(string modName)
  METHOD public static bool EnableMod(string modName)
  METHOD public static bool DisableMod(string modName)
  METHOD public static bool ToggleMod(string modName)
  METHOD public static IMod GetMod(string modName)
  METHOD public static List<IMod> GetAllMods()
```

### MGC.ModSystem.ModManager [public class] base=MonoBehaviour

```text
  FIELD public Transform ModSettingUIRoot
  FIELD public Transform ModUIRoot
  PROP public Transform ModUIRootStatic {get/set}
  PROP public ModManager Instance {get}
  METHOD public void Initialize()
  METHOD public void RegisterMod(IMod mod)
  METHOD public bool EnableMod(string modName)
  METHOD public bool DisableMod(string modName)
  METHOD public IMod GetMod(string modName)
  METHOD public T GetMod(string modName)
  METHOD public List<IMod> GetAllMods()
  METHOD public bool IsModEnabled(string modName)
  METHOD public bool IsModExists(string modName)
  METHOD public void RegisterModType(Type type)
  METHOD public void UnregisterMod(string modName)
  METHOD public void UnloadAllMods()
  METHOD public static ModManager EnsureExists()
  METHOD public void .ctor()
```

### MGC.ModSystem.ModpackConfig [public class] base=object

```text
  FIELD public string name
  FIELD public string version
  FIELD public string author
  FIELD public string description
  FIELD public bool encrypted
  FIELD public string entryDll
  FIELD public string minModpackVersion
  FIELD public bool isEnabled
  FIELD public string installPath
  FIELD public List<string> loadedModNames
  FIELD public string PlayerDeviceId
  FIELD public string AuthorMark
  METHOD public void .ctor()
```

### MGC.ModSystem.ModpackDownloader [public abstract class] base=object

```text
  FIELD public static string MOD = mod
  FIELD public static string MAP = map
  FIELD public static string Server
  METHOD public static string LocalDir(string type)
  METHOD public static string IndexCachePath(string type)
  METHOD public static string IndexUrl(string type)
  METHOD public static string ResolveServer()
  METHOD public static List<PackEntry> GetIndex(string type)
  METHOD public static void Kick(Action done)
  METHOD public static void RefreshIndex(string type, Action done)
  METHOD public static bool IsDownloaded(PackEntry e)
  METHOD public static bool IsDownloading(PackEntry e)
  METHOD public static float Progress(PackEntry e)
  METHOD public static string FailReason(PackEntry e)
  METHOD public static void ClearFail(PackEntry e)
  METHOD public static string FormatSize(long bytes)
  METHOD public static void Download(PackEntry e, Action<bool,string> done)
  METHOD public static bool Delete(PackEntry e)
  METHOD public static bool HasLocalFile(PackEntry e)
  METHOD public static bool IsUpdateAvailable(PackEntry e)
```

### MGC.ModSystem.ModpackEncryption [public abstract class] base=object

```text
  METHOD public static bool HasKeyPair()
  METHOD public static string GetPublicKeyContent()
  METHOD public static void ClearPrivateKeyCache()
  METHOD public static byte[] DecryptModpack(byte[] data, string& playerDeviceId, string& authorMark)
  METHOD public static void EnsureKeyPair()
```

### MGC.ModSystem.ModpackManager [public class] base=object

```text
  PROP public ModpackManager Instance {get}
  PROP public List<ModpackConfig> Modpacks {get}
  PROP public string CacheDir {get}
  METHOD public static string GetCachedAssetPath(string packName, string relativePath)
  METHOD public void Initialize(ModManager modManager)
  METHOD public void Initialize(ModManager modManager, bool loadEnabled)
  METHOD public bool EnableModpack(ModpackConfig info)
  METHOD public bool DisableModpack(ModpackConfig info)
  METHOD public void LoadEnabledModpacks()
  METHOD public void RefreshScan()
  METHOD public static void InvalidateAllCaches()
  METHOD public void .ctor()
```

### MGC.ModSystem.NetdiskSource [public abstract class] base=object

```text
  FIELD public static readonly List<Item> Items
  FIELD public static bool Loaded
  FIELD public static bool Loading
  FIELD public static string LastError
  FIELD public static Action OnUpdated
  FIELD public static string Note
  METHOD public static void Kick()
  METHOD public static void ForceRefresh()
```

### MGC.ModSystem.NetdiskSourceHost [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.ModSystem.PackSource [public abstract class] base=object

```text
  FIELD public static string PagesBase = https://awinhimop.github.io/GettingOverIt-MGCModpack
  PROP public string BaseOrPages {get}
  PROP public string Root {get}
  PROP public string LastError {get}
  METHOD public static void ForceRefresh()
  METHOD public static void Kick()
  METHOD public static void Kick(bool force)
  METHOD public static string[] Candidates(string file, string fallbackUrl)
  METHOD public static string NewStructurePath(string file)
  METHOD public static string Describe()
```

### MGC.ModSystem.PackSourceHost [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.Services.AssetBundleLoader [public abstract class] base=object

```text
  METHOD public static AssetBundle LoadFromStreamingAssets(string bundleName)
  METHOD public static GameObject LoadGameObjectFromStreamingAssets(string bundleName, string assetName)
  METHOD public static T LoadAssetFromStreamingAssets(string bundleName, string assetName)
  METHOD public static void UnloadBundle(string bundleName, bool unloadLoadedObjects=False)
  METHOD public static void ClearAll()
  METHOD public static AssetBundle LoadFromFile(string bundlePath)
  METHOD public static GameObject LoadGameObjectFromFile(string bundlePath, string assetName)
```

### MGC.Services.ConfigCategory [public enum] base=Enum

```text
  ENUM MGCModpack = 0
  ENUM Mod = 1
  ENUM Map = 2
  ENUM Shared = 3
```

### MGC.Services.ConfigService [public abstract class] base=object

```text
  METHOD public static void FlushAll()
  METHOD public static string Get(ConfigCategory category, string owner, string key, string def=)
  METHOD public static int Get(ConfigCategory category, string owner, string key, int def=0)
  METHOD public static float Get(ConfigCategory category, string owner, string key, float def=0)
  METHOD public static bool Get(ConfigCategory category, string owner, string key, bool def=False)
  METHOD public static void Set(ConfigCategory category, string owner, string key, string value)
  METHOD public static void Set(ConfigCategory category, string owner, string key, int value)
  METHOD public static void Set(ConfigCategory category, string owner, string key, float value)
  METHOD public static void Set(ConfigCategory category, string owner, string key, bool value)
  METHOD public static bool Has(ConfigCategory category, string owner, string key)
  METHOD public static void Delete(ConfigCategory category, string owner, string key)
  METHOD public static List<string> Keys(ConfigCategory category, string owner)
```

### MGC.Services.GoldPotFix [public abstract class] base=object

```text
  METHOD public static IEnumerator Watch()
  METHOD public static bool EnsureGold()
```

### MGC.Services.IconLoader [public abstract class] base=object

```text
  FIELD public static string DEFAULT_ICON_PATH = Icons
  METHOD public static Sprite LoadSprite(string iconName, string subPath=Icons)
  METHOD public static Sprite LoadSpriteTinted(string iconName, Color tint, string subPath=Icons)
  METHOD public static Texture2D LoadTexture2D(string iconName, string subPath=Icons)
  METHOD public static bool Exists(string iconName, string subPath=Icons)
  METHOD public static void ClearCache(string iconName=)
  METHOD public static void Preload(string iconName, string subPath=Icons)
  METHOD public static void PreloadBatch(string[] iconNames, string subPath=Icons)
  METHOD public static string GetLastLoaded()
  METHOD public static string GetCacheStats()
```

### MGC.Services.ImageCache [public abstract class] base=object

```text
  PROP public string ImageCacheDir {get}
```

### MGC.Services.IServices [public abstract class] base=object

```text
  PROP public Dictionary<Type,int> UnsubscribedEventCounts {get}
  METHOD public static void Register(TService service)
  METHOD public static void Unregister()
  METHOD public static TService Get()
  METHOD public static bool TryGet(TService& service)
  METHOD public static void Subscribe(Action<TEvent> handler)
  METHOD public static void Unsubscribe(Action<TEvent> handler)
  METHOD public static void Publish(TEvent eventData)
  METHOD public static int SubscriberCount()
```

### MGC.Services.MemoryCacheManager [public class] base=MonoBehaviour

```text
  PROP public MemoryCacheManager Instance {get}
  METHOD public bool Set(string key, T value, Nullable<TimeSpan> expiration=)
  METHOD public T Get(string key)
  METHOD public bool Contains(string key)
  METHOD public bool Remove(string key)
  METHOD public void Clear(bool disposeResources=True)
  METHOD public CacheStats GetStats()
  METHOD public void CleanupExpired()
  METHOD public void .ctor()
```

### MGC.Shortcuts.ModShortcutHandle [public class] base=object

```text
  PROP public string OwnerMod {get/set}
  PROP public string Key {get/set}
  PROP public string ActionId {get/set}
  PROP public bool Created {get/set}
  METHOD public bool SetVisible(bool visible)
  METHOD public bool SetVisibleWhen(Func<bool> condition)
  METHOD public bool ClearVisibleCondition()
  METHOD public bool SetPosition(float x, float y)
  METHOD public bool SetAction(string actionId)
  METHOD public bool SetVisualState(bool on)
  METHOD public bool SetLongPress(Action handler)
```

### MGC.Shortcuts.ShortcutActionInfo [public class] base=object

```text
  FIELD public string Id
  FIELD public string Title
  FIELD public string Category
  FIELD public string IconPath
  FIELD public ModBase Owner
  FIELD public bool Builtin
  FIELD public Action Handler
  FIELD public Sprite Icon
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutButtonView [public class] base=MonoBehaviour

```text
  implements: IPointerClickHandler, IEventSystemHandler, IBeginDragHandler, IDragHandler, IEndDragHandler
  FIELD public int Number
  FIELD public bool EditorMode
  FIELD public Action<int> Clicked
  FIELD public Action<int> DoubleClicked
  FIELD public Action<int,Vector2> Dragged
  FIELD public Action<int> DragEnded
  METHOD public static ShortcutButtonView Create(Transform parent, string name)
  METHOD public void Apply(ShortcutItem item, Sprite icon, bool editor, float displaySize)
  METHOD public void SetVisualState(bool on)
  METHOD public void SetDimmed(bool dimmed)
  METHOD public void SetPosition(float x, float y)
  METHOD public void SetHighlight(bool on)
  METHOD public virtual void OnPointerClick(PointerEventData eventData)
  METHOD public virtual void OnBeginDrag(PointerEventData eventData)
  METHOD public virtual void OnDrag(PointerEventData eventData)
  METHOD public virtual void OnEndDrag(PointerEventData eventData)
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutCatalog [public abstract class] base=object

```text
  FIELD public static string CategoryBuiltin = MGCModpack
  FIELD public static string CategoryMod = 模组功能
  FIELD public static string ActionNewGame = builtin.newgame
  PROP public int Version {get}
  METHOD public static List<ShortcutActionInfo> GetAll()
  METHOD public static ShortcutActionInfo Find(string id)
  METHOD public static bool Invoke(string id)
  METHOD public static Sprite GetIcon(ShortcutActionInfo info)
  METHOD public static void Invalidate()
```

### MGC.Shortcuts.ShortcutDragWindow [public class] base=MonoBehaviour

```text
  implements: IBeginDragHandler, IEventSystemHandler, IDragHandler
  FIELD public RectTransform Target
  FIELD public float MarginX
  FIELD public float MarginY
  METHOD public virtual void OnBeginDrag(PointerEventData eventData)
  METHOD public virtual void OnDrag(PointerEventData eventData)
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutEditor [public class] base=MonoBehaviour

```text
  METHOD public void MarkDirty()
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutItem [public class] base=object

```text
  FIELD public int Number
  FIELD public string ActionId
  FIELD public float X
  FIELD public float Y
  FIELD public float Size
  FIELD public float Alpha
  FIELD public string Color
  FIELD public bool ShowIcon
  FIELD public bool Visible
  FIELD public bool ConfirmTap
  FIELD public string OwnerMod
  FIELD public string OwnerKey
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutLayout [public class] base=object

```text
  FIELD public int Version
  FIELD public int LastScreenW
  FIELD public int LastScreenH
  FIELD public bool Enabled
  FIELD public string[] ClaimedKeys
  FIELD public ShortcutItem[] Items
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutListRow [public class] base=MonoBehaviour

```text
  implements: IPointerClickHandler, IEventSystemHandler
  FIELD public int Number
  FIELD public Action<int> SingleClicked
  FIELD public Action<int> DoubleClicked
  METHOD public virtual void OnPointerClick(PointerEventData eventData)
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutManager [public abstract class] base=object

```text
  FIELD public static string GuardName = 快捷键
  PROP public ShortcutLayout Layout {get}
  PROP public bool EditorOpen {get}
  PROP public bool HasModKeyConditions {get}
  PROP public bool AllShortcutsHidden {get}
  METHOD public static void Initialize()
  METHOD public static void EnsureLayout()
  METHOD public static void EnsureBaseline(bool persist)
  METHOD public static void Save()
  METHOD public static void NotifyChanged(bool persist)
  METHOD public static int CountItems()
  METHOD public static ShortcutItem FindItem(int number)
  METHOD public static ShortcutItem AddItem()
  METHOD public static bool DeleteItem(int number)
  METHOD public static bool SetEnabled(bool enabled)
  METHOD public static bool SetItemVisible(int number, bool visible)
  METHOD public static bool SetItemAction(int number, string actionId)
  METHOD public static bool SetItemConfirmTap(int number, bool confirm)
  METHOD public static int SetItemNumber(int oldNumber, int newNumber)
  METHOD public static bool SetItemSize(int number, float size)
  METHOD public static bool SetItemAlpha(int number, float alpha)
  METHOD public static bool SetItemColor(int number, string hex)
  METHOD public static bool SetItemShowIcon(int number, bool showIcon)
  METHOD public static bool MoveItem(int number, float x, float y, bool persist)
  METHOD public static ModShortcutHandle RegisterModShortcut(ModBase owner, string key, string actionId, bool hasPosition, float x, float y)
  METHOD public static bool SetModKeyVisible(string ownerMod, string key, bool visible)
  METHOD public static bool SetModKeyVisualState(string ownerMod, string key, bool on)
  METHOD public static bool GetVisualState(int number)
  METHOD public static bool SetModKeyLongPress(string ownerMod, string key, Action handler)
  METHOD public static bool SetModKeyVisibleCondition(string ownerMod, string key, Func<bool> condition)
  METHOD public static bool EvaluateModKeyConditions()
  METHOD public static void SetAllShortcutsHidden(string requesterKey, bool hidden)
  METHOD public static bool SetModKeyPosition(string ownerMod, string key, float x, float y)
  METHOD public static bool SetModKeyAction(string ownerMod, string key, string actionId)
  METHOD public static bool IsItemRuntimeVisible(ShortcutItem item)
  METHOD public static void UnregisterModShortcuts(ModBase owner)
  METHOD public static bool RescaleToScreen(bool persist)
  METHOD public static Vector2 ClampPosition(float x, float y, float size)
  METHOD public static float DisplaySize(ShortcutItem item)
  METHOD public static Vector2 DisplayPosition(ShortcutItem item)
  METHOD public static bool MoveDisplayItem(int number, float displayX, float displayY, bool persist)
  METHOD public static bool ClampAllToScreen(bool persist)
  METHOD public static void ResetLayout()
  METHOD public static void OpenEditor()
  METHOD public static void CloseEditor()
  METHOD public static void OnRuntimeTap(int number)
  METHOD public static void OnRuntimeLongPress(int number)
  METHOD public static void ShowToast(string message)
```

### MGC.Shortcuts.ShortcutOverlay [public class] base=MonoBehaviour

```text
  METHOD public void MarkDirty()
  METHOD public void SetConfirmDimmed(int number, bool dimmed)
  METHOD public void SetVisualState(int number, bool on)
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutStorage [public abstract class] base=object

```text
  FIELD public static int CurrentVersion = 5
  FIELD public static float DefaultSize = 104
  FIELD public static float DefaultAlpha = 0.5
  FIELD public static float DefaultX = 72
  FIELD public static float DefaultY = 280
  FIELD public static string DefaultColor = #23262E
  PROP public string FilePath {get}
  METHOD public static ShortcutLayout Load()
  METHOD public static bool Save(ShortcutLayout layout)
  METHOD public static ShortcutLayout CreateDefault()
  METHOD public static void Normalize(ShortcutLayout layout)
```

### MGC.Shortcuts.ShortcutToast [public class] base=MonoBehaviour

```text
  METHOD public static void Show(string message)
  METHOD public void .ctor()
```

### MGC.Shortcuts.ShortcutUIKit [internal abstract class] base=object

```text
  FIELD public static readonly Color PanelColor
  FIELD public static readonly Color CardColor
  FIELD public static readonly Color CardColorDim
  FIELD public static readonly Color AccentColor
  FIELD public static readonly Color DangerColor
  FIELD public static readonly Color TextColor
  FIELD public static readonly Color TextDim
  PROP public Font Font {get}
  METHOD public static GameObject Node(string name, Transform parent)
  METHOD public static int TopCanvasOrder(int minimum, int margin)
  METHOD public static int TopCanvasOrder(int minimum, int margin, int& gameMax, string& gameMaxName)
  METHOD public static bool IsOwnCanvasRoot(Transform t)
  METHOD public static RectTransform RT(GameObject go)
  METHOD public static void Stretch(GameObject go, float left, float bottom, float right, float top)
  METHOD public static void TopLeft(GameObject go, float x, float y, float w, float h)
  METHOD public static void TopRight(GameObject go, float rightOffset, float y, float w, float h)
  METHOD public static void Center(GameObject go, float cx, float cy, float w, float h)
  METHOD public static RoundedRect MakePanel(GameObject go, Color color, float radius)
  METHOD public static Text MakeText(GameObject go, string text, int fontSize, Color color, TextAnchor anchor)
  METHOD public static GameObject MakeButton(Transform parent, string label, int fontSize, Color bg, Color fg, float radius, Action onClick, float w, float h)
  METHOD public static GameObject MakeSwitch(Transform parent, string title, bool initial, Action<bool> onChanged, float w, float h, int fontSize=32)
  METHOD public static string SwitchLabel(string title, bool on)
  METHOD public static GameObject LayoutRow(Transform parent, float height)
  METHOD public static Color Hex(string hex, float alpha)
  METHOD public static void BringToFront(GameObject go)
```

### MGC.Structure.ModpackSaveState [public class] base=object

```text
  PROP public float hingePos {get/set}
  PROP public float hingeVel {get/set}
  PROP public float sliderPos {get/set}
  PROP public float sliderVel {get/set}
  PROP public Vector3 camPos {get/set}
  PROP public Vector3 playerPos {get/set}
  PROP public Quaternion playerRot {get/set}
  PROP public Vector2[] rbLinearVelocities {get/set}
  PROP public float[] rbAngularVelocities {get/set}
  PROP public Vector2[] rbPositions {get/set}
  PROP public float[] rbAngles {get/set}
  METHOD public void .ctor()
```

### MGC.Timer.BestRecords [public class] base=object

```text
  FIELD public float[] BestSplits
  FIELD public float[] BestSegments
  FIELD public float BestRunTotal
  FIELD public float[] BestRunSplits
  FIELD public float[] BestRunSegments
  FIELD public float[] RunBaselineSplits
  FIELD public float[] RunBaselineSegments
  FIELD public float[] RunBaselineBestSegments
  FIELD public float[] RunBaselineBestSplits
  FIELD public bool HasRunBaseline
  FIELD public bool UseBestSegmentBaseline
  METHOD public void .ctor()
```

### MGC.Timer.ISegmentProvider [public interface] base=-

```text
  PROP public int SegmentCount {get}
  METHOD public virtual abstract bool IsPlayerInStartArea(Vector2 playerPosition)
  METHOD public virtual abstract bool IsPlayerInSegment(Vector2 playerPosition, int segmentIndex)
```

### MGC.Timer.RunRecord [public class] base=object

```text
  FIELD public int Version
  FIELD public float[] BestSplits
  FIELD public float[] BestSegments
  FIELD public float BestRunTotal
  FIELD public float[] BestRunSplits
  FIELD public float[] BestRunSegments
  FIELD public int ClearCount
  FIELD public float BestTime
  FIELD public long LastClearTicks
  METHOD public void .ctor()
```

### MGC.Timer.RunSplitsArchive [public abstract class] base=object

```text
  FIELD public static int FormatVersion = 1
  PROP public RunSplitsSnapshot Working {get}
  PROP public RunSplitsSnapshot Last {get}
  PROP public string FilePath {get}
  METHOD public static void Install()
  METHOD public static void Capture(ISegmentProvider provider, float[] splits, float[] segments, int currentIndex, bool started, bool finished, BestRecords best, bool ended, float[] baselineSplits=, float[] baselineSegments=, bool hasBaseline=False, bool scored=True)
  METHOD public static long DescribeKey()
  METHOD public static RunSplitsSnapshot ForRewardPage()
  METHOD public static RunSplitsSnapshot NormalizeForDisplay(RunSplitsSnapshot s, bool& usedPbFallback)
  METHOD public static RunSplitsSnapshot Best()
  METHOD public static bool HasAnyPositive(float[] a)
  METHOD public static bool IsUsable(RunSplitsSnapshot s)
  METHOD public static SegmentProgress DisplayProgress(RunSplitsSnapshot s)
  METHOD public static void ResetMemory()
```

### MGC.Timer.RunSplitsSnapshot [public class] base=object

```text
  FIELD public string MapName
  FIELD public string[] Names
  FIELD public float[] Splits
  FIELD public float[] Segments
  FIELD public float[] BestSplits
  FIELD public float[] BestSegments
  FIELD public float[] BaselineSplits
  FIELD public float[] BaselineSegments
  FIELD public float[] BaselineBestSegments
  FIELD public float[] BaselineBestSplits
  FIELD public bool HasBaseline
  FIELD public bool UseBestSegmentBaseline
  FIELD public bool Scored
  FIELD public float BestRunTotal
  FIELD public int CurrentSegmentIndex
  FIELD public bool IsStarted
  FIELD public bool IsFinished
  FIELD public long CapturedTicks
  PROP public int CompletedCount {get}
  PROP public bool HasData {get}
  METHOD public SegmentProgress ToProgress()
  METHOD public BestRecords ToBest()
  METHOD public void .ctor()
```

### MGC.Timer.SegmentProgress [public struct] base=ValueType

```text
  FIELD public int CurrentSegmentIndex
  FIELD public bool IsStarted
  FIELD public bool IsFinished
  FIELD public float[] Splits
  FIELD public float[] Segments
```

### MGC.Timer.SegmentTimerData [public class] base=object

```text
  FIELD public float[] BestSplits
  FIELD public float[] BestSegments
  FIELD public float BestRunTotal
  FIELD public float[] BestRunSplits
  FIELD public float[] BestRunSegments
  METHOD public void .ctor()
```

### MGC.Timer.SegmentTimerManager [public class] base=MonoBehaviour

```text
  FIELD public static bool LastRunBrokeRecord
  FIELD public static float LastRunTotal
  FIELD public static string LastRunKey
  PROP public bool SelfDrive {get/set}
  PROP public bool IsRunScored {get}
  PROP public bool IsVanillaMode {get}
  PROP public SegmentTimerManager Instance {get/set}
  PROP public ISegmentProvider SegmentProvider {get/set}
  PROP public BestRecords BestData {get/set}
  PROP public bool IsRunDirty {get}
  PROP public string RunDirtyReason {get}
  METHOD public void Initialize(ISegmentProvider provider)
  METHOD public void CaptureArchive(bool ended)
  METHOD public bool FinalizeRunAtWin(float totalTime)
  METHOD public void UpdateTimer(float gameTime, Vector2 playerPosition)
  METHOD public void ResetRun()
  METHOD public void RestartRun(bool scored, bool useBestSegmentBaseline, bool firstPassOnly)
  METHOD public void SetRunScored(bool scored)
  METHOD public SegmentProgress GetProgress()
  METHOD public BestRecords GetBestRecords()
  METHOD public void MarkRunDirty(string reason)
  METHOD public string GetCurrentRecordPath()
  METHOD public string GetCurrentRunKey()
  METHOD public void .ctor()
```

### MGC.Timer.SegmentTimerStorage [public abstract class] base=object

```text
  PROP public string Root {get}
  METHOD public static void EnsureDir()
  METHOD public static string GetRecordPath(string runKey)
  METHOD public static RunRecord Load(string runKey)
  METHOD public static void Save(string runKey, RunRecord record)
  METHOD public static void Delete(string runKey)
```

### MGC.Timer.SplitsTimerView [public class] base=object

```text
  FIELD public static string BundleName = ui_splitstimer
  FIELD public static string PrefabPath = Assets/Prefab/SplitsTimer.prefab
  FIELD public static float RefHeight = 1080
  PROP public SplitsTimerView Instance {get}
  PROP public bool IsCreated {get}
  PROP public GameObject Root {get}
  PROP public RectTransform Panel {get}
  PROP public float Height {get}
  PROP public float Scale {get/set}
  PROP public bool UsePbRunBaseline {get/set}
  PROP public bool UseSegmentPb {get/set}
  PROP public bool ShowDeltas {get/set}
  PROP public float FontScale {get/set}
  PROP public float RowScale {get/set}
  PROP public float WidthScale {get/set}
  METHOD public void RefreshForResolution()
  METHOD public void TickResolution()
  METHOD public void .ctor()
  METHOD public static SplitsTimerView Create(Transform parent, Font font)
  METHOD public static SplitsTimerView Create(Transform parent, Font font, bool forceNew)
  METHOD public static SplitsTimerView Ensure(Font font)
  METHOD public void HideBigTimer()
  METHOD public string DebugFirstRow()
  METHOD public void SetActive(bool on)
  METHOD public void DumpRows(string tag)
  METHOD public void SetAnchorTopLeft(float x, float y)
  METHOD public void SetAnchorTopRight(float x, float y)
  METHOD public void SetAnchorBottomRight(float x, float y)
  METHOD public void InvalidateLayout()
  METHOD public void SetData(string[] names, SegmentProgress progress, BestRecords best)
  METHOD public void ShowSnapshot(RunSplitsSnapshot snap, Font font)
  METHOD public static string FormatTime(float seconds)
  METHOD public static string FormatDelta(float delta)
  METHOD public void Destroy()
```

### MGC.UI.FadeFollower [public class] base=MonoBehaviour

```text
  METHOD public static void Attach(GameObject go)
  METHOD public void .ctor()
```

### MGC.UI.MainMenuRecordGuard [public abstract class] base=object

```text
  FIELD public static float UnlockHoldSeconds = 1.5
  PROP public bool UnlockedForThisRun {get/set}
  METHOD public static void MarkUnlocked()
  METHOD public static void EnsureTicker()
  METHOD public static void Apply()
  METHOD public static void Release()
```

### MGC.UI.NewGameGuard [internal class] base=MonoBehaviour

```text
  implements: IPointerDownHandler, IEventSystemHandler, IPointerUpHandler, IPointerExitHandler, IPointerClickHandler
  METHOD public virtual void OnPointerClick(PointerEventData eventData)
  METHOD public virtual void OnPointerDown(PointerEventData eventData)
  METHOD public virtual void OnPointerUp(PointerEventData eventData)
  METHOD public virtual void OnPointerExit(PointerEventData eventData)
  METHOD public void .ctor()
```

### MGC.UI.RecordGuardTicker [internal class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.UI.RewardBadge [public class] base=MonoBehaviour

```text
  PROP public RewardBadge Instance {get}
  METHOD public static RewardBadge EnsureExists()
  METHOD public static void Show()
  METHOD public static void Hide()
  METHOD public static void Refresh()
  METHOD public static void AddExtraLine(string text)
  METHOD public static void SetExtraLine(string key, string text)
  METHOD public static void ClearExtraLine(string key)
  METHOD public static void ClearExtraLines()
  METHOD public static void ClearSnapshot()
  METHOD public void .ctor()
```

### MGC.UI.RewardWinLock [public class] base=MonoBehaviour

```text
  PROP public bool IsNewRecord {get}
  PROP public bool ShotSaved {get}
  PROP public string LastShotPath {get}
  METHOD public static void Begin(object target)
  METHOD public static void NotifyGameBest(bool broke)
  METHOD public void .ctor()
```

### MGC.UI.ShellBinder [public abstract class] base=object

```text
  FIELD public static string ShellTypeName = MGC.UI.MGCScriptShell
  METHOD public static int Bind(GameObject root)
```

### MGC.UI.SplitsTableView [public class] base=object

```text
  FIELD public static string DefaultFontResource = Arial.ttf
  FIELD public static readonly Color GreenColor
  FIELD public static readonly Color RedColor
  FIELD public static readonly Color DeepRedColor
  FIELD public static readonly Color DeepGreenColor
  FIELD public static readonly Color GoldColor
  FIELD public static readonly Color DimColor
  FIELD public static readonly Color RowBgA
  FIELD public static readonly Color RowBgB
  FIELD public static readonly Color PanelBgColor
  FIELD public static float RefHeight = 1080
  PROP public GameObject Root {get}
  PROP public RectTransform Panel {get}
  PROP public bool IsCreated {get}
  PROP public float Height {get}
  PROP public float FontScale {get/set}
  PROP public float RowScale {get/set}
  PROP public float WidthScale {get/set}
  PROP public float PanelWidth {get}
  PROP public float RowFontSize {get}
  PROP public bool IsActive {get}
  METHOD public static SplitsTableView Create(Transform parent, Font font)
  METHOD public void SetActive(bool active)
  METHOD public void BringToFront()
  METHOD public void Destroy()
  METHOD public void SetAnchorTopRight(float x, float y)
  METHOD public void SetAnchorTopLeft(float x, float y)
  METHOD public void SetAnchorBottomRight(float x, float y)
  METHOD public void SetData(string[] names, SegmentProgress progress, BestRecords best)
  METHOD public void InvalidateLayout()
  METHOD public static float BestSplit(BestRecords best, int index)
  METHOD public static float BestSegment(BestRecords best, int index)
  METHOD public static float SumOfBest(BestRecords best)
  METHOD public static string ShortName(string s)
  METHOD public static string FormatSplit(double seconds)
  METHOD public static string FormatDelta(double seconds)
  METHOD public void .ctor()
```

### MGC.UI.ToastStack [public class] base=MonoBehaviour

```text
  PROP public ToastStack Instance {get}
  METHOD public static void Show(string text)
  METHOD public static void Show(string text, float duration)
  METHOD public static void Show(string text, float duration, int fontSize)
  METHOD public static void Show(string text, float duration, int fontSize, Nullable<Color> textColor)
  METHOD public static void ShowLoadedMods()
  METHOD public static ToastStack EnsureExists()
  METHOD public void .ctor()
```

### MGC.UI.UIGraphic [public abstract class] base=object

```text
  METHOD public static bool HasFill(Transform tr)
  METHOD public static Color GetColor(Transform tr)
  METHOD public static bool SetColor(Transform tr, Color color)
  METHOD public static bool SetOpaque(Transform tr, Color color)
  METHOD public static List<Transform> CollectFills(Transform root, bool includeInactive)
  METHOD public static Rect GetRect(Transform tr)
```

### MGC.UI.UIInitializer [public abstract class] base=object

```text
  METHOD public static void Initialize()
  METHOD public static void SkipCredits()
  METHOD public static void NewGame()
  METHOD public static void ExitGame()
  METHOD public static void ToggleSubtitles()
  METHOD public static void RefreshGameInfo()
```

### MGC.UI.UIRegistry [public abstract class] base=object

```text
  PROP public GameObject MainMenu {get}
  PROP public GameObject MainPanel {get}
  PROP public GameObject MainMenu_GameSetting {get}
  PROP public GameObject PauseButton {get}
  PROP public GameObject MainMenu_MainPanel {get}
  PROP public GameObject NewGameButton {get}
  PROP public GameObject SkipCreditsButton {get}
  PROP public GameObject ExitGameButton {get}
  PROP public GameObject ModPanel {get}
  PROP public GameObject DebugPanel {get}
  PROP public GameObject MapPanel {get}
  PROP public GameObject AnnounceMentPanel {get}
  PROP public GameObject MGCSettingPanel {get}
  PROP public GameObject AboutPanel {get}
  PROP public GameObject CommunityPanel {get}
  METHOD public static void RegisterPanel(string id, GameObject obj)
  METHOD public static void Clear()
```

### MGC.UI.UserInfoPanelFollower [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.UI.UserInfoPanelView [public class] base=object

```text
  PROP public UserInfoPanelView Instance {get}
  PROP public bool IsCreated {get}
  PROP public GameObject Root {get}
  METHOD public static UserInfoPanelView Ensure()
  METHOD public static UserInfoPanelView Create()
  METHOD public static void CacheLiveAvatar()
  METHOD public static bool LivePanelVisible()
  METHOD public void RefreshValues()
  METHOD public static void InstallSceneHook()
  METHOD public void SetActive(bool on)
  METHOD public void Destroy()
  METHOD public void .ctor()
```

### MGC.UI.VersionBadge [public class] base=MonoBehaviour

```text
  PROP public VersionBadge Instance {get}
  METHOD public static void Refresh()
  METHOD public static void SetExtra(string text)
  METHOD public static void ClearExtra()
  METHOD public static void Show()
  METHOD public static void Hide()
  METHOD public void .ctor()
  METHOD public static VersionBadge EnsureExists()
  METHOD public static string BuildModLine(bool dim)
  METHOD public static string BuildMapLine(bool dim)
  METHOD public static string BuildModpackLine(bool dim)
  METHOD public static string BuildMapPackLine(bool dim)
  METHOD public static void AccumulateSession()
  METHOD public static void ClearSessionCache()
  METHOD public static string BuildSessionModLine()
  METHOD public static string BuildSessionMapLine()
  METHOD public static string BuildSessionModpackLine()
  METHOD public static string BuildSessionMapPackLine()
  METHOD public static List<string> GetSessionModList()
  METHOD public static List<string> GetSessionMapList()
  METHOD public static List<string> GetSessionModpackList()
  METHOD public static List<string> GetSessionMapPackList()
```

### MGC.UI.Controls.AccordionItem [public class] base=MonoBehaviour

```text
  FIELD public RectTransform labelContent
  FIELD public RectTransform valueContent
  FIELD public float collapsedHeight
  FIELD public float expandedHeight
  FIELD public bool keepExpandedHeight
  METHOD public void Toggle()
  METHOD public void SetContentDirty()
  METHOD public void RefreshHeight()
  METHOD public void .ctor()
```

### MGC.UI.Controls.AutoLayoutHeight [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.UI.Controls.AutoLayoutHeightForControl [public class] base=MonoBehaviour

```text
  FIELD public float paddingTop
  FIELD public float paddingBottom
  FIELD public float minHeight
  METHOD public void Refresh()
  METHOD public void SetText(string text)
  METHOD public void .ctor()
```

### MGC.UI.Controls.ButtonClickFeedback [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.UI.Controls.ContentHeightUpdater [public class] base=MonoBehaviour

```text
  FIELD public RectTransform Content
  FIELD public float containerHeight
  METHOD public void SetContentDirty()
  METHOD public void ForceUpdate()
  METHOD public void .ctor()
```

### MGC.UI.Controls.CustomDropdown [public class] base=MonoBehaviour

```text
  FIELD public Text labelText
  FIELD public Button dropdownButton
  FIELD public Text selectedText
  FIELD public RectTransform optionList
  FIELD public RectTransform content
  FIELD public GameObject optionTemplate
  FIELD public Button blocker
  FIELD public UnityEvent<int> onValueChanged
  PROP public int Value {get/set}
  PROP public string SelectedText {get}
  METHOD public void SetOptions(List<string> newOptions, int defaultIndex=0)
  METHOD public void Initialize()
  METHOD public void .ctor()
```

### MGC.UI.Controls.DoubleClickConfirmButton [public class] base=MonoBehaviour

```text
  FIELD public float dimmedAlpha
  FIELD public float timeoutSeconds
  FIELD public UnityAction onConfirmed
  PROP public bool IsWaitingForConfirmation {get}
  METHOD public void ResetImmediately()
  METHOD public void .ctor()
```

### MGC.UI.Controls.FoldoutControl [public class] base=MonoBehaviour

```text
  FIELD public Text labelText
  FIELD public GameObject optionTemplate
  FIELD public UnityEvent<int> onValueChanged
  FIELD public RectTransform optionList
  FIELD public Image arrowImage
  FIELD public Image foldoutImage
  FIELD public Image optionListImage
  PROP public int Value {get/set}
  METHOD public void Initialize()
  METHOD public void SetOptions(List<string> newOptions, int defaultIndex=0)
  METHOD public void .ctor()
```

### MGC.UI.Controls.PanelLink [public class] base=MonoBehaviour

```text
  PROP public bool IsOpen {get}
  PROP public Action<bool> OnChanged {get/set}
  PROP public bool IsMorphing {get}
  METHOD public static PanelLink Attach(RectTransform trigger, RectTransform panel)
  METHOD public PanelLink SetColors(Color active, Color idle)
  METHOD public PanelLink SetDuration(float seconds, Ease ease)
  METHOD public void Toggle()
  METHOD public void Open()
  METHOD public void Close()
  METHOD public void SyncIdle()
  METHOD public void ForceIdle()
  METHOD public void SyncState(bool open)
  METHOD public void .ctor()
```

### MGC.UI.Controls.PanelTransition [public class] base=object

```text
  METHOD public static void RecordPanel(GameObject panelObj)
  METHOD public static void SwitchPanel(MonoBehaviour runnerInstance, GameObject fromPanel, GameObject toPanel, float duration=0.5)
  METHOD public static IEnumerator PlaySlideDown(GameObject panelObj, float duration=1.2, int maxFrames=18)
  METHOD public static IEnumerator PlaySlideUp(GameObject panelObj, float duration=0.35, int maxFrames=12)
  METHOD public static void CaptureBasePosition(GameObject panelObj)
  METHOD public static bool TryGetBasePosition(GameObject panelObj, Vector2& pos)
  METHOD public void .ctor()
```

### MGC.UI.Controls.PolygonGraphic [public class] base=MaskableGraphic

```text
  METHOD public void SetPolygon(Vector2[] points)
  METHOD protected override void OnPopulateMesh(VertexHelper vh)
  METHOD public void .ctor()
```

### MGC.UI.Controls.RoundedRect [public class] base=MaskableGraphic

```text
  FIELD public int LastVertexCount
  FIELD public int LastSegments
  PROP public bool Expanded {get}
  PROP public Color TextColor {get/set}
  PROP public Color IconColor {get/set}
  PROP public Sprite Icon {get}
  PROP public bool Expandable {get}
  PROP public bool IsCollapsed {get}
  PROP public bool AutoWidth {get}
  PROP public bool ExpandRight {get/set}
  PROP public Ease Easing {get/set}
  PROP public float Duration {get/set}
  PROP public float TextPadding {get/set}
  PROP public Vector2 CurrentSize {get}
  PROP public float TargetWidth {get}
  PROP public FontStyle TextStyle {get/set}
  PROP public float Radius {get/set}
  PROP public float StrokeWidth {get/set}
  PROP public Color StrokeColor {get/set}
  PROP public Color FillTop {get/set}
  PROP public Color FillBottom {get/set}
  PROP public bool Gradient {get/set}
  PROP public int Segments {get/set}
  PROP public float Feather {get/set}
  METHOD public void SetFill(Color c)
  METHOD public void SetFill(UIFill f)
  METHOD public void SetStroke(float width, Color c)
  METHOD public void Configure(float radius, UIFill fill, float strokeWidth, Color strokeColor)
  METHOD public void SetMargin(float left, float bottom, float right, float top)
  METHOD protected override void Awake()
  METHOD public void OnShellBound()
  METHOD protected override void Start()
  METHOD protected override void OnPopulateMesh(VertexHelper vh)
  METHOD public static void BuildOutline(List<Vector2> pts, float l, float b, float r, float t, float radius, int seg)
  METHOD public void SetIcon(Sprite icon)
  METHOD public void SetText(string text)
  METHOD public void SetExpanded(bool on, bool instant)
  METHOD public void Toggle()
  METHOD public static void BindPress(RectTransform rt, float pressedScale=0.96)
  METHOD public void .ctor()
```

### MGC.UI.Controls.ShapeMorph [public abstract class] base=object

```text
  PROP public bool Busy {get}
  METHOD public static void Prewarm(RectTransform panelRt)
  METHOD public static void Open(RectTransform button, RectTransform panel, float duration, Action onDone)
  METHOD public static void Close(RectTransform panel, RectTransform button, float duration, Action onDone)
  METHOD public static void FinishNow()
  METHOD public static void Abort()
```

### MGC.UI.Controls.TextHeightUpdater [public class] base=MonoBehaviour

```text
  FIELD public RectTransform Content
  FIELD public float containerHeight
  METHOD public void SetContentDirty()
  METHOD public void ForceUpdate()
  METHOD public void .ctor()
```

### MGC.UI.Controls.UIControls [public abstract class] base=object

```text
  METHOD public static void Initialize()
  METHOD public static GameObject CreateLabel(Transform parent, string text, float width, int fontSize=40, TextAnchor alignment=3)
  METHOD public static GameObject CreateCategoryTitle(Transform parent, string title, int fontSize=40)
  METHOD public static GameObject CreateCategoryTitle(Transform parent, string title, int fontSize, Color fontColor)
  METHOD public static GameObject CreateValueContentVertical(Transform parent)
  METHOD public static GameObject CreateValueContentHorizontal(Transform parent)
  METHOD public static GameObject CreateContentText(Transform parent, string text, int fontSize=40, Nullable<Color> color=, FontStyle style=0, bool showBackground=False)
  METHOD public static GameObject CreateButton(Transform parent, string label, UnityAction onClick, bool showBackground=True)
  METHOD public static GameObject CreateButton(Transform parent, string label, UnityAction onClick, bool showBackground, bool addClickFeedback)
  METHOD public static GameObject CreateInputField(Transform parent, string label, string value, UnityAction<string> onChanged, bool showBackground=False)
  METHOD public static GameObject CreateDropdown(Transform parent, string label, List<string> options, int defaultIndex=0, UnityAction<int> onChanged=, bool showBackground=False)
  METHOD public static GameObject CreateFoldout(Transform parent, string label, List<string> options, int defaultIndex=0, UnityAction<int> onChanged=, bool showBackground=False)
  METHOD public static GameObject CreateToggle(Transform parent, string label, bool isOn, UnityAction<bool> onChanged, bool showBackground=False, bool hideValueText=False)
```

### MGC.UI.Controls.UIFill [public struct] base=ValueType

```text
  FIELD public Color Top
  FIELD public Color Bottom
  FIELD public bool Gradient
  PROP public Color Solid {get}
  METHOD public void .ctor(Color c)
  METHOD public void .ctor(Color top, Color bottom)
```

### MGC.UI.Controls.UIPalette [public abstract class] base=object

```text
  FIELD public static readonly Color Active
  FIELD public static readonly Color Idle
  METHOD public static bool Same(Color a, Color b)
```

### MGC.Utils.AnnounceMentTextLoader [public abstract class] base=object

```text
  FIELD public static string DEFAULT_PATH = Announcements
  FIELD public static string DEFAULT_FILE = announcement.txt
  METHOD public static string FormatText(string raw)
  METHOD public static void ClearCache(string fileName=, string subPath=Announcements)
  METHOD public static string GetLastKey()
  METHOD public static string Load(string fileName=announcement.txt, string subPath=Announcements)
  METHOD public static void Preload(string fileName=announcement.txt, string subPath=Announcements)
  METHOD public static bool Exists(string fileName=announcement.txt, string subPath=Announcements)
```

### MGC.Utils.DeviceChannel [public abstract class] base=object

```text
  PROP public string Id {get}
  PROP public string ShortId {get}
  PROP public string Model {get}
  PROP public string Name {get}
  PROP public string RawName {get}
  PROP public string RawModel {get}
  PROP public string DisplayName {get}
  METHOD public static string EscapeRichText(string s)
  METHOD public static List<string> MatchKeys()
  METHOD public static void Hook()
```

### MGC.Utils.DeviceIdentifier [public abstract class] base=object

```text
  METHOD public static string GetDeviceId()
  METHOD public static byte[] DeriveKey()
```

### MGC.Utils.HttpFileDownloader [public abstract class] base=object

```text
  METHOD public static Job Start(string url, string partPath, long totalHint)
  METHOD public static void Cancel(Job job)
```

### MGC.Utils.HttpUtil [public abstract class] base=object

```text
  METHOD public static bool Exists(string url)
  METHOD public static byte[] GetBytes(string url)
  METHOD public static string GetText(string url)
  METHOD public static Texture2D GetTexture(string url, string name=)
  METHOD public static AssetBundle GetAssetBundle(string url)
  METHOD public static IEnumerator FetchBytes(string url, int timeout, Action<byte[]> onOk, Action<string> onFail=)
  METHOD public static IEnumerator FetchText(string url, int timeout, Action<string> onOk, Action<string> onFail=)
  METHOD public static IEnumerator FetchTexture(string url, int timeout, Action<Texture2D> onOk, Action<string> onFail=)
```

### MGC.Utils.IndexFile [public sealed class] base=object

```text
  FIELD public static string Url = index.json
  FIELD public int Schema
  FIELD public long Rev
  FIELD public readonly Dictionary<string,Channel> Channels
  FIELD public readonly Dictionary<string,Artifact> Artifacts
  FIELD public readonly List<Asset> Assets
  FIELD public string Raw
  FIELD public static Func<List<string>> DeviceKeys
  FIELD public static Func<string> DeviceId
  METHOD public static IndexFile Parse(string json)
  METHOD public Artifact GetArtifact(string id)
  METHOD public AssetPick PickAsset(string name)
  METHOD public AssetPick PickAsset(Asset a, Channel ch)
  METHOD public Asset GetAsset(string name)
  METHOD public Channel PickChannel()
  METHOD public static bool Matches(Target t)
  METHOD public void .ctor()
```

### MGC.Utils.IndexFileCache [public abstract class] base=object

```text
  PROP public string Path_ {get}
  PROP public IndexFile Current {get}
  METHOD public static void Invalidate()
  METHOD public static string AssetUrl(string name)
  METHOD public static string ArtifactUrl(string id, string version)
```

### MGC.Utils.JsonHelper [public abstract class] base=object

```text
```

### MGC.Utils.MiniJson [public abstract class] base=object

```text
  METHOD public static object Parse(string text)
  METHOD public static Dictionary<string,object> AsDict(object o)
  METHOD public static List<object> AsList(object o)
  METHOD public static object Get(object dict, string key)
  METHOD public static string GetStr(object dict, string key, string def)
  METHOD public static long GetNum(object dict, string key, long def)
  METHOD public static bool GetBool(object dict, string key, bool def)
  METHOD public static string GetStr(object dict, string key)
  METHOD public static long GetNum(object dict, string key)
  METHOD public static bool GetBool(object dict, string key)
```

### MGC.Utils.ObjectTracer [public abstract class] base=object

```text
  METHOD public static ObjectTracerMono Watch(string path, bool logStackTrace=True)
  METHOD public static ObjectTracerMono Watch(GameObject go, bool logStackTrace=True)
  METHOD public static int WatchChildren(string path, bool logStackTrace=False, bool includeSelf=True)
  METHOD public static int WatchChildren(GameObject go, bool logStackTrace=False, bool includeSelf=True)
  METHOD public static void Forget(string path)
  METHOD public static void Forget(GameObject go)
  METHOD public static GameObject FindByPath(string path)
```

### MGC.Utils.ObjectTracerMono [public class] base=MonoBehaviour

```text
  FIELD public bool trackPosition
  FIELD public bool trackRotation
  FIELD public bool trackScale
  FIELD public bool logStackTrace
  FIELD public float positionThreshold
  FIELD public float rotationThreshold
  FIELD public float scaleThreshold
  FIELD public string category
  FIELD public string physicsCategory
  FIELD public bool trackActive
  FIELD public bool trackParent
  FIELD public bool trackRb2D
  FIELD public bool trackCollider
  FIELD public bool trackRenderer
  FIELD public float velocityThreshold
  FIELD public float angularVelocityThreshold
  METHOD public string GetPath()
  METHOD public void .ctor()
```

### MGC.Utils.PerfProbe [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MGC.Utils.ResumableDownload [public abstract class] base=object

```text
  FIELD public static float CooldownSeconds = 20
  METHOD public static string PartialInfo(string partPath, long expectSize)
  METHOD public static IEnumerator Run(string[] urls, string partPath, string finalPath, long expectSize, string expectSha256, Action<float> onProgress, Func<bool> isCancelled, Action<bool,string> done)
```

### MGC.Utils.SocketDownloader [public abstract class] base=object

```text
  METHOD public static IEnumerator Download(string url, string filePath, long expectSize, Action<float> onProgress, Func<bool> isCancelled, Action<bool,string> done)
```

### MGC.Utils.StreamDownloadHandler [public class] base=DownloadHandlerScript

```text
  FIELD public long Received
  FIELD public string Error
  METHOD public void .ctor(string partPath)
  METHOD public bool Open(bool append)
  METHOD protected override bool ReceiveData(byte[] data, int dataLength)
  METHOD protected override void CompleteContent()
  METHOD public void CloseFile()
```

### MGC.Utils.TextureUtil [public abstract class] base=object

```text
  METHOD public static Texture2D Decode(byte[] data, string name=)
  METHOD public static Texture2D FromFile(string path, string name=)
  METHOD public static Sprite ToSprite(Texture2D tex, string name=)
  METHOD public static Sprite DecodeSprite(byte[] data, string name=)
  METHOD public static Sprite SpriteFromFile(string path, string name=)
```

### MGC.Utils.UiHelper [public abstract class] base=object

```text
```

### MGC.Utils.ZipHelper [public abstract class] base=object

```text
  METHOD public static void EnsureCodePage()
  METHOD public static void ExtractToDirectoryRaw(byte[] zipData, string targetDir)
  METHOD public static void ExtractToDirectory(byte[] zipData, string targetDir)
  METHOD public static Dictionary<string,byte[]> ExtractToMemory(byte[] zipData)
  METHOD public static string ComputeContentFingerprint(string zipPath)
  METHOD public static byte[] ExtractEntryToMemory(byte[] zipData, string entryName)
```

