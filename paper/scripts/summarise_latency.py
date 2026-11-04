"""Summarise the FYP latency CSVs (Approach A) and draw Fig. latency.

Reads only existing files in project/. Writes:
  paper/figures/latency_vs_packets.pdf
  paper/figures/latency_table.tex
Packet counts come from the frame-budget model in the paper (Sec. IV):
JSON envelope -> PKCS#7 pad to 16 B -> ASCII-hex (x2) -> ceil(bytes/7) TP.DT.
"""
import json, math, os, random, statistics as st
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "project/deliverable/Application Layer Programs/CLM/Test scripts/results")
OUT = os.path.join(ROOT, "paper/figures")

def bus_bytes(d_len, nonce=1):
    j = json.dumps({"n": "TEST", "c": "t", "d": "X" * d_len, "t": nonce})
    padded = (len(j) // 16 + 1) * 16
    return len(j), padded, 2 * padded

def boot_ci_median(x, n=10000, seed=1):
    r = random.Random(seed); m = []
    for _ in range(n):
        m.append(st.median(r.choices(x, k=len(x))))
    m.sort(); return m[int(0.025 * n)], m[int(0.975 * n)]

rows = []
for s in [10, 50, 150, 200]:
    x = list(pd.read_csv(os.path.join(RES, f"{s}_bytes.csv")).round_trip_latency_ms)
    jl, pl, bb = bus_bytes(s)
    k = math.ceil(bb / 7)
    lo, hi = boot_ci_median(x)
    rows.append(dict(size=s, json=jl, padded=pl, bus=bb, packets=k, n=len(x),
                     median=st.median(x), lo=lo, hi=hi, mean=st.mean(x),
                     sd=st.stdev(x), mn=min(x), mx=max(x), model=10 + 50 * k))

# least-squares fit: median latency vs packets
xs = [r["packets"] for r in rows]; ys = [r["median"] for r in rows]
mx, my = st.mean(xs), st.mean(ys)
b = sum((a - mx) * (c - my) for a, c in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
a0 = my - b * mx
ss_res = sum((c - (a0 + b * a)) ** 2 for a, c in zip(xs, ys)); ss_tot = sum((c - my) ** 2 for c in ys)
print(f"fit: latency = {a0:.1f} + {b:.2f} * packets  (R^2 = {1-ss_res/ss_tot:.5f})")

# wire time for one extended 8-byte frame at 500 kbit/s (131 bits nominal, ~156 worst-case stuffing)
for r in rows:
    r["wire"] = (r["packets"] + 1) * 131 / 500.0  # ms, nominal
    print(r)

with open(os.path.join(OUT, "latency_table.tex"), "w") as f:
    f.write("\\begin{tabular}{@{}cccccccc@{}}\n\\toprule\n"
            "Data field (B) & JSON (B) & Bus bytes & TP.DT packets $k$ & Median [95\\% CI] (ms) & "
            "SD (ms) & Model (ms) & Wire time (ms) \\\\\n\\midrule\n")
    for r in rows:
        f.write(f"{r['size']} & {r['json']} & {r['bus']} & {r['packets']} & "
                f"{r['median']:.1f} [{r['lo']:.1f}, {r['hi']:.1f}] & {r['sd']:.1f} & "
                f"{r['model']} & {r['wire']:.1f} \\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n")
with open(os.path.join(OUT, "fit.tex"), "w") as f:
    f.write(f"\\newcommand{{\\fitslope}}{{{b:.1f}}}\n\\newcommand{{\\fitintercept}}{{{a0:.0f}}}\n"
            f"\\newcommand{{\\fitrsq}}{{{1-ss_res/ss_tot:.4f}}}\n")

plt.rcParams.update({"font.size": 8, "font.family": "serif"})
fig, ax = plt.subplots(figsize=(3.4, 2.3))
for s in [10, 50, 150, 200]:
    x = list(pd.read_csv(os.path.join(RES, f"{s}_bytes.csv")).round_trip_latency_ms)
    k = [r["packets"] for r in rows if r["size"] == s][0]
    ax.scatter([k] * len(x), x, s=6, alpha=0.4, color="#1f4e79")
kk = range(0, 80)
ax.plot(kk, [10 + 50 * k for k in kk], "--", lw=0.8, color="#b04a00", label="model: 10 ms + 50 ms/packet")
ax.plot(kk, [(k + 1) * 131 / 500.0 for k in kk], ":", lw=1.0, color="#2e7d32", label="CAN wire time at 500 kbit/s")
for r in rows:
    ax.annotate(f"{r['size']} B", (r["packets"], r["median"]), textcoords="offset points", xytext=(-22, 4))
ax.set_xlabel("TP.DT packets per message"); ax.set_ylabel("Latency (ms)")
ax.set_xlim(0, 80); ax.set_ylim(0, 4200); ax.legend(frameon=False, loc="center right")
ax.grid(alpha=0.3, lw=0.4)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "latency_vs_packets.pdf"))
