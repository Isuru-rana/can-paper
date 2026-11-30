# CAN-ENC — IEEE conference paper

**Title:** End-to-End Latency Decomposition of Encrypted J1939 Broadcast
Messaging for In-Vehicle CAN Anti-Theft Systems

Source for the paper built from the `Isuru-rana/can-enc` repository.

## Build
```
pdflatex main
bibtex   main
pdflatex main
pdflatex main
```
IEEEtran.cls / IEEEtran.bst are bundled, so no system TeX class install is needed.

## Files
- `main.tex`          — paper source (IEEEtran, conference mode, 5 pages, publish-ready)
- `references.bib`    — 21 references (3 added in revision: Tindell 2023, ISO 15765-2, ESP32 TRM)
- `main.pdf`          — compiled paper
- `IEEEtran.cls/.bst` — bundled IEEE class V1.8b (2015) and bib style 1.14
- `figures/*.png`     — figures (testbed, pipeline, latency-vs-packets, breakdown)
- `figures/complete_latency_*.csv` — the measured latency data used for the plots/table
- `mkfig_*.py`        — scripts that regenerate every figure from the CSVs

## Data provenance
All quantitative claims come from the latency CSVs in the can-enc repo
(`host/*/test_scripts/results/`), 50 messages per payload size on an idle bus.
Latency is one-way end-to-end (sending host to receiving host, one host clock), even
though the CSV column is named `round_trip_latency_ms`: `complete_latency_test.py` writes
to the TX node's port and times arrival on the RX node's port, with no echo.
The latency-vs-packet fit is L(N)=51.7N-24.2 ms, R^2>0.9999 (residuals within +/-2 ms; through-origin slope 51.2 ms); the 50 ms slope is the
firmware's inter-packet `vTaskDelay(50 ms)` in the J1939 BAM sender.
Crypto/processing times mostly read 0 (below the ~0.5-1 ms host timer resolution), so the
paper treats them as an upper bound of about 1 ms, not as measured means.
CAN wire time is computed (one-way, worst-case 0.32 ms per bit-stuffed extended frame at 500 kbit/s) and labelled as such.

Author block: E. I. M. Ranaweera (shown). For double-blind submission set `\anonymoustrue` near the top of main.tex.
