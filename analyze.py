#!/usr/bin/env python3
"""Read results/cpu<P>_thr<T>.txt, write results.csv (medians, speedup) and elapsed_vs_threads.png."""
import csv, os, re, statistics, sys

VCPUS, THREADS = [1, 2, 4], [1, 2, 4, 8]
FIELDS = ["elapsed_s", "cpu_s", "voluntary_switches", "involuntary_switches"]

def parse(path):
    runs, cur = [], {}
    for line in open(path):
        m = re.match(r"(\w+)=(\S+)", line.strip())
        if not m: continue
        k, v = m.groups()
        if k == "matrix_size" and cur:
            runs.append(cur); cur = {}
        cur[k] = v
    if cur: runs.append(cur)
    return runs

rows, data = [], {}
checksums = set()
for p in VCPUS:
    for t in THREADS:
        f = f"results/cpu{p}_thr{t}.txt"
        if not os.path.exists(f):
            print(f"missing {f}", file=sys.stderr); continue
        runs = parse(f)
        med = {k: statistics.median(float(r[k]) for r in runs) for k in FIELDS}
        cs = {r["checksum"] for r in runs}; checksums |= cs
        data[(p, t)] = med
        el = [float(r["elapsed_s"]) for r in runs]
        rows.append([p, t, *[f"{x:.6f}" for x in el], f"{med['elapsed_s']:.6f}", f"{med['cpu_s']:.6f}",
                     int(med["voluntary_switches"]), int(med["involuntary_switches"]), None, "/".join(sorted(cs))])

for r in rows:
    base = data.get((r[0], 1))
    r[9] = f"{base['elapsed_s'] / data[(r[0], r[1])]['elapsed_s']:.2f}" if base else ""

with open("results.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["vcpus","threads","elapsed_s_run1","elapsed_s_run2","elapsed_s_run3","median_elapsed_s",
                "median_cpu_s","median_voluntary_switches","median_involuntary_switches","speedup","checksum"])
    w.writerows(rows)
print(open("results.csv").read())
print("Checksums seen:", checksums, "-> OK" if len(checksums) == 1 else "-> MISMATCH!")

try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
except ImportError:
    sys.exit("matplotlib not installed: sudo apt install python3-matplotlib")
fig, ax = plt.subplots(figsize=(6.5, 4.2))
for p in VCPUS:
    xs = [t for t in THREADS if (p, t) in data]
    if xs:
        ax.plot(xs, [data[(p, t)]["elapsed_s"] for t in xs], marker="o", label=f"{p} vCPU")
ax.set_xscale("log", base=2); ax.set_xticks(THREADS); ax.set_xticklabels(THREADS)
ax.set_xlabel("Number of computing threads"); ax.set_ylabel("Median elapsed time (s)")
ax.set_title("Matrix multiplication: elapsed time vs threads"); ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig("elapsed_vs_threads.png", dpi=150)
print("Saved elapsed_vs_threads.png")
