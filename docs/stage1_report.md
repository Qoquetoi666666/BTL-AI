# Kết quả triển khai bước 1 — 03/11/2026

**Đã có phần mềm và kiểm thử; chưa nghiệm thu ba người thật trên webcam.**
Bước 0 đã được nghiệm thu bằng [phiên 60 giây](evidence/stage0-preview-60s.json)
và checkpoint `5d998bf`. Chưa chuyển sang đăng ký thành viên/bước 2.

## Đã triển khai

- `FaceDetector`: YuNet ONNX, CPU, nhận mọi hàng detection, không chọn riêng mặt lớn nhất.
- Model công khai MIT được ghim revision, kích thước 232589 bytes và SHA256;
  [manifest](../models/public_models/manifest.json), [license](../models/public_models/LICENSE.YuNet).
- Cờ `UNCERTAIN`: mặt nhỏ, mờ, confidence thấp hoặc nằm ở mép ảnh.
- `FaceTracker`: ghép IoU một-một, xử lý mơ hồ bảo thủ, mất dấu không tái dùng ID khi trở lại.
- Overlay số mặt/bbox/ID, mirror đúng hình học và giữ ảnh gốc; mọi mặt luôn khóa.
- CLI `faces`, tùy chọn `--headless`, log `face_frame` từng frame và summary vision.
- Baseline `preview`/`benchmark` Giai đoạn 0 vẫn dùng cấu hình cũ.

## Bằng chứng đã chạy

| Phép thử | Kết quả thực | Bằng chứng |
|---|---|---|
| Toàn bộ regression + unit/integration | 98 test, OK; camera và GUI giả, có các test chạy model CPU thật trên fixture | [stage1-tests.txt](evidence/stage1-tests.txt) |
| Model thật với ảnh ghép từ ảnh đề bài | 2 detection, ID 1/2; frame lặp giữ 1/2; blank trả 0; trở lại dùng ID 3/4 | [stage1-model-smoke.json](evidence/stage1-model-smoke.json) |
| Kiểm SHA256 tải model | Khớp `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4` | Manifest và kiểm tra khi khởi tạo detector |
| Nguồn tải lỗi/model hỏng/license sai | Từ chối ghi model sai; giữ file đã có, dọn `.part` nếu replace lỗi | Unit tests downloader dùng mạng giả |
| Lỗi inference hoặc khởi tạo model | DENY, không phát lệnh; lỗi init model xảy ra trước mở camera | Integration tests session |
| Webcam thật, headless 3 giây | 88 frame / 3.004848 giây, 29.286 FPS, 640×480; tối đa 1 mặt, track ID 1; không lỗi, camera đóng sạch | [Log webcam](evidence/stage1-webcam-headless.json) |
| Webcam thật, preview 5 giây | 106 frame / 5.015709 giây, 21.134 FPS; tối đa 1 mặt, ID 1; không lỗi và camera đóng sạch | [Log preview](evidence/stage1-webcam-preview.json) |

Fixture ghép hai bản sao của khuôn mặt minh họa đã có trong `image.png`, chỉ tạo
trong RAM. **Không phải hai người thật, không đo recall webcam hoặc tracking ba người.**
Không ghi FPS AI từ phép thử fixture. Phép thử webcam headless riêng bên trên chỉ
có một mặt trong khoảng 3 giây; chưa đại diện tải ba người hoặc phiên chạy dài.
20 tests detector, 13 tests tracker và các test tích hợp nằm trong tổng 98 test.

## Giới hạn còn phải kiểm tra

1. IoU chưa dùng appearance: chuyển động nhanh, giao nhau, che khuất có thể đổi ID.
   Hai người đổi chỗ hoàn toàn giữa hai frame có thể không phân biệt từ bbox.
   Không được dùng ID hình học như bằng chứng danh tính khi bổ sung xác thực.
2. Mất detection dù một frame sẽ đổi ID khi trở lại. Đây là hành vi bảo thủ;
   track mất giữ tối đa 500 ms để hiển thị `OCCLUDED`, không phải người vẫn quan sát được.
3. Mặt rất nhỏ/che hoàn toàn có thể không có detection. Cờ chất lượng không phải PAD
   và không chứng minh `LIVE`; chưa có bộ phát hiện che khuất chuyên biệt.
4. Ngưỡng trong `config/faces.yaml` là điểm khởi đầu, chưa hiệu chỉnh bằng dữ liệu nhóm.
5. Chưa có thành viên đăng ký: `UNKNOWN` áp dụng cho tất cả, chưa phải phép thử từ chối outsider.
6. Qt vẫn có thể in thông báo GNOME/Wayland khi khởi động. Phiên GUI 5 giây vẫn
   completed và không có lỗi ứng dụng; không còn lặp cảnh báo thư mục font trong phiên này.

## Cổng nghiệm thu còn chờ

Chạy các ca M01–M06 trong [hướng dẫn bước 1](stage1.md): đặc biệt ba người cùng
khung, một người phía sau, ra/vào, chuyển vị trí và che nhau. Ghi log, điều kiện
thử, mất detection/đổi ID, FPS và lỗi. Khi có video/bằng chứng thực và checkpoint
chạy lại được mới xét chuyển bước 2. Không đánh dấu đạt mốc 8/9/10 điểm ở bước này.
