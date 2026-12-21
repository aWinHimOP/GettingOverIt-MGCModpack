# MGCModpack 开发者文档

> 面向给 MGCModpack 写 **mod / 地图包 / 外接工具** 的开发者，以及需要了解安装、版本更新、语言包接口的玩家。
> 本目录随每次站点发布自动同步到公开仓库，地址：<https://awinhimop.github.io/GettingOverIt-MGCModpack/docs/>
>
> 线上文档：<https://awinhimop.github.io/GettingOverIt-MGCModpack/docs/> ｜ 更新日志：<https://awinhimop.github.io/GettingOverIt-MGCModpack/changelog.html> ｜ Releases：<https://github.com/aWinHimOP/GettingOverIt-MGCModpack/releases> ｜ 工具箱：<https://github.com/aWinHimOP/MGCModpack-Toolbox/releases>

> **安装与版权（先看）**：MGCModpack 是《Getting Over It》安卓 **1.9.2** 的**非官方扩展补丁**，不包含游戏本体、不分发完整 APK。安装方式为 **MGCModpack 工具箱 + GitHub Releases 补丁 zip**，**1.9.2 原版游戏 APK 需你自行通过合法渠道获取**，在手机本地合并签名后安装。详见 [00 · 安装方式、补丁包与版权说明](00-安装与版权.md)。

---

## 当前版本状态（文档核对日期 2026-12-21）

| 项 | 当前值 |
|---|---|
| 最新发布 | `1.28.0-beta.6(184)`（stable = test） |
| 核心 DLL | `MGCModpack.dll` sha256 `5b48bfdc3bd0...`，936448 B（含 B50 长图、RKS v3 时间差值分） |
| 核心语言包 | `assets/Language/en-US.language`，1212 条 / 26445 B（只含 MGC 自身文案，原生语言中文 `zh-CN`，无 `zh-CN.language`） |
| 官方整合包 | `MGCModpack.modpack` 1.2.29（自带 `assets/Language/en-US.language` 526 条，含蛛丝发射器 1.0.3 等官方 mod） |
| 变速齿轮 | `GearNTMod.modpack` 1.0.3（自带 7 条英文语言包） |
| 工具箱 | MGCModpack 工具箱 1.3（versionCode 10） |
| GitHub Releases | 同一 `1.28.0-beta.6` 只保留一个 Release，构建号更新时覆盖标签/正文/补丁 zip（资产 `MGCModpack1.28.0-beta.6.zip`） |
| 补丁源目录 | `release-patch/1.28.0-beta.6(184)/`（相对 1.9.2 原版的差异文件） |

---

## 这份文档写什么

本套文档只解释**你能从本仓库、安装包和下载到的包里核对的东西**：两个程序集，以及三类可解包的资源/容器（AB 包、Mappack、Modpack），外加安装方式、工具箱、语言包接口与发布机制。

- 你能下载到、能反编译、能解包的 → **详细写**（API 签名、资源清单、文件格式、目录结构、加载流程、接入示例）。
- 项目内部使用的发布工具、频道配置、远程调试、私有仓路径 → 外部拿不到文件，**只一句话说明存在**，不在本文展开细节。

### 文档范围：两个程序集 + 三类包 + 安装工具

