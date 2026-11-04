"""Private, reproducible reports derived from trial/frame CSVs, never images."""

import csv
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import statistics

from evaluation.pad_metrics import DECISIONS, compute_metrics, load_trials
from evaluation.pad_protocol import check_run, file_hash, validate_run_trials, write_json
from evaluation.pad_runner import FRAME_COLUMNS


PLOT_NAMES = ("confusion_matrix.png", "error_rates.png", "latency.png")


def _number(value, name, *, optional=False, integer=False):
    if optional and value in (None, ""):
        return None
    if isinstance(value, bool) or value is None or value == "":
        raise ValueError(f"{name} must be a finite nonnegative number")
    try:
        result = float(value)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite nonnegative number") from exc
    if not math.isfinite(result) or result < 0 or (integer and not result.is_integer()):
        raise ValueError(f"{name} must be a finite nonnegative {'integer' if integer else 'number'}")
    return int(result) if integer else result


def _quantile(values, probability):
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _distribution(values):
    return {
        "samples": len(values), "mean": statistics.fmean(values) if values else None,
        "p50": _quantile(values, .5) if values else None,
        "p95": _quantile(values, .95) if len(values) >= 20 else None,
        "p99": _quantile(values, .99) if len(values) >= 100 else None,
    }


def _frames(path, trials, run_id, fingerprint):
    """Reject malformed/orphan/duplicate samples before publishing measurements."""
    trials_by_id = {row["trial_id"]: row for row in trials}
    per_trial = {key: [] for key in trials_by_id}
    rows, keys = [], set()
    try:
        with path.open(newline="", encoding="utf-8-sig") as stream:
            reader = csv.DictReader(stream, strict=True)
            header = reader.fieldnames
            if (not header or len(set(header)) != len(header) or any(not key for key in header)
                    or not set(FRAME_COLUMNS).issubset(header)):
                raise ValueError("frame_predictions.csv needs unique columns and the complete frame schema")
            for source in reader:
                if None in source or any(value is None for value in source.values()):
                    raise ValueError("Frame CSV field count does not match header")
                row = dict(source)
                trial_id = row["trial_id"]
                if row["run_id"] != run_id or trial_id not in trials_by_id:
                    raise ValueError("Orphan frame sample or mismatched run_id")
                row["frame_idx"] = _number(row["frame_idx"], "frame_idx", integer=True)
                key = trial_id, row["frame_idx"]
                if key in keys:
                    raise ValueError("Duplicate frame sample")
                keys.add(key)
                row["timestamp_ms"] = _number(row["timestamp_ms"], "timestamp_ms")
                row["face_count"] = _number(row["face_count"], "face_count", integer=True)
                if row["face_detected"].lower() not in ("true", "false"):
                    raise ValueError("face_detected must be true or false")
                row["face_detected"] = row["face_detected"].lower() == "true"
                if row["face_detected"] != (row["face_count"] > 0):
                    raise ValueError("face_detected and face_count disagree")
                if row["pad_label"] not in DECISIONS:
                    raise ValueError("Invalid frame pad_label")
                row["pad_score"] = _number(row["pad_score"], "pad_score", optional=True)
                row["inference_ms"] = _number(row["inference_ms"], "inference_ms", optional=True)
                row["pipeline_ms"] = _number(row["pipeline_ms"], "pipeline_ms")
                if row["pad_score"] is not None:
                    if (row["pad_score"] > 1 or row["face_count"] != 1
                            or row["pad_label"] in ("NO_FACE", "ERROR") or row["inference_ms"] is None):
                        raise ValueError("Scored PAD frame needs one face, valid score/label and inference time")
                    thresholds = fingerprint.get("pad")
                    if thresholds:
                        expected = ("LIVE" if row["pad_score"] >= thresholds["live_threshold"] else
                                    "SPOOF" if row["pad_score"] <= thresholds["spoof_threshold"] else "UNKNOWN")
                        if row["pad_label"] != expected:
                            raise ValueError("Frame PAD label does not match frozen score thresholds")
                elif row["pad_label"] in ("LIVE", "SPOOF") or row["inference_ms"] is not None:
                    raise ValueError("Binary PAD/inference sample requires a score")
                if row["inference_ms"] is not None and row["inference_ms"] > row["pipeline_ms"] + 1e-6:
                    raise ValueError("inference_ms exceeds pipeline_ms")
                previous = per_trial[trial_id]
                if row["frame_idx"] != len(previous):
                    raise ValueError("Frame indices must be contiguous in acquisition order")
                if previous and row["timestamp_ms"] < previous[-1]["timestamp_ms"]:
                    raise ValueError("Frame timestamp moved backwards")
                previous.append(row)
                rows.append(row)
    except (csv.Error, UnicodeError) as exc:
        raise ValueError(f"Invalid frame_predictions.csv: {exc}") from exc
    for trial_id, trial in trials_by_id.items():
        if trial.get("frames_processed") not in (None, ""):
            count = _number(trial["frames_processed"], "frames_processed", integer=True)
            samples = per_trial[trial_id]
            if count != len(samples):
                raise ValueError("frames_processed does not match frame CSV samples")
            if trial["ever_accepted_live"] != any(row["pad_label"] == "LIVE" for row in samples):
                raise ValueError("Trial sticky acceptance does not match frame LIVE history")
            if fingerprint.get("decision_policy") == "last_frame_v1" and trial["final_decision"] != "ERROR":
                expected = ("UNKNOWN" if any(row["face_count"] > 1 for row in samples) else
                            samples[-1]["pad_label"] if samples else "NO_FACE")
                if trial["final_decision"] != expected:
                    raise ValueError("Trial final decision contradicts last_frame_v1 frame history")
    return rows


