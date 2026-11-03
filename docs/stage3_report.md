# Kết quả triển khai bước 3 — 03/11/2026

**Đã có mã PAD kết hợp thử thách ngẫu nhiên, 218 test đạt và smoke webcam.
Chưa nghiệm thu chống giả mạo: còn chờ người thật hoàn tất challenge và các phiên
ảnh điện thoại, giấy in, ảnh màn hình, video phát lại.**
Bước 2 được chấp nhận với một member và một outsider, checkpoint `e668c21`;
outsider thứ hai và ca ba người vẫn hoãn theo điều kiện hiện có.

## Đã triển khai

- `PassivePAD`: MiniFASNetV2 ONNX pretrained, OpenCV DNN CPU, không thêm phụ thuộc
  runtime. Model 1.743.581 bytes và SHA256 ghim trong
  [manifest](../models/public_models/pad_manifest.json); giữ license Apache 2.0.
  Binary bị Git bỏ qua, khôi phục bằng `python -m tools.download_models --pad`.
- PAD lấy vùng ảnh quanh bbox theo scale 2.7, dịch crop khi sát biên như nguồn
  model, yêu cầu ngữ cảnh hiệu dụng ít nhất 2.0 lần và chứa đủ mặt. Đầu vào BGR
  80×80, float32 NCHW, giữ 0–255; không dùng crop căn chỉnh của SFace. Logit qua
  softmax, class 1 là live. Ngưỡng ban đầu live ≥0.9, spoof ≤0.2; giữa hai ngưỡng
  là UNCERTAIN. Score chưa được hiệu chỉnh cho webcam nhóm.
- `ActiveChallenge`: bảy prompt CENTER rồi ba lượt hướng LEFT/RIGHT ngẫu nhiên,
  xen CENTER và kết thúc CENTER. Chọn bằng `secrets.choice`; mỗi bước cần ít nhất
  ba frame và 250 ms giữ tư thế. Không chấp nhận một frame cho nhiều bước.
  Sai tư thế không tiến bước và không đặt lại deadline; quá hạn bị FAILED.
- `LivenessChecker`: chỉ track có member đã xác nhận và chất lượng đủ mới chạy
  PAD. Ba quan sát PAD LIVE liên tiếp mới bắt đầu challenge; chỉ cả PAD LIVE và
  challenge PASSED còn hạn mới trả liveness LIVE. Danh tính, track và epoch tách
  biệt; mất dấu, UNKNOWN, mờ, PAD nghi ngờ hoặc lỗi đều hủy bằng chứng cũ.
- Kết quả pass có TTL 10 giây, không tự gia hạn; thất bại/hết hạn chờ 2 giây rồi
  mới thử lại. Cooldown của cùng track/epoch vẫn tồn tại khi một frame UNKNOWN
  hoặc PAD/chất lượng không đạt; đổi epoch không kế thừa bằng chứng.
- CLI `liveness`, nhãn `--case`, overlay prompt đổi chiều theo ảnh preview lật
  gương. Hướng dẫn MOVE BACK/MORE LIGHT giúp chỉnh khoảng cách/ánh sáng.
  Audit có PAD score, trạng thái challenge, track/epoch và thời hạn.

Liveness LIVE là kết quả hai lớp kiểm tra, **chưa phải VERIFIED/ARMED hoặc quyền
điều khiển**. Máy trạng thái cấp quyền bước 4 chưa triển khai. Mọi chế độ hiện
vẫn LOCKED/DENY, không màu xanh, 0 lệnh động cơ, giao thức NOT_CONFIGURED.

## Bằng chứng đã chạy

