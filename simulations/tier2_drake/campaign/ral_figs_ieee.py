"""RA-L Blind Harbor figures --- ONE plot per figure, IEEE journal style.
Single axes each, from committed records.
Outputs -> results/02_blind_harbor_tase/s1/artifacts/ieee/.
"""
import sys, os, json, csv
sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, FancyBboxPatch, Arc
from analysis.ieee_style import apply_ieee, COLW, DBLW, cyc, color, save
apply_ieee()

S1 = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"
OUT = os.path.join(S1, "artifacts", "ieee")
os.makedirs(OUT, exist_ok=True)
T1 = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"
AC = [color(i) for i in range(5)]

# --- unified semantic palette -----------------------------------------------
# Every figure in this file draws from these names only, so one meaning keeps
# one colour across the whole paper. All hues are Okabe-Ito (colour-blind safe)
# or neutral grey; colour is never the sole cue (linestyle/marker/hatch carry it
# too), so the set survives grayscale printing.
C_TRUTH = color(0)      # #0072B2 blue      — truth / plant / barge
C_EST = color(1)        # #D55E00 vermilion — estimator belief / failed check
C_GOOD = color(2)       # #009E73 green     — passed check / goal / spec
C_BEACON = color(4)     # #E69F00 amber     — beacon, anchor, event, tripped check
C_INERT = "#9aa3ab"     # neutral grey      — inert scenery: cables, trails, land
C_FILL = "#d9d9d9"      # neutral fill      — block/zone fills
C_TEXT = "#333333"      # secondary text
FS_NOTE = 8             # IEEE floor: no text below 7 pt at final column size


def F(h=None):
    return plt.subplots(figsize=(COLW, h or COLW * 0.75))


def out(fig, n):
    save(fig, os.path.join(OUT, n)); print("wrote", n)


def _load(series="hero_dogleg_series.npz"):
    z = np.load(os.path.join(S1, series))
    tq = z["truth"]
    load = tq[:, 0:3]
    asv = np.stack([tq[:, 3 + 3 * i:6 + 3 * i] for i in range(5)], axis=1)
    return z["ts"], load, asv, z


def _barge(ax, pose, fc=C_TRUTH, z=4, alpha=1.0):
    x, y, th = pose; c, s = np.cos(th), np.sin(th)
    R = np.array([[c, -s], [s, c]])
    pts = np.array([[4, 0], [1.2, 3.8], [-3.6, 2.4], [-3.6, -2.4], [1.2, -3.8]])
    ax.add_patch(Polygon(pts @ R.T + [x, y], closed=True, fc=fc, ec="k",
                         lw=0.8, zorder=z, alpha=alpha))


def _vessel(ax, pose, cc, z=5):
    x, y, th = pose; c, s = np.cos(th), np.sin(th)
    R = np.array([[c, -s], [s, c]])
    pts = np.array([[3.4, 0], [-2.2, 1.6], [-2.2, -1.6]])
    ax.add_patch(Polygon(pts @ R.T + [x, y], closed=True, fc=cc, ec="k",
                         lw=0.4, zorder=z))


# ---- scenario (map) + staleness ladder ------------------------------------
def fig_scenario():
    fig, ax = F(COLW * 0.8); ax.set_aspect("equal"); ax.axis("off")
    t1 = np.linspace(0, 60, 40); p1 = np.stack([t1, np.zeros_like(t1)], 1)
    th = np.linspace(0, np.pi / 3, 30); Rr = 18.0
    c0 = p1[-1] + [0, Rr]; arc = c0 + Rr * np.stack([np.sin(th), -np.cos(th)], 1)
    d2 = np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])
    p2 = arc[-1] + np.linspace(0, 38, 30)[:, None] * d2[None, :]
    path = np.vstack([p1, arc, p2])
    tang = np.gradient(path, axis=0); tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    for sgn in (1, -1):
        b = path + sgn * 14 * nrm; o = path + sgn * 22 * nrm
        ax.fill(np.r_[b[:, 0], o[::-1, 0]], np.r_[b[:, 1], o[::-1, 1]],
                color=C_FILL, lw=0)
    ax.plot(path[:, 0], path[:, 1], "--", color=C_INERT, lw=0.9)
    _barge(ax, [p1[22, 0], p1[22, 1], 0])
    for a in np.linspace(-0.55, 0.55, 5):
        tip = p1[22] + [np.cos(a) * 12, np.sin(a) * 12]
        ax.plot([p1[22, 0], tip[0]], [p1[22, 1], tip[1]], "-", color=C_INERT, lw=0.7)
        ax.add_patch(Circle(tip, 1.2, fc=color(0), ec="k", lw=0.4))
    dock = p2[-1] + d2 * 4
    ax.add_patch(Circle(dock, 2.2, fc=C_BEACON, ec="k"))
    ax.add_patch(Circle(dock, 24, fc="none", ec=C_BEACON, ls=":", lw=1.0))
    ax.annotate("beacon\n(dock only)", dock + [-46, 4], fontsize=FS_NOTE, color=C_BEACON)
    ax.annotate("60$°$ dogleg", (arc[12, 0] + 4, arc[12, 1] - 9), fontsize=FS_NOTE,
                color=C_INERT)
    ax.set_xlim(-8, 120); ax.set_ylim(-30, 66)
    ax.set_title("The Blind Harbor Transit (GNSS-denied dogleg)")
    out(fig, "ral_scenario")


def fig_staleness():
    fig, ax = F(COLW * 0.55); ax.axis("off")
    rows = [("own odometry", "50 Hz", 0.82, color(0)),
            ("own cable direction", "20 Hz", 0.62, color(0)),
            ("neighbor estimates", "$\\tau$-stale 0.05--1.6 s", 0.42, color(1)),
            ("beacon (one agent)", "5 Hz, dock only", 0.22, C_BEACON)]
    for lab, rate, y, c in rows:
        ax.annotate(lab, (0.02, y), xycoords="axes fraction", fontsize=8)
        ax.annotate(rate, (0.6, y), xycoords="axes fraction", fontsize=8, color=c)
        ax.plot([0.02, 0.97], [y - 0.05, y - 0.05], "-", color="0.9", lw=0.6,
                transform=ax.transAxes)
    ax.set_title("Information staleness ladder")
    out(fig, "ral_staleness")


