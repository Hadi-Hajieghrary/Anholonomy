"""P5 -- the EXECUTED ordering defect of the deployed protocol.

WHAT THIS CELL IS
-----------------
The manuscript's ordering theorem bounds a holonomy amplitude tau^2||[C_i,C_j]||
built from the fusion transports.  It has never been connected to a number the
DEPLOYED estimator actually produces; the paper calls that missing cell "the
sharper experiment".  This driver measures it.

PRE-REGISTERED DEFINITION (frozen before any sweep; do not deviate)
-------------------------------------------------------------------
Run the same (tau, formation, seed, rule, plant config) TWICE with the
WITHIN-TICK neighbour fusion order reversed -- agent indices consumed
1,2,3,4,5 vs 5,4,3,2,1 -- everything else bit-identical, and measure

    d_j(t)   = Log( Ghat_fwd,j(t)^-1 Ghat_rev,j(t) )        (analysis.metrics.pose_error)
    D_order(t) = sqrt( (1/N) sum_j ||d_j(t)||^2 )
    D_order    = D_order(t_end), t_end the LAST sample of the evaluation window
                 (the last 30% of the horizon, the window D_ss is scored on).

D_order_win (RMS over the whole evaluation window) and the per-agent maximum are
recorded alongside; the time series is stored for one representative cell.

This is a SCHEDULING PERMUTATION of the same fusion events, not a rule change:
the multiset of (receiver, sender, stamp, payload) tuples consumed in a tick is
identical in the two arms, and with drop_p = jitter_frac = 0 the number and
order of random draws is identical too (the harness asserts this).

EXPONENT INFERENCE.  OLS slope of log D_order against log tau (resp. log eps) on
the replicate-mean curve; 95% CI by 3000-resample bootstrap over the replicate
unit (seed, formation), the convention of wpa_paired_decomposition.

===========================================================================
REGISTERED ALGEBRA -- derived and written down BEFORE the endpoint arm was run
===========================================================================
Within one tick the receiver i holds Ghat = G and consumes two packets whose
fusion TARGETS are

    Gtil_k = G_k(t-tau) Exp(Omega_k),      k in {p, q} the two neighbours,

with the shipped update G <- G Exp(alpha * Log(G^-1 Gtil_k)) applied in
sequence.  Write a = Log(G^-1 Gtil_p), b = Log(G^-1 Gtil_q).  Then

    G_fwd = G Exp(alpha a) Exp(alpha Log(Exp(-alpha a) Exp(b)))
    G_rev = G Exp(alpha b) Exp(alpha Log(Exp(-alpha b) Exp(a)))

and BCH to second order gives Log(G^-1 G_fwd) = alpha(a+b) - alpha^2 a + O(3),
Log(G^-1 G_rev) = alpha(a+b) - alpha^2 b + O(3), hence

    (P1)   Delta_tick = Log(G_fwd^-1 G_rev) = alpha^2 (a - b) + O(3).

The ordering defect is alpha^2 times the DIFFERENCE OF THE TWO RESIDUALS.  (At
alpha = 1 the law is exact and elementary: a full-gain fuse jumps onto its own
target, so G_fwd = Gtil_q, G_rev = Gtil_p.)  Note what is NOT there: no
commutator appears at leading order.

Now specialise a - b.  Put G_p = G_q Exp(d), d = Log(G_q(t-tau)^-1 G_p(t-tau))
the two neighbours' pose disagreement at the stamp, and Omega_p = Omegabar +
dOmega/2, Omega_q = Omegabar - dOmega/2.  Then

    (P2)   a - b = Ad_{Exp(-Omegabar)} d  +  dOmega  +  O(2).

Two channels, and the two rules populate them differently:

  PAPER rule   Omega_k = tau * xihat_i(t)  -- the RECEIVER's own load twist for
               BOTH packets, so dOmega = 0 EXACTLY.  The paper rule has no
               transport-disagreement channel at all; its ordering defect is
               carried entirely by the neighbours' pose disagreement d.

  ENDPOINT rule Omega_k = (tau/2)(xihat_k(t-tau) + xihat_i(t)) -- the sender's
               transmitted twist enters, so
                   dOmega = (tau/2) (xihat_p(t-tau) - xihat_q(t-tau)),
               which is O(tau * eps) and NONZERO.  The endpoint rule ADDS an
               ordering channel the paper rule does not have.

(P3)  PREDICTED ENDPOINT/PAPER RATIO.  Both channels are linear in the
estimate-level twist disagreement eps, so the ratio is eps-free -- a
parameter-free prediction, a function of tau and the trajectory only:

    R_pred = RMS_ticks || Ad_{Exp(-Omegabar)} d + (tau/2)(xihat_p - xihat_q) ||
             ---------------------------------------------------------------
             RMS_ticks || Ad_{Exp(-tau xihat_i)} d ||

evaluated on the PAPER arm's own executed states (out-of-sample for the endpoint
arm).  This CONTRADICTS the two naive guesses that motivated the cell:

  * "the endpoint rule halves the estimate-level disagreement, so the ordering
    defect halves"                                            -> R = 1/2
  * "the defect goes as ||[xi_i, xi_j]||, bilinear, both disagreements halved"
    -> R = 1/4

Both are wrong for THIS protocol, and the algebra says why: averaging the two
endpoints does reduce the TRANSPORT-TRUNCATION error r_det (that is the WP-B
result), but the ordering defect does not live in r_det.  It lives in the
DIFFERENCE between the two packets' treatments, and the paper rule's difference
is identically zero because it ignores the sender's twist entirely.  Making the
transport more accurate per packet makes it more packet-dependent, so the
registered prediction is R_pred >= 1 -- the endpoint rule should make the
ordering defect WORSE, not better.  R_pred is computed and stored BEFORE the
endpoint arm is run (stage "predict" writes it; stage "endpoint" then measures).

Run:  python3 -m tier1_sheaf.campaign.p5_ordering_defect_2026_08_08 \
          --stage all --workers 6
"""
from __future__ import annotations

