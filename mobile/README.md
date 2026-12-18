# KrishiMitra for Android

The Capacitor project uses package `app.krishimitra.mobile` and Android 8.0 or later. It bundles the React build and opens it inside the app. The older top-level `android/` folder contains the earlier browser launcher and is excluded from this build.

## Build a test APK

From the repository root, use Node 24, JDK 21 and an Android SDK with platform 36 and build tools 36.0.0.

```sh
npm --prefix frontend ci
npm --prefix mobile ci
npm --prefix mobile run sync
cd mobile/android
bash gradlew assembleDebug
```

The file is `app/build/outputs/apk/debug/app-debug.apk` relative to the Android project. Alternatively run **Actions → Android test APK → Run workflow** on main, download **KrishiMitra-test** and extract the APK. The workflow checks signing, package identity and the bundled entry point. The workflow builds a non-debuggable test release targeting Android 16 (API 36) and signs it on main with the dedicated test certificate stored in the KRISHIMITRA_TEST_P12 and KRISHIMITRA_TEST_PASSWORD Actions secrets. The workflow verifies its fingerprint. Builds from version 1.0.2 onward share that certificate. Earlier installations need a one-time reinstall. Preserve any local records before uninstalling.

## Before a device demo

1. Verify the [service health endpoint](https://krishimitra-india.onrender.com/api/health). The API host is set in [transport.ts](../frontend/src/api/transport.ts). Updating the Android bundle does not update the server.
2. For Google login, register this Android package and the signing certificate SHA-1 from the build log in the same Google project as the server web client. Set the web client ID on the backend. Android Credential Manager returns an ID token for server verification. No provider secret belongs in the APK.
3. Start with guest access. Verify Home opens in the app, switch languages, try a crop example and check that the bottom bar clears system navigation.
4. Test location, microphone, camera and gallery on a physical device. Deny each permission once and check that manual location, typing and photo selection remain usable.
5. Verify returning Google login, email login, logout and farm separation with two dedicated test accounts. Test a failed network request before presenting.

Use a stable, private signing key and complete device testing before distributing a production build.
