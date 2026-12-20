#!/usr/bin/env python3
"""Watch a JinnOS ISO build (scripts/build-iso.sh) and report progress until it ends.

  scripts/watch-build.py                              build on this machine
  scripts/watch-build.py --ssh "ssh -i KEY user@host" build on another machine (repo in ~/jinnos)
  options: --dir PATH      repo folder on the build machine (default: this repo, or ~/jinnos with --ssh)
           --stall MIN     report a stall when the build log hasn't changed for MIN minutes (default 8)
           --every SEC     how often to look (default 15)
           --quiet         only print phase changes, not every 100 packages
           --no-notify     no desktop notification at the end

Prints one line per change (phase, download %, packages installed), then a final line.
Exit codes: 0 ISO built, 1 build failed, 3 stalled, 4 lost contact with the build machine.
Runs well in the background: it is silent while nothing changes.
"""
import argparse
import os
import re
import shlex
import subprocess
import sys
import time

REMOTE_PROBE = r'''
cd {dir} 2>/dev/null || {{ echo "NODIR"; exit 0; }}
L=build/iso/lmc.log
echo "NOW $(date +%s)"
[ -f "$L" ] && echo "MTIME $(stat -c %Y "$L")" && echo "LAST $(grep -E 'pylorax|INFO|ERROR' "$L" | tail -1 | cut -c1-300)"
[ -f "$L" ] && grep -E 'ERROR|Traceback|failed' "$L" | tail -2 | sed 's/^/ERR /' | cut -c1-300
grep -E '^EXIT=' build-iso.out 2>/dev/null | tail -1
ls build/iso/JinnOS-*-x86_64.iso 2>/dev/null | head -1 | while read f; do echo "ISO $f $(stat -c %s "$f")"; done
pgrep -f "scripts/build-iso.sh|livemedia-creator|mksquashfs|xorriso|anaconda" >/dev/null && echo "RUNNING" || echo "IDLE"
for p in mksquashfs xorriso; do pgrep -x $p >/dev/null && echo "PROC $p"; done
'''

PHASES = [
    (re.compile(r"Downloading (\d+) RPMs, ([\d.]+ \w+) / ([\d.]+ \w+) \((\d+)%\)"), "download"),
    (re.compile(r"Installing (\S+) \((\d+)/(\d+)\)"), "install"),
    (re.compile(r"Running post-installation scripts|Performing post-installation setup|Running kickstart %%post|%post", re.I), "post"),
    (re.compile(r"mksquashfs|squashfs", re.I), "squashfs"),
    (re.compile(r"xorriso|mkisofs|implantisomd5|Creating ISO|Rebuilding initrd|dracut", re.I), "iso"),
]
LABEL = {"download": "Downloading packages", "install": "Installing packages", "post": "Running setup scripts",
         "squashfs": "Compressing the system (squashfs)", "iso": "Making the ISO", "starting": "Starting"}


def human(n):
    for u in ("B", "KiB", "MiB", "GiB"):
        if n < 1024:
            return f"{n:.0f} {u}" if u == "B" else f"{n:.2f} {u}"
        n /= 1024
    return f"{n:.2f} TiB"


def notify(title, body, urgent=False):
    try:
        subprocess.run(["notify-send", "-a", "JinnOS build", "-i", "drive-optical",
                        "-u", "critical" if urgent else "normal", title, body],
                       timeout=5, capture_output=True)
    except Exception:
        pass


