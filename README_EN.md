<div align="center">

<img src="docs/images/app-icon.png" width="112" height="112" alt="HyperNav-Watch6 Icon" />

# HyperNav-Watch6

**Apple Watch–grade, full-mode Amap (AutoNavi) navigation for Redmi Watch 6**

*Liquid Glass OLED · Full-mode Auto-launch · HyperOS Focus Notification Parser · Taptic Haptics · 100% Open Source & Ad-Free*

[![Release](https://img.shields.io/badge/Release-v0.4.1--rw6-0A84FF?style=flat-square&logo=github)](https://github.com/sl131415/HyperNav-Watch6/releases/tag/v0.4.1-rw6)
[![Author](https://img.shields.io/badge/Author-SLZ-1C1C1E?style=flat-square&logo=github&logoColor=white)](#author--contact)
[![Contact](https://img.shields.io/badge/Contact-3179382863%40qq.com-0A84FF?style=flat-square&logo=maildotru&logoColor=white)](mailto:3179382863@qq.com)
[![Watch](https://img.shields.io/badge/Redmi%20Watch%206-432%C3%97514%20%C2%B7%20Vela%204.0-30D158?style=flat-square)](#key-features)
[![Android](https://img.shields.io/badge/Android-8.0%E2%80%9316-3DDC84?style=flat-square&logo=android&logoColor=white)](#quick-install)
[![Tests](https://img.shields.io/badge/Tests-48%20JS%20%2B%2035%20JUnit%20Pass-30D158?style=flat-square)](#build-from-source)
[![License](https://img.shields.io/badge/License-MIT-white?style=flat-square)](LICENSE)

[**简体中文**](README.md) · [**English**](README_EN.md) · [**Changelog**](docs/CHANGELOG_RW6.md) · [**Download**](https://github.com/sl131415/HyperNav-Watch6/releases/latest)

<br />

<img src="docs/images/hero-banner.png" width="100%" alt="HyperNav-Watch6 Hero Banner" />

</div>

---

## Why HyperNav-Watch6?

The **Redmi Watch 6** features a crisp `432 × 514` OLED display, yet the official app store still lacks Amap (AutoNavi) turn-by-turn navigation. Third-party workarounds are often closed-source, paid, limited to walking/cycling, or silently break on Xiaomi HyperOS due to Focus Notifications and Vela 4.0 `interconnect` errors (`code 202`).

| Feature | Official App Store | Closed-Source Alternatives | **HyperNav-Watch6 (SLZ)** |
| :--- | :---: | :---: | :---: |
| Open Source / Free / Ad-Free | — | ❌ Closed / Paid tiers | ✅ **MIT · Zero Ads** |
| Native `432×514` Redmi Watch 6 Layout | ❌ No Amap | ⚠️ Scaled / Cropped | ✅ **Pixel-perfect 1:1** |
| Walk / Bike / Drive / Ride-hailing | — | ⚠️ Walk/Bike only | ✅ **All modes auto-launch** |
| **Metro / Bus / Transfer / Exit Alerts** | — | ❌ Unsupported | ✅ **First-class support** |
| **HyperOS Focus Notification (`miui.focus.param`)** | — | ❌ Easily missed | ✅ **Safe recursive JSON parser** |
| **Liquid Glass OLED UI & Flagship Icon** | — | ⚠️ Basic templates | ✅ **Pre-rendered glass layers & sapphire icon** |
| **Vela 4.0 `Send failed (202)` Fix** | — | Unknown | ✅ **Fixed + Built-in diagnostics** |
| Privacy | — | Unknown | ✅ **Local Bluetooth only · Zero internet** |

---

## Screens · Native 432×514 Renders

> Rendered directly from the live `wearable/src/pages/index/index.ux` source code — no mockups or retouching.

<div align="center">
<img src="docs/images/screens-showcase.png" width="100%" alt="HyperNav-Watch6 Screens Showcase" />
</div>

- **Walk / Bike (Emerald `#30D158`)**: Bold directional glyphs, distance readout, road name, ETA pill, and raw cue view
- **Metro / Bus (Nav Blue `#0A84FF`)**: Line & direction adaptive font scaling (prevents orphan wrapping) with remaining stops
- **Transfer / Alight / Exit (Amber `#FF9F0A`)**: High-contrast alert card paired with distinct haptic buzz pattern
- **Idle Home (Titanium Slate)**: Flagship sapphire compass emblem, signature **`SLZ`** badge, mode chips, and one-tap Demo mode

---

## Key Features

1. **Full-Mode Auto-Launch**: Works without requiring an `ongoing` notification flag. Detects walking, cycling, driving, ride-hailing, metro, bus, light rail, transfers, approaching stops, and station exits while filtering out Amap ads and coupons.
2. **HyperOS Focus Notification Parsing**: Extracts `EXTRA_TITLE_BIG`, `EXTRA_INFO_TEXT`, and Xiaomi HyperOS `miui.focus.param` JSON payloads safely so transit updates are never dropped.
3. **Liquid Glass OLED Aesthetic**: Engineered within Xiaomi Vela 4.0's strict CSS subset using 4×/8× supersampled pre-rendered glass cards, inner-glow icon badges, SF-style transit glyphs (`metro` / `bus` / `transfer` / `exit`), and a faceted sapphire-titanium app icon.
4. **Differentiated Taptic Haptics**: Distinct vibration patterns for normal turns, transfers/approaching stops, and exits—glance less, navigate safer.
5. **Root Fix for Vela 4.0 `Send failed (202)`**: Strictly sends plain JS `Object` payloads (never stringified JSON) to `@system.interconnect`, stops `fail` callbacks from overwriting the live view with "disconnected", and exposes a live `connection.diagnosis` code inside Settings.
6. **Built-in Demo & Live Debugger**: Trigger 5 realistic navigation scenes (`Walk Left`, `Metro 3 Stops`, `Transfer Alert`, `Approaching Stop`, `Roundabout Drive`) from either the phone or the watch.

---

## Architecture

> **Why is a companion Android app needed?** Redmi Watch 6 is a Bluetooth 5.4 wearable without Wi-Fi, eSIM, or a native Amap app. The Android companion reads local Amap & HyperOS Focus notifications, parses them into lightweight structured JSON, and pushes them directly over **Xiaomi's Wear Interconnect SDK** via Bluetooth.

```mermaid
flowchart LR
    A["Amap (AutoNavi)<br/>(Walk/Bike/Drive/Metro/Bus)"] -->|Notifications / miui.focus.param| B["Android Companion<br/>NavigationNotificationListener"]
    B --> C["NavigationParser<br/>Full-mode & Ad Filter"]
    C --> D["WearBridge<br/>Xiaomi Interconnect SDK (BT)"]
    D -->|"Plain JS Object (202-safe)"| E["Redmi Watch 6 App<br/>Xiaomi Vela 4.0 (.rpk)"]
    E --> F["Liquid Glass OLED UI<br/>Emerald / Nav Blue / Amber"]
    E --> G["Differentiated Haptics<br/>& Keep-Screen-On"]
```

---

## Quick Install

### 1. Download Release Assets

Grab the pre-built, same-key-signed packages from [**Releases · v0.4.1-rw6 (SLZ Edition)**](https://github.com/sl131415/HyperNav-Watch6/releases/tag/v0.4.1-rw6):

- Watch app: `Watch6-HyperNav-0.4.1-rw6.rpk` (`~8.41 MB`)
- Phone app: `Phone-HyperNav-0.4.1.apk` (`~0.91 MB`)
- Checksums: `SHA256SUMS.txt`

> **Seamless Upgrade**: Builds `0.2.4-rw6` → `0.4.1-rw6` share the exact same signing certificate. Install directly over your previous version without uninstalling.

### 2. Sideload the Watch `.rpk`

1. Install and launch [**AstroBox-NG**](https://github.com/AstralSightStudios/AstroBox-ng) (v2.2.x) on your PC.
2. Pair your Redmi Watch 6 (*note: the phone Bluetooth link pauses while connected to AstroBox*).
3. Drag and install `Watch6-HyperNav-0.4.1-rw6.rpk`.
4. **Disconnect AstroBox and reconnect your watch to the Mi Fitness app on your phone.**

### 3. Install & Configure the Android Companion `.apk`

1. Install `Phone-HyperNav-0.4.1.apk` on Android 8.0–16.
2. Grant the following permissions in app onboarding:
   - **Notification Access** (to read Amap cues)
   - **Battery Optimization → Unrestricted** (prevents HyperOS/MIUI from killing the listener)
   - **Autostart** (recommended for reliable background sync)
3. Keep Mi Fitness connected to your watch and verify Amap notifications / Focus Notifications are enabled.

### 4. Verify in 5 Seconds

- Tap **Live Debug Test** in the phone app to push `Metro 3 Stops` or `Transfer Alert` to your wrist.
- Or tap **Demo** on the watch idle screen to preview every mode standalone.

---

## FAQ

<details>
<summary><b>Q1: Watch shows "Send failed (202)" or "Connection unavailable"?</b></summary>

Fixed in `0.3.1-rw6` and **`0.4.1-rw6`**. On Xiaomi Vela 4.0, `@system.interconnect`'s `send({ data })` requires a plain JS `Object`; passing a `JSON.stringify(...)` string fails immediately with `202 Parameter error`.

If updates still do not arrive after upgrading, open **Settings** on the watch and scroll to the bottom to read the **Diagnosis** code (`0` = healthy, `204`/`1001` = Mi Fitness link/authorization not active—open the phone companion once and ensure Mi Fitness shows the watch online).
</details>

<details>
<summary><b>Q2: Why is the `.rpk` package 8.41 MB?</b></summary>

It bundles three optional custom font files (`BandKai.ttf`, `BandRound.ttf`, `BandSong.ttf`, ~7 MB total). Keeping the default system font gives the fastest cold launch.
</details>

<details>
<summary><b>Q3: iPhone compatibility?</b></summary>

Not supported at this time. The companion depends on Android's `NotificationListenerService` and Xiaomi's Android Wear Interconnect SDK.
</details>

---

## Build from Source

> For licensing and security compliance, this public repository **does not include** signing keys (`signing/`, `wearable/sign/`) or proprietary SDK binaries (`android/app/libs/*.aar`). See [`PRIVACY.md`](PRIVACY.md) and [`SECURITY.md`](SECURITY.md).

### Prerequisites

- **Node.js** `>= 22`
- **JDK 21** + **Android SDK 35**
- **Python 3.10+** with `pillow` and `numpy` (optional, only to regenerate visual assets)
- Xiaomi Wear Interconnect SDK AAR placed at `android/app/libs/xms-wearable-lib_1.4_release.aar` (see [`android/app/libs/README.md`](android/app/libs/README.md))

### Commands

```bash
# 1. Watch & tooling unit tests (48/48 passing)
npm test

# 2. Public repository safety check
npm run check:public

# 3. Build watch .rpk (requires your own debug cert in wearable/sign/debug/)
npm run deps:wearable
npm run build:wearable

# 4. Validate packaged assets & Vela CSS safety
node tools/check-wearable-package.cjs

# 5. Android unit tests (35/35 JUnit passing)
cd android && ./gradlew testDebugUnitTest

# 6. Optional: Regenerate flagship icon, Liquid Glass cards, & transit glyphs
python tools/gen-transit-icons.py
python tools/gen-visual-assets.py
```

---

## Author & Contact

- **Author / Maintainer**: **SLZ**
- **Email**: [**`3179382863@qq.com`**](mailto:3179382863@qq.com)
- **Repository**: [https://github.com/sl131415/HyperNav-Watch6](https://github.com/sl131415/HyperNav-Watch6)
- **Feedback**: Feel free to open a [GitHub Issue](https://github.com/sl131415/HyperNav-Watch6/issues) or reach out via email!

---

## Acknowledgements & License

- Built on top of the MIT-licensed [**`Gu-Mie/wrist-navigation`**](https://github.com/Gu-Mie/wrist-navigation), deeply re-engineered for **Redmi Watch 6 (`432×514` · Xiaomi Vela 4.0)** with full-mode transit support, HyperOS Focus Notification parsing, and Liquid Glass OLED visuals. Sincere thanks to the upstream author and all contributors!
- Thanks to [**`AstroBox-NG`**](https://github.com/AstralSightStudios/AstroBox-ng) for making local RPK sideloading effortless.
- Not affiliated with or endorsed by AutoNavi (Amap) or Xiaomi. Trademarks belong to their respective owners.
- Licensed under the [**MIT License**](LICENSE). If this project helped your commute, consider dropping a **Star ⭐**!

<div align="center">
<sub>Designed &amp; Crafted by <b>SLZ</b> · Contact: <a href="mailto:3179382863@qq.com">3179382863@qq.com</a></sub>
</div>
