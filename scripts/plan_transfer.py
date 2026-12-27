#!/usr/bin/env python3
"""Estimate how long files take over Reticulum, and suggest how to send them.

  plan_transfer.py FILE_OR_FOLDER ...            real sizes, after compression
  plan_transfer.py --size 250KB                  no file needed
  plan_transfer.py --sf 10 --hops 2 docs/        other radio settings, through a repeater

Needs only Python. planner.html uses the same formula. It is fitted to four transfers
(106 bytes to 10 KB) at SF8, 125 kHz, one hop, radios close together. Everything else,
including hops, other settings and loss, is a calculated estimate.
"""
import argparse, bz2, os, re, sys

EFFICIENCY = 0.78      # measured: useful bits per nominal bit
FIXED_S = 1.0          # measured over WiFi: program start and link setup
HANDSHAKE_BITS = 13000 # fitted: link setup traffic, about 4.2 s at 3.1 kbps


def lora_bps(sf=8, bw=125000, cr=5):
    return sf * (4 / cr) / (2 ** sf / bw)


def seconds(size, bps, hops=1, loss=0.0, share=1.0):
    """size in bytes after compression; hops share one radio channel."""
    slow = hops / ((1 - loss) * share)
    return FIXED_S + (HANDSHAKE_BITS + size * 8 / EFFICIENCY) / bps * slow


def human_time(s):
    if s < 90: return f"{s:.0f} s"
    if s < 5400: return f"{s/60:.0f} min"
    if s < 172800: return f"{s/3600:.1f} h"
    return f"{s/86400:.1f} days"


def human_size(n):
    for unit, div in (("GB", 1e9), ("MB", 1e6), ("KB", 1e3)):
        if n >= div: return f"{n/div:.1f} {unit}"
    return f"{n:.0f} B"


def advice(s):
    if s <= 60: return "send now"
    if s <= 900: return "fine over LoRa, if nobody is waiting"
    if s <= 28800: return "queue overnight, or send a summary first"
    return "use WiFi, or carry it"


def packed(path):
    """Size after bz2, as Reticulum compresses when that helps (files up to 64 MB)."""
    n = os.path.getsize(path)
    if n > 64 * 1024 * 1024: return n
    with open(path, "rb") as f:
        return min(n, len(bz2.compress(f.read())))


def files_in(paths):
    for p in paths:
        if os.path.isfile(p): yield p
        for d, dirs, names in os.walk(p):
            dirs[:] = sorted(x for x in dirs if not x.startswith("."))
            yield from (os.path.join(d, f) for f in sorted(names) if not f.startswith("."))


def parse_size(t):
    m = re.fullmatch(r"([\d.]+)\s*([kmg]?)b?", t.strip().lower())
    if not m: raise argparse.ArgumentTypeError("use a size like 800, 250KB or 1.5MB")
    return int(float(m[1]) * {"": 1, "k": 1e3, "m": 1e6, "g": 1e9}[m[2]])


def main():
    p = argparse.ArgumentParser(description="Estimate Reticulum transfer times")
    p.add_argument("paths", nargs="*")
    p.add_argument("--size", type=parse_size, action="append", default=[], help="size after compression")
    p.add_argument("--sf", type=int, choices=range(7, 13), default=8, help="LoRa spreading factor")
    p.add_argument("--bw", type=int, default=125000, help="LoRa bandwidth in Hz")
    p.add_argument("--cr", type=int, choices=range(5, 9), default=5, help="LoRa coding rate")
    p.add_argument("--hops", type=int, default=1, help="LoRa hops: 1 is direct, 2 is one repeater")
    p.add_argument("--loss", type=float, default=0, help="percent of packets lost")
    p.add_argument("--share", type=float, default=100, help="percent of radio time you can use")
    a = p.parse_args()
    if not a.paths and not a.size: p.error("give a file, a folder or --size")
    if not (0 <= a.loss < 100 and 0 < a.share <= 100 and a.hops >= 1): p.error("check --loss, --share and --hops")
    missing = [x for x in a.paths if not os.path.exists(x)]
    if missing: p.error("not found: " + ", ".join(missing))
    bps = lora_bps(a.sf, a.bw, a.cr)
    rows = [(f, os.path.getsize(f), packed(f)) for f in files_in(a.paths)] + [("(size given)", s, s) for s in a.size]
    print(f"LoRa SF{a.sf}, {a.bw/1000:g} kHz: {bps/1000:.2f} kbps nominal, {a.hops} hop(s)\n")
    print(f"{'size':>9} {'sent':>9} {'LoRa':>9}  advice")
    total = 0
    for name, n, z in sorted(rows, key=lambda r: r[2]):
        s = seconds(z, bps, a.hops, a.loss / 100, a.share / 100)
        total += s
        print(f"{human_size(n):>9} {human_size(z):>9} {human_time(s):>9}  {advice(s)}: {name}")
    if len(rows) > 1:
        print(f"\nAll {len(rows)} one after another: {human_time(total)}")


if __name__ == "__main__":
    main()
