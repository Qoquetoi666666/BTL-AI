"""CLI for webcam, tracking and open-set identity; motor authorization stays locked."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from uuid import uuid4

from src.config import DEFAULT_CONFIG, DEFAULT_FACE_CONFIG, DEFAULT_MEMBER_CONFIG, ConfigError, load_config
from src.diagnostics import environment_report
from src.event_log import EventLog, write_json


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="BTL AI — webcam và phát hiện nhiều khuôn mặt")
    parser.add_argument("mode", choices=("preview", "benchmark", "doctor", "faces", "members"), nargs="?", default="preview")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--seconds", type=float, help="Thời gian chạy > 0; mặc định từ YAML")
    parser.add_argument("--headless", action="store_true", help="Chạy faces/members không mở cửa sổ")
    args = parser.parse_args(argv)
    if args.mode == "doctor":
        print(json.dumps(environment_report(), ensure_ascii=False, indent=2))
        return 0
    try:
        defaults = {"faces": DEFAULT_FACE_CONFIG, "members": DEFAULT_MEMBER_CONFIG}
        config_path = args.config or defaults.get(args.mode, DEFAULT_CONFIG)
        config = load_config(config_path)
        expected_stage = {"faces": 1, "members": 2}.get(args.mode, 0)
        if config.stage != expected_stage:
            raise ConfigError(f"Chế độ {args.mode} cần config stage: {expected_stage}")
        if args.headless and args.mode not in ("faces", "members"):
            raise ConfigError("--headless dùng với faces/members; benchmark đã không mở cửa sổ")
        from src.session import run_capture

        session_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid4().hex[:8]
        log_path = config.log_directory / f"{session_id}.jsonl"
        summary_path = config.log_directory / f"{session_id}.json"
        with EventLog(log_path, stage=config.stage) as log:
            result = run_capture(config, args.seconds if args.seconds is not None else config.duration_seconds,
                                 args.mode == "preview" or (args.mode in ("faces", "members") and not args.headless), log)
        result["environment"] = environment_report()
        result["environment"]["camera_access"] = "OPENED" if result["camera"] is not None else "NOT_OPENED"
        result["session_id"] = session_id
        result["config_path"] = str(config_path.resolve())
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
