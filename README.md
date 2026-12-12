<p align="center"><img src="artwork/jinnos-wordmark.png" alt="JinnOS" width="560"></p>

<p align="center"><b>A fast, beautiful Xfce desktop built on Fedora Linux.</b><br>
By <a href="https://www.muhammadbilal.guru">Muhammad Bilal</a> · a <a href="https://jinn.systems">Jinn Systems</a> product</p>

---

**JinnOS 45 "Ifrit"** is a desktop Linux distribution based on Fedora Linux 45 with the Xfce
desktop. It ships a low-latency scheduler and tuned system settings, smooth window animations, a crafted
gold-on-black look from boot splash to shutdown, and a set of small, fast Jinn apps.

> JinnOS is a Fedora Remix. It is not produced, sponsored or endorsed by the Fedora Project.

## Highlights

**Performance**
- Fedora's Secure Boot-signed kernel with the **scx_lavd** sched-ext scheduler and ananicy-cpp rules
  (the CachyOS kernel stays an optional extra)
- Tuned zram swapping, dirty-page writeback and I/O scheduler (`none` on NVMe)
- thermald and power-profiles-daemon, with a power-mode switch in the battery popup

**Desktop**
- macOS-style window animations (picom): windows zoom open, and **minimize into their own
  top-bar button** with a genie-like motion
- Android-style **app drawer** with instant search over a blurred desktop
- Themed boot splash (Plymouth), login and lock screen, panels and dock
- Top-bar system monitor (CPU, temperature, memory, network) and battery/power-mode popup

**Jinn apps**
- **Jinn Blackboard**: an infinite chalkboard for finger, pen or mouse ([repo](https://github.com/th3n00bc0d3r/jinn-blackboard))
- **Jinn System Monitor**: live stats in the top bar
- **About JinnOS**: system information, credits and links
- **Burn & Shut Down** and the login flame effect

## Repository layout

| Path | What it is |
|---|---|
| `packages/jinnos-release` | os-release, issue, dist macros: identifies the system as JinnOS (replaces `fedora-release`) |
| `packages/jinnos-logos` | JinnOS artwork for the boot loader, installer and menus (replaces `fedora-logos`) |
| `packages/jinnos-about` | The About JinnOS application |
| `packages/jinnos-apps` | App drawer, Jinn Flame, Burn & Shut Down, battery widget |
| `packages/jinnos-desktop` | Default panel/dock layout, picom animations, greeter and boot splash themes, performance settings; `jinnos-backgrounds` wallpaper |
| `packages/jinnos-calamares` | Branded Calamares installer, "Try or Install" welcome, live-session setup |
| `kickstart/jinnos-live.ks` | Live ISO definition |
| `scripts/` | `build-rpms.sh` (packages + local repo), `build-iso.sh` (live ISO in a Fedora 45 container), `deploy-website.sh` |
| `website/` | jinnos.wiki (static HTML + Tailwind CSS) |
| `artwork/` | Logo emblem (SVG) and wordmark |

## Installing

1. Download `JinnOS-45-x86_64.iso` from [Releases](https://github.com/th3n00bc0d3r/jinnos/releases)
   and check it: `sha256sum -c JinnOS-45-x86_64.iso.sha256`
2. Write it to a USB stick (4 GB or more) with Fedora Media Writer, balenaEtcher or
   `sudo dd if=JinnOS-45-x86_64.iso of=/dev/sdX bs=4M status=progress oflag=sync`
3. Boot from the stick (Secure Boot can stay on) and choose **Install JinnOS**.
   The installer asks for your language, keyboard, disk and user name; everything else is set up for you.

Requirements: 64-bit PC with UEFI (legacy BIOS boot is not tested yet), 2 GB RAM (4 GB recommended), 15 GB of disk.

## Building

```bash
sudo dnf install rpm-build rpmdevtools createrepo_c desktop-file-utils systemd-rpm-macros \
                 kf6-rpm-macros libicns-utils fdupes ImageMagick podman
# logos source: generic-logos tree with JinnOS artwork (once)
dnf download --source generic-logos && rpm2cpio generic-logos-*.src.rpm | cpio -idm '*.tar.bz2'
packages/jinnos-logos/make-source.sh generic-logos-18.0.0.tar.bz2
mv jinnos-logos-*.tar.bz2 packages/jinnos-logos/

scripts/build-rpms.sh      # -> build/RPMS, build/repo
scripts/build-iso.sh       # -> build/iso/JinnOS-45-x86_64.iso (+ .sha256)
```

## Roadmap

- [x] Release identity, logos, About app
- [x] `jinnos-desktop` settings package (panels, dock, picom, themes, tweaks)
- [x] Package the Jinn apps (drawer, flame, burn; system monitor and blackboard via their COPRs)
- [x] Live ISO with a branded Calamares installer
- [ ] Package repository (COPR `th3n00bc0d3r/jinnos`) and update channel
- [ ] Optional CachyOS-kernel edition

## Links

- Website: <https://jinnos.wiki> (install guide: <https://jinnos.wiki/guide/>)
- Product page: <https://jinn.systems/jinnos/>
- Creator: <https://www.muhammadbilal.guru>
- Help and community: <https://github.com/th3n00bc0d3r/jinnos/discussions>
- Issues: <https://github.com/th3n00bc0d3r/jinnos/issues>

## License

JinnOS tools and packaging: MIT (see `LICENSE`). `jinnos-logos` packaging is derived from
Fedora's generic-logos (GPL-2.0-only). Every included upstream package keeps its own license.
Fedora is a trademark of Red Hat, Inc.
