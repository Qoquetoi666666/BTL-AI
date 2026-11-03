# Tiến độ và cổng nghiệm thu

Cập nhật ngày **03/11/2026**, múi giờ Asia/Bangkok. Tài liệu này ghi tình trạng triển khai, không phải báo cáo đã đạt các mốc 8/9/10 điểm.

## Trạng thái hiện tại

**Giai đoạn 0: đã dựng, kiểm thử phần mềm và đo baseline webcam thật; còn chờ kiểm tra preview. Chưa chuyển sang Giai đoạn 1.**

Đã đọc AGENTS.md, đối chiếu `image.png` và lập [bản chép đề bài](de_bai_goc/de_bai.md), [kiến trúc](architecture.md), [kế hoạch kiểm thử](test_plan.md). Đã tạo khung mã, môi trường `.venv`, cấu hình, script chạy, bộ test và log lỗi mở camera. Xem [báo cáo thực tế](test_report.md).

Ban đầu các lần chạy của trợ lý không mở được camera. Người dùng đã chạy thành công từ terminal Ubuntu: phiên `20261103T002821-8a130d66`, 301 frame trong 10.012682 giây, **30.062 FPS**, **640×480**, V4L2, không lỗi, camera được đóng sau đo. Unit test không thay thế webcam thật; preview 60 giây và thao tác thoát/mở lại vẫn chờ kiểm tra.

| Giai đoạn | Trạng thái | Điều kiện còn thiếu để đóng giai đoạn |
|---|---|---|
| 0 — Môi trường/webcam | Phần mềm và baseline đã đạt; chờ preview | W01/W02/W04 thực tế, đối chiếu W05 |
| 1 — Nhiều mặt/tracking | Chưa bắt đầu | Giai đoạn 0 đạt; sau đó chọn backend và quay thử nhiều mặt |
| 2 — Member/UNKNOWN | Chưa bắt đầu | Giai đoạn 1 đạt, dữ liệu/template `member_001`, test hai outsiders ở phiên độc lập |
| 3 — Liveness/PAD | Chưa bắt đầu | Giai đoạn 2 đạt, challenge và dữ liệu người thật/giả mạo thực tế |
| 4 — Quyền theo track | Chưa bắt đầu | Giai đoạn 3 đạt, kiểm thử phiên, mất track, đổi người và timeout |
| 5 — Cử chỉ/chủ thể | Chưa bắt đầu | Giai đoạn 4 đạt, bộ cử chỉ chính thức hoặc demo ghi nhãn rõ, test nhiều người/tay |
| 6 — Byte mô phỏng | Chưa bắt đầu | Giai đoạn 5 đạt, mapper và MockTransport; mapping chính thức để kiểm chứng byte |
| 7 — RTSP/Jetson/SPI | Chưa bắt đầu | Toàn bộ luồng laptop có bằng chứng, tài liệu giao thức và phần cứng thật |
| 8 — STM32/động cơ | Chưa bắt đầu | Giai đoạn 7 đạt, yêu cầu nhúng và kiểm thử động cơ thật |

## Đầu vào cần bổ sung

- Bộ cử chỉ và chức năng động cơ do giảng viên quy định.
- Chuỗi byte chính xác, độ dài/thứ tự byte, gói STOP và timeout.
- Pin SPI, mode/clock/CS, sơ đồ đấu nối và yêu cầu PWM.
- Model Jetson, JetPack và camera IP trước khi chuyển phần cứng.
- Phiên chạy webcam thật cùng kết quả các ca W01–W05 trong kế hoạch test.

Giao thức chưa được cung cấp phải giữ `NOT_CONFIGURED`. Không có byte hoặc pin tự suy đoán. Chưa có model, dữ liệu đăng ký, kết quả AI, số liệu PAD hay minh chứng SPI trong Giai đoạn 0.

## Nhật ký kiểm chứng

Kết quả chi tiết, baseline thật và lệnh tái lập nằm trong [test_report.md](test_report.md). Thời gian p50/p95 hiện chỉ đo lời gọi read, chưa có latency AI hoặc tới lệnh.

| Phép kiểm tra | Trạng thái hiện tại | Bằng chứng |
|---|---|---|
| Kiểm tra môi trường | Đã xác nhận Python/dependencies và thông tin thiết bị | [Báo cáo](test_report.md) |
| Test tự động Giai đoạn 0 | 41/41 đạt; camera/GUI giả, không bật webcam | [Log test](evidence/stage0-tests.txt) |
| Kiểm thử lỗi không mở được camera | Đã chạy: dừng có kiểm soát, LOCKED/DENY, FPS null | [Log các lần thử](evidence/stage0-camera-attempts.json) |
| Webcam thật và baseline | Đạt W03 từ terminal Ubuntu; 30.062 FPS, 640×480 | [Báo cáo baseline](evidence/stage0-webcam-baseline.json) |
| Preview và thoát/mở lại | Chờ kiểm tra W01/W02/W04 | Chạy preview 60 giây rồi mở lại và thoát Q/ESC |
| Nhận diện, PAD, cử chỉ, SPI, động cơ | Chưa triển khai/kiểm chứng | Không có bằng chứng thực nghiệm |

Bước tiếp theo là chạy webcam thật theo README và hoàn thành W01–W05. Chỉ sau khi cổng Giai đoạn 0 đạt mới triển khai phát hiện nhiều khuôn mặt và tracking.