import argparse
import json
import os
import time
from multiprocessing import Pool

import numpy as np

from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import Exp, Log, Ad, inv
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.experiments.e3b_floor import run, DC, KAPPA_GAIN, eps_dirs
import estimator_core as ec

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"
STEM = "p5_ordering_defect_2026_08_08"

TAUS = (0.05, 0.1, 0.2, 0.4, 0.8, 1.6)      # the standard tau grid (E3a/E10/WP-A)
EPSES = (3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1)
FORMS = (0, 1, 2, 3)
SEEDS = (0, 1)
PRED_FORMS = (0, 1, 2)                      # prediction stage: 3 formations suffice
                                            # (the ratio is a per-tick RMS over
                                            # ~700 executed ticks per formation)
CLEAN_FORMS = (0, 1, 2, 3, 4, 5)            # noise-free: seed is inert, forms are the unit
TAU_REF = 0.4                               # the eps sweep's fixed lag
EPS_REF = 1e-2                              # the clean tau sweep's fixed disagreement
N_BOOT = 3000
BOOT_SEED = 20260808

# The two plant configurations the cell is run in.
#   production : the shipped E3b config -- moving shapes, sensors on. The
#                deployed number.
#   clean      : frozen shapes + noise off, so every agent's reconstructed load
#                twist is exact and IDENTICAL, the network is in exact
#                agreement, and D_order is EXACTLY zero (executed null) until
#                eps is injected. This is the cell in which the tau and eps
#                exponents are unambiguous, because there is no second,
#                uncontrolled disagreement source (shape staleness) underneath.
CONFIGS = {
    "production": dict(frozen=False, noise_on=True),
    "clean": dict(frozen=True, noise_on=False),
}


# --------------------------------------------------------------------------
# the pre-registered metric
# --------------------------------------------------------------------------
def order_defect(tau, form_id, seed, *, fuse_rule="paper", eps_twist=0.0,
                 keep_series=False, **cfg):
    """One paired forward/reverse cell -> the pre-registered D_order numbers."""
    D_f, G_f, T = run(tau, form_id, seed, fuse_rule=fuse_rule, eps_twist=eps_twist,
                      consume_order="forward", return_G=True, **cfg)
    D_r, G_r, T2 = run(tau, form_id, seed, fuse_rule=fuse_rule, eps_twist=eps_twist,
                       consume_order="reverse", return_G=True, **cfg)
    assert np.array_equal(T, T2), "arms desynchronised: not a pure permutation"
    n = G_f.shape[1]
    d = np.array([[np.linalg.norm(pose_error(G_f[k, j], G_r[k, j])) for j in range(n)]
                  for k in range(G_f.shape[0])])                       # (T, N)
    out = dict(tau=float(tau), form_id=int(form_id), seed=int(seed),
               fuse_rule=fuse_rule, eps=float(eps_twist),
               D_ss_fwd=float(D_f), D_ss_rev=float(D_r),
               D_order=float(np.sqrt((d[-1] ** 2).mean())),
               D_order_win=float(np.sqrt((d ** 2).mean())),
               D_order_max=float(d.max()), t_end=float(T[-1]))
    if keep_series:
        out["t"] = T[::10].tolist()
        out["series"] = np.sqrt((d ** 2).mean(axis=1))[::10].tolist()
    return out


