# Test PAD — block ảnh điện thoại thứ tư

T03_P01_013–016: cùng ảnh test T01 giữ riêng, normal/45cm/-15°. Người thử xác nhận trước đo ảnh tĩnh và mặt thật ngoài khung; điều kiện/ảnh trên thiết bị do người thử khai báo, chưa đo/ghi hình kiểm chứng độc lập.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T03_P01_013 | 121 | SPOOF | False | False |
| T03_P01_014 | 133 | SPOOF | False | False |
| T03_P01_015 | 172 | SPOOF | False | False |
| T03_P01_016 | 134 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 17.434, PAD inference p95 4.807ms, pipeline p95 35.658ms.

| Chỉ số ảnh điện thoại (16 lượt lũy kế) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER PHONE_PHOTO (binary) | 0/16 | 0.00% |
| APNRR PHONE_PHOTO | 0/16 | 0.00% |
| Từng temporal LIVE khi giả mạo | 0/16 | 0.00% |

Lũy kế **56/80** lượt: {'LIVE': 19, 'UNKNOWN': 4, 'SPOOF': 33}. Giữ ba UNKNOWN ảnh in và một UNKNOWN người thật. Replay chưa đo, APCER replay/tổng hợp3nhóm N/A. Lặp cùng một ảnh/điện thoại không chứng minh tổng quát hóa.

## Frame và quality

- T03_P01_013: scored 121/121; raw reasons {'SPOOF_THRESHOLD_MET': 121}; quality reasons {}; face counts {1: 121}.
- T03_P01_014: scored 133/133; raw reasons {'SPOOF_THRESHOLD_MET': 133}; quality reasons {}; face counts {1: 133}.
- T03_P01_015: scored 172/172; raw reasons {'SPOOF_THRESHOLD_MET': 172}; quality reasons {}; face counts {1: 172}.
- T03_P01_016: scored 134/134; raw reasons {'SPOOF_THRESHOLD_MET': 134}; quality reasons {}; face counts {1: 134}.

Đã replay nhân quả toàn bộ 8818frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi khi báo cáo; không pending trial.
Quality flag có thể chồng nhau. Giữ mọi UNKNOWN/NO_FACE/ERROR và transient LIVE nếu có; không retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo test. Chỉ passive+temporal PAD của P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Không tuyên bố đạt chuẩn/điểm.

Tiếp theo theo manifest: PHONE_PHOTO017–020, normal/80cm/+15°. Giữ cùng ảnh tĩnh, xoay điện thoại phải nhẹ, mặt thật ngoài; chờ xác nhận bố trí trước đo.
