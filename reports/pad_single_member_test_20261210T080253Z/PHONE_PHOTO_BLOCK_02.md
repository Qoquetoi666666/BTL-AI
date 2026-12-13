# Test PAD — block ảnh điện thoại thứ hai

T03_P01_005–008: cùng ảnh test T01 giữ riêng, bright/60cm/-15°. Người thử xác nhận trước đo ảnh tĩnh và mặt thật ngoài khung; điều kiện/ảnh trên thiết bị do người thử khai báo, chưa đo/ghi hình kiểm chứng độc lập.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T03_P01_005 | 191 | SPOOF | False | False |
| T03_P01_006 | 154 | SPOOF | False | False |
| T03_P01_007 | 146 | SPOOF | False | False |
| T03_P01_008 | 150 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 19.961, PAD inference p95 3.511ms, pipeline p95 28.700ms.

| Chỉ số ảnh điện thoại (8 lượt lũy kế) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER PHONE_PHOTO (binary) | 0/8 | 0.00% |
| APNRR PHONE_PHOTO | 0/8 | 0.00% |
| Từng temporal LIVE khi giả mạo | 0/8 | 0.00% |

Lũy kế **48/80** lượt: {'LIVE': 19, 'UNKNOWN': 4, 'SPOOF': 25}. Giữ ba UNKNOWN ảnh in và một UNKNOWN người thật. Replay chưa đo, APCER replay/tổng hợp3nhóm N/A. Tám lượt cùng một ảnh/điện thoại không chứng minh tổng quát hóa.

## Frame và quality

- T03_P01_005: scored 188/191; raw reasons {'SPOOF_THRESHOLD_MET': 154, 'INCONCLUSIVE_SCORE': 34, 'LOW_QUALITY': 3}; quality reasons {'LOW_CONFIDENCE': 3}; face counts {1: 191}.
- T03_P01_006: scored 154/154; raw reasons {'SPOOF_THRESHOLD_MET': 100, 'INCONCLUSIVE_SCORE': 54}; quality reasons {}; face counts {1: 154}.
- T03_P01_007: scored 146/146; raw reasons {'SPOOF_THRESHOLD_MET': 145, 'INCONCLUSIVE_SCORE': 1}; quality reasons {}; face counts {1: 146}.
- T03_P01_008: scored 150/150; raw reasons {'SPOOF_THRESHOLD_MET': 149, 'INCONCLUSIVE_SCORE': 1}; quality reasons {}; face counts {1: 150}.

Quality flag có thể chồng nhau; giữ mọi UNKNOWN/NO_FACE/ERROR và transient LIVE nếu có. Không retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo test.
Đã replay nhân quả toàn bộ 7620frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi khi báo cáo; không pending trial.
Chỉ passive+temporal PAD của P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Không tuyên bố đạt chuẩn hoặc điểm số.

Tiếp theo theo manifest: PHONE_PHOTO009–012, low/60cm/+15°. Giữ cùng ảnh tĩnh, xoay điện thoại phải nhẹ, mặt thật ngoài; chờ xác nhận bố trí trước đo.
