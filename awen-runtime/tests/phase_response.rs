use awen_runtime::calibration::phase_response::{estimate_mzi_phase, PhaseSweepCalibration};

#[test]
fn four_step_mzi_phase_uses_measured_response() {
    // Independent synthetic cos(phi + step) samples from the CAL-01 probe.
    let fixture = include_str!("fixtures/phase_response.csv");
    for row in fixture.lines().skip(1) {
        let r: Vec<_> = row.split(',').collect();
        let f = |i: usize| r[i].parse::<f64>().unwrap();
        let result = estimate_mzi_phase(
            [f(5), f(6), f(7), f(8)],
            PhaseSweepCalibration {
                detector_gain: f(3),
                detector_offset: f(4),
                raw_low_rail: -0.1,
                raw_high_rail: 2.0,
                minimum_visibility: 0.1,
                relative_pair_sum_tolerance: 0.01,
            },
        );
        if r[9] == "OK" {
            let measured = result.unwrap();
            let delta = measured.phase_rad - f(1);
            let wrapped = delta.sin().atan2(delta.cos()).abs();
            assert!(wrapped <= f(10), "phase error for {}: {wrapped}", r[0]);
            if f(10) < 1e-6 {
                assert!((measured.visibility - f(2)).abs() <= 2e-12);
            }
        } else {
            assert_eq!(format!("{:?}", result.unwrap_err()), r[9], "{}", r[0]);
        }
    }
}
