# Controlled-distance PAD diagnostic audit

**PARTIAL — VALIDATION_NOT_OFFICIAL; NOT OFFICIAL ACCURACY / NOT FREEZABLE.**

Operator-declared P01 presentations; existing assets may be reused. No independent procedural verification from numeric logs alone.

Planned IDs attempted 20/36; retained attempts 22, retries 2.

Only the planned distance varies: 60/80/100 cm; normal lighting, frontal angle 0, one frozen inference profile.
Predeclared distance order rotates across repeats within each presentation type to reduce time-order confounding; it does not establish causality.
COMPLETED means attempted, including ERROR/UNKNOWN; it is not an accuracy pass or permission to promote this audit to official test.

## Outcomes by distance and type

| Distance cm | Type | Attempts | LIVE | SPOOF | UNKNOWN | NO_FACE | ERROR | Binary / non-response | Scored / all frames |
|---:|---|---:|---:|---:|---:|---:|---:|---|---|
| 60 | NONE | 3 | 3 | 0 | 0 | 0 | 0 | 3 / 0 | 431 / 431 |
| 60 | PRINT | 3 | 0 | 3 | 0 | 0 | 0 | 3 / 0 | 196 / 437 |
| 60 | PHONE_PHOTO | 1 | 0 | 0 | 1 | 0 | 0 | 0 / 1 | 0 / 153 |
| 60 | REPLAY_VIDEO | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| 80 | NONE | 3 | 1 | 0 | 2 | 0 | 0 | 1 / 2 | 410 / 413 |
| 80 | PRINT | 3 | 0 | 3 | 0 | 0 | 0 | 3 / 0 | 228 / 431 |
| 80 | PHONE_PHOTO | 1 | 0 | 0 | 0 | 0 | 1 | 0 / 1 | 0 / 59 |
| 80 | REPLAY_VIDEO | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| 100 | NONE | 4 | 2 | 0 | 1 | 0 | 1 | 2 / 2 | 398 / 449 |
| 100 | PRINT | 4 | 0 | 3 | 1 | 0 | 0 | 3 / 1 | 314 / 595 |
| 100 | PHONE_PHOTO | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| 100 | REPLAY_VIDEO | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 |

All-attempt and planned-only trial metrics are diagnostic only and retained in distance_report.json, with explicit numerators/denominators.
UNKNOWN/NO_FACE/ERROR are not correct SPOOF classifications. No trial is replaced by its retry.

## Capture mode and comparable timing

Compare throughput/latency only within the same capture mode. Per-trial opt-in may vary; capture-enabled I/O is not a distance-only change.

| Distance cm | Type | Capture | Attempts | Frames | FPS_processed |
|---:|---|---|---:|---:|---:|
| 60 | NONE | enabled | 0 | 0 | N/A |
| 60 | NONE | disabled | 3 | 431 | 17.8767 |
| 60 | PRINT | enabled | 0 | 0 | N/A |
| 60 | PRINT | disabled | 3 | 437 | 18.1363 |
| 60 | PHONE_PHOTO | enabled | 0 | 0 | N/A |
| 60 | PHONE_PHOTO | disabled | 1 | 153 | 19.1093 |
| 60 | REPLAY_VIDEO | enabled | 0 | 0 | N/A |
| 60 | REPLAY_VIDEO | disabled | 0 | 0 | N/A |
| 80 | NONE | enabled | 0 | 0 | N/A |
| 80 | NONE | disabled | 3 | 413 | 17.1688 |
| 80 | PRINT | enabled | 0 | 0 | N/A |
| 80 | PRINT | disabled | 3 | 431 | 17.9047 |
| 80 | PHONE_PHOTO | enabled | 0 | 0 | N/A |
| 80 | PHONE_PHOTO | disabled | 1 | 59 | 17.4668 |
| 80 | REPLAY_VIDEO | enabled | 0 | 0 | N/A |
| 80 | REPLAY_VIDEO | disabled | 0 | 0 | N/A |
| 100 | NONE | enabled | 0 | 0 | N/A |
| 100 | NONE | disabled | 4 | 449 | 18.6599 |
| 100 | PRINT | enabled | 0 | 0 | N/A |
| 100 | PRINT | disabled | 4 | 595 | 18.5038 |
| 100 | PHONE_PHOTO | enabled | 0 | 0 | N/A |
| 100 | PHONE_PHOTO | disabled | 0 | 0 | N/A |
| 100 | REPLAY_VIDEO | enabled | 0 | 0 | N/A |
| 100 | REPLAY_VIDEO | disabled | 0 | 0 | N/A |

Empty capture-mode groups have zero observations and unavailable rates/timing, never an inferred zero-percent error.

## Quality, crop, score and timing

Per-distance/type JSON separates model-scored frames, quality/context skips, detector confidence/blur, original face size, effective crop scales and decision timing.
Frame/detection measurements are correlated; score is not a calibrated probability. No image is embedded in this report.
Exact 80x80 input capture, if separately enabled, is conditional on PAD inference eligibility; it cannot reconstruct quality/context rejects.
Capture limits/interval and writer timing can affect throughput; neither finite scores nor saved crops are independent attack trials.

Explicit capture enabled in 0 attempts; historically saved 0 model-input crops. This report does not inspect current image storage/deletion state; deleting crops does not change historical saved counts or numeric CSV.

## Frozen provenance and limits

Run `pad_distance_20261104T092610_1851ea36`; profile `temporal_negative_latch`; fingerprint SHA256 `1a30666c453f1b671d60f629ab5e045cacb8e7b40a3001794f2a503294af5929`.
Model/config/source hashes and operator-declared conditions are recorded in config.json and distance_report.json.
Approximate physical distance/lighting and continuous playback require operator compliance; logs do not measure lux or verify raw presentation content.
P01 only, counterbalanced planned order and reused assets; time/lighting drift may still confound a distance effect. No ISO, generalization, grade or control-authorization claim.
This diagnostic audit cannot be frozen as a pilot or used as official held-out data. Do not rename existing assets to imply a new test split.
