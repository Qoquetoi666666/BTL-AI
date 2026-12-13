# Test PAD — block ảnh điện thoại thứ ba

T03_P01_009–012: cùng ảnh test T01 giữ riêng, low/60cm/+15°. Người thử xác nhận trước đo ảnh tĩnh và mặt thật ngoài khung; điều kiện/ảnh trên thiết bị do người thử khai báo, chưa đo/ghi hình kiểm chứng độc lập.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T03_P01_009 | 186 | SPOOF | False | False |
| T03_P01_010 | 157 | SPOOF | False | False |
| T03_P01_011 | 141 | SPOOF | False | False |
| T03_P01_012 | 154 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 19.877, PAD inference p95 3.459ms, pipeline p95 28.741ms.

| Chỉ số ảnh điện thoại (12 lượt lũy kế) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER PHONE_PHOTO (binary) | 0/12 | 0.00% |
| APNRR PHONE_PHOTO | 0/12 | 0.00% |
| Từng temporal LIVE khi giả mạo | 0/12 | 0.00% |

Lũy kế **52/80** lượt: {'LIVE': 19, 'UNKNOWN': 4, 'SPOOF': 29}. Giữ ba UNKNOWN ảnh in và một UNKNOWN người thật. Replay chưa đo, APCER replay/tổng hợp3nhóm N/A. Lặp cùng một ảnh/điện thoại không chứng minh tổng quát hóa.

## Frame và quality

- T03_P01_009: scored 181/186; raw reasons {'SPOOF_THRESHOLD_MET': 181, 'LOW_QUALITY': 5}; quality reasons {'LOW_CONFIDENCE': 5}; face counts {1: 186}.
- T03_P01_010: scored 59/157; raw reasons {'SPOOF_THRESHOLD_MET': 59, 'LOW_QUALITY': 98}; quality reasons {'LOW_CONFIDENCE': 98}; face counts {1: 157}.
- T03_P01_011: scored 140/141; raw reasons {'SPOOF_THRESHOLD_MET': 140, 'LOW_QUALITY': 1}; quality reasons {'LOW_CONFIDENCE': 1}; face counts {1: 141}.
- T03_P01_012: scored 147/154; raw reasons {'SPOOF_THRESHOLD_MET': 147, 'LOW_QUALITY': 7}; quality reasons {'LOW_CONFIDENCE': 7}; face counts {1: 154}.

Đã replay nhân quả toàn bộ 8258frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi khi báo cáo; không pending trial.
Quality flag có thể chồng nhau. Giữ mọi UNKNOWN/NO_FACE/ERROR và transient LIVE nếu có; không retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo test. Chỉ passive+temporal PAD của P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Không tuyên bố đạt chuẩn/điểm.

Tiếp theo theo manifest: PHONE_PHOTO013–016, normal/45cm/-15°. Giữ cùng ảnh tĩnh, xoay điện thoại trái nhẹ, mặt thật ngoài; chờ xác nhận bố trí trước đo.
