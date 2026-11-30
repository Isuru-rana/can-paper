import csv, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":8,"font.family":"serif","axes.linewidth":0.8,
  "xtick.direction":"in","ytick.direction":"in"})
sizes=[10,50,150,200]
bus={10:128,50:192,150:384,200:512}
pkts={10:19,50:28,150:55,200:74}
med={};mean={};sd={};enc={};proc={};allv={}
for s in sizes:
    lat=[];e=[];p=[]
    for r in csv.DictReader(open(f"figures/complete_latency_{s}_bytes.csv")):
        lat.append(float(r['round_trip_latency_ms']));e.append(float(r['encryption_time_ms']));p.append(float(r['processing_time_ms']))
    allv[s]=np.array(lat)
    med[s]=np.median(lat);mean[s]=np.mean(lat);sd[s]=np.std(lat);enc[s]=np.mean(e);proc[s]=np.mean(p)

# FIG A: latency vs TP.DT packet count with linear fit
P=np.array([pkts[s] for s in sizes]);M=np.array([med[s] for s in sizes])
a,b=np.polyfit(P,M,1)
xs=np.linspace(P.min()-3,P.max()+5,50)
fig,ax=plt.subplots(figsize=(3.4,2.5))
ax.plot(xs,a*xs+b,'-',color='0.4',lw=1.0,zorder=1,label=f"fit: {a:.1f}·$N$ − {abs(b):.0f} ms")
ax.errorbar(P,M,yerr=[sd[s] for s in sizes],fmt='o',ms=5,mfc='white',mec='black',
            ecolor='black',capsize=2.5,lw=0.8,zorder=3,label="measured median")
for s in sizes:
    ax.annotate(f"{s} B",(pkts[s],med[s]),textcoords="offset points",xytext=(6,-9),fontsize=7)
ax.set_xlabel("TP.DT packets per message, $N$")
ax.set_ylabel("End-to-end latency (ms)")
ax.legend(frameon=False,loc="upper left",fontsize=7.5)
ax.grid(True,ls=':',lw=0.5,alpha=0.6)
fig.tight_layout(pad=0.3);fig.savefig("figures/fig_latency_packets.png",dpi=300);plt.close(fig)

# FIG B (latency breakdown) is produced by mkfig_break.py
frame_ms=0.30
print("fit slope=%.2f intercept=%.2f"%(a,b))
for s in sizes:
    print(f"{s}B med={med[s]:.1f} sd={sd[s]:.2f} enc={enc[s]:.3f} proc={proc[s]:.3f} wire_est={(pkts[s]+1)*frame_ms:.1f} transport={med[s]-(pkts[s]+1)*frame_ms:.1f}")
print("crypto+proc as % of total:")
for s in sizes: print(f"  {s}B: {100*(enc[s]+proc[s])/med[s]:.4f}%")
