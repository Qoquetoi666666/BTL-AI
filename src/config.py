"""Load one validated laptop configuration; paths are relative to the project."""

from dataclasses import dataclass
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "config/laptop.yaml"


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
class AppConfig:
    camera: CameraConfig
    window_title: str
    mirror: bool
    duration_seconds: float
    warmup_frames: int
    log_directory: Path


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


def load_config(path: Path = DEFAULT_CONFIG) -> AppConfig:
    try:
        import yaml
    except ImportError as exc:
        raise ConfigError("Thiếu PyYAML: cài requirements-laptop.txt trong .venv") from exc
    try:
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ConfigError(f"Không đọc được cấu hình {path}: {exc}") from exc
    root = _mapping(raw, "config", {"stage", "camera", "preview", "benchmark", "logging"})
    if type(root["stage"]) is not int or root["stage"] != 0:
        raise ConfigError("Bản hiện tại chỉ hỗ trợ stage: 0")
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
    )
