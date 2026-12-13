# Test PAD — block ảnh điện thoại đầu tiên

T03_P01_001–004: ảnh test T01 giữ riêng, normal/60cm/chính diện0°. Người thử xác nhận đã chép/mở đúng photo_TEST_T01.jpg, đúng mặt mình, ảnh tĩnh và mặt thật ngoài khung. Điều kiện/ảnh trên thiết bị do người thử khai báo; hash nguồn cục bộ khớp manifest nhưng không chứng minh độc lập nội dung màn hình.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T03_P01_001 | 141 | SPOOF | False | False |
| T03_P01_002 | 130 | SPOOF | False | False |
| T03_P01_003 | 133 | SPOOF | False | False |
| T03_P01_004 | 133 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 16.693, PAD inference p95 4.909ms, pipeline p95 32.790ms.

| Chỉ số ảnh điện thoại | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER PHONE_PHOTO (binary) | 0/4 | 0.00% |
| APNRR PHONE_PHOTO | 0/4 | 0.00% |
| Từng temporal LIVE khi giả mạo | 0/4 | 0.00% |

Lũy kế **44/80** lượt: {'LIVE': 19, 'UNKNOWN': 4, 'SPOOF': 21}. Giữ ba UNKNOWN ảnh in và một UNKNOWN người thật. Replay chưa đo, APCER replay/tổng hợp3nhóm N/A. Không lấy 4lượt ảnh điện thoại suy rộng độ chính xác chung.

## Frame và quality

- T03_P01_001: scored 141/141; raw reasons {'SPOOF_THRESHOLD_MET': 139, 'INCONCLUSIVE_SCORE': 2}; quality reasons {}; face counts {1: 141}.
- T03_P01_002: scored 130/130; raw reasons {'SPOOF_THRESHOLD_MET': 130}; quality reasons {}; face counts {1: 130}.
- T03_P01_003: scored 66/133; raw reasons {'SPOOF_THRESHOLD_MET': 66, 'LOW_QUALITY': 67}; quality reasons {'SMALL_FACE': 67}; face counts {1: 133}.
- T03_P01_004: scored 133/133; raw reasons {'SPOOF_THRESHOLD_MET': 133}; quality reasons {}; face counts {1: 133}.

Quality flag có thể chồng nhau; giữ mọi UNKNOWN/NO_FACE/ERROR và transient LIVE nếu có. Không retry để thay kết quả hoặc hạ model/quality/crop/threshold theo test.
Đã replay nhân quả toàn bộ 6979frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi khi báo cáo; không pending trial.
Chỉ passive+temporal PAD của P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Không tuyên bố đạt chuẩn hoặc điểm số.

Tiếp theo theo manifest: PHONE_PHOTO005–008, bright/60cm/-15°. Giữ cùng ảnh tĩnh, xoay điện thoại trái nhẹ, mặt thật ngoài; chờ xác nhận bố trí trước đo.
