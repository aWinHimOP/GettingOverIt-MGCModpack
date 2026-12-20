# 11 · MGCModpack 功能全景

> 本文把运行时功能按模块串起来：**每个模块做什么、什么时候用、关键入口/配置是什么、上游数据从哪来、下游影响谁**。
> 这里只写外部可观察的行为和你能拿到的包/文件；私有路径、发布命令、调试开关与实现细节不在这里展开。需要方法签名看 [02](02-MGCModpack-API.md)，需要具体包格式看 [09](09-Mappack详解.md) / [10](10-Modpack详解.md)。

## 1. 一张图看懂模块关系

`→` 表示主要的数据流或控制流；虚线表示"影响/依赖"而非直接调用。

```text
站点 index / release 清单
        ↓
MGCLoader（冻结层，随 APK） ──→ HotUpdate 文件与核心 DLL ──→ MGCModpack.dll
        ↓                                      ↓
  加载页四键 / 版本显示                 AutoUpdateManager（后台更新已安装内容）
                                               ↓ WhenReady
                                      UIInitializer 初始化各子系统
                                               ↓
        ┌──────────────┬──────────────┬──────────────┬──────────────┐
        ↓              ↓              ↓              ↓              ↓
   MGCStorage     ThemeManager    ModManager    MapManager    CommunityManager
   ConfigService  UI / 页面       ModpackManager MapPackManager  RankPanelManager
        ↓              ↓              ↓              ↓              ↓
  公共/私有根    各 UI 面板      mod 列表/快捷键   地图列表/场景    资源页/榜单
        ┆              ┆              ┆              ┆              ┆
        └──────── 共同影响：主页统计、通关页、RKS 成绩判定、日志与问题复现 ────────┘
```

## 2. 模块总表

| 层次 | 模块 | 一句话职责 | 主要上游 | 主要下游 |
|---|---|---|---|---|
| 启动与更新 | MGCLoader | 不重装 APK 更新核心 DLL 与配置 | 站点 index / release | 核心 DLL、版本号、加载页 |
| 启动与更新 | AutoUpdateManager | 后台更新**已安装**的 mod / 地图包 | 加载器落盘的索引 | ModManager / MapManager |
| 启动与更新 | MGCConfig / 版本显示 | 提供版本、主页外观、RKS 白名单等运营配置 | 站点下发配置 | 版本角标、白名单、主页海报 |
| 数据与存储 | MGCStorage | 决定公共/私有数据根与所有数据目录 | 玩家存储选择、权限状态 | 配置、Mods、Maps、Cache、日志 |
| 数据与存储 | ConfigService | 按类别/owner/key 持久化设置与状态 | 各模块 Set/Get | 下次启动的行为 |
| 包与资源 | Mappack | 地图分发、缓存、解压、场景加载 | 地图包 zip、文件夹地图 | 地图页、场景、分段计时 |
| 包与资源 | Modpack | mod 分发、解密、缓存、DLL 注册 | mod 包、manifest | ModManager、Mod UI、快捷键 |
| 包与资源 | AB 资源包 | 提供 UI 预制体与模板 | `bundle/*.unity3d` | UIInitializer、各 UI 页面 |
| 扩展框架 | ModManager / ModBase | mod 注册、生命周期、配置、事件 | ModpackManager | mod 功能、Hook、UI |
| 扩展框架 | ShortcutManager | 快捷键绑定、显示条件、全局隐藏 | ModBase 注册 | 游戏内快捷键浮层 |
| 扩展框架 | ModActionGate | 菜单/通关页屏蔽 mod 操作 | 菜单与场景事件 | mod 浮层，不动设置页列表 |
| 地图与场景 | MapManager / MapPackManager | 扫描、启用、解压、注册地图 | 存储根、自动更新 | 地图列表、场景加载 |
| 地图与场景 | MapSceneLoader / MapApplyOptions | 加载 `.scene`、应用相机/雾/分段 | 地图包缓存 | 游戏场景、原版地图隐藏 |
| UI 与主题 | ThemeManager | 三主题染色与主页统计取色 | 设置页 `Theme` | 各页面、统计文字 |
| UI 与主题 | UIRegistry / UIInitializer | 面板注册与 UI 子系统初始化 | AB 包 | 主菜单/设置/社区/通关页 |
| UI 与主题 | RoundedRect / UIGraphic | 圆角形状与颜色适配 | UI 代码 | 所有框架 UI |
| 本地化 | Localization / ModTextScope | 界面语言切换、`.language` 语言包、mod 原生语言与语言层 | 内置/热更语言包、modpack 语言包 | 所有 UI 文案、mod 设置页、日志 |
| UI 与主题 | MGCWatermark | 独立溯源水印组件 | mod 主动调用 | 水印文本，不依赖核心 DLL |
| 社区与成绩 | CommunityManager | 资源页与排行榜页切换、云端清单合并 | 官方/社区/网盘来源 | 资源列表、RankPanel |
| 社区与成绩 | RankPanelManager | 下载榜单 JSON、解析并原生渲染 | `CGOIRankList/data.json` | 排行榜页 |
| 社区与成绩 | PlayStatisticsManager | 游玩统计、热力图、追赶榜 | 通关事件、RKS | 主页统计、统计面板 |
| 社区与成绩 | SegmentTimerManager | 分段计时、PB、非计成绩局 | 游戏计时器、存档 mod | 通关页分段表、成绩判定 |
| 社区与成绩 | 存档支持 | 抓取/放回物理快照 | 游戏 Saviour | 回档局不计成绩 |
| 地图加载 | MapLoadScreen | 地图加载遮罩 + 冻结时间 + 渐变撤除 | MapManager 加载流程 | 画面遮罩/提示，不影响 UI |
| 安装工具 | MGCModpack 工具箱 | 补丁 zip 合成安装包、管理地图/Mod、云端下载、自更新 | GitHub Releases / 站点清单 | 本地 1.9.2 原版 APK + 补丁 → 可安装 APK |