def _completion(config, manifest, trials):
    run_id = config["run_id"]
    planned = {}
    for item in manifest:
        trial_id = item["trial_id"]
        if item["run_id"] != run_id or trial_id in planned:
            raise ValueError("Manifest has duplicate trial IDs or mismatched run_id")
        planned[trial_id] = item
    if config["phase"] not in ("pilot", "test") or not planned:
        raise ValueError("A nonempty pilot/test manifest is required")
    recorded = {row["trial_id"]: row for row in trials}
    retry_ids = [row["trial_id"] for row in trials if row["trial_id"] not in planned]
    completed_ids = sorted(set(planned) & set(recorded))
    status = ("NOT_EVALUATED" if not trials else
              "COMPLETED" if len(completed_ids) == len(planned) else "PARTIAL")
    return {
        "status": status, "phase": config["phase"], "planned": len(planned),
        "completed_planned": len(completed_ids), "total_attempts": len(trials),
        "retry_attempts": len(retry_ids), "retry_trial_ids": retry_ids,
        "missing_planned_trial_ids": sorted(set(planned) - set(recorded)),
        "completion_definition": "All planned IDs attempted, including failures; not an accuracy pass",
    }


def _timing(trials, frames):
    measured_frames, seconds, included, missing = 0, 0.0, 0, 0
    for row in trials:
        count = _number(row.get("frames_processed"), "frames_processed", optional=True, integer=True)
        elapsed = _number(row.get("measured_seconds"), "measured_seconds", optional=True)
        if count is None or elapsed is None or elapsed == 0:
            missing += 1
            continue
        measured_frames += count
        seconds += elapsed
        included += 1
    return {
        "inference_ms": _distribution([row["inference_ms"] for row in frames if row["pad_score"] is not None]),
        "pipeline_ms": _distribution([row["pipeline_ms"] for row in frames]),
        "decision_window_ms": _distribution([row["decision_latency_ms"] for row in trials
                                               if row["decision_latency_ms"] is not None]),
        "frames_logged": len(frames), "fps_frames": measured_frames, "fps_measured_seconds": seconds,
        "fps_trials_included": included, "fps_trials_without_known_duration": missing,
        "fps_processed": measured_frames / seconds if seconds > 0 else None,
        "scope": "Warmup/countdown excluded by runner; pipeline excludes acquisition/UI/I/O; aggregate FPS includes measured acquisition/UI/I/O",
        "quantiles": "Linear interpolation; p95 requires >=20 samples; p99 requires >=100; no FPS-to-latency conversion",
    }


