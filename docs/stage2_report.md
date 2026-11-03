# Kết quả triển khai bước 2 — 03/11/2026

**Đã có mã đăng ký và nhận diện theo từng track; đang chờ người dùng đăng ký
member_001 và thử với người ngoài hiện có. Chưa nghiệm thu độ chính xác nhận diện.**
Theo yêu cầu người dùng, bước 1 được chấp nhận trong phạm vi hai người đã thử;
ca ba người và người ngoài thứ hai được hoãn, không đánh dấu đã đạt.

## Phần mềm đã triển khai

- SFace pretrained qua OpenCV CPU: căn chỉnh bằng năm landmark YuNet, tạo vector
  128 chiều chuẩn hóa. Không huấn luyện lại encoder và không báo train loss.
- Model công khai Apache 2.0, ghim revision, dung lượng và SHA256 trong
  [manifest](../models/public_models/sface_manifest.json). File ONNX khoảng 38,7 MB
  được bỏ qua trong Git; khôi phục bằng `python -m tools.download_models --recognition`.
- Đăng ký chỉ `member_001`, đúng một mặt chất lượng đủ, 30 mẫu chia ba nhóm tư thế,
  giãn thời gian, loại trùng và đối chiếu với mẫu đầu để giảm trộn người.
  Người vận hành chịu trách nhiệm chỉ định đúng thành viên; enrollment chưa kiểm tra liveness.
- Chỉ lưu sau khi đủ mẫu và đóng camera/UI thành công. Hủy, timeout, lỗi model,
  đổi người hoặc lỗi cleanup không lưu phiên thu dở. Ghi đè cần `--replace`.
- Template NPZ cục bộ, file 0600 và thư mục chứa 0700, ghi nguyên tử, đọc không
  dùng pickle; từ chối model khác phiên bản, dữ liệu hỏng hoặc ID ngoài allowlist.
- So khớp open-set, ngưỡng và margin từ cấu hình; xác nhận qua năm frame liên tiếp
  theo `(track_id, continuity_epoch)`. Mất dấu, chất lượng kém, UNKNOWN hoặc lỗi
  xử lý cắt chuỗi xác nhận. Không chuyển danh tính chỉ theo vị trí bbox.
- CLI `members`, audit kết quả từng track; member khớp hiển thị vàng/cam nhưng
  vẫn `LOCKED/DENY`. Không có PAD, quyền điều khiển, cử chỉ hoặc đầu ra động cơ.

## Bằng chứng đã chạy

| Phép thử | Kết quả | Bằng chứng |
|---|---|---|
| Toàn bộ unit/integration và hồi quy | **170/170 test đạt** trên Python 3.12.15; gồm mô hình CPU thật trên fixture, các test camera/GUI còn lại dùng nguồn giả | [Log test](evidence/stage2-tests.txt) |
| SFace với hai bản sao cùng mặt trong ảnh đề bài | Hai vector 128 chiều, norm xấp xỉ 1; cosine 0.976873; gallery trong thư mục tạm đọc/ghi được và pipeline chờ đủ frame mới khớp | [Model smoke](evidence/stage2-model-smoke.json), [integration test](../tests/integration/test_sface_model.py) |
| Webcam thật, gallery chưa đăng ký, headless 3 giây | Completed; 90 frame / 3.015382 giây, 640×480, 29.847 FPS; 90 quan sát `NOT_ENROLLED`, không lỗi, camera đóng sạch | [Log webcam](evidence/stage2-webcam-empty-gallery.json) |
| Nhận member giả lập trong session | Log có member match nhưng mọi sự kiện vẫn LOCKED/DENY, liveness NOT_IMPLEMENTED và 0 lệnh | [Session test](../tests/integration/test_faces_session.py) |
| Mất detection, chất lượng kém, đổi người cùng bbox, lỗi detector/encoder/matcher | Không giữ chuỗi xác nhận cũ; hai track có kết quả độc lập | [Identity pipeline tests](../tests/integration/test_identity_pipeline.py) |
| Đăng ký/hủy/lỗi và dữ liệu private | Test thành công, trùng mẫu, nhiều mặt, đổi người, timeout, Ctrl+C, cleanup lỗi, gallery hỏng/model sai và ghi đè có kiểm soát | [Enrollment tests](../tests/unit/test_enrollment.py), [recognizer tests](../tests/unit/test_face_recognizer.py) |

Fixture là **hai bản sao của cùng mặt minh họa**, không phải hai người độc lập.
Điểm tương đồng trên fixture chỉ kiểm tra kết nối các module, không chứng minh
khả năng từ chối người lạ. Test mô hình SFace sẽ được skip nếu chưa tải binary;
trong lần chạy 170 test này model đã có và test không bị skip.

Phiên webcam dùng gallery rỗng: SFace khởi tạo nhưng **không encode mỗi frame**.
FPS trên không phải tốc độ nhận diện sau đăng ký. Chưa tự đăng ký người đang
ngồi trước webcam; file `data/processed/members.npz` chưa được tạo.
Không lưu ảnh, crop hoặc embedding vào bằng chứng công khai.

## Giới hạn và bước kiểm chứng tiếp theo

Ngưỡng ban đầu 0.5 cộng margin 0.05, tức điểm ít nhất 0.55, lấy trung bình tối đa
ba template tốt nhất. Đây là tham số chưa hiệu chỉnh, không phải xác suất hoặc
bảo đảm từ chối outsider. Cần dữ liệu ở phiên độc lập để hiệu chỉnh và đo FAR/FRR;
hiện chưa có số liệu này. Ngưỡng ảnh rõ và năm frame liên tiếp có thể làm tăng
số lần UNKNOWN khi webcam thiếu sáng hoặc mặt mờ; chưa hạ ngưỡng để che hạn chế đó.

Tư thế LEFT/CENTER/RIGHT chỉ phân nhóm hình học theo mũi và mắt, chưa phải đo góc
đầu đã hiệu chỉnh. Bộ mẫu đầu tiên nên đa dạng ánh sáng/khoảng cách/biểu cảm.
Ảnh hoặc video của thành viên vẫn có thể khớp danh tính ở bước này; chống giả mạo
thuộc bước 3 và chưa được kiểm chứng. Camera RGB không xác minh được danh tính
người đăng ký ban đầu chỉ từ nhãn ID do người vận hành nhập.

Chạy lần lượt enrollment rồi `members --seconds 60` theo [hướng dẫn bước 2](stage2.md).
Thử member riêng, outsider riêng, hai người cùng hình và ra/vào khung hình; ghi
kết quả quan sát cùng log. Bổ sung outsider thứ hai/ba người khi có người tham gia.
Chưa đánh dấu D3 hoặc các mốc 8/9/10 điểm đã hoàn thành.
