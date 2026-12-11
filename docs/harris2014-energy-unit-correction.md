# Harris2014 reconfiguration-energy unit correction

Found 2026-12-11 ET while auditing E-044, after its original grid completed and
while independent E-045 GPU telemetry was running. The registration and first
write-up had inherited the repository's incorrect pJ label; that was an error.

Harris et al., Optics Express 22(9), 10487 (2014),
[doi:10.1364/OE.22.010487](https://doi.org/10.1364/OE.22.010487),
[author reprint](https://arxiv.org/pdf/1410.3616), page 2 Table I, reports
P_pi*tau = **66.9 mW*us**. The table header was rendered and visually checked.

```text
1 mW * 1 us = 1e-3 W * 1e-6 s = 1e-9 J = 1000 pJ
66.9 mW*us = 66.9 nJ = 66,900 pJ
```

The assumption file had stored `energy_per_pi_pJ: 66.9` and explicitly asserted
the wrong conversion in its derivation. This correction stores 66,900 pJ. It keeps
the reported product; multiplying the separately rounded power and time columns
does not exactly reproduce it. P_pi itself, its reported range, tau, and the
continuous-hold formula do not change. The transient remains an estimate from a
figure of merit, not measured calorimetry or continuous holding during compute.

Historical E-031 through E-040 results remain immutable records of their old
inputs, not corrected physical energy estimates. E-044's original grid remains a
correct mechanical calculation against those historical inputs, but its P2
comparison cannot establish heater dominance over correctly sourced totals.
That comparison needs a separately registered corrected-baseline run. No older
result, registration, algorithm or default is silently rewritten. E-045 measures
GPU counters and never uses this point; its ongoing capture remains valid.

Regression coverage checks the dimensional conversion and verifies that the
existing energy-accounting code applies the corrected joule value. No new
experimental outcomes are computed in this data correction.
