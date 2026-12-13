# Test PAD — block ảnh in đầu tiên

Đã đo T02_P01_001–004; giấy in mới theo khai báo người thử, ánh sáng normal, khoảng 60 cm, chính diện. Mặt thật ngoài khung theo xác nhận trước đo. Không có raw video để kiểm chứng độc lập; file/hash nguồn giấy chưa có.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T02_P01_001 | 152 | UNKNOWN | False | False |
| T02_P01_002 | 132 | SPOOF | False | False |
| T02_P01_003 | 141 | SPOOF | False | False |
| T02_P01_004 | 133 | SPOOF | False | False |

Block final: {'UNKNOWN': 1, 'SPOOF': 3}; FPS 17.362, PAD inference p95 3.367 ms, pipeline p95 29.441 ms.

| Chỉ số ảnh in | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER ảnh in (binary) | 0/3 | 0.00% |
| APNRR (mọi ảnh in) | 1/4 | 25.00% |
| Từng temporal LIVE khi giả mạo | 0/4 | 0.00% |

Lũy kế **24/80** lượt: {'LIVE': 19, 'UNKNOWN': 2, 'SPOOF': 3}. PHONE_PHOTO và REPLAY_VIDEO chưa đo, APCER hai nhóm là N/A. BPNRR người thật vẫn 1/20 = 5%; BPCER binary 0/19.

## Non-response và chất lượng

- T02_P01_001: scored 0/152; raw reasons {'LOW_QUALITY': 152}; quality reasons {'BLUR': 152, 'LOW_CONFIDENCE': 1}; face counts {1: 152}.
- T02_P01_002: scored 88/132; raw reasons {'LOW_QUALITY': 44, 'SPOOF_THRESHOLD_MET': 88}; quality reasons {'BLUR': 44}; face counts {1: 132}.
- T02_P01_003: scored 89/141; raw reasons {'LOW_QUALITY': 52, 'SPOOF_THRESHOLD_MET': 89}; quality reasons {'BLUR': 47, 'SMALL_FACE': 5}; face counts {1: 141}.
- T02_P01_004: scored 125/133; raw reasons {'LOW_QUALITY': 8, 'SPOOF_THRESHOLD_MET': 125}; quality reasons {'BLUR': 8}; face counts {1: 133}.

UNKNOWN giữ là non-response, không tính thành SPOOF đúng. Các cờ chất lượng có thể đồng thời xuất hiện nên không cộng thành số frame độc lập. Không chạy retry thay kết quả, không thay model/ngưỡng/crop để làm đẹp test.

Đã replay nhân quả toàn bộ 4129 frame lũy kế, đối chiếu từng prefix/final; fingerprint code/config/model/environment khớp, SHA256 CSV/manifest không đổi trong quá trình tạo báo cáo. Chỉ passive+temporal PAD, không đo quyền điều khiển/danh tính/challenge. Không có tuyên bố đạt chuẩn/điểm hoặc không thể bị giả mạo.

Tiếp theo theo lịch: PRINT 005–008, ánh sáng bright, khoảng 60 cm, xoay giấy lệch trái khoảng 15° (planned -15). Giữ mặt thật ngoài khung, đợi xác nhận bố trí trước đo.
