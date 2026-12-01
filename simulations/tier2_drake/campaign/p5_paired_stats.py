"""Paired bootstrap ratios for the Gate-1 arms, read back from campaign logs.

Kept as a script because the campaign prints per-seed lines under common random
numbers; the pairing is by seed index, so ratios are taken before averaging.
"""
import re
import sys

import numpy as np

METRICS = ("ANEES", "D", "drift")


def parse(path):
    cell = arm = None
    out = {}
    for ln in open(path):
        ln = ln.strip()
        m = re.match(r"==== cell: (\w+)", ln)
        if m:
            cell = m.group(1)
            continue
        m = re.match(r"-- arm: (\w+)", ln)
        if m:
            arm = m.group(1)
            continue
        m = re.match(r"seed (\d+): anees=([\d.]+) D=([\d.]+) drift=([\d.]+)", ln)
        if m:
            out.setdefault((cell, arm), []).append(
                tuple(float(x) for x in m.groups()[1:]))
    return out


def boot(ratios, rng, n=20000):
    draws = rng.choice(ratios, size=(n, len(ratios)))
    return np.percentile(np.exp(np.mean(np.log(draws), axis=1)), [2.5, 97.5])


def main(paths):
    data = {}
    for p in paths:
        data.update(parse(p))
    rng = np.random.default_rng(0)
    print(f"{'cell':<13}{'arm':<7}{'metric':<7}{'ratio vs base':>15}   95% CI")
    for cell in sorted({c for c, _ in data}):
        if (cell, "base") not in data:
            continue
        base = np.array(data[(cell, "base")])
        for arm in sorted({a for c, a in data if c == cell and a != "base"}):
            alt = np.array(data[(cell, arm)])
            n = min(len(alt), len(base))
            for i, name in enumerate(METRICS):
                r = alt[:n, i] / base[:n, i]
                lo, hi = boot(r, rng)
                g = float(np.exp(np.mean(np.log(r))))
                print(f"{cell:<13}{arm:<7}{name:<7}{g:>14.4f}x   "
                      f"[{lo:.4f}, {hi:.4f}]  n={n}")
            print()


if __name__ == "__main__":
    main(sys.argv[1:])
