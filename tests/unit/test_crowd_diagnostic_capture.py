"""Privacy bounds and cleanup for explicitly consented diagnostic acquisition."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np

from src.config import ROOT, load_config
from src.core.types import Frame
from tools import capture_crowd_diagnostic as diagnostic


class CrowdDiagnosticCaptureTests(unittest.TestCase):
    def test_no_consent_never_opens_camera_or_creates_files(self):
        with patch.object(diagnostic, 'WebcamSource') as source:
            with self.assertRaisesRegex(ValueError, 'consent'):
                diagnostic.capture(ROOT/'config/crowd_huan_only.yaml', False)
            source.assert_not_called()

    def test_uniform_capture_keeps_unusable_frames_bounded_and_can_delete_images(self):
        cfg = load_config(ROOT/'config/crowd_huan_only.yaml')
        clock = [0.]
        source = Mock()
        source.info.return_value = {'is_open': False}
        raw = np.zeros((48, 64, 3), np.uint8)

        def read():
            clock[0] += .2
            return Frame(round(clock[0]*5), round(clock[0]*1000), raw)

        source.read.side_effect = read
        detector, tracker, ui = Mock(), Mock(), Mock()
        detector.detect.return_value = []  # Selection must not depend on a face or PAD score.
        tracker.update.return_value = []
        ui.show.return_value = True
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(diagnostic, 'ROOT', Path(directory)), \
                    patch.object(diagnostic, 'load_config', return_value=cfg), \
                    patch.object(diagnostic, 'WebcamSource', return_value=source), \
                    patch.object(diagnostic, 'FaceDetector', return_value=detector), \
                    patch.object(diagnostic, 'FaceTracker', return_value=tracker), \
                    patch.object(diagnostic, 'OverlayUI', return_value=ui), \
                    patch.object(diagnostic.time, 'monotonic', side_effect=lambda: clock[0]):
                saved = diagnostic.capture(ROOT/'config/crowd_huan_only.yaml', True)
                index = json.loads((saved/'index.json').read_text())
                self.assertEqual(len(index['images']), 10)
                self.assertEqual(len(list(saved.glob('*.png'))), 10)
                self.assertTrue(all(not row['detections'] for row in index['images']))
                self.assertTrue(all((saved/row['file']).stat().st_mode & 0o777 == 0o600 for row in index['images']))
                source.close.assert_called_once()
                ui.close.assert_called_once()
                diagnostic.delete_images(saved)
                self.assertFalse(list(saved.glob('*.png')))
                self.assertTrue((saved/'index.json').exists())

    def test_delete_refuses_arbitrary_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, 'dedicated'):
                diagnostic.delete_images(directory)


if __name__ == '__main__':
    unittest.main()
