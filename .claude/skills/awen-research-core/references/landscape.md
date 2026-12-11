# Landscape: field state, programs, space, funding (2026-12-10)

Confidence labels: **paper** (peer-reviewed, Crossref-checked), **official** (agency page), **press** (secondary
reporting, verify on the primary source before relying on it), **claim** (company statement).

## Where integrated photonic AI stands

- **Hybrid systems won the first round.** Two Nature papers (April 2025): Hua et al. (Lightelligence PACE, 16k+
  photonic components co-packaged with CMOS, ENOB 7.61, 2.38 TOPS/W including lasers) and Ahmed et al.
  (Lightmatter, "Universal photonic AI acceleration", ResNet/BERT/Atari RL). Optics does the matrix products;
  electronics does memory, control, nonlinearity. [paper]
- On-chip efficiency headlines (Taichi 160 TOPS/W, Science 2024) exclude much of the system. [paper]
- 2026 papers keep reporting device-level fJ/op (e.g. a topological-modulator accelerator in Nature
  Communications, 268 fJ/OPS) - device metrics, not system energy. [press summary of paper; read before citing]
- The consistent gap: no peer-reviewed system-level energy win over a current digital accelerator at matched
  precision on a real model. This is the gap AWEN's accounting is built to measure honestly.

## DARPA context

- **PICASSO** (Microsystems Technology Office; PM reported as Dr. Anna Tauke-Pedretti): solicitation
  DARPA-PS-26-13; premise reported as photonic circuits failing to show system-level advantages because
  electronic components and O/E conversions in the signal path erase them; awards up to ~$35M each,
  proposals were due ~March 2026, start ~July 2026; four pillars reported: generalizability, interoperability,
  accessibility/reuse, technological sustainability; performers deliver designs into a government repository and
  maintain a reference system design. Raytheon (with Synopsys tools) announced a Phase 1 award 2026-11-03
  (OT HR0011269E214). [press] - Read the solicitation on SAM.gov for metrics before building a pitch on it.
- **VLPI** (Very Large-scale Photonic Integration) RFI DARPA-SN-25-88: large-format PICs. [press]
- **ML2P** (Mapping Machine Learning to Physics, DARPA-PS-25-32, posted 2025-09-23): energy-aware ML, efficiency
  measured in joules so results compare across hardware "from analog to photonic"; teams must capture energy over
  the whole ML pipeline, not only the model; deliverables are code, algorithms and documentation for power
  measurement and energy semantics; 24 months; a UMD team announced a $1.8M award (kickoff 2026-06-05).
  [official: darpa.mil/research/programs/mapping-machine-learning-physics] - this is the closest match to AWEN's
  term-by-term joule accounting; a performer team could use it.
- Why it matters to AWEN: PICASSO's stated problem is exactly AWEN's E-036/E-037 finding (conversions dominate).
  A compiler that minimizes domain crossings and a system cost model with honest envelopes are things a
  hardware performer team needs and rarely has. Partnering with a performer (subcontract, tool supplier) is a
  realistic entry; a prime bid is not, at this maturity.
- DARPA proposals are judged with the Heilmeier Catechism (official: darpa.mil/about/heilmeier-catechism).

## Space context

- Orbital AI compute is an active topic (arXiv 2024-2026: radiation-tolerance strategies, cost and network
  limits of space AI compute, compute-in-memory for thermally constrained platforms). [paper/preprint]
- Reported: Google irradiated a packaged TPU with a 67 MeV proton beam and judged shielded dose acceptable for a
  5-year sun-synchronous LEO mission; the trend is mitigation (ECC, detect-and-recover) over full hardening. [press]
- Silicon photonics radiation data is mostly gamma/TID: Ge photodiodes robust to ~1 Mrad, Si modulators more
  sensitive (Sandia, IEEE TNS 2019); 2026 Optics Express study on Si MZM space requirements. Proton/heavy-ion data
  on photonic compute parts is sparse - an opening for a measured contribution with a lab partner. [paper]
- Physics that decides it: radiator area (413 W/m^2 per face at 300 K) and array area (~350 W/m^2 sunlit) scale
  with system watts. A photonic core only helps in orbit if system J/MAC, including converters and hold power, is
  lower than a space-qualified electronic option.
- Maturity language: NASA TRL 1-9 (official). AWEN today is roughly TRL 2-3 for the hardware concept (analytical
  and simulation studies); its software is the deliverable that can mature without a fab.

## Adjacent approaches (competition for the same watts)

- Analog in-memory compute (e.g. EnCharge AI: "up to 20x less energy" [claim]; IBM PCM research; Mythic).
- Memristive crossbars (see understanding-ai `memristive-crossbars-in-memory-computing.md`).
- Optical interconnect first (co-packaged optics) may win before optical compute; AWEN's cost model covers
  host-link and memory energy, so it can say when moving data optically matters more than computing optically.

## Funding and partnership routes (verify current calls before acting)

- DARPA MTO programs (PICASSO, VLPI) - via a performer team or a future BAA/AI-exploration topic.
- SBIR/STTR (DoD, NASA, NSF): small-business R&D; NASA SBIR topics on in-space computing and photonics recur.
- NSF I-Corps: customer discovery training for turning research into a company.
- University photonics labs with fab access (MPW runs via AIM Photonics or foundry shuttles) for L3 data.
- Space compute startups and satellite operators as design partners (they feel the W/kg constraint).

