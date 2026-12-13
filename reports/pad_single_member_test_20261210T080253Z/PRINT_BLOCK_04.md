# Test PAD — block ảnh in thứ tư

T02_P01_013–016: ánh sáng normal, khoảng45cm, giấy lệch trái khoảng15° (planned -15). Điều kiện người thử xác nhận trước đo, chưa đo độc lập; giấy cùng nguồn mới trong test theo khai báo, chưa có file/hash gốc.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T02_P01_013 | 132 | SPOOF | False | False |
| T02_P01_014 | 155 | SPOOF | False | False |
| T02_P01_015 | 133 | SPOOF | False | False |
| T02_P01_016 | 136 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 17.316, PAD inference p95 3.376 ms, pipeline p95 29.664 ms.

| Chỉ số ảnh in (16 lượt lũy kế) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER ảnh in (binary) | 0/13 | 0.00% |
| APNRR ảnh in | 3/16 | 18.75% |
| Từng temporal LIVE khi giả mạo | 0/16 | 0.00% |

Lũy kế **36/80** lượt: {'LIVE': 19, 'UNKNOWN': 4, 'SPOOF': 13}. PHONE_PHOTO và REPLAY_VIDEO chưa đo, APCER hai nhóm N/A; người thật BPNRR 1/20, BPCER binary 0/19.

## Frame và lỗi còn lại

- T02_P01_013: scored 124/132; raw reasons {'SPOOF_THRESHOLD_MET': 124, 'LOW_QUALITY': 8}; quality reasons {'BLUR': 8}; face counts {1: 132}.
- T02_P01_014: scored 155/155; raw reasons {'SPOOF_THRESHOLD_MET': 155}; quality reasons {}; face counts {1: 155}.
- T02_P01_015: scored 132/133; raw reasons {'SPOOF_THRESHOLD_MET': 132, 'LOW_QUALITY': 1}; quality reasons {'LOW_CONFIDENCE': 1}; face counts {1: 133}.
- T02_P01_016: scored 136/136; raw reasons {'SPOOF_THRESHOLD_MET': 136}; quality reasons {}; face counts {1: 136}.

Giữ ba UNKNOWN ảnh in từ các block trước, không tính thành SPOOF đúng hoặc xóa để cải thiện kết quả. Quality flag có thể chồng nhau. Không retry để thay kết quả; không chỉnh model/quality/crop/threshold theo test.
Đã replay nhân quả toàn bộ 5840 frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi khi báo cáo; không pending trial.
Chỉ passive+temporal PAD một P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Không suy hiệu quả chung, đạt chuẩn hoặc điểm số.

Tiếp theo theo manifest: PRINT017–020, ánh sáng normal, khoảng80cm, giấy lệch phải khoảng15° (planned +15); mặt thật ngoài khung. Cần xác nhận bố trí trước đo.
