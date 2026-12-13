# Face PAD evaluation report

**PARTIAL — PILOT_VALIDATION_NOT_OFFICIAL**

Run `pad_pilot_20261210T150833_bdb9d10f`; phase `pilot`; planned IDs attempted 4/20; all retained attempts 4 (retries 0).

COMPLETED means every planned ID was attempted, including errors. It is not an accuracy pass.
Pilot/validation metrics are not official test results. All-attempt metrics below include retained retries; planned-only metrics are also in metrics.json.

Operator-labelled real trial data; procedural compliance still requires review.

## Classifier and operational metrics

One unit is one presentation trial. Rates are percentages; N/A means unavailable denominator.
UNKNOWN/NO_FACE/ERROR are non-responses, excluded from binary APCER/BPCER and shown separately.
Sticky ever_accepted_live is passive-classifier acceptance only; authorization and active challenge are not measured.

| Metric | Percent | Numerator / denominator |
|---|---:|---|
| apcer_print_percent | 0.0000 | 0 / 1 |
| apcer_phone_photo_percent | 0.0000 | 0 / 1 |
| apcer_replay_video_percent | 0.0000 | 0 / 1 |
| bpcer_percent | 0.0000 | 0 / 1 |
| apcer_worst_percent | 0.0000 | derived; see policies |
| apcer_mean_3_percent | 0.0000 | derived; see policies |
| acer_report_percent | 0.0000 | derived; see policies |
| attack_accept_rate_percent | 0.0000 | 0 / 3 |
| bona_fide_denial_rate_percent | 0.0000 | 0 / 1 |
| apnrr_percent | 0.0000 | 0 / 3 |
| bpnrr_percent | 0.0000 | 0 / 1 |
| precision_spoof_percent | 100.0000 | 3 / 3 |
| recall_spoof_percent | 100.0000 | 3 / 3 |
| f1_spoof_percent | 100.0000 | 6 / 6 |
| accuracy_binary_percent | 100.0000 | 4 / 4 |

## Binary confusion (positive = SPOOF)

| Actual / final | SPOOF | LIVE |
|---|---:|---:|
| SPOOF | 3 | 0 |
| LIVE | 0 | 1 |

Binary trials: 4; excluded non-responses: 0.

## Timing

Aggregate FPS_processed: 17.3127; 556 frames / 32.115152 actual seconds; 0 attempts without known positive duration.

| Measurement (ms) | Samples | Mean | p50 | p95 | p99 |
|---|---:|---:|---:|---:|---:|
| inference_ms | 451 | 3.0257 | 2.9042 | 3.6731 | 4.3849 |
| pipeline_ms | 556 | 26.2329 | 25.8721 | 30.7246 | 32.7610 |
| decision_ms | 556 | 0.4363 | 0.4586 | 0.5177 | 0.5994 |
| decision_window_ms | 4 | 8028.7881 | 8036.3450 | N/A | N/A |

Warmup/countdown excluded by runner; pipeline excludes acquisition/UI/I/O; aggregate FPS includes measured acquisition/UI/I/O; decision_ms is measured separately after detection/PAD and is excluded from pipeline_ms
Linear interpolation; p95 requires >=20 samples; p99 requires >=100; no FPS-to-latency conversion

PAD inference samples require a PAD score; quality/context skips are not zero-millisecond inference.
Frame/trial decision consistency is checked only when frames_processed declares complete generated-frame coverage; legacy minimal rows cannot establish that coverage.
decision_window_ms is the measured trial decision window, not single-inference latency.

Actual camera metadata available for 4 attempts; see camera_observations in metrics.json for requested/driver-reported settings, warnings and observed frame sizes.

## Provenance

Decision policy: `temporal_v2`.
Commit: `30b08099845b195fd84e10fe34ec4f8878a81c56`.
Fingerprint SHA256: `2a040826d9298eea5f33989ee21383c19ee8a3a255ff9c9dcdc9f3631402d1d3`.
Manifest SHA256: `8decf3fc8cb62894d44764cdfa417784ec3d65d20616f512d9b1559c67584940`.
Config/model/source hashes, effective parameters and environment are preserved in metrics.json and config.json.

- face_detector: SHA256 `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`.
- pad: SHA256 `b32929adc2d9c34b9486f8c4c7bc97c1b69bc0ea9befefc380e4faae4e463907`.

Optimization profile: `temporal_negative_latch`; effective policy `temporal_v2`.
Temporal decisions are reconstructed from recorded inputs/track epochs and the actual post-cleanup finish clock; raw PAD labels remain separate.
decision_ms measures the live decision call separately from inference/pipeline; CSV verification is not a new camera benchmark.

## Limits

Subjects: P01; repeated presentations are correlated and do not establish cross-person generalization.
No independent accuracy, hardware, motor authorization or course-grade claim follows from this report.
No raw images are included. Charts use measured metadata only; missing data does not become a zero-percent plot.
Plot status: `DISABLED`.
