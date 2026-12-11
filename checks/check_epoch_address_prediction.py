"""Exact finite checks for the two epoch-address arguments.

Assertions detect a bad forcing witness, a sampling variance bound violation,
an incorrect age charge, or a reconstruction failure. This is finite evidence,
not a proof of the asymptotic claims. Enumeration uses no random seed.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product


def subsets(items):
    items = tuple(items)
    for size in range(len(items) + 1):
        for subset in combinations(items, size):
            yield frozenset(subset)


def answer_addresses(memory):
    # The second pointer chooses one of two more pointers. The last probe
    # depends only on the first word and can have a short certificate.
    middle = 1 + memory[0]
    return (0, middle, 3 + memory[middle], 5 + memory[0])


def check_forcing():
    images = list(product(range(2), repeat=7))
    for image in images:
        actual = answer_addresses(image)
        forced = {}
        for known in subsets(actual):
            completions = [other for other in images if all(
                other[i] == image[i] for i in known)]
            forced[known] = set.intersection(
                *(set(answer_addresses(other)) for other in completions))
            assert forced[known] <= set(actual)

        def rank(address):
            for length in range(len(actual)):
                for chain in permutations(set(actual) - {address}, length):
                    if all(y in forced[frozenset(chain[:j])]
                           for j, y in enumerate(chain)):
                        if address in forced[frozenset(chain)]:
                            return length
            raise AssertionError('missing forcing witness')

        assert [rank(address) for address in actual] == [0, 1, 2, 1]
    return len(images)


def check_shared_prefix():
    # Three routing bits select one slot in each of two disjoint pairs.
    def probes(image):
        choice = image[0] ^ image[1] ^ image[2]
        return (0, 1, 2, 3 + choice, 5 + choice)

    for image in product(range(2), repeat=7):
        path = probes(image)
        for target in path[3:]:
            for known in subsets(set(path) - {target}):
                # Altering one omitted prefix input suffices. The suffix
                # values never affect the routing decision.
                for bit in {0, 1, 2} - known:
                    changed = list(image)
                    changed[bit] ^= 1
                    assert target not in probes(changed)
            assert all(target in probes(image[:3] + tail)
                       for tail in product(range(2), repeat=4))


def check_variance():
    # Rows are witness chains. Tokens below are independent version marks.
    # Reversing two marks tests shared marks in different positions.
    pool = list(permutations(range(4), 2))
    probability = Fraction(1, 3)
    experiments = 0
    weighted_masks = [(mask, probability ** len(mask) *
                       (1 - probability) ** (4 - len(mask)))
                      for mask in subsets(range(4))]
    for chains in combinations(pool, 4):
        mean = len(chains) * probability ** 2
        variance = sum(weight * (sum(set(chain) <= mask for chain in chains)
                                 - mean) ** 2 for mask, weight in weighted_masks)
        # First intersection j in the first chain controls the overlap.
        bound = Fraction(0)
        for first, second in product(chains, repeat=2):
            shared = set(first) & set(second)
            if shared:
                first_hit = min(first.index(mark) for mark in shared)
                assert len(shared) <= len(first) - first_hit
                bound += probability ** (len(first) + first_hit)
        assert variance <= bound
        # The multiplicity estimate is over the position in the first chain.
        grouped = sum(2 * max(Counter(row[j] for row in chains).values())
                      * len(chains) * probability ** (2 + j) for j in range(2))
        assert bound <= grouped
        experiments += 1
    return experiments


def check_age_and_replay():
    # Initial encoded pairs store two values via their xor and a mask.
    # Every trial updates the first word privately before using it again.
    epochs = 0
    for values in product(range(2), repeat=3):
        for masks in product(range(2), repeat=3):
            initial = [0] * 8
            at_boundary = initial.copy()
            for x in range(3):
                at_boundary[2 * x] = values[x] ^ masks[x]
                at_boundary[2 * x + 1] = masks[x]
            at_boundary[6] = 1  # post-answer maintenance cell
            for gap_key in range(3):
                gap = {2 * gap_key: values[gap_key], 2 * gap_key + 1: 0}
                for prior_key in range(3):
                    earlier = {2 * prior_key: 1 ^ values[prior_key],
                               2 * prior_key + 1: 1}
                    for key in range(3):
                        through_answer = {2 * key, 2 * key + 1}
                        observable = through_answer | {6}
                        counted = observable - gap.keys() - earlier.keys()
                        assert 6 in counted
                        hot = {1, 3}
                        needed = (counted & through_answer) - hot
                        assert 6 not in needed
                        reconstructed = initial.copy()
                        for i in needed | hot:
                            reconstructed[i] = at_boundary[i]
                        for i, word in (gap | earlier).items():
                            reconstructed[i] = word
                        address = 2 * key
                        reconstructed[address] ^= 1
                        recovered = 1 ^ reconstructed[address] ^ reconstructed[address + 1]
                        assert recovered == values[key]
                        epochs += 1
    return epochs


def check_offsets():
    horizon = 300
    possible_ages = set()
    for k, gap, block in [(5, 1, 2), (50, 12, 7)]:
        multiplicities = Counter()
        ages = set()
        for offset in range(2 * k):
            for start in range(offset, horizon - 2 * k + 1, 2 * k):
                for time in range(start + k + gap, start + k + gap + block):
                    multiplicities[time] += 1
                    ages.update(time - prior for prior in range(start, start + k))
        assert max(multiplicities.values()) == block
        assert min(ages) >= gap and max(ages) <= 2 * k
        assert possible_ages.isdisjoint(ages)
        possible_ages.update(ages)


if __name__ == '__main__':
    print('forcing images', check_forcing())
    check_shared_prefix()
    print('shared-mark experiments', check_variance())
    print('coded replay cases', check_age_and_replay())
    check_offsets()
    print('offset multiplicities and disjoint probe ages passed')
