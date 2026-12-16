use awen_compiler::electron_photon::{compile_pair, PairRequest, PairTarget};
use awen_runtime::electron_photon::{execute_pair, PauliBasis};

fn close(actual: f64, expected: f64) {
    assert!((actual - expected).abs() < 1.0e-12, "{actual} != {expected}");
}

fn request() -> PairRequest {
    PairRequest {
        left_probability: 0.5,
        phase_rad: 0.0,
        coherence: 1.0,
        pair_probability: 0.2,
    }
}

#[test]
fn bell_and_heralding() {
    use PauliBasis::{X, Y, Z};
    let plan = compile_pair(request(), PairTarget::MathReference).unwrap();
    for (basis, expected) in [
        (X, [0.5, 0.0, 0.0, 0.5]),
        (Y, [0.0, 0.5, 0.5, 0.0]),
        (Z, [0.5, 0.0, 0.0, 0.5]),
    ] {
        let result = execute_pair(&plan, basis, basis);
        close(result.negativity, 0.5);
        close(result.partial_transpose_min_eigenvalue, -0.5);
        close(result.phi_plus_fidelity, 1.0);
        for (actual, expected) in result.conditional_probabilities.into_iter().zip(expected) {
            close(actual, expected);
        }
        close(
            result.unconditional_probabilities.iter().sum::<f64>() + result.no_herald_probability,
            1.0,
        );
        assert_eq!(result.density_matrix[0][3], [0.5, -0.0]);
    }
}

#[test]
fn phase_and_dephasing_controls() {
    use PauliBasis::{X, Y, Z};
    let mut req = request();
    req.phase_rad = std::f64::consts::FRAC_PI_2;
    let plan = compile_pair(req, PairTarget::MathReference).unwrap();
    let result = execute_pair(&plan, X, Y);
    close(result.density_matrix[0][3][1], -0.5);
    close(result.conditional_probabilities[0], 0.5);
    close(result.phi_plus_fidelity, 0.5);
    req.coherence = 0.0;
    let plan = compile_pair(req, PairTarget::MathReference).unwrap();
    let result = execute_pair(&plan, X, X);
    close(result.negativity, 0.0);
    assert_eq!(result.conditional_probabilities, [0.25; 4]);
    assert_eq!(
        execute_pair(&plan, Z, Z).conditional_probabilities,
        [0.5, 0.0, 0.0, 0.5]
    );
    req.left_probability = 1.0;
    let plan = compile_pair(req, PairTarget::MathReference).unwrap();
    assert_eq!(
        execute_pair(&plan, Z, Z).conditional_probabilities,
        [1.0, 0.0, 0.0, 0.0]
    );
}

#[test]
fn normalized_no_signalling_marginals() {
    use PauliBasis::{X, Y, Z};
    let mut req = request();
    req.left_probability = 0.3;
    req.coherence = 0.7;
    req.phase_rad = 0.8;
    let plan = compile_pair(req, PairTarget::MathReference).unwrap();
    for electron in [X, Y, Z] {
        for photon in [X, Y, Z] {
            let probs = execute_pair(&plan, electron, photon).conditional_probabilities;
            assert!(probs.iter().all(|&value| value >= 0.0));
            close(probs.iter().sum(), 1.0);
            close(probs[0] + probs[1], if electron == Z { 0.3 } else { 0.5 });
            close(probs[0] + probs[2], if photon == Z { 0.3 } else { 0.5 });
        }
    }
}

#[test]
fn fail_closed() {
    assert!(compile_pair(request(), PairTarget::Hardware).is_err());
    assert!(compile_pair(request(), PairTarget::ClassicalPhotonic).is_err());
    let mut req = request();
    req.phase_rad = f64::NAN;
    assert!(compile_pair(req, PairTarget::MathReference).is_err());
    req = request();
    req.coherence = 1.1;
    assert!(compile_pair(req, PairTarget::MathReference).is_err());
    req = request();
    req.pair_probability = 0.0;
    assert!(compile_pair(req, PairTarget::MathReference).is_err());
}
