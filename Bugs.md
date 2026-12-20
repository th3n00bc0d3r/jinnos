# JinnOS bugs and ISO status

What broke, what was done about it, and whether the fix is in a released ISO.
This repository is public: don't put personal details, network names or passwords here.

## Current ISO

| | |
|---|---|
| Released ISO | `JinnOS-45.1-x86_64.iso` (release `v45.1`, 2026-12-19, built on EC2) |
| Previous | `JinnOS-45-x86_64.iso` (release `v45`, 2026-12-12) |
| **New ISO needed?** | No |

Installed systems get the `jinnos-*` fixes from the JinnOS COPR (`th3n00bc0d3r/jinnos`), which is enabled
out of the box; 45.1's packages were uploaded there on 2026-12-19.

## Fixed in 45.1 (2026-12-19)

| ID | Problem | Package | Fixed in repo? | In an ISO? |
|---|---|---|---|---|
| BUG-001 | Power button at the lock screen puts the laptop back to sleep | `jinnos-desktop` 1.0.0-4 | Yes | 45.1 |
| BUG-003 | Minimize animation squashes the window | `jinnos-desktop` 1.0.0-4 | Yes | 45.1 |
| BUG-004 | Folders can open in Catfish (file search) instead of the file manager | `jinnos-desktop` 1.0.0-4 | Yes | 45.1 |
| CHANGE-001 | Nemo replaces Thunar as the file manager, with a gold-on-black skin | `jinnos-desktop` 1.0.0-4, kickstart | Yes | 45.1 |
| CHANGE-002 | Gold-on-black window frames and gold folder icons | `jinnos-desktop` 1.0.0-4 | Yes | 45.1 |
| BUG-005 | Apps are light although JinnOS asks for a dark theme | `jinnos-desktop` 1.0.0-4 | Yes | 45.1 |
| BUG-006 | Login returns to the login screen (session crashes when Nemo starts with it) | `jinnos-desktop` 1.0.0-4 | Yes | 45.1 |
| BUG-009 | App launches feel slow: the scheduler parks CPU cores even in Performance mode | `jinnos-desktop` 1.0.0-4 | Yes | 45.1 |
| BUG-010 | Battery widget runs a slow Python tool every 5 seconds (~0.8 s of CPU each time) | `jinnos-apps` 1.0.0-3 | Yes | 45.1 |
| BUG-011 | App drawer takes about a second to open, and its first scroll stutters every time | `jinnos-apps` 1.0.0-3 | Yes | 45.1 |
| CHANGE-003 | Drag a window onto a workspace box in the top bar to move it there; workspace boxes outlined and the current one gold | `jinnos-apps` 1.0.0-3, `jinnos-desktop` 1.0.0-4 | Yes | 45.1 |
| CHANGE-004 | Modern notification toasts: bottom-right, gold-on-black, close (×) button (`jinn-notifyd` replaces xfce4-notifyd) | `jinnos-apps` 1.0.0-3, kickstart | Yes | 45.1 |
| CHANGE-005 | Graphics drivers: open AMD/Radeon, NVIDIA (nouveau) and Intel drivers listed explicitly. Proprietary NVIDIA installer still planned (CONTINUE.md) | kickstart | Yes (open drivers) | 45.1 |
| BUG-013 | The ISO had no Fedora updates (kernel, Mesa, Firefox from Fedora 45's release day) | kickstart | Yes | 45.1 |

## Waiting for the next ISO

Nothing yet.

## Under investigation

| ID | Problem | Where | Status |
|---|---|---|---|
| BUG-007 | Blue "kernel panic" screen when the laptop suspends at critical battery | Kernel, Surface Laptop 3 | Open: cause unknown; EFI pstore on, waiting for the next panic |
| BUG-012 | CPU stuck at about 500 MHz under any load | Surface firmware, Surface Laptop 3 | Fixed by a reboot 2026-12-18 (low-battery latch) |

## Not in the ISO (no rebuild needed)

| ID | Problem | Where | Status |
|---|---|---|---|
| BUG-002 | Browser opens 1.1.1.1 after waking | Hotspot login helper, developer machine only | Fixed 2026-12-17 |
| BUG-008 | Desktop feels choppy: display scaled to 0.8 through an X transform | Display settings, developer machine only | Fixed 2026-12-18 |

## Fixed in the v45 ISO

Found while building and testing, before release:

| Problem | Fixed in |
|---|---|
| Screen froze on virtual machines and without a GPU driver (picom now uses xrender there) | `jinnos-desktop` 1.0.0-2 |
| Installer lacked `squashfs-tools` and `rsync`, needed to copy the system to disk | `jinnos-calamares` 1.0.0-2 |
| Installer checkboxes, radio buttons and partition labels were hard to read | `jinnos-calamares` 1.0.0-2 |
| ISO build stalled on the Fedora mirror list, and the locked root password was rejected | `kickstart/jinnos-live.ks` |
| Media check boot entry needed `isomd5sum` | `kickstart/jinnos-live.ks` |

## Details

### BUG-001: Power button at the lock screen puts the laptop back to sleep

- **Found:** 2026-12-17, Surface Laptop 3
- **Symptom:** open the lid, log in, and the laptop goes back to sleep. Pressing power wakes it and login then works.
- **Cause:** opening the lid already wakes the laptop. A power button press at the lock screen is handled by
  systemd-logind, not by xfce4-power-manager, and `HandlePowerKey=suspend` suspends it. This takes about
  4 seconds, long enough to type a password, so login looks like the cause.
- **Fix:** `HandlePowerKey=ignore` in
  `packages/jinnos-desktop/root/usr/lib/systemd/logind.conf.d/90-jinnos.conf`. Keep the lid settings as they are.
- **Done:** applied on the developer machine on 2026-12-17 (`/etc/systemd/logind.conf.d/ostweaks-power.conf`).
- **To do:**
  - [ ] Confirm on the developer machine with a real sleep and wake
  - [ ] Change `90-jinnos.conf` and its comment
  - [ ] Add it to the `jinnos-desktop` 1.0.0-4 changelog
  - [ ] Test on a fresh install: power button at the lock screen and on the desktop, and closing the lid

### BUG-002: Browser opens 1.1.1.1 after waking

- **Found:** 2026-12-17
- **Cause:** the helper `captive-portal-watch` treated any redirect from `http://1.1.1.1/` as a hotspot login page,
  but that address always redirects to its own HTTPS site. It went wrong when the network was briefly
  "limited" after waking.
- **Fix:** wait 5 seconds, check again, and ignore that redirect. Passed simulated tests; not yet confirmed
  with a real wake.
- **ISO:** the helper isn't packaged in JinnOS. If it is added later, use the fixed version.

### BUG-003: Minimize animation squashes the window

- **Cause:** the width shrank faster than the height, so the window was squeezed into a thin strip.
- **Fix:** both axes shrink together while the window fades into its top-bar button (0.32 s); restore plays it backwards.
  Source: the generator `make-picom-conf.py`; result: `/etc/xdg/picom.conf`.
- **Tested:** 2026-12-17 on Intel graphics.
- **To do:**
  - [ ] Check in a VM: with picom's xrender backend, one slow-motion test frame showed the window repeated in tiles

### BUG-004: Folders can open in Catfish

- **Cause:** no default app was set for folders, and Catfish also registers for them.
- **Fix:** `/etc/skel/.config/mimeapps.list` makes Nemo the default.

### CHANGE-001: Nemo replaces Thunar

- **What:** dock button, shortcuts, desktop folders and "Show in folder" all open Nemo. The skin is in
  `/etc/skel/.config/gtk-3.0/gtk.css` and only affects Nemo windows.
- **Thunar stays installed but hidden:** the Xfce desktop (xfdesktop) needs its library.
- **Kickstart:** leaves out optional Nemo extras that JinnOS doesn't use.
- **To do:**
  - [ ] Test on a fresh install: dock button, Super+E, a desktop folder, "Show in folder" in a browser, USB stick

### CHANGE-002: Gold-on-black window frames and gold folders

- **What:** xfwm4 themes `JinnOS` (100%), `JinnOS-hdpi` (150%) and `JinnOS-xhdpi` (200% or touch), and the icon theme
  `JinnOS` (Adwaita with gold folders; its licence note is in `COPYING`).
- **To do:**
  - [ ] Test on a fresh install. New users get the 100% size; larger sizes are picked in Settings > Window Manager

### CHANGE-003: Drag windows to workspaces; visible workspace boxes

- **Asked:** 2026-12-19. The top bar's workspace switcher was all black (no way to tell the boxes apart), and windows
  couldn't be dropped on it.
- **Boxes:** the switcher runs in miniature view (WnckPager). It draws each workspace with the CSS node `wnck-pager`, so
  `#pager-4 wnck-pager` (plus `:selected` for the current workspace) in `etc/skel/.config/gtk-3.0/gtk.css` now gives
  every box a dark fill and a gold outline, and the current one a gold fill.
- **Drag:** xfwm4 moves windows with a pointer grab, so the switcher never gets a drag-and-drop. New helper
  `jinn-workspace-drag` (`jinnos-apps`, autostarted) watches for a window moving while button 1 is held; on release over
  a box it puts the window back where the drag began and moves it to that workspace. Box positions come from
  xfce4-panel's accessibility tree (needs the AT-SPI bus, which Xfce starts). Works for windows with their own title
  bars (Chrome, Electron) too, since they also move through the window manager.
- **Right-click menu:** xfwm4 title bars already have *Move to Another Workspace > Workspace 1..4*. Chrome and Electron
  apps draw their own title bar and show their own menu there, which the window manager can't change.
- **To do:**
  - [ ] Test on a fresh install (the pager plugin is `plugin-4` there too, which the CSS relies on)

### CHANGE-004: Modern notification toasts

- **Asked:** 2026-12-19. Toasts from xfce4-notifyd were flat grey boxes in the top-right corner with no close button.
  Its theming is CSS only; it has no close button, so it was replaced rather than reskinned.
- **What:** `jinn-notifyd` (`jinnos-apps`, Python/GTK 3), a full `org.freedesktop.Notifications` server. Gold-on-black
  cards with rounded corners and a soft shadow in the bottom-right corner, newest at the bottom, stacking upwards (max 5).
  Each has the app icon, app name, title, body (b/i/u/links), a round × button, action buttons, a gold progress bar for
  volume/brightness style toasts (`value` hint, replaced in place via the synchronous hints) and a thin line showing
  the time left. Slides in from the right; hovering pauses it; clicking the card runs the default action and closes it.
  Default timeout 6 s (8 s for long text); critical ones stay until closed.
- **Started by:** D-Bus activation through the `jinn-notifyd.service` user unit. The kickstart leaves out
  `xfce4-notifyd` and its Greybird theme; `jinnos-apps` provides `desktop-notification-daemon` instead.
- **Lost:** xfce4-notifyd's notification log, do-not-disturb and its settings dialog.
- **To do:**
  - [ ] Test on a fresh install (no xfce4-notifyd present)

### BUG-013: The ISO had no Fedora updates

- **Found:** 2026-12-19, checking the first 45.1 build: kernel 7.2.11, Mesa 26.2.3 and Firefox 158.0.1, the same as the
  45 ISO a week earlier, while Fedora's updates had kernel 7.3.9, Mesa 26.3.2 and Firefox 162.0. The 45 ISO has it too.
- **Cause:** the kickstart named its updates repository `updates`. Anaconda adds it but never loads a repository with
  that name (its product config controls "updates" itself), and says nothing about it.
- **Fix:** the repository is now called `fedora-updates-released`. Installed systems were never affected: they update
  from Fedora's normal repositories.
- **Check after each build:** `rpm -q kernel-core` in the image matches the latest in Fedora's updates.

### BUG-005: Apps are light although JinnOS asks for a dark theme

- **Cause:** the default theme was `Adwaita-dark`, which isn't installed, so GTK 3 apps fell back to light Adwaita.
- **Fix:** own GTK theme `JinnOS` (GTK's dark Adwaita recoloured to black and gold), made by the theme generator.
- **To do:**
  - [ ] Test on a fresh install, including a GTK 4 app and Firefox

### BUG-006: Login returns to the login screen

- **Found:** 2026-12-17, right after CHANGE-001, on the developer machine. Never in a released ISO.
- **Symptom:** after typing the password, the screen goes black and the login screen comes back.
- **Cause:** CHANGE-001 put `nemo --no-default-window` in xfce4-session's startup list in place of `Thunar --daemon`.
  Nemo registers with the session manager over D-Bus while the other startup apps are still starting, and
  xfce4-session 4.20.4 crashes on that (NULL pointer in `xfsm_manager_get_pending_properties`), which ends the session.
- **Fix:** the startup list in `/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-session.xml` no longer
  starts a file manager: xfdesktop moves up into its slot and `Count` drops by one. Nemo starts when first used.
- **Tested:** 2026-12-17 in a throwaway Xvfb session: the old list crashed (exit 139), the new list and the packaged
  file both stay up, and opening Nemo afterwards is fine. Fixed on the developer machine.
- **To do:**
  - [ ] Confirm by logging in on the developer machine
  - [ ] Test on a fresh install: login, then open Nemo from the dock

### BUG-007: Blue "kernel panic" screen when the laptop suspends at critical battery

- **Found:** 2026-12-18, Surface Laptop 3, kernel 7.3.7-2.cachyos2
- **Symptom:** a blue screen of kernel messages, then a reboot.
- **What the logs show:** at 2% battery UPower asked for sleep (`CriticalPowerAction=Auto`); the last journal line is
  `PM: suspend entry (s2idle)`, with no "suspend exit". The next boot started 80 seconds later.
- **Why it's a kernel panic:** the kernel's DRM panic screen is enabled with a blue background
  (`CONFIG_DRM_PANIC_BACKGROUND_COLOR=0x0000aa`), and it only shows when the kernel panics.
- **Why there's no stack trace:** the panic happens after logging stops, and the kernel ships with EFI pstore
  (panic logs saved in firmware) off (`CONFIG_EFI_VARS_PSTORE_DEFAULT_DISABLE=y`), so `/var/lib/systemd/pstore` is empty.
- **Suspects:** the low-battery suspend path (two lid-close suspends the same day resumed fine); `ipts`, the Surface
  touchscreen driver, which reports `Failed to process buffer` on every resume; then `i915`.
- **To do:**
  - [x] Add `efi_pstore.pstore_disable=0` to the kernel command line on the developer machine, so the next panic is saved
        (2026-12-18, all boot entries plus `/etc/kernel/cmdline` and `/etc/default/grub`; active after the next reboot)
  - [ ] When it happens again, read the log in `/var/lib/systemd/pstore/` (or photograph the blue screen)
  - [ ] Decide whether JinnOS should ship either of these: the pstore setting, and `CriticalPowerAction=PowerOff` in UPower

### BUG-012: CPU stuck at about 500 MHz under any load

- **Found:** 2026-12-18, Surface Laptop 3 (i7-1065G7), while probing the fan. Same boot as BUG-007's crash: the
  laptop booted on an almost empty battery.
- **Symptom:** with all 8 cores busy the CPU ran at 416-500 MHz and drew 5 W; one busy core reached at most 700 MHz.
  It should reach 3.9 GHz. Still clamped at 61% battery, charging, Performance profile, 48-50 °C.
- **Ruled out:**
  - Scheduler: same with `scx_lavd` stopped.
  - Linux limits: cpufreq range 400-3900 MHz, `intel_pstate` active, EPP performance, turbo on, every core's HWP
    request max 39 (3.9 GHz).
  - Power limits: PL1 25 W, PL2 61 W, PL4 15 W, Psys 45 W, all far above 5 W.
  - Thermal: no thermal throttling counted, no PROCHOT (BD PROCHOT is enabled but not asserted), clock modulation off,
    TCC offset 10 °C (only matters near 90 °C).
- **Only clue:** `MSR_CORE_PERF_LIMIT_REASONS` (0x64F) = 0x1000100: "OTHER" active and logged. Community notes map that
  bit to the electrical-current (EDC) or platform limit, which firmware can set from outside the CPU.
- **Theory:** the Surface firmware latched a protective limit when the battery ran down to 2% and the system crashed
  (BUG-007), and hasn't released it.
- **Tools:** `tools/fan/` (`cpu-limit-reasons.py`, `cpu-hwp-request.py`, load test in its README).
- **Result (2026-12-18, after a reboot at 87% battery, charging):** all 8 cores at ~2.5 GHz, ~30 W package, only PL2
  active (OTHER now only in the log bits). The clamp was the low-battery latch and a reboot clears it.
- **To do:**
  - [x] Reboot with the battery charged and repeat the load test
  - [x] If it's fixed: it was the low-battery latch; avoid reaching it (critical battery action, see BUG-007)
  - [ ] If not: try PL1 at about 12.5-15 W (one Surface Laptop 3 report: https://with9.github.io/post/sl3-throttle),
        then look at a firmware (SAM) or DPTF reset
  - [ ] Decide whether JinnOS should ship anything for it

### BUG-008: Desktop feels choppy (display scaled to 0.8)

- **Found:** 2026-12-18, developer machine. JinnOS doesn't ship a display scale, so the ISO isn't affected.
- **Cause:** the 2256x1504 panel had Scale 0.8 in Display settings, which Xorg applies as a bilinear transform: the
  desktop was drawn at 1805x1204 and stretched every frame. A transform also turns off page flipping, so picom's vsync
  couldn't pace frames, and text was slightly blurred.
- **Fix:** Scale 1.0 with the same size kept through DPI 180 (it was 144 x 1.25) and a cursor size of 38.
  Panel and window-border sizes don't follow DPI and are about 20% smaller.

### BUG-009: The scheduler parks CPU cores even in Performance mode

- **Found:** 2026-12-18
- **Cause:** `scx_lavd --autopilot` picks its power mode from the current load. A 5-second sample in the Performance
  power profile spent about 55% of the time in powersave and kept only 1 to 5 of 8 cores awake ("core compaction").
  App launches start on those few cores, and parked cores wake from a C-state that takes about 1 ms to leave.
- **Fix:** `auto_mode = ["--autopower"]` in `/etc/scx_loader/config.toml`, so LAVD follows the power profile:
  Performance keeps all cores awake, Balanced and Power Saver still park them. After the change: 8 of 8 cores, performance mode.
- **Done:** developer machine and `packages/jinnos-desktop/root/etc/scx_loader/config.toml`.
- **Note:** the spec marks this file `%config(noreplace)`, so an existing install that updates gets `config.toml.rpmnew`
  instead of the new file. Only new installs get the fix unless `%post` moves it over.

### BUG-010: Battery widget runs a slow Python tool every 5 seconds

- **Found:** 2026-12-18
- **Cause:** the genmon battery widget called `powerprofilesctl get` (a Python program, about 690 ms) on every
  5-second refresh, only to fill in its tooltip. That woke the CPU and could cause small regular stutters.
- **Fix:** read the profile straight from D-Bus with `busctl` (about 20 ms). A full widget refresh went from 840 ms to about 175 ms.
- **Done:** developer machine, `tools/battery/battery-panel.sh` and `packages/jinnos-apps/bin/jinnos-battery-panel`.

### BUG-011: App drawer is slow to open and its first scroll stutters

- **Found:** 2026-12-18
- **Cause:** the drawer started a new Python process on every open (830 ms for Python and GTK alone), then rasterised
  about 70 icons lazily while scrolling (about 2 s in total: most are SVGs, requested at a non-standard 68 px). The
  tiles also had CPU-drawn text shadows and glow, and fullscreen mapping through xfwm4 cost about 150 ms more.
- **Fix:**
  - Resident drawer: `jinn-drawer --background` starts it hidden at login (new `/etc/xdg/autostart/jinn-drawer.desktop`),
    with all icons rasterised once at 64 px. Closing hides it. Installing or removing an app refreshes the list.
  - `/usr/bin/jinn-drawer` is now a small bash wrapper that toggles the running drawer over D-Bus (about 20 ms).
    The Python app moves to `/usr/libexec/jinnos/jinn-drawer.py`.
  - The blurred backdrop is shrunk by the X server (about 55 ms instead of 100-200 ms).
  - The window is override-redirect and grabs the keyboard and pointer itself, so xfwm4 isn't involved.
  - No text shadows or tile glow; the hover transition only animates colours.
- **Result:** about 80 ms from click to first frame when resident (about 290 ms for the first open after login), and
  no icon decoding while scrolling.
- **Behaviour changes:** while the drawer is open it holds the keyboard, so Alt+Tab and other shortcuts wait until it
  closes. The window manager no longer sees it, which may make it harder for the Orca screen reader to follow.
- **Tested:** 2026-12-18 on the developer machine: open timings, typing into search, Esc to clear and close, and that
  the grab is released after closing. Not yet built as an RPM or tested on a fresh install.
- **To do:**
  - [ ] Build `jinnos-apps` 1.0.0-3 and test on a fresh install: first login, dock button, typing, launching an app
  - [ ] Check that the drawer works with a second monitor

## When to build a new ISO

- **Soon:** a bug that stops booting, installing or logging in, risks data loss, or is a serious security problem.
- **Next planned ISO:** everyday bugs such as BUG-001. Collect a few, then build once.
- **Not needed:** website, documentation, or anything that isn't in the ISO.

## New ISO checklist

1. [ ] Every bug going into this ISO is marked "Fixed in repo: Yes"
2. [ ] Changed packages have a higher release number and a changelog entry
3. [ ] `scripts/build-rpms.sh`, then `scripts/build-iso.sh`
4. [ ] Test in the VM (`scripts/test-vm.sh`): boot, install, log in; test sleep and wake on a real laptop
5. [ ] Sign the ISO, then upload the ISO, `.sha256` and `.asc` to a new GitHub release
6. [ ] Update the release notes, website download page and package list
7. [ ] Update this file: the current ISO, "New ISO needed?", and move shipped fixes to a "Fixed in" section

## Adding a bug

Use the next number (**BUG-014**, or **CHANGE-006** for a new feature), add a row to the right table and a details entry with: found, symptom, cause,
fix, what's done and what's left. Update "New ISO needed?" if the bug affects the released ISO.
