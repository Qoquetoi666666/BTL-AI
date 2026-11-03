# Kết quả triển khai bước 3 — 03/11/2026

**Người thật đã hoàn tất một challenge và hiện liveness LIVE; có log và ảnh người
dùng gửi xác nhận. Phiên người thật trước đó chưa hoàn tất challenge. Mã đã qua
218 test. Đã thử ảnh điện thoại lần đầu nhưng ảnh không đủ chất lượng, chưa chạy
so danh tính/PAD. Chưa nghiệm thu chống giả mạo: cần thử lại ảnh điện thoại, rồi
giấy in, ảnh màn hình và video phát lại.**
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
| Người thật, phiên 60 giây đầu | 981 frame / 60.063846 giây, 16.333 FPS; chưa hoàn tất challenge, không có LIVE; không lỗi và camera đóng sạch | [Hai phiên người thật](evidence/stage3-live-trials.json) |
| Người thật, phiên 60 giây sau | 966 frame / 60.050867 giây, 16.086 FPS; hoàn tất 7/7 bước, 157 frame liveness LIVE tại frame 619–775; hết TTL chuyển EXPIRED. Ảnh người dùng gửi tại frame 716 cho thấy LIVE và vẫn LOCKED | Cùng bằng chứng hai phiên người thật |
| Ảnh điện thoại, phiên đầu | 1440 frame / 60.044586 giây, 23.982 FPS; 300 detections đều UNCERTAIN, chưa có score danh tính hoặc PAD; 0 LIVE, 0 SPOOF, không lỗi và camera đóng sạch. Chưa đủ kiểm chứng PAD | [Phiên ảnh điện thoại đầu](evidence/stage3-phone-photo-initial.json) |
| Tách PAD/challenge và hủy bằng chứng | Không chấp nhận chỉ một lớp; UNKNOWN, epoch mới, mất chất lượng, lỗi model và hết hạn không giữ LIVE cũ; cooldown không bị bỏ qua bởi frame nghi ngờ | [Coordinator tests](../tests/integration/test_liveness_pipeline.py) |
| LIVE trong session và nhãn tấn công do người thử nhập | Vẫn log LOCKED/DENY, 0 lệnh; nhãn case không ép kết quả model thành đáp án mong muốn | [Session tests](../tests/integration/test_faces_session.py) |

Trong hai smoke webcam, phần lớn quan sát bị thiếu chất lượng/ngữ cảnh crop hoặc
chưa đủ xác nhận danh tính. Tổng chỉ có tám lần suy luận PAD cho score, đều đạt
ngưỡng passive LIVE nhưng không hoàn tất challenge. **FPS của các smoke này chưa
đại diện tải PAD/challenge đầy đủ** và không dùng làm số liệu độ chính xác.
Nhãn case là unspecified; không coi chúng là phép thử người thật thành công hoặc
ca tấn công bị chặn. Không lưu ảnh/embedding/video vào bằng chứng công khai.

## Hai phiên người thật do người dùng chạy

Phiên `20261103T133001-234291bd` khớp member ở 954/981 frame nhưng không hoàn tất
challenge. Có 26 lần bắt đầu thử thách; phần lớn bị hủy khi PAD không chắc hoặc
thiếu vùng crop, một lần quá hạn bước. Không dùng riêng passive LIVE để đánh dấu
xác thực thành công. Kết quả chưa thành công này được giữ cùng phiên sau.

Phiên `20261103T133127-5b21dc40` khớp member ở 962/966 frame. Tại frame 619,
track 1 epoch 0 hoàn tất bảy bước. Chuỗi prompt ảnh gốc được ghi nhận là
CENTER → RIGHT → CENTER → LEFT → CENTER → RIGHT → CENTER; hướng trên preview
đã lật gương được đổi tương ứng khi hiển thị. Lần challenge hoàn tất kéo dài
16.208 giây; có các lần bắt đầu lại trước đó, không phải pass ngay lần đầu.

LIVE xuất hiện trong 157 frame liên tiếp, từ frame 619 đến 775, khoảng quan sát
9.983 giây. Deadline giữ nguyên, bằng thời điểm pass cộng 10.000 ms; frame 776
trở về UNCERTAIN/EXPIRED với VALIDITY_EXPIRED, rồi có cooldown trước lần thử mới.
Ảnh người dùng gửi hiển thị PAD_AND_CHALLENGE_PASSED tại frame 716, nằm trong
khoảng LIVE này. Không sao chép ảnh khuôn mặt đó vào repository.

