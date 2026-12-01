"""Finite evidence for notes/dynamic-search-paths.md, not an ORAM lower-bound proof.

Enumerate node-key and leaf-oriented trees and interval searches, then test the marked-location
inequalities on exact finite probability spaces, including a rare leaking
prefix. A failed assertion identifies a violated inequality or counting step.
No sampling is used.
"""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import permutations
from math import log2


@cache
def trees(lo, hi):
    if lo == hi:
        return (None,)
    return tuple(
        (key, left, right)
        for key in range(lo, hi)
        for left in trees(lo, key)
        for right in trees(key + 1, hi)
    )


def search_path(tree, target):
    path = []
    while tree is not None:
        key, left, right = tree
        path.append(key)
        if key == target:
            return path
        tree = left if target < key else right
    raise AssertionError("target missing from tree")


def restrict(tree, lo, hi):
    if tree is None:
        return None
    key, left, right = tree
    if key < lo:
        return restrict(right, lo, hi)
    if key >= hi:
        return restrict(left, lo, hi)
    return key, restrict(left, lo, hi), restrict(right, lo, hi)


def check_trees(n):
    count = 0
    attained = False
    for tree in trees(0, n):
        paths = [search_path(tree, key) for key in range(n)]
        for lo in range(n):
            for hi in range(lo + 2, n + 1):
                length = hi - lo
                d = length.bit_length() - 1
                restricted = restrict(tree, lo, hi)
                short = 0
                for z in range(lo, hi):
                    inside = [key for key in paths[z] if lo <= key < hi]
                    assert inside == search_path(restricted, z)
                    short += len(inside) < d
                limit = 2 ** (d - 1) - 1
                assert short <= limit
                attained |= (d >= 2 and short == limit)
                count += 1
    assert attained
    return count


def leaf_cuts(tree, target):
    cuts = []
    while tree is not None:
        cut, left, right = tree
        cuts.append(cut)
        tree = left if target <= cut else right
    return cuts


def check_leaf_trees(n):
    count = 0
    # A BST shape on n-1 cuts becomes a full tree with n external leaves.
    for tree in trees(0, n - 1):
        paths = [leaf_cuts(tree, key) for key in range(n)]
        for cut in range(n - 1):
            common = [x for x, y in zip(paths[cut], paths[cut + 1]) if x == y]
            assert common[-1] == cut
        for lo in range(n):
            for hi in range(lo + 2, n + 1):
                d = (hi - lo).bit_length() - 1
                short = 0
                for z in range(lo, hi):
                    depth = sum(lo <= cut < hi - 1 for cut in paths[z])
                    short += depth < d
                assert short <= 2 ** (d - 1)
                count += 1
    return count


def tv(first, second):
    return sum(abs(first[x] - second[x]) for x in first.keys() | second.keys()) / 2


def check_maturity(n, use_hand, leak, mark, miss):
    # Common prefix v. At v=0 the locations form a uniform permutation.
    # At v=1 the entire arrangement is predictable. Failures can skip a read.
    states = tuple(permutations(range(n)))
    hand = n - 1 if use_hand else None
    expected_sigma = expected_q = expected_cost = Fraction(0)
    entropy = 0.0
    distances = [Fraction(0) for _ in range(n)]
    failures = [Fraction(0) for _ in range(n)]
    for v, prior, arrangements in [(0, 1 - leak, states), (1, leak, states[:1])]:
        mu = [Counter() for _ in range(n)]
        traces = [Counter() for _ in range(n)]
        weight = Fraction(1, len(arrangements))
        for state in arrangements:
            for z, location in enumerate(state):
                if mark(v, state, z):
                    mu[z][location] += weight
                failed = miss(v, state, z) and location != hand
                failures[z] += prior * weight * failed
                # A held target uses one dummy read. A failed read emits no probe.
                trace = () if failed else (0 if location == hand else location,)
                traces[z][trace] += weight

        sigma = sum(p * p for row in mu for p in row.values())
        expected_sigma += prior * sigma
        for z, row in enumerate(mu):
            q = sum(row.values())
            expected_q += prior * q
            entropy += sum(float(prior * p) * log2(q / p) for p in row.values())
            distances[z] += prior * tv(traces[0], traces[z])
        expected_cost += prior * sum(len(t) * p for t, p in traces[0].items())

    # All full trace laws include v, so the TV averages above are joint TVs.
    bound = expected_cost + int(use_hand) + n * (max(distances) + max(failures))
    assert expected_sigma <= bound
    if not expected_q:
        return 0.0
    # Test the stronger bound using the actual squared mass, before replacing
    # that mass by the probe-cost bound. Only the logarithms use floating point.
    rhs = expected_q * log2(expected_q ** 2 / (n * expected_sigma))
    assert entropy + 1e-12 >= max(0, rhs)
    return float(entropy - rhs)


def main():
    n = 8
    count = check_trees(n)
    print(f"{len(trees(0, n))} ordered trees, {count} interval restrictions checked")

    leaf_count = check_leaf_trees(n)
    print(f"{len(trees(0, n - 1))} leaf-oriented trees, {leaf_count} intervals checked")

    marks = (
        lambda v, state, z: True,
        lambda v, state, z: False,
        lambda v, state, z: (state[z] + z + v) % 3 != 0,
        lambda v, state, z: state[z] <= state[0] and z % 2 == v,
    )
    misses = (
        lambda v, state, z: False,
        lambda v, state, z: v == 1 and z == 2,
    )
    cases = 0
    for hand in (False, True):
        for leak in (Fraction(0), Fraction(1, 17), Fraction(1)):
            for mark in marks:
                for miss in misses:
                    check_maturity(4, hand, leak, mark, miss)
                    cases += 1
    assert abs(check_maturity(4, False, Fraction(0), marks[0], misses[0])) < 1e-12
    print(f"{cases} marked-location cases checked, including equality for uniform locations")


if __name__ == "__main__":
    main()
