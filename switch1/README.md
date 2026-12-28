# osrsnx for Nintendo Switch 1 (`switch1` branch)

This branch ports [peanutpckrupper/osrsnx](../) 0.4.1 — written for the
**Switch 2** (kaiHEN, libounce, OunceVK) — to the **Nintendo Switch 1**
(Atmosphere homebrew, devkitA64 + libnx 4.12, Mesa 26.3.1 for Switch 1).
The loader, bionic/JNI layers, sign-in, input and audio are the upstream
code; the graphics stack, the ELF loader and a few Switch 1 specifics are
replaced (below).

The game is **not** included: the app loads the engine from the user's own
`base.apk` + `split_config.arm64_v8a.apk`. Old School RuneScape APK **243.3**
was the version used while developing and testing (see
[`apk-version.txt`](apk-version.txt)).

End users: see the README in the release zip (source:
[`switch1/release-files/README.txt`](release-files/README.txt)), or the
[Releases](../../releases) page.

## Status (28 Dec 2026)

Tested on a real Switch 1 (Atmosphere, title mode):

* boots, loads the engine, renders at **~60 fps** (1280x720);
* downloads the game cache (~240 MB) and reaches the **Welcome screen**
  ("Sign in with Google" / "Sign in with Email / Username");
* sign-in to a Jagex account goes through the PC helper
  (`signin/osrsnx-signin.exe`), as on the Switch 2: the console shows a URL
  built after its HTTPS request to `account.jagex.com`, the PC opens the
  page in the browser and sends the redirect back over the LAN. This is the
  least tested part — see "Sign-in" below;
* icon in hbmenu: the Old School RuneScape Mobile icon (`icon.jpg`).

## What changed from upstream (Switch 2)

| Piece | Upstream (Switch 2) | This branch (Switch 1) |
|---|---|---|
| `Makefile` | `libounce/switch2_rules`, `$(SWITCH2_CPU)`, `-lEGL -lkaihen` (OunceVK) | `libnx/switch_rules`, `-march=armv8-a+crc+crypto -mtune=cortex-a57 -mtp=soft -fPIE`; links the static **Mesa 26** SDK (`MESA_SDK_ROOT`) |
| `source/elf_loader.c` | `kaihenMapJitImage()` (RO service) | heap pages + `svcMapProcessCodeMemory()` + `svcSetProcessMemoryPermission()` per page run (the `gtasa_nx` method; needs title mode for the JIT syscalls) |
| `source/bionic_mem.c` | `heapGetTotalSize()/heapGetFreeSize()` (libounce) | `svcGetInfo(TotalMemorySize/UsedMemorySize)` in `b_mallinfo()` |
| `source/bionic_misc.c` | `AT_HWCAP` advertises LSE atomics, FP16, … | only what the Tegra X1 / Cortex-A57 really has (`FP ASIMD AES PMULL SHA1 SHA2 CRC32`) — otherwise the engine runs LSE instructions that fault |
| `source/ndk.c` | `glMapBufferOES` resolved through `eglGetProcAddress` | falls back to `glMapBuffer` / `glMapBufferRange(target, 0, size, flags)`: Mesa 26 no longer exports the OES alias names |
| `source/jagex_auth.c` | — | a second `authenticateWithJagexWeb()` while a sign-in is already waiting for the PC is ignored instead of answered with result 1401 (the game retries it and shows "no internet" for a 1401) |
| `signin/osrsnx-signin.cs` | window says "Switch 2", "tap Sign in with Jagex" | says "On the Switch", "tap Sign in with Email / Username" (protocol unchanged) |
| `icon.jpg` | upstream icon | Old School RuneScape Mobile icon (256x256 JPEG) |
| `switch1/` | — | Mesa patch, build script, CI/release helper, release README template |

`nro_check.py`, `release.sh`, `deploy.sh`, `netlog_receiver.ps1` and the
`host/` harness are upstream Switch 2 tools and are not used here.

## Graphics: Mesa 26 for Switch 1 + two nvc0 fixes

