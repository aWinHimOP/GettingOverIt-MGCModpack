<div align="center">

<img src="picture/about-icon.png?v=2" width="120" alt="MGC Modpack">

# MGC Modpack

**《Getting Over It（掘地求升）》手机版的非官方扩展模组包**

热更新 · Mod 系统 · 地图包 · 内置资源下载

[**🌐 官网 / 下载页**](https://awinhimop.github.io/GettingOverIt-MGCModpack/) · [**📦 GitHub Releases（补丁包）**](https://github.com/aWinHimOP/GettingOverIt-MGCModpack/releases) · Bilibili **@aWinHimOP** · QQ 群 **549361403**

</div></div>

---

## 这是什么

给《Getting Over It》安卓版**加一层可热更新的扩展**。

游戏本体一个字节都不改 —— 启动时由 `MGCLoader` 把逻辑挂到游戏进程上，
所以修 bug、加功能都**不用重新分发安装包**，玩家下次启动自动就是新版。

这个仓库只做一件事：**当更新服务器 + 项目主页**。
客户端启动时来这里拉版本清单、配置和更新文件；官网也放在这里。

> ### ⚠ 本仓库不提供完整安装包
>
> **GitHub 仓库和 GitHub Pages 上都不放完整 APK，也不放游戏本体。**
> 需要安装请走两条路：
> 1. 自行通过官方或合法渠道获取 **1.9.2 原版游戏 APK**（本项目不提供游戏本体）；
> 2. 从 **GitHub Releases** 下载最新补丁 zip（相对 1.9.2 原版的差异文件），用 **MGCModpack 工具箱**选择「1.9.2 原版 APK + 补丁 zip」在本地合成签名并安装。
> 仓库只存放版本清单、热更新文件、补丁源文件（`release-patch/`）与补丁 zip，**不构成对游戏或成品的再分发**。

## 功能

| | 功能 | 说明 |
|---|---|---|
| ⚡ | **热更新** | 启动比对版本清单，只下变动的 DLL、配置与资源包；失败自动回退本地缓存/内置版本 |
| 🧩 | **Mod 系统** | 存档、计时器、光标美化、自定义背景、碰撞箱显示、快速出罐、TNT、触摸可视化、性能优化、画质解锁……游戏内逐项开关 |
| 🎹 | **快捷键系统** | Mod 动作可绑成屏幕浮动按键，支持拖动/编号/图标/透明度、显示条件、长按回调与待确认打勾反馈；默认关闭，可在设置页编辑 |
| 🗺️ | **地图包** | 支持文件夹地图与 `.mappack` / `.zip` 地图包（场景、缩略图、元数据、分段点）；官方地图包改由 QQ 群分发，不在站点托管 |
| 📦 | **内置资源页** | 官方 mod、社区 mod（如 GitHub releases 同步镜像）与网盘备用渠道都在游戏内；带搜索框与「全部 / 官方 / 社区 / 网盘」分类过滤 |
| 🔄 | **后台自动更新** | 启动时更新已安装的官方/社区 mod 与地图包，全部落盘后才加载，更新后当前会话即生效 |
| 💬 | **公告与远程 UI** | 公告、通知、关于页、海报与图标由站点配置下发；另有问题复现报告 |
| 🏆 | **成绩统计** | 分段计时、分段/总 PB、最佳成绩、重开与通关次数、热力图、原生 UGUI 排行榜 |
| 💾 | **公共/私有存储** | 默认读取 `/sdcard/MGCModpack`，也可切回私有目录；支持一键迁移数据，公共模式无需 Root |
| 🎨 | **三套主题** | `default` 经典冰蓝 / `dark` 夜间 / `emerald` 赛博绿，即点即生效；含离线模式、防卡死、清空缓存等启动兜底键 |

## 安装

1. 自行准备 **1.9.2 原版游戏 APK**（通过官方或合法购买渠道获取；本项目不提供、不分发游戏本体）
2. 打开 **MGCModpack 工具箱** →「安装」页顶部会显示仓库最新 Releases 版本，点击「下载最新补丁 zip」（如 `MGCModpack1.28.0-beta.6.zip`，也可从 [GitHub Releases](https://github.com/aWinHimOP/GettingOverIt-MGCModpack/releases) 手动下载后选择）；再选择 **1.9.2 原版 APK** 作为原版包，点击「开始合成并签名」在本地生成可安装 APK（每次输出新文件，不覆盖原包）
3. 首次启动自动同步最新版本（需要联网；断网可在加载页点「离线模式」）
4. 进游戏，左上角暂停键 → 左侧菜单就是各个页面
5. 「社区 / 资源」页可搜索、按来源筛选并下载 Mod / 地图包；下载完成后在「Mod(模组)」「Map(地图)」里启用
6. 需要快捷键时，到 设置 → 快捷键 打开「显示快捷键」，可拖动按键位置、改编号/图标/透明度

> 只支持 **安卓**，游戏版本 **1.9.2**。当前站点版本：`1.28.0-beta.6(172)`（核心 DLL 热更；GitHub Releases 只分发相对 1.9.2 原版的差异补丁 zip，**不分发游戏本体或完整 APK**；1.9.2 原版 APK 需自行通过合法渠道获取，用工具箱本地合成）。

### GitHub Releases 补丁包规则

- Release 标签格式保留构建编号：`1.28.0-beta.6(172)`（版本号 + `(构建号)`）。
- Release 资产是补丁 zip（`MGCModpack1.28.0-beta.6.zip`），内容 = 新 APK 相对 **1.9.2 原版 APK** 的全部差异文件（Manifest / assets / arm64 原生库 / 图标等），不含完整 APK。
- **同一版本只保留一个 Release**：`1.28.0-beta.6` 期间构建号更新时直接覆盖该 Release 的标签（如 `1.28.0-beta.6(172)`）、说明与补丁 zip 资产，不再重复新建 Release；升到 `1.28.0-beta.7(…)` 时再新建下一个 Release。
- 补丁源文件直接放在仓库 `release-patch/<版本(构建号)>/` 目录（例如 [`release-patch/1.28.0-beta.6(172)/`](release-patch/1.28.0-beta.6(172)/)），改完该目录里的文件重新打包 zip 并替换 Release 资产即可。工具箱「安装」页也会自动读取最新 Release 并下载补丁 zip。

## 安装包内用到的 DLL

安装包是在官方 1.9.2 的 il2cpp2mono 基础包上重新打包的：**不重编游戏逻辑，只替换/注入下面 3 个自有程序集 + 1 个 BCL 补充**，其余均为原版游戏自带的程序集。

### 本项目提供 / 修改的 DLL

| DLL | 作用 | APK 内位置 | 更新方式 |
|---|---|---|---|
| `MGCLoader.dll` | 启动引导 + 云更新加载器（冻结层）：注入入口、拉取 `index.json`、按哈希同步 `HotUpdate/`、离线兜底、加载页 UI | `assets/bin/Data/Managed/MGCLoader.dll`、`assets/Mono/Managed.zip!/MGCLoader.dll` | **冻结**，改它必须重编 loader + 重打 APK |
| `MGCModpack.dll` | 模组核心：Mod 系统、UI 框架、快捷键、存档/计时、资源页、统计等 | 两处都以 `MGCModpack.dll.disabled` 存放，作**内置兜底** | **热更**：站点 `releases/<版本>/dll/MGCModpack.dll` → `<私有根>/MGCModpack/HotUpdate/dll/MGCModpack.dll`，优先于 APK 内置 |
| `Assembly-CSharp.dll` | 原版游戏主程序集，仅注入幂等的 MGCLoader 启动钩子 | `assets/bin/Data/Managed/Assembly-CSharp.dll`、`assets/Mono/Managed.zip!/Assembly-CSharp.dll` | **冻结**，一般不动 |
| `System.Configuration.dll` | Mono BCL 补充：原版存档的 `XmlSerializer` 依赖它；缺失会 `TypeLoadException` → 存档读不到、每次回起点 | 仅 `assets/Mono/Managed.zip!/System.Configuration.dll`（来源 `03_构建/bcl_extra/`） | **冻结**，不热更 |

> **为什么 APK 里的 `MGCModpack.dll` 改叫 `.disabled`**：CLR 只要在 `Managed/` 目录看到同名 `.dll` 就会自己加载，`AssemblyResolve` 和“服务器优先”链路一次都不会触发，云更新直接失效。所以 APK 内故意存成 `MGCModpack.dll.disabled` 作为离线兜底；运行时由 `MGCLoader` 按「本地热更 → APK 内置」顺序加载。

**两个托管程序集位置**（两处的 `MGCLoader.dll` / `Assembly-CSharp.dll` / `MGCModpack.dll.disabled` 必须一致）：

- `assets/bin/Data/Managed/` —— arm64（il2cpp 桥）主路径
- `assets/Mono/Managed.zip!/` —— armv7（mono）嵌套 zip，启动解压到 `files/mono_v5/` 后加载；`System.Configuration.dll` 只放在这里

**热更与打包**

- 当前 release 热更内容只有 `dll/MGCModpack.dll` 以及 bundles / config / mod / picture；Loader、`Assembly-CSharp.dll`、`System.Configuration.dll` 和原生 `.so` 都不走热更。
- 打包链：`03_构建/build_apk.ps1` → `04_发布/UpdateSystem/Patch/RepackApk.ps1`，会把 `03_构建/dll/` 的程序集同时写入上面两个位置（以及 `Managed.zip` 里的 `System.Configuration.dll`）。
- 加载优先级：`HotUpdate/dll/MGCModpack.dll`（已同步的热更版）→ APK 内置 `MGCModpack.dll.disabled` 兜底。

### 原生库（.so，冻结层）

| ABI | 库 | 说明 |
|---|---|---|
| `arm64-v8a` | `libil2cpp.so`、`libmonosgen-2.0.so`、`libmain.so`、`libunity.so` | il2cpp2mono 桥接运行时（`libil2cpp.so` 带源指纹，防止更新 APK 后旧程序集残留）；四个库必须同批替换 |
| `armeabi-v7a` | `libmono.so`、`libmain.so`、`libunity.so` | 原版 mono 运行时，随基础包保留 |

### 其余 DLL（原版自带，不修改）

`mscorlib.dll`、`System.dll`、`System.Core.dll`、`System.Xml.dll`、`Mono.Security.dll`、`UnityEngine*.dll`（`CoreModule` / `UI` / `PhysicsModule` 等全部 Unity 模块）、`Assembly-CSharp-firstpass.dll`、`Assembly-UnityScript-firstpass.dll`、`Boo.Lang.dll`、`ICSharpCode.SharpZipLib.dll`、`InGameDebugger.dll`、`LibTessDotNet.dll`、`MeshExtension.dll`、`P31RestKit.dll`、`TextMeshPro-1.0.55.2017.1.0b11.dll`、`ArabicSupport.dll`。这些全部来自基础包，本项目不修改、不替换、不热更。

## 仓库内容

| 路径 | 说明 |
|---|---|
| `index.html` | 官网首页（GitHub Pages 根页） |
| `download.html` | 下载页：本体 / 地图包 / 模组包（读 `netdisk.json`） |
| `guide.html` `faq.html` `shots.html` `disclaimer.html` | 教程 / 常见问题 / 实机截图 / 声明 |
| `site.css` | 全站样式 |
| `index.json` | 版本清单，客户端启动时拉这个（含 artifacts / assets / releases / 频道） |
| `releases/` `bundle/` `picture/` | 当前频道版本的核心 DLL、UI 资源包、图标与海报 |
| `mod/official/` | 官方 mod 包（如 `MGCModpack.modpack`、`GearNTMod.modpack`）及其版本目录 |
| `mod/community/` | 社区 mod 镜像（如从 GitHub releases 同步的 `EnglishMod.modpack`） |
| `community/index.json` | 社区 mod 清单（启动自动更新与资源页读取） |
| `config/` `announcements.json` | 运营配置（`config.json` / `rks.json` 白名单）、公告 |
| `netdisk.json` | 网盘备用渠道（**官网的下载列表也读这个**） |
| `release-patch/` | 各版本补丁源文件目录（`release-patch/<版本(构建号)>/`，与 1.9.2 原版的差异文件；GitHub Releases 补丁 zip 由此打包） |
| `channels.json` | 正式 / 测试双频道配置与 pin |
| `server.json` | 更新服务器地址 |
| [`docs/`](docs/README.md) | **开发者文档**：MGCModpack.dll / Assembly-CSharp.dll API 参考、功能全景、Mod 开发契约、Mappack / Modpack / AB 资源包详解 |

> 站点**不下放地图包**（`map/` 已下架，客户端仍支持读取本地 `.mappack`）；**不放 APK 与游戏本体**。

## 开发者

想给 MGCModpack 写 Mod / 地图 / 外接工具？从 [开发者文档](docs/README.md) 开始：

- **入门**：[快速上手](docs/01-快速开始.md) · [功能全景与模块关系](docs/11-MGCModpack功能全景.md)
- **契约与详解**：[Mod 开发契约](docs/04-Mod开发契约.md) · [方法功能详解](docs/08-方法功能详解.md)
- **包格式与资源**：[Mappack 详解](docs/09-Mappack详解.md) · [Modpack 详解](docs/10-Modpack详解.md) · [AB 资源包](docs/05-AB资源包.md)
- **API 参考**：[MGCModpack API](docs/02-MGCModpack-API.md) · [游戏 API](docs/03-Assembly-CSharp-API.md) · [发布机制简介](docs/06-发布机制简介.md)

文档内容已按当前源码（`1.28.0-beta.6`，2026-12）核对：含快捷键长按/视觉状态/基准分辨率布局、资源页搜索与分类过滤、社区 mod 自动更新、Modpack 持久化加密缓存与 `.stamp` 资源缓存等实现。

## 用到的开源项目

下面按**实际使用情况**逐项列出，包括用在哪、有没有随成品分发 —— 方便核对，避免误标。

### 随成品分发

| 项目 | 许可证 | 用在哪 | 备注 |
|---|---|---|---|
| [DearVa/Unity-Runtime-Inspector](https://github.com/DearVa/Unity-Runtime-Inspector) | MIT | 游戏内调试面板：`MGC/Managers/DebugPanelManager.cs` 调用其 `InGameDebugger` API | 以 `InGameDebugger.dll` 形式打进 APK 的冻结层 |

### 仅构建 / 开发工具（不随成品分发）

| 项目 | 许可证 | 用在哪 |
|---|---|---|
| [jbevain/cecil](https://github.com/jbevain/cecil)（Mono.Cecil） | MIT | `Tools/ILVaultGui`、`Tools/VMObfuscator` 的程序集读写，以及开发者文档的 API 签名导出 |
| [icsharpcode/ILSpy](https://github.com/icsharpcode/ILSpy)（ICSharpCode.Decompiler） | MIT | 反编译辅助工具 |
| [MelvinShwuaner/IL2CPP2MONO](https://github.com/MelvinShwuaner/IL2CPP2MONO) | MIT | 把游戏从 IL2CPP 转成 Mono 的工具链 |
| [Jor02/GOILevelImporter](https://github.com/Jor02/GOILevelImporter) | 以项目仓库为准 | 关卡 `.scene` 导入/转换参考（构建期使用，不随成品分发） |

以上许可证文本以各项目仓库为准。

## 免责声明

1. **非官方作品。** 本项目由玩家自发制作，与《Getting Over It with Bennett Foddy》的
   开发者 Bennett Foddy、中国区代理 ZPLAY、发行商 Noodlecake Studios 及任何相关公司
   **没有任何隶属、合作或背书关系**。

2. **游戏版权归原作者。** 游戏的程序集与全部资源（美术、音频、代码、商标等）
   版权属于 Bennett Foddy 及 ZPLAY。本项目**不包含游戏本体**，也不主张对游戏任何部分的权利。

3. **必须拥有正版。** 本项目只对已合法购买并安装的游戏生效，不得用于获取或运行盗版。

4. **本仓库不托管完整安装包。** GitHub 仓库与 GitHub Pages 上**不放完整 APK、不放游戏本体、不放成品安装包**；
   GitHub Releases 仅提供相对官方 1.9.2 原版的差异补丁 zip（需玩家自行通过合法渠道自备正版 1.9.2 原版 APK，由工具箱在本地合成签名）；
   本项目不提供、不托管、不引导下载游戏本体或成品安装包，合成后的 APK 请勿再次分发。

5. **禁止商业用途。** 不得售卖、付费分发、捆绑推广或以任何形式从中获利。

6. **使用风险自负。** 修改运行时行为属于非官方修改，可能导致**崩溃、存档损坏、进度丢失**
   或与其他软件冲突。本项目按「现状」提供，不提供任何担保，作者不承担由此产生的损失。

7. **不收集个人信息。** 客户端会访问本仓库以获取清单、配置与图标，这些请求不含个人信息。

8. **素材来源。** 项目内部分素材来自网络，版权归原作者所有；如有侵权请联系删除。

**不同意以上任何一条请不要使用。**

---

完整许可证见 [LICENSE](LICENSE)（MIT，仅适用于本仓库的代码）。