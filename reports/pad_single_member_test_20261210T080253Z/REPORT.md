# Face PAD evaluation report

**COMPLETED — OFFICIAL_TEST**

Run `pad_test_20261210T080254_5c124bd3`; phase `test`; planned IDs attempted 80/80; all retained attempts 80 (retries 0).

COMPLETED means every planned ID was attempted, including errors. It is not an accuracy pass.
Pilot/validation metrics are not official test results. All-attempt metrics below include retained retries; planned-only metrics are also in metrics.json.

Operator-labelled real trial data; procedural compliance still requires review.

## Classifier and operational metrics

One unit is one presentation trial. Rates are percentages; N/A means unavailable denominator.
UNKNOWN/NO_FACE/ERROR are non-responses, excluded from binary APCER/BPCER and shown separately.
Sticky ever_accepted_live is passive-classifier acceptance only; authorization and active challenge are not measured.

| Metric | Percent | Numerator / denominator |
|---|---:|---|
| apcer_print_percent | 0.0000 | 0 / 17 |
| apcer_phone_photo_percent | 0.0000 | 0 / 19 |
| apcer_replay_video_percent | 0.0000 | 0 / 19 |
| bpcer_percent | 0.0000 | 0 / 19 |
| apcer_worst_percent | 0.0000 | derived; see policies |
| apcer_mean_3_percent | 0.0000 | derived; see policies |
| acer_report_percent | 0.0000 | derived; see policies |
| attack_accept_rate_percent | 0.0000 | 0 / 60 |
| bona_fide_denial_rate_percent | 0.0000 | 0 / 20 |
| apnrr_percent | 8.3333 | 5 / 60 |
| bpnrr_percent | 5.0000 | 1 / 20 |
| precision_spoof_percent | 100.0000 | 55 / 55 |
| recall_spoof_percent | 100.0000 | 55 / 55 |
| f1_spoof_percent | 100.0000 | 110 / 110 |
| accuracy_binary_percent | 100.0000 | 74 / 74 |

## Binary confusion (positive = SPOOF)

| Actual / final | SPOOF | LIVE |
|---|---:|---:|
| SPOOF | 55 | 0 |
| LIVE | 0 | 19 |

Binary trials: 74; excluded non-responses: 6.

## Timing

Aggregate FPS_processed: 19.0997; 12267 frames / 642.260314 actual seconds; 0 attempts without known positive duration.

| Measurement (ms) | Samples | Mean | p50 | p95 | p99 |
|---|---:|---:|---:|---:|---:|
| inference_ms | 10248 | 3.2190 | 3.0231 | 4.4887 | 6.3366 |
| pipeline_ms | 12267 | 25.5259 | 24.9489 | 33.1298 | 46.4834 |
| decision_ms | 12267 | 0.4353 | 0.4446 | 0.5433 | 0.7266 |
| decision_window_ms | 80 | 8028.2539 | 8027.7094 | 8058.0668 | N/A |

Warmup/countdown excluded by runner; pipeline excludes acquisition/UI/I/O; aggregate FPS includes measured acquisition/UI/I/O; decision_ms is measured separately after detection/PAD and is excluded from pipeline_ms
Linear interpolation; p95 requires >=20 samples; p99 requires >=100; no FPS-to-latency conversion

PAD inference samples require a PAD score; quality/context skips are not zero-millisecond inference.
Frame/trial decision consistency is checked only when frames_processed declares complete generated-frame coverage; legacy minimal rows cannot establish that coverage.
decision_window_ms is the measured trial decision window, not single-inference latency.

Actual camera metadata available for 80 attempts; see camera_observations in metrics.json for requested/driver-reported settings, warnings and observed frame sizes.

## Provenance

Decision policy: `temporal_v2`.
Commit: `e856e18bb1790b4543ec62f9447ec39a605a5ef8`.
Fingerprint SHA256: `2e7925703b90236e68e11f0f329f896c77909133a6a1551df897713447eaa99a`.
Manifest SHA256: `022e4e17bedf4e9a9a1ab4ab9da82460f236d668255dc71946260320897515ed`.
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
