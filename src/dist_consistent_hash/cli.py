"""CLI for dist-consistent-hash."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import ConsistentHashRing


def build_parser():
    p = argparse.ArgumentParser(
        prog="dist-consistent-hash", description="Assign keys on a consistent hashing ring."
    )
    p.add_argument("--nodes", required=True, help="comma-separated node names")
    p.add_argument("--replicas", type=int, default=100)
    p.add_argument("--load-factor", type=float, default=1.25)
    p.add_argument("--key", default=None, help="key to locate")
    p.add_argument("--keys", default=None, help="comma-separated keys to assign")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    ring = ConsistentHashRing(replicas=args.replicas, load_factor=args.load_factor)
    for node in [n.strip() for n in args.nodes.split(",") if n.strip()]:
        ring.add_node(node)
    result = {"nodes": ring.nodes()}
    if args.key:
        result["node"] = ring.get_node(args.key)
    if args.keys:
        result["assignments"] = {
            k.strip(): ring.assign(k.strip()) for k in args.keys.split(",") if k.strip()
        }
        result["loads"] = {n: ring.load(n) for n in ring.nodes()}
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