Cả hai phiên đều không lỗi, camera đóng sạch và mọi sự kiện LOCKED/DENY, 0 lệnh.
Đây là hai phiên cùng ngày với một người; số frame hoặc một lần hoàn tất không
phải mẫu số cho tỷ lệ nhận đúng, BPCER hoặc bảo đảm chống ảnh/video.

## Ảnh điện thoại — phép thử đầu chưa đủ chất lượng

Phiên `20261103T133924-4f4a55f5`, case phone_photo, có 1140 frame không phát hiện
mặt và 300 frame có một mặt. Trong 300 detections, 295 bị LOW_CONFIDENCE, 14 BLUR,
chín bị cả hai. Confidence nằm trong khoảng 0.800008–0.917172; ngưỡng chất lượng
đang là 0.9. Không có detection đủ chất lượng để tính score danh tính hoặc PAD.
Người dùng xác nhận đã dùng ảnh chính mình nhưng mặt trong ảnh còn nhỏ/chưa rõ.
Không có cờ SMALL_FACE trong log; vấn đề được ghi nhận chủ yếu là confidence thấp
và một phần ảnh mờ, không tự kết luận chỉ cần đổi kích thước là đủ.

578 quan sát liveness đều UNCERTAIN, gồm 281 ACTIVE bị LOW_QUALITY, 19 REACQUIRED
và 278 bản ghi mất dấu. 21 track ID phát sinh trong phiên không có nghĩa có 21
người; chúng là các ID hình học khi mất và phát hiện lại ảnh mặt. Không dùng số
track giữ tạm thay cho số mặt thật được phát hiện.

Phiên hoàn tất, không lỗi, mọi sự kiện LOCKED/DENY và 0 lệnh. Đây là từ chối ở
lớp chất lượng; **SPOOF=0 không phải ảnh giả được chấp nhận và cũng không phải
bằng chứng PAD đã phát hiện ảnh giả**. Cảnh báo GNOME/Wayland lúc mở cửa sổ không
làm phiên thất bại. Giữ nguyên ngưỡng và dữ liệu đăng ký; thử lại bằng ảnh rõ,
chính diện, phóng khuôn mặt lớn hơn, giữ điện thoại ổn định và giảm phản sáng.

## Giới hạn và phép thử tiếp theo

Ngưỡng nhận diện, PAD, ngữ cảnh crop và tư thế là tham số ban đầu. Mặt quá gần
camera có thể không đủ ảnh xung quanh để chạy PAD; cần lùi ra và giữ mặt ở giữa.
Mờ, thiếu sáng, quay đầu nhanh hoặc gián đoạn nhận diện sẽ hủy challenge, có thể
làm người thật phải thử lại, như đã quan sát ở hai phiên trên. Thời gian một
challenge hoàn tất đã được ghi, nhưng chưa có phân phối thời gian xác thực hoặc
tỷ lệ thành công trên nhiều phiên độc lập.

Năm landmarks chỉ ước lượng dịch chuyển mũi, không đo góc đầu đã hiệu chỉnh và
không đủ đo chớp mắt. Challenge quay đầu và PAD RGB phụ thuộc điều kiện camera,
vật trình chiếu và có thể bị vượt qua; số hướng ngẫu nhiên hữu hạn không bảo đảm
loại bỏ replay. Chưa đo APCER/BPCER, FAR/FRR hoặc tuyên bố đạt mốc 9 điểm.

Tiếp theo chạy lại nhanh `liveness --case phone_photo --seconds 20` theo [hướng dẫn bước 3](stage3.md),
chỉ đưa ảnh rõ của member trên điện thoại vào hình, không để mặt thật lọt vào.
Cần có quan sát GOOD và score để đánh giá phần nhận diện/PAD. Sau đó
thử giấy in, ảnh màn hình và video phát lại ở phiên riêng; ghi cả trường hợp lọt
qua thành LIVE. Nhãn `--case` chỉ do người vận hành cung cấp, không làm thay đổi
kết quả model. Chưa chuyển sang cấp quyền/cử chỉ trước khi có các phép thử này.
