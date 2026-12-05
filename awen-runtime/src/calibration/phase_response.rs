//! A response-driven, four-sample phase estimator for one calibrated MZI.
//! This is not a device driver: phase steps and detector calibration are inputs.

use std::{error::Error, fmt};

/// Shared detector calibration and acceptance limits for one phase sweep.
/// Raw bounds are exclusive: touching a rail is treated as clipping.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct PhaseSweepCalibration {
    pub detector_gain: f64,
    pub detector_offset: f64,
    pub raw_low_rail: f64,
    pub raw_high_rail: f64,
    pub minimum_visibility: f64,
    pub relative_pair_sum_tolerance: f64,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct PhaseEstimate {
    /// Wrapped to [-pi, pi]; the two branch endpoints are equivalent.
    pub phase_rad: f64,
    pub visibility: f64,
    pub relative_pair_sum_mismatch: f64,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PhaseEstimateError {
    InvalidCalibration,
    NonFiniteSample,
    ClippedSample,
    InvalidCorrectedPower,
    InconsistentSamples,
    LowVisibility,
}

impl fmt::Display for PhaseEstimateError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(match self {
            Self::InvalidCalibration => "invalid phase-sweep detector calibration or limits",
            Self::NonFiniteSample => "phase-sweep sample is nonfinite",
            Self::ClippedSample => "phase-sweep sample touches or exceeds detector rails",
            Self::InvalidCorrectedPower => "corrected phase-sweep power is invalid",
            Self::InconsistentSamples => "phase-sweep samples fail pair-sum or visibility checks",
            Self::LowVisibility => "phase-sweep fringe visibility is too low",
        })
    }
}

impl Error for PhaseEstimateError {}

/// Recover phi from corrected powers of the form
/// mean + amplitude * cos(phi + step), sampled in order at 0, pi/2, pi, 3pi/2.
/// The gain/offset must be measured independently; phase steps are not fit here.
pub fn estimate_mzi_phase(
    raw: [f64; 4],
    cal: PhaseSweepCalibration,
) -> Result<PhaseEstimate, PhaseEstimateError> {
    use PhaseEstimateError::*;
    if !cal.detector_gain.is_finite()
        || cal.detector_gain <= 0.0
        || !cal.detector_offset.is_finite()
        || !cal.raw_low_rail.is_finite()
        || !cal.raw_high_rail.is_finite()
        || cal.raw_low_rail >= cal.raw_high_rail
        || !(0.0 < cal.minimum_visibility && cal.minimum_visibility <= 1.0)
        || !(0.0..=1.0).contains(&cal.relative_pair_sum_tolerance)
    {
        return Err(InvalidCalibration);
    }
    let mut power = [0.0; 4];
    for (out, value) in power.iter_mut().zip(raw) {
        if !value.is_finite() {
            return Err(NonFiniteSample);
        }
        if value <= cal.raw_low_rail || value >= cal.raw_high_rail {
            return Err(ClippedSample);
        }
        *out = (value - cal.detector_offset) / cal.detector_gain;
        if !out.is_finite() || *out < 0.0 {
            return Err(InvalidCorrectedPower);
        }
    }

    // Normalize first so pair sums cannot overflow even with large finite powers.
    let maximum = power.into_iter().fold(0.0_f64, f64::max);
    if maximum == 0.0 {
        return Err(LowVisibility);
    }
    let p = power.map(|v| v / maximum);
    let pair_a = p[0] + p[2];
    let pair_b = p[1] + p[3];
    let sum = pair_a + pair_b;
    let mismatch = (pair_a - pair_b).abs() / (sum * 0.5);
    let x = p[0] - p[2];
    let y = p[3] - p[1];
    let visibility = 2.0 * x.hypot(y) / sum;
    if mismatch > cal.relative_pair_sum_tolerance || visibility > 1.0 + 8.0 * f64::EPSILON {
        return Err(InconsistentSamples);
    }
    if visibility < cal.minimum_visibility {
        return Err(LowVisibility);
    }
    Ok(PhaseEstimate {
        phase_rad: y.atan2(x),
        visibility: visibility.min(1.0),
        relative_pair_sum_mismatch: mismatch,
    })
}
