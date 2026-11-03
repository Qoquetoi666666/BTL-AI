from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

import yaml

from src.config import ConfigError, DEFAULT_CONFIG, ROOT, load_config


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


if __name__ == "__main__":
    unittest.main()
