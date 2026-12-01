"""Covariance-rule sensitivity of the floor exponent/mixture (reviewer #3).
Paper-rule floor under four STABLE fusion-covariance rules:
  baseline = ci_fuse_G ; frozen = no P update at fusion ;
  avg = naive pose-block average 0.5(P+P_nb) ; floor = CI then diagonal floor 1e-2.
If the mean-pose trajectory is covariance-rule-independent (fixed-gain fusion +
fixed-gain direction channel; G/shape P blocks decoupled), D and (a,b) are invariant."""
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import estimator_core as ec
from tier1_sheaf.core.se2 import Log, inv
from tier1_sheaf.plant.reduced import ReducedConfig, ReducedPlant
from tier2_drake.blind_harbor.sensors import KAPPA_DIR
from tier1_sheaf.experiments.e3b_floor import draw_formation, DC, KAPPA_GAIN

TAUS = [0.1, 0.2, 0.4, 0.8, 1.6]
OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e3b_cov_sensitivity.json"


def run(tau, form_id, seed, *, cov="baseline", Tend=120.0, l=1.0, N=5, v_ref=0.8, dt=0.01):
    s0 = draw_formation(form_id, N)
    cfg = ReducedConfig(N=N, l=l, dt=dt, v_ref=v_ref, noise_on=True, eta_profile="persistent_turn")
    plant = ReducedPlant(cfg, s0, int(np.random.SeedSequence([seed, form_id, 3]).generate_state(1)[0] % (2**31)))
    rng = np.random.default_rng(np.random.SeedSequence([seed, form_id, 7]))
    beta = np.array([rng.normal(0.0, 0.01) for _ in range(N)]); gyro_bias = np.zeros(N)
    sts = [ec.FilterState.initial(s0[j].copy(), l) for j in range(N)]
    alpha = KAPPA_GAIN * DC; lag = int(round(tau / DC)); nbrs = [[(j - 1) % N, (j + 1) % N] for j in range(N)]
    ring = [[] for _ in range(N)]; stamps = np.full((N, 2), -1.0)
    zeta_meas = [np.zeros(3) for _ in range(N)]; zeta_new = [np.zeros(3) for _ in range(N)]
    dir_meas = [float(s0[j, 1]) for j in range(N)]; dir_new = [float(s0[j, 1]) for j in range(N)]
    steps = int(round(Tend / cfg.dt)); k_eval = int(np.ceil(0.7 * steps))
    k50 = int(round(0.02 / dt)); k20 = int(round(0.05 / dt)); k20_off = int(round(0.01 / dt)); kdc = int(round(DC / dt))
    D_hist = []
    for k in range(steps):
        t = plant.t
        if k % k50 == 0:
            tw = plant.body_twists()
            for j in range(N):
                z = np.asarray(tw[j], float).copy()
                gyro_bias[j] += rng.normal(0.0, np.radians(0.01)) * np.sqrt(0.02)
                z[0] = z[0] * (1.0 + beta[j]) + rng.normal(0.0, 0.01 + 0.02 * abs(z[0]))
                z[1] = z[1] + rng.normal(0.0, 0.01); z[2] = z[2] + gyro_bias[j] + rng.normal(0.0, np.radians(0.2))
                zeta_meas[j] = zeta_new[j]; zeta_new[j] = z
        if k % kdc == 0:
            for j in range(N):
                ring[j].append((t, sts[j].G.copy(), sts[j].s.copy(), sts[j].P[:3, :3].copy()))
            idx = len(ring[0]) - 1 - lag
            if idx >= 0:
                for j in range(N):
                    for slot, src in enumerate(nbrs[j]):
                        stamp, G_nb, s_nb, P_nb = ring[src][idx]
                        if stamp <= stamps[j, slot]:
                            continue
                        age = t - stamp
                        sts[j], _ = ec.fuse_with_rule("paper", sts[j], G_nb, s_nb, age, zeta_meas[j], alpha, 1.0, src)
                        if cov == "frozen":
                            pass
                        elif cov == "avg":
                            P_new = sts[j].P.copy(); P_new[:3, :3] = 0.5 * (sts[j].P[:3, :3] + P_nb)
                            sts[j] = sts[j].replace(P=P_new)
                        elif cov == "floor":
                            P_new, _ = ec.ci_fuse_G(sts[j].P, P_nb, age); P_new = P_new.copy()
                            for ii in range(3):
                                P_new[ii, ii] = max(P_new[ii, ii], 1e-2)
                            sts[j] = sts[j].replace(P=P_new)
                        else:
                            P_new, _ = ec.ci_fuse_G(sts[j].P, P_nb, age); sts[j] = sts[j].replace(P=P_new)
                        stamps[j, slot] = stamp
        if k % k50 == 0:
            for j in range(N):
                sts[j] = ec.propagate(sts[j], zeta_meas[j], 0.02, shape_motion_correction=False)
        if k % k20 == k20_off:
            for j in range(N):
                sts[j] = ec.update_direction(sts[j], dir_meas[j], KAPPA_DIR)
                dir_meas[j] = dir_new[j]; dir_new[j] = plant.s[j, 1] + rng.normal(0.0, 1.0 / np.sqrt(KAPPA_DIR))
        plant.step()
        if k >= k_eval:
            Gs = [sts[j].G for j in range(N)]
            D_hist.append(np.mean([np.sum(Log(inv(Gs[i]) @ Gs[jj]) ** 2) for i in range(N) for jj in range(i + 1, N)]))
    return float(np.mean(D_hist))


def cell(a):
    cov, tau, f, s = a
    try:
        return dict(cov=cov, tau=tau, form=f, seed=s, D=run(tau, f, s, cov=cov))
    except Exception as e:
        return dict(cov=cov, tau=tau, form=f, seed=s, D=None, err=str(e)[:100])


GRID = [(cov, t, f, s) for cov in ("baseline", "frozen", "avg", "floor")
        for t in TAUS for f in range(12) for s in range(3)]

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=10) as ex:
        res = list(ex.map(cell, GRID, chunksize=6))
    ok = [r for r in res if r["D"] is not None]
    json.dump(res, open(OUT, "w"), indent=1)
    print(f"{len(ok)}/{len(GRID)} ok -> {OUT}")
    T = np.array(TAUS); base = None
    print(f"{'cov':>9} " + " ".join(f'{t:>9}' for t in TAUS) + "   slope    a      b     maxreldev")
    for cov in ("baseline", "frozen", "avg", "floor"):
        vals = [[r["D"] for r in ok if r["cov"] == cov and r["tau"] == t] for t in TAUS]
        if any(len(v) == 0 for v in vals):
            print(f"{cov:>9}  incomplete"); continue
        m = np.array([np.median(v) for v in vals])
        sl = np.polyfit(np.log(T), np.log(m), 1)[0]
        X = np.vstack([T, T**2]).T; a, b = np.linalg.lstsq(X, m, rcond=None)[0]
        dev = "--" if base is None else f"{np.max(np.abs(m - base) / base) * 100:.3f}%"
        if base is None:
            base = m
        print(f"{cov:>9} " + " ".join(f'{x:9.4e}' for x in m) + f"  {sl:.3f}  {a:.3f}  {b:.3f}  {dev}")
