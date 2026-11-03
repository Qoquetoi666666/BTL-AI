"""Fetch the pinned public detector. Never downloads private face data."""

import hashlib
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "models/public_models"


def main() -> int:
    manifest = json.loads((DIRECTORY / "manifest.json").read_text())
    target = DIRECTORY / manifest["filename"]
    if target.exists():
        content = target.read_bytes()
        if len(content) != manifest["size_bytes"] or hashlib.sha256(content).hexdigest() != manifest["sha256"]:
            raise RuntimeError(f"Model sai checksum: {target}; chuyển file này sang nơi khác trước khi tải lại")
        print(f"Model đã có, SHA256 đúng: {target.name}")
        return 0
    with urllib.request.urlopen(manifest["url"], timeout=30) as response:
        content = response.read(manifest["size_bytes"] + 1)
    if len(content) != manifest["size_bytes"] or hashlib.sha256(content).hexdigest() != manifest["sha256"]:
        raise RuntimeError("Model tải về sai kích thước/SHA256; không sử dụng")
    # Fetch license before publishing either output. Binary is small enough for Git.
    with urllib.request.urlopen(manifest["license_url"], timeout=30) as response:
        license_text = response.read(65536).decode("utf-8")
    if "MIT License" not in license_text or "Shiqi Yu" not in license_text:
        raise RuntimeError("License model không đúng bản MIT đã kiểm tra")
    (DIRECTORY / "LICENSE.YuNet").write_text(license_text, encoding="utf-8")
    temporary = target.with_suffix(".onnx.part")
    try:
        temporary.write_bytes(content)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Đã tải và xác minh: {target.name} ({len(content)} bytes)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Lỗi tải model: {exc}", file=sys.stderr)
        raise SystemExit(1)
