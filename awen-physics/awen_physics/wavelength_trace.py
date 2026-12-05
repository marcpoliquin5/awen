"""Bounded interpolation of timestamped wavelength calibration traces."""
from bisect import bisect_left
from dataclasses import dataclass
from hashlib import sha256
import json
from math import isfinite


@dataclass(frozen=True)
class WavelengthTrace:
    """Elapsed seconds and positive vacuum wavelengths in nanometres.

    Measured knots are replay inputs, not evidence of acquisition by AWEN.
    """

    samples_s_nm: tuple[tuple[float, float], ...]
    maximum_gap_s: float

    def __post_init__(self):
        knots = tuple((float(t), float(w)) for t, w in self.samples_s_nm)
        gap = float(self.maximum_gap_s)
        if len(knots) < 2 or not isfinite(gap) or gap <= 0:
            raise ValueError("need at least two samples and a positive maximum gap")
        if not all(isfinite(t) and t >= 0 and isfinite(w) and w > 0 for t, w in knots):
            raise ValueError("invalid calibration trace")
        if any(a[0] >= b[0] for a, b in zip(knots, knots[1:])):
            raise ValueError("timestamps must strictly increase")
        object.__setattr__(self, "samples_s_nm", knots)
        object.__setattr__(self, "maximum_gap_s", gap)

    def sha256(self) -> str:
        """Deterministic trace identity, including allowed gap and units."""
        payload = ("awen.wavelength-trace.v1:s,nm", self.samples_s_nm, self.maximum_gap_s)
        return sha256(json.dumps(payload, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

    def at_nm(self, seconds: float) -> float:
        if not isfinite(seconds) or seconds < self.samples_s_nm[0][0] or seconds > self.samples_s_nm[-1][0]:
            raise ValueError("outside calibrated trace support")
        i = bisect_left(self.samples_s_nm, seconds, key=lambda sample: sample[0])
        t1, w1 = self.samples_s_nm[i]
        if seconds == t1:
            return w1
        t0, w0 = self.samples_s_nm[i-1]
        if t1 - t0 > self.maximum_gap_s:
            raise ValueError("calibration gap exceeds allowed support")
        return w0 + (seconds - t0) / (t1 - t0) * (w1 - w0)
