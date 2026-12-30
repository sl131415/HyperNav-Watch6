# 第三方代码、资源与工具 / Third-Party Notices

项目根目录的 [MIT 许可证](LICENSE) 适用于原创代码与文档。以下第三方组件保留各自原有许可。

## 上游基础框架

- 本项目基于 MIT 开源项目 [**`Gu-Mie/wrist-navigation`**](https://github.com/Gu-Mie/wrist-navigation) 进行面向 **Redmi Watch 6（`432×514` · Xiaomi Vela 4.0）** 的深度重构、全模式扩展与 Liquid Glass OLED 旗舰视觉重设计，感谢原作者及所有贡献者。

## 随源码提供的开源字体

| 文件 / 家族 | 上游项目 | 许可与版权声明 |
| :--- | :--- | :--- |
| `BandSong.ttf` / BandSong | [ZCOOL XiaoWei](https://github.com/google/fonts/tree/main/ofl/zcoolxiaowei) | [SIL OFL 1.1](wearable/src/common/fonts/BandSong-OFL.txt) |
| `BandKai.ttf` / BandKai | [LXGW WenKai Lite v1.522](https://github.com/lxgw/LxgwWenKai-Lite/releases/tag/v1.522) | [SIL OFL 1.1](wearable/src/common/fonts/BandKai-OFL.txt) |
| `BandRound.ttf` / BandRound | [ZCOOL QingKe HuangYou](https://github.com/google/fonts/tree/main/ofl/zcoolqingkehuangyou) | [SIL OFL 1.1](wearable/src/common/fonts/BandRound-OFL.txt) |

## Gradle Wrapper

`android/gradlew`、`android/gradlew.bat`、`android/gradle/wrapper/gradle-wrapper.jar` 来自 Gradle 8.9，遵循 Apache-2.0 许可，文本见 [Apache-2.0](licenses/Apache-2.0.txt) 与 [Gradle LICENSE](licenses/Gradle-LICENSE.txt)。

## 单独获取的依赖

- 小米 `xms-wearable-lib_1.4_release.aar`：从小米开放平台单独下载并校验哈希（详见 [`android/app/libs/README.md`](android/app/libs/README.md)）。本开源仓库不分发该闭源 AAR，其权利归小米所有。
- `aiot-toolkit` 2.0.5 及构建依赖：由 `wearable/package-lock.json` 锁定，仅构建时本地安装。
- Android Gradle Plugin 8.7.3、AndroidX Annotation 1.8.2、JUnit 4.13.2 及其传递依赖由 Gradle 获取，遵循各自开源许可。

## 图片与商标声明

- 旗舰图标、Liquid Glass OLED 卡片底图与 SF 风格交通矢量图标均由仓库内 `tools/gen-transit-icons.py` 与 `tools/gen-visual-assets.py` 程序化生成；`docs/images/` 展示图均由真实页面源码渲染与虚构导航数据合成。
- 高德地图（AutoNavi）、小米（Xiaomi）、Redmi Watch 6、HyperOS、AstroBox 等名称仅用于说明兼容对象与安装流程，不代表官方背书。
