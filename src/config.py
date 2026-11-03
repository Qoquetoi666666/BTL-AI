"""Load one validated laptop configuration; paths are relative to the project."""

from dataclasses import dataclass
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "config/laptop.yaml"
DEFAULT_FACE_CONFIG = ROOT / "config/faces.yaml"
DEFAULT_MEMBER_CONFIG = ROOT / "config/members.yaml"


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class CameraConfig:
    device: int
    backend: str
    width: int
    height: int
    fps: float


@dataclass(frozen=True)
class FaceDetectorConfig:
    model_path: Path
    model_sha256: str
    score_threshold: float
    nms_threshold: float
    top_k: int
    min_face_size: int
    min_blur_variance: float
    min_quality_score: float


@dataclass(frozen=True)
class TrackerConfig:
    min_iou: float
    ambiguity_margin: float
    max_missing_ms: int
    reacquire_max_ms: int = 0
    reacquire_min_iou: float = .5


@dataclass(frozen=True)
class RecognitionConfig:
    model_path: Path
    model_sha256: str
    database_path: Path
    allowed_member_ids: tuple[str, ...]
    similarity_threshold: float
    match_margin: float
    stable_frames: int
    max_templates_per_member: int


@dataclass(frozen=True)
class EnrollmentConfig:
    samples_per_pose: int
    sample_interval_ms: int
    duplicate_cosine_threshold: float
    min_subject_similarity: float
    yaw_threshold: float
    timeout_seconds: float


@dataclass(frozen=True)
class AppConfig:
    camera: CameraConfig
    window_title: str
    mirror: bool
    duration_seconds: float
    warmup_frames: int
    log_directory: Path
    stage: int = 0
    face_detector: FaceDetectorConfig | None = None
    tracker: TrackerConfig | None = None
    recognition: RecognitionConfig | None = None
    enrollment: EnrollmentConfig | None = None


def _mapping(value: Any, name: str, keys: set[str]) -> dict:
    if not isinstance(value, dict) or set(value) != keys:
        raise ConfigError(f"{name} phải có đúng các khóa: {', '.join(sorted(keys))}")
    return value


def _integer(value: Any, name: str, minimum: int) -> int:
    if type(value) is not int or value < minimum:
        raise ConfigError(f"{name} phải là số nguyên >= {minimum}")
    return value


