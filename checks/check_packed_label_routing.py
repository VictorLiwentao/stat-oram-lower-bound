"""Finite checks for notes/packed-label-routing.md.

Verify small instances of the two-leg router and the packed, recursive scalar
tree including epoch extraction. An assertion indicates a violated invariant
or an answer differing from ordinary RAM. An Overflow denotes exceeding a
routing capacity in the intentionally small toy parameters. Token IDs, a copy-use set, and the
Python RAM containers are test instrumentation. These runs do not establish
statistical security, tail bounds, or the asymptotic probe count.
"""
import argparse
from dataclasses import dataclass
from itertools import permutations, product
from random import Random


class Overflow(Exception):
    pass


def pow2_at_least(n):
    return 1 << (n - 1).bit_length()


def radix_leg(buckets, targets, capacity, digit_bits):
    """Route dictionary keys to their indicated buckets using binary digits."""
    height = (len(buckets) - 1).bit_length()
    for start in range(0, height, digit_bits):
        mask = ((1 << min(digit_bits, height - start)) - 1) << start
        out = [[] for _ in buckets]
        for switch in range(len(buckets)):
            if switch & mask:
                continue
            members = [switch | digit for digit in range(0, mask + 1, 1 << start)]
            for source in members:
                for key in buckets[source]:
                    out[switch | (targets[key] & mask)].append(key)
            if any(len(out[i]) > capacity for i in members):
                raise Overflow
        buckets = out
    return buckets