def _job(a):
    return order_defect(**a)


# --------------------------------------------------------------------------
# stage 0 -- the flag is a permutation, and the agent loop is inert
# --------------------------------------------------------------------------
def verify(tau=TAU_REF, form_id=0, seed=0):
    """Three assertions the whole cell rests on."""
    D_prod = run(tau, form_id, seed)                       # the shipped call
    D_fwd, G_fwd, T = run(tau, form_id, seed, consume_order="forward", return_G=True)
    assert D_fwd == D_prod, ("forward arm not bit-identical to the shipped call: "
                             f"{D_fwd!r} vs {D_prod!r}")
    D_eps0 = run(tau, form_id, seed, eps_twist=0.0)
    assert D_eps0 == D_prod, "eps_twist=0 is not a no-op"

    _, G_out, _ = run(tau, form_id, seed, consume_order="reverse_outer", return_G=True)
    outer_inert = bool(np.array_equal(G_fwd, G_out))       # expected: exactly True

    _, G_in, _ = run(tau, form_id, seed, consume_order="reverse_inner", return_G=True)
    _, G_rev, _ = run(tau, form_id, seed, consume_order="reverse", return_G=True)
    inner_is_all = bool(np.array_equal(G_in, G_rev))

    res = dict(tau=tau, form_id=form_id, seed=seed, D_shipped=float(D_prod),
               forward_bit_identical=True, eps0_noop=True,
               outer_permutation_inert=outer_inert,
               inner_permutation_is_the_whole_defect=inner_is_all)
    print("=== STAGE 0: the arm is a permutation ===")
    print(f"  forward arm bit-identical to shipped call : True  (D_ss = {D_prod!r})")
    print(f"  eps_twist=0 no-op                         : True")
    print(f"  agent-loop reversal exactly inert         : {outer_inert}")
    print(f"  within-agent reversal = the whole defect  : {inner_is_all}")
    print("  (the tx snapshot is taken BEFORE the consume loop, so no agent can\n"
          "   observe another agent's within-tick update: the executed ordering\n"
          "   defect is generated entirely inside each agent's own sequence.)")
    return res


# --------------------------------------------------------------------------
# stage 1 -- the leading-order law (P1/P2), checked against executed states
# --------------------------------------------------------------------------
def _targets(rec, rule, tau):
    """The two fusion targets Gtil_k and their transports Omega_k, from a sink
    record, using the SHIPPED rule algebra."""
    st = rec["state"]
    xi_self = Ad_m(st.s[0], st.s[1], st.l) @ rec["zeta"]
    outs = []
    for (_stamp, G_nb, _s_nb, xi_nb, _src) in rec["packets"]:
        if rule == "paper":
            Om = tau * xi_self
        elif rule == "endpoint":
            Om = 0.5 * tau * (xi_nb + xi_self)
        else:
            raise ValueError(rule)
        outs.append((G_nb @ Exp(Om), Om, G_nb, xi_nb))
    return outs, xi_self


def _replay(rec, rule, tau, alpha):
    """Execute the tick in both orders with the shipped fuse, at gain alpha."""
    st = rec["state"]
    pk = rec["packets"]
    order = [0, 1]
    Gs = {}
    for lbl, seq in (("fwd", order), ("rev", order[::-1])):
        s = st.copy()
        for i in seq:
            stamp, G_nb, s_nb, xi_nb, src = pk[i]
            s, _ = ec.fuse_with_rule(rule, s, G_nb, s_nb, tau, rec["zeta"],
                                     alpha, 1.0, src, xi_nb=xi_nb)
        Gs[lbl] = s.G
    return Gs["fwd"], Gs["rev"]


