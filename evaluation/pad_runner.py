"""Measured, identity-independent passive PAD trials. Never grants control.

The frozen ``last_frame_v1`` policy uses the last processed frame, rather than
selecting a favourable frame. The sticky LIVE flag describes this classifier's
acceptance only; active challenges and actual authorization are not measured.
"""

from dataclasses import asdict
from datetime import datetime, timezone
import json
import math
import time

from src.camera.webcam import WebcamSource
from src.vision.face_detector import FaceDetector
from src.vision.passive_pad import PassivePAD


FRAME_COLUMNS = (
    "run_id", "trial_id", "frame_idx", "timestamp_ms", "face_detected",
    "pad_score", "pad_label", "inference_ms", "pipeline_ms", "face_count", "reason",
)
EXTRA_TRIAL_COLUMNS = ("frames_processed", "measured_seconds", "repeat_of", "phase", "camera_metadata_json")
DECISION_POLICY = "last_frame_v1"


class TrialDisplay:
    """A local preview; only numeric predictions are persisted by the caller."""

    def __init__(self):
        from src.ui.overlay import _check_gui
        _check_gui()  # Probe native GUI initialization in a child before camera access.
        import cv2
        self.cv2 = cv2
        self.title = "PAD evaluation - Q/ESC to abort"
        cv2.namedWindow(self.title, cv2.WINDOW_NORMAL)

    def show(self, image, lines, detections=()):
        cv2 = self.cv2
        shown = image.copy()
        for face in detections:
            x1, y1, x2, y2 = map(int, face.bbox)
            cv2.rectangle(shown, (x1, y1), (x2, y2), (0, 190, 255), 2)
        for index, line in enumerate(lines):
            cv2.putText(shown, line, (12, 28 + 26 * index), cv2.FONT_HERSHEY_SIMPLEX,
                        .60, (0, 215, 255), 2, cv2.LINE_AA)
        cv2.imshow(self.title, shown)
        key = cv2.waitKey(1) & 255
        try:
            visible = cv2.getWindowProperty(self.title, cv2.WND_PROP_VISIBLE)
        except cv2.error:
            return False  # Closing X can destroy the native window before this read.
        return key not in (27, ord("q"), ord("Q")) and visible >= 1

    def close(self):
        self.cv2.destroyAllWindows()


def _utc():
    return datetime.now(timezone.utc).isoformat()


