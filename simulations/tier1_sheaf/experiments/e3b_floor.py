"""T1-E3b — dynamic D_ss floor with MOVING shapes (plan §4.2; C7b, CONJ, F4b).

The decisive Tier-1 cell: the executed frozen-shape null (e3_diagnostic) proved a
static-shape run measures nothing (D_ss ~ 1e-29), so shape motion is mandatory.
This harness runs the SAME estimator_core DIEKF-Sigma as the Drake leaf — identical
tick order (consume -> propagate 50 Hz -> update 20 Hz), identical fusion API
(fuse_with_rule + ci_fuse_G), identical sensor spec (plan §3.4) — on the reduced
plant integrating the shape ODEs along the persistent-turn reference.

Estimator config = the Drake record EXACTLY, including
shape_motion_correction=False: the Path-A correction is validated on straight tow
only (test_corrected_model_tracks_reduced_plant) — its eta-channel is recursive
(no instantaneous eta source without beacon) and under the persistent turn that
recursion is unstable [measured: 1e32 blowup]. Running the identical estimator
config on both plants removes every config delta from the cross-tier overlay.

Formation draw law = the Drake production law mapped into shape coordinates
(sigma_j = attachment-ray angle over +/-front_arc with perturb; sigma_i,j = 0,
vessels start cable-aligned) — the same draws serve the capstone matched config.
Metric = Drake floor_metrics verbatim: all-pairs mean ||Log(G_i^-1 G_j)||^2 on the
last 30%.

Arms: paper (primary) | A1 | A2 | off, x frozen_shapes (regression to the executed
null) x eta profile (persistent_turn primary, straight = D0 control).

SCOPE (dated 2026-07-19): the spec's A3-weights and oosm_augmented arms and the
symmetric/near-symmetric/zero_commutator formation kinds are NOT in this block —
they feed C9/C15, not the C7b falsifier, and follow in the E3c/E6 drivers. The
metric is an inline copy verified equal to Drake floor_metrics (all-pairs form);
factoring into a shared simulations/analysis/metrics.py is queued with the capstone.
"""
from __future__ import annotations

import os

import numpy as np

import estimator_core as ec
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.core.se2 import Log, inv
from tier1_sheaf.plant.reduced import ReducedConfig, ReducedPlant
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

DC = 0.05                     # send epoch = QD5 shipping default: tau grid
                              # {0.05..1.6} exact with lag in {1..32} >= 1
KAPPA_GAIN = 2.0              # alpha = kappa * Dc, the record gain

# --- P5 (executed ordering defect) instrumentation, all default-off ---------
# eps_twist injects a CONSTANT per-agent offset into the odometry sample, i.e. a
# controlled ESTIMATE-LEVEL twist disagreement of magnitude eps (the r_est term
# of wpb_endpoint_pilot). The pattern is fixed once, independent of run seed and
# of eps, so an eps sweep is a pure scaling of one fixed disagreement direction;
# it is centred (sum_j d_j = 0) so eps injects DISAGREEMENT only, never a
# common-mode drift, and normalised so max_j ||d_j|| = 1.
_EPS_DIRS: dict = {}


def eps_dirs(N: int) -> np.ndarray:
    """Fixed, centred, unit-scaled per-agent twist-offset directions (N,3)."""
    if N not in _EPS_DIRS:
        d = np.random.default_rng(20260808).normal(size=(N, 3))
        d -= d.mean(axis=0)
        d /= np.linalg.norm(d, axis=1).max()
        _EPS_DIRS[N] = d
    return _EPS_DIRS[N]


def draw_formation(form_id: int, N: int = 5):
    """Drake production draw law in shape coordinates."""
    rng = np.random.default_rng(form_id)
    front_arc = float(rng.uniform(0.7, 1.3))
    perturb = float(rng.uniform(-0.15, 0.15))
    # E3b draw law [DESIGN, declared]: HALF the Drake attachment-ray arc.
    # Drake's rays are where cables ATTACH; the operating fan compresses forward
    # at steady tow. Full-arc shapes put the outermost vessel within noise-walk
    # distance of the broadside singularity cos(sigma_i)=0 and the truth plant
    # blows up [measured]. The capstone matched config maps measured operating
    # shapes, not rays, so this delta does not break the cross-tier mapping.
    angles = 0.5 * np.linspace(-front_arc, front_arc, N) + perturb
    # sigma_i(0) = sigma(0): vessel heading = load heading, the towing
    # equilibrium of the shape ODEs (sigma_i = 0, vessel-along-cable, is ~1 rad
    # from equilibrium for wide fans and winds the truth plant past broadside
    # [measured blowup]). The draw law's ANGLES carry the Drake matching.
    return np.stack([angles, angles.copy()], axis=1)        # (sigma, sigma_i)


