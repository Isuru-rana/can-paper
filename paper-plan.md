# Paper Plan — Combined Testbed + Measurement Study

**Status:** planned (not started). Reframes the BEng FYP (1136825) into an *honest, publishable* paper.
**Core pivot:** do NOT publish the "novel secure CAN protocol" (dead — ECB, unauthenticated BD, 1024-bit DH, all known/weaker than SecOC/CANcrypt). Publish the **engineering evidence**: a cheap open testbed + a measurement study turning the 950 ms failure into the finding.

---

## Working title

*A Low-Cost ESP32/J1939 Testbed for Automotive CAN Security: A Measurement Study on Why Transport-Layer Encryption Fails Where In-Frame Authentication Succeeds*

## Abstract (draft, ~210 words)

Controller Area Network (CAN) injection through externally accessible modules (e.g. headlight harnesses) has become a dominant vehicle-theft vector, motivating add-on security for the unauthenticated CAN bus. A common intuition is to *encrypt* CAN traffic. We show, by direct measurement on commodity hardware, that this intuition is misleading: confidentiality-first designs that tunnel encrypted payloads through multi-frame transport are infeasible for real-time automotive use, while lightweight in-frame *authentication* meets the actual anti-theft requirement at line rate.

We present an affordable, reproducible CAN-security testbed built from ESP32 microcontrollers, MCP2515 controllers, a custom J1939-21 (BAM/TP) stack, a sniffer/attacker node, and a GSM alerting path. On this rig we implement and compare two defenses: (A) AES-128 encryption carried over J1939-21 multi-frame transport, and (B) a SecOC-style truncated-MAC-plus-freshness scheme computed in-frame. We measure end-to-end latency, jitter, bus load, and resistance to replay, injection, and key-exchange man-in-the-middle attacks across payload sizes and node counts.

Approach A exhibits ~950 ms median latency dominated by mandated BAM inter-packet gaps; Approach B adds sub-millisecond overhead. We attribute the gap to transport choice, not to CAN limits, and conclude that anti-theft security on classic CAN is an authentication problem, with confidentiality practical only on CAN-FD. The testbed and tooling are released open-source.

**Keywords:** CAN bus security, J1939-21, AUTOSAR SecOC, message authentication, automotive cybersecurity, ESP32, embedded systems, measurement study, anti-theft.

---

## Section outline

1. **Introduction**
   - Motivation: CAN injection theft (headlight/OBD-II), unauthenticated CAN.
   - The misconception: "encrypt the bus." Confidentiality ≠ what theft needs.
   - Thesis: anti-theft is an *authentication + freshness* problem; encryption-first multi-frame designs are infeasible.
   - Contributions: (1) low-cost open testbed + custom J1939-21 stack; (2) head-to-head measurement of encrypted-transport vs in-frame-auth; (3) quantified breakdown of the latency cost + design lessons.

2. **Background & Related Work**
   - Classic CAN weaknesses (no auth/encryption/availability guarantees).
   - J1939-21 BAM/TP: how multi-frame works, mandated inter-packet timing (the bottleneck).
   - Threat landscape: injection/replay/MITM; real exploits (Jeep, headlight theft).
   - Existing defenses: AUTOSAR SecOC, CANcrypt, vatiCAN, LeiA, CANAuth — position our work as *measurement/comparison*, not new crypto.
   - Existing testbeds — gap: affordable + reproducible + transport-aware.

3. **Testbed Design**
   - Hardware: ESP32-WROOM + MCP2515 + TXS0108E level shifter; 3 emulated nodes (immobilizer/CLM/keyless), sniffer node, SIM900A alert path.
   - Custom J1939-21 stack on ESP-IDF/FreeRTOS (BAM, TP.CM, TP.DT, reassembly).
   - Attack tooling: replay, injection, MITM-on-key-exchange.
   - Reproducibility + open-source artifact.

4. **Two Defenses Implemented**
   - (A) Transport-layer encryption: AES-128 + JSON payload + J1939-21 multi-frame (the naive/original design). Note: ECB used originally; corrected to AES-CTR/GCM for fair comparison.
   - (B) In-frame authentication: AES-128-CMAC truncated (~24–32 bits) + freshness counter, SecOC-style; key exchange = authenticated BD (Katz–Yung) run *off* the hot path.
   - Frame-budget analysis: classic CAN (8 B) vs CAN-FD (64 B).

5. **Evaluation Methodology**
   - Metrics: end-to-end latency, jitter, bus utilization, throughput, attack detection/prevention rate.
   - Factors: payload size, node count, protected-vs-all-frames.
   - Statistics: n, median, CI, distribution (not single-run).

6. **Results**
   - Latency breakdown for A: BAM inter-packet gaps vs UART hop vs crypto compute.
   - A vs B head-to-head (the headline figure).
   - Bus load + scalability vs node count.
   - Attack resistance: replay, injection, key-exchange MITM (plain BD broken vs authenticated BD).

7. **Discussion / Lessons Learned**
   - BAM on the hot path is fatal; key exchange belongs off the hot path.
   - Encryption vs authentication for theft — pick auth.
   - Confidentiality needs CAN-FD; classic CAN can only afford in-frame MAC.
   - Selective protection of security-critical PGNs = bandwidth answer.

8. **Limitations & Future Work**
   - PC-in-the-loop crypto → move on-target (ESP32 HW-AES).
   - CAN-FD confidentiality (AES-GCM single frame).
   - Hardware-in-the-loop with a real ECU; larger node counts.
   - Full authenticated GKE evaluation.

9. **Conclusion**

**Artifact availability:** GitHub — testbed firmware, J1939-21 stack, attack tools, measurement scripts.

---

## What must be ADDED before submission (the executable gap list)

1. Build Approach B (in-frame truncated-MAC + freshness) baseline. *Mandatory — without it there's no comparison and the paper dies.*
2. Replace ECB with AES-CTR/GCM in Approach A for a fair fight.
3. Move crypto on-target (ESP32 HW-AES) OR keep PC-in-loop but measure/subtract its cost explicitly.
4. Proper benchmark harness: multiple payload sizes + node counts + repetitions + stats.
5. Latency decomposition instrumentation (timestamp each stage).
6. Authenticated-BD (Katz–Yung) implementation for the MITM experiment.
7. Clean + document + open-source the repo.

**Effort:** weeks (measurement + one baseline), not months. Mostly engineering/measurement, not invention.

## Target venues (honest tier)

- Student / undergraduate / regional IEEE conference.
- Embedded-systems or security-education workshop.
- Tools / demo track.
- Fallback: arXiv / technical report (citable, no gatekeeper, good for portfolio).
- NOT a flagship security conference.

## Hard "do not" list

- Do NOT frame as new cryptography / novel secure protocol.
- Do NOT claim "robust encrypted CAN."
- Do NOT publish unauthenticated BD or ECB as a contribution.
- Do NOT submit without Approach B baseline.

## Reference design (for Approach B / future protocol)

See full corrected threat model + crypto design in chat history (2026-06-14): Ed25519 identity → authenticated BD (Katz–Yung, X25519/≥2048) → HKDF key schedule with epochs → per-message AES-CMAC truncated + freshness → optional AES-CTR/GCM confidentiality on CAN-FD → IDS/GSM alert as detection layer.
