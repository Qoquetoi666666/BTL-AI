"""Stage 1 composes geometry detection and temporary tracking only."""

from src.config import AppConfig
from src.core.types import FaceAnalysis, Frame
from src.vision.face_detector import FaceDetector
from src.vision.tracker import FaceTracker


class FacePipeline:
    def __init__(self, config: AppConfig):
        if config.stage != 1 or config.face_detector is None or config.tracker is None:
            raise ValueError("FacePipeline cần cấu hình stage: 1 và detector/tracker")
        self.detector = FaceDetector(config.face_detector)
        self.tracker = FaceTracker(config.tracker)

    def process(self, frame: Frame) -> FaceAnalysis:
        detections = self.detector.detect(frame.image)
        tracks = self.tracker.update(detections, frame.timestamp_ms)
        return FaceAnalysis(tuple(detections), tuple(tracks))
