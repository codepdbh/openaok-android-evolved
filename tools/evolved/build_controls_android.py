"""Build the standalone Android editor using the local Android SDK and JDK."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "android" / "controls"
ASSETS = ROOT / "assets" / "evolved" / "controls"


def run(*args):
    subprocess.run([str(arg) for arg in args], check=True)


def stage_assets(destination):
    destination.mkdir()
    shutil.copyfile(ASSETS / "controls_manifest.json", destination / "controls_manifest.json")
    for name in ("layouts", "png/128", "png/variants/high_contrast/normal"):
        shutil.copytree(ASSETS / name, destination / name)


def build(sdk, keystore):
    build_tools = sdk / "build-tools" / "36.0.0"
    platform = sdk / "platforms" / "android-35" / "android.jar"
    executable = ".exe" if os.name == "nt" else ""
    batch = ".bat" if os.name == "nt" else ""
    aapt2 = build_tools / f"aapt2{executable}"
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    unsigned = dist / "Evolved-Controls-release-unsigned.apk"
    debug = dist / "Evolved-Controls-debug.apk"
    with tempfile.TemporaryDirectory(prefix="evolved-controls-") as directory:
        work = Path(directory)
        assets = work / "assets"
        stage_assets(assets)
        run(aapt2, "compile", "--dir", APP / "res", "-o", work / "res.zip")
        classes = work / "classes"
        classes.mkdir()
        run("javac", "--release", "11", "-encoding", "UTF-8", "-classpath", platform,
            "-d", classes, APP / "src" / "ControlsActivity.java")
        with zipfile.ZipFile(work / "classes.jar", "w") as archive:
            for cls in sorted(classes.rglob("*.class")):
                archive.write(cls, cls.relative_to(classes).as_posix())
        run(build_tools / f"d8{batch}", "--min-api", "30", "--lib", platform, "--output", work,
            work / "classes.jar")
        for output, debug_flag in ((unsigned, ()), (work / "debug-aligned.apk", ("--debug-mode",))):
            run(aapt2, "link", *debug_flag, "-I", platform, "--manifest", APP / "AndroidManifest.xml",
                "-A", assets, "-o", work / "base.apk", work / "res.zip")
            with zipfile.ZipFile(work / "base.apk") as resources:
                with zipfile.ZipFile(work / "with-dex.apk", "w") as archive:
                    for item in resources.infolist():
                        archive.writestr(item.filename, resources.read(item), compress_type=item.compress_type)
                    archive.write(work / "classes.dex", "classes.dex", compress_type=zipfile.ZIP_DEFLATED)
            run(build_tools / f"zipalign{executable}", "-f", "4", work / "with-dex.apk", output)
        if not keystore.exists():
            keystore.parent.mkdir(parents=True, exist_ok=True)
            run("keytool", "-genkeypair", "-keystore", keystore, "-storepass", "android",
                "-alias", "androiddebugkey", "-keypass", "android", "-dname", "CN=Android Debug",
                "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000")
        signer = build_tools / f"apksigner{batch}"
        run(signer, "sign", "--ks", keystore, "--ks-key-alias", "androiddebugkey",
            "--ks-pass", "pass:android", "--v4-signing-enabled", "false", "--out", debug,
            work / "debug-aligned.apk")
        run(signer, "verify", debug)
        with zipfile.ZipFile(unsigned) as archive:
            assert "classes.dex" in archive.namelist()
            assert not any(name.startswith("lib/") for name in archive.namelist())
            assert all(name.startswith(("assets/layouts/", "assets/png/128/",
                                        "assets/png/variants/high_contrast/normal/"))
                       or name == "assets/controls_manifest.json"
                       for name in archive.namelist() if name.startswith("assets/"))
    digest_lines = []
    for path in (debug, unsigned):
        with path.open("rb") as stream:
            digest_lines.append(f"{hashlib.file_digest(stream, 'sha256').hexdigest()}  {path.name}")
    (dist / "SHA256SUMS.txt").write_text("\n".join(digest_lines) + "\n", encoding="ascii")
    (dist / "build-report.json").write_text(json.dumps({
        "package": "org.openaok.evolved.controls", "component": "standalone_controls_editor",
        "android_min_api": 30, "android_target_api": 35, "native_libraries": [],
        "artifacts": [debug.name, unsigned.name],
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sdk_home = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    default_sdk = Path(sdk_home) if sdk_home else Path.home() / "AppData/Local/Android/Sdk"
    parser.add_argument("--sdk", type=Path, default=default_sdk)
    parser.add_argument("--debug-keystore", type=Path, default=Path.home() / ".android/debug.keystore")
    options = parser.parse_args()
    build(options.sdk.resolve(), options.debug_keystore.resolve())
