#!/usr/bin/env python3
"""check.py: headless checks of BUMPER JUMPER (build/bumper.bin) in the
VMC10 for Linux emulator (its tests/headless).  make check runs it.

  screen   the screen, byte for byte, against a model built from memory
           (the road from the ring of rows, each car laid in from its
           shape): on the open road, in a jump, on the narrow paths
  landing  the screen, update by update, after a jump lands on a car
           in the upper right (his car redrawn where the burst leaves it)
  bumps    no two cars left overlapping after the bumps (400 updates)
  wrap     the road's row numbers kept from 65,536 (all of them moved on
           to just short of it, then 40 seconds more: the game goes on)
  hiscore  BUMPER.HI written at a game's end, read back at the next start
  cost     an update's cycles over a minute (the test build's log): the
           average and the share over the 29,868 of two frames
"""
import os, re, subprocess, sys, tempfile, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VMC10 = os.environ.get('VMC10', os.path.expanduser('~/vmc10-linux'))
HEADLESS = os.path.join(VMC10, 'build', 'headless')
ROMS = os.path.join(VMC10, 'roms')
BUILD = os.path.join(ROOT, 'build')
LST = open(os.path.join(BUILD, 'bumper.lst')).read()
SYM = {m[1]: int(m[2], 16) for m in re.finditer(r'(\w+) :\s+([0-9A-F]+) \S \|', LST)}
def eq(n): return int(re.search(r'\b' + n + r' :\s+([0-9A-F]+)', LST)[1], 16)
OB, NOBJ, CSH = eq('OB_SIZE'), eq('NOBJ'), eq('CAR_SH')
NPAT = (SYM['pat_dash'] - SYM['pat_all']) // 24

# the DECB binary's segments, each to a raw file loaded at its address
def segments():
    b = open(os.path.join(BUILD, 'bumper.bin'), 'rb').read()
    i, segs = 0, []
    while b[i] == 0:
        n, a = b[i+1]*256 + b[i+2], b[i+3]*256 + b[i+4]
        segs.append((a, b[i+5:i+5+n])); i += 5 + n
    out = []
    for a, d in segs:
        f = os.path.join(BUILD, f'seg_{a:04X}.raw')
        open(f, 'wb').write(d); out.append(f'load:{f},{a:04X}')
    return out
LOADS = segments()

def run(cmds, sd=None, start=True):
    """headless from the program's start; cmds after; stdout"""
    pre = [HEADLESS, os.path.join(ROMS, 'MC10.BIN'),
           'mcx32sd:' + os.path.join(ROMS, 'mcx32sd_flash.bin'), '8k']
    if sd: pre.append('sd:' + sd)
    pre += ['frames:200'] + LOADS + ['pc:6000']
    if start: pre += ['frames:60', 'type: ', 'frames:30']    # (SPACE at the title)
    return subprocess.run(pre + cmds, capture_output=True, text=True, timeout=1200).stdout
def mems(out): return [bytes.fromhex(h.replace(' ', '')) for h in re.findall(r'mem [0-9A-F]{4}: ([0-9A-F ]+)', out)]
def at(name): return f'{SYM[name]:04X}'

def screen_at(frames, extra=()):
    """the screen and what the model needs, at the end of an update"""
    shp = min(v for k, v in SYM.items() if k.startswith('shp_'))
    regs = [(0x4000, 6144), (SYM['ring'], 256), (SYM['rd_base'], 2), (SYM['objs'], NOBJ*OB),
            (SYM['pat_all'], NPAT*24 + 2*NPAT), (shp, SYM['shp_large'] + 4*12*8 - shp), (SYM['sq_st'], 1)]
    out = run(list(extra) + [f'frames:{frames}', f'until:{at("lp_end")}'] + [f'mem:{a:04X},{n}' for a, n in regs])
    return dict(zip(('scr', 'ring', 'base', 'objs', 'pat', 'shp', 'sq'), mems(out))), shp
