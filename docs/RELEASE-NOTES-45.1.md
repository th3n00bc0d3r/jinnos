# JinnOS 45.1 "Ifrit"

**The first update to JinnOS 45: Nemo as the file manager, new notifications, drag-to-workspace, a darker theme and many fixes.**
By [Muhammad Bilal](https://www.muhammadbilal.guru) · a [Jinn Systems](https://jinn.systems) product · **Website and install guide: <https://jinnos.wiki>**

## Download

| File | Size |
|---|---|
| `JinnOS-45.1-x86_64.iso` | live image with installer, x86_64, 1.98 GiB |
| `JinnOS-45.1-x86_64.iso.sha256` | checksum |
| `JinnOS-45.1-x86_64.iso.asc` | GPG signature |
| `jinnos-release-key.asc` | JinnOS release signing key (fingerprint `A2D3 A18E 67D0 17DD E1B8  86D7 6070 0360 111E 330C`) |

Check the download:

```bash
sha256sum -c JinnOS-45.1-x86_64.iso.sha256
gpg --import jinnos-release-key.asc
gpg --verify JinnOS-45.1-x86_64.iso.asc JinnOS-45.1-x86_64.iso
```

**Already running JinnOS 45?** You don't need the ISO. Install the updates (`sudo dnf upgrade --refresh`) and
log out and back in: the JinnOS packages come from the JinnOS COPR. Settings that live in your home folder
(theme, top bar, Nemo as default) only apply to new users; see the notes below.

## What's new

- **New notifications**: gold-on-black cards in the bottom-right corner with a close (×) button, app icon,
  action buttons and a progress bar for volume and brightness. They slide in, stack upwards and pause while
  the mouse is over them.
- **Drag windows to another workspace**: drop a window on one of the workspace boxes in the top bar.
  The boxes are now outlined in gold and the current one is filled, so they're easy to tell apart.
- **Nemo file manager** replaces Thunar, with a gold-on-black skin. Folders open in Nemo from the dock,
  the desktop, Super+E and "Show in folder" in browsers.
- **Darker look**: JinnOS GTK theme (dark, gold accents) for all apps, gold-on-black window frames in three
  sizes (100%, 150%, 200%) and gold folder icons.
- **Minimize** fades the window into its top-bar button and keeps its shape.
- **Graphics drivers**: open drivers for AMD/Radeon (amdgpu and radeon, Mesa, Vulkan, video acceleration),
  NVIDIA (nouveau) and Intel are now part of the image explicitly.
- **Faster app drawer**: opens in about 80 ms (was about a second), and its first scroll no longer stutters.

## Fixes

- The ISO includes all Fedora updates up to 19 December 2026. The 45 ISO had Fedora 45's release-day
  packages (installed systems were fine: they update from Fedora as usual).
- Pressing the power button to wake the laptop no longer puts it straight back to sleep at the lock screen.
- App launches were slow because the scx_lavd scheduler parked CPU cores even in Performance mode; it now
  follows the power profile.
- Apps were light although JinnOS asks for a dark theme (the old default theme wasn't installed).
- Folders could open in Catfish (file search) instead of the file manager.
- The battery widget ran a slow tool every 5 seconds (~0.8 s of CPU each time); it now reads the power
  profile directly.

## Removed

- Thunar's add-ons (archive, media tags and automatic USB actions). Thunar itself stays hidden because the
  desktop needs its library; open USB drives from Nemo's sidebar.
- xfce4-notifyd, replaced by the new JinnOS notifications (which have no notification history yet).

## Package versions

Linux 7.3.9 (Fedora, Secure Boot-signed) · Xfce 4.20.4 · Firefox 162.0 · Mesa 26.3.2 · systemd 262.2 ·
Calamares 3.3.14 · full list: <https://jinnos.wiki/packages/45.1/>

## Notes

- Requirements are unchanged: 64-bit PC with UEFI, 2 GB RAM (4 GB recommended), 15 GB of disk. Secure Boot can stay on.
- Proprietary NVIDIA drivers and extra codecs are not included (they need RPM Fusion): <https://rpmfusion.org/Configuration>
- Upgrading from 45: new defaults in `/etc/skel` (theme, top bar, Nemo) are only copied to new users. To get
  them on an existing account, copy the matching files from `/etc/skel/.config` into `~/.config`.

Full install guide with screenshots: <https://jinnos.wiki/guide/>

Report problems: <https://github.com/th3n00bc0d3r/jinnos/issues>

---

JinnOS is a Fedora Remix. It is not produced, sponsored or endorsed by the Fedora Project.
Fedora is a trademark of Red Hat, Inc.