| Phép thử | Kết quả thực tế | Bằng chứng |
|---|---|---|
| Toàn bộ unit/integration và hồi quy | **218/218 test đạt**, không skip các test model; gồm PAD, challenge, coordinator, config, UI, session và model CPU | [Test bước 3](evidence/stage3-tests.txt) |
| PAD ONNX với đầu vào zero tổng hợp | OpenCV CPU nạp và forward được, output hữu hạn đúng shape; chỉ kiểm tra tích hợp, không có người thật/ảnh tấn công | [Model smoke](evidence/stage3-pad-model-smoke.json) |
| PAD thật trên fixture ghép từ đề bài | Xử lý cả hai mặt GOOD, score hữu hạn và ảnh gốc không đổi; không gán nhãn thật/giả cho fixture | [Integration test](../tests/integration/test_pad_model.py) |
| Webcam headless 3 giây, không gán nhãn ca | 84 frame / 3.012033 giây, 27.888 FPS; 14 member observations, một lần PAD có score; không LIVE tổng hợp, không lỗi và đóng camera sạch | [Smoke webcam](evidence/stage3-webcam-smoke.json) |
| Webcam preview 5 giây, không gán nhãn ca | 99 frame / 5.061786 giây, 19.558 FPS; 42 member observations, bảy lần PAD có score, bốn quan sát challenge ACTIVE; không hoàn tất challenge, không lỗi và đóng camera sạch | Cùng bằng chứng smoke webcam |
| Tách PAD/challenge và hủy bằng chứng | Không chấp nhận chỉ một lớp; UNKNOWN, epoch mới, mất chất lượng, lỗi model và hết hạn không giữ LIVE cũ; cooldown không bị bỏ qua bởi frame nghi ngờ | [Coordinator tests](../tests/integration/test_liveness_pipeline.py) |
| LIVE trong session và nhãn tấn công do người thử nhập | Vẫn log LOCKED/DENY, 0 lệnh; nhãn case không ép kết quả model thành đáp án mong muốn | [Session tests](../tests/integration/test_faces_session.py) |

Trong hai smoke webcam, phần lớn quan sát bị thiếu chất lượng/ngữ cảnh crop hoặc
chưa đủ xác nhận danh tính. Tổng chỉ có tám lần suy luận PAD cho score, đều đạt
ngưỡng passive LIVE nhưng không hoàn tất challenge. **FPS của các smoke này chưa
đại diện tải PAD/challenge đầy đủ** và không dùng làm số liệu độ chính xác.
Nhãn case là unspecified; không coi chúng là phép thử người thật thành công hoặc
ca tấn công bị chặn. Không lưu ảnh/embedding/video vào bằng chứng công khai.

## Giới hạn và phép thử tiếp theo

Ngưỡng nhận diện, PAD, ngữ cảnh crop và tư thế là tham số ban đầu. Mặt quá gần
camera có thể không đủ ảnh xung quanh để chạy PAD; cần lùi ra và giữ mặt ở giữa.
Mờ, thiếu sáng, quay đầu nhanh hoặc gián đoạn nhận diện sẽ hủy challenge, có thể
làm người thật phải thử lại. Chưa có số liệu tỷ lệ thành công hoặc thời gian
xác thực người thật trên nhiều phiên.

Năm landmarks chỉ ước lượng dịch chuyển mũi, không đo góc đầu đã hiệu chỉnh và
không đủ đo chớp mắt. Challenge quay đầu và PAD RGB phụ thuộc điều kiện camera,
vật trình chiếu và có thể bị vượt qua; số hướng ngẫu nhiên hữu hạn không bảo đảm
loại bỏ replay. Chưa đo APCER/BPCER, FAR/FRR hoặc tuyên bố đạt mốc 9 điểm.

Chạy người thật với `liveness --case live --seconds 60`, làm theo hướng trên
preview theo [hướng dẫn bước 3](stage3.md). Sau đó chạy từng case ảnh điện thoại,
giấy in, ảnh màn hình và video phát lại ở phiên riêng; ghi cả trường hợp lọt qua
thành LIVE. Nhãn `--case` chỉ do người vận hành cung cấp, không làm thay đổi kết
quả model. Chưa chuyển sang cấp quyền/cử chỉ trước khi có các phép thử này.
