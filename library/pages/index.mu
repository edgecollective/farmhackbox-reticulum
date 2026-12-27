#!/usr/bin/env python3
# A library catalogue served as a NomadNet page. NomadNet runs this file for each
# visitor and sends what it prints, so the list always matches the files folder.
import bz2, os

HERE = os.path.dirname(os.path.realpath(__file__))
FILES = os.path.join(HERE, "..", "files")
BPS, EFFICIENCY, HANDSHAKE_BITS = 3125, 0.78, 13000   # see scripts/plan_transfer.py
LIMIT = 12                                            # keep the page small for LoRa


def clean(t):  # visitors type the query: strip Micron markup and control characters
    return "".join(c for c in t if c.isprintable() and c not in "`[]<>\\")[:40]


def wait(n):
    s = 1 + (HANDSHAKE_BITS + n * 8 / EFFICIENCY) / BPS
    return f"{s:.0f} s" if s < 90 else f"{s/60:.0f} min" if s < 5400 else f"{s/3600:.1f} h"


query = clean(os.environ.get("field_query", "")).strip()
found = []
for name in sorted(os.listdir(FILES)):
    path = os.path.join(FILES, name)
    if name.startswith(".") or not os.path.isfile(path) or clean(name) != name: continue
    if query.lower() not in name.lower().replace("-", " "): continue
    size = os.path.getsize(path)
    sent = min(size, len(bz2.compress(open(path, "rb").read()))) if size < 2e6 else size
    found.append((sent, name))

print("#!c=0")
print(">Farm library\n")
print("Search: `B444`<24|query`" + query + ">`b `[Go`:/page/index.mu`query]\n")
print(f"{len(found)} file(s)" + (f" matching {query}" if query else "") + ". Times are for one LoRa hop.\n")
for sent, name in sorted(found)[:LIMIT]:
    print(f"`[{name}`:/file/{name}]  {sent/1000:.1f} KB, {wait(sent)}")
if len(found) > LIMIT: print(f"\n{len(found)-LIMIT} more. Search to narrow the list.")
