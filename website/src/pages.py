#!/usr/bin/env python3
"""Build the generated pages of jinnos.wiki and keep the shared header and footer in step.

Run from anywhere: python3 website/src/pages.py
Writes download/, news/ (+ feed.xml), releases/, packages/, community/, about/,
sitemap.xml and robots.txt, and replaces <header> and <footer> in every page.
The package list comes from website/packages/<version>.txt (name, version, arch, summary).
"""
import html
import json
import re
from datetime import date, datetime, timezone
from pathlib import Path

SITE = "https://jinnos.wiki"
ROOT = Path(__file__).resolve().parent.parent
GH = "https://github.com/th3n00bc0d3r/jinnos"
DISCUSS = GH + "/discussions"
ISSUES = GH + "/issues"
COPR = "https://copr.fedorainfracloud.org/coprs/th3n00bc0d3r/jinnos/"
KEY_FPR = "A2D3 A18E 67D0 17DD E1B8  86D7 6070 0360 111E 330C"

RELEASES = [
    # version, codename, base, released, supported-until text, status (newest first)
    dict(version="45.1", codename="Ifrit", base="Fedora Linux 45", released="2026-12-19",
         support="About four weeks after Fedora 47 is released (expected late 2027)",
         status="Current", iso_mb="1.98 GiB",
         kernel="7.3.9", xfce="4.20.4", firefox="162.0", systemd="262.2", mesa="26.3.2",
         pipewire="1.6.12", glibc="2.44", python="3.15.3", calamares="3.3.14", scx="1.1.5",
         news="jinnos-45-1-released"),
    dict(version="45", codename="Ifrit", base="Fedora Linux 45", released="2026-12-12",
         support="About four weeks after Fedora 47 is released (expected late 2027)",
         status="Replaced by 45.1", iso_mb="1.92 GiB", news="jinnos-45-released",
         kernel="7.2.11", xfce="4.20.4", firefox="158.0.1", systemd="262", mesa="26.2.3",
         pipewire="1.6.9", glibc="2.44", python="3.15.0", calamares="3.3.14", scx="1.1.5"),
]
CUR = RELEASES[0]
R45 = next(r for r in RELEASES if r["version"] == "45")
ISO = f"JinnOS-{CUR['version']}-x86_64.iso"
DL = f"{GH}/releases/download/v{CUR['version']}/"

NEWS = [
    dict(slug="jinnos-45-1-released", date="2026-12-19",
         title='JinnOS 45.1 released',
         summary="The first update to JinnOS 45: new notifications, drag windows to another workspace, Nemo as the "
                 "file manager, a darker theme, open graphics drivers for AMD, NVIDIA and Intel, and many fixes."),
    dict(slug="jinnos-45-released", date="2026-12-12",
         title='JinnOS 45 "Ifrit" released',
         summary="The first stable release of JinnOS: a fast, good-looking Xfce desktop built on Fedora Linux 45, "
                 "with the scx_lavd scheduler, window animations, an app drawer and a branded installer."),
]

LINK = "text-gold-bright underline decoration-gold/40 underline-offset-4 hover:decoration-gold-bright"
CODE = "rounded bg-coal px-1.5 font-mono text-sm text-gold-pale"

NAV = [("/#features", "Features", "home"), ("/download/", "Download", "download"), ("/guide/", "Guide", "guide"),
       ("/news/", "News", "news"), ("/community/", "Community", "community"), ("/about/", "About", "about")]