def run_trial(config, spec, *, source=None, detector=None, pad=None,
              clock=time.monotonic, utc_now=_utc, display_factory=TrialDisplay,
              countdown_seconds=8, on_frame=None):
    """Return (trial row, frame rows); injected dependencies never require a camera.

    Setup/warmup/countdown are excluded from measurements. Every frame completed
    before the duration deadline is included; blocking read/inference may overrun
    the requested duration, and actual elapsed time is always reported. A fatal
    error overrides the final result, preserving any prior classifier acceptance.
    One multi-face observation invalidates a solo trial without deleting it.
    """
    duration = float(spec["duration_seconds"])
    if not math.isfinite(duration) or not 5 <= duration <= 10:
        raise ValueError("Passive PAD trial duration must be 5-10 seconds")
    if type(countdown_seconds) is not int or not 0 <= countdown_seconds <= 120:
        raise ValueError("countdown_seconds must be an integer in [0,120]")
    if config.face_detector is None or config.pad is None:
        raise ValueError("A face detector and passive PAD config are required")
    rows = []
    ui = None
    started = None
    end = None
    start_time = utc_now()
    final = "NO_FACE"
    ever_live = False
    multi_face = False
    error = None
    source = source or WebcamSource(**vars(config.camera))
    last_clock = None
    clock_failed = False
    actual_sizes = set()
    camera_metadata = {
        "requested": asdict(config.camera), "source_info": None,
        "source_info_status": "NOT_EXPOSED", "actual_frame_sizes": [],
    }

    def now():
        nonlocal last_clock, clock_failed
        try:
            value = clock()
        except (Exception, KeyboardInterrupt):
            clock_failed = True
            raise
        try:
            finite = not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)
        except OverflowError:
            finite = False
        if not finite:
            clock_failed = True
            raise ValueError("Measurement clock returned a non-finite number")
        if last_clock is not None and value < last_clock:
            clock_failed = True
            raise ValueError("Measurement clock moved backwards")
        last_clock = value
        return value

    def record_camera_info():
        info = getattr(source, "info", None)
        if callable(info):
            snapshot = info()
            if not isinstance(snapshot, dict):
                raise ValueError("Camera info must return a metadata dictionary")
            # Snapshot only JSON metadata; arrays/nonfinite measurements cannot
            # accidentally enter the CSV as image data or invented numbers.
            snapshot = json.loads(json.dumps(snapshot, allow_nan=False))
            camera_metadata.update(source_info=snapshot, source_info_status="REPORTED")

    def read_frame():
        frame = source.read()
        shape = frame.image.shape
        if len(shape) < 2 or shape[0] <= 0 or shape[1] <= 0:
            raise ValueError("Source returned an invalid frame size")
        actual_sizes.add((int(shape[1]), int(shape[0])))
        return frame

    try:
        detector = detector or FaceDetector(config.face_detector)
        pad = pad or PassivePAD(config.pad)
        ui = display_factory() if display_factory is not None else None
        source.open()
        record_camera_info()
        # Discard acquisition startup; no classifier acceptance or score is kept.
        for _ in range(config.warmup_frames):
            read_frame()
        prepare_start = now()
        while now() - prepare_start < countdown_seconds:
            frame = read_frame()
            remaining = max(0, countdown_seconds - (now() - prepare_start))
            if ui and not ui.show(frame.image, [spec["trial_id"],
                    f'GT: {spec["ground_truth"]} / {spec["attack_type"]}',
                    f'PREPARE: {math.ceil(remaining)}s', 'ONE FACE ONLY; NO CONTROL']):
                raise RuntimeError("OPERATOR_ABORT_DURING_COUNTDOWN")
        start_time = utc_now()
        started = now()
        while now() - started < duration:
            frame = read_frame()
            t0 = now()
            detections = tuple(detector.detect(frame.image))
            score, inference = None, None
            reason = "NO_FACE"
            label = "NO_FACE"
            if len(detections) > 1:
                multi_face = True
                label, reason = "UNKNOWN", "MULTI_FACE"
            elif len(detections) == 1:
                p0 = now()
                result = pad.check(frame.image, detections[0])
                inference = (now() - p0) * 1000
                score = result.live_score
                if score is not None and (isinstance(score, bool) or not math.isfinite(score) or not 0 <= score <= 1):
                    raise ValueError("PAD returned an invalid score")
                if result.status not in ("LIVE", "SPOOF", "UNCERTAIN"):
                    raise ValueError("PAD returned an invalid label")
                if result.status in ("LIVE", "SPOOF") and score is None:
                    raise ValueError("A binary PAD decision requires a finite score")
                label = "UNKNOWN" if result.status == "UNCERTAIN" else result.status
                reason = result.reason
                # Keep gray-zone inference samples; unscored quality/context is not inference.
                if score is None:
                    inference = None
            pipeline_ms = (now() - t0) * 1000
            if pipeline_ms < 0 or (inference is not None and inference < 0):
                raise ValueError("Measurement clock moved backwards")
            final = label
            ever_live |= label == "LIVE"
            row = dict(zip(FRAME_COLUMNS, (
                spec["run_id"], spec["trial_id"], len(rows), frame.timestamp_ms,
                bool(detections), score, label, inference, pipeline_ms, len(detections), reason,
            )))
            rows.append(row)
            if on_frame:
                on_frame(row)
            if ui and not ui.show(frame.image, [spec["trial_id"],
                    f'GT: {spec["ground_truth"]} / {spec["attack_type"]}',
                    f'{max(0, duration - (now()-started)):.1f}s | PAD: {label}',
                    'CLASSIFIER ONLY; NO CONTROL'], detections):
                raise RuntimeError("OPERATOR_ABORT")
        end = now()
        if end < started:
            raise ValueError("Measurement clock moved backwards")
    except (Exception, KeyboardInterrupt) as exc:
        error = f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__
    finally:
        # Attempt every cleanup even if timing or an earlier resource release fails.
        for resource in (source, ui):
            if resource is not None:
                try:
                    resource.close()
                except Exception as exc:
                    error = f"{error + '; ' if error else ''}CLEANUP: {exc}"
        try:
            record_camera_info()
        except Exception as exc:
            camera_metadata["source_info_status"] = "ERROR"
            error = f"{error + '; ' if error else ''}CAMERA_METADATA: {exc}"
        if started is not None and end is None:
            try:
                end = now()
            except Exception as exc:
                error = f"{error + '; ' if error else ''}CLOCK: {exc}"
    elapsed = end - started if started is not None and end is not None and not clock_failed else None
    if error:
        final = "ERROR"
    elif multi_face:
        final = "UNKNOWN"
    note_parts = [str(spec.get("notes", ""))]
    if multi_face:
        note_parts.append("MULTI_FACE: solo trial contaminated; retained")
    if error:
        note_parts.append(error)
    trial = {key: spec.get(key, "") for key in (
        "run_id", "trial_id", "person_id", "ground_truth", "attack_type", "lighting",
        "distance_cm", "angle_deg", "display_device", "source_id", "repeat_of", "phase",
    )}
    camera_metadata["actual_frame_sizes"] = [list(size) for size in sorted(actual_sizes)]
    trial.update(start_time=start_time, end_time=utc_now(), final_decision=final,
                 ever_accepted_live=ever_live, valid_processed=final in ("LIVE", "SPOOF"),
                 decision_latency_ms=elapsed * 1000 if elapsed is not None else None,
                 avg_fps=len(rows) / elapsed if elapsed is not None and elapsed > 0 else None,
                 notes="; ".join(part for part in note_parts if part),
                 frames_processed=len(rows), measured_seconds=elapsed,
                 camera_metadata_json=json.dumps(camera_metadata, sort_keys=True, allow_nan=False))
    return trial, rows
