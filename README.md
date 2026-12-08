# BUMPER JUMPER

A car game for the TRS-80 MC-10. The road scrolls up the screen. Bump
the enemy cars into the banks and the water, jump the gaps, land on
whatever's below you, and fill up at the pump at the end of each season.
Built on [mc10-game-engine](https://github.com/phiber1/mc10-game-engine).

**Needs:** an MC-10 with the 8K internal RAM mod and the MCX32-SD card
interface. You can also use the
[VMC10 for Linux](https://github.com/phiber1/vmc10-linux) emulator with
`--mcx32sd --8k`.

## Playing

Copy `BUMPER.BIN` (in `release/`) to the SD card, then `RUNM"BUMPER"`. Press SPACE at the title screen to play. Wait a while and a
demo plays; SPACE starts a game from there too. `release/bumper.pdf` is
a one-page guide to the game.

**Controls:**

| Key | Action |
| --- | --- |
| W / Z | up / down the road |
| A / S | left / right |
| SPACE | jump (you can steer while you're in the air) |

A joystick works too: through a PiKey-10 (it sends the same keys), or
in either port of an Alice/Extension Multiport.

**The road:** each season starts on a long open road with enemy cars
that keep pace with you and try to bump you off. The light cars are easy
to shove; the heavy ones barely move, and you bounce back off them. The
edges are deadly for everyone. Then the road splits into narrow paths
over the water: some break for a stretch (jump them), and some end
altogether (too far to jump; switch paths). Three quick beeps and a
flashing **!** warn you when the path you're on is about to run out. A
short stretch of empty road leads to the gas pump, where your tank
fills and the season's bonus is counted. Summer and winter take turns,
and in winter the cars slide farther when they bump.

**The dropper:** now and then a red car gets in front of you and drops
mines. Touch it or its mines and you crash. Land a jump on it instead.

**Scoring:**

| | Points |
| --- | --- |
| A bump | 10 |
| An enemy car destroyed (bumped off the road, or landed on) | 100 |
| The dropper, landed on | 500 |
| The season's bonus, each car destroyed | 100 in the first season, up to 500 from the fifth |

You start with three cars and earn another every 5,000 points (nine in
reserve at most). The high score is kept on the SD card in `BUMPER.HI`.

## Building

Needs `asl` and `p2bin` (the Macroassembler AS), `make`, a C compiler,
`cpp` and Python 3.

```
git clone --recurse-submodules https://github.com/phiber1/proj-bumper.git
cd proj-bumper
make            # build/bumper.bin
make run        # run it in VMC10 (an SD folder in build/sd)
make check      # headless checks (needs VMC10's tests/headless)
make release    # release/: BUMPER.BIN (no test keys) and bumper.pdf
make shots      # the one-pager's pictures (docs/img), from the emulator
make docs       # docs/bumper.pdf from docs/onepager.html (Chromium)
```

## How it draws

The MC-10's video chip always shows the screen from the same address. It
has no scroll register and no second page to flip to, and copying a whole
screen takes two frames. So the road is built from long sections of
identical lines. Each update redraws only the few lines where a section
starts or a lane dash ends, and the cars are painted over the road from
the road's own data. Everything runs at 30 updates a second.

## License

Public domain (the Unlicense): see `LICENSE`.
