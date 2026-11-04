# Experiment plan

This plan fills every `\todo{}` in `main.tex` that needs a measurement.
It uses only the existing hardware: ESP32-WROOM-32 + MCP2515 nodes (IMM 0x32, KLE 0x42, CLM 0x52) and the sniffer node (0x72), on the 500 kbit/s bench bus.

All tests run on the **isolated bench bus only**. Never connect it to a real vehicle.

Do not edit `project/` in place. Copy the firmware and host code to a new folder (e.g. `testbed-v2/`) and change the copy.
Then the FYP code stays as the "before" version.

## General rules (all steps)

- **One clock.** Add a GPIO toggle at each stage: host-UART-in, TP.CM sent, last TP.DT sent, frame received, MAC checked, action taken.
  Capture all GPIOs on one logic analyser (8 channels is enough).
  Also capture CAN-H/CAN-L, or the MCP2515 INT pin, on the same analyser.
- **Host timing.** Use `time.perf_counter()`, not `time.time()`. Log raw samples, never only averages.
- **Repetitions.** At least 1000 messages per cell. Do 5 separate runs per cell, with a power cycle between runs. Randomise the order of cells.
- **Statistics.** Report median, 95th and 99th percentile, and a 95 % bootstrap CI of the median (10 000 resamples).
  Compare A′ and B per cell with the Mann–Whitney U test. Report effect size (median difference).
- **Record the setup.** Commit hash, `sdkconfig` (FreeRTOS tick rate!), ESP-IDF version, host OS, Python version, room temperature, cable length.
- **File names.** `results/<approach>_<size>B_<nodes>n_<load>pct_run<k>.csv`. One row per message. Columns: message id, all stage timestamps, accepted (0/1).

## Step 0 — Confirm the old data (1 day)

Fills: `\todo` on one-way vs round-trip, the 20-byte file, tick rate.

1. Check with the author how `complete_latency_test.py` was run: two ports (TX node, RX node) and **no** echo responder?
2. Re-run Approach A exactly as in the FYP for 10 and 20 data bytes (50 messages each). Check that both give 19 TP.DT packets and about 960 ms.
3. Read `CONFIG_FREERTOS_HZ` from the build. Explain the ~1.7 ms/packet residual over the 50 ms delay.

## Step 1 — Approach B on the ESP32 (1–2 weeks)

Fills: head-to-head figure, Approach B numbers.

1. On-target crypto: AES-128-CMAC using the ESP32 hardware AES through mbedTLS (`mbedtls_cipher_cmac`).
2. Frame layout (8 bytes): 4 B data ‖ 1 B truncated freshness (low 8 bits of a 64-bit counter) ‖ 3 B truncated MAC.
   MAC input: CAN ID ‖ data ‖ full 64-bit counter.
3. Receiver: rebuild the full counter. Accept only if the MAC is valid **and** counter > last accepted. Store the counter in NVS at shutdown, and resynchronise at start-up.
4. Use a fixed pre-shared test key for this step. (Key exchange comes in step 5.)
5. Unit-test against the RFC 4493 test vectors before any timing run.

## Step 2 — Approach A′: fair version of A (1 week)

Fills: `\todo` on A′.

1. Replace ECB with AES-128-GCM. 96-bit nonce = 32-bit node ID ‖ 64-bit counter. Never reuse a nonce under one key.
2. Send raw bytes over UART and BAM. Remove the hex encoding (halves the packets).
3. Keep JSON only if needed. Better: a fixed binary header (node, command, length).
4. Run two variants: crypto on the host (as in the FYP) and crypto on the ESP32. The difference is the PC-in-the-loop cost.

## Step 3 — Latency benchmark (1 week of runs)

Fills: main result figure and Table II extension.

| Factor | Levels |
|--------|--------|
| Approach | A (original), A′ host, A′ on-target, B on-target |
| Payload | B: 1, 2, 4 B. A/A′: 8, 16, 32, 64, 128, 256 B |
| Nodes active | 3 (main), 2 and 4 in step 4 |
| Bus load | 0 % (main), 30 %, 60 % in step 4 |

- Metric: end-to-end time from "command issued" GPIO to "action taken" GPIO on the receiver. Also report each stage.
- Expected (not a result): A/A′ ≈ 10 ms + ~50 ms × packets. B ≈ well under 1 frame time plus MAC time. Do not write numbers into the paper until they are measured.
- Plot: latency CDF per payload size, A′ vs B, log x-axis.

## Step 4 — Bus load and node count (3–4 days)

