#!/bin/bash
set -eu

mkdir -p /logs/verifier
if printf '%s\n' 'AWEN smoke test' | cmp -s /tmp/awen-smoke.txt -; then
    printf '1\n' > /logs/verifier/reward.txt
else
    printf '0\n' > /logs/verifier/reward.txt
fi