def algebra_cell(tau=TAU_REF, form_id=0, seed=0, n_ticks=400,
                 alphas=(1.0, 0.5, 0.2, KAPPA_GAIN * DC, 0.02)):
    sink = []
    run(tau, form_id, seed, tick_sink=sink)
    step = max(len(sink) // n_ticks, 1)
    recs = sink[::step][:n_ticks]
    alpha_prod = KAPPA_GAIN * DC

    out = {"tau": float(tau), "n_ticks": len(recs), "alpha_production": alpha_prod,
           "rules": {}}
    for rule in ("paper", "endpoint"):
        rows = []
        for a in alphas:
            rel, mag_m, mag_p = [], [], []
            for r in recs:
                Gf, Gr = _replay(r, rule, tau, a)
                dm = pose_error(Gf, Gr)                    # Log(G_fwd^-1 G_rev)
                tg, _ = _targets(r, rule, tau)
                G = r["state"].G
                ab = [Log(inv(G) @ tg[i][0]) for i in (0, 1)]
                dp = a ** 2 * (ab[0] - ab[1])              # (P1)
                mag_m.append(np.linalg.norm(dm)); mag_p.append(np.linalg.norm(dp))
                rel.append(np.linalg.norm(dm - dp) / max(np.linalg.norm(dm), 1e-300))
            rows.append(dict(alpha=float(a),
                             rms_measured=float(np.sqrt(np.mean(np.square(mag_m)))),
                             rms_predicted=float(np.sqrt(np.mean(np.square(mag_p)))),
                             median_rel_err=float(np.median(rel)),
                             max_rel_err=float(np.max(rel))))
        # exponent of the per-tick defect in alpha (P1 says 2)
        a_ = np.array([r["alpha"] for r in rows]); y_ = np.array([r["rms_measured"] for r in rows])
        rows_slope = float(np.polyfit(np.log(a_), np.log(y_), 1)[0])
        out["rules"][rule] = dict(rows=rows, alpha_slope=rows_slope)

    # (P2) channel decomposition on the SAME executed ticks
    chan = {"paper": [], "endpoint": []}
    for r in recs:
        for rule in ("paper", "endpoint"):
            tg, xi_self = _targets(r, rule, tau)
            (Gt0, Om0, Gnb0, xi0), (Gt1, Om1, Gnb1, xi1) = tg
            d = Log(inv(Gnb1) @ Gnb0)                      # neighbours' disagreement
            Ombar = 0.5 * (Om0 + Om1)
            pose_ch = Ad(Exp(-Ombar)) @ d
            trans_ch = Om0 - Om1
            G = r["state"].G
            ab = [Log(inv(G) @ tg[i][0]) for i in (0, 1)]
            chan[rule].append(dict(
                ab=float(np.linalg.norm(ab[0] - ab[1])),
                pose=float(np.linalg.norm(pose_ch)),
                trans=float(np.linalg.norm(trans_ch)),
                both=float(np.linalg.norm(pose_ch + trans_ch))))
    rms = lambda v: float(np.sqrt(np.mean(np.square(v))))
    out["channels"] = {
        rule: dict(rms_a_minus_b=rms([c["ab"] for c in chan[rule]]),
                   rms_pose_channel=rms([c["pose"] for c in chan[rule]]),
                   rms_transport_channel=rms([c["trans"] for c in chan[rule]]),
                   rms_both_channels=rms([c["both"] for c in chan[rule]]),
                   max_transport_channel=float(np.max([c["trans"] for c in chan[rule]])))
        for rule in chan}

    print("\n=== STAGE 1: leading-order ordering law on EXECUTED states ===")
    for rule in ("paper", "endpoint"):
        r = out["rules"][rule]
        print(f"  [{rule}]  per-tick |Delta| exponent in alpha = {r['alpha_slope']:.4f}"
              "   (P1 predicts 2)")
        print(f"  {'alpha':>8}{'RMS measured':>16}{'RMS alpha^2(a-b)':>20}{'median rel err':>17}")
        for row in r["rows"]:
            print(f"  {row['alpha']:>8.3g}{row['rms_measured']:>16.4e}"
                  f"{row['rms_predicted']:>20.4e}{row['median_rel_err']:>17.2e}")
        c = out["channels"][rule]
        print(f"    channels: ||a-b||={c['rms_a_minus_b']:.4e}  pose={c['rms_pose_channel']:.4e}"
              f"  transport={c['rms_transport_channel']:.4e}"
              f"  (max {c['max_transport_channel']:.3e})")
    return out


# --------------------------------------------------------------------------
# stage 1b -- the THEOREM's object on the same executed ticks
# --------------------------------------------------------------------------
def _theorem_job(a):
    """tau^2 ||[C_p, C_q]||_F on executed ticks, built from the objects the
    theorem names: the two SENDERS' shape estimates (carried in their packets)
    and the receiver's reconstructed load twist."""
    from tier1_sheaf.core.shapes import conjugated_generator, commutator
    tau, form_id, cfg, eps = a["tau"], a["form_id"], a["cfg"], a["eps"]
    sink = []
    run(tau, form_id, a.get("seed", 0), eps_twist=eps, tick_sink=sink, **cfg)
    amp, inj = [], []
    for r in sink[::7]:
        st = r["state"]
        xi_i = Ad_m(st.s[0], st.s[1], st.l) @ r["zeta"]
        s_p, s_q = r["packets"][0][2], r["packets"][1][2]
        Cp = conjugated_generator(s_p[0], s_p[1], xi_i, st.l)
        Cq = conjugated_generator(s_q[0], s_q[1], xi_i, st.l)
        amp.append(tau ** 2 * np.linalg.norm(commutator(Cp, Cq)))
        tg, _ = _targets(r, "paper", tau)
        G = st.G
        ab = Log(inv(G) @ tg[0][0]) - Log(inv(G) @ tg[1][0])
        inj.append(r["alpha"] ** 2 * np.linalg.norm(ab))       # per-tick defect (P1)
    return dict(tau=float(tau), form_id=int(form_id), amp=amp, inj=inj)


def theorem_cell(taus=TAUS, forms=PRED_FORMS, config="production", eps=0.0,
                 workers=6):
    cfg = CONFIGS[config]
    jobs = [dict(tau=t, form_id=f, cfg=cfg, eps=eps) for t in taus for f in forms]
    with Pool(workers) as p:
        parts = p.map(_theorem_job, jobs)
    rms = lambda v: float(np.sqrt(np.mean(np.square(v))))
    rows = []
    for tau in taus:
        A = [v for q in parts if q["tau"] == tau for v in q["amp"]]
        I = [v for q in parts if q["tau"] == tau for v in q["inj"]]
        rows.append(dict(tau=float(tau), theorem_amplitude=rms(A),
                         executed_tick_defect=rms(I),
                         ratio=rms(I) / rms(A) if rms(A) > 0 else float("nan")))
    sl = lambda k: float(np.polyfit(np.log([r["tau"] for r in rows]),
                                    np.log([r[k] for r in rows]), 1)[0])
    print(f"\n=== STAGE 1b: theorem object vs executed per-tick defect ({config}) ===")
    print(f"  {'tau':>6}{'tau^2||[Cp,Cq]||':>20}{'alpha^2||a-b||':>18}{'ratio':>10}")
    for r in rows:
        print(f"  {r['tau']:>6.2f}{r['theorem_amplitude']:>20.4e}"
              f"{r['executed_tick_defect']:>18.4e}{r['ratio']:>10.4f}")
    print(f"  log-log slopes: theorem {sl('theorem_amplitude'):.4f}"
          f"   executed {sl('executed_tick_defect'):.4f}")
    return dict(config=config, eps=float(eps), rows=rows,
                slope_theorem=sl("theorem_amplitude"),
                slope_executed=sl("executed_tick_defect"))


# --------------------------------------------------------------------------
# stage 2 -- the registered endpoint prediction, from the PAPER arm only
# --------------------------------------------------------------------------
def _pred_job(a):
    """Per-tick leading-order injections for one (tau, formation) paper run."""
    tau, form_id, eps, cfg = a["tau"], a["form_id"], a["eps"], a["cfg"]
    sink = []
    run(tau, form_id, a.get("seed", 0), eps_twist=eps, tick_sink=sink, **cfg)
    num, den = [], []
    for r in sink[::7]:
        tg_p, _ = _targets(r, "paper", tau)
        tg_e, _ = _targets(r, "endpoint", tau)
        d = Log(inv(tg_p[1][2]) @ tg_p[0][2])            # neighbour disagreement
        Om_p = tg_p[0][1]                                # == tg_p[1][1] EXACTLY
        den.append(np.linalg.norm(Ad(Exp(-Om_p)) @ d))
        Ombar = 0.5 * (tg_e[0][1] + tg_e[1][1])
        dOm = tg_e[0][1] - tg_e[1][1]
        num.append(np.linalg.norm(Ad(Exp(-Ombar)) @ d + dOm))
    return dict(tau=float(tau), form_id=int(form_id), num=num, den=den)


def predict_cell(taus=TAUS, forms=PRED_FORMS, eps=EPS_REF, config="clean",
                 workers=6):
    """R_pred(tau) from paper-arm executed states. Written BEFORE the endpoint
    arm is measured."""
    cfg = CONFIGS[config]
    jobs = [dict(tau=t, form_id=f, eps=eps, cfg=cfg) for t in taus for f in forms]
    with Pool(workers) as p:
        parts = p.map(_pred_job, jobs)
    rows = []
    for tau in taus:
        num = [v for q in parts if q["tau"] == tau for v in q["num"]]
        den = [v for q in parts if q["tau"] == tau for v in q["den"]]
        rms = lambda v: float(np.sqrt(np.mean(np.square(v))))
        rows.append(dict(tau=float(tau), n_ticks=len(num),
                         rms_paper_injection=rms(den),
                         rms_endpoint_injection=rms(num),
                         R_pred=rms(num) / rms(den),
                         R_pred_median_ratio=float(np.median(np.array(num) /
                                                             np.maximum(den, 1e-300)))))
    print(f"\n=== STAGE 2: REGISTERED PREDICTION ({config} cell, eps={eps}) ===")
    print(f"  {'tau':>6}{'RMS paper inj':>16}{'RMS endpt inj':>16}{'R_pred':>10}")
    for r in rows:
        print(f"  {r['tau']:>6.2f}{r['rms_paper_injection']:>16.4e}"
              f"{r['rms_endpoint_injection']:>16.4e}{r['R_pred']:>10.4f}")
    print("  naive alternatives registered for comparison: 1/2 = 0.5, 1/4 = 0.25,"
          " 1/sqrt(2) = 0.7071")
    return dict(config=config, eps=float(eps), rows=rows,
                naive_halving=0.5, naive_quartering=0.25, naive_rss=2.0 ** -0.5)


# --------------------------------------------------------------------------
# sweeps
# --------------------------------------------------------------------------
def _bootstrap_slope(rows, xkey, reps_key=("seed", "form_id"), n_boot=N_BOOT,
                     floor=1e-13):
    """OLS log-log slope of the replicate-mean curve + bootstrap CI over reps."""
    xs = np.array(sorted({r[xkey] for r in rows}))
    reps = sorted({tuple(r[k] for k in reps_key) for r in rows})

    def curve(sub):
        return np.array([np.mean([r["D_order"] for r in rows
                                  if r[xkey] == x and tuple(r[k] for k in reps_key) in sub])
                         for x in xs])

    y = curve(set(reps))
    ok = y > floor
    if ok.sum() < 2:
        return dict(x=xs.tolist(), y=y.tolist(), slope=float("nan"), ci=[None, None],
                    n_reps=len(reps), n_used=int(ok.sum()))
    slope = float(np.polyfit(np.log(xs[ok]), np.log(y[ok]), 1)[0])
    rng = np.random.default_rng(BOOT_SEED)
    bs = []
    idx = np.arange(len(reps))
    for _ in range(n_boot):
        sub = {reps[i] for i in rng.choice(idx, size=len(reps), replace=True)}
        yb = curve(sub)
        m = yb > floor
        if m.sum() >= 2:
            bs.append(np.polyfit(np.log(xs[m]), np.log(yb[m]), 1)[0])
    ci = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))] if bs else [None, None]
    return dict(x=xs.tolist(), y=y.tolist(), slope=slope, ci=ci,
                n_reps=len(reps), n_used=int(ok.sum()))


