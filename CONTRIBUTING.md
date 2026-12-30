# 参与贡献 / Contributing

感谢你关注并帮助改进 **HyperNav-Watch6（SLZ Edition）**。请先阅读 [README](README.md) 与 [更新日志](docs/CHANGELOG_RW6.md)。

## 本地开发

需要 Git 和 Node.js `>= 22`（推荐 24）：

```bash
npm test
npm run check:public
npm run preview
```

贡献手表界面、协议与单元测试不需要真机、签名私钥或小米 SDK。Android 端改动需配置 JDK 21 与 Android SDK 35，并自行放置小米互联 SDK AAR（见 [`android/app/libs/README.md`](android/app/libs/README.md)）。请勿索取或提交任何签名私钥。

## 报告问题

请使用 Issue 模板填写双端版本、手机系统（如 HyperOS 版本）、手表型号（Redmi Watch 6）、小米运动健康与高德地图版本、复现步骤及手表设置页底部的「链路诊断」代码。

导航文字请替换为“示例道路”“左转 200 米”等虚构内容；截图请裁去个人账号与真实路线。安全与隐私问题请阅 [SECURITY.md](SECURITY.md)。

## 提交 Pull Request

1. Fork 本仓库并创建功能分支，每个 PR 聚焦一个问题。
2. 保留 `com.autonavi.minimap` 包名过滤与原文兜底，不编造转向或路线。
3. 严格遵守 Xiaomi Vela 4.0 安全 CSS 规范（纯 Hex，避免 `linear-gradient` / `box-shadow` / `rgba`）。
4. 为行为变化补充有意义的测试，提交前运行 `npm test`、`npm run check:public` 与 `git diff --check`。
5. 联系维护者 **SLZ**：`3179382863@qq.com`。

提交原创贡献即表示你有权提供这些内容，并同意按项目 [MIT 许可证](LICENSE) 分发；第三方组件保留各自原有许可。