def _camera_observations(trials):
    observations = {}
    for row in trials:
        value = row.get("camera_metadata_json")
        if value in (None, ""):
            continue
        try:
            def invalid_constant(token):
                raise ValueError(f"Non-finite camera metadata: {token}")
            metadata = json.loads(value, parse_constant=invalid_constant)
        except (TypeError, json.JSONDecodeError) as exc:
            raise ValueError("Invalid camera_metadata_json") from exc
        if not isinstance(metadata, dict):
            raise ValueError("camera_metadata_json must contain an object")
        observations[row["trial_id"]] = metadata
    return observations


def _private_text(path, content):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(content)


def _display(value):
    return "N/A" if value is None else f"{value:.4f}"


def _markdown(document):
    completion = document["completion"]
    lines = ["# Face PAD evaluation report", "", f"**{document['status']} — {document['scope']}**", "",
             f"Run `{document['run_id']}`; phase `{completion['phase']}`; "
             f"planned IDs attempted {completion['completed_planned']}/{completion['planned']}; "
             f"all retained attempts {completion['total_attempts']} (retries {completion['retry_attempts']}).", "",
             "COMPLETED means every planned ID was attempted, including errors. It is not an accuracy pass.",
             "Pilot/validation metrics are not official test results. All-attempt metrics below include retained retries; planned-only metrics are also in metrics.json.", "",
             "**EXAMPLE_ONLY — synthetic fixtures, not real PAD evidence.**" if document["example_only"] else "Operator-labelled real trial data; procedural compliance still requires review.", "",
             "## Classifier and operational metrics", "",
             "One unit is one presentation trial. Rates are percentages; N/A means unavailable denominator.",
             "UNKNOWN/NO_FACE/ERROR are non-responses, excluded from binary APCER/BPCER and shown separately.",
             "Sticky ever_accepted_live is passive-classifier acceptance only; authorization and active challenge are not measured.", "",
             "| Metric | Percent | Numerator / denominator |", "|---|---:|---|"]
    for name, value in document["metrics"].items():
        if name in ("fps_processed", "latency_p95_ms"):
            continue
        ratio = document["denominators"].get(name)
        fraction = f"{ratio['numerator']} / {ratio['denominator']}" if ratio else "derived; see policies"
        lines.append(f"| {name} | {_display(value)} | {fraction} |")
    lines.extend(["", "## Binary confusion (positive = SPOOF)", "",
                  "| Actual / final | SPOOF | LIVE |", "|---|---:|---:|"])
    confusion = document["confusion_matrix"]
    lines.extend([f"| SPOOF | {confusion['TP']} | {confusion['FN']} |",
                  f"| LIVE | {confusion['FP']} | {confusion['TN']} |", "",
                  f"Binary trials: {confusion['included_binary_trials']}; excluded non-responses: {confusion['excluded_nonresponses']}.",
                  "", "## Timing", "", f"Aggregate FPS_processed: {_display(document['timing']['fps_processed'])}; "
                  f"{document['timing']['fps_frames']} frames / {document['timing']['fps_measured_seconds']:.6f} actual seconds; "
                  f"{document['timing']['fps_trials_without_known_duration']} attempts without known positive duration.", "",
                  "| Measurement (ms) | Samples | Mean | p50 | p95 | p99 |", "|---|---:|---:|---:|---:|---:|"])
    for name in ("inference_ms", "pipeline_ms", "decision_window_ms"):
        distribution = document["timing"][name]
        lines.append(f"| {name} | {distribution['samples']} | " + " | ".join(_display(distribution[key]) for key in ("mean", "p50", "p95", "p99")) + " |")
    lines.extend(["", document["timing"]["scope"], document["timing"]["quantiles"], "",
                  "PAD inference samples require a PAD score; quality/context skips are not zero-millisecond inference.",
                  "Frame/trial decision consistency is checked only when frames_processed declares complete generated-frame coverage; legacy minimal rows cannot establish that coverage.",
                  "decision_window_ms is the measured trial decision window, not single-inference latency.", "",
                  f"Actual camera metadata available for {len(document['camera_observations'])} attempts; "
                  "see camera_observations in metrics.json for requested/driver-reported settings, warnings and observed frame sizes.", "",
                  "## Provenance", "", f"Decision policy: `{document['provenance']['fingerprint'].get('decision_policy', 'UNSPECIFIED')}`.",
                  f"Commit: `{document['provenance']['fingerprint'].get('commit', 'UNVERSIONED')}`.",
                  f"Fingerprint SHA256: `{document['provenance']['fingerprint_sha256']}`.",
                  f"Manifest SHA256: `{document['provenance']['manifest_sha256']}`.",
                  "Config/model/source hashes, effective parameters and environment are preserved in metrics.json and config.json.", ""])
    for name, model in document["provenance"]["fingerprint"].get("models", {}).items():
        lines.append(f"- {name}: SHA256 `{model.get('sha256', 'UNAVAILABLE')}`.")
    lines.extend(["", "## Limits", "", "P01 only; repeated presentations are correlated and do not establish cross-person generalization.",
                  "No independent accuracy, hardware, motor authorization or course-grade claim follows from this report.",
                  "No raw images are included. Charts use measured metadata only; missing data does not become a zero-percent plot.",
                  f"Plot status: `{document['plots']['status']}`.", ""])
    for name in document["plots"]["files"]:
        lines.extend([f"![{name}]({name})", ""])
    return "\n".join(lines)


