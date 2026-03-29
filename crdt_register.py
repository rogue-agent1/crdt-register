#!/usr/bin/env python3
"""CRDT registers — Last-Writer-Wins and Multi-Value."""
import time, sys

class LWWRegister:
    def __init__(self):
        self.value = None
        self.timestamp = 0
    def set(self, value, ts=None):
        ts = ts or time.time()
        if ts > self.timestamp:
            self.value = value
            self.timestamp = ts
    def get(self):
        return self.value
    def merge(self, other):
        if other.timestamp > self.timestamp:
            self.value = other.value
            self.timestamp = other.timestamp
    def __repr__(self):
        return f"LWW({self.value}, t={self.timestamp})"

class MVRegister:
    """Multi-value register — keeps concurrent values."""
    def __init__(self):
        self.values = {}  # (node, counter) -> value
    def set(self, node, value):
        # Remove node's old values, add new
        self.values = {k: v for k, v in self.values.items() if k[0] != node}
        counter = max((c for n, c in self.values.keys() if True), default=0) + 1
        self.values[(node, counter)] = value
    def get(self):
        return list(set(self.values.values()))
    def merge(self, other):
        self.values.update(other.values)
    def __repr__(self):
        return f"MV({self.get()})"

if __name__ == "__main__":
    print("=== LWW Register ===")
    a, b = LWWRegister(), LWWRegister()
    a.set("alice", 1); b.set("bob", 2)
    print(f"A: {a}, B: {b}")
    a.merge(b); b.merge(a)
    print(f"After merge: A={a.get()}, B={b.get()}")
    print(f"\n=== MV Register ===")
    ma, mb = MVRegister(), MVRegister()
    ma.set("A", "red"); mb.set("B", "blue")
    print(f"A: {ma}, B: {mb}")
    ma.merge(mb)
    print(f"Concurrent values: {ma.get()}")
    ma.set("A", "green")
    print(f"After A resolves: {ma.get()}")
