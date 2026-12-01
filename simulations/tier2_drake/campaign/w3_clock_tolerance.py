"""W3 — clock-offset TOLERANCE, quoted against the already-reported loss levels.

Pure analysis driver (no simulation): reads the three W3 records plus the
committed D10(b) loss record and answers the question the task poses — how large
a per-agent clock offset can be absorbed before the disagreement floor degrades
beyond the packet-loss levels already reported.

Sources (all committed, none modified):
  results/02_blind_harbor_tase/s1/d10b_loss.json                  reference impairment
  results/02_blind_harbor_tase/s1/w3_drake_eps_clock.json         Drake floor cell (maneuver)
  results/02_blind_harbor_tase/s1/w3_drake_clock_anchored.json    Drake S1 cell (gauge pinned)
  results/01_constraint_induced_sheaves/w3_clock_offset.json               Tier-1 ladder (fine grid)

The Drake reference and the Drake clock cell share the D10(b) floor config
(Tend = 90, eval_from = 63, t_on = inf, tau = 0.4, turn_bias = 0.03,
turn_amp = 0.02); they differ only in the formation draw (D10(b) uses the default
fan over 8 seeds, the clock cell 5 formation draws x 2 seeds), which is recorded
in the output as a disclosed caveat rather than silently averaged over.

Run: python3 simulations/tier2_drake/campaign/w3_clock_tolerance.py
"""
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import numpy as np

R = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/"
T1R = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/"
OUT = R + "w3_clock_tolerance.json"


def interp_level(levels, ratios, target):
    """Offset at which the measured degradation ladder reaches `target`.
    Linear interpolation between bracketing MEASURED points only; never
    extrapolated (returns None past the ladder, with the max level recorded)."""
    xs = np.array([0.0] + list(levels), dtype=float)
    ys = np.array([1.0] + list(ratios), dtype=float)
    if ys[-1] <= target:
        return dict(level=None, reached=False, max_level=float(xs[-1]),
                    max_ratio=float(ys[-1]),
                    note=f"not reached on the measured ladder (max {xs[-1]} s -> x{ys[-1]:.3f})")
    for a in range(1, len(xs)):
        if ys[a - 1] <= target < ys[a]:
            w = (target - ys[a - 1]) / (ys[a] - ys[a - 1])
            return dict(level=float(xs[a - 1] + w * (xs[a] - xs[a - 1])), reached=True,
                        bracket=[float(xs[a - 1]), float(xs[a])],
                        bracket_ratio=[float(ys[a - 1]), float(ys[a])])
    return dict(level=None, reached=False, note="non-monotone ladder; see the table")


