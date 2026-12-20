# Getting JinnOS listed on DistroWatch

Submission: by e-mail. Ready-to-send text: `docs/distrowatch-submission.txt`.
The process below is from the live page, read 2026-12-16: <https://distrowatch.com/dwres.php?resource=submit>.
Still to confirm on that page: the e-mail address and the linked "basic criteria".

## How listing works

1. E-mail four things: name, website URL, brief description (goals and base distribution), link to the ISO.
2. DistroWatch looks at the website and asks if it needs more. It goes on the **waiting list**, not
   straight into the database, and gets a brief mention in the next DistroWatch Weekly.
3. Expect about **a year** of waiting. Forums, mailing lists, documentation and a bug tracker improve the chances.
4. Optional: buying an advertising banner (from US$250 for 100,000 impressions, 728x90) gets the
   distribution downloaded and tested straight away. It does not guarantee a listing.
5. They do not enter into correspondence about listing. Send once, correctly; do not chase.

## What JinnOS needs before submitting

| Requirement | Status |
|---|---|
| Public website with a page for the distribution | https://jinnos.wiki |
| Downloadable ISO (live + installer), directly linkable | Done: GitHub Release v45 |
| Checksums (SHA256) for the ISO | Done, with GPG signature; checked 2026-12-16 |
| Release announcement / changelog for each release | Done: v45 release notes |
| Source / build scripts in public | Done: github.com/th3n00bc0d3r/jinnos |
| Documentation, support, bug tracker | Done: jinnos.wiki/guide, GitHub Discussions, GitHub Issues |
| Distinct identity (name, os-release, logos) | Done: jinnos-release, jinnos-logos |
| Fedora trademark compliance ("Fedora Remix", no Fedora logos) | Done in packages; keep wording |
| Screenshots | Done: on jinnos.wiki |
| Regular releases | Plan one per Fedora release (every ~6 months) |

Host the ISO on **GitHub Releases** (direct links, up to 2 GiB per file) or SourceForge.
Do not use Google Drive, MEGA or similar.
