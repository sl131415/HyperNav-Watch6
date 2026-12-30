# HyperNav-Watch6 更新日志 / Changelog

作者 / Maintainer：**SLZ**（联系邮箱：`3179382863@qq.com`）  
面向设备：**Redmi Watch 6（`432 × 514` · Xiaomi Vela 4.0）** + Android 配套端（Android 8.0–16）

---

## v0.4.2-rw6（2026-12-30）· 全程 ETA 三项同显 + 切后台防断连 + 中文主页升级

### 功能与真机修复
- **剩余全程里程 + 剩余时长 + 预计到达时间三项同显**：
  - `NavigationParser` 新增剔除转向短距防误判逻辑，支持高德裸格式（如 `3.5公里 · 54分钟 · 14:11到达`）、小时分钟格式与缺省到达时刻自动推算（输出 `3.5 公里 · 54 分钟 · 14:11达`）。
  - `NavigationNotificationListener` 新增自定义 `RemoteViews` 递归提取与全部 `miui.focus*` / 嵌套 `Bundle` 扫描，确保高德后台导航与自定义布局文字不漏抓。
  - 手表端 ETA 胶囊放宽至 `64` 字符并新增自适应字号（`17px / 19px / 21px`），一行完整展示零截断。
- **彻底解决切回手机桌面后「连接已断开 / 等待导航」**：
  - Android 端识别高德后台保活通知并保留上一帧转向与最新 ETA；多条高德通知自动互补融合；增加 `15s / 8s` 抗抖宽限、6 秒稳定心跳、`60s` 活跃判定，并在发送波动时单次原地重试 + 退避自动重连（`3s→6s→12s`）。
  - 手表端 `EXPIRY_MS` 放宽至 `60s`，新增 `4s` 前台自动自愈重连定时器，断开后自动恢复。
  - 手机端新增 **「高德通知抓取诊断」** 弹窗（仅本地显示，不上传不落盘）。
- **修复 `● 导航导航` 叠词 Bug**：未知模式时顶栏统一显示 **`高德导航`**。
- **GitHub 中文检索友好升级**：主 Banner 大标题中文化为「**红米手表 6 高德腕上导航**」，中文 README 主标题、GitHub About 描述与 Topics 同步优化。

### 测试与校验
- JS 单测 **49/49** 全绿、Android JUnit **40/40** 全绿；同源证书指纹保持 `DB:40:2F:F5:...3612B57` 可直接覆盖升级。

---

## v0.4.1-rw6（2026-12-30）· SLZ Edition 品牌专属版

### 品牌与展示升级
- **植入专属 `SLZ` 标识与联系信息**：
  - 手表端待机主屏右上角新增精致钛蓝 **`SLZ` 铭牌**，底部状态条升级为 **`HyperNav by SLZ · 全模式就绪`**，设置页底部升级为 **`HyperNav v0.4.1-rw6 · by SLZ`**。
  - Android 手机端副标题、设置弹窗与底部脚标加入 **`SLZ`** 署名与联系邮箱 **`3179382863@qq.com`**，清理残留「手环」文案统一为「手表」。
  - GitHub 主页展示图 `hero-banner.png`、`screens-showcase.png` 与中英双语 `README` 同步焕新为 **SLZ Edition**。
- **仓库与合规清理**：
  - 移除上游作者私人联系方式及过时旧设备交接文档；清理 Git 历史为干净单条提交。
  - 保留对上游开源基础项目 `Gu-Mie/wrist-navigation` 的致谢及 MIT 衍生声明。

### 校验
- 同源证书 SHA-256 保持不变（`DB:40:2F:F5:...3612B57`），可从 `v0.4.0-rw6` 及更早版本直接覆盖升级。

---

## v0.4.0-rw6（2026-12-30）· Liquid Glass OLED 旗舰美学版

- **全新旗舰 App 图标**：基于 `numpy + Pillow` 程序化光影渲染的双切面蓝宝石钛金导航箭徽 + 蓝绿极光轨道弧（同步覆盖手表端 `icon.png` / `brand_badge.png` 及 Android 全密度 `mipmap-*/ic_launcher{,_round}.png`）。
- **Liquid Glass OLED 分层卡片**：5 套 `396×292` 顶光微光玻璃底图与 5 套 `96×96` 内发光玻璃徽章（`walk` / `metro` / `drive` / `alert` / `idle`）。
- **8× 超采样精细图标**：重绘 SF 风格齿轮、翡翠绿发光太阳与银灰月牙图标。
- **自适应防孤字排版**：`heroMetrics` 按路名长度动态缩放字号，消除长地铁线路名孤字断行。
- **Android 端暗色升级**：同步 Apple 深邃暗色配色体系（`#000000` / `#1C1C1E` / `#0A84FF` / `#30D158`），精修状态栏纯白导航图标 `ic_navigation.xml`。

---

## v0.3.1-rw6（2026-12-30）· 热修 `发送失败 (202)`

- **根因定位**：Xiaomi Vela 4.0 的 `@system.interconnect` 在 `send({ data })` 时强制要求传入纯 JS `Object`，传入 JSON 字符串会返回 `code = 202`（Parameter error）。
- **修复内容**：手表端 `send` 改传纯 `Object`；`protocol.decode()` 兼容 String / ArrayBuffer / 已解析 plain Object；`fail` 回调不再覆写 `connected` 与当前主界面；设置页底部新增 `connection.diagnosis` 实时诊断码。

---

## v0.3.0-rw6（2026-12-30）· 全模式自动拉起 & HyperOS 焦点通知

- Android 端新增 `EXTRA_TITLE_BIG`、`EXTRA_INFO_TEXT` 及安全递归解析小米 HyperOS 焦点通知 `miui.focus.param` JSON 字段。
- 全面放开自动拉起：步行 / 骑行 / 驾车 / 打车 / 地铁 / 公交 / 轻轨 / 换乘 / 即将下车 / 出站，无需 `ongoing` 标志位，自动拦截高德广告与优惠券。
- 4× 超采样生成 SF 风格 `metro` / `bus` / `transfer` / `exit` 32 张多粗细透明图标。
- 手表端升级 watchOS 质感三色卡片、右上角实时时钟、差异化 Taptic 震动与 5 场景演示模式；手机端新增「真机联调测试」一键推表弹窗。

---

## v0.2.4-rw6（2026-12-29）· Redmi Watch 6 首发适配

- 基于 MIT 开源项目 `Gu-Mie/wrist-navigation` 将 `designWidth` 与全局卡片布局深度适配至 Redmi Watch 6 原生 `432×514` 方屏，配置同源签名密钥并完成首次真机安装验证。
