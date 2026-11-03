"""Session audit and failure paths with face analysis; no live camera required."""

from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

from src.config import DEFAULT_FACE_CONFIG, DEFAULT_MEMBER_CONFIG, DEFAULT_LIVENESS_CONFIG, load_config
from src.core.types import FaceAnalysis, FaceDetection, FaceTrack, TrackIdentity, TrackLiveness
from src.event_log import EventLog
from src.session import run_capture
from src.vision import VisionError
from tests.integration.test_session import FakeClock, FakeSource


class FacesSessionTests(unittest.TestCase):
    def run_faces(self, pipeline, stage=1, test_case="unspecified"):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "audit.jsonl"
        self.clock = FakeClock()
        self.source = FakeSource(self.clock)
        defaults = {1: DEFAULT_FACE_CONFIG, 2: DEFAULT_MEMBER_CONFIG, 3: DEFAULT_LIVENESS_CONFIG}
        config = replace(load_config(defaults[stage]), warmup_frames=0)
        with EventLog(self.path, stage=stage) as log:
            return run_capture(config, 1, False, log,
                               source_factory=lambda **_: self.source, clock=self.clock,
                               pipeline_factory=lambda _: pipeline, test_case=test_case)

    def test_liveness_live_and_operator_attack_label_are_audited_without_authorization(self):
        class Pipeline:
            def process(self, frame):
                detection = FaceDetection((1, 1, 12, 15), .95)
                track = FaceTrack(7, detection.bbox, .95, "GOOD", (), frame.timestamp_ms)
                identity = TrackIdentity(7, 0, "member_001", .9, "MATCHED", 5)
                live = TrackLiveness(7, 0, "LIVE", "LIVE", .99, "PASSED", "",
                                      "PAD_AND_CHALLENGE_PASSED", 7, 7, frame.timestamp_ms + 1000)
                return FaceAnalysis((detection,), (track,), (identity,), stage=3, liveness=(live,))

        report = self.run_faces(Pipeline(), stage=3, test_case="phone_photo")
        self.assertEqual(report["mode"], "liveness_headless")
        self.assertEqual(report["test_case"], "phone_photo")
        self.assertEqual(report["vision"]["liveness_observations"], {"LIVE": 8, "SPOOF": 0, "UNCERTAIN": 0})
        self.assertEqual(report["commands_emitted"], 0)
        events = [json.loads(line) for line in self.path.read_text().splitlines()]
        self.assertTrue(all(event["auth_status"] == "LOCKED" and event["decision"] == "DENY" for event in events))
        # A supplied attack label must not silently overwrite model outcomes.
        frames = [event for event in events if event["event"] == "face_frame"]
        self.assertTrue(all(event["liveness"][0]["status"] == "LIVE" for event in frames))
        self.assertTrue(self.source.closed)

    def test_member_match_is_audited_without_liveness_or_authorization(self):
        class MatchedPipeline:
            def process(self, frame):
                detection = FaceDetection((1, 1, 12, 15), .95)
                track = FaceTrack(7, detection.bbox, .95, "GOOD", (), frame.timestamp_ms)
                identity = TrackIdentity(7, 0, "member_001", .9, "MATCHED", 5)
                return FaceAnalysis((detection,), (track,), (identity,), stage=2)

        report = self.run_faces(MatchedPipeline(), stage=2)
        self.assertEqual(report["status"], "completed")
        self.assertEqual(report["mode"], "members_headless")
        self.assertEqual(report["vision"]["member_match_observations"], 8)
        self.assertEqual(report["vision"]["liveness_status"], "NOT_IMPLEMENTED")
        self.assertEqual(report["commands_emitted"], 0)
        records = [json.loads(line) for line in self.path.read_text().splitlines()]
        self.assertTrue(all(r["stage"] == 2 and r["decision"] == "DENY" and
                            r["auth_status"] == "LOCKED" for r in records))
        observations = [r for r in records if r["event"] == "face_frame"]
        self.assertTrue(all(r["identities"][0]["identity"] == "member_001" for r in observations))
        self.assertNotIn("embedding", self.path.read_text())
        self.assertTrue(self.source.closed)

    def test_multiface_analysis_is_audited_without_ever_granting_authorization(self):
        class Pipeline:
            def process(self, frame):
                detection = FaceDetection((1, 1, 12, 15), .95)
                track = FaceTrack(7, detection.bbox, .95, "GOOD", (), frame.timestamp_ms)
                return FaceAnalysis((detection,), (track,))

        report = self.run_faces(Pipeline())
        self.assertEqual(report["status"], "completed")
        self.assertEqual(report["vision"]["frames_processed"], 8)
        self.assertEqual(report["vision"]["max_faces_in_frame"], 1)
        self.assertEqual(report["vision"]["track_ids_seen"], [7])
        self.assertEqual(report["commands_emitted"], 0)
        self.assertTrue(self.source.closed)
        records = [json.loads(line) for line in self.path.read_text().splitlines()]
        self.assertTrue(all(r["stage"] == 1 and r["decision"] == "DENY" for r in records))
        self.assertEqual(sum(r["event"] == "face_frame" for r in records), 8)

    def test_inference_error_stops_and_releases_camera(self):
        class BrokenPipeline:
            def process(self, frame):
                raise VisionError("inference failed")

        report = self.run_faces(BrokenPipeline())
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["vision"]["frames_processed"], 0)
        self.assertEqual(self.source.reads, 1)
        self.assertTrue(self.source.closed)
        self.assertEqual(report["auth_status"], "LOCKED")

    def test_recovered_display_id_has_new_epoch_but_no_authorization(self):
        class RecoveredPipeline:
            def process(self, frame):
                detection = FaceDetection((1, 1, 12, 15), .95)
                track = FaceTrack(7, detection.bbox, .95, "UNCERTAIN", ("TRACK_RECOVERED",),
                                  frame.timestamp_ms, tracking_status="REACQUIRED", continuity_epoch=1)
                return FaceAnalysis((detection,), (track,))

        report = self.run_faces(RecoveredPipeline())
        events = [json.loads(line) for line in self.path.read_text().splitlines()]
        frame_events = [event for event in events if event["event"] == "face_frame"]
        self.assertTrue(frame_events)
        self.assertTrue(all(event["tracks"][0]["continuity_epoch"] == 1 for event in frame_events))
        self.assertTrue(all(event["decision"] == "DENY" and event["auth_status"] == "LOCKED"
                            for event in frame_events))
        self.assertEqual(report["commands_emitted"], 0)

    def test_model_initialization_error_occurs_before_camera_acquisition(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "init-failure.jsonl"
            acquired = []

            def broken_factory(config):
                raise VisionError("model unavailable")

            with EventLog(path, stage=1) as log:
                report = run_capture(load_config(DEFAULT_FACE_CONFIG), 1, False, log,
                                     source_factory=lambda **_: acquired.append(True),
                                     pipeline_factory=broken_factory)
            self.assertEqual(report["status"], "failed")
            self.assertEqual(acquired, [])
            self.assertEqual(report["commands_emitted"], 0)
