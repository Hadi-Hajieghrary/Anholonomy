"""W3 DRAKE confirmation — eps(tau) probe (Part 1) + clock offset (Part 2) on the
multibody plant, at the D2 production config.

WHY A DRAKE ARM. The floor exponent the referee's objection bears on (1.077
[1.054, 1.102]) is the DRAKE number, so a reduced-plant-only answer would invite
"you measured it on the wrong plant". Config here is the committed D2 production
cell verbatim (Tend = 90 s, eval_from = 63 s, t_on = inf, turn_bias = 0.03,
turn_amp = 0.02, fan formation, N = 5 cycle), so the numbers sit next to
production_d2_d4_v2.json without a config delta.

PART 1 (zero code modification). The Drake leaf already logs, per fusion event,
FusionRecord(t, sender, realized_age, transport_log) with
    transport_log = realized_age * xi_hat_receiver(t)          [fuse.py]
so the receiver's reconstructed load twist is recoverable OFFLINE as
transport_log / realized_age, and the SENDER's own reconstruction is recovered
the same way from the sender's own records — on the 0.1 s send-epoch grid. That
is a pure harness-side read of what run_seed already returns; nothing is fed back
into any filter, and the truth-isolation boundary is untouched (the receiver
still cannot form xibar_j from its own information — we form it from the
harness's global view).

    eps_{i<-j}(t) = xi_hat_i(t) - xibar_j(t; a),
    xibar_j       = (1/a) int_{t-a}^{t} xi_hat_j(u) du   (a = the REALIZED age)

The sender-side integrand is sampled at 0.1 s (the send epoch) and linearly
interpolated inside the window; Tier-1 measures the same object on its 0.01 s
grid, so the two bracket the quadrature error.

PART 2 (clock offset). Injected without editing any production file, by
substituting `s1.DropJitterGate` — the one per-directed-edge system the builder
already knows how to insert — with a pure pass-through that shifts only the
packet STAMP by (b_receiver - b_sender), making the receiver's computed age
    age_used = t - (stamp + b_i - b_j) = tau + (b_j - b_i).
The directed edge is decoded from the seed the production builder passes,
seed = master_seed*1000 + src*16 + j (s1.py), and the decode is asserted. The
zero-bias arm is run as a REGRESSION cell: it must reproduce the unpatched
baseline bit-identically, which is what licenses the substitution.

Run: python3 simulations/tier2_drake/campaign/w3_drake_eps_clock.py
"""
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import subprocess
import numpy as np
from concurrent.futures import ProcessPoolExecutor

# Grid sized for a CONFIRMATORY arm on a heavily-shared box: 3 taus spanning a
# 16x lever (enough for a slope, and the same endpoints as the committed D2 grid)
# x 5 formation draws x 2 seeds. Under-powered relative to the 240-run D2
# production cell and reported as such — it confirms sign and magnitude, it does
# not re-measure the exponent.
TAUS = [0.1, 0.4, 1.6]
N_FORM, N_SEED = 5, 2
TAU_CLOCK = 0.4
DETS = [0.05, 0.1]                       # b_a = a*(-1)^a; edge offset 2a
GAUSS = []
NBOOT = 2000
OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/w3_drake_eps_clock.json"
VERSION = "w3-2026-08-08"