if __name__ == "__main__":
    # ---- reference: committed D10(b) packet loss, paired by seed, J = 0 ------
    d10 = [r for r in json.load(open(R + "d10b_loss.json"))
           if r["kind"] == "floor" and r["J"] == 0]
    b10 = {r["seed"]: r["D"] for r in d10 if r["p"] == 0.0}
    ref = {p: float(np.mean([r["D"] / b10[r["seed"]] for r in d10 if r["p"] == p]))
           for p in (0.1, 0.3)}
    print(f"D10(b) reference (Drake, paired): p=0.1 -> x{ref[0.1]:.4f}, "
          f"p=0.3 -> x{ref[0.3]:.4f}")

    # ---- Drake ladders ------------------------------------------------------
    dk = json.load(open(R + "w3_drake_eps_clock.json"))["part2"]
    dk_lv = [r["edge_offset"] for r in dk]
    dk_rt = [r["D_ratio_mean"] for r in dk]
    an = json.load(open(R + "w3_drake_clock_anchored.json"))["table"]
    an_lv = [r["edge_offset"] for r in an if r["kind"] != "base"]
    an_rt = [r["D_ratio_mean"] for r in an if r["kind"] != "base"]

    # ---- Tier-1 ladders -----------------------------------------------------
    t1 = json.load(open(T1R + "w3_clock_offset.json"))
    t1m = t1["main"]
    g_lv = [r["level"] for r in t1m if r["kind"] == "gauss"]
    g_rt = [r["D_ratio"]["ci"][1] for r in t1m if r["kind"] == "gauss"]
    d_lv = [2 * r["level"] for r in t1m if r["kind"] == "det"]
    d_rt = [r["D_ratio"]["ci"][1] for r in t1m if r["kind"] == "det"]
    t1_ref = {r["level"]: r["D_ratio"]["ci"][1] for r in t1m if r["kind"] == "drop"}

    out = dict(
        _what="clock-offset tolerance vs the already-reported packet-loss levels",
        _caveats=[
            "Drake clock ladder has TWO non-zero levels: the tolerance is an "
            "interpolation between measured points, not a fitted curve.",
            "D10(b) and the Drake clock cell share the floor config but differ in "
            "the formation draw (default fan x 8 seeds vs 5 draws x 2 seeds).",
            "Tier-1 drop arms are not RNG-stream-paired with their base (the parent "
            "harness draws erasures from the sensor-noise stream); clock arms are.",
            "All clock arms are OUTSIDE protocol class P (biased realized ages); "
            "these are robustness characterizations, not theorem tests."],
        reference_drop_drake_d10b=ref,
        reference_drop_tier1={str(k): v for k, v in t1_ref.items()},
        drake_floor_cell=dict(edge_offset_s=dk_lv, D_ratio=dk_rt,
                              tolerance_at_p0p1={f"target_x{ref[0.1]:.3f}":
                                                 interp_level(dk_lv, dk_rt, ref[0.1])},
                              tolerance_at_p0p3={f"target_x{ref[0.3]:.3f}":
                                                 interp_level(dk_lv, dk_rt, ref[0.3])}),
        drake_anchored_cell=dict(
            edge_offset_s=an_lv, D_ratio=an_rt,
            anees_ratio=[r["anees_ratio_mean"] for r in an if r["kind"] != "base"],
            pos_ratio=[r["pos_ratio_mean"] for r in an if r["kind"] != "base"],
            pos_anchor_ratio=[r["pos_anchor_ratio_mean"] for r in an if r["kind"] != "base"],
            anees_base=[r["anees"] for r in an if r["kind"] == "base"][0],
            tolerance_at_p0p1=interp_level(an_lv, an_rt, ref[0.1]),
            tolerance_at_p0p3=interp_level(an_lv, an_rt, ref[0.3])),
        tier1_gauss=dict(sigma_b_s=g_lv, D_ratio=g_rt,
                         tolerance_at_drake_p0p1=interp_level(g_lv, g_rt, ref[0.1]),
                         tolerance_at_drake_p0p3=interp_level(g_lv, g_rt, ref[0.3]),
                         tolerance_at_tier1_p0p1=interp_level(g_lv, g_rt, t1_ref[0.1]),
                         tolerance_at_tier1_p0p3=interp_level(g_lv, g_rt, t1_ref[0.3])),
        tier1_det=dict(edge_offset_s=d_lv, D_ratio=d_rt,
                       tolerance_at_drake_p0p1=interp_level(d_lv, d_rt, ref[0.1]),
                       tolerance_at_drake_p0p3=interp_level(d_lv, d_rt, ref[0.3]),
                       tolerance_at_tier1_p0p1=interp_level(d_lv, d_rt, t1_ref[0.1]),
                       tolerance_at_tier1_p0p3=interp_level(d_lv, d_rt, t1_ref[0.3])),
        tier1_absolute_vs_relative=[
            dict(tau=r["tau"], sigma_b=r["sigma_b"], sigma_over_tau=r["ratio_over_tau"],
                 D_base=r["D_base"], D=r["D"], D_ratio=r["D_ratio"]["ci"][1],
                 delta_D=r["D"] - r["D_base"])
            for r in t1["secondary_tau"]])
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("_")}, indent=1))
    print("\nwritten", OUT)
