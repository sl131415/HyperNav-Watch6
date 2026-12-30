<div align="center">

<img src="docs/images/app-icon.png" width="112" height="112" alt="HyperNav-Watch6 Icon" />

# HyperNav-Watch6

**把 Apple Watch 级高德全模式导航，装进 Redmi Watch 6**

*Liquid Glass OLED · 全模式自动拉起 · HyperOS 焦点通知解析 · 差异化 Taptic 震动 · 100% 开源无广告*

[![Release](https://img.shields.io/badge/Release-v0.4.1--rw6-0A84FF?style=flat-square&logo=github)](https://github.com/sl131415/HyperNav-Watch6/releases/tag/v0.4.1-rw6)
[![Author](https://img.shields.io/badge/Author-SLZ-1C1C1E?style=flat-square&logo=github&logoColor=white)](#作者与联系)
[![Contact](https://img.shields.io/badge/Contact-3179382863%40qq.com-0A84FF?style=flat-square&logo=maildotru&logoColor=white)](mailto:3179382863@qq.com)
[![Watch](https://img.shields.io/badge/Redmi%20Watch%206-432%C3%97514%20%C2%B7%20Vela%204.0-30D158?style=flat-square)](#核心特性)
[![Android](https://img.shields.io/badge/Android-8.0%E2%80%9316-3DDC84?style=flat-square&logo=android&logoColor=white)](#快速安装)
[![Tests](https://img.shields.io/badge/Tests-48%20JS%20%2B%2035%20JUnit%20Pass-30D158?style=flat-square)](#源码编译与校验)
[![License](https://img.shields.io/badge/License-MIT-white?style=flat-square)](LICENSE)

[**简体中文**](README.md) · [**English**](README_EN.md) · [**更新日志**](docs/CHANGELOG_RW6.md) · [**下载安装**](https://github.com/sl131415/HyperNav-Watch6/releases/latest)

<br />

<img src="docs/images/hero-banner.png" width="100%" alt="HyperNav-Watch6 Hero Banner" />

</div>

---

## 为什么做这个项目？

Redmi Watch 6 拥有极佳的 `432 × 514` OLED 大方屏，但官方应用商店长期缺少高德地图腕上导航；部分第三方方案闭源收费，或仅支持步行/骑行，在小米 HyperOS 上还会出现**地铁/公交不拉起、焦点通知读不到、发送失败 `202` 误报断连**等问题。

| 对比维度 | 官方应用商店 | 第三方闭源导航 | **HyperNav-Watch6 (SLZ)** |
| :--- | :---: | :---: | :---: |
| 是否开源 / 免费 / 无广告 | — | ❌ 闭源 / 部分付费 | ✅ **MIT 开源 · 零广告** |
| Redmi Watch 6 原生 `432×514` 适配 | ❌ 无高德 | ⚠️ 部分拉伸 | ✅ **1:1 像素级适配** |
| 步行 / 骑行 / 驾车 / 打车自动拉起 | — | ⚠️ 多仅步骑 | ✅ **全模式自动拉起** |
| **地铁 / 公交 / 换乘 / 即将下车 / 出站** | — | ❌ 不支持 | ✅ **原生支持 + 重点警示** |
| **小米 HyperOS 焦点通知 JSON 解析** | — | ❌ 易漏抓 | ✅ **安全递归解析 `miui.focus.param`** |
| **Liquid Glass OLED 旗舰视觉 & 图标** | — | ⚠️ 基础 UI | ✅ **预渲染玻璃分层 + 双切面蓝宝石徽标** |
| **Vela 4.0 `发送失败 (202)` 根治** | — | 未知 | ✅ **已根治 + 内置链路诊断码** |
| 数据隐私 | — | 未知 | ✅ **纯本地蓝牙互联 · 零联网权限** |

---

## 界面画廊 · 432×514 原生 1:1 渲染

> 所有截图均直接渲染自本仓库 `wearable/src/pages/index/index.ux` 真实运行代码（无 PS、无概念图）。

<div align="center">
<img src="docs/images/screens-showcase.png" width="100%" alt="HyperNav-Watch6 Screens Showcase" />
</div>

- **步行 / 骑行（翡翠绿 `#30D158`）**：大字号距离与箭头、当前道路名、ETA 胶囊与原文查看
- **地铁 / 公交（导航蓝 `#0A84FF`）**：线路与方向自适应防孤字换行、剩余站数清晰醒目
- **换乘 / 下车 / 出站（琥珀橙 `#FF9F0A`）**：全卡片琥珀警示高亮，配合差异化 Taptic 震动提醒
- **待机主屏（钛金深空灰）**：旗舰双切面导航徽标、专属 **`SLZ`** 铭牌、四模式微胶囊与一键「演示体验」

---

## 核心特性

1. **全模式高德自动拉起**：无需 `ongoing` 标志位，自动识别步行、骑行、驾车、打车、地铁、公交、轻轨、换乘、即将到站下车与出站口提示，自动过滤高德广告与优惠券通知。
2. **HyperOS 焦点通知增强解析**：手机端同时提取 `EXTRA_TITLE_BIG`、`EXTRA_INFO_TEXT` 及小米 HyperOS 焦点通知 `miui.focus.param` JSON 字段，解决澎湃 OS 下地铁/公交卡片抓不全的问题。
3. **Liquid Glass OLED 旗舰美学**：严格遵守 Xiaomi Vela 4.0 安全 CSS 规范，采用 4×/8× 超采样预渲染玻璃顶光卡片底图、内发光徽章、SF 风格矢量图标（含 `metro` / `bus` / `transfer` / `exit`）与双切面蓝宝石钛金导航箭徽。
4. **差异化 Taptic 震动反馈**：普通转向、即将换乘/下车、出站采用不同震动节奏，骑车或挤地铁无需频繁抬腕盯屏。
5. **彻底根治 Vela 4.0 `发送失败 (202)`**：`interconnect.send` 严格传递纯 JS `Object`（而非 JSON 字符串），`fail` 回调不再粗暴覆写主界面为断连状态，并在设置页底部新增 `connection.diagnosis` 链路诊断码。
6. **真机联调演示器**：手机端与手表端均内置 `步行左转 / 地铁 3 站 / 换乘警示 / 即将下车 / 驾车环岛` 五大场景一键推送与切换，不出门也能验收完整效果。

---

## 双端协作架构

> **为什么需要手机端？** Redmi Watch 6 为纯蓝牙 5.4 手表（无 Wi-Fi / eSIM / 独立高德 App）。手机端负责无感监听高德通知与 HyperOS 焦点通知，解析为轻量结构化 JSON 后，通过**小米官方穿戴互联 SDK（Bluetooth Interconnect）**直推手表。

```mermaid
flowchart LR
    A["高德地图 Amap<br/>(步行/骑行/驾车/地铁/公交)"] -->|系统通知 / miui.focus.param| B["Android 手机端<br/>NavigationNotificationListener"]
    B --> C["NavigationParser<br/>全模式解析 + 广告过滤"]
    C --> D["WearBridge<br/>小米穿戴互联 SDK (BT)"]
    D -->|"纯 JS Object (防 202)"| E["Redmi Watch 6 手表端<br/>Xiaomi Vela 4.0 (.rpk)"]
    E --> F["Liquid Glass OLED 渲染<br/>翡翠绿 / 导航蓝 / 琥珀橙"]
    E --> G["差异化 Taptic 震动<br/>& 常亮控制"]
```

---

## 快速安装

### 1. 下载同源签名双端安装包

前往 [**Releases · v0.4.1-rw6 (SLZ Edition)**](https://github.com/sl131415/HyperNav-Watch6/releases/tag/v0.4.1-rw6) 下载：

- 手表端：`Watch6-HyperNav-0.4.1-rw6.rpk`（约 `8.41 MB`）
- 手机端：`Phone-HyperNav-0.4.1.apk`（约 `0.91 MB`）
- 校验清单：`SHA256SUMS.txt`

> **同源签名升级提示**：从早期 `0.2.4-rw6` / `0.3.0-rw6` / `0.3.1-rw6` / `0.4.0-rw6` 升级时**无需卸载旧版**，双端直接覆盖安装即可，桌面与界面同步更新为最新 **SLZ Edition**。

### 2. 安装手表端 `.rpk`

1. 电脑端下载并打开免费开源工具 [**AstroBox-NG**](https://github.com/AstralSightStudios/AstroBox-ng)（v2.2.x）。
2. 将 Redmi Watch 6 与电脑配对连接（*注意：连接 AstroBox 期间会暂时断开与手机的蓝牙连接*）。
3. 将 `Watch6-HyperNav-0.4.1-rw6.rpk` 拖入安装并等待完成。
4. **完成后断开 AstroBox，把手表重新连回手机「小米运动健康」App。**

### 3. 安装与配置手机端 `.apk`

1. 在 Android 手机（Android 8.0–16）上安装 `Phone-HyperNav-0.4.1.apk`。
2. 打开「腕上导航」手机端，按引导开启以下权限：
   - **通知使用权**：允许读取高德地图通知
   - **后台无限制 / 省电策略**：设为「无限制」（防止 HyperOS / MIUI 杀后台）
   - **自启动**（推荐开启）：确保锁屏与切后台持续同步
3. 在「小米运动健康」App 保持手表**已连接**状态；若高德使用地铁/公交导航，请确认手机系统允许高德发送**通知与焦点通知**。

### 4. 一键验收

- 在手机端点击 **「真机联调测试」**，选择 `地铁 3 站` 或 `换乘警示`，手表应立刻切换主题色并震动。
- 也可直接在手表待机主屏点击 **「演示体验」** 预览全部场景。

---

## 常见问题（FAQ）

<details>
<summary><b>Q1：手表提示「发送失败 (202)」或「连接不可用」？</b></summary>

`0.3.1-rw6` 及 **`0.4.1-rw6` 已根治该问题**。根本原因是 Xiaomi Vela 4.0 的 `@system.interconnect` 在 `send({ data })` 时强制要求传入纯 JS `Object`，传入 JSON 字符串会直接返回 `202 Parameter error`。

升级到 `v0.4.1-rw6` 后，如仍未收到数据，请打开手表端**设置页 → 滑动到底部查看「链路诊断」数字**：
- `0` / 正常握手：等待手机端推送或点「真机联调测试」触发一次
- `204` / `1001`：手表端与小米运动健康尚未完成重连，或手机端尚未对本 App 授予关联通信权限——请在手机「小米运动健康」里确认设备在线，并打开一次手机端「腕上导航」点击重连。
</details>

<details>
<summary><b>Q2：为什么 RPK 安装包有 8.41 MB？</b></summary>

安装包内嵌了 `BandKai.ttf` / `BandRound.ttf` / `BandSong.ttf` 三套可选字体（共约 7 MB）以兼容多字体设置；首次打开时若觉得冷启动略慢属正常现象，可在设置页保持默认系统字体以获得最快响应。
</details>

<details>
<summary><b>Q3：高德开启导航后，手表没有自动弹窗？</b></summary>

请逐项检查：
1. 手机端「通知使用权」是否处于开启状态（重启手机后个别系统需重新切换一次）。
2. 高德地图 App 内的导航通知与「焦点通知 / 灵动岛通知」是否开启。
3. 手机端是否被 HyperOS 冻结后台（设为「无限制」+ 锁定多任务卡片）。
</details>

<details>
<summary><b>Q4：iPhone 能不能配合使用？</b></summary>

目前手机端基于 Android `NotificationListenerService` + 小米穿戴互联 Android SDK，**暂不支持 iOS 手机**。主力使用 iPhone 时无法后台静默推送实时导航。
</details>

---

## 源码编译与校验

> 本公开仓库遵循隐私与许可证合规要求，**不包含**任何签名私钥（`signing/`、`wearable/sign/`）或闭源小米官方 SDK（`android/app/libs/*.aar`）。详见 [`PRIVACY.md`](PRIVACY.md) 与 [`SECURITY.md`](SECURITY.md)。

### 环境要求

- **Node.js** `>= 22`（用于手表端快应用构建与单测）
- **JDK 21** + **Android SDK 35**（用于 Android 手机端构建）
- **Python 3.10+** + `pillow` + `numpy`（可选，仅重绘图标/卡片底图时使用）
- 小米官方穿戴互联 SDK：自行前往小米开放平台下载后放入 `android/app/libs/xms-wearable-lib_1.4_release.aar`（详见 [`android/app/libs/README.md`](android/app/libs/README.md)）

### 常用命令

```bash
# 1. 运行手表端与工具链单测（48 项全绿）
npm test

# 2. 检查开源安全合规（无密钥/无闭源二进制）
npm run check:public

# 3. 构建手表端 .rpk（需先自行放置签名到 wearable/sign/debug/）
npm run deps:wearable
npm run build:wearable

# 4. 校验打包结果与视觉资产
node tools/check-wearable-package.cjs

# 5. 运行 Android 端单测（35 项 JUnit 全绿）
cd android && ./gradlew testDebugUnitTest

# 6. 可选：重新生成视觉资产（图标 / Liquid Glass 底图 / 交通矢量图标）
python tools/gen-transit-icons.py
python tools/gen-visual-assets.py
```

---

## 仓库结构

```text
HyperNav-Watch6/
├── android/                  # Android 手机端（通知/焦点通知解析 + 小米穿戴互联 + 联调台）
│   └── app/src/main/java/    # NavigationParser / NotificationListener / WearBridge / MainActivity
├── wearable/                 # Redmi Watch 6 手表端（Xiaomi Vela 4.0 快应用 · 432×514）
│   ├── src/common/           # Liquid Glass 卡片底图、SF 矢量图标、协议与主题配色
│   ├── src/pages/index/      # 主导航卡片、待机主屏（含 SLZ 铭牌）、3 键 Dock 与设置/诊断页
│   └── test/                 # 48 项单元测试（布局、协议、settings、202 防护）
├── tools/                    # 视觉资产生成脚本、包体校验、公开合规扫描与预览工具
├── docs/                     # 展示图与更新日志（CHANGELOG_RW6.md）
├── LICENSE                   # MIT License
├── PRIVACY.md                # 隐私与权限说明
├── SECURITY.md               # 安全漏洞反馈指南
└── THIRD_PARTY_NOTICES.md    # 第三方组件与字体许可说明
```

---

## 作者与联系

- **作者 / 维护者**：**SLZ**
- **联系邮箱**：[**`3179382863@qq.com`**](mailto:3179382863@qq.com)
- **项目主页**：[https://github.com/sl131415/HyperNav-Watch6](https://github.com/sl131415/HyperNav-Watch6)
- **问题反馈**：欢迎提交 [GitHub Issue](https://github.com/sl131415/HyperNav-Watch6/issues) 或发邮件交流！

---

## 致谢与许可证

- 本项目基于 MIT 开源项目 [**`Gu-Mie/wrist-navigation`**](https://github.com/Gu-Mie/wrist-navigation) 进行面向 **Redmi Watch 6（`432×514` · Xiaomi Vela 4.0）** 的深度重构、全模式扩展与 Liquid Glass 旗舰视觉升级，衷心感谢上游原作者及所有贡献者的开源贡献！
- 感谢开源穿戴管理工具 [**`AstroBox-NG`**](https://github.com/AstralSightStudios/AstroBox-ng) 提供便捷的本地安装体验。
- 本项目与高德地图（AutoNavi）及小米（Xiaomi）无官方关联；相关商标归各自权利人所有。
- 开源协议：[**MIT License**](LICENSE)。如果你觉得这个项目帮到了你，欢迎点一个 **Star ⭐** 支持！

<div align="center">
<sub>Designed &amp; Crafted by <b>SLZ</b> · Contact: <a href="mailto:3179382863@qq.com">3179382863@qq.com</a></sub>
</div>