def screen_bad(m, shpbase):
    scr, ring, base = m['scr'], m['ring'], m['base'][0]*256 + m['base'][1]
    pats = [m['pat'][i*24:i*24+24] for i in range(NPAT)]; dash = m['pat'][NPAT*24:]
    exp = []
    for L in range(192):
        row = (base + 191 - L) & 0xFFFF; p = ring[255 - (row & 255)]
        r = bytearray(pats[p])
        if row & 16 and dash[2*p] != 0xFF: r[dash[2*p]] = 0x14
        exp.append(r)
    cars = []
    for i in range(NOBJ):
        o = m['objs'][i*OB:(i+1)*OB]
        if o[eq('O_ON')]:
            dsp = o[eq('O_DSP')]*256 + o[eq('O_DSP')+1]
            cars.append((o[eq('O_OX')], o[eq('O_OY')] - 16, dsp, o[eq('O_OH')], o[eq('O_DST')], o[eq('O_DCO')]))
    sh = m['shp']
    for x, y, dsp, h, st, co in reversed(cars):     # (the earliest on top)
        for L in range(max(0, y), min(192, y + h)):
            a = dsp - shpbase + ((L - y) >> 1)*st
            for j in range(co):
                b = (x >> 2) + j
                if b < 24: exp[L][b] = (exp[L][b] & sh[a+j]) | sh[a+co+j]
    skip = range(eq('READY_ROW'), eq('READY_ROW') + 10) if m['sq'][0] == eq('SQ_READY') else ()
    return [(L, b) for L in range(192) for b in range(24) if L not in skip and scr[L*32+b] != exp[L][b]]

results = []
def check(name, ok, detail):
    results.append(ok); print(f'{"ok  " if ok else "FAIL"} {name}: {detail}'); sys.stdout.flush()

def t_screen():
    lives = (f'frames:20', f'poke:{at("gm_res")},09')
    cases = [('open road', 700, ()), ('open road', 1200, ()), ('a jump', 20, ('frames:500', 'type: ')),
             ('a jump, high', 50, ('frames:500', 'type: ')), ('narrow paths', 2500, lives),
             ('narrow paths', 2800, lives)]
    for what, f, extra in cases:
        m, shp = screen_at(f, extra)
        bad = screen_bad(m, shp)
        check('screen', not bad, f'{what} (frame {f}): {len(bad)} bytes off' + (f', first {bad[:3]}' if bad else ''))

def t_landing():
    o0, o1 = SYM['objs'], SYM['objs'] + OB
    def p(a, v): return f'poke:{a:04X},{v:02X}'
    pk = [p(o0, 64), p(o0+2, 44)] + [p(o0+k, 0) for k in range(4, 8)] + \
         [p(o1+eq('O_ST'), 1), p(o1, 64), p(o1+2, 44), p(o1+eq('O_VIS'), 0xFF)] + [p(o1+k, 0) for k in range(4, 8)] + \
         [p(SYM['pl_jt'], 3), p(SYM['gm_res'], 9)]
    shp = min(v for k, v in SYM.items() if k.startswith('shp_'))
    regs = [(0x4000, 6144), (SYM['ring'], 256), (SYM['rd_base'], 2), (SYM['objs'], NOBJ*OB),
            (SYM['pat_all'], NPAT*24 + 2*NPAT), (shp, SYM['shp_large'] + 4*12*8 - shp), (SYM['sq_st'], 1)]
    cmds = ['frames:600', f'until:{at("lp_end")}'] + pk
    for k in range(16): cmds += [f'until:{at("lp_end")},1'] + [f'mem:{a:04X},{n}' for a, n in regs]
    ms = mems(run(cmds)); worst = 0
    for k in range(16):
        m = dict(zip(('scr', 'ring', 'base', 'objs', 'pat', 'shp', 'sq'), ms[k*7:(k+1)*7]))
        worst = max(worst, len(screen_bad(m, shp)))
    check('landing', worst == 0, f'16 updates after landing on a car: at most {worst} bytes off')