def _pool(jobs, workers, label):
    t0 = time.time()
    with Pool(workers) as p:
        out = p.map(_job, jobs)
    print(f"  [{label}] {len(jobs)} paired cells in {time.time() - t0:.0f} s", flush=True)
    return out


def tau_sweep(workers, config, *, rule="paper", eps=0.0, taus=TAUS):
    cfg = CONFIGS[config]
    forms, seeds = ((FORMS, SEEDS) if config == "production" else (CLEAN_FORMS, (0,)))
    jobs = [dict(tau=t, form_id=f, seed=s, fuse_rule=rule, eps_twist=eps, **cfg)
            for t in taus for f in forms for s in seeds]
    rows = _pool(jobs, workers, f"tau/{config}/{rule}/eps={eps}")
    fit = _bootstrap_slope(rows, "tau")
    return dict(config=config, rule=rule, eps=float(eps), rows=rows, fit=fit)


def eps_sweep(workers, config, *, rule="paper", tau=TAU_REF, epses=EPSES):
    cfg = CONFIGS[config]
    forms, seeds = ((FORMS, SEEDS) if config == "production" else (CLEAN_FORMS, (0,)))
    jobs = [dict(tau=tau, form_id=f, seed=s, fuse_rule=rule, eps_twist=e, **cfg)
            for e in epses for f in forms for s in seeds]
    rows = _pool(jobs, workers, f"eps/{config}/{rule}/tau={tau}")
    for r in rows:
        r["eps"] = float(r["eps"])
    fit = _bootstrap_slope(rows, "eps")
    return dict(config=config, rule=rule, tau=float(tau), rows=rows, fit=fit)


