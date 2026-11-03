"""Webcam baseline overlay. No recognition/authentication is implemented yet."""

import os
import subprocess
import sys


_GUI_PROBE = """
import os
if os.name == 'posix':
    import resource
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
import cv2
cv2.namedWindow('BTL_AI_GUI_PREFLIGHT', cv2.WINDOW_NORMAL)
cv2.waitKey(1)
cv2.destroyAllWindows()
"""


def _check_gui() -> None:
    """Keep a native Qt/GTK initialization crash outside the camera process.

    The child receives no camera or image. It uses the same interpreter and
    inherited desktop environment as the preview, with core dumps disabled on
    POSIX. This detects a stale DISPLAY without risking a native abort here.
    """
    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
        raise RuntimeError("Preview cần phiên desktop DISPLAY; dùng benchmark ở môi trường headless")
    try:
        result = subprocess.run(
            [sys.executable, "-c", _GUI_PROBE],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            "Kiểm tra GUI preview quá hạn 5 giây; kiểm tra phiên desktop/DISPLAY hoặc dùng benchmark"
        ) from exc
    except OSError as exc:
        raise RuntimeError(f"Không chạy được kiểm tra GUI preview: {exc}") from exc
    if result.returncode != 0:
        details = (result.stderr or result.stdout or "Không có thông tin từ GUI backend").strip()
        raise RuntimeError(
            f"Preview không khởi tạo được GUI (mã thoát {result.returncode}); "
            f"kiểm tra phiên desktop/DISPLAY hoặc dùng benchmark. {details[:600]}"
        )


class OverlayUI:
    def __init__(self, title: str, mirror: bool):
        _check_gui()
        import cv2

        self.cv2 = cv2
        self.title = title
        self.mirror = mirror
        self.opened = False
        cv2.namedWindow(title, cv2.WINDOW_NORMAL)
        self.opened = True

    def show(self, frame, fps: float) -> bool:
        cv2 = self.cv2
        image = cv2.flip(frame.image, 1) if self.mirror else frame.image.copy()
        lines = [
            "STAGE 0 | WEBCAM BASELINE",
            "LOCKED | DENY | No authorization",
            f"Frame {frame.frame_id} | {image.shape[1]}x{image.shape[0]} | {fps:.1f} FPS",
            "Protocol NOT_CONFIGURED | No motor commands",
            "Q / ESC to quit",
        ]
        for index, line in enumerate(lines):
            cv2.putText(image, line, (10, 24 + 26 * index), cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (0, 0, 255) if index == 1 else (0, 215, 255), 1, cv2.LINE_AA)
        cv2.imshow(self.title, image)
        key = cv2.waitKey(1) & 0xFF
        return key not in (ord("q"), ord("Q"), 27) and cv2.getWindowProperty(self.title, cv2.WND_PROP_VISIBLE) >= 1

    def close(self) -> None:
        if self.opened:
            self.cv2.destroyWindow(self.title)
            self.opened = False
