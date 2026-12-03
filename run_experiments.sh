#!/usr/bin/env bash
# Usage: ./run_experiments.sh [N]
# Run once per VM configuration (after setting 1, 2 or 4 vCPUs and rebooting).
# Produces results/cpu<P>_thr<T>.txt with 3 runs each (P = nproc).
set -euo pipefail
N=${1:-1536}
P=$(nproc)
mkdir -p results
make -s
echo "vCPUs detected: $P, matrix size: $N"
lscpu > "results/lscpu_cpu${P}.txt"
for T in 1 2 4 8; do
    echo "== $P vCPU, $T thread(s)"
    for r in 1 2 3; do ./matmul "$N" "$T"; done | tee "results/cpu${P}_thr${T}.txt"
done
