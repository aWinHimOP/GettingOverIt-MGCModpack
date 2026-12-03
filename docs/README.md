# MGCModpack 开发者文档

> 面向给 MGCModpack 写 **mod / 地图包 / 外接工具** 的开发者。
> 本目录随每次站点发布自动同步到公开仓库，地址：<https://awinhimop.github.io/GettingOverIt-MGCModpack/docs/>

## 文档范围

只覆盖两个程序集，这也是 mod 开发实际会引用到的全部：

| 程序集 | 定位 | 你什么时候需要它 |
|---|---|---|
| **MGCModpack.dll** | MGC 框架层（热更） | 写 mod 必用：`ModBase`、快捷键、分段计时、地图、存储、Hook、日志 |
| **Assembly-CSharp.dll** | 游戏本体（冻结） | 需要读游戏状态 / 操作玩家 / 读存档 / 拿 UI 引用时用 |

> `MGC.Modpack.dll`（mod 自身）、`MGCLoader.dll`（加载器）、`AetherLib.dll` 不在本文范围——前者是你的代码，后两者是冻结层/工具层，mod 不应引用。

## 目录

1. [快速开始](01-快速开始.md) — 第一个 mod、工程引用、编译、部署、调试
2. [MGCModpack API 参考](02-MGCModpack-API.md) — **完整 API**：全部命名空间、类型、方法签名（167 个类型，逐类列出）
3. [Assembly-CSharp API 参考](03-Assembly-CSharp-API.md) — 游戏侧关键类型、可访问字段、Hook 点
4. [Mod 开发契约](04-Mod开发契约.md) — 生命周期、显隐铁律、快捷键、配置、UI、常见坑
5. [发布与热更](05-发布与热更.md) — 频道 / pin / 版本门禁 / 文档如何随发布同步
6. [工具链](06-工具链.md) — mgcpush、构建、加密工具、星链远程调试

## 约定

- **阅读顺序**：先 01 → 04（契约）→ 按需要查 02/03 → 发布时看 05。
- **API 真实性**：02/03 的签名由 Mono.Cecil 从实际 DLL 反射导出，不是手写猜测；提取工具与原始输出见私有仓 `08_缓存/work/api_extract/`。
- **版本**：文档跟随站点最新发布；当前稳定频道见根目录 `channels.json`。API 有变更时以 DLL 实际签名为准。
- **命名**：`MGC.*` 是框架命名空间；`GOI.GameAPI.*` 是游戏侧插桩桥；`I2.*`/`FogVolume*`/`FxPro*` 等第三方类型不在覆盖范围。

## 你能做什么

- **写 mod**：继承 `ModBase`，用 `RegisterAction`/`RegisterShortcut` 挂功能，用 `MGCStorage` 读写文件。
- **写地图**：实现 `IMap` 或放文件夹地图 / 地图包，见 [02 的 MapSystem 章节](02-MGCModpack-API.md#map系统)。
- **读游戏状态**：用 `GOI.GameAPI.References` 拿全局引用，见 [03](03-Assembly-CSharp-API.md)。
- **挂游戏事件**：用 `MGC.Hooks.HookBus` 订阅 `win.check` 等站点，见 [02 的 Hooks 章节](02-MGCModpack-API.md#hooks)。
- **发布 mod**：走社区源 / 网盘源 / modpack，见 [04](04-Mod开发契约.md#modpack-与分发)。

## 许可与免责

本项目基于《Getting Over It with Bennett Foddy》移动端 1.9.2 修改，仅供学习交流，禁止商业用途。详见仓库根目录 `LICENSE`。游戏本体程序集（`Assembly-CSharp.dll` 等）与资源版权归原作者所有，不在 MIT 授权范围。
