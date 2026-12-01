"""W3 PART 2b — clock offset with the GAUGE PINNED (Drake S1 config).

WHY THIS EXISTS. The floor cells (production D2 / w3_drake_eps_clock) run
GNSS-denied with t_on = inf, so the truth-referenced error there is dominated by
common-mode gauge drift (measured 7.28 m at the S1 horizon) and is structurally
insensitive to anything that only moves the agents RELATIVE to each other — the
clock arms in that cell moved it by <0.1%. Truth-referenced sensitivity can only
be read where the gauge is pinned, i.e. the S1 M-FAB cell: single docking beacon
on agent 0 from t_on = 30 s, evaluated on the anchored window t >= 114 s.

Config = tier2_drake.blind_harbor.s1.CFG VERBATIM (N=5 cycle, Tend=130 s,
tau=0.4, t_on=30, eval_from=114, paper rule, CI). Metrics = the committed S1
metrics: anchored full-state ANEES and the complement sanity value from
s1.anees_and_disagreement (author-ruled gate [0.8, 5.0]), the disagreement D on
the eval window, and fleet-mean truth-referenced position error via
analysis.metrics (LEFT-invariant convention, W0-2).

Injection identical to w3_drake_eps_clock (stamp-shift substitution for
DropJitterGate, edge decoded from the builder's seed); the zero-bias regression
cell is re-run here too and must reproduce the unpatched baseline bit-identically.

Run: python3 simulations/tier2_drake/campaign/w3_drake_clock_anchored.py
"""
import os
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import subprocess
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

from tier2_drake.campaign.w3_drake_eps_clock import clock_draw

N_FORM, N_SEED = 4, 2
DETS = [0.05, 0.1]                      # edge offset 2a in {0.1, 0.2} s at tau = 0.4
WORKERS = 5
OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/w3_drake_clock_anchored.json"
CKPT = OUT + ".partial.jsonl"
VERSION = "w3-2026-08-08"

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

from tier2_drake.blind_harbor.s1 import CFG, run_seed, anees_and_disagreement
from analysis.metrics import position_error, heading_error
import estimator_core as ec
from tier1_sheaf.core.se2 import SE2

rng = np.random.default_rng({form})
cfg = dict(CFG, front_arc=float(rng.uniform(0.9, 1.3)),
           perturb=float(rng.uniform(-0.10, 0.10)))
if BIAS is not None:
    cfg["jitter_ticks"] = 1        # forces the builder to insert the (patched) gate
out = run_seed(cfg, {seed})
anees, comp, D, drift = anees_and_disagreement(cfg, out)

ts, tq, ests = out["ts"], out["truth"], out["ests"]
sel = np.where(ts >= cfg["eval_from"])[0]
pos, ang, pos_a0 = [], [], []
for k in sel:
    Gt = SE2(tq[k, 2], tq[k, 0:2])
    for i in range(cfg["N"]):
        Gh = ests[i][k][ec.SL_G].reshape(3, 3)
        pos.append(position_error(Gh, Gt)); ang.append(abs(heading_error(Gh, Gt)))
        if i == 0:
            pos_a0.append(position_error(Gh, Gt))
print("RESULT " + json.dumps(dict(anees=float(anees), comp=float(comp), D=float(D),
                                  drift=float(drift), pos=float(np.mean(pos)),
                                  ang=float(np.mean(ang)),
                                  pos_anchor=float(np.mean(pos_a0)))))
'''


def cell(args):
    kind, level, form, seed = args
    bias = None if kind == "base" else clock_draw(kind, level, form, seed)
    code = CODE.format(bias=("None" if bias is None else json.dumps(bias)),
                       form=form, seed=seed)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       cwd="/home/hadi/WorkSpace/Anholonomy", timeout=3000)
    for ln in r.stdout.splitlines():
        if ln.startswith("RESULT "):
            return dict(kind=kind, level=level, form=form, seed=seed, **json.loads(ln[7:]))
    return dict(kind=kind, level=level, form=form, seed=seed, anees=None,
                err=(r.stdout + r.stderr)[-300:])


GRID = ([("base", 0.0, f, s) for f in range(N_FORM) for s in range(N_SEED)]
        + [("zero", 0.0, f, s) for f in range(2) for s in range(1)]      # regression
        + [("det", a, f, s) for a in DETS for f in range(N_FORM) for s in range(N_SEED)])


def _load_ckpt():
    done = {}
    if os.path.exists(CKPT):
        for ln in open(CKPT):
            try:
                r = json.loads(ln)
            except Exception:
                continue
            done[(r["kind"], r["level"], r["form"], r["seed"])] = r
    return done


if __name__ == "__main__":
    done = _load_ckpt()
    todo = [g for g in GRID if g not in done]
    print(f"resuming: {len(done)} on disk, {len(todo)} to run", flush=True)
    res = list(done.values())
    with open(CKPT, "a") as ck, ProcessPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(cell, g): g for g in todo}
        for n, f in enumerate(as_completed(futs), 1):
            r = f.result()
            res.append(r); ck.write(json.dumps(r) + "\n"); ck.flush()
            print(f"  {n}/{len(todo)}", flush=True)
    ok = [r for r in res if r.get("anees") is not None]
    print(f"{len(ok)}/{len(GRID)} cells ok", flush=True)
    for r in res:
        if r.get("anees") is None:
            print("FAILED", r["kind"], r["level"], r["form"], r["seed"],
                  r.get("err", "")[:160])

    base = [r for r in ok if r["kind"] == "base"]
    bl = {(r["form"], r["seed"]): r for r in base}
    reg = [dict(form=z["form"], seed=z["seed"], patched=z["anees"],
                unpatched=bl[(z["form"], z["seed"])]["anees"],
                identical=bool(z["anees"] == bl[(z["form"], z["seed"])]["anees"]))
           for z in ok if z["kind"] == "zero" and (z["form"], z["seed"]) in bl]
    print("patch regression (zero-bias == unpatched):", reg, flush=True)

    tab = []
    print("\narm            edge_off   ANEES    D          pos(m)   anchor(m)  ang(rad)")
    for kind, level in [("base", 0.0)] + [("det", a) for a in DETS]:
        rows = [r for r in ok if r["kind"] == kind and r["level"] == level]
        if not rows:
            continue
        row = dict(kind=kind, level=level, n=len(rows),
                   edge_offset=(0.0 if kind == "base" else 2 * level))
        for k in ("anees", "comp", "D", "pos", "pos_anchor", "ang", "drift"):
            row[k] = float(np.mean([r[k] for r in rows]))
        if kind != "base":
            for k in ("anees", "D", "pos", "pos_anchor"):
                pr = [r[k] / bl[(r["form"], r["seed"])][k] for r in rows
                      if (r["form"], r["seed"]) in bl and bl[(r["form"], r["seed"])][k] > 0]
                row[f"{k}_ratio_mean"] = float(np.mean(pr)) if pr else None
                row[f"{k}_ratio_med"] = float(np.median(pr)) if pr else None
        tab.append(row)
        print(f"{kind}({level})".ljust(15) + f"{row['edge_offset']:<10.2f} "
              f"{row['anees']:7.3f}  {row['D']:.3e}  {row['pos']:7.4f}  "
              f"{row['pos_anchor']:7.4f}   {row['ang']:.5f}")

    json.dump(dict(_version=VERSION, _grid=dict(n_form=N_FORM, n_seed=N_SEED,
                                                dets=DETS, cfg="s1.CFG verbatim"),
                   _patch_regression=reg, table=tab, _rows=res),
              open(OUT, "w"), indent=1)
    print("\nwritten", OUT)
