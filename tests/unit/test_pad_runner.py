"""EXAMPLE_ONLY injected measurements; these tests establish no PAD accuracy."""

from dataclasses import replace
import json
import unittest
from unittest.mock import Mock

import numpy as np

from evaluation.pad_runner import run_trial
from src.config import DEFAULT_LIVENESS_CONFIG, load_config
from src.core.types import FaceDetection, Frame, PADResult


class Clock:
    def __init__(self):
        self.value = 0

    def __call__(self):
        self.value += .02
        return self.value


class Source:
    def __init__(self, clock):
        self.clock = clock
        self.frames = 0
        self.closed = False

    def open(self):
        self.closed = False

    def read(self):
        self.clock.value += .35
        self.frames += 1
        return Frame(self.frames, round(self.clock.value * 1000), np.zeros((80, 80, 3), np.uint8))

    def close(self):
        self.closed = True


class PADRunnerTests(unittest.TestCase):
    def setUp(self):
        self.config = replace(load_config(DEFAULT_LIVENESS_CONFIG), warmup_frames=0)
        self.clock = Clock()
        self.source = Source(self.clock)
        self.face = FaceDetection((20, 20, 40, 40), .99)
        self.detector = Mock()
        self.detector.detect.return_value = [self.face]
        self.pad = Mock()
        self.pad.check.return_value = PADResult("SPOOF", .1, "SPOOF_THRESHOLD_MET")
        self.spec = dict(run_id="EXAMPLE_ONLY", trial_id="T03_P01_001", person_id="P01",
                         ground_truth="SPOOF", attack_type="PHONE_PHOTO", lighting="normal",
                         distance_cm=60, angle_deg=0, display_device="example_phone",
                         source_id="EXAMPLE_ONLY", phase="pilot", duration_seconds=5,
                         notes="EXAMPLE_ONLY", repeat_of="")

    def run_example(self, **kwargs):
        return run_trial(self.config, self.spec, source=self.source, detector=self.detector,
                         pad=self.pad, clock=self.clock, display_factory=None, countdown_seconds=0,
                         **kwargs)

    def test_real_adapter_contract_is_identity_independent_and_retains_final_score(self):
        trial, frames = self.run_example()
        self.assertEqual(trial["final_decision"], "SPOOF")
        self.assertTrue(trial["valid_processed"])
        self.assertFalse(trial["ever_accepted_live"])
        self.assertTrue(self.source.closed)
        self.assertGreater(len(frames), 1)
        self.assertEqual(trial["frames_processed"], len(frames))
        self.assertAlmostEqual(trial["avg_fps"], len(frames) / trial["measured_seconds"])
        self.assertTrue(all(f["pipeline_ms"] >= f["inference_ms"] >= 0 for f in frames))
        # No membership, identity or enrollment field enters the real PAD call.
        self.assertEqual(self.pad.check.call_args.args[1], self.face)

    def test_transient_live_sticky_survives_final_spoof(self):
        self.pad.check.side_effect = [PADResult("LIVE", .99, "LIVE_THRESHOLD_MET")] + [
            PADResult("SPOOF", .01, "SPOOF_THRESHOLD_MET")] * 50
        trial, _ = self.run_example()
        self.assertEqual(trial["final_decision"], "SPOOF")
        self.assertTrue(trial["ever_accepted_live"])

    def test_no_face_is_nonresponse_never_passes(self):
        self.detector.detect.return_value = []
        trial, frames = self.run_example()
        self.assertEqual(trial["final_decision"], "NO_FACE")
        self.assertFalse(trial["valid_processed"])
        self.assertFalse(trial["ever_accepted_live"])
        self.pad.check.assert_not_called()
        self.assertTrue(all(f["inference_ms"] is None for f in frames))

    def test_uncertain_is_not_binary_even_with_score(self):
        self.pad.check.return_value = PADResult("UNCERTAIN", .5, "INCONCLUSIVE_SCORE")
        trial, frames = self.run_example()
        self.assertEqual(trial["final_decision"], "UNKNOWN")
        self.assertFalse(trial["valid_processed"])
        self.assertFalse(trial["ever_accepted_live"])
        self.assertTrue(all(f["inference_ms"] is not None for f in frames))

    def test_unscored_context_has_no_inference_timing_sample(self):
        self.pad.check.return_value = PADResult("UNCERTAIN", None, "INSUFFICIENT_CONTEXT")
        trial, frames = self.run_example()
        self.assertFalse(trial["valid_processed"])
        self.assertTrue(all(f["inference_ms"] is None for f in frames))

    def test_any_multiface_contaminates_trial_keeps_prior_acceptance(self):
        self.detector.detect.side_effect = [[self.face], [self.face, self.face]] + [[self.face]] * 50
        self.pad.check.return_value = PADResult("LIVE", .99, "LIVE_THRESHOLD_MET")
        trial, _ = self.run_example()
        self.assertEqual(trial["final_decision"], "UNKNOWN")
        self.assertFalse(trial["valid_processed"])
        self.assertTrue(trial["ever_accepted_live"])
        self.assertIn("MULTI_FACE", trial["notes"])

    def test_model_error_retains_prior_live_and_closes(self):
        self.pad.check.side_effect = [PADResult("LIVE", .99, "LIVE_THRESHOLD_MET"), RuntimeError("model failed")]
        trial, frames = self.run_example()
        self.assertEqual(trial["final_decision"], "ERROR")
        self.assertFalse(trial["valid_processed"])
        self.assertTrue(trial["ever_accepted_live"])
        self.assertEqual(len(frames), 1)
        self.assertTrue(self.source.closed)
        self.assertIn("model failed", trial["notes"])

    def test_invalid_live_score_fails_closed(self):
        for score in (None, float("nan"), float("inf"), -1, 2, True):
            with self.subTest(score=score):
                self.pad.check.return_value = PADResult("LIVE", score, "malformed")
                trial, _ = self.run_example()
                self.assertEqual(trial["final_decision"], "ERROR")
                self.assertFalse(trial["ever_accepted_live"])

    def test_each_trial_resets_sticky_flag(self):
        self.pad.check.return_value = PADResult("LIVE", .99, "LIVE_THRESHOLD_MET")
        first, _ = self.run_example()
        self.detector.detect.return_value = []
        second, _ = self.run_example()
        self.assertTrue(first["ever_accepted_live"])
        self.assertFalse(second["ever_accepted_live"])
        self.assertEqual(second["final_decision"], "NO_FACE")

    def test_countdown_does_not_score_or_accept(self):
        trial, frames = run_trial(self.config, self.spec, source=self.source,
                                  detector=self.detector, pad=self.pad, clock=self.clock,
                                  display_factory=None, countdown_seconds=3)
        self.assertGreater(self.source.frames, len(frames))
        self.assertEqual(self.pad.check.call_count, len(frames))
        self.assertGreaterEqual(frames[0]["timestamp_ms"], 3000)
        self.assertGreaterEqual(trial["measured_seconds"], 5)

    def test_ui_abort_and_cleanup_failure_both_retained(self):
        ui = Mock()
        ui.show.return_value = False
        self.source.close = Mock(side_effect=RuntimeError("release failed"))
        trial, _ = run_trial(self.config, self.spec, source=self.source,
                              detector=self.detector, pad=self.pad, clock=self.clock,
                              display_factory=lambda: ui, countdown_seconds=0)
        self.assertEqual(trial["final_decision"], "ERROR")
        self.assertIn("OPERATOR_ABORT", trial["notes"])
        self.assertIn("release failed", trial["notes"])
        ui.close.assert_called_once()

    def test_initialization_failure_is_retained_and_source_closed(self):
        self.source.open = Mock(side_effect=RuntimeError("camera unavailable"))
        trial, frames = self.run_example()
        self.assertEqual(trial["final_decision"], "ERROR")
        self.assertEqual(frames, [])
        self.assertTrue(self.source.closed)

    def test_records_reported_camera_and_observed_sizes_without_assuming_request(self):
        def info():
            return {"requested": {"width": 640, "height": 480, "fps": 30},
                    "reported": {"width": 80., "height": 80., "fps": 15.},
                    "backend": {"requested": "auto", "reported": "EXAMPLE_BACKEND"},
                    "is_open": not self.source.closed, "warnings": ["EXAMPLE_ONLY: size request rejected"]}

        self.source.info = Mock(side_effect=info)
        result, _ = self.run_example()
        metadata = json.loads(result["camera_metadata_json"])
        self.assertEqual(metadata["requested"]["width"], self.config.camera.width)
        self.assertEqual(metadata["source_info"]["reported"]["width"], 80.)
        self.assertEqual(metadata["source_info"]["reported"]["fps"], 15.)
        self.assertEqual(metadata["actual_frame_sizes"], [[80, 80]])
        self.assertFalse(metadata["source_info"]["is_open"])
        self.assertIn("size request rejected", metadata["source_info"]["warnings"][0])
        self.assertEqual(metadata["source_info_status"], "REPORTED")
        self.assertEqual(self.source.info.call_count, 2)

    def test_missing_optional_source_info_is_explicitly_unknown(self):
        result, _ = self.run_example()
        metadata = json.loads(result["camera_metadata_json"])
        self.assertEqual(metadata["source_info_status"], "NOT_EXPOSED")
        self.assertIsNone(metadata["source_info"])
        self.assertEqual(metadata["actual_frame_sizes"], [[80, 80]])
        self.assertEqual(result["final_decision"], "SPOOF")

    def test_malformed_camera_metadata_fails_closed_and_cleanup_still_runs(self):
        for snapshot in ({"fps": float("nan")}, {"image": np.zeros((2, 2))}, "not metadata"):
            with self.subTest(snapshot=type(snapshot).__name__):
                self.source.info = Mock(return_value=snapshot)
                result, frames = self.run_example()
                self.assertEqual(result["final_decision"], "ERROR")
                self.assertFalse(result["ever_accepted_live"])
                self.assertEqual(frames, [])
                self.assertTrue(self.source.closed)
                self.assertEqual(json.loads(result["camera_metadata_json"])["source_info_status"], "ERROR")

    def test_clock_rollback_at_loop_boundary_is_error_not_a_longer_trial(self):
        real_detect = self.detector.detect

        def roll_back_after_first_frame(row):
            if row["frame_idx"] == 0:
                self.clock.value -= .10

        self.pad.check.return_value = PADResult("LIVE", .99, "LIVE_THRESHOLD_MET")
        result, frames = self.run_example(on_frame=roll_back_after_first_frame)
        self.assertEqual(result["final_decision"], "ERROR")
        self.assertTrue(result["ever_accepted_live"])
        self.assertEqual(len(frames), 1)
        self.assertIn("clock moved backwards", result["notes"])
        self.assertIsNone(result["measured_seconds"])
        self.assertIsNone(result["decision_latency_ms"])
        self.assertIsNone(result["avg_fps"])
        self.assertTrue(self.source.closed)
        self.assertEqual(real_detect.call_count, 1)

    def test_clock_failure_and_source_release_failure_still_close_ui(self):
        ui = Mock()
        ui.show.return_value = True

        def clock_failure_after_frame(row):
            self.clock.value = float("nan")

        self.source.close = Mock(side_effect=RuntimeError("release failed"))
        result, frames = run_trial(self.config, self.spec, source=self.source,
                                  detector=self.detector, pad=self.pad, clock=self.clock,
                                  display_factory=lambda: ui, countdown_seconds=0,
                                  on_frame=clock_failure_after_frame)
        self.assertEqual(result["final_decision"], "ERROR")
        self.assertEqual(len(frames), 1)
        self.assertIn("non-finite", result["notes"])
        self.assertIn("release failed", result["notes"])
        self.assertIsNone(result["measured_seconds"])
        self.assertIsNone(result["avg_fps"])
        self.source.close.assert_called_once()
        ui.close.assert_called_once()

    def test_countdown_clock_failure_records_error_and_closes_before_any_inference(self):
        self.clock.value = float("inf")
        result, frames = self.run_example()
        self.assertEqual(result["final_decision"], "ERROR")
        self.assertEqual(frames, [])
        self.assertFalse(result["ever_accepted_live"])
        self.assertIsNone(result["decision_latency_ms"])
        self.assertIsNone(result["avg_fps"])
        self.pad.check.assert_not_called()
        self.assertTrue(self.source.closed)


if __name__ == "__main__":
    unittest.main()