# ---------------------------------------------------------------- offline probe
def eps_from_records(records, t0, tau_nom, N=5):
    """E||eps||^2 and its exact split, from the leaves' FusionRecords only.

    Returns dict(n, E_eps2, E_inst2, E_lag2, E_cross, E_xi2). Events before t0
    (the evaluation window start) and events whose sender history does not cover
    the whole lag window are dropped, and the dropped count is reported.
    """
    # per-agent reconstructed load twist on the send-epoch grid
    series = []
    for a in range(N):
        d = {}
        for r in records[a]:
            if r.realized_age > 1e-9:
                d[round(r.t, 6)] = np.asarray(r.transport_log) / r.realized_age
        ts = np.array(sorted(d))
        series.append((ts, np.stack([d[t] for t in ts]) if len(ts) else np.zeros((0, 3))))

    acc = dict(n=0, eps2=0.0, inst2=0.0, lag2=0.0, cross=0.0, xi2=0.0, dropped=0)
    for i in range(N):
        ts_i, X_i = series[i]
        if not len(ts_i):
            continue
        for r in records[i]:
            if r.t < t0 or r.realized_age <= 1e-9:
                continue
            j = int(r.sender)
            ts_j, X_j = series[j]
            a = float(r.realized_age)
            if not len(ts_j) or ts_j[0] > r.t - a or ts_j[-1] < r.t:
                acc["dropped"] += 1
                continue
            xi_i = np.asarray(r.transport_log) / a
            # trapezoid of the linearly-interpolated sender series over [t-a, t]
            u = np.linspace(r.t - a, r.t, 41)
            W = np.stack([np.interp(u, ts_j, X_j[:, c]) for c in range(3)], axis=1)
            xibar = np.trapezoid(W, u, axis=0) / a
            xi_j_t = np.array([np.interp(r.t, ts_j, X_j[:, c]) for c in range(3)])
            eps = xi_i - xibar
            d_inst = xi_i - xi_j_t
            d_lag = xi_j_t - xibar
            acc["n"] += 1
            acc["eps2"] += float(eps @ eps)
            acc["inst2"] += float(d_inst @ d_inst)
            acc["lag2"] += float(d_lag @ d_lag)
            acc["cross"] += 2.0 * float(d_inst @ d_lag)
            acc["xi2"] += float(xi_i @ xi_i)
    n = max(acc["n"], 1)
    return dict(n=acc["n"], dropped=acc["dropped"], E_eps2=acc["eps2"] / n,
                E_inst2=acc["inst2"] / n, E_lag2=acc["lag2"] / n,
                E_cross=acc["cross"] / n, E_xi2=acc["xi2"] / n)


def clock_draw(kind, level, form, seed, N=5):
    if kind == "det":
        return (float(level) * np.array([(-1.0) ** a for a in range(N)])).tolist()
    if kind == "gauss":
        rng = np.random.default_rng(np.random.SeedSequence(
            [seed, form, 4242, int(round(level * 1e6))]))
        return rng.normal(0.0, float(level), N).tolist()
    return [0.0] * N


# ------------------------------------------------------------------ child cell
CODE = r'''
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import numpy as np

BIAS = {bias}
if BIAS is not None:
    from pydrake.systems.framework import LeafSystem, BasicVector
    from estimator_core.packets import PACKET_LEN
    import tier2_drake.blind_harbor.s1 as s1mod

    class ClockStampShift(LeafSystem):
        """Per-directed-edge clock-offset injection (see driver docstring)."""
        def __init__(self, drop_p, jitter_max_ticks, seed):
            super().__init__()
            e = int(seed) % 1000
            src, j = e // 16, e % 16
            assert 0 <= src < len(BIAS) and 0 <= j < len(BIAS), (seed, src, j)
            self._shift = float(BIAS[j] - BIAS[src])      # b_receiver - b_sender
            self._in = self.DeclareVectorInputPort("pkt_in", BasicVector(PACKET_LEN))
            self.DeclareVectorOutputPort("pkt_out", BasicVector(PACKET_LEN), self._calc)

        def _calc(self, c, o):
            v = np.array(self._in.Eval(c), dtype=float)
            if v[-1] > 0.5:
                v[0] = v[0] + self._shift
            o.set_value(v)

    s1mod.DropJitterGate = ClockStampShift

from tier2_drake.blind_harbor.s1 import CFG, run_seed, floor_metrics
from tier2_drake.campaign.w3_drake_eps_clock import eps_from_records
from analysis.metrics import position_error, heading_error
import estimator_core as ec
from tier1_sheaf.core.se2 import SE2

rng = np.random.default_rng({form})
cfg = dict(CFG, Tend=90.0, eval_from=63.0, t_on=float("inf"), turn_bias=0.03,
           turn_amp=0.02, tau={tau}, formation="fan",
           front_arc=float(rng.uniform(0.7, 1.3)), perturb=float(rng.uniform(-0.15, 0.15)))
if BIAS is not None:
    cfg["jitter_ticks"] = 1        # forces the builder to insert the (patched) gate
out = run_seed(cfg, {seed})
D = floor_metrics(cfg, out)
E = eps_from_records(out["records"], cfg["eval_from"], {tau}, N=cfg["N"])

ts, tq, ests = out["ts"], out["truth"], out["ests"]
sel = np.where(ts >= cfg["eval_from"])[0]
pos, ang = [], []
for k in sel:
    Gt = SE2(tq[k, 2], tq[k, 0:2])
    for i in range(cfg["N"]):
        Gh = ests[i][k][ec.SL_G].reshape(3, 3)
        pos.append(position_error(Gh, Gt)); ang.append(abs(heading_error(Gh, Gt)))
print("RESULT " + json.dumps(dict(D=float(D), eps=E, pos=float(np.mean(pos)),
                                  ang=float(np.mean(ang)))))
'''


