# Thử ảnh điện thoại — 10/12/2026

4 attempt: 3 SPOOF và 1 NO_FACE ban đầu; không attempt nào từng được temporal chấp nhận LIVE. Giữ mọi lần non-response.

| Lượt | Final | Frame | FPS | Từ frame đủ quality đầu tới SPOOF đầu (ms) |
|---|---|---:|---:|---:|
| T03_P01_001 | NO_FACE | 152 | 18.96 | không có |
| T03_P01_001_R001 | SPOOF | 132 | 16.46 | 808 |
| T03_P01_002 | SPOOF | 138 | 17.14 | 294 |
| T03_P01_003 | SPOOF | 129 | 16.07 | 1494 |

Lượt đầu không phát hiện mặt ở cả152 frame. Preview detector giúp căn ảnh; bbox cuối preview khoảng119×178px nhưng nằm thấp nên hướng dẫn nâng ảnh về giữa. Chỉ thay vị trí/phóng ảnh thực tế, không thay model, crop hoặc threshold. Các lượt còn lại đều SPOOF.

Nhãn ảnh điện thoại và mặt thật ngoài khung do người vận hành xác nhận, không kiểm chứng bằng raw video. Chỉ một người, một ảnh và cùng phiên; không khẳng định accuracy tổng quát. Không lưu ảnh/video camera; khoảng cách/ánh sáng chưa được đo, giá trị manifest là kế hoạch.

APNRR ảnh điện thoại của4 attempt là1/4; không coi NO_FACE là SPOOF đúng. Replay và PRINT chưa được đo trong run này. Xem REPORT.md và metrics.json cho metric/mẫu số hiện tại, gồm cả LIVE trước đó.
