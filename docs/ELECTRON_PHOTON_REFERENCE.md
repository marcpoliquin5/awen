# Free-electron–photon joint-state reference (L0)

Issue [#363](https://github.com/marcpoliquin5/awen/issues/363). Experimental
implementation, not a normative IR, ABI or device-capability change. This
document separates external experimental observations from AWEN mathematics,
and is not evidence of an AWEN hardware run or of computational advantage.

## Source evidence

- Henke, J.-W., Jeng, H., Sivis, M. & Ropers, C. (2026), *Observation of quantum
  entanglement between free electrons and photons*, Nature Physics,
  [doi:10.1038/s41567-026-03508-9](https://doi.org/10.1038/s41567-026-03508-9),
  published 2026-12-09. Electron path and transition-radiation photon
  polarization form a two-qubit system. Quantum-state tomography reports a
  minimum partial-transpose eigenvalue of -0.059 ± 0.008; this is a result from
  their experiment, not an AWEN calibration or a Bell-state preparation.
- Preimesberger, A., Bogdanov, S., Bicket, I. C., Rembold, P. & Haslinger, P.
  (2026), *Experimental demonstration of electron–photon entanglement*,
  Nature Physics,
  [doi:10.1038/s41567-026-03506-x](https://doi.org/10.1038/s41567-026-03506-x),
  published 2026-12-09. The distinct continuous-variable experiment uses
  coincident position and momentum correlations to violate a separability
  witness, at more than 24 standard deviations according to its abstract.
  See also [arXiv:2504.13163](https://arxiv.org/abs/2504.13163) for the witness
  formulation; do not conflate preprint and published measured values.

These are free-electron optical systems, not ordinary conducting electrons
in a digital chip or a claim that AWEN's classical optical GEMM can access
entanglement.

## Mathematical primitive: conditional hybrid quantum state

Use a tensor product H_e ⊗ H_ph, not a single classical complex field:
electron-path basis L,R; photon-polarization basis H,V. Computational
ordering: LH, LV, RH, RV. The ideal path-selective transition-radiation
preparation can be described by a heralded linear map K with
K|L> = g_L |L>|u_L>, K|R> = g_R |R>|u_R>, where g_j are complex
transition amplitudes and |u_j> are normalized polarizations. After
conditioning on a successful detection, normalize K|ψ_e> by its norm.
A physical success operator obeys K†K ≤ I; complementary failure outcomes
must be retained in an unconditional model.

For general pure input, probability of the left path after conditioning is
p = |α g_L|² / (|α g_L|² + |β g_R|²); the relative phase includes input and
interaction phases. Polarization overlap s = <u_L|u_R> controls the
distinguishability of the marker. In the pure model the negativity is
sqrt(p(1-p)(1-|s|²)); identical polarizations carry no path entanglement.

This initial compiled primitive deliberately takes orthogonal markers
(u_L=H, u_R=V), p ∈ [0,1], relative phase φ (radians), dimensionless coherence
v ∈ [0,1] and total heralding probability h ∈ (0,1] as explicit inputs.
Define c = v sqrt(p(1-p)) exp(-iφ). The conditional state is

    ρ = [[p, 0, 0, c],
         [0, 0, 0, 0],
         [0, 0, 0, 0],
         [c*, 0, 0, 1-p]].

The model is a phase-damped rank-at-most-two state; the condition
|c|² ≤ p(1-p) ensures Hermiticity, unit trace and positivity.
Reduced states are both diag(p,1-p), independent of φ and v.
Partial transposition on the photon subsystem yields eigenvalues
p, 1-p, +|c|, -|c|. Negativity N=|c|; concurrence is 2|c| for this family.
The fidelity to the fixed (|LH>+|RV>)/sqrt(2) state is 1/2+Re(c).
It is not optimized over local unitaries and is not a substitute for PPT.
For a general two-qubit density matrix, the Peres–Horodecki test is exact:
a negative partial-transpose eigenvalue certifies entanglement, within
numerical/statistical uncertainty. A classical correlated mixture (v=0)
can have perfect Z/Z correlation yet zero negativity.

## Measurement and tomography

For Pauli axes A,B ∈ {X,Y,Z} and outcomes a,b ∈ {-1,+1}, evaluate

    P(a,b|pair) = Tr[ρ ((I+aA)/2 ⊗ (I+bB)/2)]
                = (1+a<A⊗I>+b<I⊗B>+ab<A⊗B>)/4.

Outcomes (++,+-,-+,--) sum to one. Unconditional pair probabilities are
h P(a,b|pair), with h supplied explicitly and 1-h retained as no herald.
No samples, detector calibration, device efficiency or performance are
inferred from h. Electron or photon marginals do not depend on the other
measurement basis (no signalling). Coincidence signals require ordinary
classical communication and do not convey faster-than-light information.

Nine joint X/Y/Z settings access the complete two-qubit Pauli expansion:

    ρ = (1/4) Σ_(μ,ν=I,X,Y,Z) <σ_μ⊗σ_ν> σ_μ⊗σ_ν.

The Python tool supports general physical 4×4 density matrices, exact
projector probabilities, inversion, PPT negativity, and fixed Bell
fidelity. It rejects inconsistent probabilities, marginals and unphysical
reconstructions. Finite-shot measurements instead need calibrated
coincidence counts, statistical likelihood/Bayesian or constrained
maximum-likelihood tomography, uncertainty intervals and detector
corrections; exact inversion is not that estimator.

## Continuous-variable witness

Use x in metres and transverse k in inverse metres (k=p_momentum/ħ).
With canonical [x,k]=i and consistent coordinate orientation, the separable
bound is Var(x_e - x_ph) Var(k_e + k_ph) ≥ 1. A physically valid state's
product below one is a sufficient entanglement witness, not a necessary one.
Using momenta instead of wavevectors gives the equivalent ħ² bound.
The tool accepts the two positive joint variances explicitly; it does not
infer them from pixels or treat sub-threshold arbitrary numbers as a
validated measurement. Joint marginal distributions, magnification and
Fourier-plane calibration, backgrounds, shot counts, error propagation and
uncertainty of a witness violation must accompany real data.
AWEN's existing Gaussian package uses ħ=2 quadratures; convert to the
canonical x,k convention, including units and variance scaling, before
comparing witness values.

## Stack integration boundary

| Layer | Initial implementation or required next gate |
| --- | --- |
| Compiler | `awen_compiler::electron_photon::compile_pair` validates a typed request and produces a private validated reference plan. It rejects classical photonic and hardware targets; existing GEMM partitioning/VPISA unchanged. |
| Runtime | `awen_runtime::electron_photon::execute_pair` accepts that plan and a Pauli measurement pair, returns complex joint density, negativity, PPT minimum, fixed Bell fidelity and conditional/unconditional probabilities. It avoids the legacy independent-qudit representation. |
| Quantum tools | `awen_qphotonic.electron_photon` supports general 4×4 states, exact tomography and the continuous-variable witness. Independent tensor-projector math cross-checks the analytic reference cases. |
| Physics/device models | A source-specific calibrated interaction map (including nonorthogonal markers, momentum/energy exchange, recoil, background, multi-photon/no-emission outcomes, and decoherence), Maxwell/electron-wave coupling, and physical instrument data are separate extensions. |
| MLIR, native SDK, HAL, kernel scheduler | Existing ABI/ISA remain unchanged; a future AEP must define a typed quantum joint-state resource, basis/layout, controlled operations and measurement dependencies; target capabilities must explicitly include electron source, coherent path control, electron–photon interaction, photon/electron readout, coincidence timing and calibration. No silent classical fallback for state/measurement operations. |
| Physical design, systems, benchmarks, lab, studio | Consume the reference only via explicit quantum-domain adapters; record probability of success, physical source, heralding, coherence, calibration and provenance. Future estimates must include missed events, repetition, detection and classical control, not just successful coincidences. |

For the next implementation stage, treat each interaction as a completely
positive quantum instrument (Kraus operators M_j with Σ M_j†M_j=I when
including failures). Evolution on a closed joint system is
U=exp(-iH t/ħ); for an open system use a calibrated channel or
Lindblad generator if justified. Larger joint Hilbert spaces need explicit
truncation/convergence, and cannot be represented by a list of separate
real-valued amplitudes. Neither publication supplies a universally
programmable accelerator, gate fidelity, deterministic source, usable
AWEN device throughput, or a path to replacing classical GEMM.

Use a separate proposed AEP before modifying any normative schema, target
ISA, ABI, hardware driver, execution policy or default. Proposed hardware
promotion requires source-specific calibration, independent reference
comparisons, uncertainty-aware coincidence evidence and end-to-end HIL
artifacts. Do not claim L2/L3 or use these results to report faster AI,
lower energy, quantum advantage or new hardware availability.

## Replay

From repository root:

    cargo test --manifest-path awen-runtime/Cargo.toml --test electron_photon
    PYTHONPATH=awen-qphotonic python -m unittest discover -s awen-qphotonic/tests -p test_electron_photon.py
    python -m pytest awen-qphotonic/tests -q

Analytic tests: Bell state, path-correlated incoherent mixture, product
state, quadrature phase, general Werner mixtures, marginal independence,
heralding accounting, invalid parameters and targets, general tomography
(including seeded complex random states and incompatible data), and the
position/wavevector bound. No experiment is replicated. No measured
hardware metric or new device default is introduced.
