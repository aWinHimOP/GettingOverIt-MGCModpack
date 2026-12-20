# 13 · MGCModpack 工具箱（MGCToolbox）

> 安卓端辅助工具 **MGCModpack 工具箱**：用于把 GitHub Releases 的补丁 zip 与玩家自备的 1.9.2 原版 APK 在手机本地合成可安装 APK，并管理本地/云端地图与 mod。
> 源码与下载：[aWinHimOP/MGCModpack-Toolbox](https://github.com/aWinHimOP/MGCModpack-Toolbox) · [Releases](https://github.com/aWinHimOP/MGCModpack-Toolbox/releases)（当前版本 **1.3**，versionCode 10）。
> 补丁 zip 的格式与发布规则见 [06 · 发布与版本机制](06-发布机制简介.md)，Modpack / Mappack 格式见 [10](10-Modpack详解.md) / [09](09-Mappack详解.md)，版权说明见 [00](00-安装与版权.md)。

---

## 1. 它是什么、解决什么问题

MGCModpack 从 `1.28.0-beta.5(159)` 起不再直接分发完整 APK，GitHub Releases **只提供补丁 zip**（新版 APK 相对官方 1.9.2 原版 APK 的差异文件）。**1.9.2 原版游戏 APK 需要玩家自行通过合法渠道获取**；工具箱在手机本地完成：

1. 读取 GitHub 仓库最新 Release 的信息，一键下载补丁 zip；
2. 把 **1.9.2 原版 APK（玩家自备）+ 补丁 zip** 合并：补丁条目覆盖/追加到原版 APK，移除旧签名，再用内置 `mgc-test` 密钥做 V1（JAR）签名，输出可安装的 `MGCModpack-<版本>.apk`；
3. 查看、导入、删除、开关本地地图包与 mod 包（支持整包与文件夹包、长按多选删除）；
4. 查看云端地图 / 云端模组链接并直链下载到工具箱目录，外链用系统浏览器打开；
5. 查看设备信息（型号、分辨率、刷新率、ABI、SoC、Android 版本、内核版本）与 GitHub Pages 连通性；
6. 工具箱自身支持更新检测、下载后自动调用系统安装器；
7. 工具箱界面支持跟随系统 / 简体中文 / English。

工具箱是纯手机端 Java 应用，**不需要 root，也不内置、不下载游戏本体**。

> 版权提醒：1.9.2 原版 APK 与本地合成后的 APK 都包含游戏本体版权内容，请自行通过合法渠道获取原版 APK，不要传播、上传或再次分发合成后的 APK。详见 [00 · 安装与版权](00-安装与版权.md)。

---

## 2. 安装与权限

### 2.1 安装

- 从 [MGCModpack-Toolbox Releases](https://github.com/aWinHimOP/MGCModpack-Toolbox/releases) 下载最新 APK 安装；
- 工具箱是独立 APK，与游戏安装包互不影响，也不需要与游戏同签名；
- 支持 Android 8+（实际目标基于游戏 1.9.2 运行环境与现代文件权限模型设计）。

### 2.2 权限

| 权限 | 用在哪里 | 怎么授予 |
|---|---|---|
| **所有文件访问权限**（Android 11+ `MANAGE_EXTERNAL_STORAGE`） | 读写 `/sdcard/MGCModpack`、导入地图/mod、读取原版 APK/补丁 zip、写入合成产物 | 系统设置中授予，或在工具箱「设置 → 文件」页点「申请所有文件访问权限」 |
| **安装未知应用**（Android 8+ `REQUEST_INSTALL_PACKAGES`） | 「安装产物」与工具箱自更新时拉起系统安装器 | 首次点击安装时按系统提示授权 |
| 网络权限 | 读取 GitHub Releases / GitHub Pages、下载补丁 & 云端资源 | 安装时自动获得 |

工具箱**不需要 root**；不自动申请所有文件权限，启动后由用户在需要时授予。

### 2.3 数据目录

| 路径 | 用途 |
|---|---|
| `/sdcard/MGCModpack/` | 公共数据根（与游戏公共存储模式一致） |
| `/sdcard/MGCModpack/Toolbox/downloads/` | 云端链接下载、最新补丁 zip、自更新 APK |
| `/sdcard/MGCModpack/Toolbox/outputs/` | 合成签名后的输出 APK（每次合成前清空旧产物） |
| `/sdcard/MGCModpack/Maps/` | 游戏地图目录（工具箱本地地图页读写） |
| `/sdcard/MGCModpack/Mods/` | 游戏 mod 目录（工具箱本地 Mod 页读写） |

如果 `/sdcard/MGCModpack` 不存在，先启动一次游戏生成目录，或在工具箱里触发目录创建。

---

## 3. 页面说明

底部导航共 5 个页签：**主页 / 安装 / 地图 / Mod / 设置**。

### 3.1 主页

- **MGCModpack 最新版本**：从发布站点 `index.json` 读取正式频道版本（当前为 `1.28.0-beta.6(175)` 这一类构建号），标注「来自 GitHub Pages 发布站点」；点击卡片可刷新；
- **GitHub Pages 连接**：每 60 秒自动检测一次（也可点击刷新），显示「已连接（绿色）/ 检测中 / 连接失败」、延迟 ms 与检测时间；请求 `index.json?t=时间戳` 绕过缓存；
- **设备信息**：设备型号、真实屏幕分辨率、刷新率（Hz）、支持指令集 ABI、SoC（API 31+ Build.SOC_*，低版本回退 hardware/board）、Android 版本、内核版本（`os.version`）。

### 3.2 安装（补丁包合成）

安装页分三块：

1. **GitHub Releases 最新版本**
   - 通过 GitHub API 读取 `releases/latest`，显示版本标签、发布说明与补丁资产名/大小；
   - 点击「下载最新补丁 zip」：下载 Release 里的补丁 zip 到 `Toolbox/downloads/`，自动填入下方「补丁 zip」选择框；
   - 下载过程显示进度，失败可重试；同名文件自动加时间戳，不覆盖已有文件。
2. **手动选择文件**
   - ① 选择原版 APK：必须是**官方 1.9.2 原版 APK**（显示已选文件名）；
   - ② 选择补丁 zip：可使用顶部一键下载的补丁 zip，也可从文件管理器选择（如 `MGCModpack1.28.0-beta.6.zip`）；
   - 点击「开始合成并签名」：合并差异并签名，过程写入执行日志；
   - 合成成功后生成 `Toolbox/outputs/MGCModpack-<最新Release标签>.apk`；每次合成前清空 `outputs/` 旧产物，产物文件名跟随最新 Release 标签。
3. **安装产物**
   - 合成成功后按钮可用，点击拉起系统安装器；
   - 没有「安装未知应用」权限时会提示去系统设置授权；
   - 输出 APK 与 MGCModpack 官方包使用同一签名（`mgc-test`），可直接覆盖安装旧版（保留存档与 HotUpdate；卸载才会丢应用数据）。

#### 合成与签名原理（详细）

1. 读取补丁 zip 全部条目（相对路径 → 字节）；
2. 遍历 1.9.2 原版 APK 每个条目：命中补丁路径就替换为补丁字节，否则保留原版字节；跳过原版 `META-INF/` 下旧签名文件（`.SF/.RSA/.DSA/.EC/MANIFEST.MF`）；
3. 把原版没有、补丁新增的条目追加进去；
4. 用内置 V1 签名器（`V1Signer`）和打包固定的密钥（`assets/signing/private.pem` + `cert.pem`，别名 `mgc-test`）对合并后的 APK 做 JAR 签名；
5. 输出新 APK 到 `outputs/`，原版 APK 与补丁 zip 都不修改。

> 为什么只能用 1.9.2 原版？补丁 zip 是「相对 1.9.2 原版的差异集」，用其它版本或已被修改的 APK 作为基础包，可能出现文件缺失/版本不一致、闪退、签名冲突。补丁 zip 不包含删除标记，原版里有而补丁里没有的文件会保留原版内容。

### 3.3 地图 / Mod 页

两个页签结构相同，各自有入口页与三个子页：

- **入口页**
  - 「本地地图 / 本地模组」：进入本机管理页；
  - 「云端地图 / 云端模组」：进入云端链接页；
  - 底部提示：
    - Mod 开关互相独立，修改后需重新进入游戏生效；
    - **文件夹地图互斥**：开启一个文件夹地图会自动关闭其它文件夹地图；地图包（`.mappack`/`.zip`）与 `.modpack` 的开关互相独立，不互斥。
- **本地页**
  - 扫描并列出 `/sdcard/MGCModpack/Maps/`（地图）或 `/sdcard/MGCModpack/Mods/`（Mod）；
  - 支持「整包」（`.mappack` / `.zip` / `.modpack`）与「文件夹包」；
  - 每个包有启用/停用开关：直接写对应的 `MapPackState.xml` / `ModpackState.xml`；
  - 顶部「导入文件」：地图可选 `.mappack / .zip`，Mod 选 `.modpack`，通过系统文件选择器导入到对应目录（同名覆盖前弹窗确认）；
  - **长按**进入多选模式：点击切换勾选、全选、取消、确认后删除（文件夹递归删除）；返回键先退出多选；
  - 「刷新列表」重新扫描。
- **云端页**
  - 从发布站点拉取链接列表并去重展示，来源包括：
    - `netdisk.json`：网盘链接（`kind = map / mod / apk`）；
    - `index.json`：`artifacts[]`（官方/社区包最新版本直链）；
    - `community/index.json`：社区包补充清单；
  - **直链**（`.modpack` / `.mappack` / `.zip` / `.apk` 等）点击直接下载：按钮背景是从左到右的冰蓝进度条，显示百分比/已下载/重试；文件保存到 `Toolbox/downloads/`，用 `.part` 中转，完成后改名，同名自动加时间戳；
  - **外链**（网盘等）调用系统默认浏览器打开；
  - 可刷新列表；网络异常显示状态与重试。

### 3.4 设置页

设置页使用子页入口：

- **文件**：显示所有文件权限状态、数据根路径、输出目录、工具箱版本与签名标识；提供「申请所有文件访问权限」按钮；
- **语言 · Language**：三选一（跟随系统 / 简体中文 / English）；默认跟随系统，非中文系统语言显示英文；语言切换即时生效；
- **更新**（位于「关于」上方，1.3 起）：
  - 顶部卡片显示 `aWinHimOP/MGCModpack-Toolbox` 最新 Releases 版本（`releases/latest`，tag 作版本号，资产选 `.apk`）；
  - 当前版本取 `PackageManager.versionName`，与最新 tag 做数字段比较（忽略前导 `v`），只有更高版本才提示更新；
  - 「自动更新提醒」开关（默认开启，本地 SharedPreferences 持久化）：每次启动后在后台检查一次最新 Release，有新版弹出更新弹窗；
  - 更新弹窗：左侧 **更新**、右侧 **取消**；点「更新」下载最新 APK 到 `Toolbox/downloads/`，下载完成后**自动拉起系统安装器**；点「取消」关闭弹窗；
  - 弹窗按钮下方和更新页「手动更新」按钮下方都有灰色小字「重新尝试安装」：若已下载过更新包（例如上次取消安装/安装权限未给），点它会再次调用安装器，无需重新下载；
  - 「手动更新」按钮：立即检查最新 Release，有新版弹更新弹窗，没有则提示已是最新版本；
  - 未授予「安装未知应用」时会提示去系统设置，授权后回来点「重新尝试安装」；
  - 下载/安装使用 `ApkProvider` 的 `content://` URI（支持 `downloads` 与 `outputs` 两个目录）。
- **关于**：版本信息、说明与 GitHub 仓库入口（浏览器打开仓库地址）。

---

## 4. 从下载到安装：完整流程速查

```text
1. 工具箱 Releases 下载并安装 MGCToolbox APK
2. 准备官方 1.9.2 原版 APK（合法渠道自备）
3. 授予「所有文件访问权限」+「安装未知应用」
4. 工具箱「安装」页 → 下载最新补丁 zip（或手动选择本地 zip）
5. 选择 1.9.2 原版 APK → 开始合成并签名
6. 输出 MGCModpack/Toolbox/outputs/MGCModpack-<版本>.apk
7. 点「安装产物」→ 覆盖安装（同签名）
8. 启动游戏联网热更核心 DLL / 语言包 / 配置
9. 「地图」「Mod」页管理本地包，或在游戏内「社区/资源」下载
```

---

## 5. 常见问题

| 现象 | 原因 / 处理 |
|---|---|
| 点「开始合成并签名」提示请先选择原版 APK 和补丁 zip | 两个文件都必须选择；可先点安装页顶部「下载最新补丁 zip」自动填入补丁 |
| 提示尚未获取到最新 Release | 安装页顶部还在请求 GitHub API，等显示版本号或点刷新重试 |
| 合成后安装失败「签名不一致」 | 基础 APK 不是官方 1.9.2，或之前装的是其它签名版本；用干净 1.9.2 原版重新合成，或按系统提示卸载旧版（会丢存档） |
| 无法安装 APK | 未授予「安装未知应用」；或 Android 版本高于 V1 签名方案支持范围（工具箱输出 V1 签名，面向 targetSdk 28 的 1.9.2 基座） |
| 导入/开关包失败 | 未授予所有文件访问权限，或 `/sdcard/MGCModpack` 不存在（先启动一次游戏生成目录） |
| 云端列表为空 | 发布站点网络不通或 `netdisk.json` / `index.json` 还没有对应 kind 的条目；点刷新重试 |
| 下载中断 | 下载失败会保留状态并提示重试；重试会重新创建下载文件，同名文件自动加时间戳不覆盖 |
| 工具箱检查更新失败 | GitHub API 网络不稳定；稍后重试，或手动到工具箱 Releases 页下载 APK 安装 |
| 语言没变化 | 设置 →「语言 · Language」三选一后重新进入页面；工具箱语言独立于游戏内 MGCModpack 语言，互不影响 |
| 本地包列表没有刚放进去的文件 | 点击「刷新列表」；确认文件放在 `/sdcard/MGCModpack/Maps/` 或 `/sdcard/MGCModpack/Mods/` 根目录（文件夹地图必须是 `Maps/<地图名>/` 且里面有 `.scene`） |
