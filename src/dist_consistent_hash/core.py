"""Consistent hashing ring with virtual nodes and bounded loads."""

from __future__ import annotations

import bisect
import hashlib
import math


def _hash(value):
    return int(hashlib.sha256(str(value).encode()).hexdigest()[:16], 16)


class ConsistentHashRing:
    def __init__(self, replicas=100, load_factor=1.25):
        if replicas < 1:
            raise ValueError("replicas must be positive")
        self.replicas = int(replicas)
        self.load_factor = float(load_factor)
        self._ring = {}
        self._sorted = []
        self._nodes = set()
        self._placements = {}
        self._loads = {}

    def _rebuild(self):
        self._sorted = sorted(self._ring)

    def add_node(self, node):
        node = str(node)
        if node in self._nodes:
            return 0
        self._nodes.add(node)
        self._loads.setdefault(node, 0)
        for i in range(self.replicas):
            self._ring[_hash(f"{node}#{i}")] = node
        self._rebuild()
        moved = 0
        if self._placements:
            for key in list(self._placements):
                new = self.get_node(key)
                if new != self._placements[key]:
                    self._loads[self._placements[key]] -= 1
                    self._loads[new] = self._loads.get(new, 0) + 1
                    self._placements[key] = new
                    moved += 1
            total = len(self._placements)
            for node_id in list(self._nodes):
                if self._loads.get(node_id, 0) > self._capacity(total):
                    # shed spillover keys to their next clockwise nodes
                    for key, owner in list(self._placements.items()):
                        if owner == node_id and self._loads[node_id] > self._capacity(total):
                            alt = self._next_under_capacity(key, total)
                            if alt and alt != node_id:
                                self._loads[node_id] -= 1
                                self._loads[alt] += 1
                                self._placements[key] = alt
                                moved += 1
        return moved

    def remove_node(self, node):
        node = str(node)
        if node not in self._nodes:
            return 0
        self._nodes.discard(node)
        for i in range(self.replicas):
            self._ring.pop(_hash(f"{node}#{i}"), None)
        self._rebuild()
        moved = 0
        for key, owner in list(self._placements.items()):
            if owner == node:
                new = self.get_node(key)
                self._loads[node] = self._loads.get(node, 0) - 1
                self._loads[new] = self._loads.get(new, 0) + 1
                self._placements[key] = new
                moved += 1
        self._loads.pop(node, None)
        return moved

    def _capacity(self, total_keys):
        if not self._nodes:
            return math.inf
        return math.ceil(self.load_factor * total_keys / len(self._nodes))

    def _clockwise_nodes(self, key):
        if not self._sorted:
            return []
        start = bisect.bisect(self._sorted, _hash(key))
        order = []
        seen = set()
        positions = self._sorted[start:] + self._sorted[:start]
        for position in positions:
            node = self._ring[position]
            if node not in seen:
                seen.add(node)
                order.append(node)
                if len(order) == len(self._nodes):
                    break
        return order

    def _next_under_capacity(self, key, total_keys):
        capacity = self._capacity(total_keys)
        for node in self._clockwise_nodes(key):
            if self._loads.get(node, 0) < capacity:
                return node
        return None

    def get_node(self, key):
        order = self._clockwise_nodes(key)
        return order[0] if order else None

    def get_nodes(self, key, count=1):
        return self._clockwise_nodes(key)[:count]

    def assign(self, key):
        if key in self._placements:
            return self._placements[key]
        total = len(self._placements) + 1
        node = self._next_under_capacity(key, total) or self.get_node(key)
        if node is None:
            raise ValueError("ring has no nodes")
        self._placements[key] = node
        self._loads[node] = self._loads.get(node, 0) + 1
        return node

    def release(self, key):
        node = self._placements.pop(key, None)
        if node is not None:
            self._loads[node] = max(0, self._loads.get(node, 0) - 1)
        return node

    def load(self, node):
        return self._loads.get(str(node), 0)

    def nodes(self):
        return sorted(self._nodes)
