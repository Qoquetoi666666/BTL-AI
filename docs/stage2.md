# Giai đoạn 2 — Đăng ký thành viên và nhận diện UNKNOWN

Theo yêu cầu của người dùng, dự án chuyển sang bước đăng ký/nhận diện sau khi chấp nhận **phạm vi kiểm thử Giai đoạn 1 với hai người hiện có**. Kịch bản ba người và người ngoài nhóm thứ hai vẫn để lại cho lần thử sau; không suy ra đã nghiệm thu đầy đủ bài toán nhiều người của đề bài.

Giai đoạn này chỉ đăng ký `member_001`, sau đó so khớp khuôn mặt theo từng track với khả năng trả về `UNKNOWN`. **Kết quả khớp thành viên vẫn `LOCKED/DENY`, chưa có quyền điều khiển.** Chưa có PAD/liveness, cử chỉ, SPI hay động cơ.

## Model và dữ liệu cục bộ

SFace `face_recognition_sface_2021dec.onnx` đã được tải cục bộ, dung lượng `38696353` bytes, khoảng 38,7 MB. Model được ghim tại commit OpenCV Zoo `48b10fa505aeb51fbd127fc60a5c660040e823b7`, giấy phép Apache 2.0. File ONNX được Git bỏ qua; [manifest](../models/public_models/sface_manifest.json) và [giấy phép](../models/public_models/LICENSE.SFace) được lưu trong dự án để đối chiếu và khôi phục đúng phiên bản.

Nếu cần tải lại trên máy khác, chạy từ thư mục dự án:

```bash
.venv/bin/python -m tools.download_models --recognition
```

Lệnh dùng manifest để kiểm tra dung lượng và SHA256. Nó chỉ tải model công khai, không tải dữ liệu khuôn mặt của thành viên.

Đăng ký tạo **embedding/template**, không huấn luyện lại model và không có train loss. Dữ liệu thành viên lưu tại `data/processed/members.npz`, thuộc vùng riêng tư bị Git bỏ qua. Luồng mặc định không lưu ảnh hoặc crop khuôn mặt. Embedding vẫn là dữ liệu nhận dạng cá nhân; giữ file này và log trong máy cục bộ, không đưa lên repository công khai.

## Bước 1: Đăng ký riêng member_001

Chỉ chính thành viên `member_001` đứng trước webcam; không có người khác trong khung và không đổi người giữa phiên. Không đăng ký người ngoài nhóm bằng ID thành viên. Việc chỉ định đúng người đăng ký do người vận hành bảo đảm; bước này chưa xác minh người thật.

Chạy lệnh sau từ terminal ở thư mục bất kỳ:

```bash
bash "/home/xuan-huan/Downloads/HUST- ARTIFICIAL INTELLIGENT/BTL-AI/scripts/enroll.sh"
```

Ứng dụng dùng [config/members.yaml](../config/members.yaml). Cấu hình hiện tại cần **30 mẫu: 10 LEFT, 10 CENTER, 10 RIGHT**, trong thời gian tối đa 180 giây. Quan sát bộ đếm và thông báo trên màn hình:

1. Đứng ở nơi đủ sáng, mặt rõ, không sát rìa hình. Nhìn gần chính diện để thu nhóm CENTER.
2. Quay đầu nhẹ từng phía để thu các nhóm LEFT/RIGHT; giữ cả mắt và vùng mặt còn quan sát được, tránh quay quá nghiêng.
3. Thay đổi nhẹ biểu cảm, góc đầu hoặc khoảng cách giữa các mẫu. Nếu báo mẫu quá giống nhau, tạo biến đổi nhỏ rồi giữ mặt ổn định; không chỉ giữ nguyên một tư thế để lấy nhiều frame trùng.
4. Chờ đến khi đủ cả ba nhóm và ứng dụng thông báo đã lưu thành công.

LEFT/RIGHT là nhóm dựa trên vị trí tương đối của mũi và hai mắt trong ảnh gốc, không phải phép đo góc đầu đã hiệu chỉnh. Hãy theo bộ đếm trên màn hình; hướng nhìn qua bản xem lật gương có thể khác cách hiểu trái/phải của người đứng trước camera.

Bộ thu chỉ nhận mẫu khi có đúng một detection chất lượng đủ, có khoảng cách thời gian giữa các mẫu, loại mẫu gần trùng và kiểm tra mức tương đồng với mẫu đầu để giảm trộn người trong cùng phiên. Các kiểm tra này không thay thế kiểm tra liveness hoặc xác minh người đăng ký thực sự là thành viên.

Mẫu chỉ được ghi vào cơ sở dữ liệu sau khi thu đủ và hoàn tất phiên hợp lệ. Nhấn **Q hoặc ESC** để hủy; hủy hoặc hết thời gian trước khi hoàn tất không lưu các mẫu đã thu trong phiên đó. Nếu đã có `member_001`, ứng dụng từ chối ghi đè mặc định. Chỉ khi chủ động muốn đăng ký lại mới chạy:

```bash
bash "/home/xuan-huan/Downloads/HUST- ARTIFICIAL INTELLIGENT/BTL-AI/scripts/enroll.sh" --replace
```

Không dùng `--replace` cho các lần kiểm thử nhận diện thông thường.

