"""Numeric observations from current source pixels; never inference evidence."""

from src.vision.passive_pad import PassivePAD
from types import SimpleNamespace


def describe_frame(frame, detections, pad_config=None):
    height, width = frame.image.shape[:2]
    faces = []
    for face in detections:
        x1, y1, x2, y2 = face.bbox
        crop = None
        if pad_config is not None:
            cropper = SimpleNamespace(crop_scale=pad_config.crop_scale, min_crop_scale=pad_config.min_crop_scale)
            crop = PassivePAD._context_box(cropper, face.bbox, width, height)
        faces.append(dict(bbox=list(face.bbox), landmarks=[list(p) for p in face.landmarks],
            detector_score=face.confidence, face_size=[x2-x1, y2-y1],
            quality_status=face.quality_status, quality_reasons=list(face.quality_reasons),
            blur=face.blur_score,
            effective_crop_xyxy=None if crop is None else [crop[0],crop[1],crop[2]+1,crop[3]+1],
            effective_scale=None if crop is None else [(crop[2]-crop[0]+1)/(x2-x1),(crop[3]-crop[1]+1)/(y2-y1)]))
    return dict(frame_id=frame.frame_id, timestamp_ms=frame.timestamp_ms,
                actual_image_size=[width,height], detector_ran=True, faces=faces,
                coordinate_space='CURRENT_ORIGINAL_BGR; mirror only in UI')