def cell(args):
    kind, level, tau, form, seed = args
    bias = None if kind == "base" else clock_draw(kind, level, form, seed)
    code = CODE.format(bias=("None" if bias is None else json.dumps(bias)),
                       tau=tau, form=form, seed=seed)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       cwd="/home/hadi/WorkSpace/Anholonomy", timeout=2400)
    for ln in r.stdout.splitlines():
        if ln.startswith("RESULT "):
            d = json.loads(ln[7:])
            return dict(kind=kind, level=level, tau=tau, form=form, seed=seed, **d)
    return dict(kind=kind, level=level, tau=tau, form=form, seed=seed, D=None,
                err=(r.stdout + r.stderr)[-300:])


GRID = ([("base", 0.0, t, f, s) for t in TAUS for f in range(N_FORM) for s in range(N_SEED)]
        + [("zero", 0.0, TAU_CLOCK, f, s) for f in range(2) for s in range(1)]   # regression
        + [("det", a, TAU_CLOCK, f, s) for a in DETS
           for f in range(N_FORM) for s in range(N_SEED)]
        + [("gauss", g, TAU_CLOCK, f, s) for g in GAUSS
           for f in range(N_FORM) for s in range(N_SEED)])


def cluster_loglog(rows, key, taus, nboot=NBOOT, seed=0):
    forms = sorted({r["form"] for r in rows})
    lut = {(f, t): [r[key] for r in rows if r["form"] == f and r["tau"] == t]
           for f in forms for t in taus}
    T = np.array(taus)
    curve = np.array([np.mean([v for f in forms for v in lut[(f, t)]]) for t in taus])
    rng = np.random.default_rng(seed)
    sl = []
    for _ in range(nboot):
        pick = rng.choice(forms, len(forms), replace=True)
        m = np.array([np.mean([v for f in pick for v in lut[(f, t)]]) for t in taus])
        if np.all(m > 0):
            sl.append(np.polyfit(np.log(T), np.log(m), 1)[0])
    return dict(curve=curve.tolist(), taus=list(taus),
                loglog_slope=np.percentile(sl, [2.5, 50, 97.5]).tolist() if sl else None,
                point_slope=float(np.polyfit(np.log(T), np.log(curve), 1)[0])
                if np.all(curve > 0) else None,
                ratio_max_over_min_tau=float(curve[-1] / curve[0]) if curve[0] > 0 else None)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as ex:
        res = list(ex.map(cell, GRID))
    ok = [r for r in res if r.get("D") is not None]
    print(f"{len(ok)}/{len(GRID)} cells ok")
    for r in res:
        if r.get("D") is None:
            print("FAILED", r["kind"], r["level"], r["tau"], r["form"], r["seed"],
                  r.get("err", "")[:160])

    summary = {"_version": VERSION, "_grid": dict(
        taus=TAUS, n_form=N_FORM, n_seed=N_SEED, tau_clock=TAU_CLOCK, dets=DETS,
        gauss=GAUSS, cfg="D2 production: Tend=90, eval_from=63, t_on=inf, "
                         "turn_bias=0.03, turn_amp=0.02, fan, N=5 cycle",
        age_law="age_used = tau + (b_sender - b_receiver) via packet-stamp shift")}

    # --- regression: zero-bias patched cell must equal the unpatched base cell
    reg = []
    for z in [r for r in ok if r["kind"] == "zero"]:
        b = [r for r in ok if r["kind"] == "base" and r["tau"] == z["tau"]
             and r["form"] == z["form"] and r["seed"] == z["seed"]]
        if b:
            reg.append(dict(form=z["form"], seed=z["seed"], patched=z["D"],
                            unpatched=b[0]["D"], identical=bool(z["D"] == b[0]["D"])))
    summary["_patch_regression"] = reg
    print("patch regression (zero-bias == unpatched):", reg)

    base = [r for r in ok if r["kind"] == "base"]
    print("\n--- PART 1: eps(tau), Drake ---")
    print("tau     E|eps|^2     E|d_inst|^2  E|d_lag|^2   2<.,.>       D_ss       n_ev")
    tab = []
    for t in TAUS:
        sel = [r for r in base if r["tau"] == t]
        row = dict(tau=t, n=len(sel),
                   E_eps2=float(np.mean([r["eps"]["E_eps2"] for r in sel])),
                   E_inst2=float(np.mean([r["eps"]["E_inst2"] for r in sel])),
                   E_lag2=float(np.mean([r["eps"]["E_lag2"] for r in sel])),
                   E_cross=float(np.mean([r["eps"]["E_cross"] for r in sel])),
                   E_xi2=float(np.mean([r["eps"]["E_xi2"] for r in sel])),
                   D=float(np.mean([r["D"] for r in sel])),
                   n_events=float(np.mean([r["eps"]["n"] for r in sel])),
                   dropped=float(np.mean([r["eps"]["dropped"] for r in sel])))
        tab.append(row)
        print(f"{t:<7} {row['E_eps2']:.5e}  {row['E_inst2']:.5e}  {row['E_lag2']:.5e}  "
              f"{row['E_cross']:+.4e}  {row['D']:.3e}  {row['n_events']:.0f}")
    flat = [dict(form=r["form"], tau=r["tau"], E_eps2=r["eps"]["E_eps2"],
                 E_inst2=r["eps"]["E_inst2"], E_lag2=r["eps"]["E_lag2"], D=r["D"])
            for r in base]
    fits = {k: cluster_loglog(flat, k, TAUS) for k in ("E_eps2", "E_inst2", "E_lag2", "D")}
    for k, f in fits.items():
        s = f["loglog_slope"]
        print(f"  {k:9s} log-log slope "
              + (f"{s[1]:.3f} [{s[0]:.3f}, {s[2]:.3f}]" if s else "n/a")
              + (f"   x{f['ratio_max_over_min_tau']:.2f} over the grid"
                 if f["ratio_max_over_min_tau"] else ""))
    summary["part1"] = dict(table=tab, fits=fits)

    print("\n--- PART 2: clock offset, Drake (tau = %.2f) ---" % TAU_CLOCK)
    b04 = [r for r in ok if r["kind"] == "base" and r["tau"] == TAU_CLOCK]
    bl = {(r["form"], r["seed"]): r for r in b04}
    ctab = []
    for kind, level in [("det", a) for a in DETS] + [("gauss", g) for g in GAUSS]:
        rows = [r for r in ok if r["kind"] == kind and r["level"] == level]
        pr = [(r["D"] / bl[(r["form"], r["seed"])]["D"],
               r["pos"] / bl[(r["form"], r["seed"])]["pos"])
              for r in rows if (r["form"], r["seed"]) in bl]
        if not pr:
            continue
        Dr = [p[0] for p in pr]; Pr = [p[1] for p in pr]
        row = dict(kind=kind, level=level, n=len(rows),
                   edge_offset=(2 * level if kind == "det" else None),
                   D=float(np.mean([r["D"] for r in rows])),
                   pos=float(np.mean([r["pos"] for r in rows])),
                   D_base=float(np.mean([r["D"] for r in b04])),
                   pos_base=float(np.mean([r["pos"] for r in b04])),
                   D_ratio_mean=float(np.mean(Dr)), D_ratio_med=float(np.median(Dr)),
                   pos_ratio_mean=float(np.mean(Pr)), pos_ratio_med=float(np.median(Pr)))
        ctab.append(row)
        print(f"{kind}({level}) edge_off={row['edge_offset']}  D {row['D_base']:.3e} -> "
              f"{row['D']:.3e}  x{row['D_ratio_mean']:.3f}   pos {row['pos_base']:.3f} -> "
              f"{row['pos']:.3f} m  x{row['pos_ratio_mean']:.3f}")
    summary["part2"] = ctab

    summary["_rows"] = res
    json.dump(summary, open(OUT, "w"), indent=1)
    print("\nwritten", OUT)
