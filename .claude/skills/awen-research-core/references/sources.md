# Sources

Status meanings (awen's rule): **repo-verified** = in `hardware_assumptions.yaml` or `agent-sourced.json` with
the value's table/figure recorded; **crossref-checked** = DOI metadata confirmed on 2026-12-10 with
`scripts/verify_doi.py` (the paper exists as cited), full text not yet read for any specific value - read it and
record the table/figure before using a number from it in the repo; **lead** = not yet checked.

## Device values already in awen (repo-verified; keys used in hardware_assumptions.yaml)

| Key | Citation | DOI | Supplies |
| --- | --- | --- | --- |
| hua2025 | Hua et al., Nature 640, 361 (2025) - PACE, 64x64, 16k+ components | 10.1038/s41586-025-08786-6 | system ENOB 7.61; 2.38 TOPS/W incl. lasers (4.21 excl.); laser up to 30 mW/channel; coupler ~1 dB; 1 GHz input, 10 MHz weight update; 8-bit weight DAC |
| xu2024 | Xu et al., Science 384, 202 (2024) - Taichi | 10.1126/science.adl1203 | 160 TOPS/W on-chip (excludes much of the system) |
| wang2018 | Wang et al., Nature 562, 101 (2018) - TFLN modulators | 10.1038/s41586-018-0551-y | V_pi 4.4/2.3/1.4 V (5/10/20 mm), 100 GHz, <0.5 dB, 30 dB ER |
| timurdogan2014 | Timurdogan et al., Nat Commun 5, 4008 (2014) | (in yaml) | microdisk modulator 3.65 fJ/transition, 0.91 fJ/bit |
| harris2014 | Harris et al., Optics Express 22(9), 10487 (2014) | 10.1364/OE.22.010487 | P_pi 24.77 mW, tau 2.69 us, IL 0.23 dB |
| demarinis2021 | De Marinis et al. (2021), 4x4 SOI MZI processor | (in yaml) | per-MZI extinction ratio 22.9/26.8/42.5 dB |
| chen2016 | Chen et al. (2016), Ge photodetector | (in yaml) | 67 GHz, dark current 2.4 nA, responsivity 0.74 A/W -> QE 0.592 (estimate) |
| diamantopoulos2021 | membrane III-V-on-Si DML | (in yaml) | 0.17 / 0.34 pJ/bit DC; WPE 6.44% |
| vaskasi2022 | III-V-on-Si DFB | (in yaml) | RIN < -150 dB/Hz to 6 GHz; linewidth 28/440 kHz |
| lagos2021, ramkaj2020 | ADCs | 10.23919/vlsicircuits52068.2021.9492354, 10.1109/jssc.2019.2960476 | 6.35 pJ (10 ENOB), 31.7 pJ (9.4 ENOB) |
| sedighi2012, palmers2010, kim2016 | DACs | 10.1017/s175907871200013x, 10.1109/tcsi.2010.2052491, 10.1109/tvlsi.2015.2412657 | 5.2, 16.9, 5.71 pJ/conversion |
| oconnor2017 | HBM2 access | (in yaml) | 3.97 pJ/bit |
| zortman2012 | microdisk heater | (in yaml) | 7 uW/GHz; 180 fJ/bit estimate |
| sun2016 | microring tuner logic, JSSC 2016 | (in yaml) | 0.74 mW, 148 fJ/bit estimate |
| li2018 | PCIe Gen4 PHY, A-SSCC 2018 | (in yaml) | 7.5 pJ/bit |
| elmas2025 | Applied Optics 64(14) 3995 (2025) | 10.1364/AO.560370 | Brownian phase 0.25 / 0.15 rad/sqrt(s), input-fiber proxy |

The yaml's `sources:` block has every DOI; read it with
`gh api repos/marcpoliquin5/awen/contents/awen-spec/hardware_assumptions.yaml -q .content | base64 -d`.

## Directions list (repo-verified, `research/reference/agent-sourced.json`)
coherent MZI inference (10.1038/nphoton.2017.93), universal decomposition (10.1364/OPTICA.3.001460), diffractive
networks (10.1126/science.aat8084), PCM tensor cores (10.1038/s41586-020-03070-1), spiking photonic networks
(10.1038/s41586-019-1157-8), EO nonlinearity (10.1109/JSTQE.2019.2930455), in situ backprop
(10.1364/OPTICA.5.000864), photoelectric multiplication (10.1103/PhysRevX.9.021032), single-chip DNN
(10.1038/s41566-024-01567-z), reservoir computing (10.1038/ncomms4541), time-wavelength convolution
(10.1038/s41586-020-03063-0), sub-photon MAC (10.1038/s41467-021-27774-8), boson sampling
(10.1126/science.abe8770), inverse design (10.1038/s41566-018-0246-9), physics-aware training
(10.1038/s41586-021-04223-6).

## Crossref-checked 2026-12-10 (metadata only)

| Citation | DOI | Use |
| --- | --- | --- |
| Hamerly et al., PRX 9, 021032 (2019) | 10.1103/PhysRevX.9.021032 | SQL energy per MAC |
| Wang et al., Nat Commun 13, 123 (2022) | 10.1038/s41467-021-27774-8 | <1 photon per multiplication |
| Rios et al., Nat Photon 9, 725 (2015) | 10.1038/nphoton.2015.182 | non-volatile PCM photonic memory |
| Feldmann et al., Nature 589, 52 (2021) | 10.1038/s41586-020-03070-1 | PCM tensor core + WDM |
| Nahmias et al., IEEE JSTQE 26(1) (2020) | 10.1109/JSTQE.2019.2941485 | full photonic MAC energy breakdown |
| Miller, J. Lightwave Technol. 35(3), 346 (2017) | 10.1109/JLT.2017.2647779 | attojoule optoelectronics |
| McMahon, Nat Rev Phys 5, 717 (2023) | 10.1038/s42254-023-00645-5 | physics of optical computing; claim checklist |
| Shastri et al., Nat Photon 15, 102 (2021) | 10.1038/s41566-020-00754-y | photonics for AI review |
| Wetzstein et al., Nature 588, 39 (2020) | 10.1038/s41586-020-2973-6 | deep optics |
| Reck et al., PRL 73, 58 (1994) | 10.1103/PhysRevLett.73.58 | triangular mesh |
| Clements et al., Optica 3, 1460 (2016) | 10.1364/OPTICA.3.001460 | rectangular mesh |
| Bandyopadhyay et al., Nat Photon 18, 1335 (2024) | 10.1038/s41566-024-01567-z | single-chip DNN, forward-only training |
| Shen et al., Nat Photon 11, 441 (2017) | 10.1038/nphoton.2017.93 | reproduction target |
| Ashtiani et al., Nature 606, 501 (2022) | 10.1038/s41586-022-04714-0 | reproduction target (end-to-end on-chip) |
| Xu et al., Nature 589, 44 (2021) | 10.1038/s41586-020-03063-0 | reproduction target (11 TOPS conv) |
| Hughes et al., Optica 5, 864 (2018) | 10.1364/OPTICA.5.000864 | in situ backprop |
| Horowitz, ISSCC 2014, 10-14 | 10.1109/ISSCC.2014.6757323 | electronic energy table |
| Kopp & Lean, GRL 38 (2011) | 10.1029/2010GL045777 | solar constant 1360.8 W/m^2 |
| Ahmed et al., Nature 640, 368 (2025) | 10.1038/s41586-025-08854-x | "Universal photonic AI acceleration" (ResNet, BERT, Atari RL on photonic processor) |
| Fischbach & Walsh, Cell 187, 1828 (2024) | 10.1016/j.cell.2024.03.012 | problem choice and decision trees |
| Sandia, IEEE TNS 66, 801 (2019) | 10.1109/TNS.2019.2907582 | gamma effects on active Si photonics |
| Optics Express 34, 38083 (2026) | 10.1364/OE.606720 | radiation and space requirements for Si MZMs |

Books (no DOI check): Goodman, Introduction to Fourier Optics; Coldren, Corzine & Masanovic, Diode Lasers and
Photonic Integrated Circuits (2nd ed., 2012); Chrostowski & Hochberg, Silicon Photonics Design (2015); Saleh &
Teich, Fundamentals of Photonics; Agrawal, Fiber-Optic Communication Systems.

## Leads (unchecked or blocked)
- Chaboyer et al., Optics Express 25(26), 33056 (2017), doi:10.1364/OE.25.033056 - possible on-chip drift bound
  (abstract: no drift over >12 h, short-term < 6 mrad; no rate). Full text blocked by captcha so far.
- Murmann ADC survey (github.com/bmurmann/ADC-survey) - for ADC energy vs ENOB/rate trends.
- MLPerf Inference: Power results (mlcommons.org) - the electronic baseline for a crossover registration.
- DARPA PICASSO solicitation DARPA-PS-26-13 (SAM.gov) - program metrics not yet read.
- DARPA ML2P, DARPA-PS-25-32 (darpa.mil program page, proposers-day slides, Q&A) - energy-aware ML in joules.

## Rejected (do not reuse)
- Ceccarelli et al., JLT 37(17) 4275 (2019) and arXiv:2006.08707 - heater resistance stability only, no phase
  drift rate.
- PCIe PHY TX-only ~1.93 pJ/bit (rejected 2026-11-05 in awen as not the registered basis).
- Vendor TOPS/W or TDP figures as baselines.
