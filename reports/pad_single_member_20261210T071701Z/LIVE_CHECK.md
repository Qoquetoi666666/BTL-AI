# Kiểm tra trực tiếp một người — 10/12/2026

Tổng 4 attempt: 3 LIVE, 1 UNKNOWN. Sau chỉnh vị trí: 3 lượt liên tiếp LIVE. Giữ cả lượt UNKNOWN ban đầu.

| Lượt | Kết quả | Frame | FPS | Từ frame đủ quality đầu đến LIVE đầu (ms) |
|---|---|---:|---:|---:|
| T01_P01_001 | UNKNOWN | 180 | 22.36 | không có |
| T01_P01_001_R001 | LIVE | 126 | 15.67 | 322 |
| T01_P01_002 | LIVE | 185 | 23.05 | 317 |
| T01_P01_003 | LIVE | 145 | 18.01 | 296 |

Lượt đầu: 180/180 frame INSUFFICIENT_CONTEXT, không có PAD score; mặt quá lớn và sát mép trên. Giữ nguyên crop/model/ngưỡng, chỉ hướng dẫn chỉnh vị trí. Các lượt sau spoof_veto=false.

Độ trễ cột trên đo từ host arrival của frame đủ quality đầu tiên tới quyết định LIVE đầu tiên, không phải sensor-to-command. Trường decision_latency_ms trong CSV vẫn giữ nguyên thời lượng tới deadline khoảng 8 giây, không bị sửa.

Nhãn LIVE do người vận hành khai báo. Chỉ một người, cùng phiên; khoảng cách và ánh sáng chưa được đo độc lập. Mốc 60cm trong manifest là kế hoạch, có thể khác sau chỉnh vị trí; không dùng làm phép so khoảng cách chuẩn.

Chưa thu ảnh điện thoại/ảnh in/replay trong run này; chưa có APCER/APNRR hoặc kết luận chống giả mạo. Chưa đánh giá danh tính, challenge hoặc cấp quyền. Không lưu ảnh/video. Pilot chưa hoàn tất: 3/20 planned ID và 1 retry.

Báo cáo metrics tính lại từ CSV: REPORT.md. Số liệu chi tiết từng frame: frame_predictions.csv.