| 对象 | 你在哪拿到 | 什么时候需要它 |
|---|---|---|
| **MGCModpack.dll** | 安装包 / 热更目录 / GitHub Releases 补丁 zip（`assets/bin/Data/Managed/MGCModpack.dll.disabled` 改名），可反编译 | 写 mod 必用：`ModBase`、快捷键、分段计时、地图、存储、Hook、日志、语言接口 |
| **Assembly-CSharp.dll** | 游戏 1.9.2 安装包自带 | 需要读游戏状态 / 操作玩家 / 读存档 / 拿 UI 引用时用 |
| **AB 资源包**（`bundle/*.unity3d`） | 本仓库 [`bundle/`](../bundle/)，可直接下载解包 | 用框架 UI 预制体、通用控件模板搭自己的界面 |
| **Mappack**（`*.mappack` / `*.zip`） | 地图分发包，可解包核对 | 做地图、分发关卡、理解缓存与场景加载 |
| **Modpack**（`*.modpack`） | 社区/站点分发的 mod 整合包，可解包核对 | 做 mod、打整合包、理解启用状态与版本门禁、自带语言包 |
| **MGCModpack 补丁 zip** | GitHub Releases（相对 1.9.2 原版的差异文件） | 与自备的正版 1.9.2 原版 APK 用工具箱在本机合成可安装 APK；不含游戏本体 |
| **MGCModpack 工具箱** | 安卓端辅助 APK（[Releases](https://github.com/aWinHimOP/MGCModpack-Toolbox/releases)） | 合并 1.9.2 原版 APK + Releases 补丁 zip 并签名；管理地图/Mod；下载云端包；自更新 |

> `MGCLoader.dll`（加载器/冻结层）与 `AetherLib.dll` 不在本文范围——前者是冻结层，mod 不应引用。

---

## 文档目录（推荐阅读顺序）

### 开始

1. [00 · 安装方式、补丁包与版权说明](00-安装与版权.md)
   - 为什么 Releases 只有补丁 zip、三层更新模型、完整安装步骤（准备 1.9.2 原版 APK → 工具箱 → 合成签名 → 安装 → 首次启动）、数据目录速查、版权与免责声明、常见问题。
2. [01 · 快速开始](01-快速开始.md)
   - 工程文件、程序集引用、第一个可编译 mod、快捷键/设置页/语言包最小示例、编译与 `.modpack` 打包命令、部署与验证、常见第一坑。
3. [11 · 功能全景与模块关系](11-MGCModpack功能全景.md)
   - 一张图看懂加载器/框架/UI/包/统计/语言包/工具箱关系；逐模块职责、关键入口、上下游数据流与影响范围。

### 包格式与资源（可解包核对）

4. [09 · Mappack 地图包详解](09-Mappack详解.md)
   - 概念、三种地图来源、ZIP 结构、缓存与 `.extracted` 指纹、manifest 字段、启用状态、场景加载、下载与排查。
5. [10 · Modpack mod 包详解](10-Modpack详解.md)
   - 概念、目录与 ActiveRoot、缓存 `.stamp`/跨启动加密缓存、manifest 字段真实读取情况、`MGCE` 加密信封、加载/版本门禁/下载/启停流程、语言包接入、打包与自检。
6. [05 · AB 资源包](05-AB资源包.md)
   - `bundle/*.unity3d` 清单、加载顺序（热更优先、APK 兜底）、`ShellBinder` 绑壳、mod 如何使用框架 UI 模板。

### API 参考

7. [02 · MGCModpack API 参考](02-MGCModpack-API.md)
   - 全部命名空间、类型、方法签名（由工具从实际 DLL 反射导出；语言包/原生语言新增 API 的详细说明见 [12](12-语言包.md#4-核心-api-参考mgcserviceslocalization)）。
8. [03 · Assembly-CSharp API 参考](03-Assembly-CSharp-API.md)
   - 游戏侧关键类型、可访问字段、Hook 点（261 个类型）。

### 开发契约与详解

9. [04 · Mod 开发契约](04-Mod开发契约.md)
   - 生命周期、必须 override 的属性、版本与白名单、Mod UI 显隐铁律、配置读写、快捷键契约、Hook、文件存储、主题与 UI、**语言与本地化契约**、modpack 与分发、常见崩溃与规避、发布前自检清单。
10. [08 · 方法功能详解](08-方法功能详解.md)
    - 逐个方法用自然语言讲"做什么、和谁关联"，含关联速查图。
11. [12 · 语言包与本地化](12-语言包.md)
    - **语言包完整指南**：原文即 key、原生语言（MGC 原生 `zh-CN` + mod `NativeLanguage`）、代码层本地化与性能、`.language` 完整格式与打包脚本、内置/热更/modpack 加载位置与优先级、核心 `Localization` API、mod 作者接入全流程（UGUI/自建 UGUI/IMGUI/动态文案/代码注册/完整示例）、翻译内容边界、测试排查、已知边界与自检清单。
12. [13 · MGCModpack 工具箱](13-MGCModpack工具箱.md)
    - 工具箱 1.3：下载与权限、主页/安装/地图/Mod/设置各页详细说明、补丁合成与 V1 签名原理、完整安装流程、自更新机制、常见问题。
13. [14 · B50 等效 RKS 表与 RKS v3 计分](14-B50等效RKS表.md)
    - 主菜单点击头像生成 B50 长图：4770×3102 版式、5 排 × 10 张卡片、十段明细、底部得分 RKS 对比图；RKS v3 基础分 + 时间差值分与 B 表严格按通关时间排序；存档 v3 格式与迁移；离屏分片渲染 / 流式 PNG 原理；开发者接口与常见问题。

### 发布与内部说明

14. [06 · 发布、版本机制与 Releases 补丁包](06-发布机制简介.md)
    - 三层更新模型、站点清单/频道/pin、版本门禁、当前 release 目录结构、补丁 zip 结构与合并规则、工具箱安装步骤、安装后更新行为、仓库目录、版本号/更新日志约定、热更新排查手册。
15. [07 · 内部工具说明](07-内部工具说明.md)
    - 私有构建/发布/调试工具一句话说明与外部开发者边界。

---

## 常用速查

### 我想……

| 目标 | 先看 | 再看 |
|---|---|---|
| 第一次安装 MGCModpack 玩游戏 | [00](00-安装与版权.md) | [13](13-MGCModpack工具箱.md) · [06](06-发布机制简介.md) |
| 写第一个 mod | [01](01-快速开始.md) | [04](04-Mod开发契约.md) · [02](02-MGCModpack-API.md) |
| 查框架方法/游戏侧类型 | [02](02-MGCModpack-API.md) | [03](03-Assembly-CSharp-API.md) · [08](08-方法功能详解.md) |
| 给 mod 做英文/多语言 | [12](12-语言包.md) | [10 §8](10-Modpack详解.md#8-在-modpack-里带语言包) |
| 打 mod 整合包 | [10](10-Modpack详解.md) | [04 §语言与本地化契约](04-Mod开发契约.md#语言与本地化契约) |
| 做地图 / 地图包 | [09](09-Mappack详解.md) | [02](02-MGCModpack-API.md) |
| 用框架 UI 预制体 | [05](05-AB资源包.md) | [01](01-快速开始.md) · [04 §主题与 UI](04-Mod开发契约.md#主题与-ui) |
| 排查热更/版本没生效 | [06 §5](06-发布机制简介.md#5-热更新排查手册) | [11 §3](11-MGCModpack功能全景.md#3-启动更新与版本) |
| 做工具箱/补丁相关工具 | [13](13-MGCModpack工具箱.md) | [06 §3](06-发布机制简介.md#3-github-releases-补丁包) |
| 生成/查看 B50 表、查 RKS 计分与 B 表排序 | [14](14-B50等效RKS表.md) | [11 §9.6](11-MGCModpack功能全景.md#96-rks-与-b50-等效-rks-表) |

### 术语表

| 术语 | 含义 |
|---|---|
| MGCModpack | 本扩展框架（核心 DLL）+ 官方 mod 整合包 + 发布站点的统称，具体看上下文 |
| 冻结层 | 随 APK 走、热更推不上去的部分：`MGCLoader.dll`、`Assembly-CSharp.dll`、原生库等 |
| 热更层 | 启动时从站点版本目录同步到 `HotUpdate/` 的文件：核心 DLL、配置、AB 包、语言包等 |
| 按需层 | 玩家/自动更新按需下载的 `.modpack`、`.mappack` |
| 补丁 zip | GitHub Releases 资产 `MGCModpack<短版本>.zip`，只含相对 1.9.2 原版 APK 的差异文件 |
| 工具箱 | 安卓端 MGCModpack 工具箱 APK，负责本机合并原版 APK + 补丁并签名、管理地图/Mod |
| 原文即 key | 语言包的 key 直接使用界面显示的中文原文，缺条目自动回落原文 |
| NativeLanguage / 原生语言 | MGC 为 `zh-CN`；mod 默认 `zh-CN`，原生英文 mod 可声明 `en-US`。当前语言 == 原生语言时不翻译 |
| 语言层（mod 语言包） | mod 注册的某语言词条，只在 mod 作用域内使用，不会污染 MGC 基础语言包 |
| ModTextScope | 挂在 UI 子树上的归属标记；`UIControls` 创建文字时按它决定用哪个 mod 的语言层 |
| 基础分 / 时间差值分 | 单局得分 = 基础分（10 段基准公式，上限 16.75）+ 时间差值分（按总用时补齐，使得分随用时严格递减）；B50 的 B1–B50 仍按最终得分排序 |
| B50 等效 RKS | `Σ(入榜单局得分) ÷ 50`；长图顶部胶囊、绿色虚线与 `LongTermRKS` 使用同一口径；每局贡献 = 单局得分 ÷ 50 |

---

## 约定

- **阅读顺序**：首次接触先看 [00](00-安装与版权.md)（安装/版权）→ [11](11-MGCModpack功能全景.md)（全景）→ 开发看 [01](01-快速开始.md) → [04](04-Mod开发契约.md) → 按主题查 [09](09-Mappack详解.md) / [10](10-Modpack详解.md) / [05](05-AB资源包.md) / [12](12-语言包.md) / [14](14-B50等效RKS表.md) → API 查 [02](02-MGCModpack-API.md) / [03](03-Assembly-CSharp-API.md) / [08](08-方法功能详解.md) → 发布/工具箱看 [06](06-发布机制简介.md) / [13](13-MGCModpack工具箱.md)。
- **API 真实性**：02/03 的签名来自实际 DLL 反射导出，不是手写猜测；提取工具与原始输出在私有仓，不在本文范围。语言包相关新增 API 以 [12 §4](12-语言包.md#4-核心-api-参考mgcserviceslocalization) 为准。
- **包格式真实性**：09/10 的目录、字段、状态键和加载流程来自当前源码；`manifest.json` 中运行时不读取的字段会明确标注。
- **AB 真实性**：05 的资源清单来自本仓库 `bundle/` 目录和 `index.json`，包可直接下载解包核对。
- **版本**：本文跟随站点最新发布（当前 2026-12-22 `1.28.0-beta.6(184)`）；API 有变更时以 DLL 实际签名为准。
- **版权**：本项目为非官方玩家作品，不包含游戏本体；游戏程序与资源版权归原作者及发行方所有；必须拥有正版游戏；禁止商业用途。完整声明见 [00](00-安装与版权.md) 与站点 `disclaimer.html`。
- **命名**：`MGC.*` 是框架命名空间；`GOI.GameAPI.*` 是游戏侧插桩桥；`I2.*` / `FogVolume*` / `FxPro*` 等第三方类型不在覆盖范围。

---

## 你能做什么

- **写 mod**：继承 `ModBase`，用 `RegisterAction` / `RegisterShortcut` 挂功能，用 `MGCStorage` 读写文件，用 `UIControls` / `Translate*` 做多语言界面。
- **给 mod 做语言包**：声明 `NativeLanguage`，把 `assets/Language/en-US.language` 放进 `.modpack`；`OnGUI`/直接 Text 调 `Translate/TranslateFormat/TranslateDynamic`，详见 [12](12-语言包.md)。
- **打 mod 整合包**：按 [10](10-Modpack详解.md) 的格式打 `.modpack`，理解 manifest 真实读取情况、启用状态与版本门禁。
- **做地图**：实现 `IMap` / `MapBase`，或用文件夹地图 / 地图包，见 [09](09-Mappack详解.md) 与 [02 的地图系统章节](02-MGCModpack-API.md#地图系统)。
- **读游戏状态**：用 `GOI.GameAPI.References` 拿全局引用，见 [03](03-Assembly-CSharp-API.md)。
- **挂游戏事件**：用 `MGC.Hooks.HookBus` 订阅 `win.check` 等站点，见 [02 的 Hook 系统章节](02-MGCModpack-API.md#hook-系统)。
- **用框架 UI**：从 AB 包取预制体模板，见 [05](05-AB资源包.md#5-mod-怎么使用-ab-包)。
- **自己合成安装包**：按 [00](00-安装与版权.md) 与 [13](13-MGCModpack工具箱.md) 用工具箱把补丁 zip 与正版 1.9.2 原版 APK 本地合成。
- **看 B50 表与 RKS 计分**：主菜单点头像生成长图，规则与接口见 [14](14-B50等效RKS表.md)。

## 许可与免责

本项目基于《Getting Over It with Bennett Foddy》移动端 1.9.2 修改，仅供学习交流，禁止商业用途。详见仓库根目录 `LICENSE` 与 [00 · 版权说明](00-安装与版权.md)。游戏本体程序集（`Assembly-CSharp.dll` 等）与资源版权归原作者所有，不在 MIT 授权范围。
