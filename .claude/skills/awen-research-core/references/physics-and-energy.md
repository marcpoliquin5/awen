# Physics and energy formulas for photonic AI

Each section: formula, a worked number (computed with `scripts/energy_budget.py`), where it lives in awen.
Numbers marked **example** are illustrative and never go into the repo without a sourced value.

## Contents
1. Photon energy  2. Shot noise and precision  3. Laser chain and loss  4. Weight hold power
5. Conversions (the dominant cost)  6. ADC/DAC energy  7. Electronic baseline  8. Mesh math
9. Drift and calibration  10. Space: power and heat  11. Radiation  12. Fourier optics  13. Information limits

## 1. Photon energy
`E = h c / lambda`. At 1550 nm: 1.2816e-19 J (0.80 eV). `energy_budget.py photon`.

## 2. Shot noise: precision costs photons
Poisson counts: SNR = sqrt(n); one effective bit per factor 2 in SNR, so **n = 4^b** detected photons.
- 8 bits: 65,536 photons = 8.40 fJ per detection; shared by tile_k products: 65.6 aJ/MAC at tile_k 128.
- Each extra bit costs 4x the light; awen E-015 measured 3.999x vs theory 3.999x.
- awen: `shot_noise.shot_noise_energy_per_detection_J` (4/6/8 bits), `awen-compiler/src/noise.rs`, E-037 floor.
- Below ~10 photons the Gaussian approximation fails (Wang 2022 ran below 1 photon per MAC by summing many).

## 3. Laser chain and optical loss
`E_laser/MAC = n h nu 10^(L_dB/10) / (QE * WPE * tile_k)`
- dB adds along the path. **Example:** 128 phase shifters x 0.23 dB (harris2014) = 29.4 dB = 880x more light.
- awen values: QE estimate 0.592 (D-045, from chen2016 responsivity), laser WPE 0.0644 (diamantopoulos2021),
  grating coupler ~1 dB (hua2025). Total path loss, MZI loss: null (unsourced).
- **Example:** 8 bits, 10 dB, QE 0.592, WPE 0.0644, tile_k 128 -> 17.2 fJ laser electricity per MAC.
- Low loss (fewer stages, better couplers, low-loss platforms such as SiN or TFLN) often beats any other lever.
- **Sanity-check any stated total loss** against stages x per-stage loss: a 64-stage Clements path at 0.23 dB per
  shifter is already 14.7 dB before couplers (+~1 dB each, hua2025); demarinis2021's source note implies ~0.7 dB
  per whole MZI (not a stored value), i.e. ~45 dB over 64 stages. A user's "12 dB" may be optimistic - say so.
- **Real systems sit far above the shot-noise floor.** Cross-check from hua2025 (estimate): PACE laser power =
  8.19/2.38 - 8.19/4.21 = 1.50 W at 8.19 TOPS -> ~0.18 pJ/op ~ 0.37 pJ/MAC, about 100x the 8-bit floor. Use the
  floor as a bound, and a system-derived figure like this for power budgets.

## 4. Holding the weights
Thermo-optic shifters dissipate continuously: `P ~ (phi/pi) * P_pi`.
- N x N Clements/Reck mesh: N(N-1)/2 MZIs, ~2 shifters each. awen P_pi = 24.77 mW (harris2014), tau 2.69 us.
- **Example:** 128x128, mean phase pi/2: 16,256 shifters x 12.4 mW = 201 W (`hold --mesh-n 128 --p-pi-mw 24.77`).
- An SVD weight matrix W = U S V needs two unitary meshes plus a diagonal (roughly double).
- P_pi*tau = 24.77 mW x 2.69 us = 66.9 mW*us = 66,900 pJ (66.9 nJ) per pi reconfiguration. E-031 used 66.9 pJ, a 1000x unit error fixed in D-053 (#334); E-044/E-046 add continuous hold. mW*us to pJ is x1000.
  **Known gap:** awen's accounting does not include continuous thermo-optic hold power (`phase_shifter` notes say
  "not included"). Per MAC it is P_hold / MAC rate: a 64x64 mesh holding ~50 W at 1 G vectors/s is ~12 pJ/MAC,
  above E-037's lower bound. Adding it needs a registered term (rate assumption + sourced P_pi) - a strong lead.
- Arbitrary heater counts: incoherent crossbars (PACE-style) use ~N^2 heaters (one per weight); a coherent SVD
  implementation uses two Clements meshes (2 x N(N-1)/2 MZIs) plus N diagonal elements. State which you assume.
- Mean held phase: pi/2 if phases spread over [0, pi]; ~pi once random fabrication offsets over [0, 2pi) are
  trimmed (a reasonable planning case). State it.
- Levers: non-volatile phase (phase-change materials: Rios 2015, Feldmann 2021; MEMS; ferroelectric/BTO;
  electro-optic TFLN with near-zero static power), weight-stationary reuse, thermal isolation (undercut).

## 5. Conversions: the dominant cost
awen E-024 rule for one GEMM call (P positions, inner, outputs, tile_k, host partial sums):
- input DAC = P*inner; weight DAC = inner*outputs; ADC = P*outputs*ceil(inner/tile_k); MACs = P*inner*outputs
- `E/MAC = e_in/outputs + e_w/P + e_adc*ceil(inner/tile_k)/inner ~ e_in/outputs + e_w/P + e_adc/tile_k`
- Levers: wide layers (input side), reuse per weight load (weight side), analog accumulation before readout
  (readout side: larger tile_k, or one readout per output - the hypothetical `single_readout` rule in E-040),
  fewer domain crossings (fuse linear layers, keep activations optical, optical nonlinearity).
