"""Finite checks of one-probe epochs, page transfer and coded startup.

Exhaust small Feistel laws, adaptive query rules, and short probe lists.
Exercise fixed-trace rebuilds and boundary decoding with coded fields and an
updated private handle. Check the prefix-quota moments by exact enumeration.
A failed assertion identifies an incorrect finite identity or simulation.
The asymptotic statements are arguments in the notes, not tests of this script.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb
from random import Random


def feistel(x, q, functions):
    left, right = divmod(x, q)
    for function in functions:
        left, right = right, left ^ function[right]
    return left * q + right


def check_adaptive_law():
    q, domain = 2, range(4)
    states = list(permutations(domain, 2))
    functions = list(product(range(q), repeat=q))
    groups = list(product(functions, repeat=3))
    rows = {
        x: Counter(tuple(feistel(i, q, group) for i in x) for group in groups)
        for x in states
    }
    twice = {
        x: {y: sum(rows[x][z] * rows[z][y] for z in states) for y in states}
        for x in states
    }
    uniform = Fraction(1, len(states))
    eps = max(
        sum(abs(Fraction(rows[x][y], len(groups)) - uniform) for y in states) / 2
        for x in states
    )
    reverse_eps = max(
        sum(abs(Fraction(rows[x][y], len(groups)) - uniform) for x in states) / 2
        for y in states
    )
    assert reverse_eps == eps
    count, worst = 0, Fraction(0)
    for first in domain:
        for next_by_output in product([i for i in domain if i != first], repeat=4):
            law = [
                Fraction(twice[first, next_by_output[y0]][y0, y1], len(groups) ** 2)
                for y0, y1 in states
            ]
            assert sum(law) == 1 and min(law) >= (1 - 2 * eps) * uniform
            worst = max(worst, sum(abs(p - uniform) for p in law) / 2)
            count += 1
    return count, worst


def route(array, q, functions, digit_bits, inverse=False):
    trace = []
    banks = [array, [None] * len(array)]
    active = 0

    def transpose():
        nonlocal active
        for x, value in enumerate(banks[active]):
            dest = (x % q) * q + x // q
            trace.extend((('r', active, x), ('w', 1 - active, dest)))
            banks[1 - active][dest] = value
        active = 1 - active

    for fn in reversed(functions) if inverse else functions:
        if inverse:
            transpose()
        for shift in range(0, q.bit_length() - 1, digit_bits):
            width = min(digit_bits, q.bit_length() - 1 - shift)
            mask = (1 << width) - 1
            for right in range(q):
                for base in range(q):
                    if (base >> shift) & mask:
                        continue
                    cells = [(base + (v << shift)) * q + right for v in range(mask + 1)]
                    buf = [banks[active][i] for i in cells]
                    trace.extend(('r', active, i) for i in cells)
                    for v, cell in enumerate(cells):
                        banks[active][cell] = buf[v ^ ((fn[right] >> shift) & mask)]
                    trace.extend(('w', active, i) for i in cells)
        if not inverse:
            transpose()
    assert active == 0  # The construction uses an even number of rounds.
    return trace


def check_epochs():
    rng = Random(101)
    q, n, k = 8, 54, 10
    original = list(range(q * q))
    for digit_bits in (1, 2, 3):
        array, expected = original.copy(), original.copy()
        forward_trace = inverse_trace = None
        for epoch in range(7):
            functions = [[rng.randrange(q) for _ in range(q)] for _ in range(6)]
            trace = route(array, q, functions, digit_bits)
            assert forward_trace is None or trace == forward_trace
            forward_trace = trace
            assert all(array[feistel(i, q, functions)] == v for i, v in enumerate(expected))
            cache, seen = {}, set()
            for j in range(k):
                key = rng.randrange(n) if j % 3 else 0
                address = feistel(n + j if key in cache else key, q, functions)
                assert address not in seen
                seen.add(address)
                value = cache.get(key, array[address])
                assert value == expected[key]
                if (epoch + j) % 2:
                    value = rng.randrange(10_000)
                    expected[key] = value
                cache[key] = value
            trace = route(array, q, functions, digit_bits, inverse=True)
            assert inverse_trace is None or trace == inverse_trace
            inverse_trace = trace
            for x in range(len(array)):
                array[x] = cache.get(x, array[x])
            assert array == expected


def crossing_total(calls):
    if len(calls) == 1:
        return 0
    left, right = calls[:len(calls) // 2], calls[len(calls) // 2:]
    overlap = set(x for call in left for x in call) & set(x for call in right for x in call)
    return len(overlap) + crossing_total(left) + crossing_total(right)


def check_charges():
    options = [()] + list(product(range(2), repeat=1)) + list(product(range(2), repeat=2))
    for calls in product(options, repeat=4):
        last = {}
        charged = 0
        for i, call in enumerate(calls):
            for x in call:
                charged += x in last and last[x] != i
                last[x] = i
        assert charged == crossing_total(calls)
    return len(options) ** 4


def exchange(server, handles, page, field, word, new_mask):
    # Field zero travels entirely in the handle. Other fields share a server
    # mask. Updating the mask on every call forces right-side read-after-write.
    cells = [3 * page + i for i in range(3)]
    mask, first, second = [server[c] for c in cells]
    values = [handles[page], first ^ mask, second ^ mask]
    result = values[field]
    values[field] = word
    handles[page] = values[0]
    server[cells[0]], server[cells[1]], server[cells[2]] = (
        new_mask, values[1] ^ new_mask, values[2] ^ new_mask
    )
    return result, cells + cells


def check_decode():
    rng = Random(711)
    for _ in range(128):
        start = [rng.randrange(8) for _ in range(18)]
        old_handles = [rng.randrange(8) for _ in range(6)]
        server, handles = start.copy(), old_handles.copy()
        targets = list(product(range(3), range(3)))
        rng.shuffle(targets)
        fields = targets[:7]
        payload = [rng.randrange(8) for _ in fields]
        left = set()
        for (page, field), word in zip(fields, payload):
            _, cells = exchange(server, handles, page, field, word, rng.randrange(8))
            left.update(cells)
        # A left-only page must not need transmission. A right-only page must
        # read the original server state. The right side also revisits pages.
        _, cells = exchange(server, handles, 3, 0, 7, 1)
        left.update(cells)
        mid, mid_handles = server.copy(), handles.copy()
        right = set()
        reads = fields + [(4, 1)]
        tape = [rng.randrange(8) for _ in reads]
        actual = []
        for (page, field), mask in zip(reads, tape):
            answer, cells = exchange(server, handles, page, field, 0, mask)
            actual.append(answer)
            right.update(cells)
        patched, directory = start.copy(), old_handles.copy()
        for x in left & right:
            patched[x] = mid[x]
        for page, _ in fields:
            directory[page] = mid_handles[page]
        decoded = [exchange(patched, directory, p, f, 0, mask)[0]
                   for (p, f), mask in zip(reads, tape)]
        assert decoded == actual and decoded[:len(fields)] == payload


def check_quota():
    stages = [(2, Fraction(1, 8)), (4, Fraction(1, 16))]
    mean = [Fraction(0), Fraction(0)]
    second = [Fraction(0), Fraction(0)]
    cross = Fraction(0)
    for bits in product((0, 1), repeat=6):
        counts = [sum(bits[:2]), sum(bits[2:])]
        prob = Fraction(1)
        for x, (d, p) in zip(counts, stages):
            prob *= p ** x * (1 - p) ** (d - x)
        z = [comb(x, 2) for x in counts]
        for j in range(2):
            mean[j] += prob * z[j]
            second[j] += prob * z[j] ** 2
        cross += prob * z[0] * z[1]
    assert cross == mean[0] * mean[1]
    for i, (d, p) in enumerate(stages):
        assert mean[i] == comb(d, 2) * p ** 2
        ratio = sum(comb(2, j) * comb(d - 2, j) * p ** j for j in range(3))
        assert second[i] == mean[i] * ratio


def check_decoys():
    # Two possible hidden layouts; a query can surround its true address with
    # any subset of covers. The relocation test only uses their union.
    keys = range(3)
    tuples = list(permutations(keys, 2))
    seeds = [tuple(keys), (1, 2, 0)]
    options = [set(subset) for size in range(4) for subset in combinations(keys, size)]
    for first, second in product(options, repeat=2):
        covered = sum(
            any(layout[x] in first and layout[y] in second for layout in seeds)
            for x, y in tuples
        )
        assert covered <= len(seeds) * len(first) * len(second)
        cells = first | second
        movable = sum(
            any({layout[x], layout[y]} <= cells for layout in seeds)
            for x, y in tuples
        )
        assert movable <= len(seeds) * len(cells) ** 2


def check_coded_fibers():
    # Binary toy database with a private parity and four encoded server cells.
    # The nonlinear code may only fix a coordinate for some observed values.
    databases = list(product(range(2), repeat=4))
    subsets = [subset for size in range(5) for subset in combinations(range(4), size)]
    certificates = {}
    for seed in (0, 1):
        for subset in subsets:
            classes = {}
            for db in databases:
                x, y, z, t = db
                if seed:
                    cells = (x ^ y, y ^ z, z ^ t, t)
                else:
                    cells = (x & y, x | y, z ^ t, t)
                signature = (x ^ z,) + tuple(cells[i] for i in subset)
                classes.setdefault(signature, []).append(db)
            sizes = []
            for fiber in classes.values():
                fixed = {i for i in range(4) if len({db[i] for db in fiber}) == 1}
                assert len(fiber) <= 2 ** (4 - len(fixed))
                for db in fiber:
                    certificates[db, seed, subset] = fixed
                    sizes.append(len(fixed))
            for d in range(5):
                actual = Fraction(sum(size >= d for size in sizes), len(databases))
                assert actual <= Fraction(2 ** (1 + len(subset)), 2 ** d)
    # For the xor chain seed, a point query and reads of a chain
    # suffix suffice to recover a requested coordinate. Verify that all tuples
    # obtained this way are indeed contained in the fixed-coordinate set.
    for db in databases:
        for requested in permutations(range(4), 2):
            touched = {3}
            for key in requested:
                touched.update(range(key, 3))
            fixed = certificates[db, 1, tuple(sorted(touched))]
            assert set(requested) <= fixed


def check_noisy_certificates():
    # Condition on everything a short approximate decoder observes. Verify that
    # adapting the second address does not refine a fiber of initial states.
    dbs = list(product(range(4), repeat=3))
    groups = 0
    for tape, query in product(range(2), permutations(range(3), 2)):
        def encode(db):
            x, y, z = db
            return (x ^ y) & 1, (x, (y + z) % 4, z, int(x == y))

        by_trace = {}
        for db in dbs:
            hand, cells = encode(db)
            first = (query[0] + tape) % 4
            second = (query[1] + cells[first] + hand) % 4
            visited = tuple(sorted({first, second}))
            signature = (hand, tuple(cells[i] for i in visited))
            prediction = (cells[first], cells[second])
            by_trace.setdefault((visited, signature, prediction), set()).add(db)
        misses = noncovered = 0
        for (visited, signature, prediction), actual in by_trace.items():
            fiber = set()
            for db in dbs:
                hand, cells = encode(db)
                if (hand, tuple(cells[i] for i in visited)) == signature:
                    fiber.add(db)
            assert actual == fiber
            covered = all(
                4 * max(Counter(db[i] for db in fiber).values()) >= 3 * len(fiber)
                for i in query
            )
            errors = sum(tuple(db[i] for i in query) != prediction for db in fiber)
            if not covered:
                noncovered += len(fiber)
                assert 4 * errors >= len(fiber)
            misses += errors
        assert noncovered <= 4 * misses
        groups += len(by_trace)
    return groups


if __name__ == '__main__':
    rules, worst_tv = check_adaptive_law()
    print(f'{rules} adaptive Feistel rules; exact worst TV {worst_tv}')
    check_epochs()
    print('21 fixed-trace epochs with mixed reads, writes and repeats')
    print(f'{check_charges()} four-call traces with exact crossing counts')
    check_decode()
    check_quota()
    print('128 coded boundary decodings and exact two-level quota moments passed')
    check_decoys()
    check_coded_fibers()
    print('64 pairs of decoy sets and 32 encoded fiber partitions checked')
    print(f'{check_noisy_certificates()} adaptive bounded-error fiber cases checked')
