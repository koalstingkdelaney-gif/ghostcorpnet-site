# GhostCorp Android client

This is the native Android shell for the existing GhostCorp VR/PWA experience in `../vr`.
It is intentionally added to the existing `ghostcorpnet-site` repository rather than
creating a replacement application.

## Build

Requires Node.js 20, JDK 17, Android SDK platform 34 and build-tools 34.0.0.

```bash
cd android-app
npm install
npx cap sync android
cd android
gradle assembleDebug
```

The debug APK is written to:
`android/app/build/outputs/apk/debug/app-debug.apk`.

GitHub Actions performs this build on pushes and pull requests that change
`android-app/**` or `vr/**`, then uploads the APK as a workflow artifact.
The artifact is a debug build for installation/testing, not a signed production
release. A production release needs an owner-controlled signing key stored as
GitHub Actions secrets and a tested release build.

## Scope and honest limits

- The app bundles the existing `vr/` web experience into a Capacitor Android WebView.
- Existing PWA pages and same-origin assets are included in the APK at build time.
- The existing VR browser experience remains available at `https://ghostcorpnet.com/vr/`.
- The backend API requires an owner-authenticated server-side session. The Android
  app does not embed `GHOSTCORP_API_TOKEN`, OAuth client secrets, or any private key.
- This first shell does not claim background execution, always-on AI agents, native
  camera surveillance, device tracking, or a production-ready Quest APK.
- The shared backend's OAuth gateway and same-origin routing must be deployed and
  configured before private account features can work inside the app.

## Versioning

Increment `versionCode` and `versionName` in `android/app/build.gradle` for each
installable update. Never commit signing keys or credentials.
