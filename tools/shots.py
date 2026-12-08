#!/usr/bin/env python3
"""shots.py: the one-pager's pictures (docs/img/*.png), taken from the
game itself in the VMC10 headless emulator (make shots).

    VMC10=~/vmc10-linux python3 tools/shots.py

It uses the test build (build/bumper.bin) and tests/check.py's way of
loading it.

Public domain (Unlicense)."""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
IMG = os.path.join(ROOT, "docs", "img")
TMP = os.path.join(ROOT, "build", "shots")
FRAME = (32, 24, 288, 216)      # (the 256x192 picture in the 320x240 frame)

g = {"__name__": "shots", "__file__": os.path.join(ROOT, "tests", "check.py")}
exec(open(g["__file__"]).read().split("results = []")[0], g)
run, at = g["run"], g["at"]


def shot(name, cmds, start=True):
    ppm = os.path.join(TMP, name + ".ppm")
    run(cmds + ["ppm:" + ppm], start=start)
    im = Image.open(ppm).crop(FRAME)
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(os.path.join(IMG, name + ".png"))


def main():
    os.makedirs(IMG, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    sym, eq = g["SYM"], g["eq"]
    w16 = lambda name, v: ["poke:%04X,%02X" % (sym[name], v >> 8), "poke:%04X,%02X" % (sym[name] + 1, v & 255)]
    # the game driven by the demo's autopilot (its time never up; a high
    # score set, as the demo's points don't make one)
    auto = ["frames:140", "poke:%s,FF" % at("demo"), "poke:%s,FF" % at("ap_fk"), "poke:%s,01" % at("ap_rt"),
            "poke:%s,01" % at("gm_high"), "poke:%04X,84" % (sym["gm_high"] + 1), "poke:%04X,30" % (sym["gm_high"] + 2)]
    keep = lambda: w16("ov_t", 0xFFFF)
    # (kept from crashing too, for the narrow paths: his car's O_SAFE)
    safe = lambda: ["poke:%04X,FF" % (sym["objs"] + eq("O_SAFE"))]
    shot("title", ["frames:120"], start=False)
    shot("play", auto + ["frames:460"])                      # bumping on the open road
    shot("jump", auto + ["frames:460"] + keep() + ["frames:300"])   # a jump at its height
    nar = list(auto)
    for f in range(140, 2641, 100):
        nar += ["frames:%d" % (100 if f > 140 else 20)] + keep() + safe()
    shot("narrow", nar)                                      # a gap on the narrow paths
    print("pictures in docs/img")


if __name__ == "__main__":
    main()
