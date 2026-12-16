"""Independent quantum reference conformance; no experimental data."""
import itertools
import unittest

import numpy as np

from awen_qphotonic import electron_photon as ep


class ElectronPhotonTests(unittest.TestCase):
    def test_ideal_bell(self):
        rho = ep.pair_density(0.5, 0, 1)
        np.testing.assert_allclose(np.linalg.eigvalsh(rho), [0, 0, 0, 1], atol=1e-12)
        np.testing.assert_allclose(np.linalg.eigvalsh(ep.partial_transpose(rho)),
                                   [-0.5, 0.5, 0.5, 0.5])
        self.assertAlmostEqual(ep.negativity(rho), 0.5)
        self.assertAlmostEqual(ep.phi_plus_fidelity(rho), 1)
        np.testing.assert_allclose(ep.coincidences(rho, "X", "X"), [0.5, 0, 0, 0.5])
        np.testing.assert_allclose(ep.coincidences(rho, "Y", "Y"), [0, 0.5, 0.5, 0])

    def test_correlated_separable_control(self):
        rho = ep.pair_density(0.5, 0, 0)
        self.assertEqual(ep.negativity(rho), 0)
        self.assertAlmostEqual(ep.phi_plus_fidelity(rho), 0.5)
        np.testing.assert_allclose(ep.coincidences(rho, "Z", "Z"), [0.5, 0, 0, 0.5])
        np.testing.assert_allclose(ep.coincidences(rho, "X", "X"), [0.25] * 4)

    def test_product_state(self):
        rho = ep.pair_density(1, 0, 1)
        self.assertEqual(ep.negativity(rho), 0)
        np.testing.assert_allclose(ep.coincidences(rho, "Z", "Z"), [1, 0, 0, 0])

    def test_phase(self):
        rho = ep.pair_density(0.5, np.pi / 2, 1)
        self.assertAlmostEqual(rho[0, 3].imag, -0.5)
        np.testing.assert_allclose(ep.coincidences(rho, "X", "Y"), [0.5, 0, 0, 0.5],
                                   atol=1e-12)
        self.assertAlmostEqual(ep.phi_plus_fidelity(rho), 0.5)

    def test_general_werner_state(self):
        bell = ep.pair_density(0.5, 0, 1)
        for weight in (0, 0.2, 1 / 3, 0.6, 1):
            rho = weight * bell + (1 - weight) * np.eye(4) / 4
            self.assertAlmostEqual(ep.negativity(rho), max(0, (3 * weight - 1) / 4))

    def test_tomography_and_no_signalling(self):
        rng = np.random.default_rng(32)
        states = [ep.pair_density(p, phase, c)
                  for p, phase, c in itertools.product((0, 0.3, 0.5, 1),
                                                       (0, np.pi / 2, -0.8),
                                                       (0, 0.7, 1))]
        for _ in range(10):
            a = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4))
            rho = a @ a.conj().T
            states.append(rho / np.trace(rho))
        for rho in states:
            tables = {(e, p): ep.coincidences(rho, e, p)
                      for e, p in itertools.product("XYZ", repeat=2)}
            np.testing.assert_allclose(ep.tomography(tables), rho, atol=1e-12)
            for e, p in tables:
                q = tables[e, p]
                self.assertAlmostEqual(q.sum(), 1)
                self.assertTrue((q >= 0).all())
                self.assertAlmostEqual(q[:2].sum(), tables[e, "Z"][:2].sum())
                self.assertAlmostEqual(q[::2].sum(), tables["Z", p][::2].sum())

    def test_spatial_witness(self):
        self.assertAlmostEqual(ep.position_wavevector_witness(1e-12, 1e12), 1)
        self.assertAlmostEqual(ep.position_wavevector_witness(5e-13, 1e12), 0.5)
        for x, k in ((-1, 1), (0, 1), (1, np.inf), (np.nan, 1), (1e300, 1e300)):
            with self.assertRaises(ValueError):
                ep.position_wavevector_witness(x, k)

    def test_reject_invalid_state_and_inputs(self):
        for invalid in (np.eye(4), np.diag([1.1, -0.1, 0, 0]), np.eye(2),
                        np.full((4, 4), np.nan)):
            with self.assertRaises(ValueError):
                ep.density(invalid)
        for p, phase, c in ((-0.1, 0, 1), (0.5, np.nan, 1), (0.5, 0, 1.1)):
            with self.assertRaises(ValueError):
                ep.pair_density(p, phase, c)
        with self.assertRaises(ValueError):
            ep.tomography({})
        rho = ep.pair_density(0.5, 0, 1)
        tables = {(e, p): ep.coincidences(rho, e, p)
                  for e, p in itertools.product("XYZ", repeat=2)}
        tables["X", "Y"] = np.array([1, 0, 0, 0])
        with self.assertRaises(ValueError):
            ep.tomography(tables)

    def test_reject_nonphysical_tomography(self):
        # All three same-axis correlations +1, mixed marginals; impossible
        # for two qubits (would imply a nonpositive rho).
        tables = {(e, p): np.array([0.5, 0, 0, 0.5]) if e == p else np.full(4, 0.25)
                  for e, p in itertools.product("XYZ", repeat=2)}
        with self.assertRaises(ValueError):
            ep.tomography(tables)


if __name__ == "__main__":
    unittest.main()