def restricted_fits(res):
    """Range-restricted exponents recomputed from the STORED rows -- no new
    simulation. The eps response saturates once the injected disagreement is
    large enough to leave the small-error regime the fusion linearisation lives
    in, so the exponent must be quoted on a declared range, not on the whole
    grid; likewise the tau response has a small-tau plateau."""
    out = {}
    spec = [("eps_clean_paper", "eps", [(3e-4, 3e-3), (3e-4, 1e-2), (3e-4, 1e-1)]),
            ("eps_production_paper", "eps", [(1e-3, 1e-2), (1e-3, 1e-1)]),
            ("tau_clean_paper", "tau", [(0.05, 1.6), (0.2, 1.6)]),
            ("tau_production_paper", "tau", [(0.05, 1.6), (0.2, 1.6)]),
            ("tau_clean_endpoint", "tau", [(0.05, 1.6)]),
            ("tau_production_endpoint", "tau", [(0.05, 1.6)])]
    print("\n=== RANGE-RESTRICTED EXPONENTS (recomputed from stored rows) ===")
    for key, xk, ranges in spec:
        if key not in res:
            continue
        rows = res[key]["rows"]
        out[key] = []
        for lo, hi in ranges:
            sel = [r for r in rows if lo - 1e-12 <= r[xk] <= hi + 1e-12]
            if not sel:
                continue
            f = _bootstrap_slope(sel, xk)
            out[key].append(dict(lo=lo, hi=hi, **f))
            lo_ci, hi_ci = f["ci"]
            ci = "[nan, nan]" if lo_ci is None else f"[{lo_ci:.4f}, {hi_ci:.4f}]"
            print(f"  {key:26s} {xk} in [{lo:g}, {hi:g}]  exponent "
                  f"{f['slope']:+.4f}  95% CI {ci}")
    return out


