import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

# Figures are drawn at their printed size (IEEE column = 3.5 in), so 7 pt text prints at 7 pt.
plt.rcParams.update({"font.size": 7, "font.family": "serif", "mathtext.fontset": "dejavuserif"})


def rbox(ax, x, y, w, h, txt, fc, fs=6.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec="black", lw=0.6))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, linespacing=1.15)


# ---------- FIG 1: testbed architecture (single column) ----------
fig, ax = plt.subplots(figsize=(3.5, 2.05))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")

nodes = [  # host label, node label, role
    ("Host PC", "IMMO\n0x32", "Immobilizer\n(ignition LED)"),
    ("Host PC", "RKE\n0x42", "Remote keyless\nentry, alarm (GSM)"),
    ("Host PC", "BCM\n0x52", "Body control,\ncentral locking"),
    ("Logger PC", "MON\n0x72", "Bus monitor,\nattacker model"),
]
bw, gap = 2.0, 0.55
x0 = (10 - (4 * bw + 3 * gap)) / 2
bus_y = 1.55
for i, (host, node, role) in enumerate(nodes):
    x = x0 + i * (bw + gap)
    cx = x + bw / 2
    rbox(ax, x, 4.85, bw, 0.85, host, fc="0.94")
    ax.add_patch(FancyArrowPatch((cx, 4.83), (cx, 4.17), arrowstyle="<->", mutation_scale=5,
                                 lw=0.6, color="black", shrinkA=0, shrinkB=0))
    ax.text(cx + 0.12, 4.5, "UART", fontsize=5, va="center", ha="left", color="0.25")
    rbox(ax, x, 2.75, bw, 1.4, "ESP32 +\nMCP2515\n" + node, fc="0.82", fs=6.2)
    ax.plot([cx, cx], [2.73, bus_y + 0.09], color="black", lw=0.8)
    ax.text(cx, 0.95, role, ha="center", va="center", fontsize=5.2, color="0.2", linespacing=1.1)

# bus: two lines (CAN-H / CAN-L) with 120 ohm terminators at both ends
bx0, bx1 = 0.25, 9.75
ax.plot([bx0, bx1], [bus_y + 0.09, bus_y + 0.09], color="black", lw=1.1)
ax.plot([bx0, bx1], [bus_y - 0.09, bus_y - 0.09], color="black", lw=1.1)
for xx in (bx0, bx1):
    ax.add_patch(Rectangle((xx - 0.09, bus_y - 0.2), 0.18, 0.4, fc="white", ec="black", lw=0.6))
ax.text(bx0 + 0.05, bus_y + 0.38, r"120 $\Omega$", fontsize=4.8, ha="left", va="center")
ax.text(bx1 - 0.05, bus_y + 0.38, r"120 $\Omega$", fontsize=4.8, ha="right", va="center")
ax.text(5, 0.2, "Classic CAN bus, 500 kbit/s, twisted pair", ha="center", va="center", fontsize=6)
fig.subplots_adjust(0, 0, 1, 1)
fig.savefig("figures/fig_testbed.png", dpi=400)
plt.close(fig)

# ---------- FIG 2: message pipeline (single column) ----------
steps = [  # text, fill, stage
    ("Build JSON command {n, c, d, t}", "0.95", 0),
    ("AES-128 encrypt, hex encode", "0.95", 0),
    ("Send \"2,<hex>\\n\" over UART", "0.95", 0),
    ("J1939-21 BAM: TP.CM + $N$ TP.DT frames\n(50 ms gap between TP.DT frames)", "0.78", 1),
    ("Classic CAN frames, 8 data bytes, 500 kbit/s", "0.88", 2),
    ("Reassemble BAM session, send to host", "0.78", 3),
    ("Hex decode, AES decrypt,\ncounter check, act on command", "0.95", 4),
]
stages = ["Sender\nhost", "Sender\nESP32", "CAN\nbus", "Receiver\nESP32", "Receiver\nhost"]
h, g = 0.78, 0.32
n = len(steps)
H = n * h + (n - 1) * g
fig, ax = plt.subplots(figsize=(3.5, 3.3))
ax.set_xlim(0, 10)
ax.set_ylim(-0.1, H + 0.1)
ax.axis("off")
bx, bwid = 2.2, 7.6
ys = []
for k, (txt, fc, st) in enumerate(steps):
    y = H - (k + 1) * h - k * g
    ys.append(y)
    rbox(ax, bx, y, bwid, h, txt, fc=fc, fs=6.3)
    if k:
        ax.add_patch(FancyArrowPatch((bx + bwid / 2, y + h + g), (bx + bwid / 2, y + h),
                                     arrowstyle="-|>", mutation_scale=6, lw=0.6, color="black",
                                     shrinkA=0, shrinkB=0))
# stage brackets on the left
for st, name in enumerate(stages):
    ks = [k for k, s in enumerate(steps) if s[2] == st]
    top = ys[ks[0]] + h
    bot = ys[ks[-1]]
    xb = 1.95
    ax.plot([xb, xb - 0.12, xb - 0.12, xb], [top - 0.04, top - 0.04, bot + 0.04, bot + 0.04],
            color="0.35", lw=0.6)
    ax.text(xb - 0.25, (top + bot) / 2, name, ha="right", va="center", fontsize=5.6,
            color="0.2", linespacing=1.1)
fig.subplots_adjust(0, 0, 1, 1)
fig.savefig("figures/fig_pipeline.png", dpi=400)
plt.close(fig)
print("arch figures done")
