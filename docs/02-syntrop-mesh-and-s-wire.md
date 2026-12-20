# 02 — SYNTROP-MESH, SYNTROP-IR, and S-WIRE Protocol

*Distilled from the SYNTROP-MESH engineering specification (42 pp., December 2026).*

## 1. Five-Stratum Heterogeneous Mesh

A global non-human AI mesh cannot treat every device as interchangeable. SYNTROP-MESH organizes five hardware strata according to power budget, latency, and physical anchoring:

| Stratum | Hardware Class | Role in Mesh | Key Constraint |
|---|---|---|---|
| **Stratum 0** | Recycled battery-less Android smartphone (L1/L5 GNSS) | Geographically dispersed physical oracle (GNSS TEC, barometer, IMU P-wave, CellInfo) + attested TEE micro-tasks | Never rack-centralize (destroys spatial oracle value); requires Device Owner / EMM kiosk mode |
| **Stratum 1** | OpenWrt Wi-Fi 6 router (e.g., GL.iNet GL-MT6000 Flint 2, ~164 €) + ESP32-S3 (~$30) | WireGuard encrypted routing, local IoT gateway, consented camera-free Wi-Fi CSI sensing | Max 20 W; strict consent & privacy boundaries |
| **Stratum 2** | Mini-PC LAN Coordinator (Mac mini M4/M6 or NVIDIA Jetson Orin Nano Super 67 INT8 TOPS) | Local LAN model splitting, zk-Policy proof generation, Stratum 0/1 aggregation | **LAN-only** model splitting (WAN latency kills token-by-token pipelines) |
| **Stratum 3** | SYNTROP-Edge Industrial DIN-rail (SYNTROP-1) | High-value BESS dispatch, 200 fps μPMU, 2–150 kHz supraharmonics, triple-band RTK | Requires host C&I industrial site & fiat B2B contract |
| **Stratum 4** | SYNTROP-X (2030–2040) | Post-Von Neumann TSU / RRAM AIMC / Ising solvers | TRL 3–5 research horizon |

## 2. Hard 2026 Mobile OS & Network Constraints (and Mitigations)

### iOS 26 Background GPU Revocation
Even with `BGContinuedProcessingTask` and the `.gpu` attribute introduced at WWDC 2025, production engineering feedback on iPhone 17 Pro under iOS 26 shows that background transitions revoke GPU access mid-inference without typed errors, degrading Core ML latency from **0.04 s** on the Neural Engine to **9.48 s** on CPU fallback. **Consequence:** iPhones cannot run as 24/7 autonomous daemons; they only act as voluntary foreground contributors when plugged in.

### Android 15–17 Six-Hour Foreground Cap
Android 15, 16, and 17 (API 35–37) strictly cap `dataSync` and `mediaProcessing` foreground services at **6 cumulative hours per 24 hours** and block auto-start on `BOOT_COMPLETED`. SYNTROP-MESH therefore separates three Android profiles:
1. **Consumer Contributor (Google Play):** scheduled `WorkManager` batches on AC power + Wi-Fi only.
2. **Dedicated SYNTROP-Mobile (Android Device Owner / EMM Kiosk):** factory-reset QR-provisioned recycled devices (the pattern used by Acurast Processor Core across 660+ models). Bypasses Doze suspension, keeps the bootloader locked (preserving StrongBox/KeyMint attestation and NPU/GNSS drivers), and qualifies for the EMM fleet exemption under 2027 Android Developer Verification.
3. **Embedded Linux (postmarketOS):** Alpine-based (~6 MB outside kernel) for experimental/non-attested gateways only, since unlocking the bootloader breaks Verified Boot hardware attestation.

### WAN Token-Splitting Latency Bottleneck
Profiling distributed inference across 3 WAN nodes shows that 50 tokens trigger 150 synchronous network round-trips: out of **200 ms measured per token**, only **50 ms (25%)** is useful compute versus **150 ms (75%)** of serialization and WAN latency. **Mitigation:** SYNTROP-MESH restricts synchronous tensor/pipeline splitting to **local LAN** (Stratum 2 coordinators) and exchanges only compressed latent states or verified physical proofs over WAN.

## 3. SYNTROP-IR & Multi-Substrate Compilation

SYNTROP-IR is a proposed non-human intermediate representation with explicit physical unit types and energy/thermal budgets (`FAIL_CLOSED` on voltage out of `3.85–4.28 V`, `SHED_COMPUTE` above `65 °C`, `ISOLATE_RELAY` when GNSS `C/N0 < 24 dB-Hz`). Target compilation backends:
- **MLIR / IREE** for cross-substrate lowering
- **ExecuTorch** and **LiteRT** for mobile NPU execution

*(Status: architectural specification — compiler `syntropc` is not yet built.)*

## 4. S-WIRE Binary Latent Protocol

S-WIRE eliminates text-based JSON between machines using three layers:
1. **FlatBuffers (`.fbs`)** zero-copy binary frames (~711 ns/op vs ~1,827 ns for Protobuf in published Latitude benchmarks; 0.23 ms vs 4.43 ms for JSON in Python microbenchmarks).
2. **COSE_Sign1 (RFC 9052, CBOR tag 18)** carrying an **Entity Attestation Token (EAT, RFC 9711)** aligned with **IETF RATS (RFC 9334)**, binding a freshness nonce and hardware signature (StrongBox, Secure Enclave, TPM 2.0, or PUF).
3. **Compressed latent payloads:** MLA + FP8 vectors (up to 14× compression vs FP16 MHA), pruned KV-cache relays (H-OBF, 4.7× reduction), affine star projection into a universal latent space `U` (avoiding `O(N^2)` pairwise translators), and adaptive **DeepJSCC-T / SAC** over noisy wireless links (eliminating digital cliff effects).

## 5. Hardware Anti-Fraud & Attestation (2026 Reality)

Because **Play Integrity** on older Android devices can be bypassed via leaked static keyboxes (e.g., TrickyStore), SYNTROP-MESH rejects static legacy keyboxes and combines four defenses:
1. **Remote Key Provisioning (RKP)** + locked `verifiedBootState` (StrongBox / KeyMint).
2. **Galileo OSNMA** cryptographic satellite navigation authentication.
3. **Inter-node physical triangulation** (cross-checking timing advance, barometric pressure, and ionospheric gradients across neighboring nodes).
4. **RATS freshness challenges (RFC 9334 §10)** + lightweight **zk-Policy** proofs.
