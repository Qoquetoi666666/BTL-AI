from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

import yaml

from src.config import ConfigError, DEFAULT_CONFIG, DEFAULT_FACE_CONFIG, DEFAULT_MEMBER_CONFIG, ROOT, load_config


class ConfigTests(unittest.TestCase):
    def test_default_config_is_webcam_only_with_project_relative_logs(self):
        config = load_config()
        self.assertEqual(config.camera.device, 0)
        self.assertEqual(config.camera.width, 640)
        self.assertEqual(config.log_directory, ROOT / "logs/private")

    def test_rejects_unsafe_or_mistyped_config(self):
        original = yaml.safe_load(DEFAULT_CONFIG.read_text())
        changes = [
            ("camera", "device", -1), ("camera", "device", True),
            ("camera", "width", 0), ("camera", "height", "480"),
            ("camera", "fps", float("inf")), ("camera", "fps", float("nan")),
            ("camera", "backend", "rtsp"), ("camera", "backend", []),
            ("preview", "mirror", "false"), ("preview", "window_title", ""),
            ("benchmark", "duration_seconds", 0), ("benchmark", "warmup_frames", -1),
            ("logging", "directory", None),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.yaml"
            for section, key, value in changes:
                with self.subTest(section=section, key=key, value=value):
                    raw = deepcopy(original)
                    raw[section][key] = value
                    path.write_text(yaml.safe_dump(raw))
                    with self.assertRaises(ConfigError):
                        load_config(path)

    def test_rejects_unknown_keys_instead_of_silent_typo(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.yaml"
            path.write_text(DEFAULT_CONFIG.read_text() + "\ncamrea: {}\n")
            with self.assertRaises(ConfigError):
                load_config(path)

    def test_missing_file_has_readable_error(self):
        with self.assertRaisesRegex(ConfigError, "Không đọc được"):
            load_config(Path("/nonexistent/btl-config.yaml"))

    def test_faces_config_resolves_model_and_keeps_baseline_stage_zero(self):
        config = load_config(DEFAULT_FACE_CONFIG)
        self.assertEqual(config.stage, 1)
        self.assertTrue(config.face_detector.model_path.is_absolute())
        self.assertEqual(len(config.face_detector.model_sha256), 64)
        self.assertGreater(config.face_detector.top_k, 1)
        self.assertEqual(load_config().stage, 0)

    def test_rejects_invalid_face_and_tracker_parameters(self):
        original = yaml.safe_load(DEFAULT_FACE_CONFIG.read_text())
        changes = [
            ("face_detector", "score_threshold", 1.1),
            ("face_detector", "nms_threshold", 0),
            ("face_detector", "top_k", 0),
            ("face_detector", "min_face_size", -1),
            ("face_detector", "min_blur_variance", float("nan")),
            ("face_detector", "min_quality_score", .5),
            ("face_detector", "model_sha256", "wrong"),
            ("tracker", "min_iou", 0),
            ("tracker", "ambiguity_margin", 1.1),
            ("tracker", "max_missing_ms", -1),
            ("tracker", "reacquire_max_ms", 501),
            ("tracker", "reacquire_max_ms", -1),
            ("tracker", "reacquire_min_iou", .1),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "faces.yaml"
            for section, key, value in changes:
                with self.subTest(section=section, key=key):
                    raw = deepcopy(original)
                    raw[section][key] = value
                    path.write_text(yaml.safe_dump(raw))
                    with self.assertRaises(ConfigError):
                        load_config(path)

    def test_old_face_config_without_recovery_keys_remains_supported(self):
        raw = yaml.safe_load(DEFAULT_FACE_CONFIG.read_text())
        raw["tracker"].pop("reacquire_max_ms")
        raw["tracker"].pop("reacquire_min_iou")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.yaml"
            path.write_text(yaml.safe_dump(raw))
            self.assertEqual(load_config(path).tracker.reacquire_max_ms, 0)

    def test_member_config_has_only_one_allowed_member_and_private_gallery(self):
        config = load_config(DEFAULT_MEMBER_CONFIG)
        self.assertEqual(config.stage, 2)
        self.assertEqual(config.recognition.allowed_member_ids, ("member_001",))
        self.assertEqual(config.recognition.database_path, ROOT / "data/processed/members.npz")
        self.assertEqual(config.enrollment.samples_per_pose * 3, 30)

    def test_rejects_outsider_enrollment_and_bad_recognition_config(self):
        original = yaml.safe_load(DEFAULT_MEMBER_CONFIG.read_text())
        changes = [
            ("recognition", "allowed_member_ids", ["member_001", "outsider_001"]),
            ("recognition", "model_sha256", "bad"),
            ("recognition", "database_path", ""),
            ("recognition", "similarity_threshold", float("nan")),
            ("recognition", "match_margin", .8),
            ("recognition", "stable_frames", 0),
            ("enrollment", "samples_per_pose", 30),
            ("enrollment", "sample_interval_ms", 0),
            ("enrollment", "min_subject_similarity", 2),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "members.yaml"
            for section, key, value in changes:
                with self.subTest(section=section, key=key):
                    raw = deepcopy(original)
                    raw[section][key] = value
                    path.write_text(yaml.safe_dump(raw))
                    with self.assertRaises(ConfigError):
                        load_config(path)


if __name__ == "__main__":
    unittest.main()