def _plots(directory, document, frames, enabled):
    # Derived plots may be replaced; never retain a stale graph after CSV changes.
    for name in PLOT_NAMES:
        (directory / name).unlink(missing_ok=True)
    if not enabled:
        return {"status": "DISABLED", "files": []}
    has_binary = document["confusion_matrix"]["included_binary_trials"] > 0
    rates = [(name, document["metrics"][name]) for name in (
        "apcer_print_percent", "apcer_phone_photo_percent", "apcer_replay_video_percent", "bpcer_percent")
             if document["metrics"][name] is not None]
    if not has_binary and not rates and not frames:
        return {"status": "NOT_EVALUATED", "files": []}
    try:
        cache = directory / ".matplotlib-cache"
        cache.mkdir(mode=0o700, exist_ok=True)
        os.chmod(cache, 0o700)
        previous_cache = os.environ.get("MPLCONFIGDIR")
        os.environ["MPLCONFIGDIR"] = str(cache.resolve())
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib import pyplot as plt
    except ImportError:
        return {"status": "OPTIONAL_DEPENDENCY_MISSING", "files": []}
    finally:
        if "previous_cache" in locals():
            if previous_cache is None:
                os.environ.pop("MPLCONFIGDIR", None)
            else:
                os.environ["MPLCONFIGDIR"] = previous_cache
    files = []

    def save(figure, name):
        path = directory / name
        # Create with private permissions before the backend writes any bytes.
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.close(fd)
        os.chmod(path, 0o600)
        try:
            figure.savefig(path, dpi=140, bbox_inches="tight")
        finally:
            plt.close(figure)
        files.append(name)

    prefix = f"{document['scope']} / {document['status']}"
    if has_binary:
        confusion = document["confusion_matrix"]
        values = [[confusion["TP"], confusion["FN"]], [confusion["FP"], confusion["TN"]]]
        figure, axes = plt.subplots(figsize=(5, 4))
        axes.imshow(values, cmap="Blues")
        axes.set(xticks=[0, 1], yticks=[0, 1], xticklabels=["SPOOF", "LIVE"],
                 yticklabels=["SPOOF", "LIVE"], xlabel="Final prediction", ylabel="Ground truth",
                 title=f"{prefix}\nBinary trials only; positive=SPOOF")
        for row in range(2):
            for column in range(2):
                axes.text(column, row, str(values[row][column]), ha="center", va="center")
        save(figure, "confusion_matrix.png")
    if rates:
        figure, axes = plt.subplots(figsize=(8, 4))
        axes.bar([name.removesuffix("_percent") for name, _ in rates], [value for _, value in rates])
        axes.set(ylabel="Percent", ylim=(0, 100), title=f"{prefix}\nAvailable binary rates only; missing groups omitted")
        axes.tick_params(axis="x", labelrotation=20)
        save(figure, "error_rates.png")
    if frames:
        figure, axes = plt.subplots(figsize=(7, 4))
        pipeline = [row["pipeline_ms"] for row in frames]
        inference = [row["inference_ms"] for row in frames if row["pad_score"] is not None]
        axes.hist(pipeline, bins="auto", alpha=.6, label=f"pipeline n={len(pipeline)}")
        if inference:
            axes.hist(inference, bins="auto", alpha=.6, label=f"PAD scored n={len(inference)}")
        axes.set(xlabel="Milliseconds", ylabel="Measured frames", title=f"{prefix}\nFrame timing; warmup excluded")
        axes.legend()
        save(figure, "latency.png")
    return {"status": "GENERATED", "files": files}


