import csv, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":8,"font.family":"serif","xtick.direction":"in","ytick.direction":"in"})
sizes=[10,50,150,200]; pkts={10:19,50:28,150:55,200:74}
enc={};proc={};med={}
for s in sizes:
    e=[];p=[];l=[]
    for r in csv.DictReader(open(f"figures/complete_latency_{s}_bytes.csv")):
        e.append(float(r['encryption_time_ms']));p.append(float(r['processing_time_ms']));l.append(float(r['round_trip_latency_ms']))
    enc[s]=np.mean(e);proc[s]=np.mean(p);med[s]=np.median(l)
frame_ms=0.32  # worst case: bit-stuffed extended CAN frame, 8 data bytes, 160 bits at 500 kbit/s (0.262 ms unstuffed)
CRYPTO_BOUND_MS=1.0  # host timer resolution; most measured values read 0
comp={"residual: BAM pacing + UART + firmware":[],"CAN wire time (computed)":[],"host crypto + processing (upper bound)":[]}
for s in sizes:
    w=(pkts[s]+1)*frame_ms; c=CRYPTO_BOUND_MS; t=med[s]-w-c  # one-way: 1 TP.CM + N TP.DT frames
    comp["residual: BAM pacing + UART + firmware"].append(t);comp["CAN wire time (computed)"].append(w);comp["host crypto + processing (upper bound)"].append(c)
x=np.arange(len(sizes)); w=0.26
fig,ax=plt.subplots(figsize=(3.4,2.6))
styles=[("0.30",None),("0.62","//"),("0.85","..")]
for i,(k,v) in enumerate(comp.items()):
    ax.bar(x+(i-1)*w,v,w,color=styles[i][0],hatch=styles[i][1],edgecolor='0.3',lw=0.4,label=k)
ax.set_yscale('log'); ax.set_ylim(1e-1,1e5)
ax.set_xticks(x);ax.set_xticklabels([f"{s} B" for s in sizes])
ax.set_ylabel("Latency contribution (ms, log)")
ax.set_xlabel("Application payload size")
ax.legend(frameon=False,fontsize=6.0,loc="upper center",ncol=1,handlelength=1.4)
ax.grid(True,axis='y',ls=':',lw=0.5,alpha=0.6,which='both')
fig.tight_layout(pad=0.3);fig.savefig("figures/fig_latency_breakdown.png",dpi=300);plt.close(fig)
print("done")
