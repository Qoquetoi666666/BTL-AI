"""Geometric tracking tests without webcam, model weights or SciPy."""

from dataclasses import replace
import unittest

from src.config import TrackerConfig
from src.core.types import FaceDetection
from src.vision.tracker import FaceTracker


def face(x, y=10, width=30, height=40, **kwargs):
    return FaceDetection((x, y, x + width, y + height), .95, **kwargs)


def visible(tracks):
    return [track for track in tracks if track.tracking_status != "OCCLUDED"]


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.config = TrackerConfig(min_iou=.3, ambiguity_margin=.1, max_missing_ms=100)
        self.tracker = FaceTracker(self.config)

    def test_three_faces_reordered_and_moving_keep_independent_ids(self):
        initial = self.tracker.update([face(150), face(10), face(80)], 0)
        expected = {track.bbox[0]: track.track_id for track in initial}
        for timestamp, positions in ((33, [82, 152, 12]), (66, [14, 84, 154])):
            tracks = self.tracker.update([face(x) for x in positions], timestamp)
            self.assertEqual(len(tracks), 3)
            self.assertEqual(len({track.track_id for track in tracks}), 3)
            for track in tracks:
                self.assertEqual(track.track_id, expected[track.bbox[0] - timestamp // 33 * 2])
                self.assertEqual(track.tracking_status, "ACTIVE")
                self.assertEqual(track.hits, timestamp // 33 + 1)
                self.assertEqual(track.quality_status, "GOOD")

    def test_independent_entry_and_exit_do_not_select_the_biggest_face(self):
        initial = self.tracker.update([face(10), face(100)], 0)
        first_id, second_id = (track.track_id for track in initial)
        tracks = self.tracker.update([face(102), face(210, width=150, height=180)], 20)
        by_id = {track.track_id: track for track in tracks}
        self.assertEqual(by_id[first_id].tracking_status, "OCCLUDED")
        self.assertEqual(by_id[second_id].bbox[0], 102)
        self.assertEqual(by_id[second_id].hits, 2)
        newcomers = [track for track in visible(tracks) if track.track_id != second_id]
        self.assertEqual(len(newcomers), 1)
        self.assertEqual(newcomers[0].hits, 1)
        self.assertNotIn(newcomers[0].track_id, (first_id, second_id))

    def test_overlap_creates_fresh_uncertain_ids_and_preserves_separate_face(self):
        initial = self.tracker.update([face(10, width=40), face(65, width=40), face(200)], 0)
        old_ids = {track.track_id for track in initial[:2]}
        independent_id = initial[2].track_id
        tracks = self.tracker.update([face(35, width=40), face(40, width=40), face(202)], 20)
        active = visible(tracks)
        crossing = [track for track in active if track.track_id != independent_id]
        self.assertEqual(len(crossing), 2)
        self.assertTrue(old_ids.isdisjoint(track.track_id for track in crossing))
        for track in crossing:
            self.assertEqual(track.tracking_status, "AMBIGUOUS")
            self.assertEqual(track.quality_status, "UNCERTAIN")
            self.assertIn("AMBIGUOUS_ASSOCIATION", track.quality_reasons)
        self.assertEqual(next(track for track in active if track.track_id == independent_id).hits, 2)
        self.assertTrue(all(track.tracking_status == "OCCLUDED"
                            for track in tracks if track.track_id in old_ids))

    def test_merged_detection_with_two_equivalent_candidates_does_not_choose_one(self):
        initial = self.tracker.update([face(0, width=40), face(40, width=40)], 0)
        old_ids = {track.track_id for track in initial}
        tracks = self.tracker.update([face(20, width=40)], 10)
        active = visible(tracks)
        self.assertEqual(len(active), 1)
        self.assertNotIn(active[0].track_id, old_ids)
        self.assertEqual(active[0].tracking_status, "AMBIGUOUS")

    def test_one_track_never_matches_two_detections(self):
        initial = self.tracker.update([face(25, width=100)], 0)[0]
        # These detections do not overlap each other, but equally compete for
        # the previous box. Neither inherits its ID through list ordering.
        tracks = self.tracker.update([face(25, width=40), face(85, width=40)], 20)
        active = visible(tracks)
        self.assertEqual(len(active), 2)
        self.assertEqual(len({track.track_id for track in active}), 2)
        self.assertNotIn(initial.track_id, {track.track_id for track in active})
        self.assertTrue(all(track.tracking_status == "AMBIGUOUS" for track in active))

    def test_single_missing_frame_is_uncertain_and_reappearance_is_new_id(self):
        original = self.tracker.update([face(10)], 0)[0]
        missing = self.tracker.update([], 20)
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0].track_id, original.track_id)
        self.assertEqual(missing[0].tracking_status, "OCCLUDED")
        self.assertEqual(missing[0].quality_status, "UNCERTAIN")
        self.assertIn("TRACK_MISSING", missing[0].quality_reasons)
        self.assertEqual(missing[0].last_seen_ms, 0)
        returned = self.tracker.update([face(10)], 30)
        new = visible(returned)[0]
        self.assertNotEqual(new.track_id, original.track_id)
        self.assertEqual(new.hits, 1)
        self.assertEqual(len(returned), 2)

    def test_missing_track_expires_after_ttl_and_id_is_never_reused(self):
        original_id = self.tracker.update([face(10)], 0)[0].track_id
        self.assertEqual(self.tracker.update([], 100)[0].track_id, original_id)
        self.assertEqual(self.tracker.update([], 101), [])
        returned = self.tracker.update([face(10)], 102)
        self.assertGreater(returned[0].track_id, original_id)

    def test_zero_ttl_drops_ghosts_but_not_consecutive_observations(self):
        tracker = FaceTracker(replace(self.config, max_missing_ms=0))
        original_id = tracker.update([face(10)], 0)[0].track_id
        self.assertEqual(tracker.update([face(11)], 20)[0].track_id, original_id)
        self.assertEqual(tracker.update([], 30), [])
        self.assertGreater(tracker.update([face(11)], 40)[0].track_id, original_id)

    def test_detection_quality_is_preserved_without_authentication_claims(self):
        tracks = self.tracker.update([
            face(10, quality_status="UNCERTAIN", quality_reasons=("SMALL_FACE",)),
        ], 0)
        self.assertEqual(tracks[0].quality_status, "UNCERTAIN")
        self.assertEqual(tracks[0].quality_reasons, ("SMALL_FACE",))
        self.assertFalse(hasattr(tracks[0], "identity"))
        self.assertFalse(hasattr(tracks[0], "auth_status"))
        clear = self.tracker.update([face(11)], 10)[0]
        self.assertEqual(clear.track_id, tracks[0].track_id)
        self.assertEqual(clear.quality_status, "GOOD")
        self.assertEqual(clear.quality_reasons, ())

    def test_abrupt_motion_starts_new_track_instead_of_guessing_identity(self):
        original = self.tracker.update([face(10)], 0)[0]
        moved = self.tracker.update([face(500)], 20)
        self.assertNotEqual(visible(moved)[0].track_id, original.track_id)
        self.assertEqual(next(track for track in moved if track.track_id == original.track_id).tracking_status,
                         "OCCLUDED")

    def test_invalid_observations_leave_state_unchanged(self):
        original = self.tracker.update([face(10)], 10)[0]
        invalid = [
            replace(face(10), bbox=(10, 20, 10, 40)),
            replace(face(10), bbox=(30, 20, 10, 40)),
            replace(face(10), bbox=(10, 20, 40)),
            replace(face(10), bbox=(10, float("nan"), 40, 50)),
            replace(face(10), bbox=(10, 20, float("inf"), 50)),
            replace(face(10), bbox=(10, 20, True, 50)),
            replace(face(10), confidence=-.01), replace(face(10), confidence=1.01),
            replace(face(10), confidence=float("nan")),
            replace(face(10), confidence=float("inf")), replace(face(10), confidence=True),
            replace(face(10), quality_status="VERIFIED"),
            replace(face(10), quality_reasons=(None,)), object(),
        ]
        for detection in invalid:
            with self.subTest(detection=detection), self.assertRaises(ValueError):
                self.tracker.update([detection], 20)
        good = self.tracker.update([face(11)], 20)
        self.assertEqual(good[0].track_id, original.track_id)
        self.assertEqual(good[0].hits, 2)

    def test_timestamp_validation_and_equal_milliseconds(self):
        first = self.tracker.update([face(10)], 10)[0]
        for invalid in (-1, 9, True, 11.0, float("nan"), None):
            with self.subTest(timestamp=invalid), self.assertRaises(ValueError):
                self.tracker.update([face(11)], invalid)
        self.assertEqual(self.tracker.update([face(11)], 10)[0].track_id, first.track_id)
        self.tracker.update([], 10)
        self.assertNotEqual(visible(self.tracker.update([face(11)], 10))[0].track_id, first.track_id)

    def test_invalid_config_is_rejected_for_direct_api_users(self):
        changes = [
            {"min_iou": 0}, {"min_iou": 1.1}, {"min_iou": float("nan")},
            {"min_iou": True}, {"ambiguity_margin": -.1},
            {"ambiguity_margin": float("inf")}, {"ambiguity_margin": 1.1},
            {"max_missing_ms": -1}, {"max_missing_ms": 1.5}, {"max_missing_ms": True},
        ]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ValueError):
                FaceTracker(replace(self.config, **change))


if __name__ == "__main__":
    unittest.main()
