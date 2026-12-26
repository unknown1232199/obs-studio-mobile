#!/usr/bin/env python3
"""Apply the small, reproducible OBS Mobile OPT branding overlay to a pinned upstream tree."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

PACKAGE_ID = "com.unknown1232199.obsmobileopt"
APP_NAME = "OBS Mobile OPT"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()

    root = args.source.resolve()
    manifest = root / "obs-studio/frontend/cmake/android/AndroidManifest.xml"
    build_script = root / "scripts/ci-build-android.sh"
    resources = sorted((root / "obs-studio/frontend/cmake/android/res").glob("values*/strings.xml"))

    if not manifest.is_file() or not build_script.is_file() or not resources:
        raise SystemExit("Pinned OBS Android source tree is incomplete")

    updated = 0
    for path in resources:
        original = path.read_text(encoding="utf-8")
        pattern = r'(<string\s+name="app_name"\s*>).*?(</string>)'
        changed, count = re.subn(pattern, rf"\g<1>{APP_NAME}\g<2>", original, count=1, flags=re.DOTALL)
        if count:
            path.write_text(changed, encoding="utf-8")
            updated += 1

    if updated == 0:
        raise SystemExit("Could not find app_name in Android string resources")

    original = build_script.read_text(encoding="utf-8")
    cmake_arg = f'-DOBS_ANDROID_PACKAGE_NAME="{PACKAGE_ID}"'
    if cmake_arg not in original:
        needle = '-DANDROID_ABI="$ABI" \\\n'
        if original.count(needle) != 1:
            raise SystemExit("Could not safely locate the Android CMake ABI argument")
        original = original.replace(needle, needle + f"        {cmake_arg} \\\n", 1)
        build_script.write_text(original, encoding="utf-8")

    print(f"Branding applied: {APP_NAME}")
    print(f"Application ID: {PACKAGE_ID}")
    print(f"Localized resources updated: {updated}")


if __name__ == "__main__":
    main()
