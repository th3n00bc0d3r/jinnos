# JinnOS 45 "Ifrit": first release

**A fast, beautiful Xfce desktop built on Fedora Linux 45.**
By [Muhammad Bilal](https://www.muhammadbilal.guru) · a [Jinn Systems](https://jinn.systems) product · **Website and install guide: <https://jinnos.wiki>**

## Download

| File | Size |
|---|---|
| `JinnOS-45-x86_64.iso` | live image with installer, x86_64 |
| `JinnOS-45-x86_64.iso.sha256` | checksum |
| `JinnOS-45-x86_64.iso.asc` | GPG signature |
| `jinnos-release-key.asc` | JinnOS release signing key (fingerprint `A2D3 A18E 67D0 17DD E1B8  86D7 6070 0360 111E 330C`) |

Check the download:

```bash
sha256sum -c JinnOS-45-x86_64.iso.sha256
gpg --import jinnos-release-key.asc
gpg --verify JinnOS-45-x86_64.iso.asc JinnOS-45-x86_64.iso
```

## Install

1. Write the ISO to a USB stick (4 GB or more) with Fedora Media Writer, balenaEtcher or
   `sudo dd if=JinnOS-45-x86_64.iso of=/dev/sdX bs=4M status=progress oflag=sync`
2. Boot from the stick. Secure Boot can stay on.
3. Choose **Install JinnOS** in the welcome window (or **Try JinnOS** to look around first).
4. Pick your language, keyboard and disk, create your user, and press **Install**.
   Installation takes about 5 minutes. The first start after installation takes a minute longer
   while file security labels are set up.

Requirements: 64-bit PC with UEFI (legacy BIOS boot is not tested yet), 2 GB RAM (4 GB recommended), 15 GB of disk.

## What's inside

- **Fedora Linux 45** base with Fedora's Secure Boot-signed kernel 7.2
- **Xfce 4.20** with the JinnOS gold-on-black theme: boot splash, login and lock screen,
  top bar and dock
- **Window animations** (picom): windows zoom open and minimize into their top-bar button
- **App drawer**: Android-style launcher with instant search over a blurred desktop
- **Performance**: scx_lavd sched-ext scheduler, ananicy-cpp with CachyOS rules, tuned memory,
  writeback and NVMe I/O settings, zram swap
- **Jinn apps**: Keep Awake, Jinn Blackboard, Jinn System Monitor (top bar), Jinn Flame,
  Burn & Shut Down, battery and power-mode popup, About JinnOS
- **Firefox** as the web browser
- **Installer**: Calamares with JinnOS branding; erase disk, install alongside or manual
  partitioning, optional disk encryption
- **Updates**: Fedora updates plus the JinnOS COPR (`th3n00bc0d3r/jinnos`), enabled out of the box

## Notes

- On virtual machines and PCs without a 3D graphics driver, window animations use picom's
  xrender backend automatically.
- The installer suggests a time zone and number/date format from your network location;
  change them on the **Location** step if needed.
- RPM Fusion is not included. Add it for extra codecs:
  <https://rpmfusion.org/Configuration>

Full install guide with screenshots: <https://jinnos.wiki/guide/>

Report problems: <https://github.com/th3n00bc0d3r/jinnos/issues>

---

JinnOS is a Fedora Remix. It is not produced, sponsored or endorsed by the Fedora Project.
Fedora is a trademark of Red Hat, Inc.