# ---- transit trajectory with barge snapshots (single axes) ----------------
def fig_transit():
    ts, load, asv, z = _load()
    fig, ax = F(COLW * 0.72)
    ax.plot(load[:, 0], load[:, 1], "-", color=C_INERT, lw=1.0, zorder=1)
    for t in [0, 110, 225, 340, 445]:
        k = int(np.argmin(np.abs(ts - t)))
        _barge(ax, load[k], alpha=0.9)
        for i in range(5):
            ax.plot([load[k, 0], asv[k, i, 0]], [load[k, 1], asv[k, i, 1]], "-",
                    color=C_INERT, lw=0.5, zorder=3)
            _vessel(ax, asv[k, i], AC[i])
        ax.annotate(f"{t:.0f}s", (load[k, 0], load[k, 1] + 12), fontsize=FS_NOTE,
                    ha="center", color=C_TEXT)
    ax.set_aspect("equal"); ax.set_xlabel("$x$ (m)"); ax.set_ylabel("$y$ (m)")
    ax.set_title("Recorded transit: barge + 5 ASVs through the dogleg")
    out(fig, "ral_transit")


# ---- cable constraint ------------------------------------------------------
def fig_cables():
    ts, load, asv, z = _load()
    fig, ax = F(); sty = cyc()
    for i in range(5):
        d = np.hypot(asv[:, i, 0] - load[:, 0], asv[:, i, 1] - load[:, 1])
        ax.plot(ts, d, color=AC[i], lw=1.0, label=f"vessel {i+1}")
    ax.axvspan(200, 260, color=C_BEACON, alpha=0.5)
    ax.axvline(410, color=C_BEACON, ls=":", lw=0.8)
    ax.set_xlabel("$t$ (s)"); ax.set_ylabel("load-to-vessel distance (m)")
    ax.set_title("Cables stay taut through the transit (no slack)")
    ax.legend(fontsize=FS_NOTE, ncol=2)
    out(fig, "ral_cables")


# ---- hero series: truth traj + D/kern -------------------------------------
def fig_hero_traj():
    ts, load, asv, z = _load()
    fig, ax = F(COLW * 0.72)
    ax.plot(load[:, 0], load[:, 1], "-", color="k", lw=1.4, label="load truth")
    kt = (ts >= 200) & (ts <= 260)
    ax.plot(load[kt, 0], load[kt, 1], "-", color=color(1), lw=2.2, label="dogleg")
    kb = ts >= 410
    ax.plot(load[kb, 0], load[kb, 1], "-", color=C_BEACON, lw=2.2, label="beacon window")
    ax.set_aspect("equal"); ax.set_xlabel("$x$ (m)"); ax.set_ylabel("$y$ (m)")
    ax.set_title("Recorded 450 s transit (truth)")
    ax.legend(fontsize=FS_NOTE, loc="upper left")
    out(fig, "ral_hero_traj")


def fig_hero_D():
    ts, load, asv, z = _load()
    fig, ax = F()
    ax.semilogy(ts, np.maximum(z["D"], 1e-7), "-", color=color(0), label="disagreement $D$")
    ax.semilogy(ts, np.maximum(z["kern"], 1e-7), "--", color=color(3),
                label="gauge-kernel component")
    ax.axvspan(200, 260, color=C_BEACON, alpha=0.5)
    ax.axvline(410, color=C_BEACON, ls=":", lw=0.9)
    ax.set_xlabel("$t$ (s)"); ax.set_ylabel("value"); ax.set_ylim(1e-7, 60)
    ax.set_title("Maneuver excites $D$; beacon kills the gauge, not $D$")
    ax.legend(fontsize=FS_NOTE, loc="lower left")
    out(fig, "ral_hero_D")


# ---- gauge orbit: ghost trails + gauge error ------------------------------
def fig_gauge_trails():
    z = np.load(os.path.join(S1, "hero_ghost_tracks.npz"))
    ts, tq, gp, t_on = z["ts"], z["truth"], z["ghost_paper"], float(z["t_on"])
    load = tq[:, 0:3]; kb = int(np.argmin(np.abs(ts - t_on)))
    fig, ax = F(COLW * 0.78)
    ax.plot(load[:, 0], load[:, 1], "-", color="k", lw=1.4, label="load truth")
    for i in range(5):
        ax.plot(gp[i, :kb, 0], gp[i, :kb, 1], "-", color=AC[i], lw=0.8)
        ax.plot(gp[i, kb:, 0], gp[i, kb:, 1], "--", color=AC[i], lw=0.8)
    ax.plot([], [], "-", color="0.5", label="estimates (pre-beacon)")
    ax.plot([], [], "--", color="0.5", label="post-beacon")
    ax.set_aspect("equal"); ax.set_xlabel("$x$ (m)"); ax.set_ylabel("$y$ (m)")
    ax.set_title("Ghost estimates drift as a group, collapse at beacon")
    ax.legend(fontsize=FS_NOTE, loc="best")
    out(fig, "ral_gauge_trails")


def fig_gauge_err():
    z = np.load(os.path.join(S1, "hero_ghost_tracks.npz"))
    ts, tq, gp, t_on = z["ts"], z["truth"], z["ghost_paper"], float(z["t_on"])
    load = tq[:, 0:3]
    err = np.hypot(gp[:, :, 0].mean(0) - load[:, 0], gp[:, :, 1].mean(0) - load[:, 1])
    fig, ax = F()
    ax.plot(ts, err, "-", color=color(1))
    ax.axvline(t_on, color=C_BEACON, ls=":", lw=1.0)
    ax.annotate("beacon", (t_on - 6, err.max() * 0.6), fontsize=FS_NOTE, ha="right",
                color=C_BEACON)
    ax.set_xlabel("$t$ (s)"); ax.set_ylabel("fleet gauge error (m)")
    ax.set_title("Group drift grows under GNSS denial; one anchor kills it")
    out(fig, "ral_gauge_err")


# ---- agent errors ---------------------------------------------------------
def fig_agent_errors():
    z = np.load(os.path.join(S1, "hero_series.npz"))
    ts, errs = z["ts"], z["errs"]
    fig, ax = F()
    for i in range(errs.shape[1]):
        if i == 0:
            continue
        ax.semilogy(ts, np.maximum(errs[:, i], 1e-4), "-", color=AC[i], lw=0.8)
    ax.semilogy(ts, np.maximum(errs[:, 0], 1e-4), "-", color=C_BEACON, lw=1.6,
                label="anchored agent 0")
    ax.axvline(30, color=C_BEACON, ls=":", lw=0.9)
    ax.set_xlabel("$t$ (s)"); ax.set_ylabel("$\\|\\mathrm{Log}(\\hat G G^{-1})\\|$")
    ax.set_title("Per-agent error at the 130 s horizon: anchor propagates")
    ax.legend(fontsize=FS_NOTE)
    out(fig, "ral_agent_errors")


# ---- scorecard: box + CDF -------------------------------------------------
def _d7():
    return json.load(open(os.path.join(S1, "d7_scorecard.json")))


