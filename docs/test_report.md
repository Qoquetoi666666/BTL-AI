# Kết quả bước 0 — 03/11/2026

**41/41 kiểm thử tự động đạt; chưa nghiệm thu webcam thật.** Không có số
liệu nhận diện mặt, PAD, cử chỉ, SPI hoặc bằng chứng đạt mốc điểm. Chưa sang bước 1
theo điều kiện chặn tại mục 13 của [AGENTS.md](../AGENTS.md).

## Môi trường thực chạy

- Ubuntu 26.04 LTS x86_64 (đọc `/etc/os-release`); kernel được Python báo `7.0.0-38-generic`; 8 CPU logic.
- `.venv`: Python 3.12.15, OpenCV 4.13.0.92, NumPy 2.4.2, PyYAML 6.0.3.
- Python hệ thống khi bắt đầu: 3.14.4; chưa có OpenCV/NumPy. Thư viện được cài
  trong `.venv`, không sửa Python hệ thống.
- `nvidia-smi` không có trong PATH. Chưa benchmark GPU, không kết luận máy không có GPU.
- Sandbox không thấy `/dev/video*`. Khi cấp khả năng truy cập thiết bị rộng hơn,
  `v4l2-ctl --list-devices` thấy **HP TrueVision HD Camera**: video0 cho Video Capture,
  video1 cho Metadata Capture. Driver báo MJPG 640×360, 30 FPS tại thời điểm chẩn đoán;
  đây là thông tin driver, **không phải kích thước/FPS đã đo bằng frame thực**.

## Kiểm thử đã chạy

| Phép thử | Lệnh/kết quả | Bằng chứng |
|---|---|---|
| Tự động, dùng camera và đồng hồ giả | `bash scripts/test.sh`: 41 test, OK | [stage0-tests.txt](evidence/stage0-tests.txt) |
| CLI và launcher | Doctor chạy từ gốc và từ `/tmp` qua đường dẫn script; `benchmark --seconds nan` trả exit 2; Bash syntax hợp lệ | Đầu ra tiến trình, không bật webcam |
| Benchmark trong sandbox | `python -m tools.benchmark --seconds 5`: exit 1, không mở được device0; 0 frame, FPS/latency null | [Báo cáo các lần mở camera](evidence/stage0-camera-attempts.json) |
| Benchmark có quyền thấy thiết bị | `python -m tools.benchmark --seconds 10`: exit 1, `Cannot open webcam device 0 (auto)`; 0 frame | Cùng báo cáo; context `expanded_device_access` |
| Thử V4L2 tường minh | `WebcamSource(backend='v4l2')`: `Cannot open webcam device 0 (v4l2)` | Đầu ra tiến trình chẩn đoán, không có frame |
| Chẩn đoán V4L2 | `v4l2-ctl --list-devices`, `--device /dev/video0 --all`, `--device /dev/video1 --all`: đọc được thông tin driver | Mô tả môi trường phía trên; không tính là webcam pass |
| Giữ nguyên ảnh đề | SHA-256 của ảnh gốc và bản sao giống nhau | `9789260e7191901f0c7ab579671a52862fac0109a27d9b1749e5e33083b63389` |

Các phép thử tự động xác nhận lifecycle camera, Frame/ID/timestamp, không tái dùng
ảnh lỗi, validate cấu hình, tách warm-up, mẫu số FPS, thời gian đọc p50/p95, audit
LOCKED/DENY, đóng tài nguyên khi UI lỗi hoặc Ctrl+C, và không ghi đè thí nghiệm.
GUI preflight kiểm tra tiến trình con, timeout và lỗi native bằng mock; overlay
không sửa ảnh gốc, hỗ trợ Q/ESC. Nguồn giả không chứng minh chất lượng camera thật
hoặc chất lượng AI.

Mỗi lần thử camera thực đã tạo JSON và JSONL gốc dưới `logs/private/`; thư mục
này bị Git bỏ qua. Báo cáo đã bỏ đường dẫn cá nhân tại `docs/evidence/` được giữ
cùng mã nguồn để người khác kiểm tra. Trạng thái `NOT_TESTED` bên trong environment
của các log đầu là nhãn khả dụng do doctor thu thập độc lập; kết quả mở camera thực
nằm ở `status`, `errors`, `frames_read` của chính phiên đo.

## Chưa đạt hoặc chưa chạy

| Ca webcam thật | Trạng thái |
|---|---|
| W00 — doctor/kiểm tra môi trường | Đã chạy kiểm tra môi trường và chẩn đoán thiết bị |
| W01 — mở preview và thấy hình | Chưa đạt: OpenCV chưa mở được camera; chưa chạy GUI thực |
| W02 — hình cập nhật liên tục 60 giây | Chưa chạy |
| W03 — baseline FPS/độ phân giải từ frame | Đã thử nhưng thất bại mở camera; không có FPS thực |
| W04 — thoát rồi mở lại camera thật | Chưa chạy; mới xác nhận bằng unit test |
| W05 — camera ID không tồn tại | Chưa chạy thủ công; đường từ chối đã có unit/integration test |
| W06 — ngắt camera lúc đang đọc | Chưa chạy thủ công |
| W07 — headless | Đường benchmark đã chạy, dừng có kiểm soát khi thiếu camera |

## Lỗi đã biết và giới hạn

1. Camera được OS liệt kê nhưng OpenCV chưa mở được, kể cả thử ngoài sandbox và
   thử backend V4L2. Có thông báo `VIDIOC_G_INPUT: Inappropriate ioctl for device`
   từ backend FFMPEG. Chưa xác định nguyên nhân; không kết luận camera hỏng, thiếu
   quyền hay chỉ do sandbox. Chạy lại tại terminal desktop của laptop để phân biệt.
2. `--seconds` giới hạn khoảng đo giữa các lần đọc, chưa cưỡng bức timeout nếu
   lời gọi native `open()` hoặc `read()` treo. Warm-up và khởi động nằm ngoài khoảng đo.
3. Preview cần GUI OpenCV hoạt động. Kiểm tra GUI không thay thế quan sát hình và
   xác nhận thao tác thoát trên desktop. Benchmark không cần cửa sổ.
4. p50/p95 là thời gian gọi đọc, không đo độ trễ sensor, xử lý AI hoặc tới động cơ.
   Không có target FPS hay kết quả phần cứng tự giả định.

## Việc cần làm để mở cổng bước 1

Chạy `bash scripts/run.sh preview --seconds 60` tại terminal desktop laptop,
quan sát hình cập nhật, thoát và mở lại; chạy `bash scripts/run.sh benchmark --seconds 10`.
Đối chiếu W01–W05 của [kế hoạch](test_plan.md), ghi lỗi và đường dẫn log thực vào
báo cáo này, rồi lưu checkpoint Git. Khi webcam đạt mới triển khai phát hiện
nhiều khuôn mặt và tracking. Các tài liệu giao thức còn thiếu không cản thử webcam.
