# Unvalidated cumulative-counter readouts

Counter/power disagreement prevents calibrated absolute-energy claims. All three repetitions remain; sample SD describes time-window variability only. See README.md and telemetry-quality.json.

| Condition | Metric | Mean | Sample SD |
| --- | --- | ---: | ---: |
| forward-1 | gross_J_per_forward | 0.054976272 | 0.00023790975 |
| forward-1 | gross_J_per_input_position | 0.00042950212 | 1.8586699e-06 |
| forward-32 | gross_J_per_forward | 0.2012738 | 0.0038262022 |
| forward-32 | gross_J_per_input_position | 4.913911e-05 | 9.341314e-07 |
| gemm-2048-bfloat16 | gross_J_per_MAC | 4.3746304e-12 | 1.7985406e-13 |
| gemm-2048-float16 | gross_J_per_MAC | 4.7731937e-12 | 2.4591339e-13 |
| gemm-2048-float32 | gross_J_per_MAC | 1.759593e-11 | 6.7966022e-13 |
| gemm-512-bfloat16 | gross_J_per_MAC | 1.5151111e-11 | 8.8531697e-13 |
| gemm-512-float16 | gross_J_per_MAC | 9.2710826e-12 | 4.9034666e-13 |
| gemm-512-float32 | gross_J_per_MAC | 2.6002767e-11 | 2.1411179e-12 |
| gemm-64-bfloat16 | gross_J_per_MAC | 1.2652283e-09 | 5.0215916e-10 |
| gemm-64-float16 | gross_J_per_MAC | 1.5625871e-09 | 1.1045531e-09 |
| gemm-64-float32 | gross_J_per_MAC | 4.8915076e-09 | 4.7897505e-09 |
| generate-64 | gross_J_per_generation | 3.0269474 | 0.18641662 |
| generate-64 | gross_J_per_new_token | 0.047296054 | 0.0029127597 |