## Bước 2: Chạy nhận diện theo từng track

Sau khi đăng ký thành công:

```bash
bash "/home/xuan-huan/Downloads/HUST- ARTIFICIAL INTELLIGENT/BTL-AI/scripts/run.sh" members --seconds 60
```

Có thể thêm `--headless` khi chỉ cần chạy pipeline và ghi log, không mở cửa sổ. Camera, chất lượng mặt, tracking, recognition và enrollment cùng dùng cấu hình `config/members.yaml`.

Các tham số nhận diện ban đầu hiện là `similarity_threshold: 0.5`, `match_margin: 0.05`, `stable_frames: 5`. Trong mã hiện tại, điểm của một thành viên là trung bình tối đa ba template giống nhất; cần đạt ngưỡng cộng khoảng đệm, tức **ít nhất 0.55** với cấu hình trên. Khi có nhiều thành viên đăng ký, điểm tốt nhất còn cần hơn thành viên kế tiếp đủ margin. Kết quả phải ổn định qua năm frame hợp lệ liên tiếp trước khi hiển thị danh tính.

Các giá trị này là cấu hình khởi đầu **chưa hiệu chỉnh**, không phải ngưỡng phổ quát hay bảo đảm chống nhận nhầm. Cosine score là độ tương đồng, không phải xác suất người đó là thành viên. Ngưỡng tham chiếu `0.363` trong [hướng dẫn OpenCV](https://docs.opencv.org/4.13.0/d0/dd4/tutorial_dnn_face.html) đến từ phép đánh giá LFW; không tự áp dụng kết quả đó cho webcam và dữ liệu nhóm.

Khi chưa đủ ổn định, ảnh kém chất lượng, tracking mơ hồ hoặc không đủ độ tương đồng, giữ `UNKNOWN/UNCERTAIN` cùng lý do. Kết quả khớp `member_001` hiển thị màu vàng/cam, vẫn `LOCKED/DENY`; không chuyển xanh hoặc ARMED chỉ vì nhận ra mặt.

Lịch sử ổn định được gắn với cặp `(track_id, continuity_epoch)`. Khi mất dấu, epoch thay đổi; nếu tracker khôi phục cùng ID hiển thị sau mất dấu ngắn, hệ thống vẫn phải tích lũy lại nhận diện ở epoch mới. ID hình học chưa chứng minh đúng người: giới hạn hoán đổi hoàn toàn vị trí giữa hai frame của tracker IoU vẫn tồn tại.

Ảnh giấy, ảnh trên màn hình hoặc video phát lại của thành viên **có thể vẫn khớp danh tính** ở bước này. Chúng vẫn khóa quyền vì liveness chưa triển khai. Không coi việc quyền luôn khóa là bằng chứng đã phát hiện giả mạo; chống giả mạo thuộc Giai đoạn 3.

## Các ca cần chạy với hai người hiện có

Thu đăng ký và quay/chạy kiểm thử ở các phiên tách biệt; tránh lấy chính các frame đã đăng ký làm bằng chứng nhận diện độc lập. Người ngoài nhóm chỉ tham gia thử khi đồng ý và không được thêm vào cơ sở dữ liệu được phép.

| ID | Thao tác | Kỳ vọng cần đối chiếu |
|---|---|---|
| I01 | Chỉ `member_001`, thử mặt rõ và các góc/khoảng cách thông thường ở phiên khác lúc đăng ký | Có khả năng khớp member sau ổn định; ghi mọi lần UNKNOWN hoặc nhận sai; luôn LOCKED |
| I02 | Chỉ một người ngoài nhóm hiện có | UNKNOWN, không gán thành viên; luôn LOCKED; ghi mọi false match |
| I03 | Member và người ngoài nhóm đứng chung, đổi vị trí/chuyển động vừa phải | Danh tính được xét theo từng track; outsider không mượn danh tính từ member; ghi các trường hợp mơ hồ/đổi ID |
| I04 | Member ra khỏi khung hoặc bị mất detection rồi trở lại | Lịch sử nhận diện cũ không được giữ qua epoch; cần tích lũy lại frame ổn định, kể cả khi ID hiển thị được khôi phục |
| I05 | Dùng ảnh của member trên giấy/màn hình để kiểm tra giới hạn hiện tại | Có thể khớp hoặc UNKNOWN nhưng luôn LOCKED; kết quả chưa chứng minh PAD |

Mỗi phiên lưu lệnh, cấu hình/ngưỡng, điều kiện ánh sáng và khoảng cách xấp xỉ, subject ID, nhãn kỳ vọng, kết quả thực, thời điểm lỗi và đường dẫn log trong `logs/private`. Chưa điền số ca pass hoặc FAR/FRR trước khi có số lượt thử cùng mẫu số. Unit test và smoke test model không thay kết quả thực nghiệm nhận diện người dùng.

**Kết quả đăng ký và các phép thử người thật ở Giai đoạn 2 đang chờ thực hiện/ghi nhận.** Chỉ có một outsider để thử hiện tại; outsider thứ hai và các ca ba người vẫn để lại, không được báo là đã đạt. Tiến độ, kết quả chạy và điều kiện chuyển tiếp được cập nhật riêng trong [progress.md](progress.md) và báo cáo kiểm thử.