def _positive(value: Any, name: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
        raise ConfigError(f"{name} phải là số hữu hạn > 0")
    return float(value)


def _ratio(value: Any, name: str, allow_zero: bool = False) -> float:
    if (type(value) not in (int, float) or not math.isfinite(value)
            or value > 1 or value < 0 or (value == 0 and not allow_zero)):
        raise ConfigError(f"{name} phải nằm trong {'[0, 1]' if allow_zero else '(0, 1]'}")
    return float(value)


def load_config(path: Path = DEFAULT_CONFIG) -> AppConfig:
    try:
        import yaml
    except ImportError as exc:
        raise ConfigError("Thiếu PyYAML: cài requirements-laptop.txt trong .venv") from exc
    try:
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ConfigError(f"Không đọc được cấu hình {path}: {exc}") from exc
    if not isinstance(raw, dict) or type(raw.get("stage")) is not int or raw["stage"] not in (0, 1, 2):
        raise ConfigError("Bản hiện tại chỉ hỗ trợ stage: 0, 1 hoặc 2")
    keys = {"stage", "camera", "preview", "benchmark", "logging"}
    if raw["stage"] >= 1:
        keys |= {"face_detector", "tracker"}
    if raw["stage"] == 2:
        keys |= {"recognition", "enrollment"}
    root = _mapping(raw, "config", keys)
    camera = _mapping(root["camera"], "camera", {"device", "backend", "width", "height", "fps"})
    backend = camera["backend"]
    if not isinstance(backend, str) or backend not in {"auto", "v4l2", "dshow", "msmf", "avfoundation"}:
        raise ConfigError("camera.backend phải là auto/v4l2/dshow/msmf/avfoundation")
    preview = _mapping(root["preview"], "preview", {"window_title", "mirror"})
    if not isinstance(preview["window_title"], str) or not preview["window_title"].strip():
        raise ConfigError("preview.window_title phải là chuỗi không rỗng")
    if type(preview["mirror"]) is not bool:
        raise ConfigError("preview.mirror phải là true/false")
    benchmark = _mapping(root["benchmark"], "benchmark", {"duration_seconds", "warmup_frames"})
    logging = _mapping(root["logging"], "logging", {"directory"})
    if not isinstance(logging["directory"], str) or not logging["directory"].strip():
        raise ConfigError("logging.directory phải là đường dẫn không rỗng")
    log_directory = Path(logging["directory"])
    if not log_directory.is_absolute():
        log_directory = ROOT / log_directory
    face_config = None
    tracker_config = None
    if root["stage"] >= 1:
        face = _mapping(root["face_detector"], "face_detector", {
            "model_path", "model_sha256", "score_threshold", "nms_threshold", "top_k",
            "min_face_size", "min_blur_variance", "min_quality_score",
        })
        if not isinstance(face["model_path"], str) or not face["model_path"].strip():
            raise ConfigError("face_detector.model_path phải là đường dẫn không rỗng")
        digest = face["model_sha256"]
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ConfigError("face_detector.model_sha256 phải là SHA256 hex 64 ký tự viết thường")
        model_path = Path(face["model_path"])
        if not model_path.is_absolute():
            model_path = ROOT / model_path
        quality_score = _ratio(face["min_quality_score"], "face_detector.min_quality_score")
        score_threshold = _ratio(face["score_threshold"], "face_detector.score_threshold")
        if quality_score < score_threshold:
            raise ConfigError("min_quality_score phải >= score_threshold")
        face_config = FaceDetectorConfig(
            model_path, digest, score_threshold,
            _ratio(face["nms_threshold"], "face_detector.nms_threshold"),
            _integer(face["top_k"], "face_detector.top_k", 1),
            _integer(face["min_face_size"], "face_detector.min_face_size", 1),
            _positive(face["min_blur_variance"], "face_detector.min_blur_variance"),
            quality_score,
        )
        tracker = root["tracker"]
        required = {"min_iou", "ambiguity_margin", "max_missing_ms"}
        optional = {"reacquire_max_ms", "reacquire_min_iou"}
        if not isinstance(tracker, dict) or not required <= set(tracker) or set(tracker) - required - optional:
            raise ConfigError("tracker cần min_iou, ambiguity_margin, max_missing_ms; tùy chọn reacquire_max_ms/reacquire_min_iou")
        tracker_config = TrackerConfig(
            _ratio(tracker["min_iou"], "tracker.min_iou"),
            _ratio(tracker["ambiguity_margin"], "tracker.ambiguity_margin", allow_zero=True),
            _integer(tracker["max_missing_ms"], "tracker.max_missing_ms", 0),
            _integer(tracker.get("reacquire_max_ms", 0), "tracker.reacquire_max_ms", 0),
            _ratio(tracker.get("reacquire_min_iou", .5), "tracker.reacquire_min_iou"),
        )
        if tracker_config.reacquire_max_ms > tracker_config.max_missing_ms:
            raise ConfigError("tracker.reacquire_max_ms phải <= max_missing_ms")
        if tracker_config.reacquire_max_ms and tracker_config.reacquire_min_iou < tracker_config.min_iou:
            raise ConfigError("reacquire_min_iou phải >= min_iou khi bật phục hồi")
    recognition_config = None
    enrollment_config = None
    if root["stage"] == 2:
        recognition = _mapping(root["recognition"], "recognition", {
            "model_path", "model_sha256", "database_path", "allowed_member_ids",
            "similarity_threshold", "match_margin", "stable_frames", "max_templates_per_member",
        })
        paths = {}
        for key in ("model_path", "database_path"):
            value = recognition[key]
            if not isinstance(value, str) or not value.strip():
                raise ConfigError(f"recognition.{key} phải là đường dẫn không rỗng")
            paths[key] = Path(value) if Path(value).is_absolute() else ROOT / value
        digest = recognition["model_sha256"]
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ConfigError("recognition.model_sha256 phải là SHA256 hex 64 ký tự viết thường")
        members = recognition["allowed_member_ids"]
        if not isinstance(members, list) or members != ["member_001"]:
            raise ConfigError("Hiện tại chỉ cho phép đăng ký member_001; không thêm outsiders")
        threshold = _ratio(recognition["similarity_threshold"], "recognition.similarity_threshold")
        margin = _ratio(recognition["match_margin"], "recognition.match_margin", allow_zero=True)
        if threshold + margin > 1:
            raise ConfigError("similarity_threshold + match_margin phải <= 1")
        recognition_config = RecognitionConfig(
            paths["model_path"], digest, paths["database_path"], tuple(members), threshold, margin,
            _integer(recognition["stable_frames"], "recognition.stable_frames", 1),
            _integer(recognition["max_templates_per_member"], "recognition.max_templates_per_member", 1),
        )
        enrollment = _mapping(root["enrollment"], "enrollment", {
            "samples_per_pose", "sample_interval_ms", "duplicate_cosine_threshold",
            "min_subject_similarity", "yaw_threshold", "timeout_seconds",
        })
        enrollment_config = EnrollmentConfig(
            _integer(enrollment["samples_per_pose"], "enrollment.samples_per_pose", 1),
            _integer(enrollment["sample_interval_ms"], "enrollment.sample_interval_ms", 1),
            _ratio(enrollment["duplicate_cosine_threshold"], "enrollment.duplicate_cosine_threshold"),
            _ratio(enrollment["min_subject_similarity"], "enrollment.min_subject_similarity"),
            _positive(enrollment["yaw_threshold"], "enrollment.yaw_threshold"),
            _positive(enrollment["timeout_seconds"], "enrollment.timeout_seconds"),
        )
        if enrollment_config.samples_per_pose * 3 > recognition_config.max_templates_per_member:
            raise ConfigError("Tổng mẫu enrollment phải <= max_templates_per_member")
    return AppConfig(
        camera=CameraConfig(
            _integer(camera["device"], "camera.device", 0), backend,
            _integer(camera["width"], "camera.width", 1),
            _integer(camera["height"], "camera.height", 1),
            _positive(camera["fps"], "camera.fps"),
        ),
        window_title=preview["window_title"], mirror=preview["mirror"],
        duration_seconds=_positive(benchmark["duration_seconds"], "benchmark.duration_seconds"),
        warmup_frames=_integer(benchmark["warmup_frames"], "benchmark.warmup_frames", 0),
        log_directory=log_directory,
        stage=root["stage"], face_detector=face_config, tracker=tracker_config,
        recognition=recognition_config, enrollment=enrollment_config,
    )