Fills: `\todo` on bus load and node count.

1. Use the sniffer node to generate background traffic at 30 % and 60 % load, using lower-priority IDs. Check the actual load with the logic analyser.
2. Run step 3 (main payload sizes only) with 2, 3 and 4 nodes.
   A fourth node may need one more ESP32 + MCP2515. Add it to the bill of materials.
3. Report: latency percentiles, bus utilisation, and lost messages.

## Step 5 — Authenticated group key exchange (1–2 weeks)

Fills: `\todo` on MITM acceptance; supports F1/F2 in the paper.

1. Fix the protocol first. Implement real BD round 2: X_i = (z_{i+1} / z_{i−1})^{x_i}. Check on the host that all nodes get the same key, and that the key is **not** the product of broadcast values.
2. Move to a modern group: X25519-based or a ≥2048-bit MODP group (RFC 3526). Do not use the 768-bit prime in `config.py`.
3. Add Katz–Yung-style authentication: each node has a long-term Ed25519 identity key, provisioned at build time. Each BD message is signed over (session nonce ‖ sender ‖ round ‖ value).
4. Derive per-purpose keys with HKDF (e.g. "cmac-unlock", "cmac-ignition"). Rotate by epoch.
5. Measure: key-exchange duration for 3 nodes (median of 100 runs). It runs off the hot path, so seconds are acceptable, but report it.
6. MITM test, on the bench bus only: the sniffer node runs as the test tool in the middle. It replaces the public values of one node with its own.
   - Plain BD: record whether the nodes accept the substituted values (expected: yes).
   - Authenticated BD: record whether they reject them (expected: yes, signature fails).
   - 100 runs each. Report acceptance counts.

## Step 6 — Forgery and replay acceptance (3 days)

Fills: `\todo` on attack resistance and on F4.

For each of A (original), A′ and B, on the bench bus:

1. **Forgery.** The test node sends 1000 command frames with random MAC/ciphertext bytes. Count how many the receiver accepts.
2. **Replay.** Record 100 valid command messages. Re-send each one later. Count acceptances.
   - For the original A, this confirms or refutes finding F4 (the counter is tracked but not enforced).
3. **Replay across key change.** Record, rotate the key, then replay. Count acceptances.
4. Report a table: approach × test → accepted / attempted.

## Step 7 — Transport-layer robustness (F5, F6) (3–4 days)

Fills: `\todo` on TX blackout and on heap exhaustion.
Purpose: measure the effect of the two code findings, then show that the fixes remove it.

**F5: transmit blackout from one TP.CM_BAM.**
1. The victim node sends a short frame every 10 ms (a known heartbeat).
2. The test node sends **one** TP.CM_BAM with a declared packet count, and no TP.DT after it.
3. Measure on the logic analyser: time from the forged frame to the next victim heartbeat on the bus. Also count heartbeats dropped by the victim's queue.
4. Declared packet counts: 1, 10, 100, 254. 30 repetitions each.
5. Compare with the code's formula (200 × k + 500 ms) and with the 1 s stale-session cleanup. Report which timer fires first.
6. Repeat with the fix (no local bus-busy flag for other nodes' sessions). Expected: no blackout.

**F6: reassembly memory.**
1. Log `heap_caps_get_free_size(MALLOC_CAP_8BIT)` on the victim every 100 ms.
2. The test node sends a small, fixed number of TP.CM_BAM frames with large declared sizes, from different source addresses. Increase the number step by step (1, 2, 4, 8). Stop at the first sign of heap failure or reset.
3. Record: free heap after each step, and whether the node resets.
4. Repeat with the fix (size ≤ 1785, packet count = ceil(size/7), at most N sessions per source and in total). Expected: heap stays flat.

## Step 8 — Clean-up for the artefact (2 days)

Fills: `\todo` on artefact URL; F7.

1. Delete the `key_exchange_*.db` files from the public artefact. They hold private exponents and derived keys.
2. Remove every print of keys, private exponents and shared secrets.
3. Add a README with the wiring, the bill of materials (with dated prices), and how to reproduce Table II.
4. Tag the release. Put the tag in the paper.

## Rough timeline

| Week | Steps |
|------|-------|
| 1 | 0, start 1 |
| 2–3 | 1, 2 |
| 4 | 3 |
| 5 | 4, 6 |
| 6–7 | 5 |
| 8 | 7, 8, update paper |

About 8 weeks of part-time work. That fits before an April–May 2027 MERCon deadline.
