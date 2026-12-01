"""Single source of truth for the numbers that appear as *text* on a figure.

Every literal exponent, confidence interval and ratio that a generator prints
into a legend, a title or an annotation used to be typed into the generator by
hand.  When the audit moved those numbers in the manuscript, the panels kept
the old ones and the captions started contradicting the plots they sat over.

This module removes the hand-typing.  Generators ask for a formatted string;
the string is built from the committed record
``results/shared_analysis/floor_exponent.json`` (and
``results/shared_analysis/paired_coefficients.json`` where relevant), so a rerun of
the record regenerates the label.  Nothing here invents a value: if a key is
missing the caller's own fallback string is returned unchanged, and
``MISSING`` collects what was fallen back on so a run says so out loud.

Conventions carried by the record and therefore by these labels:
  * ``exponent``            OLS of log(excess) on log(tau), full six-tau grid,
                            per-tau matched straight-tow control, mean
                            aggregation.
  * ``ci_formation_cluster`` primary interval (formation-cluster,
                            multiplicity-weighted, paired across tau, 20000
                            draws, percentile 2.5/97.5).
  * ``control_depth_ratio`` turn-arm mean over control-arm mean, per tau; the
                            range over the grid is the "N-fold below" claim.
"""
from __future__ import annotations

import json
import os

ROOT = "/home/hadi/WorkSpace/Anholonomy"
RESULTS = os.path.join(ROOT, "results", "shared_analysis")

FLOOR_JSON = os.path.join(RESULTS, "floor_exponent.json")
PAIRED_JSON = os.path.join(RESULTS, "paired_coefficients.json")

# every key a generator asked for and did not get, so a run is auditable
MISSING: list[str] = []


def _load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


_FLOOR = _load(FLOOR_JSON)
_PAIRED = _load(PAIRED_JSON)


def _get(d, *keys):
    """Walk a nested dict; return None (and record the miss) if absent."""
    cur = d
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            MISSING.append("/".join(str(x) for x in keys))
            return None
        cur = cur[k]
    return cur


# ---------------------------------------------------------------------------
# floor exponents
# ---------------------------------------------------------------------------
def exponent(plant):
    """Point estimate of the floor exponent on 'reduced' or 'multibody'."""
    return _get(_FLOOR, plant, "exponent")


def exponent_ci(plant, kind="ci_formation_cluster"):
    return _get(_FLOOR, plant, kind)


def exponent_label(plant, fallback, digits=3, ci_digits=None,
                   kind="ci_formation_cluster", symbol="p"):
    """``p=1.077\\,[1.077,1.078]`` as a math-mode fragment (no $ delimiters).

    ``fallback`` is returned verbatim if the record does not carry the plant,
    so a generator still draws (with its old literal) rather than crashing.
    """
    p = exponent(plant)
    ci = exponent_ci(plant, kind)
    if p is None or ci is None or len(ci) != 2:
        return fallback
    cd = digits if ci_digits is None else ci_digits
    return (f"{symbol}={p:.{digits}f}\\,[{ci[0]:.{cd}f},{ci[1]:.{cd}f}]")


def range_dependence(plant, key="dropped_endpoint_min"):
    return _get(_FLOOR, plant, "range_dependence", key)


# ---------------------------------------------------------------------------
# the straight-tow control depth (the "N-fold below" mechanism check)
# ---------------------------------------------------------------------------
def control_depth_range(plant):
    r = _get(_FLOOR, plant, "control_depth_ratio_range")
    if r is None or len(r) != 2:
        return None
    return (min(r), max(r))


def control_depth_label(plant, fallback, digits=1):
    """``18.8\\text{–}21.2\\times`` as a math-mode fragment.

    The dash is a literal en dash rather than ``--``: these fragments are
    rendered by matplotlib's mathtext, which has no TeX ligature pass and
    would print two hyphens.
    """
    r = control_depth_range(plant)
    if r is None:
        return fallback
    return f"{r[0]:.{digits}f}\\text{{–}}{r[1]:.{digits}f}\\times"


def control_depth_text(plant, fallback, digits=1):
    """Same range for plain (non-math) text, e.g. HTML."""
    r = control_depth_range(plant)
    if r is None:
        return fallback
    return f"{r[0]:.{digits}f}–{r[1]:.{digits}f}×"


# ---------------------------------------------------------------------------
# cross-plant equivalence test
# ---------------------------------------------------------------------------
def cross_plant():
    d = _get(_FLOOR, "cross_plant")
    return d if isinstance(d, dict) else None


def cross_plant_label(fallback, digits=3):
    """``+0.020\\,[-0.017,+0.059]`` as a math-mode fragment."""
    cp = cross_plant()
    if not cp:
        return fallback
    diff, ci = cp.get("difference"), cp.get("ci")
    if diff is None or not ci or len(ci) != 2:
        MISSING.append("cross_plant/difference|ci")
        return fallback
    return (f"{diff:+.{digits}f}\\,[{ci[0]:+.{digits}f},{ci[1]:+.{digits}f}]")


def cross_plant_text(fallback, digits=3):
    cp = cross_plant()
    if not cp:
        return fallback
    diff, ci = cp.get("difference"), cp.get("ci")
    if diff is None or not ci or len(ci) != 2:
        return fallback
    return (f"{diff:+.{digits}f} [{ci[0]:+.{digits}f}, "
            f"{ci[1]:+.{digits}f}]").replace("+-", "−")


def equivalence_band(fallback=(-0.2, 0.2)):
    cp = cross_plant()
    if not cp or "equivalence_band" not in cp:
        return fallback
    return tuple(cp["equivalence_band"])


# ---------------------------------------------------------------------------
# paired coefficients (wpa/wp2 records)
# ---------------------------------------------------------------------------
def paired_fit(arm, key):
    return _get(_PAIRED, "arms", arm, "fit", key)


def paired_ci(arm, key):
    return _get(_PAIRED, "arms", arm, "ci_bootstrap", key)


def paired_label(arm, key, fallback, digits=3):
    v, ci = paired_fit(arm, key), paired_ci(arm, key)
    if v is None or not ci or len(ci) != 2:
        return fallback
    return f"{v:.{digits}f}\\,[{ci[0]:.{digits}f},{ci[1]:.{digits}f}]"


# ---------------------------------------------------------------------------
# equation / theorem numbers, so a figure never hard-codes "(12)"
# ---------------------------------------------------------------------------
AUX = os.path.join(ROOT, "generated", "latex", "02_blind_harbor_tase", "Main.aux")


def eqnum(label, fallback):
    """The printed number of ``\\label{<label>}`` from the manuscript's .aux.

    Figures that name an equation by number go stale the moment an equation is
    inserted above it; the .aux is what the document itself resolved, so it is
    the only honest source.  Falls back (and records the miss) if the paper has
    not been built.
    """
    try:
        with open(AUX) as fh:
            aux = fh.read()
    except OSError:
        MISSING.append(f"aux/{label}")
        return fallback
    import re
    m = re.search(r"\\newlabel\{" + re.escape(label) + r"\}\{\{([^}]*)\}", aux)
    if not m:
        MISSING.append(f"aux/{label}")
        return fallback
    return m.group(1)


def report_missing(where=""):
    """Print (once per run) whatever fell back, so a stale label is visible."""
    if MISSING:
        uniq = sorted(set(MISSING))
        print(f"[_records] {where} fell back to hard-coded text for: "
              + ", ".join(uniq))
    return list(MISSING)