def _report_fit(name, fit):
    lo, hi = fit["ci"]
    ci = "[nan, nan]" if lo is None else f"[{lo:.4f}, {hi:.4f}]"
    print(f"  {name:34s} exponent {fit['slope']:+.4f}  95% CI {ci}"
          f"   ({fit['n_reps']} replicates, {fit['n_used']} grid points)")
    for x, y in zip(fit["x"], fit["y"]):
        print(f"      {x:>8.4g}  ->  {y:.6e}")


# --------------------------------------------------------------------------
def main(stage="all", workers=6, out_name=None):
    out_name = out_name or f"{STEM}.json"
    path = os.path.join(OUT, out_name)
    res = {}
    if os.path.exists(path):
        with open(path) as f:
            res = json.load(f)
    res.setdefault("meta", {}).update(
        dict(stem=STEM, DC=DC, kappa=KAPPA_GAIN, alpha=KAPPA_GAIN * DC,
             taus=list(TAUS), epses=list(EPSES), tau_ref=TAU_REF, eps_ref=EPS_REF,
             forms=list(FORMS), seeds=list(SEEDS), clean_forms=list(CLEAN_FORMS),
             n_boot=N_BOOT, boot_seed=BOOT_SEED,
             eps_pattern=eps_dirs(5).tolist(),
             metric=("D_order = sqrt(mean_j ||Log(Ghat_fwd_j^-1 Ghat_rev_j)||^2) "
                     "at the last sample of the evaluation window"),
             configs=CONFIGS))

    def save():
        os.makedirs(OUT, exist_ok=True)
        with open(path, "w") as f:
            json.dump(res, f, indent=1)

    if stage in ("all", "verify"):
        res["verify"] = verify(); save()
    if stage in ("all", "algebra"):
        res["algebra"] = algebra_cell(); save()
    if stage in ("theorem",):
        res["theorem_vs_executed"] = theorem_cell(workers=workers)
        res["theorem_vs_executed_clean"] = theorem_cell(
            config="clean", eps=EPS_REF, workers=workers)
        save()
    if stage in ("all", "predict"):
        res["registered_prediction"] = predict_cell(workers=workers)
        res["registered_prediction_production"] = predict_cell(
            taus=(0.2, 0.4, 0.8), eps=0.0, config="production", workers=workers)
        save()
    # ---- CLEAN cell first (exact null, unambiguous exponents), then the
    # deployed production cell, so a truncated campaign still carries the
    # decisive numbers.
    if stage in ("all", "tau"):
        res["tau_clean_paper"] = tau_sweep(workers, "clean", eps=EPS_REF); save()
        _report_fit("clean cell (eps=1e-2), paper", res["tau_clean_paper"]["fit"])
    if stage in ("all", "eps"):
        res["eps_clean_paper"] = eps_sweep(workers, "clean"); save()
        _report_fit("clean cell (tau=0.4), paper", res["eps_clean_paper"]["fit"])
    if stage in ("all", "endpoint"):
        res["tau_clean_endpoint"] = tau_sweep(workers, "clean", rule="endpoint",
                                              eps=EPS_REF); save()
        res["endpoint_vs_paper"] = endpoint_compare(res); save()
    if stage in ("all", "prod"):
        res["tau_production_paper"] = tau_sweep(workers, "production"); save()
        _report_fit("production cell, paper", res["tau_production_paper"]["fit"])
        res["eps_production_paper"] = eps_sweep(
            workers, "production", epses=(1e-3, 3e-3, 1e-2, 3e-2, 1e-1)); save()
        _report_fit("production cell (tau=0.4), paper", res["eps_production_paper"]["fit"])
        res["tau_production_endpoint"] = tau_sweep(
            workers, "production", rule="endpoint", taus=(0.2, 0.4, 0.8)); save()
        res["endpoint_vs_paper"] = endpoint_compare(res); save()
    if stage in ("fits",):
        res["restricted_fits"] = restricted_fits(res); save()
    if stage in ("all", "series"):
        res["series"] = [order_defect(TAU_REF, 0, 0, keep_series=True,
                                      **CONFIGS["production"]),
                         order_defect(TAU_REF, 0, 0, eps_twist=EPS_REF,
                                      keep_series=True, **CONFIGS["clean"])]
        save()
    save()
    print(f"\nrecord: {os.path.abspath(path)}")
    return res


