"""Exact minimum set cover, branch and bound over bit masks.

Each instance: universe of U <= 40 elements, M <= 64 subsets.  Subsets are
Python ints used as bit masks.  The search branches on the uncovered
element covered by the fewest subsets (most-constrained first), prunes with
a packing lower bound (uncovered elements no single subset covers two of
each need their own subset) and the ceiling bound, and memoises the best
depth at which each uncovered mask was reached.  A greedy cover seeds the
upper bound; dominated and duplicate subsets are dropped first.
"""

import os
import sys

sys.setrecursionlimit(10000)


def _prune_masks(masks):
    """Drop empty, duplicate and dominated masks (subset of another)."""
    uniq = sorted(set(m for m in masks if m), key=lambda m: -m.bit_count())
    kept = []
    for m in uniq:
        if not any(m | k == k for k in kept):
            kept.append(m)
    return kept


def _greedy(uncovered, masks):
    count = 0
    while uncovered:
        best = max(masks, key=lambda m: (m & uncovered).bit_count())
        gain = (best & uncovered).bit_count()
        if gain == 0:
            return 10 ** 9
        uncovered &= ~best
        count += 1
    return count


def solve_one(universe, masks):
    """Minimum number of masks covering universe, or -1 if impossible."""
    union = 0
    for m in masks:
        union |= m
    if union & universe != universe:
        return -1
    masks = tuple(_prune_masks(masks))
    size = universe.bit_count()
    covering = [[] for _ in range(size)]
    for m in masks:
        rest = m
        while rest:
            bit = rest & -rest
            covering[bit.bit_length() - 1].append(m)
            rest ^= bit
    covering = tuple(tuple(opts) for opts in covering)
    # Scan elements fewest-options first when picking a branch element.
    order = tuple(sorted(range(size), key=lambda e: len(covering[e])))
    widest = masks[0].bit_count()
    best = [_greedy(universe, masks)]
    seen = {}

    def search(uncovered, depth):
        if not uncovered:
            if depth < best[0]:
                best[0] = depth
            return
        if depth + 1 >= best[0]:
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
        if depth + (-(-uncovered.bit_count() // widest)) >= best[0]:
            return
        # Branch on the uncovered element with fewest covering masks.
        options, fewest = None, 10 ** 9
        for e in order:
            if (uncovered >> e) & 1:
                opts = covering[e]
                if len(opts) < fewest:
                    options, fewest = opts, len(opts)
                    if fewest == 1:
                        break
        for m in options:
            search(uncovered & ~m, depth + 1)

    search(universe, 0)
    return best[0]


def solve(data):
    nums = list(map(int, data.split()))
    pos = 1
    out = []
    for _ in range(nums[0]):
        universe_size, subset_count = nums[pos], nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(subset_count):
            k = nums[pos]
            pos += 1
            mask = 0
            for e in nums[pos:pos + k]:
                mask |= 1 << e
            pos += k
            masks.append(mask)
        out.append(str(solve_one((1 << universe_size) - 1, masks)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(n for n in os.listdir(in_dir) if n.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as fh:
        answer = solve(fh.read())
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(answer)


if __name__ == "__main__":
    main()
