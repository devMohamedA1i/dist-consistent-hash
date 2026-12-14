# dist-consistent-hash

Consistent hashing ring with virtual nodes, bounded-load assignment, and minimal key movement when nodes join or leave. Written in Python for distributed systems, queues, and resilience, it runs locally and its test suite is fully testable offline.

## Problem

Modulo hashing reshuffles nearly every key when a node joins. A ring with virtual nodes only moves the keys near the new points, and bounded loads stop one hot node from absorbing everything.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Locate a key:

```bash
dist-consistent-hash --nodes cache-1,cache-2,cache-3 --key user:42 --json
```

3. Assign keys with load tracking:

```bash
dist-consistent-hash --nodes a,b,c --keys k1,k2,k3 --load-factor 1.25
```

## Architecture

Points are SHA-256 hashes of `node#replica`; lookup walks clockwise. `assign` respects a per-node capacity of `ceil(load_factor * keys / nodes)` by spilling to the next clockwise node under capacity, and rebalances on membership changes.

## Usage

```python
from dist_consistent_hash import ConsistentHashRing

ring = ConsistentHashRing(replicas=100)
ring.add_node("cache-1")
print(ring.get_node("user:42"))
```

CLI flags: required `--nodes LIST`, `--replicas`, `--load-factor`, `--key`, `--keys LIST`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
