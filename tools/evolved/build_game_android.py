"""Build OpenAoK Evolved for Android: upstream v0.7.1 plus patches/.

    python tools/evolved/build_game_android.py                build dist/OpenAoK-Evolved.apk
        --install       install it on the phone adb sees
        --push-data     put build/OpenAoK-data where the app installs it by itself
        --save-patch    write upstream/'s local changes to the patch, and stop

Needs the Android SDK (platform 36, NDK 28.2, CMake 3.31.6), JDK 21 and Git's bash.
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = ROOT / "upstream"
PATCH = ROOT / "patches" / "openaok-v0.7.1-android-evolved.patch"
REPOSITORY, TAG = "https://github.com/Zaydme/openaok.git", "v0.7.1"
COMMIT = "3dc1c63ed82e382354f951720b1e800c0f575f91"
DATA = ROOT / "build" / "OpenAoK-data"
PACKAGE = "org.openaok.evolved"
WINDOWS = os.name == "nt"


def run(*args, **options):
    return subprocess.run([str(arg) for arg in args], check=True, **options)


def git(*args, **options):
    return run("git", "-C", UPSTREAM, *args, **options)


def save_patch():
    git("add", "--intent-to-add", "android", "src")
    diff = git("diff", "--binary", COMMIT, "--", "android", "src", stdout=subprocess.PIPE).stdout
    PATCH.parent.mkdir(exist_ok=True)
    PATCH.write_bytes(diff)
    print(f"{PATCH}: {len(diff)} bytes")


def prepare_upstream():
    if not UPSTREAM.exists():
        run("git", "clone", "--depth", "1", "--branch", TAG, REPOSITORY, UPSTREAM)
    head = git("rev-parse", "HEAD", stdout=subprocess.PIPE, text=True).stdout.strip()
    if head != COMMIT:
        sys.exit(f"error: upstream/ is at {head}, not {TAG}")
    if not git("status", "--porcelain", stdout=subprocess.PIPE).stdout.strip():
        git("apply", "--whitespace=nowarn", PATCH)
    elif not (UPSTREAM / "android/app/src/main/java/org/openaok/game/TouchControls.java").exists():
        sys.exit("error: upstream/ has other changes; the patch was not applied")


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
    env, folder = environment(sdk), UPSTREAM / "android"
    run(bash(), "fetch_deps.sh", cwd=folder, env=env)
    run(bash(), "gradlew", "assembleRelease", "--console=plain", cwd=folder, env=env)
    target = ROOT / "dist" / "OpenAoK-Evolved.apk"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(folder / "app/build/outputs/apk/release/app-release.apk", target)
    print(target)
    return target


def push_data(adb):
    if not (DATA / "manifest.txt").is_file():
        sys.exit("error: no build/OpenAoK-data; run tools/evolved/migrate_game_data.py first")
    place = f"/sdcard/Android/data/{PACKAGE}/files"
    run(adb, "shell", f"mkdir -p {place}")
    # --sync takes up an interrupted copy where it stopped.
    run(adb, "push", "--sync", DATA, place + "/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    home = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    parser.add_argument("--sdk", type=Path, default=Path(home) if home else Path.home() / "AppData/Local/Android/Sdk")
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--push-data", action="store_true")
    parser.add_argument("--save-patch", action="store_true")
    options = parser.parse_args()
    if options.save_patch:
        save_patch()
        sys.exit()
    prepare_upstream()
    apk = build(options.sdk)
    adb = options.sdk / "platform-tools" / ("adb.exe" if WINDOWS else "adb")
    if options.install:
        run(adb, "install", "-r", apk)
    if options.push_data:
        push_data(adb)
