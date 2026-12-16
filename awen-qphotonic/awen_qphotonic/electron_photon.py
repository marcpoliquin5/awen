"""L0 joint electron-path / photon-polarization quantum reference.

Basis order LH, LV, RH, RV; complex density matrices, not classical fields.
All probabilities are conditional on a heralded pair; no hardware parameters
or data from either cited experiment are inferred here.
"""
from __future__ import annotations

from collections.abc import Mapping
from itertools import product

import numpy as np

_ATOL = 1e-10  # numerical tolerance, not a physical noise parameter
_PAULI = {
    "I": np.eye(2, dtype=complex),
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "Z": np.diag([1, -1]).astype(complex),
}
_BASES = tuple(product("XYZ", repeat=2))


def density(state: np.ndarray) -> np.ndarray:
    """Validate a normalized physical two-qubit density matrix."""
    rho = np.asarray(state, dtype=complex)
    if rho.shape != (4, 4) or not np.isfinite(rho).all():
        raise ValueError("expected a finite 4x4 joint density matrix")
    if not np.allclose(rho, rho.conj().T, rtol=0, atol=_ATOL):
        raise ValueError("density matrix must be Hermitian")
    if not np.isclose(np.trace(rho), 1, rtol=0, atol=_ATOL):
        raise ValueError("density matrix must have unit trace")
    if np.linalg.eigvalsh(rho)[0] < -_ATOL:
        raise ValueError("density matrix must be positive semidefinite")
    return rho.copy()


def pair_density(left_probability: float, phase_rad: float, coherence: float) -> np.ndarray:
    """Prepare a path-marked pair with orthogonal photon polarizations.

    Coherence multiplies the off-diagonal term (pure to incoherent mixture).
    Arbitrary two-qubit states, including other polarization overlaps and
    backgrounds, can instead be passed directly to the analysis functions.
    """
    if not np.isfinite([left_probability, phase_rad, coherence]).all():
        raise ValueError("pair parameters must be finite")
    if not (0 <= left_probability <= 1 and 0 <= coherence <= 1):
        raise ValueError("probability and coherence must be in [0, 1]")
    psi = np.array(
        [np.sqrt(left_probability), 0, 0,
         np.exp(1j * phase_rad) * np.sqrt(1 - left_probability)],
        dtype=complex,
    )
    pure = np.outer(psi, psi.conj())
    return coherence * pure + (1 - coherence) * np.diag(np.diag(pure))


def partial_transpose(state: np.ndarray) -> np.ndarray:
    """Transpose photon indices only: rho[e,p;e',p'] -> rho[e,p';e',p]."""
    return density(state).reshape(2, 2, 2, 2).transpose(0, 3, 2, 1).reshape(4, 4)


def negativity(state: np.ndarray) -> float:
    """Sum the magnitudes of negative partial-transpose eigenvalues."""
    eigenvalues = np.linalg.eigvalsh(partial_transpose(state))
    return float(-eigenvalues[eigenvalues < -_ATOL].sum())


def phi_plus_fidelity(state: np.ndarray) -> float:
    bell = np.array([1, 0, 0, 1], dtype=complex) / np.sqrt(2)
    return float(np.vdot(bell, density(state) @ bell).real)


def coincidences(state: np.ndarray, electron_basis: str, photon_basis: str) -> np.ndarray:
    """Born probabilities in (++,+-,-+,--) order, via tensor projectors."""
    rho = density(state)
    if (electron_basis, photon_basis) not in _BASES:
        raise ValueError("each measurement basis must be X, Y or Z")
    values = []
    for a, b in product((1, -1), repeat=2):
        e = (_PAULI["I"] + a * _PAULI[electron_basis]) / 2
        p = (_PAULI["I"] + b * _PAULI[photon_basis]) / 2
        values.append(np.trace(rho @ np.kron(e, p)).real)
    probabilities = np.clip(values, 0, 1)
    return probabilities / probabilities.sum()


def tomography(settings: Mapping[tuple[str, str], np.ndarray]) -> np.ndarray:
    """Exact linear inversion from all nine normalized Pauli settings.

    Reject inconsistent marginals and nonphysical estimates rather than
    silently projecting to a physical state. Finite-shot experimental
    reconstruction needs a separate statistical estimator and uncertainties.
    """
    if set(settings) != set(_BASES):
        raise ValueError("all nine X/Y/Z joint measurement settings are required")
    e_means: dict[str, float] = {}
    p_means: dict[str, float] = {}
    rho = np.kron(_PAULI["I"], _PAULI["I"])
    for e, p in _BASES:
        q = np.asarray(settings[e, p], dtype=float)
        if (q.shape != (4,) or not np.isfinite(q).all()
                or (q < 0).any() or not np.isclose(q.sum(), 1, rtol=0, atol=_ATOL)):
            raise ValueError("each setting requires four normalized probabilities")
        em = float(q @ [1, 1, -1, -1])
        pm = float(q @ [1, -1, 1, -1])
        if (e in e_means and abs(e_means[e] - em) > _ATOL
                or p in p_means and abs(p_means[p] - pm) > _ATOL):
            raise ValueError("inconsistent local marginals between settings")
        e_means[e] = em
        p_means[p] = pm
        rho += float(q @ [1, -1, -1, 1]) * np.kron(_PAULI[e], _PAULI[p])
    for basis in "XYZ":
        rho += e_means[basis] * np.kron(_PAULI[basis], _PAULI["I"])
        rho += p_means[basis] * np.kron(_PAULI["I"], _PAULI[basis])
    return density(rho / 4)


def position_wavevector_witness(var_x_minus_m2: float, var_k_plus_m_inv2: float) -> float:
    """Return Var(x_e - x_ph) * Var(k_e + k_ph), with [x,k]=i.

    A physically valid state with product below 1 violates the separability
    bound. This sufficient witness is not an arbitrary-state classifier.
    Inputs must be joint variances (not standard deviations or pixel units).
    """
    if not np.isfinite([var_x_minus_m2, var_k_plus_m_inv2]).all():
        raise ValueError("joint variances must be finite")
    if var_x_minus_m2 <= 0 or var_k_plus_m_inv2 <= 0:
        raise ValueError("joint variances must be strictly positive")
    witness = var_x_minus_m2 * var_k_plus_m_inv2
    if not np.isfinite(witness) or witness == 0:
        raise ValueError("variance product not representable")
    return float(witness)