## 3. 启动、更新与版本

### 3.1 MGCLoader（冻结层）

- **用途**：让核心 DLL 和配置可以在不重装 APK 的情况下更新；网络失败时降级本地缓存或 APK 内置文件，不阻断启动。
- **适用场景**：玩家首次安装后热更、开发者测试频道验证、卸载/重装前的本地缓存排查。
- **关键入口**：加载页常驻四键 —— **离线模式 / 防卡死 / 清空缓存 / 迁移数据**；Android 11+ 公共存储模式下额外显示 **存储授权**。版本号在主菜单/加载页显示，测试频道会追加 `-test` 后缀（仅显示，不写进真实版本字段）。
- **上下游 / 数据流**：站点索引 → 选择当前频道 release → 按哈希同步文件到热更目录 → 校验哈希 → 加载核心 DLL → 初始化 MGCModpack 各子系统。
- **影响范围**：决定这次启动用的是哪份核心 DLL 与配置；清空缓存会移除热更内容但不动玩家放到 `Maps/`、`Mods/` 的包；迁移数据只搬 mod 数据，不动加载器独占目录。

### 3.2 AutoUpdateManager（后台更新）

- **用途**：开机后台更新**本机已经安装**的 mod 与地图包；不会替玩家自动下载从未安装过的包。覆盖官方索引与 **社区清单（`community/index.json`）** 两类来源。
- **适用场景**：站点发布了新版本、玩家已有包（含社区 mod）需要同步、版本门禁需要拒绝旧包。
- **关键配置**：设置 → 通用 → **自动更新（后台更新 mod/地图包）**，默认开启。
- **上下游 / 数据流**：索引中本频道的 pin 版本 + 社区清单 sha256 → 与本地包哈希比较 → 不一致则后台下载（先落私有根缓冲，校验通过后移入 ActiveRoot）→ `.part` 续传并校验 → 全部落盘后 `WhenReady` 放行 → ModManager / MapManager 再加载包。
- **影响范围**：
  - 更新期间包不会提前加载，避免"先加载旧包、新包下次启动才生效"；启动时最多等社区列表 12 秒、等下载落盘 120 秒，超时写日志后放行。
  - 晚到落盘的社区包（列表超时或回调较晚）会补一次 `RefreshScan()`，当前会话即生效，不必重启。
  - 版本门禁会拒绝旧包；公共目录里玩家自行放入的官方包也算"已安装"，不会被误判为缺失；社区包纳入更新的是已安装且 sha 不一致的条目。
  - 更新失败只写日志和提示，不阻塞游戏启动。

### 3.3 MGCConfig 与版本显示

