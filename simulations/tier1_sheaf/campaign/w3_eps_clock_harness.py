"""W3 instrumented harness — eps(tau) probe + per-agent CLOCK OFFSET injection.

This is a VERSIONED FORK of `simulations/tier1_sheaf/experiments/e3b_floor.run` (which is left
untouched, per the campaign rules). Everything outside the two new features is a
line-for-line copy, and `w3_regression_check()` asserts bit-identity of D_ss
against the parent harness whenever both new features are off.

FEATURE 1 — offline eps probe (Paper B mismatch expansion).
    r_ij(tau) = tau*eps + (tau^2/2)(xidot + [eps, xi])
rests on eps being a tau-INDEPENDENT disagreement between the sender's and the
receiver's reconstructed load twists. Operationally (task spec):

    eps_{i<-j}(t) = xi_hat_i(t) - xibar_j(t; tau),
    xibar_j(t; tau) = (1/tau) * int_{t-tau}^{t} xi_hat_j(u) du      (trapezoid)

with xi_hat_a(u) = Ad_{m(s_hat_a(u))} zeta_meas_a(u) — EXACTLY the object
`fuse_paper` builds its transport from (raw odometry, no bias correction, no
lever), evaluated for agent `a` from ITS OWN information.

TRUTH-ISOLATION BOUNDARY. xibar_j is a SENDER-side integral. The receiver has
neither the sender's odometry stream nor its shape estimate over the lag window,
so it cannot form this quantity; computing it inside the leaf would leak sender
state into the receiver and void the isolation property the papers rest on. It is
therefore computed HARNESS-SIDE, read-only, from the per-agent histories the
harness already owns, and is never fed back into any filter. The probe consumes
no RNG and touches no FilterState — with `eps_probe=True` the simulated
trajectory is bit-identical to `eps_probe=False` (asserted in the driver).

Exact algebraic split logged alongside (the referee's two channels):
    eps = d_inst + d_lag,
    d_inst = xi_hat_i(t) - xi_hat_j(t)      cross-agent disagreement at one instant
                                            (correlated through the shared load
                                            motion and through prior fusion)
    d_lag  = xi_hat_j(t) - xibar_j(t; tau)  the sender's own lag-average deficit,
                                            (tau/2)*xidot_j + O(tau^2) by Taylor
so E||eps||^2 = E||d_inst||^2 + 2E<d_inst,d_lag> + E||d_lag||^2 is decomposed
into a channel that is tau-independent by construction and a channel that is not.

FEATURE 2 — per-agent constant CLOCK OFFSET b_a (unknown to every agent).
Packet jitter (already characterized) randomizes the realized age; a clock offset
BIASES it. Sender j stamps with its own clock, receiver i differences with its
own clock, so the age entering the fast-forward and the CI age-inflation is

    age_used = tau + (b_j - b_i)          [j = sender, i = receiver]

while the packet's PHYSICAL arrival is unchanged (the ring delay is untouched).
This is injected exactly where the Drake fabric would inject it — at the
timestamp/age computation on the receive path (`comms.py`'s stamp is the tier-2
equivalent) — and it is fed to BOTH consumers of the age: the transport
`age * xi_hat_i` and `ci_fuse_G(..., age)`. Clock offsets are drawn/assigned by
the DRIVER (not here) from a dedicated RNG stream, so the plant and sensor noise
streams are bit-identical across the clock arms and the comparison is paired.

`clock_bias != None` puts the run OUTSIDE protocol class P (realized ages are
heterogeneous and biased); the per-fuse exactness assert is gated off, exactly as
for the jitter/drop arms, and the run is captioned as a robustness
characterization, not a theorem test.
"""
from __future__ import annotations

import numpy as np

import estimator_core as ec
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.core.se2 import Log, inv
from tier1_sheaf.plant.reduced import ReducedConfig, ReducedPlant
from tier2_drake.blind_harbor.sensors import KAPPA_DIR
from tier1_sheaf.experiments.e3b_floor import DC, KAPPA_GAIN, draw_formation, _FrozenShapePlant
from analysis.metrics import position_error, heading_error, pose_error

__all__ = ["run_instrumented", "w3_regression_check"]

VERSION = "w3-2026-08-08"