def endpoint_compare(res):
    """Measured endpoint/paper ratio vs the registered prediction."""
    def mean_by_tau(block):
        rows = block["rows"]
        return {float(t): float(np.mean([r["D_order"] for r in rows if r["tau"] == t]))
                for t in sorted({r["tau"] for r in rows})}

    out = {}
    for cell, pkey, ekey, prkey in (
            ("clean", "tau_clean_paper", "tau_clean_endpoint",
             "registered_prediction"),
            ("production", "tau_production_paper", "tau_production_endpoint",
             "registered_prediction_production")):
        if pkey not in res or ekey not in res:
            continue
        P, E = mean_by_tau(res[pkey]), mean_by_tau(res[ekey])
        pred = {float(r["tau"]): r["R_pred"]
                for r in res.get(prkey, {}).get("rows", [])}
        rows = [dict(tau=t, D_paper=P[t], D_endpoint=E[t], R_meas=E[t] / P[t],
                     R_pred=pred.get(t))
                for t in sorted(set(P) & set(E))]
        out[cell] = rows
        print(f"\n=== STAGE 5: endpoint vs paper -- {cell} cell ===")
        print(f"  {'tau':>6}{'D_paper':>14}{'D_endpoint':>14}{'R_meas':>10}{'R_pred':>10}")
        for r in rows:
            rp = "   --" if r["R_pred"] is None else f"{r['R_pred']:>10.4f}"
            print(f"  {r['tau']:>6.2f}{r['D_paper']:>14.4e}{r['D_endpoint']:>14.4e}"
                  f"{r['R_meas']:>10.4f}{rp}")
        print("  registered naive alternatives: halving 0.5, quartering 0.25")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all",
                    choices=["all", "verify", "algebra", "theorem", "predict",
                             "tau", "eps", "endpoint", "prod", "series", "fits"])
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    main(a.stage, a.workers, a.out)
