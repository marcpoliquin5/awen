//! Synthetic dark-current detector readout; not a measured detector model.
//! A separate opt-in readout API avoids changing legacy GEMM v1/v2 replay.
use crate::noise::NoiseRng;
use serde::{Deserialize, Serialize};

/// Separate opt-in metadata; the existing noise contract and report are unchanged.
#[derive(Debug, Clone, Copy, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct DarkCurrentOptions {
    pub seed: u64,
    pub config: DarkCurrentConfig,
}

pub const DARK_CURRENT_VERSION: &str = "awen.dark-current-readout.v1";
/// Bounds the exact sampler's computational cost. Larger means are rejected.
pub const MAX_DARK_MEAN_ELECTRONS: f64 = 256.0;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DarkCurrentError {
    InvalidRate,
    InvalidIntegration,
    InvalidFullScale,
    UnsupportedMean,
    NonFiniteSignal,
}

impl std::fmt::Display for DarkCurrentError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let reason = match self {
            Self::InvalidRate => "dark-current rate must be finite and nonnegative",
            Self::InvalidIntegration => "integration time must be finite and positive",
            Self::InvalidFullScale => "full-scale electrons must be finite and at least one",
            Self::UnsupportedMean => "expected dark electrons exceeds the compact sampler limit",
            Self::NonFiniteSignal => "input or resulting signal is non-finite",
        };
        f.write_str(reason)
    }
}

impl std::error::Error for DarkCurrentError {}

/// Input-referred mean dark electrons per second, not optical shot or thermal noise.
/// No implicit temperature law or conversion bandwidth is assumed.
#[derive(Debug, Clone, Copy, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct DarkCurrentConfig {
    pub rate_electrons_per_second: f64,
    pub integration_seconds: f64,
    pub full_scale_electrons: f64,
    /// Subtract the *mean* offset, not the stochastic count for that read.
    pub subtract_mean: bool,
}

impl DarkCurrentConfig {
    pub fn expected_electrons(self) -> Result<f64, DarkCurrentError> {
        let rate = self.rate_electrons_per_second;
        if !rate.is_finite() || rate < 0.0 {
            return Err(DarkCurrentError::InvalidRate);
        }
        if !self.integration_seconds.is_finite() || self.integration_seconds <= 0.0 {
            return Err(DarkCurrentError::InvalidIntegration);
        }
        if !self.full_scale_electrons.is_finite() || self.full_scale_electrons < 1.0 {
            return Err(DarkCurrentError::InvalidFullScale);
        }
        let count = rate * self.integration_seconds;
        if !count.is_finite() || count > MAX_DARK_MEAN_ELECTRONS {
            return Err(DarkCurrentError::UnsupportedMean);
        }
        Ok(count)
    }
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct DarkCurrentSample {
    pub count_electrons: u32,
    pub normalized_output: f64,
}

/// Dedicated deterministic stream owned by the caller. Use an explicit
/// dark-current seed distinct from any GEMM seed. Ideal bypass remains the
/// caller's choice; a zero-rate configured read consumes no random draws.
pub struct DarkCurrentReadout {
    config: DarkCurrentConfig,
    expected_electrons: f64,
    rng: NoiseRng,
}

impl DarkCurrentReadout {
    pub fn new(config: DarkCurrentConfig, dark_seed: u64) -> Result<Self, DarkCurrentError> {
        Ok(Self {
            expected_electrons: config.expected_electrons()?,
            config,
            rng: NoiseRng::new(dark_seed),
        })
    }

    /// Add the dark contribution to a normalized input, with no ADC or clipping.
    pub fn read(&mut self, normalized_signal: f64) -> Result<DarkCurrentSample, DarkCurrentError> {
        if !normalized_signal.is_finite() {
            return Err(DarkCurrentError::NonFiniteSignal);
        }
        let count = sample_poisson(self.expected_electrons, &mut self.rng);
        let baseline = if self.config.subtract_mean {
            self.expected_electrons
        } else {
            0.0
        };
        let normalized_output =
            normalized_signal + (f64::from(count) - baseline) / self.config.full_scale_electrons;
        if !normalized_output.is_finite() {
            return Err(DarkCurrentError::NonFiniteSignal);
        }
        Ok(DarkCurrentSample {
            count_electrons: count,
            normalized_output,
        })
    }
}

fn sample_poisson(mean: f64, rng: &mut NoiseRng) -> u32 {
    if mean == 0.0 {
        return 0;
    }
    // Poisson additivity: each Knuth unit has λ≤32, avoiding underflow;
    // splitting is an implementation choice, not a Gaussian approximation.
    // For a single tiny rate, cumulative hazard avoids exp(-mean) rounding to 1.
    if mean < 1e-10 {
        let mut arrival = -rng.uniform().ln();
        let mut count = 0;
        while arrival < mean {
            count += 1;
            arrival -= rng.uniform().ln();
        }
        return count;
    }
    let chunks = ((mean / 32.0).ceil() as u32).max(1);
    let bound = (-mean / f64::from(chunks)).exp();
    let mut total = 0;
    for _ in 0..chunks {
        let mut product = rng.uniform();
        while product > bound {
            total += 1;
            product *= rng.uniform();
        }
    }
    total
}
