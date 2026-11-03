# Kiến trúc và thứ tự triển khai

Tài liệu thiết kế theo [AGENTS.md](../AGENTS.md) và [đề bài gốc](de_bai_goc/de_bai.md).
Đã nghiệm thu nền tảng Giai đoạn 0; phần mềm Giai đoạn 1 đã có YuNet, FaceTracker,
giao diện và audit, còn chờ thử nhiều người thật. Tình trạng kiểm chứng ở [progress.md](progress.md).

## Phạm vi Giai đoạn 0

```text
config/laptop.yaml
        │
        ▼
WebcamSource → Frame(frame_id, timestamp_ms, image) → hiển thị / đo baseline
        │                                                │
        └──────── lỗi mở/đọc camera → dừng, đóng tài nguyên┘
```

Mọi khung hình ở Giai đoạn 0 đều chưa được nhận diện hay xác thực. Giao diện phải thể hiện trạng thái khóa, không bật quyền điều khiển vì đọc được camera. Chưa có phát hiện mặt, embedding, PAD, nhận diện cử chỉ, phát byte hoặc truy cập GPIO/SPI trong luồng này.

`VideoSource` tách thao tác camera khỏi nghiệp vụ tương lai. `Frame` mang số thứ tự, thời gian và ảnh; thời gian dùng đo khoảng thời gian phải dựa trên đồng hồ đơn điệu để tránh thay đổi giờ hệ thống làm sai phép đo. Cấu hình camera và đầu ra đo được quản lý tập trung, không rải địa chỉ camera trong các lớp AI.

Baseline webcam chỉ phản ánh đọc khung hình/hiển thị ở cấu hình đã chạy. Không dùng FPS baseline làm FPS của toàn bộ hệ thống AI.

## Các hợp đồng cần giữ khi mở rộng

| Giao diện | Đầu vào/đầu ra nghiệp vụ dự kiến | Giai đoạn triển khai |
|---|---|---|
| `VideoSource` / `WebcamSource` | Mở, đọc `Frame`, đóng nguồn và báo lỗi | 0 |
| `FaceDetector` | Ảnh → toàn bộ mặt quan sát được, bbox, độ tin cậy/chất lượng | 1 |
| `PersonTracker` | Detections + thời gian → `track_id`, mất track/rủi ro đổi người | 1 |
| `FaceRecognizer` | Mặt đã căn chỉnh + template → `member_001` hoặc `UNKNOWN`, score | 2 |
| `LivenessChecker` | Dữ liệu theo từng track + challenge → `LIVE/SPOOF/UNCERTAIN` | 3 |
| `AuthorizationPolicy` | Danh tính, liveness, tuổi phiên, độ ổn định track và chủ thể cử chỉ → `ALLOW/DENY`, lý do | 4–6 |
| `GestureDetector` | Ảnh → nhiều tay/cử chỉ, độ tin cậy, ổn định thời gian | 5 |
| `HandPersonAssociator` | Tay, người/pose và lịch sử → owner hoặc không xác định | 5 |
| `CommandMapper` | Cử chỉ hợp lệ + giao thức thầy → `command_key`, byte hoặc `NOT_CONFIGURED` | 6 |
| `CommandTransport` / `MockTransport` | Lệnh đã được cho phép → log mô phỏng | 6 |
| `RTSPSource` / `SPITransport` | Cùng hợp đồng nguồn ảnh/lệnh, backend thiết bị thật | 7 |
| Phần nhận lệnh STM32 | Gói SPI hợp lệ → xử lý động cơ và timeout an toàn | 8 |

Đã có `VideoSource`, `FaceDetector`, `FaceTracker` (theo dõi mặt, chưa phải toàn
bộ người/cơ thể). Các mô-đun danh tính/PAD/cử chỉ/truyền lệnh là thiết kế tương lai.
Luồng bước 1: `Frame → FaceDetector → FaceTracker → FaceAnalysis → Overlay + audit`.
Không có đường cấp quyền từ chất lượng ảnh hoặc track ID.
ID hiển thị có thể được phục hồi sau gap ngắn nhưng `continuity_epoch` tăng khi mất
dấu. Lớp xác thực về sau phải kiểm tra cặp `(track_id, continuity_epoch)` và trạng
thái quan sát hiện tại; không kế thừa quyền từ ID hiển thị sau khi theo dõi bị gián đoạn.

