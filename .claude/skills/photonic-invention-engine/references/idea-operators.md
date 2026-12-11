# Idea operators for photonic AI

Generative moves. Each lists the energy term it attacks (see the E/MAC model in awen-research-core), a few
photonic instances, and what to check. Any instance needs a prior-art search before a novelty claim.

## 1. Amortize: spread a fixed cost over more work (weight side, e_w/P)
- Weight-stationary scheduling: keep a programmed mesh for many tokens (raise P); batch requests per weight load.
- Reorder layers/requests so the same weights stay loaded across a whole batch or sequence.
- Check: latency cost of batching; hold power grows with hold time (thermo-optic) - amortizing writes can
  increase hold energy unless the shifter is non-volatile.

## 2. Accumulate before you convert (readout side, e_adc/tile_k)
- Larger analog accumulation per detection (bigger tile_k), WDM summation onto one detector, charge-domain
  integration over time before one ADC read, balanced homodyne detection.
- The E-040 hypothetical `single_readout` rule measures the ceiling of this move.
- Check: noise and dynamic range grow with the sum; ADC bits may need to rise (Walden 2^ENOB).

## 3. Stay in the optical domain (all three terms)
- Fuse consecutive linear maps with no nonlinearity between them (e.g. low-rank pairs, some projection chains)
  into one optical pass; keep residual adds optical where possible.
- Optical or electro-optic nonlinearities between layers (Williamson 2019 EO activation; Ashtiani 2022 on-chip).
- Passive Fourier optics (H4 kept: FNO layers beat dense at matched FLOPs) - a lens is a zero-energy transform.
- Check: cascadability, gain, and the noise added per optical stage.

## 4. Spend precision only where it pays (all terms, via 4^b and 2^ENOB)
- Per-layer bit allocation from a noise budget; low-bit readout for robust layers; noise-aware training
  (but E-022 showed the advantage can reverse under an independent noise model - test with model B).
- Check: model quality on a trained model (AWEN-Mini) at matched NLL, 3 seeds.

## 5. Change the substrate (hold power, loss, e_w)
- Non-volatile phase: phase-change materials (Rios 2015, Feldmann 2021), MEMS, ferroelectric/BTO, TFLN
  electro-optic (near-zero static power, wang2018).
- Low-loss platforms (SiN) to cut the 10^(dB/10) laser penalty; better couplers.
- Check: write energy, endurance, speed, drift, CMOS compatibility; source every value.

## 6. Change the math (counts themselves)
- Structured matrices that map to cheap optics: Fourier/FFT (H4), random fixed projections (reservoir), sparsity.
- Respect the record: butterfly meshes (H1) and Kronecker/tensor-train FFNs (H2) were killed - a new structured
  proposal must beat the conversions rule that killed H2.
- Check: expressivity vs dense at matched quality, and the conversion count under the E-024 rule.

## 7. Exploit physics electronics lacks
- Wavelength parallelism (WDM): many independent products in one waveguide; time-wavelength interleaving (Xu 2021).
- Very wide sums at near-zero optical cost (sub-photon per MAC when the sum is large: Wang 2022).
- Coherent detection gain to beat detector thermal noise at low optical power.
- Latency: light-speed propagation for latency-critical inference (PACE emphasized ultralow latency).

## 8. Move the boundary (what runs where)
- Crossing-aware partitioning (AEP-0014): the compiler decides op placement using the system cost model,
  including host transfer and memory energy - not just "all GEMMs optical".
- Reduce host fallbacks (attention cores are the main un-lowered MACs in E-019-E-021).
- Optical interconnect first: sometimes moving data optically saves more than computing optically.

## 9. Invert the problem (Fischbach & Walsh, Cell 2024)
- Instead of eliminating drift, make models tolerant (drift-aware training) or make calibration free (in situ,
  forward-only: Bandyopadhyay 2024).
- Instead of beating GPUs everywhere, find where electronics is worst: in orbit (W/kg, radiation), at the sensor
  (data already optical: cameras, LiDAR, fiber links, RF photonics), latency-bound control loops.
- Instead of a better chip, sell the measurement: the honest system cost model as a product for hardware teams.

## 10. Space-specific moves
- Kill continuous power: non-volatile weights, power-gated electronics during eclipse.
- Radiation partitioning: keep long-lived state in robust passive/optical form; protect the electronic islands
  (ECC, detect-and-recover).
- Co-design with the radiator: system J/MAC -> W -> m^2 and kg (`radiator`, `solar` subcommands); a photonic
  design that tolerates a hotter radiator shrinks area as T^4 but must handle thermo-optic drift.
- On-orbit sensing pipelines (Earth observation) where the input is already light.

## 11. Measurement and tooling inventions (AWEN's strongest ground today)
- The conversion-minimizing compiler pass (automation lane L4).
- Envelope-based energy accounting as a reusable standard (scenario_envelope_v1) others can audit.
- A digital twin that fits measured device data when a partner provides it (stage 7 of the research pipeline).
