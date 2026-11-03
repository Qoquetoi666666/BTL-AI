"""A camera measurement window; native open/read calls can outlast its duration."""

from dataclasses import asdict
import math
import time
from typing import Callable

from src.camera.webcam import WebcamSource
from src.config import AppConfig
from src.event_log import EventLog
from src.ui.overlay import OverlayUI


def percentile(values: list[float], quantile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower, upper = math.floor(position), math.ceil(position)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def run_capture(
    config: AppConfig, duration_seconds: float, preview: bool, log: EventLog,
    source_factory: Callable = WebcamSource,
    ui_factory: Callable = OverlayUI,
    clock: Callable = time.perf_counter,
) -> dict:
    if type(duration_seconds) not in (int, float) or not math.isfinite(duration_seconds) or duration_seconds <= 0:
        raise ValueError("Thời gian đo phải hữu hạn và > 0")
    summary = {
        "stage": 0, "mode": "preview" if preview else "benchmark",
        "status": "failed", "auth_status": "LOCKED", "decision": "DENY",
        "protocol_status": "NOT_CONFIGURED", "commands_emitted": 0,
        "requested_duration_seconds": duration_seconds,
        "warmup_frames_requested": config.warmup_frames, "warmup_frames_read": 0,
        "frames_read": 0, "measured_seconds": None, "measured_fps": None,
        "read_latency_ms": {"p50": None, "p95": None},
        "actual_frame_sizes": [], "camera": None, "errors": [],
        "timestamp_semantics": "Monotonic host arrival after read; not sensor exposure time",
        "latency_semantics": "Time spent in read(), not camera-to-command latency",
    }
    source = None
    ui = None
    started = None
    finished = None
    read_times = []
    sizes = set()
    log.write("session_start", mode=summary["mode"], camera_requested=asdict(config.camera))
    try:
        source = source_factory(**asdict(config.camera))
        source.open()
        summary["camera"] = source.info()
        log.write("camera_opened", camera=summary["camera"])
        if preview:
            ui = ui_factory(config.window_title, config.mirror)
        for _ in range(config.warmup_frames):
            source.read()
            summary["warmup_frames_read"] += 1
        started = clock()
        while clock() - started < duration_seconds:
            before = clock()
            frame = source.read()
            after = clock()
            read_times.append((after - before) * 1000)
            summary["frames_read"] += 1
            sizes.add((frame.image.shape[1], frame.image.shape[0]))
            elapsed = after - started
            fps = summary["frames_read"] / elapsed if elapsed > 0 else 0
            if ui is not None and not ui.show(frame, fps):
                summary["status"] = "stopped_by_user"
                break
        else:
            summary["status"] = "completed"
        finished = clock()
        if not read_times:
            raise RuntimeError("Không đọc được frame nào trong khoảng đo")
    except KeyboardInterrupt:
        summary["status"] = "interrupted"
        summary["errors"].append("KeyboardInterrupt")
    except Exception as exc:
        summary["status"] = "failed"
        summary["errors"].append(f"{type(exc).__name__}: {exc}")
    finally:
        if started is not None:
            elapsed = (finished if finished is not None else clock()) - started
            summary["measured_seconds"] = round(elapsed, 6)
            if elapsed > 0 and read_times:
                summary["measured_fps"] = round(len(read_times) / elapsed, 3)
        summary["read_latency_ms"] = {key: percentile(read_times, q) for key, q in (("p50", .5), ("p95", .95))}
        summary["actual_frame_sizes"] = [list(size) for size in sorted(sizes)]
        for resource in (ui, source):
            if resource is not None:
                try:
                    resource.close()
                except Exception as exc:
                    summary["status"] = "failed"
                    summary["errors"].append(f"Cleanup {type(exc).__name__}: {exc}")
        if source is not None:
            # Include warnings produced by read/release after the opening snapshot.
            try:
                summary["camera_after_close"] = source.info()
            except Exception as exc:
                summary["errors"].append(f"Camera diagnostics {type(exc).__name__}: {exc}")
        log.write("session_end", result=summary)
    return summary
