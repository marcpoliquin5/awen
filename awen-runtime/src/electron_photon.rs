//! Isolated joint-state math execution. No device commands, no sampling, no
//! legacy individual-qudit amplitude or entanglement-graph approximation.
use awen_compiler::electron_photon::PairPlan;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PauliBasis {
    X,
    Y,
    Z,
}

/// Each complex entry is [real, imaginary]. Basis: LH, LV, RH, RV.
/// Outcome order: (++), (+-), (-+), (--). Values are analytic probabilities.
#[derive(Clone, Debug, PartialEq)]
pub struct PairResult {
    pub density_matrix: [[[f64; 2]; 4]; 4],
    pub partial_transpose_min_eigenvalue: f64,
    pub negativity: f64,
    pub phi_plus_fidelity: f64,
    pub conditional_probabilities: [f64; 4],
    pub unconditional_probabilities: [f64; 4],
    pub no_herald_probability: f64,
}

/// Execute an already validated compiler plan at L0, not on a device.
pub fn execute_pair(plan: &PairPlan, electron: PauliBasis, photon: PauliBasis) -> PairResult {
    use PauliBasis::{X, Y, Z};

    let request = plan.request();
    let p = request.left_probability;
    let r = request.coherence * (p * (1.0 - p)).sqrt();
    let (sin, cos) = request.phase_rad.sin_cos();
    let re = r * cos;
    let im = -r * sin;
    let mut rho = [[[0.0; 2]; 4]; 4];
    rho[0][0][0] = p;
    rho[3][3][0] = 1.0 - p;
    rho[0][3] = [re, im];
    rho[3][0] = [re, -im];

    let electron_mean = if electron == Z { 2.0 * p - 1.0 } else { 0.0 };
    let photon_mean = if photon == Z { 2.0 * p - 1.0 } else { 0.0 };
    let correlation = match (electron, photon) {
        (X, X) => 2.0 * re,
        (Y, Y) => -2.0 * re,
        (X, Y) | (Y, X) => -2.0 * im,
        (Z, Z) => 1.0,
        _ => 0.0,
    };
    let mut probabilities = [0.0; 4];
    for (index, (a, b)) in [(1.0, 1.0), (1.0, -1.0), (-1.0, 1.0), (-1.0, -1.0)]
        .into_iter()
        .enumerate()
    {
        probabilities[index] =
            (1.0 + a * electron_mean + b * photon_mean + a * b * correlation) / 4.0;
        // A round-off residual at a mathematically zero outcome is not negative probability.
        if probabilities[index] < 0.0 {
            probabilities[index] = 0.0;
        }
    }
    let total: f64 = probabilities.iter().sum();
    probabilities = probabilities.map(|value| value / total);
    PairResult {
        density_matrix: rho,
        partial_transpose_min_eigenvalue: -r,
        negativity: r,
        phi_plus_fidelity: 0.5 + re,
        conditional_probabilities: probabilities,
        unconditional_probabilities: probabilities.map(|value| value * request.pair_probability),
        no_herald_probability: 1.0 - request.pair_probability,
    }
}
