# jinn.systems/jinnos/ (page content draft)

Same structure as https://jinn.systems/jinn-panel/. Add a card on /products/ too (bottom of file).

---

**Breadcrumb:** Products / JinnOS
**Eyebrow:** Open source · Linux distribution · Based on Fedora

# A desktop that feels like magic, and stays fast.

JinnOS is a desktop Linux distribution built on Fedora Linux with the Xfce desktop. It pairs a
low-latency scheduler and tuned system settings with smooth animations and a crafted gold-on-black look,
from the boot splash to the shutdown button.

**CTAs:** [Download JinnOS 45](https://github.com/th3n00bc0d3r/jinnos/releases) · [View on GitHub](https://github.com/th3n00bc0d3r/jinnos)

## At a glance

| $0 | Fedora 45 | Xfce |
|---|---|---|
| Free and open source | Solid, up-to-date base | Light and familiar desktop |

## Why JinnOS

- **FAST** · *Tuned from the kernel up.* The scx_lavd scheduler, ananicy-cpp and tuned memory and I/O settings keep the desktop responsive under load.
- **SMOOTH** · *Animations that make sense.* Windows zoom open and minimize into their own top-bar button.
- **CRAFTED** · *One look, everywhere.* Boot splash, login, lock screen, panels and dock share one gold-on-black identity.
- **USEFUL** · *Small apps that do one thing well.* App drawer with instant search, Jinn Blackboard, a top-bar system monitor.
- **FAMILIAR** · *Fedora underneath.* Fedora packages, updates and documentation work as you expect.
- **OPEN** · *Every change is in the open.* Packages and build scripts are on GitHub.

## What you get

**Performance**
- scx_lavd sched-ext scheduler + ananicy-cpp on Fedora's signed kernel (Secure Boot works)
- zram, writeback, NVMe and huge-page tuning; lean services
- Hardware video decode and encode

**Desktop**
- picom animations: zoom open, minimize to the top bar
- Android-style app drawer with search over a blurred desktop
- Themed Plymouth, LightDM greeter and lock screen, panels and dock
- Top-bar system monitor, battery and power-mode popup

**Jinn apps**
- Jinn Blackboard: infinite chalkboard for touch, pen or mouse
- About JinnOS
- Burn & Shut Down, the login flame

## Install

Download the live ISO, write it to a USB stick (Fedora Media Writer, balenaEtcher or `dd`),
boot it, try it, then click **Install to Hard Drive**.

```
sha256sum -c JinnOS-45-x86_64.iso.sha256
```

## Before you install

- **Based on Fedora 45.** Support follows Fedora 45's lifecycle (until December 2027).
- **x86_64 only** for now.
- **Third-party repositories:** The JinnOS, Jinn apps and CachyOS-addons COPRs are enabled. RPM Fusion is not included; add it yourself for extra codecs.
- **Not affiliated with Fedora.** JinnOS is a Fedora Remix, not an official Fedora edition.

## Closing CTA

**Need it on your fleet?** Start a Conversation · GitHub Repository

---

## Products card (for /products/)

- **Category:** Linux Distribution
- **Name:** JinnOS
- **Tag:** GPL/MIT · Desktop OS
- **Description:** A fast, beautiful Xfce desktop built on Fedora Linux, with a low-latency scheduler, smooth animations and a crafted gold-on-black identity.
- — scx_lavd scheduler + ananicy-cpp
- — macOS-style animations, Android-style app drawer
- — Jinn apps built in
- **Buttons:** Product page (/jinnos/) · View on GitHub
