# MGCModpack 开发者文档

> 面向给 MGCModpack 写 **mod / 地图包 / 外接工具** 的开发者。
> 本目录随每次站点发布自动同步到公开仓库，地址：<https://awinhimop.github.io/GettingOverIt-MGCModpack/docs/>
>
> 线上文档：<https://awinhimop.github.io/GettingOverIt-MGCModpack/docs/> ｜ 更新日志：<https://awinhimop.github.io/GettingOverIt-MGCModpack/changelog.html> ｜ Releases：<https://github.com/aWinHimOP/GettingOverIt-MGCModpack/releases>

> **安装与版权（先看）**：MGCModpack 是《Getting Over It》安卓 1.9.2 的**非官方扩展补丁**，不包含游戏本体、不分发完整 APK。安装方式为 **MGCModpack 工具箱 + GitHub Releases 补丁 zip**，**1.9.2 原版游戏 APK 需你自行通过合法渠道获取**，在手机本地合并签名后安装。详见 [00 · 安装方式、补丁包与版权说明](00-安装与版权.md)。

## 这份文档写什么

本套文档**只解释你能从本仓库、安装包和下载到的包里拿到的东西**：两个程序集，以及三类可解包的资源/容器（AB 包、Mappack、Modpack）。

- 你能下载到、能反编译、能解包的 → **详细写**（API 签名、资源清单、文件格式、目录结构、加载流程）。
- 项目内部使用的发布工具、频道配置、远程调试、私有仓路径 → 外部拿不到文件，**只一句话说明存在**，不在本文展开细节。

## 文档范围：两个程序集 + 三类包

| 对象 | 你在哪拿到 | 什么时候需要它 |
|---|---|---|
| **MGCModpack.dll** | 安装包 / 热更目录 / GitHub Releases 补丁 zip，可反编译 | 写 mod 必用：`ModBase`、快捷键、分段计时、地图、存储、Hook、日志 |
| **Assembly-CSharp.dll** | 游戏安装包自带 | 需要读游戏状态 / 操作玩家 / 读存档 / 拿 UI 引用时用 |
| **AB 资源包**（`bundle/*.unity3d`） | 本仓库 [`bundle/`](../bundle/)，可直接下载解包 | 用框架 UI 预制体、通用控件模板搭自己的界面 |
| **Mappack**（`*.mappack` / `*.zip`） | 地图分发包，可解包核对 | 做地图、分发关卡、理解缓存与场景加载 |
| **Modpack**（`*.modpack`） | 社区/站点分发的 mod 整合包，可解包核对 | 做 mod、打整合包、理解启用状态与版本门禁 |
| **MGCModpack 补丁 zip** | GitHub Releases（相对 1.9.2 原版的差异文件） | 与自备的正版 1.9.2 原版 APK 用工具箱在本机合成可安装 APK；不含游戏本体 |
| **MGCModpack 工具箱** | 安卓端辅助 APK | 合并 1.9.2 原版 APK + Releases 补丁 zip 并签名；管理地图/Mod；下载云端包 |

> `MGCLoader.dll`（加载器）、`AetherLib.dll` 不在本文范围——前者是冻结层，mod 不应引用。

## 信息架构

**开始**

0. [安装方式、补丁包与版权说明](00-安装与版权.md) — 工具箱 + 补丁包安装流程、1.9.2 原版 APK 自备、版权与免责声明
1. [快速开始](01-快速开始.md) — 第一个 mod、工程引用、编译、部署
2. [功能全景与模块关系](11-MGCModpack功能全景.md) — 按模块看用途、入口、上下游依赖、数据流与影响范围

**包格式与资源（可解包核对）**

3. [Mappack 地图包详解](09-Mappack详解.md) — 概念、ZIP 结构、缓存、解压、场景加载、下载
4. [Modpack mod 包详解](10-Modpack详解.md) — 概念、manifest 字段、缓存、启用状态、版本门禁、加密
5. [AB 资源包](05-AB资源包.md) — `bundle/*.unity3d` 清单、加载机制、ShellBinder、mod 怎么用

