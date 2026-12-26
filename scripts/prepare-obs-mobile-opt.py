#!/usr/bin/env python3
"""Stage an isolated OBS Android package identity without changing JNI class names."""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

PACKAGE_ID = "com.unknown1232199.obsmobileopt"
APP_NAME = "OBS Mobile OPT"


def replace_once(path: Path, pattern: str, replacement: str, description: str) -> None:
    source = path.read_text(encoding="utf-8")
    updated, count = re.subn(pattern, replacement, source, count=1, flags=re.MULTILINE)
    if count != 1:
        raise SystemExit(f"Could not safely update {description} in {path}")
    path.write_text(updated, encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()

    root = args.source.resolve()
    source_package = root / "obs-studio/frontend/cmake/android"
    package_dir = root / "build-obs-mobile-opt/android-package-source"
    build_script = root / "scripts/ci-build-android.sh"

    manifest = source_package / "AndroidManifest.xml"
    java_dir = source_package / "java/com/obsproject/studio"
    resources = sorted(source_package.glob("res/values*/strings.xml"))
    if not manifest.is_file() or not build_script.is_file() or not java_dir.is_dir() or not resources:
        raise SystemExit("Pinned OBS Android source tree is incomplete")

    if package_dir.exists():
        shutil.rmtree(package_dir)
    package_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_package, package_dir, ignore=shutil.ignore_patterns("libs"))

    staged_manifest = package_dir / "AndroidManifest.xml"
    replace_once(
        staged_manifest,
        r'(?<=\bpackage=")[^"]+(?=")',
        PACKAGE_ID,
        "Android manifest package ID",
    )

    staged_java = package_dir / "java/com/obsproject/studio"
    patched_imports = 0
    for path in sorted(staged_java.glob("*.java")):
        source = path.read_text(encoding="utf-8")
        updated, count = re.subn(
            r"import\s+com\.obsproject\.studio\.R\s*;",
            f"import {PACKAGE_ID}.R;",
            source,
        )
        if count:
            path.write_text(updated, encoding="utf-8", newline="\n")
            patched_imports += count
    if patched_imports < 2:
        raise SystemExit(f"Expected at least two generated-R imports, found {patched_imports}")

    updated_resources = 0
    for path in sorted(package_dir.glob("res/values*/strings.xml")):
        source = path.read_text(encoding="utf-8")
        updated, count = re.subn(
            r'(<string\s+name="app_name"\s*>).*?(</string>)',
            rf"\g<1>{APP_NAME}\g<2>",
            source,
            count=1,
            flags=re.DOTALL,
        )
        if count:
            path.write_text(updated, encoding="utf-8", newline="\n")
            updated_resources += 1
    if updated_resources == 0:
        raise SystemExit("Could not find app_name in staged Android string resources")

    original = build_script.read_text(encoding="utf-8")
    cmake_anchor = '        -DOBS_ANDROID_COMPILE_SDK_VERSION="${PLATFORM#android-}" \\\n'
    cmake_add = (
        cmake_anchor
        + '        -DOBS_ANDROID_PACKAGE_NAME="${OBS_ANDROID_PACKAGE_NAME}" \\\n'
        + '        -DOBS_ANDROID_PACKAGE_SOURCE_DIR="${OBS_ANDROID_PACKAGE_SOURCE_DIR}" \\\n'
    )
    if original.count(cmake_anchor) != 1:
        raise SystemExit("Could not safely locate Android CMake package arguments")
    original = original.replace(cmake_anchor, cmake_add, 1)

    package_anchor = '    local pkg_source="$ROOT/obs-studio/frontend/cmake/android"\n'
    package_replacement = '    local pkg_source="$OBS_ANDROID_PACKAGE_SOURCE_DIR"\n'
    if original.count(package_anchor) != 1:
        raise SystemExit("Could not safely locate APK package source directory")
    original = original.replace(package_anchor, package_replacement, 1)

    build_dir_anchor = 'BUILD_DIR="$ROOT/build-fe-$ABI-ci"\n'
    build_dir_replacement = (
        build_dir_anchor
        + f'OBS_ANDROID_PACKAGE_NAME="${{OBS_ANDROID_PACKAGE_NAME:-{PACKAGE_ID}}}"\n'
        + 'OBS_ANDROID_PACKAGE_SOURCE_DIR="${OBS_ANDROID_PACKAGE_SOURCE_DIR:-$ROOT/build-obs-mobile-opt/android-package-source}"\n'
    )
    if original.count(build_dir_anchor) != 1:
        raise SystemExit("Could not safely locate Android build directory configuration")
    original = original.replace(build_dir_anchor, build_dir_replacement, 1)
    build_script.write_text(original, encoding="utf-8", newline="\n")

    print(f"Branding applied: {APP_NAME}")
    print(f"Application ID: {PACKAGE_ID}")
    print(f"Java R imports patched: {patched_imports}")
    print(f"Localized resources updated: {updated_resources}")
    print(f"Staged package source: {package_dir}")


if __name__ == "__main__":
    main()
