"""Fixed-width packet: [stamp, sender, vec(G) 9, vech(P), ŝ 2, radial b 3,
radial ρ 1, m_ξ 3, ξ 3, valid]. The radial pair is the constraint-channel payload
(radial.py) — the neighbor's one-scalar velocity constraint, aged by τ. The ξ
field is the sender's load twist at the send instant, needed only by the
endpoint-corrected fuse rule (Prop. IV.2); every other arm ignores it and it
defaults to zeros, so adding it left all committed campaign numbers unchanged.

NOTE ON PAYLOAD SIZE. This record is the HARNESS format, not the rule's
requirement: it ships the full 8x8 state covariance and diagnostic channels the
campaigns log. The information the fusion rule actually needs is pose (3),
shape (2), pose-block covariance (6) and a timestamp (1) — 96 bytes at double
precision, 120 with the endpoint twist."""
from __future__ import annotations

import numpy as np

from .state import FilterState, vech, unvech, NVECH

__all__ = ["PACKET_LEN", "pack", "unpack"]

_OFF_S = 11 + NVECH            # 39
_OFF_B = _OFF_S + 2            # 41
_OFF_RHO = _OFF_B + 3
_OFF_MXI = _OFF_RHO + 1
_OFF_XI = _OFF_MXI + 3
_OFF_VALID = _OFF_XI + 3

PACKET_LEN = 2 + 9 + NVECH + 2 + 3 + 1 + 3 + 3 + 1


def pack(stamp: float, sender: int, state: FilterState, valid: bool = True,
         radial=None, xi=None) -> np.ndarray:
    v = np.zeros(PACKET_LEN)
    v[0] = stamp
    v[1] = float(sender)
    v[2:11] = state.G.ravel()
    v[11:11 + NVECH] = vech(state.P)
    v[_OFF_S:_OFF_S + 2] = state.s
    if radial is not None:
        b, rho = radial
        v[_OFF_B:_OFF_B + 3] = b
        v[_OFF_RHO] = rho
    v[_OFF_MXI:_OFF_MXI + 3] = state.m_xi
    if xi is not None:
        v[_OFF_XI:_OFF_XI + 3] = np.asarray(xi, dtype=float)
    v[_OFF_VALID] = 1.0 if valid else 0.0
    return v


def unpack(v: np.ndarray):
    """-> (stamp, sender, G, P, s, b (3,), rho, m_xi (3,), xi (3,), valid)."""
    v = np.asarray(v, dtype=float)
    assert v.shape == (PACKET_LEN,), f"packet must be {PACKET_LEN} floats"
    return (float(v[0]), int(v[1]), v[2:11].reshape(3, 3), unvech(v[11:11 + NVECH]),
            v[_OFF_S:_OFF_S + 2].copy(), v[_OFF_B:_OFF_B + 3].copy(),
            float(v[_OFF_RHO]), v[_OFF_MXI:_OFF_MXI + 3].copy(),
            v[_OFF_XI:_OFF_XI + 3].copy(), bool(v[_OFF_VALID] > 0.5))