def report_run(directory, plots=True):
    """Recompute from durable CSV; no webcam, inference or cached metric inputs."""
    directory = Path(directory)
    if (directory / "pending_trial.json").exists():
        raise ValueError("Recover the pending interrupted trial before reporting")
    config, manifest = check_run(directory, check_fingerprint=False)
    trials = validate_run_trials(config, manifest, load_trials(directory / "trials.csv"))
    completion = _completion(config, manifest, trials)
    frames = _frames(directory / "frame_predictions.csv", trials, config["run_id"], config["fingerprint"])
    document = compute_metrics(trials)
    planned_ids = {item["trial_id"] for item in manifest}
    document.update(
        run_id=config["run_id"], status=completion["status"], completion=completion,
        example_only=any("EXAMPLE_ONLY" in row.get("notes", "") for row in trials),
        scope="PILOT_VALIDATION_NOT_OFFICIAL" if config["phase"] == "pilot" else "OFFICIAL_TEST",
        generated_at=datetime.now(timezone.utc).isoformat(),
        planned_only=compute_metrics([row for row in trials if row["trial_id"] in planned_ids]),
        timing=_timing(trials, frames),
        camera_observations=_camera_observations(trials),
        provenance={"fingerprint": config["fingerprint"], "fingerprint_sha256": config["fingerprint_sha256"],
                    "manifest_sha256": config["manifest_sha256"], "validation": config.get("validation"),
                    "trials_sha256": file_hash(directory / "trials.csv"),
                    "frame_predictions_sha256": file_hash(directory / "frame_predictions.csv")},
    )
    document["policies"]["attempt_scope"] = "Main metrics retain all attempts, including retries; planned_only is separate"
    document["policies"]["latency_p95_ms"] = "PAD inference_ms p95 on scored frames; pipeline timing is reported separately"
    document["metrics"]["fps_processed"] = document["timing"]["fps_processed"]
    document["metrics"]["latency_p95_ms"] = document["timing"]["inference_ms"]["p95"]
    document["plots"] = _plots(directory, document, frames, plots)
    write_json(directory / "metrics.json", document)
    os.chmod(directory / "metrics.json", 0o600)
    _private_text(directory / "REPORT.md", _markdown(document))
    return document