def fig_score_box():
    d = _d7(); arms = ["B1lim", "paper", "B2", "B0"]
    pm = {a: [r["pm"] for r in d if r["arm"] == a] for a in arms}
    fig, ax = F()
    bp = ax.boxplot([pm[a] for a in arms], tick_labels=["zero-latency\nlimit", "DIEKF-$\\Sigma$", "consensus", "dead-\nreckoning"],
                    widths=0.5, patch_artist=True, showfliers=True)
    for p in bp["boxes"]:
        p.set_facecolor(C_FILL)
    ax.set_yscale("log"); ax.set_ylabel("fleet-mean dock error (m)")
    ax.set_title("50 seeded transits per arm")
    out(fig, "ral_score_box")


def fig_score_cdf():
    d = _d7(); arms = [("B1lim", "zero-latency limit"), ("paper", "DIEKF-$\\Sigma$"),
                       ("B2", "consensus"), ("B0", "dead-reckoning")]
    fig, ax = F(); sty = cyc()
    for a, lab in arms:
        pm = np.sort([r["pm"] for r in d if r["arm"] == a]); s = next(sty)
        ax.step(pm, np.arange(1, len(pm) + 1) / len(pm), where="post",
                color=s["color"], ls=s["linestyle"], label=lab)
    ax.axvline(0.5, color="k", ls=":", lw=0.8)
    ax.annotate("0.5 m spec\n(0% all arms)", (0.53, 0.06), fontsize=FS_NOTE)
    ax.set_xscale("log"); ax.set_xlabel("fleet-mean dock error (m)")
    ax.set_ylabel("CDF over seeds")
    ax.set_title("Ordering holds seed-wise")
    ax.legend(fontsize=FS_NOTE, loc="upper left")
    out(fig, "ral_score_cdf")


def fig_v2seeds():
    v2 = json.load(open(os.path.join(S1, "hero_v2_ensemble.json")))
    order = np.argsort([r["pm"] for r in v2])
    pms = np.array([v2[i]["pm"] for i in order]); pas = np.array([v2[i]["pa"] for i in order])
    x = np.arange(len(v2))
    fig, ax = F()
    ax.bar(x - 0.2, pms, 0.4, color=color(0), label="fleet mean")
    ax.bar(x + 0.2, pas, 0.4, color=C_BEACON, hatch="//", label="anchored agent")
    ax.axhline(0.5, color="k", ls=":", lw=0.8)
    ax.set_xticks(x); ax.set_xticklabels([v2[i]["seed"] for i in order], fontsize=FS_NOTE)
    ax.set_xlabel("seed (sorted by fleet mean)"); ax.set_ylabel("dock error (m)")
    ax.set_title(f"Decelerating approach: median {np.median(pms):.2f} m, 17% under\n"
                 "spec; anchored agent gain-starved")
    ax.legend(fontsize=FS_NOTE)
    out(fig, "ral_v2seeds")


# ---- docking: zoom + CDF --------------------------------------------------
def fig_docking_zoom():
    z = np.load(os.path.join(S1, "hero_ghost_tracks.npz"))
    tq, gp = z["truth"], z["ghost_paper"]; kd = len(z["ts"]) - 1
    dock = tq[kd, 0:2]; th = tq[kd, 2]
    fig, ax = F(COLW * 0.8)
    c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
    pts = np.array([[4, 0], [1.2, 3.8], [-3.6, 2.4], [-3.6, -2.4], [1.2, -3.8]])
    ax.add_patch(Polygon(pts @ R.T + dock, closed=True, fc=C_TRUTH, alpha=0.13,
                         ec=C_TRUTH, lw=1.2))
    ax.plot(*dock, "k+", ms=12, mew=1.8, label="truth barge centre")
    ax.add_patch(Circle(dock, 0.5, fc="none", ec=color(2), lw=1.6, ls="--"))
    ax.annotate("0.5 m spec", (dock[0] + 0.55, dock[1] + 0.55), fontsize=8, color=color(2))
    gm = gp[:, kd, :2].mean(0); err = np.hypot(gm[0] - dock[0], gm[1] - dock[1])
    ax.plot(*gm, "D", color=color(0), ms=9, mec="k", label="fleet estimate")
    ax.annotate("", xy=gm, xytext=dock, arrowprops=dict(arrowstyle="-|>", color=color(0), lw=1.4))
    ax.annotate(f"error {err:.2f} m", (dock[0] - 1.2, dock[1] - 1.8), fontsize=8, color=color(0))
    ax.set_xlim(dock[0] - 5, dock[0] + 5); ax.set_ylim(dock[1] - 5, dock[1] + 5)
    ax.set_aspect("equal"); ax.set_xlabel("$x$ (m)"); ax.set_ylabel("$y$ (m)")
    ax.set_title("At the dock (5 m zoom): estimate vs truth")
    ax.legend(fontsize=FS_NOTE, loc="upper left")
    out(fig, "ral_docking_zoom")


def fig_docking_cdf():
    v2 = json.load(open(os.path.join(S1, "hero_v2_ensemble.json")))
    pm = np.sort([r["pm"] for r in v2])
    fig, ax = F()
    ax.step(pm, np.arange(1, len(pm) + 1) / len(pm), where="post", color=color(0))
    ax.axvline(0.5, color=color(2), ls="--", lw=1.0)
    ax.annotate("0.5 m spec", (0.52, 0.1), fontsize=8, color=color(2))
    ax.axvline(np.median(pm), color="0.5", ls=":", lw=0.9)
    ax.set_xlabel("fleet-mean dock error (m)"); ax.set_ylabel("CDF over seeds")
    ax.set_title(f"Decelerating approach improves docking but 83% miss spec (median {np.median(pm):.2f} m)")
    out(fig, "ral_docking_cdf")


# ---- baseline divergence: tracks + error ----------------------------------
def fig_baseline_tracks():
    z = np.load(os.path.join(S1, "hero_ghost_tracks.npz"))
    tq, gp, gb = z["truth"], z["ghost_paper"], z["ghost_b0"]; load = tq[:, 0:3]
    gpm = gp[:, :, :2].mean(0); gbm = gb[:, :, :2].mean(0)
    fig, ax = F(COLW * 0.78)
    ax.plot(load[:, 0], load[:, 1], "-", color="k", lw=1.6, label="load truth")
    ax.plot(gpm[:, 0], gpm[:, 1], "-", color=color(0), lw=1.2, label="DIEKF-$\\Sigma$")
    ax.plot(gbm[:, 0], gbm[:, 1], "--", color=color(1), lw=1.2, label="dead-reckoning")
    ax.set_aspect("equal"); ax.set_xlabel("$x$ (m)"); ax.set_ylabel("$y$ (m)")
    ax.set_title("Fleet load-pose estimate tracks vs truth")
    ax.legend(fontsize=FS_NOTE, loc="upper left")
    out(fig, "ral_baseline_tracks")


