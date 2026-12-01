"""Enumerate a two-page trace projection and the three-access affine test.

A failure is an exact count inconsistent with the indicated TV distance.
The toy router transfers IDs in two public radix stages. The copy projection
uses one current copy per visit and one leaf per copy. It tests the setup
linkage mechanism, not a full Path ORAM or the asymptotic failure probability.
"""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from random import Random

from check_packed_label_routing import Epoch, Layer


def route(items, dest, label, trace, cap=2):
    buckets = [[item] for item in items]
    for bit in (1, 2):
        out = [[] for _ in buckets]
        for base in range(4):
            if base & bit:
                continue
            switch = (base, base | bit)
            for src in switch:
                for slot in range(cap):
                    trace.append((label, bit, 'R', src, slot))
                for item in buckets[src]:
                    out[base | (dest[item] & bit)].append(item)
            if any(len(out[i]) > cap for i in switch):
                return None
            for dst in switch:
                for slot in range(cap):
                    trace.append((label, bit, 'W', dst, slot))
        buckets = out
    return [bucket[0] for bucket in buckets]


def distance(left, right):
    return sum(abs(Fraction(left[k], left.total()) - Fraction(right[k], right.total()))
               for k in left.keys() | right.keys()) / 2


def laws(ids, scatter=False, expose_initial=False, cap=2):
    joint, online = Counter(), Counter()
    for perm in permutations(range(4)):
        trace = []
        physical = route(range(4), perm, 'place', trace, cap)
        if physical is None:  # Deliberately examine the successful conditional law.
            continue
        logical = route(physical, range(4), 'invert', trace)
        assert logical == list(range(4))
        if scatter:
            trace.extend(('scatter', 'W', dest) for dest in perm)
        else:
            assert route(logical, perm, 'populate', trace) == physical
        for leaves in product(range(2), repeat=4):
            for dummy in product(range(2), repeat=2):
                setup = tuple(trace) + (leaves[::2] if expose_initial else dummy)
                after = tuple((perm[i], leaves[i]) for i in ids)
                joint[setup, after] += 1
                online[after] += 1
    return joint, online


def gf8_mul(a, b):
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 8:
            a ^= 0b1011
    return result


class TwoListLayer(Layer):
    def __init__(self, values, b, epoch, rng):
        real = epoch // b
        super().__init__(values, b, real, rng)
        addresses = list(range(epoch + real))
        rng.shuffle(addresses)
        self.heads = [addresses[0], addresses[epoch] if real else None]
        self.records = {}
        for start, payloads in [(0, [None] * epoch), (epoch, self.pool.candidates)]:
            for j, payload in enumerate(payloads):
                following = addresses[start + j + 1] if j + 1 < len(payloads) else None
                self.records[addresses[start + j]] = (following, payload)
        del self.pool.candidates
        self.used = set()

    def candidate(self, time, phase):
        roll = int(phase == self.b - 1)
        address = self.heads[roll]
        assert address is not None and address not in self.used
        self.used.add(address)
        self.heads[roll], root = self.records[address]
        assert (root is not None) == bool(roll)
        return root


def check_allocator():
    schedules = set()
    for names in product(range(3), repeat=4):
        visits = [0] * 3
        used = [0, 0]
        sequence = []
        for page in names:
            visits[page] += 1
            real = int(visits[page] % 2 == 0)
            sequence.append((4 if real else 0) + used[real])
            used[real] += 1
        assert used[1] <= 2
        schedules.add(tuple(sequence))
    reference = None
    for schedule in schedules:
        hist = Counter(tuple(layout[i] for i in schedule) for layout in permutations(range(6)))
        if reference is None:
            reference = hist
        assert hist == reference
    assert len(schedules) == 5 and len(reference) == 360

    rng = Random(20261130)
    calls = 0
    for b in (2, 3, 5, 8):
        n = 7 * b + 1
        data = list(range(n))
        for pattern in ('same', 'sequential', 'burst', 'random'):
            epoch = Epoch(data, b, rng, layer_class=TwoListLayer)
            for t in range(n):
                if pattern == 'same':
                    key = n - 1
                elif pattern == 'sequential':
                    key = t
                elif pattern == 'burst':
                    # Prime all seven full pages to phase b-1, then roll them consecutively.
                    key = (t % 7) * b
                else:
                    key = rng.randrange(n)
                value = None if t % 3 == 0 else rng.randrange(1000)
                assert epoch.access(t, key, value) == data[key]
                if value is not None:
                    data[key] = value
                calls += 1
            assert epoch.layers[0].tree.extract(n, rng) == data
            assert all(len(layer.used) == n for layer in epoch.layers)
    print(f'two-list allocator: {len(schedules)} schedules, {calls} recursive accesses')


def main():
    check_allocator()
    # IDs (0,1) are consecutive copies of A. ID 2 is B's first copy.
    for options, expected in [({}, (0, 0)), ({'scatter': True}, (1, 0)),
                              ({'cap': 1}, (Fraction(1, 2), Fraction(1, 2)))]:
        hot = laws((0, 1), **options)
        cold = laws((0, 2), **options)
        observed = tuple(distance(a, b) for a, b in zip(hot, cold))
        print(options or 'padded router', 'joint and online TV', *observed)
        assert observed == expected
    # The first access to page A versus B, with the installation leaf exposed.
    bad_a = laws((0,), expose_initial=True)
    bad_b = laws((2,), expose_initial=True)
    assert distance(bad_a[0], bad_b[0]) == Fraction(1, 2)
    assert distance(bad_a[1], bad_b[1]) == 0

    affine = Counter(tuple(gf8_mul(a, x) ^ c for x in (0, 2, 4))
                     for a, c in product(range(8), repeat=2))
    fresh = Counter(product(range(8), repeat=3))
    assert distance(affine, fresh) == Fraction(7, 8)
    print('exposed initialization leaf TV 1/2; affine TV 7/8')


if __name__ == '__main__':
    main()
