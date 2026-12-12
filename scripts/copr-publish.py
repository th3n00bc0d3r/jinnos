#!/usr/bin/env python3
"""Upload JinnOS source packages to COPR th3n00bc0d3r/jinnos (the update channel).
Usage: scripts/copr-publish.py [build/SRPMS/*.src.rpm ...]     (default: every SRPM)
Credentials: ~/.config/copr (from https://copr.fedorainfracloud.org/api/)."""
import base64, configparser, glob, json, os, subprocess, sys, urllib.error, urllib.request

OWNER, PROJECT = "th3n00bc0d3r", "jinnos"
CHROOTS = ["fedora-45-x86_64"]
API = "https://copr.fedorainfracloud.org/api_3/"

cfg = configparser.ConfigParser()
cfg.read(os.path.expanduser("~/.config/copr"))
k = cfg["copr-cli"]
LOGIN, TOKEN = k["login"], k["token"]
AUTH = "Basic " + base64.b64encode(f"{LOGIN}:{TOKEN}".encode()).decode()


def call(path, data=None):
    req = urllib.request.Request(API + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Authorization": AUTH, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")[:300]


status, _ = call(f"project/?ownername={OWNER}&projectname={PROJECT}")
if status == 404:
    status, out = call(f"project/add/{OWNER}", {
        "name": PROJECT,
        "chroots": CHROOTS,
        "description": "JinnOS: a fast, beautiful Xfce desktop built on Fedora Linux. "
                       "Release identity, artwork, desktop defaults, Jinn apps and installer.",
        "instructions": "Installed and enabled on JinnOS. Website: https://jinn.systems/jinnos/ · "
                        "Source: https://github.com/th3n00bc0d3r/jinnos",
        "homepage": "https://github.com/th3n00bc0d3r/jinnos",
        "contact": "https://github.com/th3n00bc0d3r/jinnos/issues",
        "unlisted_on_hp": False,
    })
    print("create project:", status, out if status != 200 else "ok")
    if status != 200:
        sys.exit(1)

srpms = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), "../build/SRPMS/*.src.rpm")))
for srpm in srpms:
    meta = json.dumps({"ownername": OWNER, "projectname": PROJECT, "chroots": CHROOTS})
    r = subprocess.run(["curl", "-sS", "-u", f"{LOGIN}:{TOKEN}", "-F", "json=@-;filename=json;type=application/json",
                        "-F", f"pkgs=@{srpm};type=application/x-rpm", API + "build/create/upload"],
                       input=meta, capture_output=True, text=True)
    try:
        b = json.loads(r.stdout)
        print(f"{os.path.basename(srpm)}: build {b['id']} {b['state']}")
    except (ValueError, KeyError):
        print(f"{os.path.basename(srpm)}: FAILED {r.stdout[:300]} {r.stderr[:200]}")
