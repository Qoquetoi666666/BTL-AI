# Face PAD evaluation report

**COMPLETED — PILOT_VALIDATION_NOT_OFFICIAL**

Run `pad_pilot_20261104T005607_7abe7672`; phase `pilot`; planned IDs attempted 20/20; all retained attempts 22 (retries 2).

COMPLETED means every planned ID was attempted, including errors. It is not an accuracy pass.
Pilot/validation metrics are not official test results. All-attempt metrics below include retained retries; planned-only metrics are also in metrics.json.

Operator-labelled real trial data; procedural compliance still requires review.

## Classifier and operational metrics

One unit is one presentation trial. Rates are percentages; N/A means unavailable denominator.
UNKNOWN/NO_FACE/ERROR are non-responses, excluded from binary APCER/BPCER and shown separately.
Sticky ever_accepted_live is passive-classifier acceptance only; authorization and active challenge are not measured.

| Metric | Percent | Numerator / denominator |
|---|---:|---|
| apcer_print_percent | 0.0000 | 0 / 2 |
| apcer_phone_photo_percent | 0.0000 | 0 / 4 |
| apcer_replay_video_percent | 0.0000 | 0 / 3 |
| bpcer_percent | 0.0000 | 0 / 3 |
| apcer_worst_percent | 0.0000 | derived; see policies |
| apcer_mean_3_percent | 0.0000 | derived; see policies |
| acer_report_percent | 0.0000 | derived; see policies |
| attack_accept_rate_percent | 0.0000 | 0 / 16 |
| bona_fide_denial_rate_percent | 33.3333 | 2 / 6 |
| apnrr_percent | 43.7500 | 7 / 16 |
| bpnrr_percent | 50.0000 | 3 / 6 |
| precision_spoof_percent | 100.0000 | 9 / 9 |
| recall_spoof_percent | 100.0000 | 9 / 9 |
| f1_spoof_percent | 100.0000 | 18 / 18 |
| accuracy_binary_percent | 100.0000 | 12 / 12 |

## Binary confusion (positive = SPOOF)

| Actual / final | SPOOF | LIVE |
|---|---:|---:|
| SPOOF | 9 | 0 |
| LIVE | 0 | 3 |

Binary trials: 12; excluded non-responses: 10.

## Timing

Aggregate FPS_processed: 20.1430; 3377 frames / 167.651021 actual seconds; 1 attempts without known positive duration.

| Measurement (ms) | Samples | Mean | p50 | p95 | p99 |
|---|---:|---:|---:|---:|---:|
| inference_ms | 1917 | 2.6286 | 2.4984 | 3.2452 | 4.0172 |
| pipeline_ms | 3377 | 24.2479 | 24.1096 | 29.4228 | 33.7794 |
| decision_window_ms | 21 | 7983.3819 | 8025.0819 | 8045.7523 | N/A |

Warmup/countdown excluded by runner; pipeline excludes acquisition/UI/I/O; aggregate FPS includes measured acquisition/UI/I/O
Linear interpolation; p95 requires >=20 samples; p99 requires >=100; no FPS-to-latency conversion

PAD inference samples require a PAD score; quality/context skips are not zero-millisecond inference.
Frame/trial decision consistency is checked only when frames_processed declares complete generated-frame coverage; legacy minimal rows cannot establish that coverage.
decision_window_ms is the measured trial decision window, not single-inference latency.

Actual camera metadata available for 22 attempts; see camera_observations in metrics.json for requested/driver-reported settings, warnings and observed frame sizes.

## Provenance

Decision policy: `last_frame_v1`.
Commit: `f4840f0f0be7752d55944ede22a59d3b3cf344e3`.
Fingerprint SHA256: `5a6c54770125b6c5647386c2177505e166c55c0eef8456c2ee08fdc2053b0b5a`.
Manifest SHA256: `6e7b855c72fac2bb762f55a16a1a07e92b82f77163e74b1df3601b0f19205563`.
Config/model/source hashes, effective parameters and environment are preserved in metrics.json and config.json.

- face_detector: SHA256 `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`.
- pad: SHA256 `b32929adc2d9c34b9486f8c4c7bc97c1b69bc0ea9befefc380e4faae4e463907`.

## Limits

P01 only; repeated presentations are correlated and do not establish cross-person generalization.
No independent accuracy, hardware, motor authorization or course-grade claim follows from this report.
No raw images are included. Charts use measured metadata only; missing data does not become a zero-percent plot.
Plot status: `GENERATED`.

![confusion_matrix.png](confusion_matrix.png)

![error_rates.png](error_rates.png)

![latency.png](latency.png)