def fig_baseline_err():
    z = np.load(os.path.join(S1, "hero_ghost_tracks.npz"))
    ts, tq, gp, gb = z["ts"], z["truth"], z["ghost_paper"], z["ghost_b0"]; load = tq[:, 0:3]
    ep = np.hypot(gp[:, :, 0].mean(0) - load[:, 0], gp[:, :, 1].mean(0) - load[:, 1])
    eb = np.hypot(gb[:, :, 0].mean(0) - load[:, 0], gb[:, :, 1].mean(0) - load[:, 1])
    fig, ax = F()
    ax.semilogy(ts, np.maximum(ep, 1e-2), "-", color=color(0), label="DIEKF-$\\Sigma$")
    ax.semilogy(ts, np.maximum(eb, 1e-2), "--", color=color(1), label="dead-reckoning")
    ax.set_xlabel("$t$ (s)"); ax.set_ylabel("fleet-mean load error (m)")
    ax.set_title("Sheaf fusion propagates the anchor; dead-reckoning diverges")
    ax.legend(fontsize=FS_NOTE, loc="lower left")
    out(fig, "ral_baseline_err")


# ---- robustness: drops + guard --------------------------------------------
def fig_robust_drops():
    d = json.load(open(os.path.join(S1, "d10b_loss.json")))
    fig, ax = F()
    for J, c, ls, lab in [(0, color(0), "-", "drops only"), (8, color(3), "--", "drops+jitter")]:
        ps, mean, sd = [], [], []
        for p in (0.0, 0.1, 0.3):
            v = [r["D"] for r in d if r["kind"] == "floor" and r["p"] == p and r["J"] == J]
            ps.append(p); mean.append(np.mean(v)); sd.append(np.std(v))
        ax.errorbar(ps, mean, yerr=sd, fmt="o", color=c, ls=ls, capsize=2, label=lab)
    ax.set_xlabel("packet-drop probability $p$"); ax.set_ylabel("floor $D_{ss}$")
    ax.set_title("Packet loss degrades the floor gracefully:\n+13% at $p{=}0.1$, +45% at $p{=}0.3$")
    ax.legend(fontsize=FS_NOTE)
    out(fig, "ral_robust_drops")


def fig_robust_guard():
    g = json.load(open(os.path.join(S1, "d10c_guard.json")))["envelope_probe"]
    forces = sorted(g.keys(), key=float); x = np.arange(len(forces))
    fig, ax = F()
    ax.bar(x - 0.18, [g[f]["min_cos_sigma_i_true"] for f in forces], 0.36,
           color=C_TEXT, label="true min $\\cos\\sigma_i$")
    ax.bar(x + 0.18, [g[f]["min_cos_sigma_i_hat"] for f in forces], 0.36,
           color=color(1), hatch="//", label="estimated $\\hat\\sigma_i$")
    ax.set_xticks(x); ax.set_xticklabels([f"{float(f):.0f} N" for f in forces])
    ax.set_ylabel("closest broadside approach")
    ax.set_title("Estimated cable angle lags true broadside:\n"
                 "guard unexercised (ON $\\equiv$ OFF)")
    ax.legend(fontsize=FS_NOTE)
    out(fig, "ral_robust_guard")


# ---- cross-tier overlays --------------------------------------------------
def fig_f4a():
    rows = list(csv.reader(open(os.path.join(T1, "e3a_amplitude.csv"))))
    TAUS = np.array([0.05, 0.1, 0.2, 0.4, 0.8, 1.6])
    t1 = np.array([float(x) for x in next(r for r in rows[1:] if r[0] == "generic")[2:8]])
    d3 = json.load(open(os.path.join(S1, "d3_amplitude.json")))
    dt = np.array(d3["taus"]); dfan = np.array(d3["arms"]["fan"]["amp_mean"])
    fig, ax = F()
    ax.loglog(TAUS, t1, "o-", color=color(0), label="Tier-1 (slope 1.999)")
    ax.loglog(dt, dfan, "s--", color=color(1), label="multibody plant (slope 2.000)")
    ax.loglog(TAUS, t1[0] * (TAUS / TAUS[0]) ** 2, ":", color="k", label="$\\tau^2$")
    ax.set_xlabel("$\\tau$ (s)"); ax.set_ylabel("holonomy amplitude")
    ax.set_title("Holonomy amplitude, both plants:\nslope 2, coefficient 1.0000 [PROVEN]")
    ax.legend(fontsize=FS_NOTE, loc="upper left")
    out(fig, "ral_f4a")


def fig_f4b():
    runs = json.load(open(os.path.join(S1, "production_d2_d4_v2.json")))
    taus = sorted({r["tau"] for r in runs if r["kind"] == "d2"})
    med = [np.median([r["D"] for r in runs if r["kind"] == "d2" and abs(r["tau"] - t) < 1e-9])
           for t in taus]
    e3b = json.load(open(os.path.join(T1, "e3b_production.json")))
    t1t = [0.1, 0.2, 0.4, 0.8]
    t1m = [np.median([r["D"] for r in e3b if r["arm"] == "paper" and abs(r["tau"] - t) < 1e-9])
           for t in t1t]
    fig, ax = F()
    ax.loglog(t1t, t1m, "o-", color=color(0), label="Tier-1 (p=1.101)")
    ax.loglog(taus, med, "s--", color=color(1), label="Drake (p=1.077)")
    ax.loglog(taus, np.array(taus) ** 2 * (med[0] / taus[0] ** 2), ":", color="k",
              label="$\\tau^2$ (falsified)")
    ax.set_xlabel("$\\tau$ (s)"); ax.set_ylabel("$D_{ss}$")
    ax.set_title("Closed-loop floor slope $\\approx$1.1 on both plants;\norder 2 excluded [CONJECTURAL]")
    ax.legend(fontsize=FS_NOTE, loc="upper left")
    out(fig, "ral_f4b")


def fig_f4c():
    runs = json.load(open(os.path.join(S1, "d2_a1_a2_arms.json")))
    taus = sorted({r["tau"] for r in runs})
    fig, ax = F()
    for arm, c, m, lab in [("A1", color(2), "^", "naive consensus"),
                           ("A2", color(1), "s", "un-conjugated transport")]:
        med = [np.median([r["D"] for r in runs if r["kind"] == arm and abs(r["tau"] - t) < 1e-9])
               for t in taus]
        ax.loglog(taus, med, marker=m, color=c, label=lab)
    ax.set_xlabel("$\\tau$ (s)"); ax.set_ylabel("$D_{ss}$")
    ax.set_title("Transport-rule ablation: un-conjugated transport\ndegrades $1.7$--$8.2\\times$")
    ax.legend(fontsize=FS_NOTE, loc="upper left")
    out(fig, "ral_f4c")


