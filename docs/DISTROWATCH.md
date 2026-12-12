# Getting JinnOS listed on DistroWatch

Submission: by e-mail to distro@distrowatch.com. Ready-to-send text: `docs/distrowatch-submission.txt`.

DistroWatch blocks automated access, so these points come from search results about its
"Submit New Distribution" page, FAQ and waiting list. **Read the live page before submitting:**
<https://distrowatch.com/dwres.php?resource=submit>

## How listing works

1. You submit the distribution (form or email, with a short description: goals and what it is based on).
2. It goes on the **waiting list** and gets a short mention in DistroWatch Weekly.
3. Readers can vote for waiting projects. Projects with the most votes, usually after about
   **a year** on the list, are evaluated first; DistroWatch says many new distributions stop
   within their first year.
4. A project that looks acceptable but has no recent release waits for a **new stable release**
   that shows it is still active.
5. Not accepted: embedded, floppy-based or Windows-based projects, and downloads that are not
   transparent or directly linkable (for example files shared from cloud storage).

## What JinnOS needs before submitting

| Requirement | Status |
|---|---|
| Public website with a page for the distribution | https://jinnos.wiki |
| Downloadable ISO (live + installer), directly linkable | Done: GitHub Release v45 |
| Checksums (SHA256) for the ISO | Done (a GPG signature is still to do) |
| Release announcement / changelog for each release | Done: v45 release notes |
| Source / build scripts in public | Done: github.com/th3n00bc0d3r/jinnos |
| Documentation, support, bug tracker | Done: jinnos.wiki/guide, GitHub Discussions, GitHub Issues |
| Distinct identity (name, os-release, logos) | Done: jinnos-release, jinnos-logos |
| Fedora trademark compliance ("Fedora Remix", no Fedora logos) | Done in packages; keep wording |
| Screenshots | Done: on jinnos.wiki |
| Regular releases | Plan one per Fedora release (every ~6 months) |

Host the ISO on **GitHub Releases** (direct links, up to 2 GiB per file) or SourceForge.
Do not use Google Drive, MEGA or similar.

## Submission text (draft)

- **Name:** JinnOS
- **Website:** https://jinnos.wiki
- **Download:** https://github.com/th3n00bc0d3r/jinnos/releases
- **Based on:** Fedora Linux (a Fedora Remix)
- **Origin:** United Arab Emirates
- **Architecture:** x86_64
- **Desktop:** Xfce
- **Category:** Desktop, Live Medium
- **Status:** Active
- **Description:** JinnOS is a desktop distribution based on Fedora Linux with the Xfce
  desktop, built by Jinn Systems. It ships Fedora's Secure Boot-signed kernel with the scx_lavd sched-ext scheduler and
  tuned memory and I/O settings for a responsive desktop, macOS-style window animations through
  picom, an Android-style app drawer, a gold-on-black theme from boot splash to shutdown, and
  small Jinn applications such as Jinn Blackboard (an infinite chalkboard for touch, pen or
  mouse) and a top-bar system monitor.
