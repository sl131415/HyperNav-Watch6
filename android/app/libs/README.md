# Third-Party Proprietary SDK Notice

For licensing compliance, this public repository does **not** redistribute Xiaomi's proprietary Wear Interconnect SDK binary (`*.aar`).

To build the Android companion app from source:

1. Download the official Xiaomi Wear Interconnect SDK from the Xiaomi Developer Platform.
2. Place `xms-wearable-lib_1.4_release.aar` directly in this directory (`android/app/libs/`).
3. Run `./gradlew testDebugUnitTest` or `./gradlew assembleDebug` inside `android/`.

Verified reference SHA-256 (v1.4 release):
`9C40FD1C5409BB948523D503AF71E2978AE522C35636AFE7D64F474C0F6BC195`
