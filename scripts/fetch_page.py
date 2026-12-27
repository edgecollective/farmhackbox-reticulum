#!/usr/bin/env python3
"""Fetch one page from a NomadNet node, print it, and time it.

  fetch_page.py --config "$PWD/rnsconfig" NODE_ADDRESS /page/index.mu [--field query=goat]
"""
import argparse, sys, time
import RNS


def main():
    p = argparse.ArgumentParser(description="Fetch and time a NomadNet page")
    p.add_argument("address"); p.add_argument("path", nargs="?", default="/page/index.mu")
    p.add_argument("--config"); p.add_argument("--timeout", type=float, default=90)
    p.add_argument("--field", action="append", default=[], metavar="NAME=VALUE")
    a = p.parse_args()
    RNS.Reticulum(configdir=a.config, loglevel=RNS.LOG_ERROR)
    target, start = bytes.fromhex(a.address), time.time()

    def wait(ready, what):
        while not ready():
            if time.time() - start > a.timeout:
                print(f"timed out: {what}", file=sys.stderr, flush=True)
                RNS.exit(1)
            time.sleep(0.05)

    if not RNS.Transport.has_path(target): RNS.Transport.request_path(target)
    wait(lambda: RNS.Transport.has_path(target) and RNS.Identity.recall(target), "no route to node")
    node = RNS.Destination(RNS.Identity.recall(target), RNS.Destination.OUT, RNS.Destination.SINGLE, "nomadnetwork", "node")
    link = RNS.Link(node)
    wait(lambda: link.status == RNS.Link.ACTIVE, "node did not answer")
    data = {"field_" + k: v for k, v in (f.split("=", 1) for f in a.field)} or None
    done = {}
    link.request(a.path, data=data, timeout=a.timeout,
                 response_callback=lambda r: done.update(ok=r.response), failed_callback=lambda r: done.update(bad=True))
    wait(lambda: done, "no response")
    page = done.get("ok")
    if not page:
        print("request failed", file=sys.stderr, flush=True); RNS.exit(1)
    print(page.decode("utf-8", "replace") if isinstance(page, bytes) else page)
    print(f"--- {len(page)} bytes in {time.time()-start:.1f} s, {RNS.Transport.hops_to(target)} hop(s)", file=sys.stderr, flush=True)
    link.teardown(); time.sleep(0.2); sys.stdout.flush()
    RNS.exit(0)


if __name__ == "__main__":
    main()
