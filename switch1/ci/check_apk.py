#!/usr/bin/env python3
"""Work out what the Switch 1 workflow should do for the event that started it.

Looks up the newest Old School RuneScape APK version (Google Play, or an
explicit override) and compares it with the version the port was last built
and released against (switch1/apk-version.txt, or --file).

Writes GitHub Actions outputs:
  version      the APK version to build/release for
  recorded     the version in the file
  changed      "true" when version != recorded
  app_version  osrsnx's own version from the Makefile (APP_VERSION)
  tag          the release tag (switch1-v<app_version>-apk<version>)
  build        "true" when the workflow should build
  release      "true" when the workflow should publish a GitHub release

Rules:
  push (branch switch1)   build, no release
  push (tag switch1-v*)   build + release under that tag
  workflow_dispatch       build; release when the make_release input is true
  schedule                build + release only when the APK version changed
"""
import argparse
import os
import re
import sys


def play_version(app_id):
    """Newest version on Google Play, or None."""
    try:
        from google_play_scraper import app
        info = app(app_id, lang="en", country="us")
        v = (info or {}).get("version")
        return v.strip() if isinstance(v, str) and v.strip() else None
    except Exception as e:  # network problems / page layout changes
        print(f"warning: Google Play lookup failed: {type(e).__name__}: {e}", file=sys.stderr)
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="switch1/apk-version.txt")
    ap.add_argument("--makefile", default="Makefile")
    ap.add_argument("--override", default="", help="APK version given by workflow_dispatch")
    ap.add_argument("--app-id", default="com.jagex.oldscape.android")
    ap.add_argument("--github-output", default="", help="file to append outputs to ($GITHUB_OUTPUT)")
    a = ap.parse_args()

    recorded = ""
    if os.path.exists(a.file):
        recorded = open(a.file, encoding="utf-8").read().strip()

    override = (a.override or "").strip()
    if override:
        version = override
        source = "workflow_dispatch input"
    else:
        version = play_version(a.app_id)
        source = "Google Play"
        if version is None:
            version = recorded
            source = "fallback: switch1/apk-version.txt"
    changed = bool(version) and version != recorded

    app_version = "0.0.0"
    try:
        m = re.search(r"^APP_VERSION\s*:?=\s*(\S+)", open(a.makefile, encoding="utf-8").read(), re.M)
        if m:
            app_version = m.group(1)
    except OSError:
        pass

    event = os.environ.get("EVENT_NAME", "")
    ref_type = os.environ.get("REF_TYPE", "")
    ref_name = os.environ.get("REF_NAME", "")
    make_release = os.environ.get("MAKE_RELEASE", "").strip().lower() == "true"

    build = False
    release = False
    if event == "push":
        build = True
        release = ref_type == "tag"
    elif event == "workflow_dispatch":
        build = True
        release = make_release
    elif event == "schedule":
        build = changed
        release = changed

    if event == "push" and ref_type == "tag" and ref_name:
        tag = ref_name
    else:
        tag = f"switch1-v{app_version}-apk{version}"

    out = {
        "version": version,
        "recorded": recorded,
        "changed": "true" if changed else "false",
        "app_version": app_version,
        "tag": tag,
        "build": "true" if build else "false",
        "release": "true" if release else "false",
    }
    print(f"event={event} ref_type={ref_type} recorded={recorded!r} version={version!r} ({source}) changed={changed}")
    print("outputs: " + ", ".join(f"{k}={v}" for k, v in out.items()))
    with open(os.path.join(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull)), "a", encoding="utf-8") as s:
        s.write("| item | value |\n|---|---|\n")
        for k, v in out.items():
            s.write(f"| {k} | `{v}` |\n")
    if a.github_output:
        with open(a.github_output, "a", encoding="utf-8") as f:
            for k, v in out.items():
                f.write(f"{k}={v}\n")


if __name__ == "__main__":
    main()
