#!/usr/bin/env python3
"""Assemble the Switch 1 release zip.

Layout (same idea as the upstream release.sh zip):

  osrsnx-<APP_VERSION>-switch1/
    README.txt                                 end-user README (@...@ filled in)
    SHA256SUMS.txt
    pc/osrsnx-signin.exe                       Windows sign-in helper
    sd/switch/osrsnx/osrsnx.nro                the app (Mesa 26 build)
    sd/switch/osrsnx/PUT-YOUR-APKS-HERE.txt    where the user's two APKs go

No APK files are put in the zip: osrsnx contains nothing from Jagex.
"""
import argparse
import hashlib
import os
import re
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nro", required=True)
    ap.add_argument("--exe", required=True)
    ap.add_argument("--apk-version", required=True)
    ap.add_argument("--out", default="dist")
    a = ap.parse_args()

    makefile = open(os.path.join(ROOT, "Makefile"), encoding="utf-8").read()
    m = re.search(r"^APP_VERSION\s*:?=\s*(\S+)", makefile, re.M)
    app_version = m.group(1) if m else "0.0.0"

    name = f"osrsnx-{app_version}-switch1"
    stage = os.path.join(a.out, name)
    if os.path.isdir(stage):
        shutil.rmtree(stage)
    for d in ("pc", os.path.join("sd", "switch", "osrsnx")):
        os.makedirs(os.path.join(stage, d), exist_ok=True)

    shutil.copy2(a.nro, os.path.join(stage, "sd", "switch", "osrsnx", "osrsnx.nro"))
    shutil.copy2(os.path.join(ROOT, "release-files", "PUT-YOUR-APKS-HERE.txt"),
                 os.path.join(stage, "sd", "switch", "osrsnx", "PUT-YOUR-APKS-HERE.txt"))
    shutil.copy2(a.exe, os.path.join(stage, "pc", "osrsnx-signin.exe"))

    readme = open(os.path.join(ROOT, "switch1", "release-files", "README.txt"), encoding="utf-8").read()
    readme = readme.replace("@APP_VERSION@", app_version).replace("@APK_VERSION@", a.apk_version)
    with open(os.path.join(stage, "README.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)

    rel = ["sd/switch/osrsnx/osrsnx.nro", "pc/osrsnx-signin.exe"]
    with open(os.path.join(stage, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for r in rel:
            f.write(f"{sha256(os.path.join(stage, r.replace('/', os.sep)))}  {r}\n")

    zpath = os.path.join(a.out, name + ".zip")
    if os.path.exists(zpath):
        os.remove(zpath)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for d, _, files in os.walk(stage):
            for fn in sorted(files):
                p = os.path.join(d, fn)
                z.write(p, os.path.join(name, os.path.relpath(p, stage).replace(os.sep, "/")))
    print(f"release: {zpath}")
    print(f"  osrsnx.nro    sha256 {sha256(a.nro)}")
    print(f"  signin exe    sha256 {sha256(a.exe)}")
    print(f"  apk version   {a.apk_version}")
    print(f"  osrsnx        {app_version}")


if __name__ == "__main__":
    main()