def t_bumps():
    cmds = ['frames:400', f'until:{at("lp_end")}']
    for k in range(400): cmds += [f'until:{at("lp_end")},1', f'mem:{at("objs")},{5*OB}']
    W = {0: eq('W_PLAYER'), 1: eq('W_LIGHT'), 2: eq('W_HEAVY')}
    n = 0
    for b in mems(run(cmds)):
        cars = [(b[i*OB], b[i*OB+2], W[b[i*OB+eq('O_TYPE')]]) for i in range(5) if b[i*OB+eq('O_ST')] == 1]
        for a in range(len(cars)):
            for c in range(a + 1, len(cars)):
                (xi, yi, wi), (xj, yj, wj) = cars[a], cars[c]
                if abs((xi + wi//2) - (xj + wj//2)) < (wi + wj)//2 and abs(yi - yj) < 14: n += 1
    check('bumps', n <= 2, f'{n} pairs left overlapping in 400 updates (at most 2: a corner at the bottom)')

def t_wrap():
    # every row number moved on to just short of the wrap (a multiple of
    # 256: the ring's bytes and the dashes' turns as they were)
    out = run(['frames:300', f'until:{at("lp_end")}', f'mem:{at("rd_base")},2', f'mem:{at("rd_gen")},2',
               f'mem:{at("bq")},{2*eq("BQ_LEN")}', f'mem:{at("pump_row")},2', f'mem:{at("wr_last")},2'])
    base, gen, bq, pump, wl = mems(out)
    add = ((0xBF00 - (base[0]*256 + base[1])) // 256) * 256
    def mv(v): return (v + add) & 0xFFFF
    pokes = []
    def poke16(addr, v): pokes.append(f'poke:{addr:04X},{v >> 8:02X}'); pokes.append(f'poke:{addr+1:04X},{v & 255:02X}')
    poke16(SYM['rd_base'], mv(base[0]*256 + base[1])); poke16(SYM['rd_gen'], mv(gen[0]*256 + gen[1]))
    for k in range(eq('BQ_LEN')): poke16(SYM['bq'] + 2*k, mv(bq[2*k]*256 + bq[2*k+1]))
    p = pump[0]*256 + pump[1]
    if p: poke16(SYM['pump_row'], mv(p))
    poke16(SYM['wr_last'], mv(wl[0]*256 + wl[1]))
    out = run(['frames:300', f'until:{at("lp_end")}'] + pokes + ['frames:2400', f'until:{at("lp_end")}', f'mem:{at("rd_base")},2'])
    b = mems(out)[0]; nb = b[0]*256 + b[1]
    check('wrap', nb < 0xC000, f'the road at row ${nb:04X} 40 s past ${(base[0]*256+base[1]+add):04X}: kept from the wrap, still going')

def t_hiscore():
    sd = tempfile.mkdtemp()
    try:
        run(['frames:4000'], sd=sd)
        f = os.path.join(sd, 'BUMPER.HI')
        d = open(f, 'rb').read() if os.path.exists(f) else b''
        ok = len(d) == 6 and d[:2] == b'BJ' and sum(d[:5]) & 255 == d[5]
        hi = mems(run(['frames:60', f'mem:{at("gm_high")},3'], sd=sd))[0]
        check('hiscore', ok and hi == d[2:5], f'BUMPER.HI {d.hex()}, read back {hi.hex()}')
    finally:
        shutil.rmtree(sd)

def t_cost():
    out = run(['dbgport:BE00', 'frames:20', f'poke:{at("gm_res")},09', 'frames:3600'])
    v = [int(m, 16) for m in re.findall(r'val=\$(\w\w)', out)]
    c, i = [], 0
    while i < len(v) - 4:
        if v[i] == 0xFE: c.append(v[i+1]*256 + v[i+2]); i += 5
        else: i += 1
    avg = sum(c)//len(c); over = sum(1 for x in c if x > 29868)/len(c)
    check('cost', avg < 21000 and over < 0.12, f'{len(c)} updates: average {avg} cycles, {100*over:.0f}% over two frames (limits 21,000, 12%)')

if __name__ == '__main__':
    if not os.path.exists(HEADLESS): sys.exit(f'no {HEADLESS}: build the VMC10 for Linux emulator')
    for t in (t_screen, t_landing, t_bumps, t_wrap, t_hiscore, t_cost): t()
    print(f'{sum(results)} of {len(results)} checks passed')
    sys.exit(0 if all(results) else 1)