class _FrozenShapePlant(ReducedPlant):
    """Frozen-shape regression arm: G moves, shapes do not (the executed null).
    step() re-pins s afterward — the base step adds Q_S shape noise even with
    zero drift, which would silently unfreeze the arm."""

    def _sdot(self, s, v, eta, eta_j):
        return np.zeros_like(s)

    def step(self):
        s_pin = self.s.copy()
        out = super().step()
        self.s = s_pin
        return out


def run(tau: float, form_id: int, seed: int, *, fuse_rule="paper",
        eta_profile="persistent_turn", frozen=False, noise_on=True,
        Tend=120.0, l=1.0, N=5, v_ref=0.8, s0_override=None, dc=None,
        plant_noise=None, jitter_frac=0.0, drop_p=0.0, dt=0.01,
        edges=None, allow_lag0=False, return_pairs=False, init_sampled=False,
        init_gamma=1.0, kappa_g=None,
        consume_order="forward", return_G=False, eps_twist=0.0,
        tick_sink=None, fusion=None, fusion_sink=None):
    # kappa_g: fusion-gain override for the V6 alpha-scaling falsifier
    # (MASTER_PLAN A1.S2). Default None = the production KAPPA_GAIN = 2.0,
    # so every committed campaign number is bit-identical with it unset.
    # allow_lag0 / return_pairs: WP-A paired-decomposition instrumentation
    # (execution plan P2.1). Both default to the production behaviour, so every
    # committed campaign number is bit-identical with them off.
    #   allow_lag0=True   admits tau = 0, i.e. fusing the packet snapshotted at
    #                     the current epoch (age exactly 0) -- the zero-latency
    #                     limit of THIS estimator, which is the correct paired
    #                     baseline e_0 (the straight-tow control is a different
    #                     manoeuvre and cannot serve as one).
    #   return_pairs=True also returns the per-sample, per-pair se(2) log-errors
    #                     e_ij(t) = Log(G_i^-1 G_j) over the evaluation window,
    #                     the object the C(tau)/Q(tau) decomposition needs.
    # consume_order / return_G / eps_twist: P5 ordering-defect instrumentation
    # (campaign/p5_ordering_defect.py). All three default to the production
    # behaviour, so every committed campaign number is bit-identical with them
    # unset -- asserted by p5_ordering_defect.verify_forward_identity().
    #   consume_order  "forward"        the SHIPPED within-tick schedule
    #                  "reverse"        both loops reversed (the pre-registered arm)
    #                  "reverse_inner"  only each agent's own neighbour sequence
    #                  "reverse_outer"  only the agent loop (provably inert: every
    #                                   packet is read from the tx snapshot taken
    #                                   BEFORE the loop, so no agent can observe
    #                                   another agent's within-tick update)
    # It is a SCHEDULING PERMUTATION of the same fusion events, not a rule
    # change: the multiset of (receiver, sender, stamp, payload) tuples consumed
    # in a tick is identical in both arms.
    # tick_sink: optional list; when given, every fusion tick inside the
    # EVALUATION window appends the receiver's pre-tick FilterState and the exact
    # packet payloads it is about to consume, in forward consume order. That is
    # everything needed to replay a single tick in either order OFFLINE and check
    # the leading-order ordering law against the executed states. Pure sink --
    # nothing is read back, so the run is bit-identical with it attached.
    # edges: undirected edge list for the comms graph (E6 multi-topology);
    # default None = the C_N cycle. Packets flow both ways on each edge.
    # jitter_frac/drop_p > 0 => the ROBUST arm, explicitly OUTSIDE protocol
    # class P (heterogeneous realized ages; the per-fuse exactness assert is
    # gated off). Captioned per plan 4.3: "outside Thm 7.2's uniform-delay
    # hypothesis; a robustness characterization, not a theorem test." 
    # l=1, v=0.8: the Tier-1 unit-cable convention the pre-registered eta band
    # [0.05, 0.25] was written for — feasibility requires eta <= v/l; Drake's
    # l=12 m geometry would cap eta at 0.075 and the formation winds past
    # broadside [measured blowup]. Angles carry the formation mapping; l only
    # scales the lever, and the capstone mapping rescales explicitly.
    s0 = (np.asarray(s0_override, dtype=float) if s0_override is not None
          else draw_formation(form_id, N))
    DCr = DC if dc is None else float(dc)
    cfg = ReducedConfig(N=N, l=l, dt=dt, v_ref=v_ref,
                        noise_on=(noise_on if plant_noise is None else plant_noise),
                        eta_profile=eta_profile)
    Plant = _FrozenShapePlant if frozen else ReducedPlant
    # plant stream keyed on (seed, form): with seed alone, same-seed runs across
    # formations share one process-noise path and replicates are correlated
    # [audit finding — silently narrows the exponent CI]
    plant = Plant(cfg, s0, int(np.random.SeedSequence([seed, form_id, 3])
                               .generate_state(1)[0] % (2**31)))

    assert consume_order in ("forward", "reverse", "reverse_inner", "reverse_outer")
    if consume_order != "forward":
        # a reversed schedule must be a PURE permutation: with drop_p/jitter the
        # two arms would also consume the rng differently and the comparison
        # would no longer isolate ordering.
        assert drop_p == 0.0 and jitter_frac == 0.0, \
            "reversed consume order requires drop_p = jitter_frac = 0 (pure permutation)"
    # ANH_FUSION lets a committed campaign be re-run under the other consumption
    # rule without editing it, which is what keeps the two arms comparable.
    fusion = fusion or os.environ.get("ANH_FUSION", "sequential")
    assert fusion in ("sequential", "batch")
    eps_off = (float(eps_twist) * eps_dirs(N)) if eps_twist else None

    rng = np.random.default_rng(np.random.SeedSequence([seed, form_id, 7]))
    beta = np.array([rng.normal(0.0, 0.01) if noise_on else 0.0 for _ in range(N)])
    gyro_bias = np.zeros(N)

    if init_sampled:
        # P2.4: prior-sampled start, x0_hat ~ N(x0, gamma^2 P0). Default off, so
        # the committed campaigns keep their at-truth start bit-identically.
        g2 = float(init_gamma) ** 2
        sts = [ec.FilterState.initial_sampled(
                   s0[j].copy(), l,
                   np.random.default_rng(np.random.SeedSequence([seed, form_id, j, 13])),
                   P0_G=1e-4 * g2, P0_s=4e-2 * g2, P0_beta=1e-4 * g2,
                   P0_bg=1e-8 * g2, P0_eta=2.5e-3 * g2)
               for j in range(N)]
    else:
        sts = [ec.FilterState.initial(s0[j].copy(), l) for j in range(N)]
    alpha = (KAPPA_GAIN if kappa_g is None else float(kappa_g)) * DCr
    lag = int(round(tau / DCr))
    in_P = (jitter_frac == 0.0 and drop_p == 0.0)
    assert lag >= (0 if allow_lag0 else 1) and abs(lag * DCr - tau) < 1e-9, \
        f"tau={tau} not representable on the DC={DCr} send grid"  # P-class exactness
    if edges is None:
        # default C_N cycle with the ORIGINAL consume order ((j-1)%N, (j+1)%N):
        # the committed e3b/e3c/e10/matched campaigns were produced with this
        # order, and the fusion sequence is order-sensitive at the ~0.7% level
        # [caught by simulations/campaign_replay.py]. Explicit edge lists (E6) keep
        # edge-list order.
        nbrs = [[(j - 1) % N, (j + 1) % N] for j in range(N)]
    else:
        nbrs = [[] for _ in range(N)]
        for a, b in edges:
            nbrs[a].append(b); nbrs[b].append(a)
    ring: list[list] = [[] for _ in range(N)]               # per-agent tx history
    stamps = np.full((N, max(len(x) for x in nbrs)), -1.0)  # newest consumed stamp
    # one-period-stale measurement buffers: the Drake leaf's port Eval reads the
    # PRE-update context, so its propagate consumes the previous 50 Hz odometry
    # sample and its direction update the previous 20 Hz sample [audit] — mirror
    # that freshness here so the cross-tier overlay carries no latency delta
    zeta_meas = [np.zeros(3) for _ in range(N)]             # consumed (stale) sample
    zeta_new = [np.zeros(3) for _ in range(N)]              # freshly sensed sample
    dir_meas = [float(s0[j, 1]) for j in range(N)]
    dir_new = [float(s0[j, 1]) for j in range(N)]

    steps = int(round(Tend / cfg.dt))
    k_eval = int(np.ceil(0.7 * steps))          # integer threshold [audit: float t drift]
    # cadence patterns derived from dt (E10 sweeps dt; all periods must divide)
    k50 = int(round(0.02 / dt)); k20 = int(round(0.05 / dt))
    k20_off = int(round(0.01 / dt))             # +10 ms direction offset [SPEC]
    kdc = int(round(DCr / cfg.dt))
    for name, per, k in (("50Hz", 0.02, k50), ("20Hz", 0.05, k20), ("DC", DCr, kdc)):
        assert abs(k * dt - per) < 1e-12, f"dt={dt} incommensurate with {name}" 
    D_hist = []
    pair_hist = []                       # WP-A: per-sample se(2) log-errors
    G_hist = []                          # P5: per-agent Ghat over the eval window
    t_hist = []                          # P5: matching filter times
    for k in range(steps):
        t = plant.t
        # -- sensors (SPEC §3.4, mirrors tier2 sensors.py) --------------------
        if k % k50 == 0:                                    # 50 Hz odometry
            tw = plant.body_twists()
            for j in range(N):
                z = np.asarray(tw[j], dtype=float).copy()
                if noise_on:
                    gyro_bias[j] += rng.normal(0.0, np.radians(0.01)) * np.sqrt(0.02)
                    z[0] = z[0] * (1.0 + beta[j]) + rng.normal(0.0, 0.01 + 0.02 * abs(z[0]))
                    z[1] = z[1] + rng.normal(0.0, 0.01)
                    z[2] = z[2] + gyro_bias[j] + rng.normal(0.0, np.radians(0.2))
                if eps_off is not None:
                    z = z + eps_off[j]          # controlled twist disagreement
                zeta_meas[j] = zeta_new[j]
                zeta_new[j] = z

        # -- estimator tick, leaf order: consume -> propagate -> update -------
        if k % kdc == 0:                                    # send epoch: snapshot tx
            for j in range(N):
                # xi at the send instant travels with the packet (WP-B endpoint
                # rule); every other arm ignores it, so this changes nothing for
                # the committed campaigns.
                xi_tx = Ad_m(sts[j].s[0], sts[j].s[1], sts[j].l) @ zeta_meas[j]
                ring[j].append((t, sts[j].G.copy(), sts[j].s.copy(),
                                sts[j].P[:3, :3].copy(), xi_tx.copy()))
            idx = len(ring[0]) - 1 - lag
            if idx >= 0 and fuse_rule != "off":
                agents = (range(N - 1, -1, -1)
                          if consume_order in ("reverse", "reverse_outer")
                          else range(N))
                for j in agents:
                    slots = list(enumerate(nbrs[j]))
                    if consume_order in ("reverse", "reverse_inner"):
                        slots = slots[::-1]
                    if tick_sink is not None and k >= k_eval:
                        tick_sink.append(dict(
                            t=float(t), j=int(j), alpha=float(alpha),
                            state=sts[j].copy(), zeta=zeta_meas[j].copy(),
                            packets=[(ring[src][idx][0], ring[src][idx][1].copy(),
                                      ring[src][idx][2].copy(), ring[src][idx][4].copy(),
                                      int(src)) for _s, src in slots]))
                    pending = []
                    for slot, src in slots:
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
                                f"realized age {age} != tau {tau}"   # P-class per-fuse assert
                        pending.append(dict(slot=slot, sender=src, stamp=stamp,
                                            G_nb=G_nb, s_nb=s_nb, P_nb=P_nb,
                                            xi_nb=xi_nb, age=age, w=1.0,
                                            zeta=zeta_meas[j]))
                        # Opt-in edge-residual instrumentation (WP-C). Read-only:
                        # appends a snapshot of the inputs the fusion rule is
                        # about to consume, and touches no RNG draw and no state,
                        # so every committed campaign number stays bit-identical
                        # with fusion_sink unset. Residuals are recomputed in
                        # analysis from these fields via the estimator's own
                        # xi_from_odom, so the test uses the executed map.
                        if fusion_sink is not None:
                            fusion_sink.append(dict(
                                t=float(t), rx=int(j), tx=int(src),
                                age=float(age),
                                G_rx=sts[j].G.copy(),          # receiver, pre-fusion
                                G_tx_stale=np.asarray(G_nb).copy(),
                                G_tx_now=sts[src].G.copy(),    # sender, current
                                s_rx=np.asarray(sts[j].s).copy(),
                                s_tx=np.asarray(sts[src].s).copy(),
                                zeta_rx=np.asarray(zeta_meas[j]).copy(),
                                zeta_tx=np.asarray(zeta_meas[src]).copy(),
                                attach_rx=np.asarray(sts[j].attach).copy(),
                                l=float(sts[j].l)))
                    # Draws above stay inside the collection pass, so the RNG
                    # stream is identical in both modes and the arms stay paired.
                    if fusion == "batch":
                        sts[j], _ = ec.fuse_batch(fuse_rule, sts[j], pending, alpha)
                        if pending:
                            P_new = ec.fixed_gain_fuse_G_batch(
                                sts[j].P, [(p["P_nb"], p["age"]) for p in pending],
                                alpha)
                            sts[j] = sts[j].replace(P=P_new)
                        for p in pending:
                            stamps[j, p["slot"]] = p["stamp"]
                    else:
                        for p in pending:
                            sts[j], _rec = ec.fuse_with_rule(
                                fuse_rule, sts[j], p["G_nb"], p["s_nb"], p["age"],
                                zeta_meas[j], alpha, 1.0, p["sender"],
                                xi_nb=p["xi_nb"])
                            P_new, _ = ec.ci_fuse_G(sts[j].P, p["P_nb"], p["age"])
                            sts[j] = sts[j].replace(P=P_new)
                            stamps[j, p["slot"]] = p["stamp"]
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
            if return_pairs:
                # e_ij = Log(G_i^-1 G_j) in se(2), LEFT-invariant, pair order
                # (i<j) fixed -- the same convention at every tau, which is what
                # makes e_tau - e_0 a difference of like objects.
                e = np.array([Log(inv(Gs[i]) @ Gs[jj])
                              for i in range(N) for jj in range(i + 1, N)])
                pair_hist.append(e)
                D_hist.append(float(np.mean(np.sum(e ** 2, axis=1))))
            else:
                D_hist.append(np.mean([np.sum(Log(inv(Gs[i]) @ Gs[jj]) ** 2)
                                       for i in range(N) for jj in range(i + 1, N)]))
            if return_G:
                G_hist.append(np.stack([g.copy() for g in Gs]))   # (N,3,3)
                t_hist.append(float(sts[0].t))
    out = [float(np.mean(D_hist))]
    if return_pairs:
        out.append(np.asarray(pair_hist))                      # (T, n_pairs, 3)
    if return_G:
        out.append(np.asarray(G_hist))                         # (T, N, 3, 3)
        out.append(np.asarray(t_hist))                         # (T,)
    return out[0] if len(out) == 1 else tuple(out)


if __name__ == "__main__":
    import sys
    tau = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
    for arm in ("paper", "A2", "off"):
        D = run(tau, form_id=0, seed=0, fuse_rule=arm)
        print(f"tau={tau} arm={arm:6s} D_ss={D:.4e}")
    Dfroz = run(tau, 0, 0, fuse_rule="paper", frozen=True, noise_on=False)
    print(f"frozen+noise-off regression: D_ss={Dfroz:.3e} (executed null ~1e-29)")