def probe(args):
    script = REMOTE_PROBE.format(dir=shlex.quote(args.dir) if not args.dir.startswith("~") else args.dir)
    cmd = (shlex.split(args.ssh) + ["-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "bash -s"]) if args.ssh \
        else ["bash", "-s"]
    r = subprocess.run(cmd, input=script, capture_output=True, text=True, timeout=60)
    if r.returncode != 0 and not r.stdout:
        raise RuntimeError(r.stderr.strip()[:200] or f"exit {r.returncode}")
    info = {"err": [], "proc": []}
    for line in r.stdout.splitlines():
        k, _, v = line.partition(" ")
        if k == "NOW":
            info["now"] = int(v)
        elif k == "MTIME":
            info["mtime"] = int(v)
        elif k == "LAST":
            info["last"] = v
        elif k == "ERR":
            info["err"].append(v)
        elif k.startswith("EXIT="):
            info["exit"] = int(k.split("=")[1])
        elif k == "ISO":
            path, size = v.rsplit(" ", 1)
            info["iso"] = (path, int(size))
        elif k in ("RUNNING", "IDLE"):
            info["state"] = k
        elif k == "PROC":
            info["proc"].append(v)
        elif k == "NODIR":
            raise RuntimeError(f"no folder {args.dir} on the build machine")
    return info


def classify(info):
    """-> (phase, detail dict)"""
    if "mksquashfs" in info["proc"]:
        return "squashfs", {}
    if "xorriso" in info["proc"]:
        return "iso", {}
    last = info.get("last", "")
    for rx, name in PHASES:
        m = rx.search(last)
        if m:
            d = {}
            if name == "download":
                d = {"pct": int(m.group(4)), "of": m.group(3)}
            elif name == "install":
                d = {"n": int(m.group(2)), "total": int(m.group(3)), "pkg": m.group(1)}
            return name, d
    return "starting" if not last else None, {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ssh")
    ap.add_argument("--dir")
    ap.add_argument("--stall", type=float, default=8)
    ap.add_argument("--every", type=float, default=15)
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--no-notify", action="store_true")
    args = ap.parse_args()
    if not args.dir:
        args.dir = "~/jinnos" if args.ssh else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    where = "build server" if args.ssh else "this machine"

    def out(msg):
        print(time.strftime("%H:%M:%S"), msg, flush=True)

    def finish(code, title, body):
        out(f"{title}: {body}")
        if not args.no_notify:
            notify(title, body, urgent=code != 0)
        sys.exit(code)

    phase, last_pct, last_n, failures = None, -100, -1000, 0
    seen_exit_wait = 0
    start = time.time()
    while True:
        try:
            info = probe(args)
            failures = 0
        except Exception as e:
            failures += 1
            if failures == 1:
                out(f"can't reach the {where} ({e}); retrying")
            if failures >= 8:
                finish(4, "JinnOS build: lost contact", f"No answer from the {where} for ~{int(8 * args.every / 60) + 1} min")
            time.sleep(args.every)
            continue

        if "exit" in info:
            mins = int((time.time() - start) / 60)
            if info["exit"] == 0 and "iso" in info:
                path, size = info["iso"]
                warn = "  WARNING: over GitHub's 2 GiB asset limit" if size >= 2 * 1024**3 else ""
                finish(0, "JinnOS ISO built", f"{os.path.basename(path)}, {human(size)}{warn} (watched {mins} min)")
            errs = " | ".join(info["err"][-2:]) or info.get("last", "")
            finish(1, "JinnOS build failed", f"exit {info['exit']}: {errs[:250]}")

        if info.get("state") == "IDLE" and "exit" not in info:
            # build process gone without writing EXIT (killed, or not started yet)
            seen_exit_wait += 1
            if seen_exit_wait >= 4:
                finish(1, "JinnOS build stopped", "no build process is running and build-iso.out has no exit status")
        else:
            seen_exit_wait = 0

        ph, d = classify(info)
        if ph and ph != phase:
            phase = ph
            extra = ""
            if ph == "install":
                extra = f" ({d['n']}/{d['total']})"
            elif ph == "download":
                extra = f" ({d['pct']}% of {d['of']})"
            out(LABEL[ph] + extra)
            last_pct, last_n = d.get("pct", -100), d.get("n", -1000)
        elif ph == "download" and d["pct"] >= last_pct + 25:
            last_pct = d["pct"]
            if not args.quiet:
                out(f"  downloaded {d['pct']}%")
        elif ph == "install" and d["n"] >= last_n + 250:
            last_n = d["n"]
            if not args.quiet:
                out(f"  installed {d['n']}/{d['total']}")

        if "mtime" in info and "now" in info and not info["proc"]:
            idle = (info["now"] - info["mtime"]) / 60
            if idle >= args.stall:
                finish(3, "JinnOS build stalled",
                       f"log unchanged for {idle:.0f} min at: {info.get('last', '?')[:200]}")
        time.sleep(args.every)


if __name__ == "__main__":
    main()
