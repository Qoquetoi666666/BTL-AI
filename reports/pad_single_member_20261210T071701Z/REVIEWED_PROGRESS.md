# Kiểm tra P01 — báo cáo có xét điều kiện thử

Snapshot trước khi thử lại replay. Các metric tự động trong REPORT.md là số liệu theo nhãn kế hoạch; cần đọc giới hạn điều kiện dưới đây.

| Loại | Attempt | Kết quả gốc | Từng được temporal chấp nhận LIVE |
|---|---:|---|---:|
| Người thật | 4 | {'UNKNOWN': 1, 'LIVE': 3} | 3 |
| Ảnh điện thoại | 4 | {'NO_FACE': 1, 'SPOOF': 3} | 0 |
| Ảnh in | 7 | {'SPOOF': 5, 'UNKNOWN': 2} | 0 |
| Video phát lại | 5 | {'SPOOF': 5} | 0 |

## Video chưa đủ bằng chứng hợp lệ

Người vận hành xác nhận có lúc video dừng hoặc mặt thật lọt vào, sau đó trả lời không nhớ lượt nào. Cả5 ID T04_P01_001..005 được đánh dấu PROTOCOL_UNVERIFIED; không dùng5 dự đoán SPOOF này để khẳng định5 replay hợp lệ hoặc APCER replay đã đạt. Giữ nguyên CSV, ground_truth, frame_predictions và metric gốc; không tự đổi các lượt thành PHONE_PHOTO. Sidecar: replay_operator_review_final.json.

Đã chuẩn bị video120s lặp cùng clip để tránh tự kết thúc, không mã hóa lại, không là nguồn độc lập mới. Cần thử lại với ID retry liên kết và xác nhận chuyển động liên tục/mặt thật ngoài khung.

## Ảnh in và các non-response

Ảnh in có5 SPOOF,2 UNKNOWN. Hai lượt UNKNOWN SMALL_FACE ban đầu vẫn được giữ; retry sau đưa giấy gần hơn không thay ngưỡng48px. Người vận hành xác nhận giấy luôn trong khung, mặt thật ngoài. File/hash ảnh in gốc không có; nguồn giấy có thể đã dùng trong pilot trước.

Người thật có1 UNKNOWN thiếu context ban đầu; ảnh điện thoại có1 NO_FACE ban đầu. Không tính các non-response thành SPOOF đúng và không xóa để tăng tỷ lệ. Chỉ một người, cùng phiên, khoảng cách và ánh sáng không đo; không phải accuracy chính thức. Không train/model/threshold hoặc quyền điều khiển được thay đổi; không lưu raw ảnh/video webcam.