## Luồng nghiệp vụ tương lai

```text
VideoSource → phát hiện nhiều mặt/người → tracking theo người
            → embedding + UNKNOWN → liveness theo track
            → nhiều tay/pose → gán chủ thể → lọc ổn định cử chỉ
            → AuthorizationPolicy → CommandMapper → CommandTransport
```

Quyền phải thuộc từng `track_id`, có thời hạn và mất hiệu lực khi mất track, đổi người, lỗi, nghi ngờ giả mạo hoặc hết phiên. Sự xuất hiện của thành viên không cấp quyền chung cho cả khung hình. Tay không gán chắc chắn cho người đã xác thực không được tạo lệnh.

`AuthorizationPolicy` không đọc camera, không biết laptop/Jetson và không gọi SPI. `CommandMapper` chỉ dùng cấu hình giao thức đã xác nhận. `MockTransport` ghi rõ là mô phỏng; `SPITransport` về sau nhận cùng kiểu lệnh nhưng cần phép đo chân thiết bị thật để nghiệm thu.

Khi mất an toàn, khóa quyền ngay. Hành động dừng phần cứng chỉ dùng đúng byte STOP/giao thức đã được cung cấp; chưa có giao thức thì không bịa byte STOP.

## Các cổng nghiệm thu theo thứ tự

| Giai đoạn | Kết quả phải có trước khi chuyển tiếp |
|---|---|
| 0 — Môi trường/webcam | Mở webcam thật, chạy ổn định, baseline FPS/độ phân giải thực nhận, log lỗi đã biết và phiên bản mã có thể chạy lại |
| 1 — Nhiều mặt/tracking | Video ba người ra/vào, thay vị trí, mặt nhỏ/che khuất; bbox và ID độc lập, không chỉ chọn mặt lớn nhất |
| 2 — Thành viên/UNKNOWN | Template chỉ của `member_001`, phép thử phiên độc lập cho member và hai outsiders, ngưỡng có căn cứ |
| 3 — PAD/liveness | Log người thật, ảnh điện thoại, giấy in, video phát lại; challenge ngẫu nhiên và giới hạn được ghi nhận |
| 4 — Quyền theo track | Chưa vượt liveness không ARMED; mất track/hết hạn/lỗi khóa quyền; không chuyển quyền giữa người |
| 5 — Cử chỉ/chủ thể | Dùng nhãn chính thức khi được cung cấp; demo nhiều người làm cử chỉ, gán chủ thể đúng hoặc từ chối khi mơ hồ |
| 6 — Mô phỏng byte | Log quyết định và đối chiếu mapping chính thức; trạng thái chưa cấu hình chặn đầu ra lệnh |
| 7 — RTSP/Jetson/SPI | Benchmark thiết bị thật, giữ nguyên lõi nghiệp vụ, xác minh byte tại đúng chân SPI |
| 8 — STM32/động cơ | Video luồng đầy đủ và tình huống lỗi/timeout đưa động cơ về trạng thái an toàn |

Không chuyển sang giai đoạn tiếp theo chỉ vì giao diện hiển thị được. Mỗi giai đoạn cần kết quả test, log, lỗi đã biết và commit chạy lại được, theo điều kiện chặn trong AGENTS.md.

## Dữ liệu và khả năng chạy lại

Chỉ `member_001` được đăng ký; `outsider_001` và `outsider_002` chỉ dùng để kiểm thử khi đồng ý tham gia. Ảnh mặt, embedding và video lưu ở vùng dữ liệu riêng bị Git bỏ qua. Dữ liệu thu thập về sau cần metadata phiên, ánh sáng, vị trí và nhãn thật/giả; tách đăng ký/hiệu chỉnh/test theo phiên quay để tránh dùng các frame gần nhau cho nhiều tập.

Giai đoạn 1 dùng YuNet 2023mar từ OpenCV Zoo, ghim SHA256 và MIT license trong
`models/public_models`. Kiểm thử model trên fixture không thay thế phép đo webcam.
Các model về sau vẫn phải kiểm giấy phép, môi trường và đánh giá bằng dữ liệu thật.
