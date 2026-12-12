<p align="center"><img src="artwork/jinnos-wordmark.png" alt="JinnOS" width="560"></p>

<p align="center"><b>A fast, beautiful Xfce desktop built on Fedora Linux.</b><br>
By <a href="https://www.muhammadbilal.guru">Muhammad Bilal</a> · a <a href="https://jinn.systems">Jinn Systems</a> product</p>

---

**JinnOS 45 "Ifrit"** is a desktop Linux distribution based on Fedora Linux 45 with the Xfce
desktop. It ships a performance-tuned kernel and scheduler, smooth window animations, a crafted
gold-on-black look from boot splash to shutdown, and a set of small, fast Jinn apps.

> JinnOS is a Fedora Remix. It is not produced, sponsored or endorsed by the Fedora Project.

## Highlights

**Performance**
- CachyOS kernel (BORE) with the **scx_lavd** sched-ext scheduler and ananicy-cpp rules
- Tuned zram, dirty-page writeback, I/O scheduler (`none` on NVMe) and transparent huge pages
- Lean service set (no ModemManager, ABRT, PackageKit background updates, …)
- Hardware video decode and encode (Intel media driver from RPM Fusion)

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
| `artwork/` | Logo emblem (SVG) and wordmark |

More packages (desktop settings, themes, Jinn apps) and the live ISO build are being added;
see the roadmap below.

## Building the packages

```bash
sudo dnf install rpm-build kf6-rpm-macros libicns-utils fdupes desktop-file-utils ImageMagick
# logos source: generic-logos tree with JinnOS artwork
dnf download --source generic-logos && rpm2cpio generic-logos-*.src.rpm | cpio -idm '*.tar.bz2'
packages/jinnos-logos/make-source.sh generic-logos-18.0.0.tar.bz2
for p in jinnos-release jinnos-logos jinnos-about; do
  rpmbuild -bb --define "_topdir $PWD/build" --define "_sourcedir $PWD/packages/$p" packages/$p/$p.spec
done
```

Switch an existing Fedora 45 Xfce system to JinnOS branding:

```bash
sudo dnf swap fedora-logos ./build/RPMS/noarch/jinnos-logos-*.rpm
sudo dnf swap fedora-release-common ./build/RPMS/noarch/jinnos-release-*.rpm   # see docs
```

## Roadmap

- [x] Release identity, logos, About app
- [ ] `jinnos-desktop` settings package (panels, dock, picom, themes, tweaks)
- [ ] Package the Jinn apps (drawer, flame, burn, system monitor)
- [ ] Live ISO with installer (kickstart + `livemedia-creator`/Kiwi)
- [ ] Package repository (COPR) and update channel

## Links

- Website: <https://jinn.systems/jinnos/>
- Creator: <https://www.muhammadbilal.guru>
- Issues: <https://github.com/th3n00bc0d3r/jinnos/issues>

## License

JinnOS tools and packaging: MIT (see `LICENSE`). `jinnos-logos` packaging is derived from
Fedora's generic-logos (GPL-2.0-only). Every included upstream package keeps its own license.
Fedora is a trademark of Red Hat, Inc.
