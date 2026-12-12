#!/usr/bin/env python3
"""Drive the test VM over QMP.
  vm.py shot FILE.png        screenshot
  vm.py click X Y            left click at screen pixel (1280x800 default size, see --size)
  vm.py dclick X Y           double click
  vm.py type 'text'          type text
  vm.py key ret|tab|esc|...  press keys (combos with '-': ctrl-alt-t)"""
import json, socket, sys, time, os
SOCK = os.path.join(os.path.dirname(__file__), "../build/vm/qmp.sock")
W, H = int(os.environ.get("VM_W", 1280)), int(os.environ.get("VM_H", 800))

def qmp():
    s = socket.socket(socket.AF_UNIX); s.connect(SOCK); f = s.makefile("rw")
    f.readline(); f.write(json.dumps({"execute": "qmp_capabilities"}) + "\n"); f.flush(); f.readline()
    def run(cmd, **args):
        f.write(json.dumps({"execute": cmd, "arguments": args}) + "\n"); f.flush()
        while True:
            r = json.loads(f.readline())
            if "return" in r or "error" in r: return r
    return run

KEYMAP = {" ": "spc", "\n": "ret", ".": "dot", ",": "comma", "-": "minus", "/": "slash", "@": ("shift", "2"),
          "_": ("shift", "minus"), "!": ("shift", "1"), ":": ("shift", "semicolon"), ";": "semicolon",
          "~": ("shift", "grave_accent"), "`": "grave_accent", "|": ("shift", "backslash"), "\\": "backslash",
          "'": "apostrophe", '"': ("shift", "apostrophe"), "$": ("shift", "4"), "&": ("shift", "7"),
          "*": ("shift", "8"), "(": ("shift", "9"), ")": ("shift", "0"), "=": "equal", "+": ("shift", "equal"),
          ">": ("shift", "dot"), "<": ("shift", "comma"), "#": ("shift", "3"), "%": ("shift", "5"),
          "[": "bracket_left", "]": "bracket_right", "{": ("shift", "bracket_left"), "}": ("shift", "bracket_right"),
          "?": ("shift", "slash"), "^": ("shift", "6")}

def keys(run, combo):
    ks = combo if isinstance(combo, tuple) else tuple(combo.split("-")) if len(combo) > 1 else (combo,)
    run("send-key", keys=[{"type": "qcode", "data": k} for k in ks])

def main():
    run = qmp(); a = sys.argv[1:]
    if a[0] == "shot":
        print(run("screendump", filename=os.path.abspath(a[1]), format="png"))
    elif a[0] in ("click", "dclick", "move"):
        x, y = int(int(a[1]) * 32767 / W), int(int(a[2]) * 32767 / H)
        run("input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": x}},
                                        {"type": "abs", "data": {"axis": "y", "value": y}}])
        for _ in range(0 if a[0] == "move" else 1 if a[0] == "click" else 2):
            time.sleep(0.08)
            run("input-send-event", events=[{"type": "btn", "data": {"down": True, "button": "left"}}])
            time.sleep(0.05)
            run("input-send-event", events=[{"type": "btn", "data": {"down": False, "button": "left"}}])
    elif a[0] == "drag":
        # drag X1 Y1 X2 Y2 [X3 Y3 ...]: hold the left button along a path (drawing, dragging)
        pts = [(int(a[i]), int(a[i + 1])) for i in range(1, len(a) - 1, 2)]
        def at(x, y):
            run("input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / W)}},
                                            {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / H)}}])
        at(*pts[0]); time.sleep(0.15)
        run("input-send-event", events=[{"type": "btn", "data": {"down": True, "button": "left"}}])
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(3, int(max(abs(x1 - x0), abs(y1 - y0)) / 5))
            for i in range(1, n + 1):
                at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); time.sleep(0.025)
        time.sleep(0.05)
        run("input-send-event", events=[{"type": "btn", "data": {"down": False, "button": "left"}}])
    elif a[0] == "type":
        for ch in a[1]:
            k = KEYMAP.get(ch)
            if k is None:
                k = ("shift", ch.lower()) if ch.isupper() else ch
            keys(run, k); time.sleep(0.04)
    elif a[0] == "key":
        for k in a[1:]:
            keys(run, k); time.sleep(0.1)
    elif a[0] == "hmp":
        print(run("human-monitor-command", **{"command-line": " ".join(a[1:])})["return"])

main()