def fig_cross_tier():
    rows = list(csv.reader(open(os.path.join(T1, "e3a_amplitude.csv"))))
    TAUS = np.array([0.05, 0.1, 0.2, 0.4, 0.8, 1.6])
    t1amp = np.array([float(x) for x in next(r for r in rows[1:] if r[0] == "generic")[2:8]])
    runs = json.load(open(os.path.join(S1, "production_d2_d4_v2.json")))
    taus = sorted({r["tau"] for r in runs if r["kind"] == "d2"})
    dss = [np.median([r["D"] for r in runs if r["kind"] == "d2" and abs(r["tau"] - t) < 1e-9])
           for t in taus]
    fig, ax = F(COLW * 0.85)
    ax.loglog(TAUS, t1amp, "o-", color=color(0), label="Tier-1 $\\|\\log\\mathrm{Hol}\\|$ (p=2, PROV)")
    ax.loglog(taus, dss, "s--", color=color(1), label="Drake $D_{ss}$ (p=1.08, CONJ)")
    ax.loglog(TAUS, t1amp[0] * (TAUS / TAUS[0]), ":", color=color(2),
              label="transport defect (p=1)")
    ax.set_xlabel("staleness $\\tau$ (s)"); ax.set_ylabel("amplitude")
    ax.set_title("The epistemic spine: three objects, three exponents")
    ax.legend(fontsize=FS_NOTE, loc="upper left")
    out(fig, "ral_cross_tier")


def fig_d9():
    d = json.load(open(os.path.join(S1, "d9_scaling.json")))
    lam = {"cycle": {3: 1.0, 4: 2.0, 6: 1.0}, "complete": {3: 3.0, 4: 4.0, 6: 6.0}}
    xs, pin, rel = [], [], []
    for r in d:
        L = lam.get(r["topo"], {}).get(r["N"])
        if L is None:
            continue
        xs.append(L); pin.append(r["pin"]); rel.append(r["relock"])
    fig, ax = F()
    ax.scatter(xs, pin, s=10, color=color(0), marker="o", label="pin rate ($\\rho{=}{+}0.04$)")
    ax.scatter(xs, rel, s=10, color=color(1), marker="s", label="re-lock ($\\rho{=}{-}0.51$)")
    ax.set_xlabel("algebraic connectivity $\\lambda_2$")
    ax.set_ylabel("rate (s$^{-1}$)")
    ax.set_title("Connectivity buys agreement, not anchoring")
    ax.legend(fontsize=FS_NOTE)
    out(fig, "ral_d9")


# ---- forest (single axes, from ledger) ------------------------------------
def fig_forest():
    PASS, FAIL, TRIP = C_GOOD, C_EST, C_BEACON
    rows = [("amplitude slope", None, 2.000, None, ("line", 2.0), "PASSED", PASS),
            ("amplitude coefficient", None, 1.0000, None, ("band", (0.9, 1.1)), "PASSED", PASS),
            ("symmetry protection $\\times$", None, 31.0, None, ("none", None), "PASSED", PASS),
            ("closed-loop floor slope $p$", 1.054, 1.077, 1.102, ("line", 2.0), "FALSIFIED", FAIL),
            ("cross-tier coef. ratio", 3.97, 5.04, 6.19, ("band", (0.77, 1.3)), "DISAGREES", FAIL),
            ("cross-tier exponent diff.", -0.012, 0.023, 0.057, ("band", (-0.2, 0.2)), "EQUIV", PASS),
            ("pin rate vs. $\\lambda_2$", None, 0.04, None, ("line", 0.0), "FIRES", FAIL),
            ("re-lock vs. $\\lambda_2$", -0.65, -0.51, -0.36, ("line", 0.0), "ANTI-ORDERS", TRIP)]
    fig, ax = plt.subplots(figsize=(DBLW, DBLW * 0.4))
    for k, (lab, lo, mid, hi, ref, v, c) in enumerate(rows):
        y = len(rows) - 1 - k; kind, rv = ref
        if kind == "line":
            ax.plot([rv, rv], [y - 0.3, y + 0.3], color="0.6", lw=0.7, ls="--")
        elif kind == "band":
            ax.fill_betweenx([y - 0.3, y + 0.3], rv[0], rv[1], color="0.85")
        if lo is not None:
            ax.plot([lo, hi], [y, y], color=c, lw=1.5)
            for e in (lo, hi):
                ax.plot([e, e], [y - 0.1, y + 0.1], color=c, lw=1.1)
        ax.plot(mid, y, "o", ms=4, color=c)
        ax.annotate(v, (6.5, y), fontsize=FS_NOTE, color=c, va="center")
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=FS_NOTE)
    ax.axvline(0, color="0.8", lw=0.5)
    ax.set_xlim(-0.9, 9)
    ax.set_xlabel("estimate (mixed scales; exponents/ratios and correlations)")
    ax.set_title("Drake falsifier ledger, verdicts as adjudicated")
    out(fig, "ral_forest")


# ---- failure taxonomy (single diagram) ------------------------------------
def fig_taxonomy():
    fig, ax = plt.subplots(figsize=(DBLW, DBLW * 0.32)); ax.axis("off")
    cards = [(0.01, "docking spec unmet\n(0% $<$0.5 m)", "approach geometry", "decel approach"),
             (0.26, "anchored gain\nstarvation (11/12)", "covariance collapse", "cov. floor / adaptive $R$"),
             (0.51, "ANEES non-transfer\n(159--229 @450 s)", "bias RW $>$ $Q$", "horizon-scoped claims"),
             (0.76, "guard unexercised\n(ON $\\equiv$ OFF)", "$\\hat\\sigma_i$ lags", "lag-aware margin")]
    for x, head, cause, fix in cards:
        ax.add_patch(FancyBboxPatch((x, 0.62), 0.22, 0.3, boxstyle="round,pad=0.01",
                     fc="#f2f2f2", ec=C_EST, transform=ax.transAxes))
        ax.text(x + 0.11, 0.77, head, fontsize=FS_NOTE, ha="center", va="center",
                transform=ax.transAxes)
        ax.add_patch(FancyBboxPatch((x, 0.34), 0.22, 0.22, boxstyle="round,pad=0.01",
                     fc="#f2f2f2", ec=C_BEACON, transform=ax.transAxes))
        ax.text(x + 0.11, 0.45, "cause:\n" + cause, fontsize=FS_NOTE, ha="center",
                va="center", transform=ax.transAxes)
        ax.add_patch(FancyBboxPatch((x, 0.04), 0.22, 0.24, boxstyle="round,pad=0.01",
                     fc="#f2f2f2", ec=C_GOOD, transform=ax.transAxes))
        ax.text(x + 0.11, 0.16, "remedy:\n" + fix, fontsize=FS_NOTE, ha="center",
                va="center", transform=ax.transAxes)
    ax.set_title("Failure/limit taxonomy: finding $\\to$ cause $\\to$ remedy")
    out(fig, "ral_taxonomy")


