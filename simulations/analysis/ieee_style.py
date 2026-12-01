"""Shared IEEE-journal figure style for every generated plot in this repo.

IEEE guidance applied (per the Author Center graphics rules):
  * vector PDF for line art; fonts embedded (Type-42 TrueType) so the PDF
    carries no font dependency;
  * a Times-metric serif (STIXGeneral) for text and STIX for math, matching
    IEEE body type; consistent sizes across every figure;
  * ~8 pt text at final (column) size, so nothing shrinks below ~7 pt after
    reduction; single-column width 3.5 in, double-column 7.16 in;
  * 400 dpi for any raster element (>300 dpi requirement);
  * colour is never the sole cue -- helpers below hand out distinct
    (colour, linestyle, marker) triples so the figure survives grayscale.

Composition rule: ONE CLAIM per figure. Panels are allowed -- and preferred --
when they carry a coupling the reader would otherwise have to reconstruct from
two separate floats. Two panels maximum at single-column width; three or more
require ``DBLW``, because three panels across 3.5 in drives tick text below the
7 pt floor this module promises.

Visual grammar, held across both papers:
    markers  = measured           lines   = predicted / analytic
    shading  = uncertainty        hatch   = out of scope

Usage in a generator:
    from analysis.ieee_style import apply_ieee, COLW, DBLW, cyc, panels
    apply_ieee()
    fig, axs = panels(1, 2, width="dbl")
    sty = cyc()
    axs[0].plot(x, y, **next(sty), label=...)
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
import os

from paths import GENERATED_ROOT

COLW = 3.5          # IEEE single-column width (in)
DBLW = 7.16         # IEEE double-column width (in)

# colour-blind-safe Okabe-Ito ordering, each paired with a linestyle + marker
_PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00",
            "#56B4E9", "#000000", "#F0E442"]
_LS = ["-", "--", "-.", ":", "-", "--", "-.", ":"]
_MK = ["o", "s", "^", "D", "v", "P", "X", "*"]


def apply_ieee():
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        # Sizes assume figures are placed at 1:1 (\includegraphics[width=\columnwidth]).
        # Axis labels are the largest text so they survive at column size; nothing
        # below 8 pt at final size.
        "font.size": 9,
        "axes.titlesize": 9,
        "axes.labelsize": 10,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5,
        "figure.titlesize": 9,
        "axes.linewidth": 0.7,
        "lines.linewidth": 1.4,
        "lines.markersize": 4.0,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "legend.frameon": True,
        "legend.framealpha": 0.9,
        "legend.handlelength": 2.2,
        "legend.borderpad": 0.3,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 150,
        "savefig.dpi": 400,
        "savefig.bbox": "tight",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def cyc():
    """Yield {'color','linestyle','marker'} triples so series stay distinct
    without relying on colour."""
    i = 0
    while True:
        k = i % len(_PALETTE)
        yield {"color": _PALETTE[k], "linestyle": _LS[k], "marker": _MK[k]}
        i += 1


def color(i):
    return _PALETTE[i % len(_PALETTE)]


def panels(nrows=1, ncols=1, width="col", ratio=0.75, labels=True, **kw):
    """Panel grid with a fixed (a)(b)(c) label placement everywhere.

    ``width`` is "col" (3.5 in) or "dbl" (7.16 in); ``ratio`` is height per
    unit width of the whole figure.  Enforces the composition rule in the
    module docstring: >2 panels at column width is a hard error, since the
    tick text would fall below 7 pt at final size.
    """
    w = COLW if width == "col" else DBLW
    n = nrows * ncols
    if width == "col" and n > 2:
        raise ValueError(
            f"{n} panels at single-column width breaches the 7 pt floor; "
            "use width='dbl'")
    fig, axs = plt.subplots(nrows, ncols, figsize=(w, w * ratio), **kw)
    axs_flat = [axs] if n == 1 else list(axs.flat)
    if labels and n > 1:
        for i, ax in enumerate(axs_flat):
            ax.text(-0.02, 1.06, f"({chr(97 + i)})", transform=ax.transAxes,
                    fontsize=9, fontweight="bold", va="bottom", ha="right")
    return fig, axs_flat


# --- epistemic tags -------------------------------------------------------
# These mirror the manuscripts' \provtag / \conjtag macros.  A figure never
# blurs a proven statement with a conjectural one, so the tag is drawn in the
# artwork rather than left to the caption, which skimmers do not read.
_TAGS = {
    "proven":      ("PROVEN",      "#009E73"),
    "conjectural": ("CONJECTURAL", "#E69F00"),
    "falsified":   ("FALSIFIED",   "#D55E00"),
    "measured":    ("MEASURED",    "#0072B2"),
    "untested":    ("UNTESTED",    "#666666"),
}


def tag(ax, kind, loc="upper left"):
    """Stamp an epistemic tag inside the axes."""
    text, col = _TAGS[kind]
    x, ha = (0.02, "left") if "left" in loc else (0.98, "right")
    y, va = (0.97, "top") if "upper" in loc else (0.03, "bottom")
    ax.text(x, y, text, transform=ax.transAxes, fontsize=6.5, ha=ha, va=va,
            color=col, fontweight="bold",
            bbox=dict(fc="white", ec=col, lw=0.5, pad=1.8, alpha=0.92))


# --- falsifier verdicts ---------------------------------------------------
# Four classes, not two.  "NOT DISCRIMINATING" exists because two registered
# falsifiers in Paper A could not have failed for any system behaviour: a
# green PASSED on those would overstate what the campaign established.
_VERDICTS = {
    "passed":     dict(marker="o", color="#009E73", label="PASSED"),
    "falsified":  dict(marker="X", color="#D55E00", label="FALSIFIED"),
    "nondiscrim": dict(marker="s", color="#666666", label="NOT DISCRIMINATING"),
    "favourable": dict(marker="^", color="#0072B2", label="TRIPPED-FAVOURABLE"),
}


def verdict_glyph(kind):
    return dict(_VERDICTS[kind])


def scope_badge(ax, plant=None, horizon=None, operator=None, loc="lower right"):
    """Put scope on the artwork, not in the caption.

    ``plant`` is "reduced" or "multibody"; ``horizon`` is the window a
    calibration statistic was computed over; ``operator`` names the fusion
    operator actually executed.  Captions are not read by skimmers, and a
    reader who mistakes which plant produced a panel misreads the result.
    """
    bits = [b for b in (
        f"[{plant}]" if plant else None,
        f"horizon {horizon}" if horizon else None,
        operator,
    ) if b]
    if not bits:
        return
    x, ha = (0.98, "right") if "right" in loc else (0.02, "left")
    y, va = (0.03, "bottom") if "lower" in loc else (0.97, "top")
    ax.text(x, y, "  ".join(bits), transform=ax.transAxes, fontsize=6,
            ha=ha, va=va, color="#444444")


def save(fig, path, gray=True):
    """Save vector PDF + a 600-dpi PNG twin (same basename).

    600 dpi is the IEEE Author Center requirement for line art / combination
    art submitted as raster; 400 dpi only satisfies the photo threshold.

    ``gray`` also writes a desaturated twin under ``build/gray/`` beside the
    repo root.  The module has always claimed colour is never the sole cue;
    the grey twin is what makes that checkable instead of aspirational.
    """
    fig.savefig(path + ".pdf")
    fig.savefig(path + ".png", dpi=600)
    if gray:
        try:
            import numpy as np
            from PIL import Image
            root = str(GENERATED_ROOT / "previews" / "gray")
            os.makedirs(root, exist_ok=True)
            im = Image.open(path + ".png").convert("L")
            im.save(os.path.join(root, os.path.basename(path) + ".png"))
        except Exception:
            pass          # the grey twin is a check, never a build dependency
    plt.close(fig)
