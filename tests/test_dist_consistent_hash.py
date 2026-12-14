from dist_consistent_hash import ConsistentHashRing
from dist_consistent_hash.cli import main


def test_minimal_movement_on_add_remove():
    ring = ConsistentHashRing(replicas=50)
    for node in ["a", "b", "c"]:
        ring.add_node(node)
    for i in range(200):
        ring.assign(f"key-{i}")
    before = {f"key-{i}": ring.get_node(f"key-{i}") for i in range(200)}
    moved = ring.add_node("d")
    after = {k: ring.get_node(k) for k in before}
    changed = sum(1 for k in before if before[k] != after[k])
    assert changed <= moved + 25
    ring.remove_node("d")
    restored = {k: ring.get_node(k) for k in before}
    assert restored == before


def test_bounded_loads_and_replicas():
    ring = ConsistentHashRing(replicas=100, load_factor=1.25)
    for node in ["n1", "n2", "n3"]:
        ring.add_node(node)
    nodes = ring.get_nodes("some-key", count=3)
    assert set(nodes) == {"n1", "n2", "n3"}
    for i in range(90):
        ring.assign(f"k{i}")
    assert max(ring.load(n) for n in ring.nodes()) <= 45


def test_cli(capsys):
    assert main(["--nodes", "a,b,c", "--key", "hello", "--json"]) == 0
    assert '"node"' in capsys.readouterr().out