# ---- architecture (reuse tcns-style, wider) -------------------------------
def fig_arch():
    fig, ax = plt.subplots(figsize=(DBLW, DBLW * 0.4)); ax.axis("off")
    ax.fill_betweenx([0, 1], 0, 0.30, color=C_FILL, alpha=0.6)
    ax.text(0.15, 0.96, "PLANT (Drake)", ha="center", fontsize=FS_NOTE,
            color=C_TEXT, transform=ax.transAxes)
    ax.text(0.66, 0.96, "ESTIMATOR (sensors only, linted)", ha="center",
            fontsize=FS_NOTE, color=C_GOOD, transform=ax.transAxes)
    boxes = [(0.01, 0.55, "barge + $N$ ASVs,\ncables, tension", C_FILL),
             (0.01, 0.15, "HydroDrag +\nThruster", C_FILL),
             (0.17, 0.37, "sensors:\nodom/dir/beacon", C_BEACON),
             (0.34, 0.55, "InEKF propagate\n(slaved twist)", C_FILL),
             (0.34, 0.15, "direction +\nbroadside guard", C_FILL),
             (0.53, 0.37, "executed-composite\nfusion (frozen exact)", C_FILL),
             (0.72, 0.55, "comms\n(drops/jitter)", C_FILL),
             (0.72, 0.15, "beacon (agent 0)", C_FILL),
             (0.88, 0.37, "$\\hat G_i$, CI cov", C_FILL)]
    for x, y, lab, fc in boxes:
        ax.add_patch(FancyBboxPatch((x, y), 0.14, 0.22, boxstyle="round,pad=0.008",
                     fc=fc, ec=C_TEXT, transform=ax.transAxes))
        ax.text(x + 0.07, y + 0.11, lab, fontsize=FS_NOTE, ha="center", va="center",
                transform=ax.transAxes)
    ax.text(0.01, 0.02, "commands are truth-free; state reaches the estimator only "
            "through the sensor models (linted by class)", fontsize=FS_NOTE,
            color=C_TEXT, transform=ax.transAxes)
    out(fig, "ral_arch")


# --- merged amplitude+floor ladder: ONE normalized log-log axis -------------
def fig_ladder():
    # Merges the two staleness objects (Fig. amplitude + Fig. floor) onto a
    # single shared axis. Encoding is FACTORED so the legend stays small:
    #   OBJECT  -> colour + epistemic tag  (amplitude PROVEN / floor CONJECTURAL)
    #   PLANT   -> marker + linestyle      (reduced = circle/solid, multibody = square/dashed)
    #   SLOPE   -> two grey reference guide-lines, labelled inline.
    # Each series is normalised to its value at tau=0.1 s so both dimensionally
    # distinct objects share one dimensionless axis and their EXPONENTS (the
    # message) are directly comparable. Absolute units live in the caption.
    from matplotlib.lines import Line2D
    C_AMP, C_FLOOR = color(0), color(1)          # colour encodes the OBJECT
    TREF = 0.1
    def nrm(taus, ys):
        taus = list(np.asarray(taus, float)); ys = np.asarray(ys, float)
        i = min(range(len(taus)), key=lambda k: abs(taus[k] - TREF))
        return ys / ys[i]
    rows = list(csv.reader(open(os.path.join(T1, "e3a_amplitude.csv"))))
    TA = np.array([0.05, 0.1, 0.2, 0.4, 0.8, 1.6])
    amp_t1 = np.array([float(x) for x in next(r for r in rows[1:] if r[0] == "generic")[2:8]])
    d3 = json.load(open(os.path.join(S1, "d3_amplitude.json")))
    amp_dt = np.array(d3["taus"]); amp_dk = np.array(d3["arms"]["fan"]["amp_mean"])
    e3b = json.load(open(os.path.join(T1, "e3b_production.json")))
    fl_t1t = [0.1, 0.2, 0.4, 0.8]
    fl_t1 = np.array([np.median([r["D"] for r in e3b if r["arm"] == "paper" and abs(r["tau"] - t) < 1e-9])
                      for t in fl_t1t])
    prod = json.load(open(os.path.join(S1, "production_d2_d4_v2.json")))
    fl_dt = sorted({r["tau"] for r in prod if r["kind"] == "d2"})
    fl_dk = np.array([np.median([r["D"] for r in prod if r["kind"] == "d2" and abs(r["tau"] - t) < 1e-9])
                      for t in fl_dt])

    fig, ax = F(COLW * 0.92)
    ax.loglog(TA, nrm(TA, amp_t1), "o-", color=C_AMP, ms=4, lw=1.3)
    ax.loglog(amp_dt, nrm(amp_dt, amp_dk), "s--", color=C_AMP, ms=4, lw=1.3)
    ax.loglog(fl_t1t, nrm(fl_t1t, fl_t1), "o-", color=C_FLOOR, ms=4, lw=1.3)
    ax.loglog(fl_dt, nrm(fl_dt, fl_dk), "s--", color=C_FLOOR, ms=4, lw=1.3)
    tg = np.array([0.05, 1.6])
    ax.loglog(tg, (tg / TREF) ** 2, ":", color="0.45", lw=1.0, zorder=1)
    ax.loglog(tg, (tg / TREF) ** 1, "-.", color="0.55", lw=1.0, zorder=1)
    ax.annotate("slope 2", (0.32, (0.32 / TREF) ** 2), color="0.35", fontsize=FS_NOTE,
                rotation=34, ha="center", va="bottom")
    ax.annotate("slope 1", (0.9, (0.9 / TREF) ** 1 * 1.25), color="0.4", fontsize=FS_NOTE,
                rotation=18, ha="center", va="bottom")
    ax.set_xlabel("staleness $\\tau$ (s)")
    ax.set_ylabel("magnitude relative to $\\tau = 0.1$ s")
    ax.set_title("Two staleness objects, two exponents")
    obj = [Line2D([], [], color=C_AMP, lw=2.4, label="holonomy amplitude [PROVEN], slope 2.00"),
           Line2D([], [], color=C_FLOOR, lw=2.4,
                  label="closed-loop floor $D_{ss}$ [CONJECTURAL], $\\approx$1.08")]
    plant = [Line2D([], [], color="0.3", marker="o", ls="-", ms=4, label="reduced plant"),
             Line2D([], [], color="0.3", marker="s", ls="--", ms=4, label="multibody plant")]
    l1 = ax.legend(handles=obj, loc="upper left", fontsize=FS_NOTE - 0.5, framealpha=0.92)
    ax.add_artist(l1)
    ax.legend(handles=plant, loc="lower right", fontsize=FS_NOTE, framealpha=0.92)
    out(fig, "ral_ladder")


