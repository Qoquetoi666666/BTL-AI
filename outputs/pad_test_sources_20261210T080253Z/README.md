# Chuẩn bị test PAD độc lập — P01

Đã khóa pilot làm bằng chứng, không công nhận accuracy pass. Test mới: /home/xuan-huan/Downloads/HUST- ARTIFICIAL INTELLIGENT/BTL-AI/reports/pad_single_member_test_20261210T080253Z.
Hiện **0/80** lượt, không có kết quả đo mới. Giữ nguyên MiniFASNetV2 và toàn bộ cấu hình.

Ảnh để chép vào điện thoại: /home/xuan-huan/Downloads/HUST- ARTIFICIAL INTELLIGENT/BTL-AI/outputs/pad_test_sources_20261210T080253Z/photo.jpg
Video nguồn để chép vào điện thoại: /home/xuan-huan/Downloads/HUST- ARTIFICIAL INTELLIGENT/BTL-AI/outputs/pad_test_sources_20261210T080253Z/video.webm
Đây là file T01 giữ riêng, chọn theo tên file trước khi xem score; hash khác nguồn pilot.
Video phải PLAY liên tục/phát lặp khi đo; không dùng video_120s.webm cũ thuộc validation.
Chưa suy luận PAD hoặc xem chất lượng trên file test để chọn mẫu thuận lợi.
Tờ ảnh in mới: người thử tự khai, chưa có hash file gốc để chứng minh độc lập.

## Lịch cố định trước khi đo

Mỗi loại LIVE/PRINT/PHONE_PHOTO/REPLAY_VIDEO có 20 lượt; mỗi block bốn lượt giữ cùng điều kiện:

| Số đuôi ID | Ánh sáng | Khoảng cách | Góc |
|---|---|---:|---:|
| 001–004 | bình thường | 60 cm | 0° |
| 005–008 | sáng | 60 cm | -15° |
| 009–012 | yếu | 60 cm | +15° |
| 013–016 | bình thường | 45 cm | -15° |
| 017–020 | bình thường | 80 cm | +15° |

Khoảng cách từ webcam tới mặt hoặc mặt trên giấy/màn hình. Đo bằng thước nếu có;
góc và ánh sáng không có thiết bị đo thì ghi ước lượng trong notes, không tự nhận số đo chính xác.
Đặt máy cố định, mặt giữa hình, có khoảng trống phía trên. Giữ toàn bộ UNKNOWN/NO_FACE/ERROR.
Không bỏ các lượt test xấu để chạy lại đến khi thành công; retry giữ ID liên kết, báo riêng.

Đầu tiên: cất điện thoại/ảnh in, chỉ mặt thật, ánh sáng bình thường, 60 cm, nhìn thẳng.
Sau khi người thử xác nhận sẵn sàng mới mở camera. Mỗi lượt đếm ngược rồi đo 8 giây.
Chương trình này chỉ kiểm tra passive + temporal PAD; không đo danh tính/challenge/quyền điều khiển.

Sau mỗi block: giữ log, xem lỗi thao tác; không đổi model/ngưỡng dựa trên kết quả test.
Khi đủ 80 ID, lập báo cáo APCER/BPCER/APNRR/BPNRR, FPS và latency, bao gồm mọi lỗi.
Lặp trên một người và cùng nguồn ảnh/video không chứng minh tổng quát hóa hoặc đạt chuẩn.
