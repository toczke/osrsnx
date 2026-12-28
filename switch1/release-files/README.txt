osrsnx @APP_VERSION@-switch1
============================

Runs the Old School RuneScape Android app (com.jagex.oldscape.android) on a
Nintendo Switch 1 running Atmosphere homebrew (hbmenu).

This is an unofficial Switch 1 port of peanutpckrupper/osrsnx v@APP_VERSION@ (MIT),
which was written for the Switch 2 with kaiHEN. osrsnx does not include the
game: it loads the engine from your own Android install (base.apk and
split_config.arm64_v8a.apk). @APK_VERSION@ was the newest Old School RuneScape
APK on Google Play when this release was built.

This is an unofficial project, not made by or affiliated with Jagex or
Nintendo. Old School RuneScape is a trademark of Jagex Ltd.


STATUS
------
Runs on a real Switch 1 (Atmosphere, started in title mode): the game
renders at about 60 fps, downloads its cache and reaches the Welcome screen
("Sign in with Google" / "Sign in with Email / Username"). Sign-in goes
through the PC helper (osrsnx-signin.exe, see "How to sign in") - it is the
least tested part of the port. It is a community port, not approved by
Jagex; try it on an account you can afford to lose.


What you need
-------------
- A Switch 1 with Atmosphere CFW and hbmenu.
- The two APK files of the Old School RuneScape Android app (v@APK_VERSION@ was
  current when this release was built), copied off your own phone:
      adb shell pm path com.jagex.oldscape.android
      adb pull /data/app/.../base.apk
      adb pull /data/app/.../split_config.arm64_v8a.apk
- A Windows PC on the same network as the Switch, for signing in
  (pc\osrsnx-signin.exe).


What is in this zip
-------------------
  osrsnx-@APP_VERSION@-switch1/README.txt                          this file
  osrsnx-@APP_VERSION@-switch1/SHA256SUMS.txt                      checksums
  osrsnx-@APP_VERSION@-switch1/sd/switch/osrsnx/osrsnx.nro         the app
  osrsnx-@APP_VERSION@-switch1/sd/switch/osrsnx/PUT-YOUR-APKS-HERE.txt
  osrsnx-@APP_VERSION@-switch1/pc/osrsnx-signin.exe                sign-in helper

No APK files are in the zip: osrsnx contains nothing from Jagex.


Install
-------
1. Copy everything inside the sd folder to the root of the SD card, so that
   you have:
       sdmc:/switch/osrsnx/osrsnx.nro
       sdmc:/switch/osrsnx/PUT-YOUR-APKS-HERE.txt
2. Put your two APK files in the same folder, next to PUT-YOUR-APKS-HERE.txt:
       sdmc:/switch/osrsnx/base.apk
       sdmc:/switch/osrsnx/split_config.arm64_v8a.apk
3. Copy pc\osrsnx-signin.exe anywhere on the PC that will sign you in.

Created on the card at first start:
       sdmc:/switch/osrsnx/log.txt      everything that happens
       sdmc:/switch/osrsnx/data/        app data, game cache, saved sign-in
                                        (keep private, never share it)

(The zip keeps the Windows sign-in helper under pc\ - copy that file to the
PC, not to the SD card.  On the card the app is sdmc:/switch/osrsnx/osrsnx.nro.)


How to start
------------
1. Start osrsnx in TITLE MODE: in the home menu hold R and open any
   installed game (keep holding R) until hbmenu appears, then open the
   "osrsnx" folder and pick osrsnx.
   (Opened from the album icon, homebrew gets too little memory and lacks
   the JIT syscalls, so it will not work there.)
2. The console must be ONLINE: Wi-Fi, or Ethernet in the dock.  The first
   start downloads the game cache (a few minutes); the progress bar is on
   the OSRS splash screen.
3. Touch the screen to play.  Press + to quit.
4. If something does not work, copy sdmc:/switch/osrsnx/log.txt - it has the
   loader, EGL/GL details, every JNI class and method the engine asks for,
   the sign-in (jagexweb:) lines and the reason for any exit.


How to sign in
--------------
New to Old School RuneScape? Create your Jagex account on jagex.com first.
The console cannot show Jagex's sign-in page, so a PC does it:

1. In the game, tap "Sign in with Email / Username" on the Welcome screen
   ONCE (that is the button that starts Jagex's web sign-in).  The console
   now waits 10 minutes for the sign-in - do not tap it again while it waits.
2. On the PC, open osrsnx-signin.exe and keep its window open.  The console
   appears in its list ("osrsnx at <ip>"); if it does not, type the
   console's IP address (log.txt shows it on the "waiting for osrsnx
   Sign-in on a PC (this console: ...)" line).
3. Press Sign in.  Jagex's page opens in your browser.  Sign in, and when
   the browser asks to open "osrsnx Sign-in", allow it (Open / Always allow).
4. The window says "Signed in. The game on the console continues by itself"
   and the game continues.  The console stays signed in on later starts.

The sign-in is saved in sdmc:/switch/osrsnx/data/jagex_oauth.txt: keep it
private and never share it or the data folder.  Signing out in the game
clears it.  osrsnx-signin.exe needs no install and no admin rights: it
registers the sign-in link (com.jagex.mobilesdk.android.osrs:) for the
current Windows user only while its window is open, and removes it when the
window closes.


Troubleshooting the sign-in
---------------------------
- Keep the osrsnx-signin.exe window OPEN during the whole sign-in: if the
  browser does nothing after you log in, the link was not registered
  (start the window again and press Sign in once more).
- When the browser asks "Open osrsnx Sign-in?" (Chrome/Edge: a small dialog
  with Open/Cancel), choose Open.  Tick "Always allow" if offered.
- The console waits 10 minutes from the moment you tap "Sign in with
  Email / Username" in the game; if the login takes longer, tap it again.
- If the game says there is no internet connection right after you tap
  sign-in, it usually means the sign-in request failed (the PC helper did
  not connect, or the sign-in link was not registered) - the console's own
  connection is fine when log.txt shows the "jagexweb: authorization URL"
  line.  Check log.txt: "jagexweb: osrsnx Sign-in connected" means the PC
  reached the console.
- Both the PC and the Switch must be on the same network (same subnet), and
  no firewall should block the PC's outgoing connection to TCP 28773/UDP
  28774 on the console.


Keyboard
--------
Tap a text field and the console's keyboard opens with the field's text.
OK enters it and presses Enter (sends a chat message, confirms an amount);
B or Cancel leaves the field as it was.


Account safety
--------------
osrsnx does not change gameplay or automate anything: it runs the official
Android app as a phone would.  But it is not approved by Jagex, and the game
reports the device as a Nintendo Switch (Switch 1 in this port).  Use it at
your own risk, and consider trying it on an account you can afford to lose
first.


Credits / licence
-----------------
osrsnx by literahcola (peanutpckrupper/osrsnx, MIT).  Switch 1 port: built
with devkitA64 and libnx 4.12, and Mesa for Switch 1 (danfromtico/mesa-switch
26.3.1, MIT, with two small nvc0 fixes - see the switch1 branch).  The engine
loader method follows NaGaa95/gtasa_nx (MIT).  This port is not made by,
affiliated with or endorsed by Jagex or Nintendo.