- `energy_budget.py convert` prints counts, each side, and the dominant term; `width` sweeps square layers.

## 6. ADC and DAC energy
- ADC: Walden FOM, `E = FOM_W * 2^ENOB` (lagos2021: 6.2 fJ x 2^10 = 6.35 pJ). Schreier FOM is used for high
  resolution. Source real points from the Murmann ADC survey (github.com/bmurmann/ADC-survey); awen has
  lagos2021 6.35 pJ and ramkaj2020 31.7 pJ.
- DAC: power / sample rate per published design (awen: sedighi2012 5.2 pJ, palmers2010 16.9 pJ, kim2016 5.71 pJ).
  Standalone DACs are not modulator drivers: swing and load differ.
- Effective bits of the whole system (PACE: ENOB 7.61, hua2025) are not an ADC spec.

## 7. Electronic baseline
- Use measured system energy: MLPerf Inference: Power (MLCommons). Not TDP / peak FLOPS.
- Per-operation reasoning: Horowitz ISSCC 2014 (45 nm table: DRAM access dominates arithmetic).
- Compare at the same precision and the same workload (matrix size, batch, sequence).

## 8. Mesh math
- Any unitary as MZIs: Reck 1994 (triangular), Clements 2016 (rectangular, balanced loss, depth N).
- awen: `awen-physics` Clements solver, E-015 (error <= 5.2e-16). H1 butterfly meshes lost to Clements on Haar.

## 9. Drift and calibration
- Random-walk drift: var(phi) = sigma^2 t. awen E-023 budgets + E-039 interval
  `t = (budget / (k sigma))^2`, giving 0.04-1.78 s with elmas2025 sigma 0.15-0.25 rad/sqrt(s) (input-fiber proxy).
- On-chip programmed-phase drift rate: still unsourced (the most valuable missing number for calibration claims).
- In situ training: Hughes 2018 (gradient measurement), Bandyopadhyay 2024 (forward-only, single chip).

## 10. Space: power and heat
- Radiator: `P = A (eps sigma (T^4 - T_sink^4) - q_env)`. 300 K, eps 0.9, no load: 413 W/m^2 per face -> 2.42 m^2
  per kW (ideal minimum). Real panels absorb Earth IR/albedo (and sun if not shaded): with ~100 W/m^2 (rough LEO
  planning assumption, unsourced), eps 0.85 at 20 C the net flux is ~256 W/m^2, so 300 W needs ~1.17 m^2, ~1.47 m^2
  with 25% margin (`radiator --q-env 100 --margin 0.25`). Report the ideal minimum and a realistic case.
  At 350 K the emitted flux is ~1.85x higher; radiating hot is cheap in area but the chip then runs hotter, which
  couples to thermo-optic drift and calibration.
- Solar: 1361 W/m^2 (Kopp & Lean 2011); 30% cells x 0.85 packing -> ~347 W/m^2 sunlit; add eclipse and battery
  in LEO.
- So J/MAC sets array area, radiator area and mass. Every system-level watt saved shrinks both. Power that stays
  as continuous hold (section 4) is the worst kind in orbit.

## 11. Radiation (space)
- Electronics (DAC, ADC, control, memory) are the usual weak point: total ionizing dose (TID), single-event
  effects (SEE). Photonic passives are comparatively robust; active silicon photonics degrades by dose.
- Gamma data (metadata Crossref-checked; numbers from abstracts/summaries, read full text before use):
  Sandia, IEEE TNS 66, 801 (2019), doi:10.1109/TNS.2019.2907582 - Ge photodiodes held bandwidth to 1 Mrad;
  Si modulators more sensitive. Optics Express 34, 38083 (2026), doi:10.1364/OE.606720 - ionization effects and
  space-mission requirements for Si MZMs. Proton/heavy-ion data on photonic AI parts is thin: a research gap.
- Testing practice: NASA NEPP (nepp.nasa.gov). Maturity: NASA TRL 1-9 (esto.nasa.gov/trl).

## 12. Fourier optics
A lens performs a 2-D Fourier transform passively (Goodman, Introduction to Fourier Optics; 4f systems).
H4 found Fourier-neural-operator layers beat dense at matched FLOPs (CPU) - the most natural optical-native layer.
Wetzstein et al. Nature 588, 39 (2020) reviews deep optics.

## 13. Information limits
Shannon per mode at shot-noise SNR ~ n: C = 1/2 log2(1+n) bits/sample; number of well-coupled modes from the
singular values of the coupling operator (Miller 2000, doi:10.1364/AO.39.001681). awen H3 checks the noise
contract's effective bits never exceed this bound.

## Reading energy claims (use on every paper, press release or competitor claim)
1. What is counted: detected light, laser wall-plug, or the whole system with converters, memory, control?
2. At what precision (4^b)? 3. At what matrix size (per-MAC improves with width)? 4. Where are the weights
(reloads set a floor)? 5. Where is the nonlinearity (each return to electronics = a full conversion set)?
6. Against what baseline (current accelerator at the same precision, measured)? McMahon 2023 lists the features
that could combine into a real advantage and the common pitfalls.
