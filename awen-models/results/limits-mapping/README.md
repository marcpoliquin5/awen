# E-050: optical power limit and per-sample phase noise from stored device values (L0)

Registered run of [the preregistration](../../../research/experiments/limits-mapping-rules/PREREGISTRATION.md)
(D-066, PR #353, merged 2026-12-12 02:49 UTC). Inputs were read at the pinned commit `d633f28`. Run 2026-12-12 on
Windows 11, CPU, Python 3.12.10, after the registration merged. Command, from `awen-models/`:

```bash
python -m awen_models.limits_mapping --registration e050 --out results/limits-mapping/results.json
```

## Registered verdict: pass

All four input SHA-256s equal the pins; all 15 values are present with their assumption paths; the three code defaults
read from the pinned Rust sources equal the inventory (50, 50 mW, 1e-5 rad); the anchor reproduces its closed form; the
independent implementation in `tests/test_limits_mapping.py` agrees to 1e-12 on synthetic inputs. A repeated run
produced a byte-identical `results.json`.

## Results and predictions (all kept, disclosed algebra)

| Quantity | Code default | E-050 | Range |
| --- | --- | --- | --- |
| HAL power handling, max sustained power | 50 mW, 50 mW | 236.4 mW (waveguide TPA limit) | 221.6 to 253.3 mW over the TPA corners |
| Detector-saturation limit (64-way fan-out) | - | 3840 mW at 10 dB | 2159 mW at 7.5 dB |
| Descriptor per-sample phase noise | 1e-5 rad | 1.77e-6 rad (0.25 rad/sqrt(s), 50 ps) | 1.06e-6 to 7.91e-6 rad |

- P1 kept: R4a = 236.4 mW at the typical TPA coefficient, 221.6 to 253.3 mW over the corners.
- P2 kept: the detector limit exceeds the waveguide limit at both losses, so the chip is waveguide-limited.
- P3 kept: the HAL's 50 mW is below every device limit.
- P4 kept: R5 is 1.06e-6 to 7.91e-6 rad, below the descriptor's 1e-5 rad.

L0 estimates from published points of different chips; R4a excludes free-carrier absorption (an upper bound), and R5
extrapolates an input-fiber random walk to one sample (a scale estimate). Not one device, not measured, no hardware
claim. No code default changed.

## Files

`results.json` (`awen.limits-mapping-rules.v1`) and `SHA256SUMS`.
