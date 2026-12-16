<div align="center">

<img src="picture/about-icon.png" width="120" alt="MGC Modpack">

# MGC Modpack

**《Getting Over It（掘地求升）》手机版的非官方扩展模组包**

热更新 · Mod 系统 · 地图包 · 内置资源下载

[**🌐 官网 / 下载页**](https://awinhimop.github.io/GettingOverIt-MGCModpack/) · Bilibili **@aWinHimOP** · QQ 群 **549361403**

</div>

---

## 这是什么

给《Getting Over It》安卓版**加一层可热更新的扩展**。

游戏本体一个字节都不改 —— 启动时由 `MGCLoader` 把逻辑挂到游戏进程上，
所以修 bug、加功能都**不用重新分发安装包**，玩家下次启动自动就是新版。

这个仓库只做一件事：**当更新服务器 + 项目主页**。
客户端启动时来这里拉版本清单、配置和更新文件；官网也放在这里。

> ### ⚠ 本仓库不提供安装包
>
> **GitHub 仓库和 GitHub Pages 上都不放 APK，也不放游戏本体。**
> 下载请走官网的[下载页](https://awinhimop.github.io/GettingOverIt-MGCModpack/download.html)（网盘渠道）。
> 这里只存放版本清单、配置和热更新用的文件，**不构成对游戏或成品的再分发**。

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

1. 从 [下载页](https://awinhimop.github.io/GettingOverIt-MGCModpack/) 拿安装包
2. 首次启动自动同步最新版本（需要联网；断网可在加载页点「离线模式」）
3. 进游戏，左上角暂停键 → 左侧菜单就是各个页面
4. 「社区 / 资源」页可搜索、按来源筛选并下载 Mod / 地图包；下载完成后在「Mod(模组)」「Map(地图)」里启用
5. 需要快捷键时，到 设置 → 快捷键 打开「显示快捷键」，可拖动按键位置、改编号/图标/透明度

> 只支持 **安卓**，游戏版本 **1.9.2**。当前站点版本：`1.28.0-beta.5`（核心 DLL 热更；安装包仅通过网盘分发）。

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

文档内容已按当前源码（`1.28.0-beta.5`，2026-12）核对：含快捷键长按/视觉状态/基准分辨率布局、资源页搜索与分类过滤、社区 mod 自动更新、Modpack 持久化加密缓存与 `.stamp` 资源缓存等实现。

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

4. **本仓库不托管安装包。** GitHub 仓库与 GitHub Pages 上**不放 APK、不放游戏本体、不放成品安装包**，
   只存放版本清单、配置与热更新文件。所有安装包仅通过网盘等第三方渠道分发，与 GitHub 无关。

5. **禁止商业用途。** 不得售卖、付费分发、捆绑推广或以任何形式从中获利。

6. **使用风险自负。** 修改运行时行为属于非官方修改，可能导致**崩溃、存档损坏、进度丢失**
   或与其他软件冲突。本项目按「现状」提供，不提供任何担保，作者不承担由此产生的损失。

7. **不收集个人信息。** 客户端会访问本仓库以获取清单、配置与图标，这些请求不含个人信息。

8. **素材来源。** 项目内部分素材来自网络，版权归原作者所有；如有侵权请联系删除。

**不同意以上任何一条请不要使用。**

---

完整许可证见 [LICENSE](LICENSE)（MIT，仅适用于本仓库的代码）。