# --- artistic scenario / establishing figure (double column) ----------------
def _hero_barge(ax, pose, r=5.5, fc="#3f6f9c", z=6, alpha=1.0):
    x, y, th = pose; c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
    p = np.array([[1.0, 0], [0.30, 0.95], [-0.9, 0.6], [-0.9, -0.6], [0.30, -0.95]]) * r
    ax.add_patch(Polygon(p @ R.T + [x, y], closed=True, fc=fc, ec="k", lw=0.7,
                         zorder=z, alpha=alpha))


def _hero_vessel(ax, pose, cc, r=3.4, z=7):
    x, y, th = pose; c, s = np.cos(th), np.sin(th); R = np.array([[c, -s], [s, c]])
    p = np.array([[1.15, 0], [-0.7, 0.6], [-0.7, -0.6]]) * r
    ax.add_patch(Polygon(p @ R.T + [x, y], closed=True, fc=cc, ec="k", lw=0.5, zorder=z))


def _tow(ax, load_k, asv_k, rb=5.5, rv=3.4, zc=5):
    for i in range(5):
        ax.plot([load_k[0], asv_k[i, 0]], [load_k[1], asv_k[i, 1]], "-",
                color="#5a4a38", lw=0.8, zorder=zc)
        _hero_vessel(ax, asv_k[i], AC[i], r=rv, z=zc + 2)
    _hero_barge(ax, load_k, r=rb, z=zc + 1)


def _geom_inset(axi):
    # The constraint geometry (former fig:geom content): load frame g_L, attach
    # point a_j, taut cable length l, load-frame cable direction sigma^(j).
    RED = "#b3402f"; CAB = "#5a4a38"; FR = "0.42"
    p = np.array([[1.0, 0], [0.30, 0.95], [-0.9, 0.6], [-0.9, -0.6], [0.30, -0.95]])
    axi.add_patch(Polygon(p, closed=True, fc="#e9edf1", ec="#4a6072", lw=1.1, zorder=3))
    axi.plot(0, 0, ".", color="k", ms=4.5, zorder=6)
    axi.annotate("$g_L$", (-0.22, -0.28), fontsize=FS_NOTE, ha="right", va="top", zorder=6)
    # load-frame axes x_L, y_L
    axi.annotate("", xy=(1.75, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=FR, lw=1.1), zorder=4)
    axi.annotate("", xy=(0, 1.75), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=FR, lw=1.1), zorder=4)
    axi.annotate("$x_L$", (1.9, -0.02), fontsize=FS_NOTE, va="center", ha="left")
    axi.annotate("$y_L$", (-0.06, 1.92), fontsize=FS_NOTE, ha="center", va="bottom")
    # attach point a_j (arrow g_L -> a_j)
    aj = np.array([0.72, 0.46])
    axi.annotate("", xy=aj, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.0), zorder=4)
    axi.plot(*aj, "o", color=RED, ms=4.5, zorder=6)
    axi.annotate("$a_j$", (0.30, 0.78), fontsize=FS_NOTE, color=RED, ha="right", va="bottom", zorder=6)
    # taut cable a_j -> vessel j (length l)
    ac = np.radians(30); vj = aj + 3.6 * np.array([np.cos(ac), np.sin(ac)])
    axi.plot([aj[0], vj[0]], [aj[1], vj[1]], "-", color=CAB, lw=2.1, zorder=4)
    axi.annotate("$l$", (aj + vj) / 2 + [-0.55, 0.42], fontsize=FS_NOTE, color=CAB, ha="center")
    _hero_vessel(axi, np.r_[vj, ac + np.pi - 0.4], "#8fb0cf", r=0.85, z=7)
    axi.annotate("vessel $j$", vj + [0.4, 0.9], fontsize=FS_NOTE - 0.5, ha="center", va="bottom")
    # sigma^(j): load-frame cable angle at a_j (arc from +x_L to the cable)
    axi.plot([aj[0], aj[0] + 1.7], [aj[1], aj[1]], "-", color="0.62", lw=0.8, zorder=5)
    axi.add_patch(Arc(aj, 2.6, 2.6, theta1=0, theta2=30, color="0.2", lw=1.4, zorder=5))
    axi.annotate("$\\sigma^{(j)}$", aj + [1.62, 0.30], fontsize=FS_NOTE, color="0.1", ha="left", va="center")
    # the fan: two faint cables + vessels
    for aa, av in [((-0.85, 0.45), (-3.4, 2.1)), ((0.15, -0.9), (0.5, -3.8))]:
        axi.plot([aa[0], av[0]], [aa[1], av[1]], "-", color="#9a8b78", lw=1.1, alpha=0.5, zorder=2)
        axi.add_patch(Circle(av, 0.44, fc="#cdd6df", ec="#4a6072", lw=0.6, alpha=0.8, zorder=2))
    axi.set_xlim(-4.7, 7.0); axi.set_ylim(-4.9, 5.8)


