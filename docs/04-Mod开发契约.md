# 04 · Mod 开发契约



> 界面语言包（`.language`）与 mod 自定义语言包接口见 [12-语言包](12-语言包.md)。

> 这是"怎么写一个不出事的 mod"的约定集合。API 签名见 [02](02-MGCModpack-API.md)，游戏侧引用见 [03](03-Assembly-CSharp-API.md)。
> 本文的规则多数来自踩坑记录，**违反会导致 mod 被禁、UI 消失、存档损坏或崩溃**。

## 目录

- [生命周期](#生命周期)
- [版本与白名单](#版本与白名单)
- [Mod UI 显隐铁律](#mod-ui-显隐铁律)
- [配置读写](#配置读写)
- [快捷键契约](#快捷键契约)
- [Hook 与事件](#hook-与事件)
- [文件存储契约](#文件存储契约)
- [主题与 UI](#主题与-ui)
- [语言与本地化契约](#语言与本地化契约)
- [modpack 与分发](#modpack-与分发)
- [常见崩溃与规避](#常见崩溃与规避)

---

## 生命周期

### 回调顺序

```
Load()  →  OnLoad()  →  RegisterEvents()
   [启用态]  Update / FixedUpdate / LateUpdate / OnGUI / OnSceneLoaded
Unload() →  OnUnload() → UnregisterEvents() → ModActionRegistry.UnregisterAllOf(Name)
                        → ShortcutManager.UnregisterModShortcuts(this) → SaveConfig()
```

- `OnLoad()`：注册动作/快捷键/事件、读配置。
- `OnUnload()`：释放资源、退订事件（或用 `UnsubscribeAll()`）。
- `OnModEnabled()` / `OnModDisabled()`：玩家在游戏内开关 mod 时调用。
- `Update(float dt, GameObject player)`：每帧；`player` 可能为 null（加载期），用前判空。
- `OnGUI(float dt, GameObject player)`：IMGUI 绘制。注意与 UGUI 是两套系统。
- `OnSceneLoaded(Scene scene, LoadSceneMode mode)`：场景切换。

### 必须 override 的属性

```csharp
public override string Name { get { return "唯一名字"; } }              // 白名单/存档按它识别
public override string ModVersion { get { return "1.0.0"; } }
public override string SupportedModpackVersion { get { return "1.28.0"; } }
public override string Description { get { return "说明"; } }
```

**`Name` 是身份**：白名单、配置目录、mod 间查找都用它。改名等于新 mod，旧配置不会迁移。

### 热重载

`HotReload` 属性为 true 时，mod 卸载后重新加载。`Unload` 里的清理必须彻底（事件、快捷键、隐藏请求），否则重载后残留。

---

## 版本与白名单

- `SupportedModpackVersion` **只比第一段**（如 `1.28.0`），写错会让 mod 被门禁禁用。
- RKS 白名单分两类：
  - **计成绩白名单**（`MGCConfig.DefaultWhitelistMods` / 站点 `config/rks.json`）：里面的 mod 通关计成绩。
  - **工具中立**（`RKSWhitelistManager.ToolNeutral`）：如"存档"，只在 `GetCurrentRunKey()` 排除；`EvaluateMods()` 不排除，所以回档局通关不计 RKS。
- 当前计成绩白名单 12 项：游戏计时器、快速出罐、无背景、锤子轨迹、帧率监控、玩蛇计数、自定义背景、自定义皮肤、光标美化、触摸可视化、性能优化、**多人联机**。
- 想进白名单：改源码 `MGCConfig` + 站点 `config/rks.json` 两处（改名也两边同改），否则漂移。

---

## Mod UI 显隐铁律

> **这是用户反复强调的第一铁律，违反必被打回。**

1. **只用 `ModActionGate` 通知守卫 mod 隐藏自己的 uiRoot**：
   ```csharp
   protected override void OnLoad()
   {
       ModActionGate.RegisterMenuGuard(Name, blocked =>
       {
           if (uiRoot != null) uiRoot.SetActive(!blocked);  // 只动自己的 uiRoot
       });
   }
   ```
2. **绝不整体 `ModUIRoot.SetActive(false)`**——那是所有 mod UI 的共同父节点，关掉会把设置页列表一起藏了。
3. 菜单打开、通关页都算屏蔽，`ModActionGate.IsBlocked(Name)` 已包含这两种来源，不用自己判断。
4. 手动屏蔽用 `ModActionGate.SetBlocked(Name, true/false)`；恢复时记得撤销。

### 快捷键的显隐

- 显示自己 UI 时想隐藏所有快捷键：调 `SetShortcutsHidden(true)`（ModBase 封装），关闭时 `SetShortcutsHidden(false)`。
- 底层是按 mod 名引用计数（`ShortcutManager.SetAllShortcutsHidden`），多个 mod 互不覆盖；`Unload` 自动撤销。
- 它走 `ModActionGate` 守卫，**不碰任何 mod 的 UI 根节点**。

---

## 配置读写

### 框架托管配置（推荐）

```csharp
// 收集当前值（SaveConfig 时框架调用）
protected override void CollectConfig()
{
    SetConfig("showFps", showFps);
    SetConfig("textScale", textScale);
    SetConfig("color", "#FFFFFF");
}

// OnLoad 里读回
showFps = GetConfig("showFps", true);
textScale = GetConfig("textScale", 1.0f);
color = GetConfig("color", "#FFFFFF");
```

`SetConfig`/`GetConfig` 有 int/float/bool/string 四个重载，带默认值。配置随 mod 存到 `MGCStorage` 的数据区，卸载时 `SaveConfig()` 自动调用。

### 自定义文件（大配置）

用 `MGCStorage.ModWriteTextAtomic` / `ModReadText`，见 [文件存储契约](#文件存储契约)。

---

## 快捷键契约

完整 API 见 [02 快捷键](02-MGCModpack-API.md#快捷键)。这里只讲约定：

1. **先注册动作再注册快捷键**：
   ```csharp
   RegisterAction("timer.splits", "分段表", handler, "assets/shortcuts/splits.png");
   _h = RegisterShortcut("splits.main", "timer.splits", 72f, 520f);
   ```
2. **key 本 mod 内唯一**；与 mod 名拼成跨重启稳定身份（`OwnerMod/OwnerKey`）。用户改编号/拖位置后仍能找到同一项。
3. **初始位置只在第一次创建生效**，用户拖过之后以用户位置为准。
4. **用户删掉的键不再自动重建**（记入 `ClaimedKeys`）。
5. **显示条件只做轻量判断**（每帧求值），翻转时浮层才重建。
6. **全局快捷键默认关闭**——用户要在设置页手动开；别假设你的键一定显示。
7. **别搞"关功能→按键自隐→点不回来"死结**：TimerMod 曾踩过，后来移除了随功能开关自隐，保留 `SetVisible` API 但不滥用。
8. 显示条件回调里若抛异常，框架按"不显示"处理并告警，不会崩。
9. **长按与视觉反馈（2026-12）**：句柄支持 `SetLongPress(Action)`（按住约 0.6 秒触发，传 `null` 清除）和 `SetVisualState(bool)`（临时绿底打勾外观，不落盘，用于待确认态）。`SaveLoadMod` 的「存档」键就是：单击变绿打勾，再点确认覆盖，长按取消复原；「读档」键单击即读。
10. **新建快捷键默认值**：透明度 50%、显示图标、关闭全局总开关；布局坐标以 1920×1080 为基准按屏幕比例派生显示，不要把当前屏幕像素直接回写当基准。

### 快捷键图标怎么安排（最常问）

图标通过 `RegisterAction(id, title, handler, iconPath)` 的第四个参数传入，最终由 `ShortcutCatalog.GetIcon()` 加载。**有两条完全不同的路径，取决于图标是谁的**：

| 图标归属 | `iconPath` 写法 | 实际文件放哪 | 加载器 |
|---|---|---|---|
| mod 自己的（绝大多数情况） | `"assets/shortcuts/xxx.png"`（**相对 .modpack 包内的路径**） | 塞进你的 `.modpack` zip 里的 `assets/shortcuts/xxx.png` | `ModpackManager.GetCachedAssetPath(packName, rel)` → 从缓存目录读（经 `../` 越界校验） |
| 框架内置（mod 一般不用） | `"Icons/xxx.png"` | APK 冻结层 `assets/Icons/`，打 APK 时由 `03_构建/icons/` 塞入，**不随热更分发** | `BuildApkAssetUrl(rel)`，失败再回退开发期 `<root>/hotupdate/assets/` |

要点与坑：

1. **mod 图标写包内相对路径，不要写设备绝对路径**。加载时框架按你的 modpack 名解析到缓存目录，路径含 `..` 会被安全校验直接拒绝（返回 null→无图标 + 日志告警）。
2. **必须把图片真的打进 `.modpack`**，只写路径不放文件 → 日志 `找不到图标文件`，按钮显示文字兜底。
3. 支持扩展名：`.png / .jpg / .jpeg / .bmp`（图标加载以实际读取为准）。建议 **PNG 透明底、正方形**；浮层按钮会把它缩放到按钮大小，像素图标建议 64×64 以上。
4. **图标是纯色形状 + alpha**（内置图标是纯黑实心，深色主题靠 `LoadSpriteTinted` 按 alpha 重着色）。若你的图标本身带多种颜色，染色后会统一成目标色——这是设计如此，不是 bug。
5. 不想给图标就传 `null` 或空串：按钮只显示文字，不会报错。
6. 内置可用图标（仅框架自身用，mod 可参照命名风格）：`Icons/` 下有 `home / map / mod / settings / newgame / info / tune / debug / community` 等。
7. 改了图标文件要**重新打包 modpack 并更新版本号**，否则版本门禁会让改动不生效（见 [modpack 与分发](#modpack-与分发)）。
8. **边界**：APK 冻结层 `assets/Icons/` 只放核心内置按键图标（如 `newgame.png`），**不得**混入任何 mod 专属图标；mod 图标一律放进自己的 `.modpack` 的 `assets/` 下。

---

## Hook 与事件

```csharp
protected override void RegisterEvents()
{
    HookBus.On("win.check", OnWinCheck);
}
protected override void UnregisterEvents()
{
    HookBus.Off("win.check", OnWinCheck);
}
```

- `UnregisterEvents()` 由 `Unload` 自动调用；也可用 `UnsubscribeAll()` 一次性退订。
- 用 `HookSites` 里的常量名，别硬编码字符串。
- 常用站点：`win.check`（通关判定）、`win.done` 等，完整列表见 `MGC.Hooks.HookSites`（[02 附录](02-MGCModpack-API.md#附录-a完整类型签名索引)）。
- 事件回调里别做重活/阻塞，尤其 `win.check` 在主线程关键路径。

---

## 文件存储契约

1. **一律走 `MGCStorage`**，别自己拼路径。玩家可能选公共目录 `/sdcard/MGCModpack` 或私有目录，框架会自动跟 `ActiveRoot` 走。
2. 写文件用原子写（`ModWriteTextAtomic` / `WriteAllTextAtomic`），避免半截文件。
3. 目录/文件名别带 `..`、`/`、`\`、`:`，会被 `SafeChildPath` 清洗成 `_`。
4. 写入越界会被 `ModWriteGuard` 拦截并记录（`CheckOutOfScope` / `AuditOutOfScope`）——这是全盘权限安全加固，别试图绕过。
5. 公共模式无权限时会回退私有（`PublicRootFallback`），别假设一定在公共根。

---

## 主题与 UI

用户硬规则（务必遵守）：

1. **默认浅色主题 = 白字**（设置页/社区卡片/已下载）；深色/翡翠主题激活项才深墨字。
2. 海报/插画**不染色**；顶部按键不跟主题。
3. 公告面板底板完全不透明（根 RoundedRect 1520×980 + MainPanel/contentView/Viewport 纯白 alpha=1）；标题栏跟主题；右上红退出键圆底红、**里面 ✕ 深色**；左列薄荷药丸字深墨色。
4. 社区页已下载只用文字，不刷 DownloadedTint 蓝底。
5. **UI 形状都是 RoundedRect**；同形状遮罩要 `AddComponent<RoundedRect>()` 抄参数。
6. 通关页留白 60px：`RewardBadge` anchoredPosition=(60,-60)；`UserInfoPanelView` MarginX/Y=60。
7. `Canvas.sortingOrder` 是 16 位有符号，顶到最高用 32767（超限溢出成负数被盖住）。
8. 社区页「排行榜」用 `RankPanelManager` 的**原生 UGUI 榜单**，不开 WebView、不 `OpenURL` 打断游戏（老 bundle 无面板才回退浏览器）。榜单只占内容区，保留左侧「资源 / 排行榜」渠道栏；进入排行榜时资源页会真隐藏，切回资源再恢复。数据源是下载 `data.json` 到本地缓存再解析，默认筛选移动端（Android + iOS）；一次最多渲染 100 行。

---

## 语言与本地化契约

> 完整格式、API 与接入示例见 [12 · 语言包与本地化](12-语言包.md)。这里只列 mod 作者必须遵守的规则。

### 原生语言与语言包

1. **声明原生语言**：`public override string NativeLanguage { get { return "zh-CN"; } }`（默认 `zh-CN`，原生英文 mod 写 `en-US`）。当前 MGC 生效语言 == `NativeLanguage` 时框架不翻译该 mod 的任何文字；原生英文 mod 不需要做英文翻译；
2. **自带语言包放 `.modpack`**：
   ```text
   MyMod.modpack
   ├── manifest.json
   ├── libs/MyMod.dll
   └── assets/Language/
       └── en-US.language    # 原生中文 mod 的英文翻译；原生英文 mod 可放 zh-CN.language
   ```
   `.language` 是 zip，根目录放 `manifest.json` + `strings.json`/`strings.txt`；`.modpack` 激活时 `ModBase.EnsureLanguageRegistered()` 自动扫描 `assets/Language/`、`assets/language/`、`Language/` 并注册为 mod 语言层（即使 mod 未开启也生效），`.modpack` 停用/移除时注销；
3. **UGUI 自动翻译**：`OnCreateModSettingUI` 的设置区已自动挂 `ModTextScope`；用 `UIControls.Create*` 创建的文字/按钮/开关/折叠项传入的原文会自动按本 mod 语言层翻译。自建面板根节点调用 `AttachLanguageScope(root)`；
4. **IMGUI / 直接写 Text / 动态拼接**：必须显式调用 `Translate(key)` / `TranslateFormat(key, args)` / `TranslateDynamic(text)`；不要把中文拆开拼接后用 `Translate` 查片段，应把完整模板作为 key 并用 `TranslateFormat`；
5. **只在 mod 自己的语言层查词**：MGC 基础语言包不会覆盖 mod 翻译，mod 的语言层也不会污染 MGC 界面；原生语言一致时保留原文；
6. **动态内容不翻译**：公告、关于页描述、社区资源名称/描述、Mod 管理列表等是动态内容，保持原文；mod 的 `Name`/`Description` 通过 mod 语言包里的原文 key 翻译，`Name` 本身不要改；
7. **`.modpack` 自带语言包也属于包内容**：修改后重新打包并 bump `manifest.version`，在测试机切换 English / 中文（原文）验证。

### 官方参考

- 官方整合包 `MGCModpack.modpack` 1.2.29 自带 `assets/Language/en-US.language`（526 条），包含全部官方 mod 的名称/简介/设置项/HUD/IMGUI 文案；变速齿轮 `GearNTMod.modpack` 1.0.3 自带 7 条英文词条；
- MGCModpack 自身原生语言为中文 `zh-CN`，不内置 `zh-CN.language`；核心内置语言包 `en-US.language` 只包含 MGC 自身文案（1212 条）。

### 常见语言问题

| 现象 | 原因 / 解决 |
|---|---|
| mod 设置页还是中文 | 当前语言是否等于 `NativeLanguage`；`.language` 是否在 zip 根目录；key 是否与界面原文逐字符一致；是否用了 `UIControls` |
| 自建 UGUI 不翻译 | 根节点调 `AttachLanguageScope(root)`，内部用 `UIControls` 或对 `Text.text` 调 `Translate` |
| IMGUI/HUD 不翻译 | `OnGUI`/`GUI.Label`/`GUILayout` 不会自动翻译，需改 `Translate`/`TranslateFormat` |
| 变量没替换/显示一半 | 语言包模板是否包含 `{0}` 等占位符且 key 完整一致；动态拼接改用 `TranslateFormat` |
| 词条注册日志没出现 | 检查 `.modpack` 是否重新打包并 bump 版本；日志搜索 `[Language] mod「...」自动注册` |

---

## modpack 与分发

`.modpack` 是 zip，完整结构、目录、状态文件和加载流程见 [10 · Modpack 详解](10-Modpack详解.md)：

```
MyMod.modpack
├── manifest.json
└── libs/
    └── MyMod.dll        (+ 你的运行时依赖，如 IlVault.dll)
```

`manifest.json` 字段：`name` / `version` / `author` / `description` / `entryDll` / `encrypted` / `minModpackVersion`。其中当前运行时**不读取** `entryDll` / `encrypted` / `minModpackVersion`——DLL 按 `libs/*.dll` 全扫，加密看 `MGCE` 文件头，版本门禁看 `version` 与站点清单。

**分发渠道**：
- 站点社区源 / 网盘源（走 `CommunitySource` / `NetdiskSource`）。
- QQ 群分发（官方地图包已下架站点）。
- 加密分发（IL 方法级加密工具见私有仓 `IL加密方案.md`）。
- 语言包随 `.modpack` 的 `assets/Language/*.language` 一起分发；也可用 `RegisterLanguagePack*` 在代码里注册少量词条。

**版本门禁**：modpack 版本与站点清单版本不符会被拒绝加载；改 mod 侧要同步更新站点上对应的 modpack 与清单版本，否则改动不会生效。概念见 [06](06-发布机制简介.md)。

---

## 常见崩溃与规避

| 现象 | 原因 / 规避 |
|---|---|
| Mod 页看不到 mod | DLL 里没有 `ModBase` 子类，或 mod 未启用，或包被版本门禁 / 白名单拒绝 |
| 加载即崩 / SIGSEGV | 把 `MGCModpack.dll`/`Assembly-CSharp.dll` 打进包；或启动早期同步 `LoadEnabledMap()`（包内图要等 MainMenu + 30 帧） |
| 设置页列表消失 | 整体 `ModUIRoot.SetActive(false)` 了——用守卫只藏自己 uiRoot |
| 快捷键点不动 | 有更高 sortingOrder 的 UI 盖住；浮层每秒重算排序 |
| 快捷键不显示 | 全局开关默认关；或菜单/通关页屏蔽；或显示条件返回 false |
| 存档读不回 | 自己解析 saviour 双重编码文件——用 `SaveGameGuard`/`References.Saviour` |
| 通关不计成绩 | mod 不在计成绩白名单；或回档局（`ToolNeutral`） |
| 事件回调空引用 | 卸载时没退订；用 `UnsubscribeAll()` |
| 文件写一半坏掉 | 用了 `File.WriteAllText` 而非原子写 |
| 权限崩溃 | 自己拼 `/sdcard` 路径；用 `MGCStorage` 自动跟 ActiveRoot |
| C# API 报错 | 用了 C# 8+ 语法 / net35 不支持的 API |

---

## 参考实现

项目内置 mod（按需读源码，私有仓 `01_源码/Modpack_src/MGC.Modpack/`）：

- `TimerMod.cs` — 动作/快捷键/分段表 + 计时器配置
- `FPSMod.cs` — OnGUI / UGUI 帧率面板 + 配置
- `PerfMod.cs` — 分辨率/性能设置
- `SaveLoadMod.cs` — 存档/回档 + 快捷键长按/视觉状态
- `DrawCollisionBoxMod.cs` — 物理/绘制
- `AIGOIMod.cs` / `AIRLMod.cs` / `RemoteCtrlMod.cs` — 动态 HUD / IMGUI / 网络等较复杂场景与语言包接入参考
- `assets/Language/en-US.language` — 官方整合包语言包完整示例

### 发布前自检清单（完整版）

- [ ] `Name` 唯一、`ModVersion`/`SupportedModpackVersion`/`Description` 已提供；原生英文 mod 已 override `NativeLanguage = "en-US"`；
- [ ] 只使用 `.NET 3.5` + C# 7.3 支持的 API；未把框架/Unity 程序集打进包；
- [ ] `OnLoad` 注册动作/快捷键/事件，`OnUnload`/`UnregisterEvents` 成对清理；`HotReload=true` 时清理彻底；
- [ ] mod UI 显隐只走 `ModActionGate`，不改 `ModUIRoot`；
- [ ] 配置通过 `GetConfig/SetConfig` + `CollectConfig` 落盘，大文件用原子写；
- [ ] 设置页/U I 文案走 `UIControls` 或 `Translate*`，关键动态文案有模板 key；
- [ ] `.modpack` 含 `manifest.json`、`libs/*.dll`、按需 `assets/`；版本号已递增；无 `..` 路径；
- [ ] 在测试机切换 English/中文（原文）验证文字、快捷键、日志无异常。
