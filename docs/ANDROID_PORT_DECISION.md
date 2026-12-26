# Android Port Decision

## Current repository state

The `android/port` branch is still based on the desktop OBS source tree. Its initial Android work only validates the NDK toolchain by compiling a tiny ARM64 shared library. It does not yet build `libobs`, the OBS frontend, Android capture sources, or an installable APK.

The ARM64 toolchain smoke test passed on 2026-12-26 with NDK 27.2.12479018 and CMake 3.31.6. This is a toolchain check, not an OBS build.

## Port research

Two public Android ports were reviewed:

- `Keee7/OBS-for-Android`: active Android port based on OBS Studio 33, with an Android-aware OBS tree, dependency build scripts, Qt frontend integration, Android Java hosts, capture modules, and a GitHub Actions APK workflow. Its documented baseline is Android API 29+, arm64-v8a, Qt 6.12, NDK r30, JDK 21, and Gradle 9.5.1. License: GPL-2.0-or-later.
- `cunminF/OBS_for_Android`: earlier working port based on OBS 32.2.1. It provides the foundational Android platform layer, EGL/GLES backend, Qt frontend adaptation, screen/camera/audio capture, USB capture, and a Java host. The Keee7 project explicitly builds on this work.

The Keee7 tree is the stronger implementation reference for a current build because it includes later Android lifecycle, MediaProjection, MediaCodec, storage, plugin-loader, and mobile-layout work. Its claims still need to be validated on the target Galaxy A15; upstream feature claims are not device-specific guarantees.

## Integration decision

Do not try to make the current desktop-only CMake tree Android-ready by adding a manifest or packaging a placeholder library. The Android port spans `libobs`, the OpenGL/GLES backend, frontend Qt adaptation, Android Java/JNI hosts, native dependencies, plugin packaging, and Gradle/APK signing.

The next implementation stage should be a controlled source-port integration from the Keee7 Android tree, preserving this repository's separate `android/port` branch and leaving `master` untouched. Before importing code, pin and record the exact upstream commit, inspect its license and dependency notices, and compare its OBS base with this repository's upstream revision.

## Target profile

- Primary ABI: `arm64-v8a` (Galaxy A15)
- Minimum Android API: 29, subject to upstream compatibility
- Initial validation target: 720p30 recording and screen capture
- Prefer hardware MediaCodec encoding; do not assume software encoding or 1080p60 is practical on a 4 GB device
- MediaProjection must use Android's consent flow and foreground-service lifecycle
- Third-party desktop plugin binaries are not Android-compatible; plugins must be built for Android ARM64 and packaged through the Android plugin loader

## Implementation sequence

1. Pin the Android-port upstream commit and document source provenance and notices.
2. Integrate the Android platform layer and dependency build scripts.
3. Build `libobs` and the GLES/EGL backend for ARM64.
4. Build the Qt Android frontend and Java/JNI hosts.
5. Stage and verify Android ARM64 plugin modules and OBS data assets.
6. Package a separately named, separately identified debug APK.
7. Validate install, launch, permissions, preview, recording, screen capture, audio, and streaming on real hardware before enabling additional features.

## Current limitations

No installable OBS Mobile OPT APK has been produced yet. The current smoke-test `.so` is not an OBS library and must not be presented as an app. A first APK should only be published after the real OBS frontend and native modules are present and the APK passes package/signature checks.
