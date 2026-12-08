# proj-bumper: BUMPER JUMPER, a car game for the MC-10 with the 8K
# internal mod and the MCX32-SD, built on mc10-game-engine (the engine/
# git submodule: `git submodule update --init` after cloning).
#
#   make                 build/bumper.bin (LOADM"BUMPER", EXEC on the
#                        MCX32-SD)
#   make run             run it in the emulator (an SD folder: build/sd)
#   make check           headless checks (needs the VMC10 for Linux emulator)
#   make DEBUG=0         release build: no debug-port writes, no test keys
#   make docs            docs/bumper.pdf, the one-pager (headless Chromium;
#                        its pictures: make shots)
#   make release         release/: the release build (BUMPER.BIN) and the
#                        one-pager
#   make run-release     run release/BUMPER.BIN in the emulator

ENGINE  ?= engine
VMC10   ?= $(HOME)/vmc10-linux
EMU     ?= $(VMC10)/vmc10
DEBUG   ?= 1
CPPDEFS ?=
CC      ?= cc
CFLAGS  ?= -O2 -Wall -Wextra -std=c11

LOAD     := 6000
SEGMENTS := 0400-1FFF 6000-ADFF
CPPFLAGS := -E -P -w -x assembler-with-cpp -I$(ENGINE)/engine -Ibuild -Isrc \
            -DDEBUG=$(DEBUG)
ENGSRC   := $(wildcard $(ENGINE)/engine/*.asm $(ENGINE)/engine/*.inc)
SD       := build/sd

all: build/bumper.bin

build:
	mkdir -p build

# the engine's DECB tool, built from the submodule
build/p2decb: $(ENGINE)/tools/p2decb.c | build
	$(CC) $(CFLAGS) -o $@ $<

# the cars, made by the tool (their shapes and the code that stores them)
build/bumper_car.inc: tools/carspr.py | build
	python3 tools/carspr.py > $@
build/bumper_big.inc: tools/carspr.py | build
	python3 tools/carspr.py big > $@

# cpp handles #include/#define, then ASL assembles and p2decb makes the
# DECB binary, every byte checked to lie in the low or main segment
# (build/flags-DEBUG: a build with other flags assembles again)
FLAGS := build/flags-$(DEBUG)
$(FLAGS): | build
	rm -f build/flags-*
	touch $@
build/bumper.s: src/bumper.asm $(wildcard src/*.inc) build/bumper_car.inc build/bumper_big.inc $(ENGSRC) $(FLAGS) | build
	$(CC) $(CPPFLAGS) $(CPPDEFS) $< -o $@
build/bumper.p: build/bumper.s
	cd build && asl -q -L -U bumper.s
build/bumper.bin: build/bumper.p build/p2decb
	build/p2decb $< $@ $(LOAD) $(SEGMENTS)

# Run in the emulator: the SD folder holds BUMPER.BIN (and BUMPER.HI)
run: build/bumper.bin
	mkdir -p $(SD)
	cp $< $(SD)/BUMPER.BIN
	$(EMU) --mcx32sd --8k --sd $(SD) --type 'LOADM"BUMPER"\nEXEC\n'

check: build/bumper.bin
	nice -n 19 python3 tests/check.py

# The one-pager: docs/onepager.html -> docs/bumper.pdf (headless Chromium;
# the pictures in docs/img come from tools/shots.py: make shots)
CHROME  ?= chromium
docs: docs/bumper.pdf
docs/bumper.pdf: docs/onepager.html $(wildcard docs/img/*.png) | build
	$(CHROME) --headless --disable-gpu --no-pdf-header-footer \
	    --user-data-dir=$(abspath build/chrome) --print-to-pdf=$@ $<
shots: build/bumper.bin
	VMC10=$(VMC10) nice -n 19 python3 tools/shots.py

# The release: a DEBUG=0 build and the one-pager, in release/ (kept in
# the repository)
release: docs/bumper.pdf
	$(MAKE) --no-print-directory DEBUG=0 build/bumper.bin
	mkdir -p release
	cp build/bumper.bin release/BUMPER.BIN
	cp docs/bumper.pdf release/bumper.pdf
	$(MAKE) --no-print-directory build/bumper.bin
run-release:
	mkdir -p build/sd-release
	cp release/BUMPER.BIN build/sd-release/BUMPER.BIN
	$(EMU) --mcx32sd --8k --sd build/sd-release --type 'LOADM"BUMPER"\nEXEC\n'

clean:
	rm -rf build

.PHONY: all run check docs shots release run-release clean
.PRECIOUS: build/bumper.s build/bumper.p