def fig_scenario_hero():
    ts, load, asv, z = _load()
    P = load[:, :2]
    WATER = "#cfe6f5"; EDGE = "#6f9bc0"; LAND = "#ece3d0"; DEEP = "#3f6f9c"
    fig, ax = plt.subplots(figsize=(DBLW, DBLW * 0.47))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-66, 352); ax.set_ylim(-76, 142)
    # beige fills the ENTIRE axes (transAxes) so no label ever lands on white
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc=LAND, ec="none", zorder=-3))
    # water channel corridor (schematic width) along the recorded path
    Ps = P[::25]
    tg = np.gradient(Ps, axis=0); tg /= (np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9)
    nm = np.stack([-tg[:, 1], tg[:, 0]], 1); W = 25
    poly = np.vstack([Ps + W * nm, (Ps - W * nm)[::-1]])
    ax.add_patch(Polygon(poly, closed=True, fc=WATER, ec=EDGE, lw=1.3, zorder=1))
    ax.plot(P[:, 0], P[:, 1], ":", color=DEEP, lw=1.0, alpha=0.55, zorder=2)
    # direction-of-travel chevrons
    for fr in [0.16, 0.40, 0.60, 0.86]:
        k = int(fr * len(P)); k2 = min(k + 25, len(P) - 1)
        ax.annotate("", xy=P[k2], xytext=P[k], zorder=3,
                    arrowprops=dict(arrowstyle="-|>", color=DEEP, lw=1.7, alpha=0.85))
    # tow snapshots along the transit
    for t in [0, 120, 250, 340, 445]:
        k = int(np.argmin(np.abs(ts - t)))
        _tow(ax, load[k], asv[k])
        ax.annotate(f"{t}s", (P[k, 0], P[k, 1] - 16), fontsize=FS_NOTE, ha="center",
                    va="top", color=C_TEXT, zorder=9)
    # title (transAxes, top-centre)
    ax.text(0.5, 0.95, "The Blind Harbor Transit", transform=ax.transAxes,
            ha="center", va="top", fontsize=11, weight="bold", color="#22303c")
    # START (data, left of the first tow)
    ax.annotate("START\nGNSS-denied", (-38, -7), fontsize=FS_NOTE + 1, weight="bold",
                ha="center", va="center", color="#33475a", zorder=9)
    ax.annotate("", xy=(-4, -0.5), xytext=(-17, -4),
                arrowprops=dict(arrowstyle="-|>", color="#33475a", lw=1.2), zorder=9)
    # dogleg (data, well below the channel so it clears the water)
    kt = int(np.argmin(np.abs(ts - 242)))
    ax.annotate("dogleg turn", (P[kt, 0] + 6, P[kt, 1] - 48), fontsize=FS_NOTE,
                style="italic", ha="center", va="top", color=DEEP, zorder=9)
    # DOCK + single beacon; label up-left of the rings with a leader
    dk = P[-1] + np.array([10.0, 8.0])
    for rr in [11, 18, 25]:
        ax.add_patch(Circle(dk, rr, fc="none", ec=C_BEACON, lw=0.9, ls=":", alpha=0.7, zorder=4))
    ax.add_patch(Circle(dk, 3.2, fc=C_BEACON, ec="k", lw=0.6, zorder=9))
    ax.annotate("DOCK -- single beacon\n(first & only absolute fix)", (286, 121),
                fontsize=FS_NOTE + 1, weight="bold", ha="center", va="bottom",
                color="#8a5a00", zorder=9)
    ax.annotate("", xy=(dk[0], dk[1] + 20), xytext=(286, 116),
                arrowprops=dict(arrowstyle="-|>", color="#8a5a00", lw=1.0), zorder=9)
    # geometry inset + its title (title drawn on the main axes, so it stays on beige)
    axi = ax.inset_axes([0.015, 0.50, 0.30, 0.41]); axi.set_aspect("equal"); axi.axis("off")
    for sp in axi.spines.values():
        sp.set_visible(False)
    axi.add_patch(plt.Rectangle((0, 0), 1, 1, transform=axi.transAxes, fc="white",
                  ec="0.6", lw=0.8, zorder=0, alpha=0.96))
    _geom_inset(axi)
    ax.text(0.155, 0.925, "the tow geometry", transform=ax.transAxes, ha="center",
            va="bottom", fontsize=FS_NOTE, style="italic", color="#333")
    # scale bar (data, lower-left)
    ax.plot([16, 66], [-56, -56], "-", color=C_TEXT, lw=2.4, zorder=9)
    ax.text(41, -63, "50 m", ha="center", va="top", fontsize=FS_NOTE, color=C_TEXT, zorder=9)
    out(fig, "ral_scenario_hero")


# --- merged cables + hero-D on a shared time axis (twin y) ------------------
def fig_timeline():
    # Merges fig:cables (constraint tautness) and fig:heroD (D + gauge, the pin
    # shock) over the SAME 450 s transit. Twin y-axes are the honest tool here:
    # two different physical quantities on one shared timeline (no slope to
    # compare, unlike the amplitude/floor ladder).
    #   LEFT  (log, m^2): disagreement D and gauge-kernel component -- the story.
    #   RIGHT (linear, m): cable taut-band -- muted context.
    ts, load, asv, z = _load()
    fig, ax = F(COLW * 0.8)
    # shared event markers (behind everything)
    ax.axvspan(200, 260, color=C_BEACON, alpha=0.16, lw=0, zorder=0)
    ax.axvline(410, color=C_BEACON, ls=":", lw=1.2, zorder=2)
    # RIGHT axis: cable taut band (context), drawn first / underneath
    ax2 = ax.twinx()
    d = np.stack([np.hypot(asv[:, i, 0] - load[:, 0], asv[:, i, 1] - load[:, 1])
                  for i in range(5)], 1)
    ax2.fill_between(ts, d.min(1), d.max(1), color=C_INERT, alpha=0.38, lw=0,
                     zorder=1, label="cable length band (taut)")
    ax2.plot(ts, d.mean(1), color=C_INERT, lw=1.0, zorder=1)
    ax2.set_ylim(0, 26)
    ax2.set_ylabel("load--vessel distance (m)", color="0.4")
    ax2.tick_params(axis="y", colors="0.4")
    ax2.spines["right"].set_color("0.6"); ax2.spines["right"].set_visible(True)
    # LEFT axis: D and gauge-kernel (log), drawn ON TOP of the band
    ax.set_zorder(ax2.get_zorder() + 1); ax.patch.set_visible(False)
    ax.semilogy(ts, np.maximum(z["D"], 1e-6), "-", color=color(0), lw=1.4,
                zorder=5, label="disagreement $D$")
    ax.semilogy(ts, np.maximum(z["kern"], 1e-6), "--", color=color(3), lw=1.4,
                zorder=5, label="gauge-kernel component")
    ax.set_ylim(1e-6, 5e3)
    ax.set_xlim(float(ts.min()), float(ts.max()))
    ax.set_xlabel("$t$ (s)")
    ax.set_ylabel("$D$, gauge-kernel  (m$^2$, log)")
    ax.annotate("dogleg", (230, 1.6e3), fontsize=FS_NOTE, color=C_BEACON, ha="center")
    ax.annotate("beacon", (405, 3e-6), fontsize=FS_NOTE, color=C_BEACON,
                rotation=90, va="bottom", ha="right")
    ax.set_title("Cables stay taut while the gauge drifts and the beacon pins")
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=FS_NOTE, loc="lower left", framealpha=0.92)
    out(fig, "ral_timeline")


if __name__ == "__main__":
    for f in [fig_scenario, fig_staleness, fig_transit, fig_cables, fig_hero_traj,
              fig_hero_D, fig_gauge_trails, fig_gauge_err, fig_agent_errors,
              fig_score_box, fig_score_cdf, fig_v2seeds, fig_docking_zoom,
              fig_docking_cdf, fig_baseline_tracks, fig_baseline_err,
              fig_robust_drops, fig_robust_guard, fig_f4a, fig_f4b, fig_f4c,
              fig_cross_tier, fig_d9, fig_forest, fig_taxonomy, fig_arch, fig_ladder, fig_timeline]:
        try:
            f()
        except Exception as e:
            print("FAIL", f.__name__, repr(e)[:180])
    print("RA-L IEEE figures done")