def header(active):
    links = "\n".join(
        f'      <a href="{h}" class="{"text-gold-bright" if k == active else "hover:text-gold-bright"}"'
        f'{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for h, t, k in NAV)
    mobile = " ".join(
        f'<a href="{h}" class="shrink-0 {"text-gold-bright" if k == active else "hover:text-gold-bright"}">{t}</a>'
        for h, t, k in NAV)
    return f'''<header class="fixed inset-x-0 top-0 z-40 border-b border-gold/15 bg-ink/80 backdrop-blur-md">
  <nav class="mx-auto flex h-16 max-w-7xl items-center justify-between px-5" aria-label="Main">
    <a href="/" class="flex items-center gap-2.5">
      <img src="/assets/img/logo.png" alt="" width="32" height="32" class="size-8">
      <span class="font-display text-xl font-bold tracking-wider text-gold-pale">JinnOS</span>
    </a>
    <div class="hidden items-center gap-7 text-sm font-medium text-parchment/80 md:flex">
{links}
      <a href="{GH}" class="hover:text-gold-bright">GitHub</a>
    </div>
    <a href="/download/" class="btn-gold !px-4 !py-2 text-sm">Download</a>
  </nav>
  <div class="flex gap-5 overflow-x-auto border-t border-gold/10 px-5 py-2 text-sm text-parchment/80 md:hidden">{mobile}</div>
</header>'''


FOOTER = f'''<footer class="border-t border-gold/15 bg-night">
  <div class="mx-auto grid max-w-7xl gap-8 px-5 py-12 sm:grid-cols-2 lg:grid-cols-4">
    <div>
      <a href="/" class="flex items-center gap-2.5"><img src="/assets/img/logo.png" alt="" width="28" height="28" class="size-7"><span class="font-display text-lg font-bold text-gold-pale">JinnOS</span></a>
      <p class="mt-3 text-sm text-dust">By <a href="https://www.muhammadbilal.guru" class="text-gold-bright hover:underline">Muhammad Bilal</a> · a <a href="https://jinn.systems" class="text-gold-bright hover:underline">Jinn Systems</a> product</p>
    </div>
    <nav aria-label="Project" class="grid content-start gap-2 text-sm text-parchment/75">
      <p class="eyebrow">Project</p>
      <a href="/download/" class="hover:text-gold-bright">Download</a>
      <a href="/releases/" class="hover:text-gold-bright">Releases and support</a>
      <a href="/packages/" class="hover:text-gold-bright">Package lists</a>
      <a href="/news/" class="hover:text-gold-bright">News</a>
      <a href="/about/" class="hover:text-gold-bright">About</a>
    </nav>
    <nav aria-label="Help" class="grid content-start gap-2 text-sm text-parchment/75">
      <p class="eyebrow">Help</p>
      <a href="/guide/" class="hover:text-gold-bright">Install and user guide</a>
      <a href="/community/" class="hover:text-gold-bright">Community</a>
      <a href="{DISCUSS}" class="hover:text-gold-bright">Forum (GitHub Discussions)</a>
      <a href="{ISSUES}" class="hover:text-gold-bright">Report a bug</a>
      <a href="{GH}" class="hover:text-gold-bright">Source code</a>
      <a href="/news/feed.xml" class="hover:text-gold-bright">News feed (RSS)</a>
    </nav>
    <p class="text-xs leading-relaxed text-dust/80">JinnOS is a Fedora Remix. It is not produced, sponsored or endorsed by the Fedora Project. Fedora is a trademark of Red Hat, Inc. Linux is a registered trademark of Linus Torvalds.</p>
  </div>
</footer>'''


def head(title, desc, path, og_type="website", extra=""):
    css = re.search(r'href="/assets/site\.css\?v=([^"]+)"', (ROOT / "index.html").read_text()).group(1)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{SITE}{path}">
  <meta name="theme-color" content="#070502">
  <meta property="og:type" content="{og_type}">
  <meta property="og:url" content="{SITE}{path}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{SITE}/assets/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="alternate" type="application/rss+xml" title="JinnOS news" href="/news/feed.xml">
  <link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/site.css?v={css}">{extra}
</head>
<body>

<a href="#main" class="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 btn-gold">Skip to content</a>
'''


def page(path, active, title, desc, eyebrow, h1, lead, body, og_type="website", extra=""):
    out = head(title, desc, path, og_type, extra) + header(active) + f'''

<main id="main" class="mx-auto max-w-5xl px-5 pt-32 pb-24">
  <p class="eyebrow">{eyebrow}</p>
  <h1 class="mt-3 font-display text-4xl font-bold text-gold-pale sm:text-5xl">{h1}</h1>
  <p class="mt-5 max-w-3xl text-lg text-parchment/80">{lead}</p>
{body}
</main>

{FOOTER}
</body>
</html>
'''
    f = ROOT / path.strip("/") / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out)


def pretty_date(d):
    return datetime.strptime(d, "%Y-%m-%d").strftime("%-d %B %Y")


def pre(cmd):
    return f'<pre class="mt-3 overflow-x-auto rounded-xl border border-gold/15 bg-night p-4 font-mono text-sm text-gold-pale"><code>{html.escape(cmd)}</code></pre>'


# ---------------------------------------------------------------- download
def build_download():
    r = CUR
    versions = "".join(
        f'<tr class="border-t border-gold/10"><td class="py-2 pr-4 text-parchment">{n}</td><td class="py-2 font-mono text-gold-pale">{v}</td></tr>'
        for n, v in [("Linux kernel (Fedora, Secure Boot-signed)", r["kernel"]), ("Xfce", r["xfce"]),
                     ("Firefox", r["firefox"]), ("systemd", r["systemd"]), ("Mesa", r["mesa"]),
                     ("PipeWire", r["pipewire"]), ("glibc", r["glibc"]), ("Python", r["python"]),
                     ("Calamares installer", r["calamares"]), ("scx-scheds (scx_lavd)", r["scx"])])
    body = f'''
  <section class="card mt-12 p-8 sm:p-10">
    <div class="flex flex-wrap items-baseline justify-between gap-4">
      <h2 class="font-display text-2xl font-bold text-gold-pale">JinnOS {r["version"]} “{r["codename"]}”</h2>
      <p class="text-sm text-dust">Released {pretty_date(r["released"])} · based on {r["base"]} · x86_64 · {r["iso_mb"]}</p>
    </div>
    <div class="mt-8 grid gap-4 sm:grid-cols-[1.4fr_1fr]">
      <a href="{DL}{ISO}" class="btn-gold justify-center text-base">Download {ISO}</a>
      <a href="/guide/" class="btn-ghost justify-center">How to install</a>
    </div>
    <ul class="mt-6 grid gap-2 text-sm sm:grid-cols-3">
      <li><a class="{LINK}" href="{DL}{ISO}.sha256">SHA-256 checksum</a></li>
      <li><a class="{LINK}" href="{DL}{ISO}.asc">GPG signature</a></li>
      <li><a class="{LINK}" href="/jinnos-release-key.asc">Release signing key</a></li>
      <li><a class="{LINK}" href="/news/{r["news"]}/">Release announcement</a></li>
      <li><a class="{LINK}" href="/packages/{r["version"]}/">Full package list</a></li>
      <li><a class="{LINK}" href="{GH}/releases">All releases on GitHub</a></li>
    </ul>
    <p class="mt-6 text-sm text-dust">The ISO is a live image: start it from a USB stick to try JinnOS without changing your computer, then install from the desktop. Downloads are served by GitHub Releases.</p>
  </section>

  <div class="mt-12 grid gap-8 md:grid-cols-2">
    <section class="card p-8">
      <h2 class="font-display text-xl font-bold text-gold-pale">System requirements</h2>
      <ul class="mt-4 list-disc space-y-2 pl-5 text-parchment/80">
        <li>64-bit (x86_64) PC or laptop with UEFI firmware. Legacy BIOS boot is not tested yet.</li>
        <li>2 GB of RAM; 4 GB or more recommended.</li>
        <li>15 GB of free disk space.</li>
        <li>A USB stick of 4 GB or more.</li>
        <li>Secure Boot can stay on.</li>
      </ul>
    </section>
    <section class="card p-8">
      <h2 class="font-display text-xl font-bold text-gold-pale">What's inside</h2>
      <table class="mt-4 w-full text-sm"><tbody>{versions}</tbody></table>
    </section>
  </div>

  <section class="mt-12">
    <h2 class="font-display text-2xl font-bold text-gold-pale">Check your download</h2>
    <p class="mt-3 text-parchment/80">Put the ISO, the checksum file and the signature in one folder. The checksum shows the file arrived complete:</p>
    {pre(f"sha256sum -c {ISO}.sha256")}
    <p class="mt-3 text-parchment/80">It should print <code class="{CODE}">{ISO}: OK</code>. The signature shows the file really comes from JinnOS:</p>
    {pre(f"curl -sO {SITE}/jinnos-release-key.asc\ngpg --import jinnos-release-key.asc\ngpg --verify {ISO}.asc {ISO}")}
    <p class="mt-3 text-parchment/80">Look for <code class="{CODE}">Good signature from "JinnOS Release Signing Key"</code>. The key's fingerprint is:</p>
    {pre(KEY_FPR)}
    <p class="mt-3 text-sm text-dust">On Windows, run <code class="{CODE}">certutil -hashfile {ISO} SHA256</code> in PowerShell and compare the result with the checksum file.</p>
  </section>

  <section class="mt-12">
    <h2 class="font-display text-2xl font-bold text-gold-pale">Build it yourself</h2>
    <p class="mt-3 text-parchment/80">Everything that makes JinnOS, the packages, the kickstart and the build scripts, is <a class="{LINK}" href="{GH}">on GitHub</a>. The JinnOS packages are built in public on <a class="{LINK}" href="{COPR}">Fedora COPR</a>, and the ISO builds with one command on any Fedora machine with Podman:</p>
    {pre("git clone " + GH + ".git && cd jinnos\nscripts/build-iso.sh")}
  </section>'''
    page("/download/", "download", f"Download JinnOS {r['version']}",
         f"Download the JinnOS {r['version']} live ISO for 64-bit PCs, with checksum, GPG signature, system requirements and package versions.",
         "Download", f"Download JinnOS {r['version']}",
         "Free to download, use and share. One live ISO for 64-bit PCs: try it from a USB stick, then install in about five minutes.", body)


# ---------------------------------------------------------------- releases
def build_releases():
    rows = "".join(f'''<tr class="border-t border-gold/10">
          <td class="py-3 pr-4 font-semibold text-gold-pale">JinnOS {r["version"]}</td><td class="py-3 pr-4">{r["codename"]}</td>
          <td class="py-3 pr-4">{r["base"]}</td><td class="py-3 pr-4">{pretty_date(r["released"])}</td>
          <td class="py-3 pr-4">{r["support"]}</td>
          <td class="py-3"><span class="rounded-full border border-gold/40 px-2.5 py-0.5 text-xs text-gold-bright">{r["status"]}</span></td></tr>'''
                   for r in RELEASES)
    body = f'''
  <section class="mt-12 overflow-x-auto">
    <table class="w-full min-w-[46rem] text-left text-sm text-parchment/80">
      <thead class="text-xs uppercase tracking-wider text-dust"><tr><th class="pb-3">Version</th><th class="pb-3">Codename</th><th class="pb-3">Based on</th><th class="pb-3">Released</th><th class="pb-3">Updates until</th><th class="pb-3">Status</th></tr></thead>
      <tbody>{rows}
        <tr class="border-t border-gold/10 text-dust"><td class="py-3 pr-4 font-semibold">JinnOS 46</td><td class="py-3 pr-4">to be announced</td><td class="py-3 pr-4">Fedora Linux 46</td><td class="py-3 pr-4">After Fedora 46</td><td class="py-3 pr-4">About four weeks after Fedora 48</td><td class="py-3"><span class="rounded-full border border-dust/40 px-2.5 py-0.5 text-xs">Planned</span></td></tr>
      </tbody>
    </table>
  </section>

  <section class="prose-jinn mt-12 max-w-3xl">
    <h2>How releases work</h2>
    <p>JinnOS follows Fedora Linux. A new JinnOS version comes out after each Fedora release, about every six months, and carries the same number: JinnOS 45 is built on Fedora Linux 45.</p>
    <p>Between those, point releases such as JinnOS 45.1 bring a fresh ISO with the latest fixes and features. If JinnOS is already installed, you don't need it: the same changes arrive with the normal software updates.</p>
    <p>Each version gets updates for as long as Fedora supports its base, about 13 months. That gives you a few months to move to the next version.</p>
    <h2>Updates between versions</h2>
    <p>You don't need to reinstall to stay current. Security fixes and new package versions arrive every week from Fedora, and JinnOS's own packages come from the <a href="{COPR}">JinnOS COPR repository</a>, which is turned on out of the box. Update in a terminal:</p>
    <pre><code>sudo dnf upgrade</code></pre>
    <h2>Moving to a new version</h2>
    <p>When a new version comes out, its announcement in <a href="/news/">News</a> explains how to upgrade to it.</p>
    <p>Follow new releases with the <a href="/news/feed.xml">news feed</a> or by watching releases on <a href="{GH}">GitHub</a>.</p>
  </section>'''
    page("/releases/", "", "JinnOS releases and support",
         "JinnOS versions, release dates, base Fedora versions and how long each one gets updates.",
         "Releases", "Releases and support",
         "Every JinnOS version, what it is built on and how long it gets updates.", body)


# ---------------------------------------------------------------- packages
def build_packages():
    vers = []
    for r in RELEASES:
        src = ROOT / "packages" / f"{r['version']}.txt"
        rows = [l.split("\t") for l in src.read_text().splitlines() if l.strip()]
        vers.append((r, len(rows)))
        trs = "\n".join(
            f'<tr class="border-t border-gold/10"><td class="py-1.5 pr-4 font-mono text-gold-pale">{html.escape(n)}</td>'
            f'<td class="py-1.5 pr-4 font-mono">{html.escape(v)}</td><td class="py-1.5 pr-4 text-dust">{a}</td>'
            f'<td class="py-1.5">{html.escape(s)}</td></tr>' for n, v, a, s in rows)
        body = f'''
  <div class="mt-10 flex flex-wrap items-center gap-4">
    <label class="sr-only" for="q">Search packages</label>
    <input id="q" type="search" placeholder="Search {len(rows)} packages…" autocomplete="off" class="w-full max-w-md rounded-full border border-gold/30 bg-night px-5 py-2.5 text-parchment placeholder:text-dust focus:border-gold focus:outline-none">
    <span id="count" class="text-sm text-dust">{len(rows)} packages</span>
    <a href="/packages/{r["version"]}.txt" class="{LINK} text-sm">Plain text list</a>
  </div>
  <div class="mt-6 overflow-x-auto">
    <table class="w-full min-w-[44rem] text-left text-sm text-parchment/80">
      <thead class="text-xs uppercase tracking-wider text-dust"><tr><th class="pb-3">Package</th><th class="pb-3">Version</th><th class="pb-3">Arch</th><th class="pb-3">Summary</th></tr></thead>
      <tbody id="pk">
{trs}
      </tbody>
    </table>
  </div>
  <script>
    const q = document.getElementById('q'), rows = [...document.querySelectorAll('#pk tr')], c = document.getElementById('count');
    q.addEventListener('input', () => {{
      const t = q.value.trim().toLowerCase(); let n = 0;
      rows.forEach(r => {{ const on = !t || r.textContent.toLowerCase().includes(t); r.hidden = !on; n += on; }});
      c.textContent = n + ' packages';
    }});
  </script>'''
        page(f"/packages/{r['version']}/", "", f"JinnOS {r['version']} package list",
             f"Every package on the JinnOS {r['version']} live ISO, with versions: {len(rows)} packages.",
             "Packages", f"JinnOS {r['version']} packages",
             f"Every package on the JinnOS {r['version']} live ISO, as installed by the installer. "
             f"Updates arrive from Fedora and the JinnOS COPR, so an up-to-date system will show newer versions.", body)
    items = "".join(f'<li><a class="{LINK}" href="/packages/{r["version"]}/">JinnOS {r["version"]} “{r["codename"]}”</a> <span class="text-dust">· {n} packages · <a class="{LINK}" href="/packages/{r["version"]}.txt">text</a></span></li>' for r, n in vers)
    body = f'''
  <ul class="mt-10 space-y-3 text-lg">{items}</ul>
  <section class="prose-jinn mt-12 max-w-3xl">
    <h2>Packages made for JinnOS</h2>
    <p>These come from the <a href="{COPR}">JinnOS COPR repository</a>; everything else is Fedora's own.</p>
    <ul>
      <li><code>jinnos-release</code>: the JinnOS name, version and update repositories</li>
      <li><code>jinnos-logos</code>, <code>jinnos-backgrounds</code>: artwork, boot splash and wallpapers</li>
      <li><code>jinnos-desktop</code>: the theme, top bar, dock, window animations and performance settings</li>
      <li><code>jinnos-apps</code>: App Drawer, Keep Awake, Jinn Flame, Burn &amp; Shut Down and the power popup</li>
      <li><code>jinnos-about</code>: About JinnOS</li>
      <li><code>jinnos-calamares</code>: the installer's branding and settings</li>
      <li><code>jinn-blackboard</code>, <code>jinn-system-monitor</code>: from their own repositories</li>
    </ul>
    <p>On an installed system, list everything with <code>rpm -qa | sort</code>.</p>
  </section>'''
    page("/packages/", "", "JinnOS package lists",
         "Package lists for each JinnOS release, and the packages made for JinnOS.",
         "Packages", "Package lists", "What each JinnOS release ships, package by package.", body)


# ---------------------------------------------------------------- community
def build_community():
    def card(title, text, href, cta):
        return f'''<a href="{href}" class="card group block p-8 transition hover:border-gold/50">
      <h2 class="font-display text-xl font-bold text-gold-pale">{title}</h2>
      <p class="mt-3 text-parchment/75">{text}</p>
      <p class="mt-5 text-sm font-semibold text-gold-bright">{cta} →</p></a>'''
    cards = "\n    ".join([
        card("Ask a question", "The JinnOS Community forum, on GitHub Discussions. Ask for help, share a tip or show your desktop.", DISCUSS, "Open the forum"),
        card("Read the guide", "Installing, dual boot with Windows, updates, codecs, NVIDIA and fixes for common problems, with screenshots.", "/guide/", "Open the guide"),
        card("Report a bug", "Something broken or confusing? Open an issue, and say what you did, what happened and what you expected.", ISSUES + "/new", "Report a bug"),
        card("Suggest an idea", "Want a feature or an app? Post it in the Ideas category so others can add their voice.", DISCUSS + "/categories/ideas", "Share an idea"),
    ])
    body = f'''
  <div class="mt-12 grid gap-6 sm:grid-cols-2">
    {cards}
  </div>

  <section class="prose-jinn mt-14 max-w-3xl">
    <h2>A good bug report</h2>
    <p>Include the output of these commands, run in a terminal:</p>
    <pre><code>cat /etc/os-release | head -3
uname -r
journalctl -b -p err --no-pager | tail -40</code></pre>
    <p>For a problem with graphics, Wi-Fi or sound, add <code>lspci -nnk</code> as well. Remove anything private, such as network names, before posting.</p>
    <p>Problems with Fedora packages that aren't specific to JinnOS can also go to <a href="https://bugzilla.redhat.com/">Fedora's bug tracker</a>; if you're unsure, report it to JinnOS first.</p>

    <h2>Help make JinnOS</h2>
    <ul>
      <li><strong>Test</strong> the ISO on your hardware and tell us what works and what doesn't.</li>
      <li><strong>Code and artwork</strong>: pull requests are welcome on <a href="{GH}">GitHub</a>. The README explains how to build the packages and the ISO.</li>
      <li><strong>Write</strong>: improve the guide or answer questions in the forum.</li>
      <li><strong>Spread the word</strong>: a star on GitHub, a post or a review helps others find JinnOS.</li>
    </ul>

    <h2>Stay up to date</h2>
    <ul>
      <li><a href="/news/">News</a>, also as an <a href="/news/feed.xml">RSS feed</a>.</li>
      <li>On GitHub, choose <em>Watch → Custom → Releases</em> on the <a href="{GH}">JinnOS repository</a> to get an e-mail for each release.</li>
    </ul>

    <h2>Be kind</h2>
    <p>Everyone was new once. Be patient and respectful, assume good intent and keep discussion on topic. Abuse, harassment and spam are removed.</p>
  </section>'''
    page("/community/", "community", "JinnOS community and support",
         "Get help with JinnOS, report bugs, suggest ideas and take part: forum, guide, bug tracker and how to contribute.",
         "Community", "Community and support",
         "Get help, report problems and help shape JinnOS.", body)


# ---------------------------------------------------------------- about
def build_about():
    body = f'''
  <section class="prose-jinn mt-12 max-w-3xl">
    <h2>What JinnOS is</h2>
    <p>JinnOS is a desktop Linux distribution for 64-bit PCs. It is a Fedora Remix: it takes Fedora Linux, one of the most solid and up-to-date distributions, and adds the lightweight Xfce desktop, performance tuning and a complete visual identity, so that a fresh install is fast, good-looking and ready to use.</p>

    <h2>Goals</h2>
    <ul>
      <li><strong>Fast on any PC.</strong> A light desktop plus the scx_lavd scheduler, ananicy-cpp and tuned memory and disk settings keep the desktop responsive while the computer is busy, on new and older hardware alike.</li>
      <li><strong>Beautiful by default.</strong> One gold-on-black look from the boot splash and installer to the login, the desktop and the shutdown, with smooth window animations.</li>
      <li><strong>Easy for newcomers.</strong> Try it from a USB stick, install in about five minutes, and find apps with a phone-style app drawer.</li>
      <li><strong>Close to Fedora.</strong> Fedora's packages, signed kernel, security updates and documentation all apply. JinnOS adds to Fedora and doesn't replace it.</li>
      <li><strong>Open.</strong> Every package, setting and build script is public, and anyone can rebuild the ISO.</li>
    </ul>

    <h2>How it's built</h2>
    <p>JinnOS is a set of RPM packages (artwork, desktop settings, the Jinn apps and the installer branding), built in public on <a href="{COPR}">Fedora COPR</a>, and a kickstart file that turns Fedora's repositories plus those packages into a live ISO with <code>livemedia-creator</code>. The installer is Calamares. See the <a href="{GH}">source on GitHub</a>.</p>

    <h2>Who makes it</h2>
    <p>JinnOS is made by <a href="https://www.muhammadbilal.guru">Muhammad Bilal</a> and published by <a href="https://jinn.systems">Jinn Systems</a>, which also makes the Jinn Panel hosting control panel, Jinn Blackboard and Jinn System Monitor. The project started in 2026, and its first stable release, JinnOS 45 “Ifrit”, came out on {pretty_date(CUR["released"])}.</p>

    <h2>Roadmap</h2>
    <ul>
      <li>A new JinnOS version after each Fedora release, starting with JinnOS 46. See <a href="/releases/">releases and support</a>.</li>
      <li>Themed notifications and a themed boot menu.</li>
      <li>Tested legacy BIOS boot.</li>
      <li>More Jinn apps, chosen with the <a href="{DISCUSS}">community</a>.</li>
    </ul>

    <h2>Name and trademarks</h2>
    <p>A jinn is a spirit of Arabian folklore, best known as the genie of the lamp, hence the lamp in Keep Awake. The first release is named Ifrit, after one of the mightiest kinds of jinn.</p>
    <p>JinnOS is a Fedora Remix. It is not produced, sponsored or endorsed by the Fedora Project, and it uses its own name and artwork, not Fedora's logos. Fedora is a trademark of Red Hat, Inc. Linux is a registered trademark of Linus Torvalds.</p>

    <h2>License</h2>
    <p>JinnOS's own tools and packaging are under the MIT license; the <code>jinnos-logos</code> packaging comes from Fedora's generic-logos and stays GPL-2.0-only. Every program in JinnOS keeps its own license. See the <a href="{GH}">repository</a>.</p>
  </section>'''
    page("/about/", "about", "About JinnOS",
         "What JinnOS is, its goals, how it is built, who makes it and the roadmap.",
         "About", "About JinnOS",
         "A fast, beautiful Xfce desktop on Fedora Linux, made in the open.", body)


# ---------------------------------------------------------------- news + feed
def build_news():
    post_body = {
        "jinnos-45-1-released": f'''
    <p>JinnOS 45.1, the first update to JinnOS 45 “Ifrit”, is available to <a href="/download/">download</a>. If JinnOS 45 is already installed, the same changes arrive with the normal software updates.</p>
    <h2>What's new</h2>
    <ul>
      <li><strong>New notifications</strong>: gold-on-black cards in the bottom-right corner with a close button, the app's icon, action buttons and a progress bar for volume and brightness. They slide in, stack upwards and wait while the mouse is over them.</li>
      <li><strong>Drag windows to another workspace</strong>: drop a window on a workspace box in the top bar. The boxes are now outlined in gold and the current one is filled.</li>
      <li><strong>Nemo</strong> is the file manager, with a gold-on-black skin, and folders open in it from the dock, the desktop, Super+E and browsers.</li>
      <li><strong>A darker look</strong>: a dark JinnOS theme for all apps, gold-on-black window frames in three sizes and gold folder icons.</li>
      <li><strong>Graphics drivers</strong>: the open drivers for AMD and Radeon (amdgpu, radeon, Mesa {CUR["mesa"]}, Vulkan, video acceleration), NVIDIA (nouveau) and Intel are now part of the image.</li>
      <li><strong>Minimize</strong> fades the window into its top-bar button, and the <strong>app drawer</strong> opens in about 80 ms instead of a second.</li>
    </ul>
    <h2>Fixes</h2>
    <ul>
      <li>The ISO includes every Fedora update up to 19 December. The 45 ISO had Fedora 45's release-day packages, although installed systems updated as usual.</li>
      <li>Pressing the power button to wake a laptop no longer sends it straight back to sleep at the lock screen.</li>
      <li>Apps start faster: the scx_lavd scheduler no longer parks CPU cores in Performance mode.</li>
      <li>Apps follow the dark theme, folders no longer open in the file search tool, and the battery widget uses far less CPU.</li>
    </ul>
    <h2>Removed</h2>
    <ul>
      <li>Thunar's add-ons and Xfce's notification daemon, replaced by Nemo and the new notifications (which don't keep a history yet).</li>
    </ul>
    <h2>Download or update</h2>
    <p>The live ISO is {CUR["iso_mb"]} for 64-bit PCs with UEFI, with Linux {CUR["kernel"]}, Xfce {CUR["xfce"]} and Firefox {CUR["firefox"]}; see the <a href="/packages/45.1/">full package list</a>. On an installed system, run <code>sudo dnf upgrade --refresh</code> and log out and back in. New default settings (theme, top bar, Nemo) only apply to new user accounts.</p>
    <p>Proprietary NVIDIA drivers and extra codecs still need RPM Fusion; a driver installer is planned. Questions and feedback are welcome in the <a href="{DISCUSS}">community forum</a>, and bugs in the <a href="{ISSUES}">issue tracker</a>.</p>''',
        "jinnos-45-released": f'''
    <p>JinnOS 45 “Ifrit”, the first stable release of JinnOS, is available to <a href="/download/">download</a>.</p>
    <p>JinnOS is a desktop Linux distribution built on Fedora Linux 45 with the Xfce desktop. It aims to be fast on any PC, good-looking from the first boot and easy to install.</p>
    <figure><img src="/assets/shots/desktop.webp" width="1920" height="1080" alt="The JinnOS 45 desktop: top bar, gold wordmark and dock."></figure>
    <h2>What's in JinnOS 45</h2>
    <ul>
      <li><strong>Fedora Linux 45</strong> with Fedora's Secure Boot-signed kernel {R45["kernel"]}, so Secure Boot can stay on.</li>
      <li><strong>Xfce {R45["xfce"]}</strong> with a gold-on-black theme across the boot splash, login, lock screen, top bar and dock.</li>
      <li><strong>Window animations</strong> with picom: windows zoom open and shrink into their button in the top bar.</li>
      <li><strong>App drawer</strong>: every app over a blurred desktop, with instant search.</li>
      <li><strong>Performance</strong>: the scx_lavd scheduler ({R45["scx"]}), ananicy-cpp, zram swap and tuned memory, writeback and NVMe settings.</li>
      <li><strong>Jinn apps</strong>: Keep Awake (one click keeps the computer from sleeping, dimming or locking), Jinn Blackboard, Jinn System Monitor in the top bar, Jinn Flame, Burn &amp; Shut Down and About JinnOS.</li>
      <li><strong>Installer</strong>: Calamares with JinnOS branding. Erase the disk, install alongside Windows or partition by hand, with optional disk encryption. It takes about five minutes.</li>
      <li><strong>Updates</strong> from Fedora plus the JinnOS COPR, turned on out of the box.</li>
      <li>Firefox {R45["firefox"]}, PipeWire {R45["pipewire"]}, Mesa {R45["mesa"]} and systemd {R45["systemd"]}. See the <a href="/packages/45/">full package list</a>.</li>
    </ul>
    <h2>Download</h2>
    <p>The live ISO is {R45["iso_mb"]} for 64-bit PCs with UEFI. Write it to a USB stick, start from it to try JinnOS, and install from the desktop. The <a href="/download/">download page</a> has the checksum, the GPG signature and the system requirements, and the <a href="/guide/">guide</a> walks through every step with screenshots.</p>
    <h2>Known issues</h2>
    <ul>
      <li>Legacy BIOS boot isn't tested yet; use UEFI.</li>
      <li>Notifications still use Xfce's light default style; a themed version is planned (done in <a href="/news/jinnos-45-1-released/">45.1</a>).</li>
      <li>RPM Fusion isn't included. See the guide for extra codecs and NVIDIA drivers.</li>
    </ul>
    <p>Questions and feedback are welcome in the <a href="{DISCUSS}">community forum</a>, and bugs in the <a href="{ISSUES}">issue tracker</a>.</p>''',
    }
    items = []
    for n in NEWS:
        p = f"/news/{n['slug']}/"
        ld = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle", "headline": n["title"],
                         "datePublished": n["date"], "image": SITE + "/assets/shots/desktop.webp",
                         "author": {"@type": "Person", "name": "Muhammad Bilal", "url": "https://www.muhammadbilal.guru"},
                         "publisher": {"@type": "Organization", "name": "JinnOS", "url": SITE}})
        body = f'''
  <article class="prose-jinn mt-10 max-w-3xl">{post_body[n["slug"]]}
  </article>
  <p class="mt-12"><a class="{LINK}" href="/news/">← All news</a></p>'''
        page(p, "news", n["title"], n["summary"], "News · " + pretty_date(n["date"]), html.escape(n["title"]).replace("&quot;", "“", 1).replace("&quot;", "”", 1),
             f'<time datetime="{n["date"]}">{pretty_date(n["date"])}</time> · Muhammad Bilal', body, og_type="article",
             extra=f'\n  <script type="application/ld+json">{ld}</script>')
        items.append(f'''<li class="card p-8"><p class="text-sm text-dust"><time datetime="{n["date"]}">{pretty_date(n["date"])}</time></p>
      <h2 class="mt-2 font-display text-2xl font-bold text-gold-pale"><a href="{p}" class="hover:text-gold-bright">{html.escape(n["title"])}</a></h2>
      <p class="mt-3 text-parchment/75">{html.escape(n["summary"])}</p>
      <p class="mt-4"><a class="{LINK} text-sm" href="{p}">Read more</a></p></li>''')
    page("/news/", "news", "JinnOS news", "Release announcements and news from the JinnOS project.",
         "News", "News", f'Release announcements and project news. Follow with the <a class="{LINK}" href="/news/feed.xml">RSS feed</a>.',
         '\n  <ul class="mt-10 space-y-6">\n    ' + "\n    ".join(items) + "\n  </ul>")
    # RSS 2.0
    def rfc822(d):
        return datetime.strptime(d, "%Y-%m-%d").replace(hour=12, tzinfo=timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    entries = "".join(f'''
    <item>
      <title>{html.escape(n["title"])}</title>
      <link>{SITE}/news/{n["slug"]}/</link>
      <guid isPermaLink="true">{SITE}/news/{n["slug"]}/</guid>
      <pubDate>{rfc822(n["date"])}</pubDate>
      <description>{html.escape(n["summary"])}</description>
    </item>''' for n in NEWS)
    (ROOT / "news" / "feed.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>JinnOS news</title>
    <link>{SITE}/news/</link>
    <atom:link href="{SITE}/news/feed.xml" rel="self" type="application/rss+xml"/>
    <description>Release announcements and news from the JinnOS project.</description>
    <language>en</language>
    <lastBuildDate>{rfc822(NEWS[0]["date"])}</lastBuildDate>{entries}
  </channel>
</rss>
''')


# ---------------------------------------------------------------- shared parts, sitemap
def sync_shared():
    for f, active in [(ROOT / "index.html", "home"), (ROOT / "guide" / "index.html", "guide")]:
        s = f.read_text()
        s = re.sub(r"<header .*?</header>", lambda m: header(active), s, count=1, flags=re.S)
        s = re.sub(r"<footer .*?</footer>", lambda m: FOOTER, s, count=1, flags=re.S)
        if "application/rss+xml" not in s:
            s = s.replace('  <link rel="preload"', '  <link rel="alternate" type="application/rss+xml" title="JinnOS news" href="/news/feed.xml">\n  <link rel="preload"', 1)
        f.write_text(s)


def build_sitemap():
    today = date.today().isoformat()
    paths = ["/", "/download/", "/guide/", "/news/", "/releases/", "/packages/", "/community/", "/about/"]
    paths += [f"/packages/{r['version']}/" for r in RELEASES] + [f"/news/{n['slug']}/" for n in NEWS]
    urls = "".join(f"\n  <url><loc>{SITE}{p}</loc><lastmod>{today}</lastmod></url>" for p in paths)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="utf-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}\n</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


if __name__ == "__main__":
    build_download()
    build_releases()
    build_packages()
    build_community()
    build_about()
    build_news()
    sync_shared()
    build_sitemap()
    print("pages built")