def run_instrumented(tau: float, form_id: int, seed: int, *, fuse_rule="paper",
                     eta_profile="persistent_turn", frozen=False, noise_on=True,
                     Tend=120.0, l=1.0, N=5, v_ref=0.8, s0_override=None, dc=None,
                     plant_noise=None, jitter_frac=0.0, drop_p=0.0, dt=0.01,
                     edges=None, allow_lag0=False, init_sampled=False,
                     init_gamma=1.0, kappa_g=None,
                     clock_bias=None, clock_clamp=False,
                     eps_probe=False, truth_probe=False):
    """Fork of e3b_floor.run. Returns a dict; ["D"] is the parent's return value."""
    s0 = (np.asarray(s0_override, dtype=float) if s0_override is not None
          else draw_formation(form_id, N))
    DCr = DC if dc is None else float(dc)
    cfg = ReducedConfig(N=N, l=l, dt=dt, v_ref=v_ref,
                        noise_on=(noise_on if plant_noise is None else plant_noise),
                        eta_profile=eta_profile)
    Plant = _FrozenShapePlant if frozen else ReducedPlant
    plant = Plant(cfg, s0, int(np.random.SeedSequence([seed, form_id, 3])
                              .generate_state(1)[0] % (2**31)))

    rng = np.random.default_rng(np.random.SeedSequence([seed, form_id, 7]))
    beta = np.array([rng.normal(0.0, 0.01) if noise_on else 0.0 for _ in range(N)])
    gyro_bias = np.zeros(N)

    if init_sampled:
        g2 = float(init_gamma) ** 2
        sts = [ec.FilterState.initial_sampled(
                   s0[j].copy(), l,
                   np.random.default_rng(np.random.SeedSequence([seed, form_id, j, 13])),
                   P0_G=1e-4 * g2, P0_s=4e-2 * g2, P0_beta=1e-4 * g2,
                   P0_bg=1e-8 * g2, P0_mv=9e-4 * g2)
               for j in range(N)]
    else:
        sts = [ec.FilterState.initial(s0[j].copy(), l) for j in range(N)]
    alpha = (KAPPA_GAIN if kappa_g is None else float(kappa_g)) * DCr
    lag = int(round(tau / DCr))
    cb = None if clock_bias is None else np.asarray(clock_bias, dtype=float)
    in_P = (jitter_frac == 0.0 and drop_p == 0.0 and cb is None)
    assert lag >= (0 if allow_lag0 else 1) and abs(lag * DCr - tau) < 1e-9, \
        f"tau={tau} not representable on the DC={DCr} send grid"
    if edges is None:
        nbrs = [[(j - 1) % N, (j + 1) % N] for j in range(N)]
    else:
        nbrs = [[] for _ in range(N)]
        for a, b in edges:
            nbrs[a].append(b); nbrs[b].append(a)
    ring: list[list] = [[] for _ in range(N)]
    stamps = np.full((N, max(len(x) for x in nbrs)), -1.0)
    zeta_meas = [np.zeros(3) for _ in range(N)]
    zeta_new = [np.zeros(3) for _ in range(N)]
    dir_meas = [float(s0[j, 1]) for j in range(N)]
    dir_new = [float(s0[j, 1]) for j in range(N)]

    steps = int(round(Tend / cfg.dt))
    k_eval = int(np.ceil(0.7 * steps))
    k50 = int(round(0.02 / dt)); k20 = int(round(0.05 / dt))
    k20_off = int(round(0.01 / dt))
    kdc = int(round(DCr / cfg.dt))
    for name, per, k in (("50Hz", 0.02, k50), ("20Hz", 0.05, k20), ("DC", DCr, kdc)):
        assert abs(k * dt - per) < 1e-12, f"dt={dt} incommensurate with {name}"

    # ---- W3 instrumentation state (read-only w.r.t. the simulated trajectory) ----
    lag_steps = int(round(tau / dt))
    assert abs(lag_steps * dt - tau) < 1e-12, "tau not on the dt grid (eps window)"
    xi_hist = np.full((steps, N, 3), np.nan) if eps_probe else None
    E = dict(n=0, eps2=0.0, inst2=0.0, lag2=0.0, cross=0.0, xi2=0.0,
             eps_sum=np.zeros(3), eps2_comp=np.zeros(3), inst_sum=np.zeros(3))
    CK = dict(n=0, n_neg=0, age_sum=0.0, age2_sum=0.0)
    TR = dict(n=0, pos=0.0, ang=0.0, pose2=0.0, pos_cm=0.0)

    def _probe(j, src, k):
        w = xi_hist[k - lag_steps:k + 1, src]
        xibar = (w.sum(axis=0) - 0.5 * (w[0] + w[-1])) / lag_steps
        xi_self = xi_hist[k, j]
        eps = xi_self - xibar
        d_inst = xi_self - xi_hist[k, src]
        d_lag = xi_hist[k, src] - xibar
        E["n"] += 1
        E["eps2"] += float(eps @ eps)
        E["inst2"] += float(d_inst @ d_inst)
        E["lag2"] += float(d_lag @ d_lag)
        E["cross"] += 2.0 * float(d_inst @ d_lag)
        E["xi2"] += float(xi_self @ xi_self)
        E["eps_sum"] += eps
        E["eps2_comp"] += eps * eps
        E["inst_sum"] += d_inst

    D_hist = []
    for k in range(steps):
        t = plant.t
        if k % k50 == 0:                                    # 50 Hz odometry
            tw = plant.body_twists()
            for j in range(N):
                z = np.asarray(tw[j], dtype=float).copy()
                if noise_on:
                    gyro_bias[j] += rng.normal(0.0, np.radians(0.01)) * np.sqrt(0.02)
                    z[0] = z[0] * (1.0 + beta[j]) + rng.normal(0.0, 0.01 + 0.02 * abs(z[0]))
                    z[1] = z[1] + rng.normal(0.0, 0.01)
                    z[2] = z[2] + gyro_bias[j] + rng.normal(0.0, np.radians(0.2))
                zeta_meas[j] = zeta_new[j]
                zeta_new[j] = z

        if eps_probe and k >= k_eval - lag_steps:           # W3: sender/receiver
            for j in range(N):                              # twist reconstructions
                xi_hist[k, j] = Ad_m(sts[j].s[0], sts[j].s[1], sts[j].l) @ zeta_meas[j]

        if k % kdc == 0:                                    # send epoch: snapshot tx
            for j in range(N):
                xi_tx = Ad_m(sts[j].s[0], sts[j].s[1], sts[j].l) @ zeta_meas[j]
                ring[j].append((t, sts[j].G.copy(), sts[j].s.copy(),
                                sts[j].P[:3, :3].copy(), xi_tx.copy()))
            idx = len(ring[0]) - 1 - lag
            if idx >= 0 and fuse_rule != "off":
                for j in range(N):
                    for slot, src in enumerate(nbrs[j]):
                        if drop_p > 0.0 and rng.random() < drop_p:
                            continue                              # erasure at reception
                        idx_j = idx
                        if jitter_frac > 0.0:
                            extra = rng.integers(0, max(int(np.ceil(jitter_frac * lag)), 1) + 1)
                            idx_j = max(idx - int(extra), 0)
                        stamp, G_nb, s_nb, P_nb, xi_nb = ring[src][idx_j]
                        if stamp <= stamps[j, slot]:
                            continue
                        age = t - stamp
                        if in_P:
                            assert abs(age - tau) < 1e-9, \
                                f"realized age {age} != tau {tau}"   # P-class assert
                        age_used = age
                        if cb is not None:                        # W3: clock offset
                            age_used = age + (cb[src] - cb[j])     # b_sender - b_recv
                            CK["n"] += 1
                            CK["age_sum"] += age_used
                            CK["age2_sum"] += age_used ** 2
                            if age_used < 0.0:
                                CK["n_neg"] += 1
                                if clock_clamp:
                                    age_used = 0.0
                        if eps_probe and k >= k_eval:
                            _probe(j, src, k)
                        sts[j], _rec = ec.fuse_with_rule(
                            fuse_rule, sts[j], G_nb, s_nb, age_used, zeta_meas[j],
                            alpha, 1.0, src, xi_nb=xi_nb)
                        P_new, _ = ec.ci_fuse_G(sts[j].P, P_nb, age_used)
                        sts[j] = sts[j].replace(P=P_new)
                        stamps[j, slot] = stamp
            elif idx >= 0 and fuse_rule == "off" and eps_probe and k >= k_eval:
                for j in range(N):                          # VIRTUAL probe schedule:
                    for src in nbrs[j]:                     # same epochs/edges, no fusion
                        _probe(j, src, k)
        if k % k50 == 0:                                    # 50 Hz propagate
            for j in range(N):
                sts[j] = ec.propagate(sts[j], zeta_meas[j], 0.02,
                                      shape_motion_correction=False)
        if k % k20 == k20_off:                              # 20 Hz direction
            for j in range(N):
                sts[j] = ec.update_direction(sts[j], dir_meas[j], KAPPA_DIR)
                dir_meas[j] = dir_new[j]
                dir_new[j] = plant.s[j, 1] + (rng.normal(0.0, 1.0 / np.sqrt(KAPPA_DIR))
                                              if noise_on else 0.0)

        plant.step()
        if k >= k_eval:                                     # M4, last 30%, all pairs
            Gs = [sts[j].G for j in range(N)]
            D_hist.append(np.mean([np.sum(Log(inv(Gs[i]) @ Gs[jj]) ** 2)
                                   for i in range(N) for jj in range(i + 1, N)]))
            if truth_probe:
                Gt = plant.G
                e_bar = np.zeros(2)
                for j in range(N):
                    TR["pos"] += position_error(Gs[j], Gt)
                    TR["ang"] += abs(heading_error(Gs[j], Gt))
                    e = pose_error(Gs[j], Gt)
                    TR["pose2"] += float(e @ e)
                    e_bar += Gs[j][:2, 2] - Gt[:2, 2]
                TR["n"] += N
                TR["pos_cm"] += float(np.linalg.norm(e_bar / N))

    out = dict(D=float(np.mean(D_hist)), tau=float(tau), form=int(form_id),
               seed=int(seed), version=VERSION)
    if eps_probe and E["n"] > 0:
        n = E["n"]
        out["eps"] = dict(
            n_events=n,
            E_eps2=E["eps2"] / n, E_inst2=E["inst2"] / n, E_lag2=E["lag2"] / n,
            E_cross=E["cross"] / n, E_xi2=E["xi2"] / n,
            mean_eps=(E["eps_sum"] / n).tolist(),
            E_eps2_comp=(E["eps2_comp"] / n).tolist(),
            mean_d_inst=(E["inst_sum"] / n).tolist())
    if cb is not None:
        out["clock"] = dict(n_events=CK["n"], frac_negative_age=CK["n_neg"] / max(CK["n"], 1),
                            mean_age=CK["age_sum"] / max(CK["n"], 1),
                            rms_age=float(np.sqrt(CK["age2_sum"] / max(CK["n"], 1))),
                            bias=cb.tolist(), clamped=bool(clock_clamp))
    if truth_probe and TR["n"] > 0:
        out["truth"] = dict(pos_rmsish=TR["pos"] / TR["n"], ang=TR["ang"] / TR["n"],
                            pose2=TR["pose2"] / TR["n"],
                            pos_common_mode=TR["pos_cm"] / (TR["n"] / N))
    return out


def w3_regression_check(cells=((0.4, 0, 0), (1.6, 3, 1))) -> dict:
    """Assert the fork reproduces e3b_floor.run BIT-IDENTICALLY with W3 off,
    and that the eps probe is trajectory-neutral (probe on == probe off)."""
    from tier1_sheaf.experiments.e3b_floor import run as parent
    rows = []
    for tau, form, seed in cells:
        d_par = parent(tau, form, seed)
        d_fork = run_instrumented(tau, form, seed)["D"]
        d_prob = run_instrumented(tau, form, seed, eps_probe=True,
                                  truth_probe=True)["D"]
        rows.append(dict(tau=tau, form=form, seed=seed, parent=d_par, fork=d_fork,
                         fork_probed=d_prob,
                         identical=bool(d_par == d_fork == d_prob)))
    return dict(cells=rows, all_identical=all(r["identical"] for r in rows))


if __name__ == "__main__":
    import json
    print(json.dumps(w3_regression_check(), indent=1))
