"""python -m src.app: webcam preview and baseline, with no AI/hardware yet."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from uuid import uuid4

from src.config import DEFAULT_CONFIG, ConfigError, load_config
from src.diagnostics import environment_report
from src.event_log import EventLog, write_json


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="BTL AI — bước 0: webcam và baseline FPS")
    parser.add_argument("mode", choices=("preview", "benchmark", "doctor"), nargs="?", default="preview")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--seconds", type=float, help="Thời gian chạy > 0; mặc định từ YAML")
    args = parser.parse_args(argv)
    if args.mode == "doctor":
        print(json.dumps(environment_report(), ensure_ascii=False, indent=2))
        return 0
    try:
        config = load_config(args.config)
        from src.session import run_capture

        session_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid4().hex[:8]
        log_path = config.log_directory / f"{session_id}.jsonl"
        summary_path = config.log_directory / f"{session_id}.json"
        with EventLog(log_path) as log:
            result = run_capture(config, args.seconds if args.seconds is not None else config.duration_seconds,
                                 args.mode == "preview", log)
        result["environment"] = environment_report()
        result["environment"]["camera_access"] = "OPENED" if result["camera"] is not None else "OPEN_FAILED"
        result["session_id"] = session_id
        result["config_path"] = str(args.config.resolve())
        result["event_log_path"] = str(log_path)
        write_json(summary_path, result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print(f"Báo cáo: {summary_path}")
        return 0 if result["status"] in ("completed", "stopped_by_user") else (130 if result["status"] == "interrupted" else 1)
    except (ConfigError, ValueError, RuntimeError, OSError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
