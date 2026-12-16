"""Build OpenAoK Evolved for Android.

    python tools/evolved/build_game_android.py                build dist/OpenAoK-Evolved.apk
        --install       install it on the phone adb sees
        --push-data     put build/OpenAoK-data in the phone's aokandroidevolved folder and
                        build/OpenAoC-data in its aoc folder, whichever are there, and let
                        the app read them
        --jobs N        compile at most N files at once

Needs the Android SDK (platform 36, NDK 28.2, CMake 3.31.6), JDK 21 and Git's bash.
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = "org.openaok.evolved"
PHONE_FOLDER = "/sdcard/aokandroidevolved"
# Each game's prepared data, and its place on the phone.
DATA = {
    ROOT / "build" / "OpenAoK-data": PHONE_FOLDER,
    ROOT / "build" / "OpenAoC-data": PHONE_FOLDER + "/aoc",
}
WINDOWS = os.name == "nt"


def run(*args, **options):
    return subprocess.run([str(arg) for arg in args], check=True, **options)


def environment(sdk):
    env = dict(os.environ, ANDROID_HOME=str(sdk))
    studio = Path("C:/Program Files/Android/Android Studio/jbr")
    if "JAVA_HOME" not in env and studio.exists():
        env["JAVA_HOME"] = str(studio)
    return env


def bash():
    # Windows' own bash.exe is WSL's, which has no Windows SDK to build with.
    if not WINDOWS:
        return "bash"
    for folder in Path(shutil.which("git") or "").resolve().parents:
        if (folder / "bin" / "bash.exe").exists() and (folder / "usr").is_dir():
            return folder / "bin" / "bash.exe"
    sys.exit("error: Git for Windows' bash was not found")


def build(sdk):
    env, folder = environment(sdk), ROOT / "android"
    run(bash(), "fetch_deps.sh", cwd=folder, env=env)
    run(bash(), "gradlew", "assembleRelease", "--console=plain", cwd=folder, env=env)
    target = ROOT / "dist" / "OpenAoK-Evolved.apk"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(folder / "app/build/outputs/apk/release/app-release.apk", target)
    print(target)
    return target


def push_data(adb):
    ready = {folder: target for folder, target in DATA.items() if (folder / "manifest.txt").is_file()}
    if not ready:
        sys.exit("error: no build/OpenAoK-data or build/OpenAoC-data; see the README on preparing them")
    for folder, target in ready.items():
        print(f"{folder.name} -> {target}")
        run(adb, "shell", f"mkdir -p {target}")
        # --sync takes up an interrupted copy where it stopped.
        run(adb, "push", "--sync", f"{folder}/.", target + "/")
    # What "Allow access" in the app asks for (Android 11 and later).
    run(adb, "shell", f"appops set --uid {PACKAGE} MANAGE_EXTERNAL_STORAGE allow")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    home = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    parser.add_argument("--sdk", type=Path, default=Path(home) if home else Path.home() / "AppData/Local/Android/Sdk")
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--push-data", action="store_true")
    parser.add_argument("--jobs", type=int)
    options = parser.parse_args()
    if options.jobs:
        os.environ["OPENAOK_JOBS"] = str(options.jobs)
    apk = build(options.sdk)
    adb = options.sdk / "platform-tools" / ("adb.exe" if WINDOWS else "adb")
    if options.install:
        run(adb, "install", "-r", apk)
    if options.push_data:
        push_data(adb)
