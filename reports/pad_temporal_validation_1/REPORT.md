# Face PAD evaluation report

**PARTIAL — PILOT_VALIDATION_NOT_OFFICIAL**

Run `pad_pilot_20261104T051328_61b1ed77`; phase `pilot`; planned IDs attempted 1/20; all retained attempts 1 (retries 0).

COMPLETED means every planned ID was attempted, including errors. It is not an accuracy pass.
Pilot/validation metrics are not official test results. All-attempt metrics below include retained retries; planned-only metrics are also in metrics.json.

Operator-labelled real trial data; procedural compliance still requires review.

## Classifier and operational metrics

One unit is one presentation trial. Rates are percentages; N/A means unavailable denominator.
UNKNOWN/NO_FACE/ERROR are non-responses, excluded from binary APCER/BPCER and shown separately.
Sticky ever_accepted_live is passive-classifier acceptance only; authorization and active challenge are not measured.

| Metric | Percent | Numerator / denominator |
|---|---:|---|
| apcer_print_percent | N/A | 0 / 0 |
| apcer_phone_photo_percent | N/A | 0 / 0 |
| apcer_replay_video_percent | N/A | 0 / 0 |
| bpcer_percent | N/A | 0 / 0 |
| apcer_worst_percent | N/A | derived; see policies |
| apcer_mean_3_percent | N/A | derived; see policies |
| acer_report_percent | N/A | derived; see policies |
| attack_accept_rate_percent | N/A | 0 / 0 |
| bona_fide_denial_rate_percent | 100.0000 | 1 / 1 |
| apnrr_percent | N/A | 0 / 0 |
| bpnrr_percent | 100.0000 | 1 / 1 |
| precision_spoof_percent | N/A | 0 / 0 |
| recall_spoof_percent | N/A | 0 / 0 |
| f1_spoof_percent | N/A | 0 / 0 |
| accuracy_binary_percent | N/A | 0 / 0 |

## Binary confusion (positive = SPOOF)

| Actual / final | SPOOF | LIVE |
|---|---:|---:|
| SPOOF | 0 | 0 |
| LIVE | 0 | 0 |

Binary trials: 0; excluded non-responses: 1.

## Timing

Aggregate FPS_processed: 17.7858; 143 frames / 8.040122 actual seconds; 0 attempts without known positive duration.

| Measurement (ms) | Samples | Mean | p50 | p95 | p99 |
|---|---:|---:|---:|---:|---:|
| inference_ms | 143 | 2.9865 | 2.8328 | 3.7451 | 5.0603 |
| pipeline_ms | 143 | 26.4591 | 25.7828 | 32.2082 | 35.3712 |
| decision_ms | 143 | 0.4404 | 0.4440 | 0.5002 | 0.5328 |
| decision_window_ms | 1 | 8040.1222 | 8040.1222 | N/A | N/A |

Warmup/countdown excluded by runner; pipeline excludes acquisition/UI/I/O; aggregate FPS includes measured acquisition/UI/I/O; decision_ms is measured separately after detection/PAD and is excluded from pipeline_ms
Linear interpolation; p95 requires >=20 samples; p99 requires >=100; no FPS-to-latency conversion

PAD inference samples require a PAD score; quality/context skips are not zero-millisecond inference.
Frame/trial decision consistency is checked only when frames_processed declares complete generated-frame coverage; legacy minimal rows cannot establish that coverage.
decision_window_ms is the measured trial decision window, not single-inference latency.

Actual camera metadata available for 1 attempts; see camera_observations in metrics.json for requested/driver-reported settings, warnings and observed frame sizes.

## Provenance

Decision policy: `temporal_v2`.
Commit: `90fac9bbe4c7888099c4cfae44feeb45d7aba011`.
Fingerprint SHA256: `78e8ed652467e1da914007e3b7d4ab2616e688c7691147dd8cf3e3507f7158d0`.
Manifest SHA256: `6bf9928bcd3f246351376f5c30372599d12ac6db120c233e6a716db48003b588`.
Config/model/source hashes, effective parameters and environment are preserved in metrics.json and config.json.

- face_detector: SHA256 `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`.
- pad: SHA256 `b32929adc2d9c34b9486f8c4c7bc97c1b69bc0ea9befefc380e4faae4e463907`.

Optimization profile: `temporal_negative_latch`; effective policy `temporal_v2`.
Temporal decisions are reconstructed from recorded inputs/track epochs and the actual post-cleanup finish clock; raw PAD labels remain separate.
decision_ms measures the live decision call separately from inference/pipeline; CSV verification is not a new camera benchmark.

## Limits

P01 only; repeated presentations are correlated and do not establish cross-person generalization.
No independent accuracy, hardware, motor authorization or course-grade claim follows from this report.
No raw images are included. Charts use measured metadata only; missing data does not become a zero-percent plot.
Plot status: `DISABLED`.
