"""Conservative geometric tracking for the laptop multi-face preview.

Only detections observed in two consecutive updates may share an ID. A missing
track is retained briefly for the overlay, never reacquired. Overlapping boxes
and competing IoU assignments create fresh, uncertain tracks instead of choosing
an owner by detection order or face size.

IoU carries no appearance or biometric evidence. Abrupt motion can create new
IDs, and a complete exchange of people between frames can be unobservable from
boxes alone. A track ID must never stand for identity, liveness or permission.
"""

from dataclasses import replace
import math
from numbers import Integral, Real

from src.config import TrackerConfig
from src.core.types import FaceDetection, FaceTrack


def _finite_number(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite number")
    try:
        number = float(value)
    except (OverflowError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name} must be a finite number")
    return number


def _observation(detection: FaceDetection) -> FaceDetection:
    if not isinstance(detection, FaceDetection):
        raise ValueError("detections must contain FaceDetection values")
    if not isinstance(detection.bbox, (tuple, list)) or len(detection.bbox) != 4:
        raise ValueError("bbox must contain four xyxy coordinates")
    bbox = tuple(_finite_number(value, "bbox coordinate") for value in detection.bbox)
    width, height = bbox[2] - bbox[0], bbox[3] - bbox[1]
    area = width * height
    if width <= 0 or height <= 0 or not math.isfinite(area) or area <= 0:
        raise ValueError("bbox must have finite positive width, height and area")
    confidence = _finite_number(detection.confidence, "confidence")
    if not 0 <= confidence <= 1:
        raise ValueError("confidence must be in [0, 1]")
    if detection.quality_status not in ("GOOD", "UNCERTAIN"):
        raise ValueError("quality_status must be GOOD or UNCERTAIN")
    if not isinstance(detection.quality_reasons, (tuple, list)) or any(
        not isinstance(reason, str) or not reason for reason in detection.quality_reasons
    ):
        raise ValueError("quality_reasons must contain nonempty strings")
    return replace(detection, bbox=bbox, confidence=confidence,
                   quality_reasons=tuple(detection.quality_reasons))


def _iou(left: tuple, right: tuple) -> float:
    width = max(0.0, min(left[2], right[2]) - max(left[0], right[0]))
    height = max(0.0, min(left[3], right[3]) - max(left[1], right[1]))
    intersection = width * height
    left_area = (left[2] - left[0]) * (left[3] - left[1])
    right_area = (right[2] - right[0]) * (right[3] - right[1])
    # Scaling the union avoids overflow when two individually finite areas add.
    scale = max(left_area, right_area)
    common = intersection / scale
    return common / (left_area / scale + right_area / scale - common)


def _reason(reasons: tuple[str, ...], extra: str) -> tuple[str, ...]:
    return reasons if extra in reasons else (*reasons, extra)


class FaceTracker:
    """Associate unambiguous consecutive observations by mutual best IoU.

    ``max_missing_ms`` controls how long missing boxes remain visible. Those
    boxes are not candidates for any future match, including at equal timestamps.
    A zero value disables missing-box retention. Equal millisecond timestamps
    are allowed; backwards timestamps and invalid observations leave state intact.
    """

    def __init__(self, config: TrackerConfig):
        if not isinstance(config, TrackerConfig):
            raise ValueError("config must be TrackerConfig")
        self.min_iou = _finite_number(config.min_iou, "min_iou")
        self.ambiguity_margin = _finite_number(config.ambiguity_margin, "ambiguity_margin")
        if not 0 < self.min_iou <= 1:
            raise ValueError("min_iou must be in (0, 1]")
        if not 0 <= self.ambiguity_margin <= 1:
            raise ValueError("ambiguity_margin must be in [0, 1]")
        if (isinstance(config.max_missing_ms, bool)
                or not isinstance(config.max_missing_ms, Integral)
                or config.max_missing_ms < 0):
            raise ValueError("max_missing_ms must be a nonnegative integer")
        self.max_missing_ms = int(config.max_missing_ms)
        self._tracks: dict[int, FaceTrack] = {}
        self._previously_visible: set[int] = set()
        self._next_track_id = 1
        self._last_timestamp_ms: int | None = None

    def update(self, detections: list[FaceDetection], timestamp_ms: int) -> list[FaceTrack]:
        if (isinstance(timestamp_ms, bool) or not isinstance(timestamp_ms, Integral)
                or timestamp_ms < 0):
            raise ValueError("timestamp_ms must be a nonnegative integer")
        timestamp_ms = int(timestamp_ms)
        if self._last_timestamp_ms is not None and timestamp_ms < self._last_timestamp_ms:
            raise ValueError("timestamp_ms must not move backwards")
        if not isinstance(detections, list):
            raise ValueError("detections must be a list")
        observations = [_observation(detection) for detection in detections]

        # Missing tracks are display-only, even when their IoU would be perfect.
        previous = [self._tracks[track_id] for track_id in sorted(self._previously_visible)]
        scores = {
            (index, track.track_id): _iou(detection.bbox, track.bbox)
            for index, detection in enumerate(observations) for track in previous
        }
        detection_candidates = {
            index: sorted(
                ((scores[index, track.track_id], track.track_id) for track in previous
                 if scores[index, track.track_id] >= self.min_iou),
                key=lambda item: (-item[0], item[1]),
            )
            for index in range(len(observations))
        }
        track_candidates = {
            track.track_id: sorted(
                ((scores[index, track.track_id], index) for index in range(len(observations))
                 if scores[index, track.track_id] >= self.min_iou),
                key=lambda item: (-item[0], item[1]),
            )
            for track in previous
        }

        # Significant current overlap is uncertain even without historical boxes.
        # This favors a fresh ID over inheriting an ID through a crossing.
        overlapping = set()
        for left in range(len(observations)):
            for right in range(left + 1, len(observations)):
                if _iou(observations[left].bbox, observations[right].bbox) >= self.min_iou:
                    overlapping.update((left, right))

        def clear_best(candidates: list[tuple[float, int]]) -> bool:
            return bool(candidates) and (
                len(candidates) == 1
                or candidates[0][0] - candidates[1][0] > self.ambiguity_margin
            )

        matches = {}
        for index, candidates in detection_candidates.items():
            if index in overlapping or not clear_best(candidates):
                continue
            track_id = candidates[0][1]
            reverse = track_candidates[track_id]
            if clear_best(reverse) and reverse[0][1] == index:
                matches[index] = track_id

        # Allocate new IDs in geometric order, so detector ordering does not pick
        # which of several faces receives the lowest fresh ID.
        visible = {}
        for index in sorted(range(len(observations)), key=lambda i: (*observations[i].bbox, i)):
            detection = observations[index]
            ambiguous = index in overlapping or bool(detection_candidates[index]) and index not in matches
            old_id = matches.get(index)
            if old_id is None:
                track_id = self._next_track_id
                self._next_track_id += 1
                hits = 1
            else:
                track_id = old_id
                hits = self._tracks[old_id].hits + 1
            visible[track_id] = FaceTrack(
                track_id=track_id, bbox=detection.bbox, confidence=detection.confidence,
                quality_status="UNCERTAIN" if ambiguous else detection.quality_status,
                quality_reasons=_reason(detection.quality_reasons, "AMBIGUOUS_ASSOCIATION")
                if ambiguous else detection.quality_reasons,
                last_seen_ms=timestamp_ms,
                tracking_status="AMBIGUOUS" if ambiguous else "ACTIVE", hits=hits,
            )

        tracks = dict(visible)
        for track_id, track in self._tracks.items():
            if (track_id not in visible and self.max_missing_ms > 0
                    and timestamp_ms - track.last_seen_ms <= self.max_missing_ms):
                tracks[track_id] = replace(
                    track, tracking_status="OCCLUDED", quality_status="UNCERTAIN",
                    quality_reasons=_reason(track.quality_reasons, "TRACK_MISSING"),
                )
        self._tracks = tracks
        self._previously_visible = set(visible)
        self._last_timestamp_ms = timestamp_ms
        return [tracks[track_id] for track_id in sorted(tracks)]