The NRO links a static Mesa 26.3.1 built from
[danfromtico/mesa-switch](https://github.com/danfromtico/mesa-switch)
(`build-opengl.sh`: EGL + GL + GLES, Gallium `nvc0` only) at commit
`d952058cfe717439c685856a4931bfa1f3e1e3f7`, with
[`switch1/mesa-switch.patch`](mesa-switch.patch) applied
(`src/gallium/drivers/nouveau/nv50/nv50_resource.c`,
`nvc0/nvc0_state.c`, `nvc0/nvc0_surface.c`):

1. **buffer-context locks (upstream diag round 2).** The engine calls GL on
   the same `nvc0_context` from two threads. `nvc0_set_constant_buffer`,
   `nvc0_set_framebuffer_state`, `nvc0_set_vertex_buffers`,
   `nvc0_set_shader_buffers`, `nvc0_set_global_bindings` and
   `nv50_invalidate_resource` now take the screen's state lock around their
   `nouveau_bufctx_*` calls — without it the bufctx lists got corrupt
   (`-22 corrupt or oversized bufctx list`).
2. **scissor after the blitter.** `nvc0_blit_3d()` programs
   `SCISSOR_HORIZ/VERT(0)` with its destination rectangle and never restores
   it. After the UI-atlas mip blits (last one 1x1) the scissor was left at
   `1x1` and every later draw was clipped to one pixel — the frames looked
   black although clears worked. The patch re-emits the tracked scissor for
   viewport 0 after `nvc0_blitctx_post_blit()`; with no rasterizer state yet
   (`nvc0->rast == NULL`, the startup `glGenerateMipmap`) it emits the full
   `0..0xffff` rectangle (the scissor test cannot be enabled then).

## Building

Everything builds inside the devkitPro `devkitpro/devkita64:latest` image
(GCC 15.2, libnx 4.12). From the repository root:

```sh
# 1. Mesa 26 SDK (first time ~4 min on a fast machine; ~66 MB installed)
docker run --rm -v "$PWD:/work" -w /work devkitpro/devkita64:latest \
    bash switch1/mesa-build.sh
#    -> mesa26-install/opt/devkitpro/portlibs/switch

# 2. osrsnx.nro
docker run --rm -v "$PWD:/work" -w /work devkitpro/devkita64:latest \
    make -j$(nproc) MESA_SDK_ROOT=/work/mesa26-install/opt/devkitpro/portlibs/switch
#    -> osrsnx.nro (~18.3 MB)

# 3. optional: osrsnx-signin.exe (needs Windows' own .NET Framework 4 csc)
#    run signin\build.bat  (or double-click it)  -> signin\osrsnx-signin.exe
```

`MESA_SDK_ROOT` defaults to `../../build/mesa26-install/opt/devkitpro/portlibs/switch`
(relative to the repo, the layout used while developing), so it can also be
passed as an environment variable. `make clean` first if the `.nacp` is stale
(it is not a dependency of the `.nro` rule; a stale `.nacp` keeps an old
version/author — same as upstream).

## GitHub Actions: build & release when a new APK drops

`.github/workflows/switch1-release.yml` (kept on `switch1` **and** on `main`,
because `schedule`/`workflow_dispatch` only run from the default branch;
every job checks out `switch1`):

* **`check-apk`** — every day at 06:23 UTC (and on push / tag / manual
  dispatch) looks up the newest Old School RuneScape APK version on Google
  Play (`google-play-scraper`) and compares it with
  [`switch1/apk-version.txt`](apk-version.txt).
  * *schedule + new version* → build and publish a release
    `switch1-v<APP_VERSION>-apk<version>`, then commit the new version to
    `switch1/apk-version.txt`;
  * *push to `switch1`* → build only (artifacts);
  * *push a tag `switch1-v*`* → build and release under that tag;
  * *manual dispatch* → build; release when `make_release` is ticked and the
    APK version can be given explicitly (`apk_version`).
* **`build-nro`** — in `devkitpro/devkita64`: builds Mesa 26 + patch (cached
  by `actions/cache` keyed on the patch + pinned commit), `make` for
  `osrsnx.nro`, uploads the artifact.
* **`build-signin`** — on `windows-latest`: `signin\build.bat` → exe artifact.
* **`release`** — assembles `osrsnx-<APP_VERSION>-switch1.zip` with
  `sd/switch/osrsnx/osrsnx.nro`, `sd/switch/osrsnx/PUT-YOUR-APKS-HERE.txt`,
  `pc/osrsnx-signin.exe`, `README.txt` (from
  `switch1/release-files/README.txt` with the APK version filled in) and
  `SHA256SUMS.txt` (`switch1/ci/package.py`), then creates/updates the
  GitHub release with `gh`.

The same scripts run locally: `python3 switch1/ci/package.py --nro osrsnx.nro
--exe signin/osrsnx-signin.exe --apk-version 243.3 --out dist`.

### Checking a new APK before/after a bump

A new APK version usually works as long as its engine library still asks
for only the imports `source/imports.c` + the GL table provide (501 + 156).
To check the `.so` of a freshly pulled APK:

```sh
unzip -o split_config.arm64_v8a.apk 'lib/arm64-v8a/liblibs.hal.system.osclient.so' -d /tmp/apk
aarch64-none-elf-readelf -Ws /tmp/apk/lib/arm64-v8a/liblibs.hal.system.osclient.so | grep ' UND '
```

`aarch64-none-elf-readelf` and the container are in the devkitA64 image
(`docker run --rm -v "$PWD:/work" devkitpro/devkita64:latest`). Undefined
symbols that `osrsnx.nro` does not export mean the loader needs a new stub
(interpose it in `source/imports.c` / `source/java.c` / `source/ndk.c`);
the existing APK 243.3 engine asks for exactly what is already bound.

## Sign-in (PC helper) notes for this port

The flow is upstream's: `authenticateWithJagexWeb` → HTTPS OpenID discovery
on `account.jagex.com` → UDP 28774 discovery + TCP 28773 companion protocol
(`HELLO 1`→`URL`, `REDIRECT <url>`→`OK`/`ERR`) with `osrsnx-signin.exe` on
a Windows PC. On Switch 1 the pieces are plain libnx (sockets, Horizon ssl,
`gethostid()`).

Observed on hardware and handled here:

* Tap **"Sign in with Email / Username"** (the Welcome screen button; it
  calls Jagex web sign-in) **once**. The console then waits 10 minutes
  (`log.txt`: `jagexweb: waiting for osrsnx Sign-in on a PC (this console:
  <ip>, TCP 28773, UDP 28774)`).
* The game calls `authenticateWithJagexWeb()` again on every extra tap and
  in its own retry loop; upstream answered those with result 1401, which
  the game shows as "no internet". Here such a call while a request is
  waiting is ignored (`source/jagex_auth.c`), and the waiting request
  delivers the result (1499/-3 on success, 1402 on timeout).
* Keep the `osrsnx-signin.exe` window open: it registers the
  `com.jagex.mobilesdk.android.osrs:` URL scheme for the current Windows
  user only while open and removes it on close. Without it the browser's
  redirect after logging in does nothing.

`log.txt` lines to look at: `jagexweb: authorization URL: …`,
`jagexweb: waiting for osrsnx Sign-in on a PC (this console: …)`,
`jagexweb: osrsnx Sign-in connected; it opens the sign-in page`,
`jagexweb: a redirect for an earlier sign-in; still waiting`,
`jagexweb: no sign-in from osrsnx Sign-in within 10 minutes`,
`JagexMobileSDKWrapper.setSSOTokenState(<n> chars, 1499)`.

## Layout of this branch

| Path | What |
|---|---|
| `source/`, `include/` | loader, bionic, NDK/EGL, JNI, sign-in, input, audio (upstream + the Switch 1 changes above) |
| `signin/` | osrsnx Sign-in, the Windows sign-in helper (C#, one file, built with Windows' csc) |
| `icon.jpg` | hbmenu icon (Old School RuneScape Mobile icon) |
| `switch1/mesa-switch.patch`, `switch1/mesa-build.sh` | Mesa 26 nvc0 fixes + SDK build |
| `switch1/ci/check_apk.py`, `switch1/ci/package.py` | helpers used by the workflow |
| `switch1/release-files/README.txt` | end-user README template (`@APP_VERSION@`, `@APK_VERSION@`) |
| `switch1/apk-version.txt` | the OSRS APK version the current release targets |
| `.github/workflows/switch1-release.yml` | build & release workflow |
| `host/`, `release.sh`, `deploy.sh`, `netlog_receiver.ps1`, `nro_check.py`, `release-files/README.txt` | upstream (Switch 2) tools, kept as is |

## Known points / limitations

* **Title mode only** (hold R on a game in the home menu → hbmenu → osrsnx).
  Applet/album mode has too little memory and no JIT syscalls.
* The engine still reports the device as `Nintendo Switch 2` in some places
  (`Build.MODEL`, `ro.product.model`, `/proc/cpuinfo` `Hardware`) — that is
  the upstream spoof and was left alone.
* `signin/README.md` and a few source comments still say "Switch 2" (upstream
  text); the code is shared.
* Mesa 26 is built with the fork's `build-opengl.sh` (EGL + GL + GLES1/2,
  Gallium nvc0 only; no NVK/zink), as upstream's instructions do.
* The `osrsnx-mesa20.nro` fallback of the first attempt (devkitPro Mesa
  20.1) is not built by this branch; Mesa 26 is the supported build.

## Credits / licence

osrsnx by literahcola ([peanutpckrupper/osrsnx](https://github.com/peanutpckrupper/osrsnx), MIT).
Switch 1 port: devkitA64 + libnx 4.12, [danfromtico/mesa-switch](https://github.com/danfromtico/mesa-switch)
26.3.1 (MIT) with the two nvc0 fixes above; ELF loader method follows
[NaGaa95/gtasa_nx](https://github.com/NaGaa95/gtasa_nx) (MIT).
Not made by, affiliated with or endorsed by Jagex or Nintendo.
