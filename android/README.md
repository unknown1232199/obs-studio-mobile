# OBS Mobile OPT — Android port

This directory contains the Android port scaffolding. It does **not** yet contain a working OBS application or an Android build of `libobs`.

## Current milestone: Android NDK toolchain validation

The `android-toolchain.yml` workflow configures and builds a tiny ARM64 shared library with the Android NDK. This verifies the cloud build environment and produces a downloadable `.so` artifact. It is deliberately separate from the upstream desktop build so that we do not claim OBS itself is Android-compatible before its platform layer and dependencies have been ported.

### Target baseline

- ABI: `arm64-v8a` (first bring-up target)
- Minimum platform: Android API 29 (provisional; to be validated against dependencies)
- NDK: 27.2.12479018
- CMake: 3.31.6
- Build type: Release

## Porting principles

1. Keep upstream desktop behavior and build paths unchanged.
2. Develop only on `android/port`; do not commit port work directly to `master`.
3. Bring up `libobs` before the desktop Qt frontend.
4. Add Android-specific platform code rather than pretending Android is Linux.
5. Port dependencies for Android explicitly and pin their versions.
6. Add capture, media codecs, UI and plugin loading only after the core can build and run.
7. Treat third-party native plugins as executable code: validate ABI/API compatibility and make installation opt-in.

## Planned milestones

| Milestone | Deliverable |
| --- | --- |
| 0. Toolchain | NDK/CMake CI smoke test and ARM64 shared-library artifact |
| 1. Core platform | Android OS detection, threading, paths, dynamic loading and logging |
| 2. Dependencies | Reproducible Android builds of libobs dependencies |
| 3. Graphics | EGL/OpenGL ES renderer and Android surface lifecycle |
| 4. Core runtime | ARM64 `libobs.so` and core modules |
| 5. Android app | Qt Android shell and lifecycle integration |
| 6. Capture/media | MediaProjection, Camera2, AudioRecord/AAudio and MediaCodec |
| 7. Plugins | Android plugin ABI, manager, install/enable/disable and compatibility checks |
| 8. Feature parity | Scenes, sources, filters, transitions, recording and streaming |
| 9. Optimization | Thermal, memory, battery and sustained-load testing |

## Important platform constraints

- Android screen capture requires the user-approved MediaProjection flow and a correctly managed foreground service on supported Android versions.
- Internal playback capture is restricted by Android policy, target SDK, app capture policy and device behavior; it cannot be promised for every app.
- Desktop OBS plugins are not binary-compatible with Android. They must be ported/rebuilt for Android and the target ABI.
- Qt Widgets desktop UI and desktop-only capture backends are not assumed to work on Android.
- The first CI artifact is a toolchain smoke-test library, not an installable APK.

## Run the toolchain smoke test locally

With Android SDK/NDK installed:

```sh
cmake -S android/toolchain-smoke -B build/android-arm64 \
  -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=arm64-v8a \
  -DANDROID_PLATFORM=android-29 \
  -DANDROID_STL=c++_shared \
  -DCMAKE_BUILD_TYPE=Release

cmake --build build/android-arm64 --parallel
```