- **用途**：集中提供版本号、主页外观参数、RKS 白名单与运营文案的本地缓存。
- **适用场景**：主菜单版本角标、主页海报色/图片、成绩合法性白名单、"多人联机"等名称显示。
- **关键入口/配置**：站点下发的 `config.json`、`mainpanel.json`、`rks.json` 本地缓存；`Theme` 由设置页单独管理，见 [5.1](#51-thememanager)。
- **上下游 / 数据流**：加载器把配置落盘 → MGCConfig 只读缓存 → 版本角标 / 主页海报 / 白名单消费。
- **影响范围**：改这些配置不需要重编 DLL；白名单变更会影响通关成绩判定，主页配置变更影响海报与统计文字底色。

### 3.4 DebugLogger（诊断日志）

- **用途**：环形缓冲 + 分级/限流 + 异步落盘，生成会话日志、崩溃标记和"问题复现报告"。
- **适用场景**：反馈闪退、加载慢、按钮无响应、配置不生效时收集证据。
- **关键入口**：调试面板的日志等级/容量/报告入口；日志目录跟随当前数据根。
- **上下游 / 数据流**：各模块写日志 → 内存缓冲 → 后台线程写 `session_*.log` → 异常退出留下 `session.lock` 供下次识别为 `crash_*.log`。
- **影响范围**：日志不参与游戏逻辑；开启高等级/大容量会增加磁盘写入，排查完建议恢复默认。

## 4. 存储与配置

### 4.1 MGCStorage

- **用途**：统一管理 mod 侧的数据根与目录布局。
- **适用场景**：把地图/Mod 放到公共目录、切换回私有目录、迁移已有数据、排查"文件放了但读不到"。
- **关键入口**：设置 → 左侧 **存储** → Foldout「地图/Mod 读取目录」→ 公共目录 / 私有目录；默认公共目录，切换后**重启生效**。
- **上下游 / 数据流**：
  - `Mods/` 只读取当前数据根（公共模式 = `/sdcard/MGCModpack/Mods/`，私有模式 = 私有根）；地图包/文件夹地图与通用数据扫描仍兼容公共根 + 私有根（公共优先、同名去重）。
  - 下载缓冲区固定在私有根 `Mods/`，校验完成后移到当前数据根再扫描；`HotUpdate/` 始终在私有根。
  - 当前数据根决定 `Mods/`、`Maps/`、`Cache/`、`MGCModpack/`、`RecordData/`、`Screenshots/` 的实际位置。
- **影响范围**：所有包扫描、配置落盘、榜单缓存、缩略图缓存、日志目录都跟着变；切换不自动搬运已有内容，需要"迁移数据"或手动复制。

### 4.2 ConfigService

- **用途**：按 `类别 / owner / key` 存 XML 配置，内存缓存 + 脏标记批量落盘。
- **适用场景**：主题、自动更新开关、mod 参数、地图包启用状态、单张图"下次启用"等几乎所有持久状态。
- **关键入口**：`Get/Set/Has/Delete` 与 `FlushAll()`；mod 通常通过 `ModBase.SaveConfig()` 间接调用。
- **上下游 / 数据流**：模块调用 `Set` → 标记脏 → `FlushAll` 原子写 XML → 下次启动读回。
- **影响范围**：写一半被杀会损坏配置，所以必须原子写；配置变更会进入问题复现报告，便于回溯"什么时候改了什么"。

## 5. UI、主题与页面

### 5.1 ThemeManager

- **用途**：定义并应用 `default`（经典冰蓝）、`dark`（夜间）、`emerald`（赛博绿）三套主题。
- **适用场景**：玩家在设置页切主题；mod 想让自己 UI 跟随主题取色。
- **关键配置**：设置 → 主题；配置键 `Theme`，取值 `default` / `dark` / `emerald`，即点即生效。
- **上下游 / 数据流**：设置页 → `ApplyTheme` → 写 `Theme` → 主菜单/设置/公告/社区/Mod/地图/关于/调试页统一染色 → 刷新主页统计文字。
- **影响范围与铁律**：
  - 海报/插画**不染色**；顶部按键不跟主题；公告底板全不透明；右上红退出键里 ✕ 为深色。
  - UI 形状统一用 `RoundedRect`；同形状遮罩要照抄 `AddComponent<RoundedRect>()` 的参数。
  - 主页统计文字固定三套：**经典冰蓝 = 黑字 + 白描边；夜间 = 白字 + 黑描边；赛博绿 = 绿字 + 黑描边**。只作用于 `PlayStatistics1/2/3`、`BestRecord`、`winCount`、`bestTime`，右上角 `Player/rks` 不动。
  - 切回默认主题也会显式重刷统计文字，不能依赖"还原原色"顺带处理描边。

### 5.2 UIRegistry / UIInitializer

- **用途**：从 AB 包加载主菜单/暂停面板，注册面板引用，初始化各子系统。
- **适用场景**：启动进入主菜单、mod 需要拿面板引用、插件需要判断面板是否有效。
- **关键入口**：`UIRegistry.MainMenu` / `MainPanel` / `ModPanel` / `MapPanel` / `MGCSettingPanel` / `AnnounceMentPanel` 等；对象销毁后 `Get` 会返回 null，调用方必须判空。
- **上下游 / 数据流**：AB 资源包 → 实例化预制体 → 绑定壳组件 → 注册到 UIRegistry → 各 Manager 取引用并挂 UI。
- **影响范围**：老 bundle 可能没有 `CommunityPanel`，相关功能会静默停用而不是崩溃。

### 5.3 RoundedRect / UIGraphic

- **用途**：`RoundedRect` 负责圆角/胶囊/图标形状与动画；`UIGraphic` 负责把颜色统一写到 Image、RawImage、RoundedRect、Text。
- **适用场景**：搭 mod 设置面板、复刻框架 UI 风格、给自定义控件做主题适配。
- **关键入口**：`AddComponent<RoundedRect>()` 后设置 `TextColor` / `IconColor` / 展开动画参数；颜色统一用 `UIGraphic.SetColor`。
- **上下游 / 数据流**：主题取色 / mod UI 代码 → UIGraphic → 各类 Graphic → 屏幕显示。
- **影响范围**：不要绕过 UIGraphic 直接改 `Graphic.color`，否则 RoundedRect 的填充/文字色不会跟随主题。

### 5.4 ToastStack / VersionBadge / RewardBadge / UserInfoPanelView

- **用途**：轻量提示条、版本角标、通关页徽章、通关页右上角用户信息。
- **适用场景**：mod 加载提示、查看完整版本号、通关页追加自定义信息、读取玩家头像昵称。
- **关键入口**：`ToastStack.Show(text)`、`VersionBadge.Refresh()`、`RewardBadge.SetExtraLine(key, text)`、`UserInfoPanelView.RefreshValues()`。
- **上下游 / 数据流**：各模块事件 → Badge/Toast；`VersionBadge` 读 `dll/version.txt`，`RewardBadge` 读分段计时快照与 RKS 状态。
- **影响范围**：通关页留白 60px；`RewardBadge` 与 `UserInfoPanelView` 的 MarginX/Y 固定，不要随手改。

### 5.5 MGCWatermark（独立组件）

- **用途**：给 mod 加可溯源水印，不依赖核心 DLL 或加密库。
- **适用场景**：需要标注玩家身份或来源的 mod。
- **关键入口**：`Show(key, text)` / `Show(key, text, style)` / `SetText` / `SetColor` / `Hide` / `HideAll`；通过 csproj 链接源码复用。
- **上下游 / 数据流**：mod 主动调用 → 自建 DDOL Canvas → 水印文本；同 key 重复 `Show` 只改文本，不替换样式。
- **影响范围**：Canvas sortingOrder 钳到 `short.MaxValue`；每个方法都带 try/catch + 局部变量，避免被 IL 方法级加密空壳化。

### 5.6 Localization（语言包与本地化）

- **用途**：切换 MGCModpack 界面语言；加载 `.language`（zip：`manifest.json` + `strings.json/txt`）；为每个 mod 维护独立的「原生语言 + 语言层」。
- **适用场景**：玩家在设置 →「语言」切到 English / 中文（原文）；mod 作者给 mod 提供英文/多语言界面。
- **关键入口/配置**：
  - 配置：`ConfigService` → 分类 `MGCModpack` / owner `MGCSetting` / key `Language`，值 `auto` / `zh-CN` / `en-US` 等；
  - MGC 原生语言固定 `zh-CN`，不内置 `zh-CN.language`；核心内置 `assets/Language/en-US.language` 只含 MGC 自身文案（当前 1212 条）；
  - mod 在 `ModBase.NativeLanguage` 声明原生语言（默认 `zh-CN`），`.modpack` 的 `assets/Language/` 下的 `.language` 在包激活时自动注册（即使 mod 未开启也生效）；
  - 语言包 API：`Localization.T/Format/TranslateDynamic`、`TForMod/FormatForMod/TranslateDynamicForMod`、`TForContext/FormatForContext`、`RegisterModLanguageProfile`、`RegisterModLanguagePack*` / `RegisterModLanguagePackFile/Bytes`。
- **上下游 / 数据流**：内置语言包（APK `assets/Language` + `index.json`）+ 热更语言包（`HotUpdate/Language` 或 `language`）→ `Localization.Initialize/ReloadPacks` → `SetLanguage` 落盘 → 触发 `OnLanguageChanged` → 设置页重建、静态标题/档位/排行榜/主页统计刷新；mod 语言层按当前语言与 `NativeLanguage` 判定。
- **影响范围与铁律**：
  - 代码层本地化，不做运行时全场景 Text 扫描（无每帧/定时开销）；新写 UI 文案必须走 `UIControls` 或 `Translate*`；
  - 动态内容（公告正文、关于描述、社区资源名称/描述、Mod 管理列表）不翻译；
  - 改语言包后不需要重启：设置页「重新扫描语言包（热更新）」即可；详细格式与接入见 [12 · 语言包](12-语言包.md)。

## 6. Mod 与扩展框架

### 6.1 ModpackManager / ModManager / ModBase

- **用途**：从 `.modpack` 发现、解密、加载 mod DLL，管理 mod 注册、启停、生命周期与配置。
- **适用场景**：玩家启用/停用 mod，开发者写 mod 并注册动作、快捷键、设置项。
- **关键入口/配置**：
  - 包内 `manifest.json`：运行时实际读取 `name` 和 `version`；`entryDll` / `encrypted` / `minModpackVersion` 当前不读取，DLL 实际遍历 `libs/*.dll`，加密看 `MGCE` 文件头。详见 [10](10-Modpack详解.md)。
  - `ModBase.RegisterAction` / `RegisterShortcut` / `SaveConfig`；`HotReload` 默认 `false`。
- **上下游 / 数据流**：`Mods/*.modpack` → 读 manifest → 去重 → 版本门禁 → 解密并解压到内存 → `Assembly.Load` → 反射实例化 `ModBase` 子类 → `RegisterMod` → 建设置 UI / 游戏内 UI → 逐帧驱动。
- **影响范围**：停用非热重载 mod 只改 `WillBeEnabled`，下次启动才真正卸载；`modpacks.changed` 会同时刷新 Mod UI、成绩白名单和诊断记录。

### 6.2 Mod UI 与 ModActionGate

- **用途**：渲染 Mod 列表与每个 mod 的设置页；在菜单/通关页按规则屏蔽 mod 操作。
- **适用场景**：玩家开关 mod、进入主菜单或通关页时收起 mod 浮层、快捷键需要临时隐藏。
- **关键入口**：Mod 页 →「Mod 管理 / 密钥管理」；`ModActionGate.NotifyGuards()`；mod 侧 `SetShortcutsHidden(bool)`。
- **上下游 / 数据流**：`modpacks.changed` 或场景切换 → `ModUIManager.EnsureBindingsAndRefresh(force)` → 重建列表 → `ModActionGate` 通知注册过的 mod 收起自己的 UI。
- **影响范围与铁律**：**绝不整体 `ModUIRoot.SetActive(false)`**——那里还挂着 mod 设置页列表；只通知守卫 mod 隐藏自己的 `uiRoot`。列表刷新只走统一入口，避免重复建行。

### 6.3 ShortcutManager

- **用途**：绑定/拖动/编号快捷键，支持显示条件、长按回调、临时视觉状态与按 mod 全局隐藏。
- **适用场景**：给 mod 动作绑键、只在特定条件下显示按键、临时隐藏全部快捷键、给按键挂长按操作（如取消待确认态）或高亮打勾反馈。
- **关键配置**：布局存 `<私有根>/state/shortcuts_v1.json`（`CurrentVersion=5`，记录基准分辨率 1920×1080，坐标按比例派生不回写）；新建按键默认透明度 50%、默认图标显示、默认不启用全局总开关，玩家需在设置页「显示快捷键」手动打开。
- **上下游 / 数据流**：`ModBase.RegisterShortcut(..., visibleWhen)` → 返回 `ModShortcutHandle`（`SetVisible` / `SetVisibleWhen` / `SetPosition` / `SetAction` / `SetVisualState` / `SetLongPress`）→ ShortcutManager 每帧求值 → 浮层按快照重建 → `ModActionGate` 决定是否显示。
- **影响范围**：全局隐藏按 mod 名引用计数，全部撤销才恢复；底层走 `ModActionGate`，不碰任何 mod UI 根节点；卸载 mod 自动撤销。长按阈值约 0.6 秒；`SetVisualState(true)` 是临时绿底打勾外观，不落盘。

## 7. 地图与场景

### 7.1 MapManager / MapPackManager / MapUIManager

- **用途**：扫描内置地图、文件夹地图、ZIP 地图包；管理启用状态、缓存、解压、缩略图与地图页显示。
- **适用场景**：玩家放地图包、开关地图包、进地图页选图、开发者调试文件夹地图。
- **关键配置/入口**：
  - 地图包：`Maps/*.mappack` / `*.zip`，包内 `manifest.json`；状态写在地图包状态文件，默认未启用。包内 `entryDll` **有效**，会据此加载并注册 `MapBase` 子类。
  - 单张图：`WillBeEnabled` 表示"下次启动生效"；地图页卡片会直接提示。
  - 缓存：`Maps/Cache/<包名>/` 与 `.extracted` 内容指纹；指纹一致不重解、不删缓存。详见 [09](09-Mappack详解.md)。
- **上下游 / 数据流**：地图包/文件夹地图 → 扫描 → 版本门禁 → 注册到 MapManager → 首次进地图页触发后台解压 → 写 `.extracted` → 缩略图预热 → 地图页渲染。
- **影响范围与铁律**：
  - 重复进地图页只在"外部地图有变化"时重扫；后台解压期间禁止读缓存缩略图，否则会踩文件占用。
  - 文件夹地图排在包图后面；只给列表副本排序，不改注册表内部顺序。
  - 页面切换动画保持原样，加载遮罩另走地图加载界面。

### 7.2 MapSceneLoader / MapApplyOptions

- **用途**：Additive 加载地图 `.scene`，挂 `PlayerStart`，隐藏原版地图物体，应用相机/雾/阴影/分段。
- **适用场景**：玩家选好地图后进入游戏；开发者做地图包时配置场景选项。
- **关键入口**：`Map.Load()` → `MapSceneLoader.Load()`；场景旁的 `.txt` / `.mdata` 提供选项，键大小写不敏感，缺文件不报错。
- **上下游 / 数据流**：地图包缓存 → AB/场景文件 → Additive Scene → 原版物体隐藏 → 分段计时初始化。
- **影响范围**：原版地图不碰相机；Pogostuck 不开树视角；其余官方图启用树视角。加载早期禁止同步切图，需等主菜单就绪后延迟应用。

### 7.3 MapLoadScreen（地图加载遮罩）

- **用途**：地图加载期间显示黑色遮罩与「正在加载地图… 地图名」提示，并把 `Time.timeScale` 持续压回 0，加载完成后恢复 1 并渐变为透明撤除。
- **适用场景**：玩家切换到外部/地图包场景时的加载过渡，避免黑屏或误操作。
- **关键入口**：`MapLoadScreen.Begin(mapName)` / `Tick()` / `Finish()`；由 `MapManager` 在加载开始/每帧/结束时驱动。
- **上下游 / 数据流**：加载开始 → `Begin` 建遮罩（只遮游戏画面，不遮 UI，提示居中偏下）→ 每帧 `Tick` 持续压 `timeScale=0` 并刷新省略号 → 加载完成 `Finish` 恢复 `timeScale=1` 并淡出。
- **影响范围**：遮罩只覆盖游戏画面层，不影响 MGC 面板 UI；超时安全兜底会强制恢复 `timeScale`；提示文案走 `Localization.T("正在加载地图…")`。

## 8. 包与资源

### 8.1 Mappack（地图包）

见 [09 · Mappack 地图包详解](09-Mappack详解.md)。这里只强调它在全景中的位置：

- **用途**：把一个或多个地图及代码打成分发包，支持缓存、内容指纹、后台解压和缩略图。
- **适用场景**：正式分发自制地图、避免每次进地图页重解 38MB、在公共目录放官方图。
- **上下游 / 数据流**：下载或玩家放置 → `Maps/` → 扫描/注册 → `Maps/Cache/<包名>/` → 场景加载 → 地图页显示。
- **影响关系**：与 AutoUpdateManager 共享版本门禁；与 MGCStorage 共享数据根；与 SegmentTimerManager 通过 `RKSWhitelistManager.GetCurrentRunKey()` 关联成绩归属。

### 8.2 Modpack（mod 包）

见 [10 · Modpack mod 包详解](10-Modpack详解.md)。这里只强调它在全景中的位置：

- **用途**：把一个或多个 mod DLL 与资源打成分发包，支持 MGCE 加密、缓存、启停和版本门禁。
- **适用场景**：玩家安装社区 mod、开发者分发整合包、密钥管理与溯源水印。
- **上下游 / 数据流**：下载或玩家放置 → `Mods/*.modpack` → 读 manifest → 解密/缓存 → 加载 DLL → 注册 mod → UI / 快捷键 / Hook。
- **影响关系**：与 ShortcutManager、ModActionGate、RKS 白名单和诊断记录直接相连；`modpacks.changed` 是它们共同的刷新信号。

### 8.3 AB 资源包

见 [05 · AB 资源包](05-AB资源包.md)。这里只强调它在全景中的位置：

- **用途**：提供框架 UI 预制体与模板，文件可直接下载解包核对。
- **适用场景**：mod 复用设置页/按钮/药丸等控件，搭与主程序一致的界面。
- **上下游 / 数据流**：`bundle/*.unity3d` → 加载 → `ShellBinder.Bind` 还原自定义组件 → UI 实例化 → ThemeManager 染色。
- **影响关系**：AB 包版本号与核心 DLL 独立；自定义 MonoBehaviour 的程序集名必须是 `MGCModpack`，否则组件被丢弃。

## 9. 社区、榜单与成绩

### 9.1 CommunityManager

- **用途**：管理社区页的两个渠道——**资源**与**排行榜**；合并官方包与社区包，提供搜索、分类过滤与下载入口。
- **适用场景**：玩家搜索资源、按来源筛选、下载 mod/地图包、查看排行榜、从榜单切回资源。
- **关键入口**：社区页左侧「资源 / 排行榜」渠道栏；资源页顶部有**搜索框 + 分类按钮（全部 / 官方 / 社区）**，搜索词与分类实时过滤行；网盘分类入口已移除（旧网盘链接不再在资源页展示）；默认资源页。
- **上下游 / 数据流**：官方清单 + 社区清单（GitHub releases 镜像同步到 `mod/community/`）+ 网盘备用清单 → 合并去重（官方优先）→ 搜索/分类过滤 → 资源列表；切到排行榜 → 隐藏资源内容区 → 显示 RankPanel。
- **影响范围与铁律**：进排行榜时资源页要**真隐藏**（不是被榜单底板盖住），但左侧渠道栏保留；切回资源页恢复列表。老 bundle 没有社区面板时整类静默停用；mod 描述自动换行显示。

### 9.2 RankPanelManager

- **用途**：在社区页内用原生 UGUI 显示排行榜，不开 WebView、不打开外部浏览器。
- **适用场景**：玩家看榜单、切平台、切排序、刷新。
- **关键配置**：数据源 `CGOIRankList/data.json`，先下载到 `<ActiveRoot>/Cache/ranking_data.json` 再解析；默认平台筛选 **Mobile（Android + iOS）**，默认时间升序；一次最多渲染 100 行。
- **上下游 / 数据流**：下载 JSON → 本地缓存 → 解析/平台归一/按玩家取最好成绩 → 筛选排序 → 渲染行。
- **影响范围**：数据口径与 CGOIRankList 网页一致；带 `*` 的争议成绩会沉底并标记；WebView 方案会因渲染/合成卡死而不可用，不要回退到 WebView。

### 9.3 PlayStatisticsManager

- **用途**：主页游玩统计（游玩时长/重开/通关/今日最佳）、8 周热力图、追赶排行榜。
- **适用场景**：玩家看自己的游玩数据，把本机 PB 插进榜单窗口对比。
- **关键入口**：主面板右侧统计文字；`PlayHeatMapPanel` 内的追赶榜。
- **上下游 / 数据流**：`win.check` / `win.done` Hook → 更新统计与最佳成绩 → 读分段计时的 `IsRunScored` → 决定是否刷新今日最佳 → 写配置。
- **影响范围**：回档局不计入今日最佳；右上角 `Player/rks` 不属于本模块，不受主题统计配色影响。

### 9.4 SegmentTimerManager

- **用途**：分段计时、分段/总 PB、破纪录锁定、对比基线冻结、通关页独立快照。
- **适用场景**：玩家冲 PB、看分段差值、存档回档后继续跑。
- **关键配置/入口**：游戏内由 `SplitsTimerView` 显示；通关页 `Create(..., forceNew:true)` 建独立副本；`IsRunScored` 表示本局是否计成绩。
- **上下游 / 数据流**：游戏计时器 `timePlayedThisGame` → 单例更新 → `RunSplitsArchive` 快照 → 通关页独立副本显示；PB 写入按"分段 PB / 通过时间 PB / 总 PB"互斥规则。
- **影响范围**：
  - 单局 PB 与分段 PB 使用不同基线，颜色只是显示，不决定成绩。
  - 存档 mod 回档后调用 `RestartRun(scored:false, ...)`，本局不计成绩、不刷 RKS。
  - 游戏内表格按屏幕高度缩放；通关页表格用 1080 基准固定物理尺寸。

### 9.6 RKS 与 B50 等效 RKS 表

- **用途**：`RKSManager` 记录默认地图的计成绩通关，维护 B1–B50 五十个槽位、长线 RKS（等效 RKS）与峰值 RKS；主菜单点击右上角头像可生成 B50 长图。
- **计分（v3）**：单局最终得分 = 基础分（10 段基准公式，上限 16.75）+ 时间差值分；按总用时从慢到快给偏低的快局补最小差值，使最终得分随通关用时严格递减，B1–B50 仍按得分排序。
- **B50 长图**：`MGC.UserInfo` 的 `B50Data` 采集快照，`B50ImageRenderer` 用屏幕外 WorldSpace UGUI 画布 + 正交相机分片渲染（4770×3102，5 排 × 10 张卡片），`B50PngWriter` 流式写 PNG，`B50Manager` 负责头像点击与进度浮层；输出到 `MGCModpack/UserInfo_RKS/B50_<时间>.png`。
- **影响范围**：不改变原有白名单 / 默认地图 / 计成绩局校验；不直接修改游戏结算与分段计时；旧存档 v2→v3 在载入时自动重算一次。
- **详见**：[14 · B50 等效 RKS 表与 RKS v3 计分](14-B50等效RKS表.md)。

### 9.5 存档支持

- **用途**：抓取/放回一帧物理状态，供存档 mod 做回档。
- **适用场景**：玩家存读档练习、回档局冲分段。
- **关键入口**：`SaveLoadMod` 通过游戏 `References.Saviour` 的 `Save/Load` 接口操作；不要自己解析 `SaveGame0/1` 原始文件。屏幕浮层提供「存档」「读档」两个快捷键（默认位置可在设置 → 快捷键自定义）：存档键单击临时存档并变绿打勾，再点一次确认覆盖，长按取消并复原；读档键单击即读。
- **上下游 / 数据流**：Saviour 物理状态 → 内存快照 → 放回游戏 → 通知分段计时"本局不计成绩" → 通关卡点补算；临时存档文件位于 `<ActiveRoot>/Mods/存档/save.txt`，启动时会把旧路径 `MGCModpack/存档/save.txt` 一次性迁移（新位置已有时保留新档）。
- **影响范围**：项目自己不写原版存档文件；`saviour` 修复只清理 PlayerPrefs 里的双重 URL 编码与尾随垃圾，不改原版、不改存档结构；读档后 `SegmentTimerManager.RestartRun(scored:false, ...)` 本局不计成绩。

## 10. 常见链路速查

| 你想做什么 | 经过的模块 | 关键注意事项 |
|---|---|---|
| 装一个社区 mod | 社区资源页 → ModpackDownloader → ModpackManager → ModManager → Mod UI / 快捷键 | 更新只影响已安装内容；旧包会被版本门禁拒绝 |
| 放一个地图包 | 公共目录 `Maps/` → MapManager 扫描 → 首次进地图页后台解压 → 选图 → 下次启动生效 | 包内 `entryDll` 有效；指纹一致不重解 |
| 切主题 | 设置页 → ThemeManager → 各页面 + 主页统计文字 | 右上角 Player/rks 不动；默认分支也要重刷统计描边 |
| 看排行榜 | 社区页 → RankPanelManager → 下载 JSON → 缓存 → 解析 → 100 行 | 默认 Mobile；不抓网页、不用 WebView；资源页真隐藏 |
| 回档冲 PB | SaveLoadMod → SegmentTimerManager（scored:false）→ 通关页快照 | 不计成绩局不写 PB、不刷 RKS |
| 切公共/私有存储 | 设置页「存储」→ MGCStorage.ActiveRoot → 所有数据目录 | 重启生效；不自动搬运；HotUpdate 永远私有 |
| 排查启动异常 | 加载页四键 + 会话日志 + 问题复现报告 | 日志目录跟随当前数据根；离线模式只影响启动同步 |

## 12. 工具箱与补丁包（客户端外部工具）

- **MGCModpack 工具箱（安卓 APK，1.3）**：独立于游戏运行；读取 GitHub Releases 最新补丁 zip，与本机 1.9.2 原版 APK 合并并做 V1 签名，输出可安装 APK；还负责本地地图/Mod 开关与导入、云端链接下载、设备信息、GitHub Pages 连通性与自更新。详见 [13 · MGCModpack 工具箱](13-MGCModpack工具箱.md)。
- **补丁 zip**：GitHub Releases 只发 `MGCModpack<短版本>.zip`（相对 1.9.2 原版的差异文件），不同版本构建号更新覆盖同一个 beta.6 Release；补丁源文件在仓库 `release-patch/<版本(构建号)>/`。详见 [06 · 发布机制简介](06-发布机制简介.md)。
- **版权边界**：工具箱与补丁都不含游戏本体；1.9.2 原版 APK 需要玩家自行合法获取；禁止再分发合成后的 APK。详见 [00 · 安装与版权](00-安装与版权.md)。

## 11. 相关文档

- [01 · 快速开始](01-快速开始.md)
- [04 · Mod 开发契约](04-Mod开发契约.md)
- [05 · AB 资源包](05-AB资源包.md)
- [08 · 方法功能详解](08-方法功能详解.md)
- [09 · Mappack 地图包详解](09-Mappack详解.md)
- [10 · Modpack mod 包详解](10-Modpack详解.md)
- [06 · 发布机制简介](06-发布机制简介.md)（概念层，不含内部命令）
- [12 · 语言包与本地化](12-语言包.md)
- [13 · MGCModpack 工具箱](13-MGCModpack工具箱.md)
- [14 · B50 等效 RKS 表与 RKS v3 计分](14-B50等效RKS表.md)
- [00 · 安装方式、补丁包与版权说明](00-安装与版权.md)
