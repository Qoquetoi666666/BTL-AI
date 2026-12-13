# Face PAD evaluation report

**NOT_EVALUATED — PILOT_VALIDATION_NOT_OFFICIAL**

Run `pad_pilot_20261104T003632_6f4065a6`; phase `pilot`; planned IDs attempted 0/20; all retained attempts 0 (retries 0).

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
| bona_fide_denial_rate_percent | N/A | 0 / 0 |
| apnrr_percent | N/A | 0 / 0 |
| bpnrr_percent | N/A | 0 / 0 |
| precision_spoof_percent | N/A | 0 / 0 |
| recall_spoof_percent | N/A | 0 / 0 |
| f1_spoof_percent | N/A | 0 / 0 |
| accuracy_binary_percent | N/A | 0 / 0 |

## Binary confusion (positive = SPOOF)

| Actual / final | SPOOF | LIVE |
|---|---:|---:|
| SPOOF | 0 | 0 |
| LIVE | 0 | 0 |

Binary trials: 0; excluded non-responses: 0.

## Timing

Aggregate FPS_processed: N/A; 0 frames / 0.000000 actual seconds; 0 attempts without known positive duration.

| Measurement (ms) | Samples | Mean | p50 | p95 | p99 |
|---|---:|---:|---:|---:|---:|
| inference_ms | 0 | N/A | N/A | N/A | N/A |
| pipeline_ms | 0 | N/A | N/A | N/A | N/A |
| decision_window_ms | 0 | N/A | N/A | N/A | N/A |

Warmup/countdown excluded by runner; pipeline excludes acquisition/UI/I/O; aggregate FPS includes measured acquisition/UI/I/O
Linear interpolation; p95 requires >=20 samples; p99 requires >=100; no FPS-to-latency conversion

PAD inference samples require a PAD score; quality/context skips are not zero-millisecond inference.
Frame/trial decision consistency is checked only when frames_processed declares complete generated-frame coverage; legacy minimal rows cannot establish that coverage.
decision_window_ms is the measured trial decision window, not single-inference latency.

Actual camera metadata available for 0 attempts; see camera_observations in metrics.json for requested/driver-reported settings, warnings and observed frame sizes.

## Provenance

Decision policy: `last_frame_v1`.
Commit: `f4840f0f0be7752d55944ede22a59d3b3cf344e3`.
Fingerprint SHA256: `da821eba4357c3173a4103bf48d5fab404cf685844195dd7418d297ab974097b`.
Manifest SHA256: `1b570cebfa031f400cdd9b1ac8ac3bf10b6a6eaa1651f5bb258c25f12d2d3361`.
Config/model/source hashes, effective parameters and environment are preserved in metrics.json and config.json.

- face_detector: SHA256 `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`.
- pad: SHA256 `b32929adc2d9c34b9486f8c4c7bc97c1b69bc0ea9befefc380e4faae4e463907`.

## Limits

P01 only; repeated presentations are correlated and do not establish cross-person generalization.
No independent accuracy, hardware, motor authorization or course-grade claim follows from this report.
No raw images are included. Charts use measured metadata only; missing data does not become a zero-percent plot.
Plot status: `NOT_EVALUATED`.