def route(source_slots, destination, output_length, rng, u, digit_bits=2):
    """Input slots carry unique keys or None. Destination maps keys to slots."""
    length = max(len(source_slots), output_length)
    count = pow2_at_least(max(1, (length + u - 1) // u))
    buckets = [[] for _ in range(count)]
    for slot, key in enumerate(source_slots):
        if key is not None:
            buckets[slot // u].append(key)
    intermediate = {key: rng.randrange(count) for key in destination}
    buckets = radix_leg(buckets, intermediate, 4 * u, digit_bits)
    final = {key: dest // u for key, dest in destination.items()}
    buckets = radix_leg(buckets, final, 4 * u, digit_bits)
    out = [None] * output_length
    for index, bucket in enumerate(buckets):
        for key in bucket:
            slot = destination[key]
            assert index == slot // u and out[slot] is None
            out[slot] = key
    return out


@dataclass(frozen=True)
class Token:
    identity: tuple
    leaf: int


@dataclass
class Handle:
    previous: int
    current: int
    phase: int
    selectors: list


class Pool:
    def __init__(self, pages, width, epoch, leaves, rng):
        b = width
        tables = 2 * pages + epoch
        total = 2 * b * tables
        u = 8
        count = pow2_at_least((total + u - 1) // u)
        buckets = [[] for _ in range(count)]
        for key in range(total):
            buckets[key // u].append(key)
        targets = [rng.randrange(count) for _ in range(total)]
        buckets = radix_leg(buckets, targets, 4 * u, 2)
        physical = []
        for bucket in buckets:
            if len(bucket) > 4 * u:
                raise Overflow
            padded = bucket + [None] * (4 * u - len(bucket))
            rng.shuffle(padded)
            physical.extend(padded)
        addresses = {key: slot for slot, key in enumerate(physical) if key is not None}
        # Route the keys back to ID order carrying each original physical address.
        logical = route(physical, {key: key for key in addresses}, total, rng, u)
        assert logical == list(range(total))
        records = {}
        roots = []
        self.initial = []
        self.handles = []
        for table in range(tables):
            start = 2 * b * table
            vector = tuple(Token((table, j), rng.randrange(leaves)) for j in range(2 * b))
            roots.append(addresses[start])
            for j in range(2 * b):
                successor = addresses[start + j + 1] if j + 1 < 2 * b else None
                records[start + j] = (vector, successor)
            if table < 2 * pages:
                if table % 2 == 0:
                    self.initial.extend(vector[:b])
                else:
                    previous = addresses[start - b]
                    self.handles.append(Handle(previous, roots[-1], 0,
                                               [(False, j) for j in range(b)]))
        final = route(logical, addresses, len(physical), rng, u)
        assert physical == final
        self.copies = [None if key is None else records[key] for key in final]
        self.candidates = roots[2 * pages:]
        self.used = set()

    def consume(self, slot):
        assert slot not in self.used
        self.used.add(slot)
        return self.copies[slot]


@dataclass
class Record:
    key: int
    token: Token
    value: object


class ScalarTree:
    def __init__(self, leaves):
        self.leaves = leaves
        self.tree = [[] for _ in range(2 * leaves)]
        self.stash = []
        self.retired = set()

    def path(self, leaf):
        bucket = self.leaves + leaf
        nodes = []
        while bucket:
            nodes.append(bucket)
            bucket //= 2
        return nodes

    def open(self, old_leaf):
        path = self.path(old_leaf)
        for node in reversed(path):
            self.stash.extend(self.tree[node])
            self.tree[node] = []
        return path

    def close(self, path):
        for level, node in enumerate(path):
            keep = []
            for rec in sorted(self.stash, key=lambda item: item.key):
                eligible = (self.leaves + rec.token.leaf) >> level == node
                if eligible and len(self.tree[node]) < 5:
                    self.tree[node].append(rec)
                else:
                    keep.append(rec)
            self.stash = keep

    def exchange(self, key, old, new, update):
        assert old.identity not in self.retired
        self.retired.add(old.identity)
        path = self.open(old.leaf)
        found = [rec for rec in self.stash if rec.key == key]
        assert len(found) == 1 and found[0].token == old
        rec = found[0]
        rec.value = update(rec.value)
        rec.token = new
        self.close(path)

    def extract(self, n, rng):
        slots = []
        for bucket in self.tree[1:]:
            slots.extend(bucket + [None] * (5 - len(bucket)))
        slots.extend(self.stash + [None] * (self.leaves - len(self.stash)))
        payloads = {}
        keys = []
        for rec in slots:
            if rec is None or rec.key >= n:
                keys.append(None)
            else:
                assert rec.key not in payloads
                payloads[rec.key] = rec.value
                keys.append(rec.key)
        out = route(keys, {key: key for key in payloads}, n, rng, u=8)
        assert out == list(range(n))
        return [payloads[key] for key in out]


class Layer:
    def __init__(self, values, b, epoch, rng):
        pages = (len(values) + b - 1) // b
        fields = pages * b
        leaves = pow2_at_least(fields)
        self.b = b
        self.pool = Pool(pages, b, epoch, leaves, rng)
        self.tree = ScalarTree(leaves)
        for key, value in enumerate(values + [None] * (fields - len(values))):
            path = self.tree.open(rng.randrange(leaves))
            self.tree.stash.append(Record(key, self.pool.initial[key], value))
            self.tree.close(path)

    def candidate(self, time, phase):
        return self.pool.candidates[time]

    def point(self, time, key, handle, update):
        b = self.b
        page, target = divmod(key, b)
        r = handle.phase
        current, cnext = self.pool.consume(handle.current)
        previous, pnext = self.pool.consume(handle.previous)
        candidate = self.candidate(time, r)
        vectors = (previous, current)
        selectors = handle.selectors.copy()
        for field, offset, operation in ((target, 2 * r, update),
                                         (r, 2 * r + 1, lambda value: value)):
            is_current, index = selectors[field]
            old = vectors[is_current][index]
            self.tree.exchange(page * b + field, old, current[offset], operation)
            selectors[field] = (True, offset)
        if r + 1 < b:
            return Handle(pnext, cnext, r + 1, selectors)
        assert all(is_current for is_current, _ in selectors)
        return Handle(cnext, candidate, 0, [(False, slot) for _, slot in selectors])


class Epoch:
    def __init__(self, data, b, rng, layer_class=Layer):
        self.layers = []
        self.b = b
        values = data
        while True:
            layer = layer_class(values, b, len(data), rng)
            self.layers.append(layer)
            values = layer.pool.handles
            if len(values) == 1:
                self.root = values[0]
                break

    def access(self, time, key, replacement):
        answer = []

        def descend(level, field, handle):
            def update(value):
                if level:
                    return descend(level - 1, key // self.b ** (level - 1), value)
                answer.append(value)
                return value if replacement is None else replacement

            return self.layers[level].point(time, field, handle, update)

        top = len(self.layers) - 1
        self.root = descend(top, key // self.b ** top, self.root)
        assert len(answer) == 1
        return answer[0]


def check_router(rng):
    for perm in permutations(range(5)):
        keys = [None, 4, 0, None, 1, 2, 3]
        out = route(keys, dict(enumerate(perm)), 5, rng, u=2, digit_bits=1)
        assert all(out[dest] == key for key, dest in enumerate(perm))
    # Force a real intermediate overflow with an overloaded first output.
    try:
        radix_leg([[i] for i in range(8)], [0] * 8, 4, 2)
    except Overflow:
        pass
    else:
        raise AssertionError('overflow was not detected')


def check_exchangeability():
    # Exact counts for three named copies, two buckets, two distinct slots each.
    # Each accepted target assignment has occupancy 2+1, hence four equally
    # likely choices of within-bucket injections.
    hist = {}
    for targets in product(range(2), repeat=3):
        groups = [[i for i, bucket in enumerate(targets) if bucket == j]
                  for j in range(2)]
        if max(map(len, groups)) > 2:
            continue
        for left, right in product(permutations((0, 1), len(groups[0])),
                                   permutations((2, 3), len(groups[1]))):
            mapping = dict(zip(groups[0] + groups[1], left + right))
            for ids in permutations(range(3), 2):
                pair = tuple(mapping[i] for i in ids)
                bins = hist.setdefault(ids, {})
                bins[pair] = bins.get(pair, 0) + 1
    assert len(hist) == 6 and all(counts == hist[(0, 1)] for counts in hist.values())


def check_log_recovery(rng):
    # Interrupt while ancestor paths are privately suspended. Abandon all
    # partially updated trees and replay only the committed logical writes.
    for which in ('before descent', 'suspended paths', 'after exchanges'):
        n, b = 12, 3
        baseline = list(range(n))
        reference = baseline.copy()
        epoch = Epoch(baseline, b, rng)
        log = []
        for t in range(7):
            key = (t + 2) % 4
            value = 100 + t if t % 2 == 0 else None
            assert epoch.access(t, key, value) == reference[key]
            if value is not None:
                reference[key] = value
            log.append((key, value))
        interrupted_key, interrupted_value = 2, 700
        if which == 'suspended paths':
            def fail_after_read(*args):
                raise Overflow
            epoch.layers[0].tree.close = fail_after_read
            try:
                epoch.access(7, interrupted_key, interrupted_value)
            except Overflow:
                pass
            else:
                raise AssertionError('nested failure did not occur')
        elif which == 'after exchanges':
            epoch.access(7, interrupted_key, interrupted_value)
        for key, value in log:
            if value is not None:
                baseline[key] = value
        assert baseline == reference
        baseline[interrupted_key] = interrupted_value
        reference[interrupted_key] = interrupted_value
        assert baseline == reference


def run(seed):
    rng = Random(seed)
    check_router(rng)
    check_exchangeability()
    check_log_recovery(rng)
    calls = 0
    for n, b in [(9, 2), (28, 3), (53, 4), (65, 5)]:
        reference = [rng.getrandbits(16) for _ in range(n)]
        baseline = reference.copy()
        for workload in ('hot', 'scan', 'neighbours', 'random'):
            epoch = Epoch(baseline, b, rng)
            for t in range(n):
                if workload == 'hot':
                    key = n - 1
                elif workload == 'scan':
                    key = t
                elif workload == 'neighbours':
                    key = t % b
                else:
                    key = rng.randrange(n)
                replacement = None if t % 3 == 1 else rng.getrandbits(16)
                assert epoch.access(t, key, replacement) == reference[key]
                if replacement is not None:
                    reference[key] = replacement
                calls += 1
            for layer in epoch.layers:
                assert len(layer.pool.used) == len(layer.tree.retired) == 2 * n
            baseline = epoch.layers[0].tree.extract(n, rng)
            assert baseline == reference
    print(f'seed={seed}: router, placement law, log recovery, {calls} recursive operations'
          ' and 16 epoch extractions passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=20261129)
    run(parser.parse_args().seed)