**API 参考**

6. [MGCModpack API 参考](02-MGCModpack-API.md) — **完整 API**：全部命名空间、类型、方法签名（公开类型逐类列出）
7. [Assembly-CSharp API 参考](03-Assembly-CSharp-API.md) — 游戏侧关键类型、可访问字段、Hook 点（261 个类型）

**开发契约与详解**

8. [Mod 开发契约](04-Mod开发契约.md) — 生命周期、显隐铁律、快捷键、配置、UI、常见坑
9. [方法功能详解](08-方法功能详解.md) — **逐个方法**用自然语言讲"做什么、和谁关联"，含关联速查图
10. [语言包与本地化](12-语言包.md) — `.language` 格式、内置/热更目录、语言设置、外部 mod/modpack 制作并注册专属语言包
11. [MGCModpack 工具箱](13-MGCModpack工具箱.md) — 手机端工具箱：补丁 zip 合成签名、地图/Mod 管理、云端下载、设置与权限

**发布与内部说明**

12. [发布、版本机制与 Releases 补丁包](06-发布机制简介.md) — 三层更新、版本清单/频道、补丁 zip 结构、安装与更新流程、故障排查
13. [内部工具说明](07-内部工具说明.md) — 私有构建/发布/调试工具一句话带过

## 约定

- **阅读顺序**：先 00（安装与版权）→ 01 → 11（功能全景）→ 04（契约）→ 按主题看 09/10/05 → 需要签名时查 02/03/08 → 06/07 只需扫一眼。文档内容已按当前核心源码（2026-12 `1.28.0-beta.6(165)`）核对。
- **API 真实性**：02/03 的签名由 Mono.Cecil 从实际 DLL 反射导出，不是手写猜测；提取工具与原始输出在私有仓，不在本文范围。
- **包格式真实性**：09/10 的目录、字段、状态键和加载流程来自当前源码；`manifest.json` 中运行时不读取的字段会明确标注。
- **AB 真实性**：05 的资源清单来自本仓库 `bundle/` 目录和 `index.json`，包可直接下载解包核对。
- **版本**：本文跟随站点最新发布；API 有变更时以 DLL 实际签名为准。
- **版权**：本项目为非官方玩家作品，不包含游戏本体；游戏程序与资源版权归原作者及发行方所有；必须拥有正版游戏；禁止商业用途。完整声明见 [00](00-安装与版权.md) 与 `disclaimer.html`。
- **命名**：`MGC.*` 是框架命名空间；`GOI.GameAPI.*` 是游戏侧插桩桥；`I2.*`/`FogVolume*`/`FxPro*` 等第三方类型不在覆盖范围。

## 你能做什么

- **写 mod**：继承 `ModBase`，用 `RegisterAction`/`RegisterShortcut` 挂功能，用 `MGCStorage` 读写文件。
- **打 mod 整合包**：按 [10](10-Modpack详解.md) 的格式打 `.modpack`，理解 manifest 真实读取情况与启用状态。
- **做地图**：实现 `IMap` / `MapBase`，或放文件夹地图 / 地图包，见 [09](09-Mappack详解.md) 与 [02 的地图系统章节](02-MGCModpack-API.md#地图系统)。
- **读游戏状态**：用 `GOI.GameAPI.References` 拿全局引用，见 [03](03-Assembly-CSharp-API.md)。
- **挂游戏事件**：用 `MGC.Hooks.HookBus` 订阅 `win.check` 等站点，见 [02 的 Hook 系统章节](02-MGCModpack-API.md#hook-系统)。
- **用框架 UI**：从 AB 包取预制体模板，见 [05](05-AB资源包.md#5-mod-怎么使用-ab-包)。

## 许可与免责

本项目基于《Getting Over It with Bennett Foddy》移动端 1.9.2 修改，仅供学习交流，禁止商业用途。详见仓库根目录 `LICENSE` 与 [00 · 版权说明](00-安装与版权.md)。游戏本体程序集（`Assembly-CSharp.dll` 等）与资源版权归原作者所有，不在 MIT 授权范围。
