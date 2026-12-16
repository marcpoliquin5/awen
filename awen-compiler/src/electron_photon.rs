//! Experimental L0 compiler boundary for a free-electron path × photon
//! polarization pair. This is not a classical photonic operation or an ISA.
use anyhow::{bail, Result};

/// No physical free-electron driver has been qualified by AWEN.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PairTarget {
    MathReference,
    ClassicalPhotonic,
    Hardware,
}

/// Conditional two-qubit model in the ordered basis |LH>, |LV>, |RH>, |RV>.
/// Coherence is a dimensionless multiplier, not a measured device default.
/// Pair probability includes the explicitly supplied total heralding success.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct PairRequest {
    pub left_probability: f64,
    pub phase_rad: f64,
    pub coherence: f64,
    pub pair_probability: f64,
}

/// Only the compiler can construct a validated plan.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct PairPlan {
    request: PairRequest,
}

impl PairPlan {
    pub fn request(&self) -> PairRequest {
        self.request
    }

    pub fn target(&self) -> PairTarget {
        PairTarget::MathReference
    }
}

/// Compile the typed joint-state preparation into the isolated L0 reference.
/// Never lower a quantum state into a classical GEMM or unqualified hardware.
pub fn compile_pair(request: PairRequest, target: PairTarget) -> Result<PairPlan> {
    if target != PairTarget::MathReference {
        bail!("electron-photon pair requires the isolated math reference; hardware unavailable");
    }
    for value in [
        request.left_probability,
        request.coherence,
        request.pair_probability,
    ] {
        if !value.is_finite() || !(0.0..=1.0).contains(&value) {
            bail!("pair probabilities and coherence must be finite and in [0, 1]");
        }
    }
    if !request.phase_rad.is_finite() || request.pair_probability == 0.0 {
        bail!("phase must be finite and heralding probability must be positive");
    }
    Ok(PairPlan { request })
}
