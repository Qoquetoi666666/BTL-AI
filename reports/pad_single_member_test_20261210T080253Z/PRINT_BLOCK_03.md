# Test PAD — block ảnh in thứ ba

T02_P01_009–012: ánh sáng low, khoảng60cm, giấy lệch phải khoảng15° (planned +15). Điều kiện người thử xác nhận trước đo, chưa đo độc lập; giấy cùng nguồn mới trong test theo khai báo, chưa có file/hash gốc.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T02_P01_009 | 152 | SPOOF | False | False |
| T02_P01_010 | 151 | SPOOF | False | False |
| T02_P01_011 | 130 | SPOOF | False | False |
| T02_P01_012 | 159 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 18.426, PAD inference p95 3.499 ms, pipeline p95 27.860 ms.

| Chỉ số ảnh in (12 lượt lũy kế) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER ảnh in (binary) | 0/9 | 0.00% |
| APNRR ảnh in | 3/12 | 25.00% |
| Từng temporal LIVE khi giả mạo | 0/12 | 0.00% |

Lũy kế **32/80** lượt: {'LIVE': 19, 'UNKNOWN': 4, 'SPOOF': 9}. PHONE_PHOTO và REPLAY_VIDEO chưa đo, APCER hai nhóm N/A; người thật BPNRR 1/20, BPCER binary 0/19.

## Frame và lỗi còn lại

- T02_P01_009: scored 25/152; raw reasons {'LOW_QUALITY': 127, 'SPOOF_THRESHOLD_MET': 25}; quality reasons {'SMALL_FACE': 127, 'LOW_CONFIDENCE': 65}; face counts {1: 152}.
- T02_P01_010: scored 112/151; raw reasons {'SPOOF_THRESHOLD_MET': 112, 'LOW_QUALITY': 39}; quality reasons {'SMALL_FACE': 39}; face counts {1: 151}.
- T02_P01_011: scored 36/130; raw reasons {'LOW_QUALITY': 94, 'SPOOF_THRESHOLD_MET': 36}; quality reasons {'SMALL_FACE': 59, 'BLUR': 65}; face counts {1: 130}.
- T02_P01_012: scored 155/159; raw reasons {'SPOOF_THRESHOLD_MET': 155, 'LOW_QUALITY': 4}; quality reasons {'SMALL_FACE': 4}; face counts {1: 159}.

Giữ ba UNKNOWN ảnh in từ các block trước, không tính thành SPOOF đúng hoặc xóa để cải thiện kết quả. Các quality flag có thể chồng nhau. Không retry để thay kết quả; không chỉnh model/quality/crop/threshold theo test.
Đã replay nhân quả toàn bộ 5284 frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi khi báo cáo; không pending trial.
Chỉ passive+temporal PAD một P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Không suy hiệu quả chung, đạt chuẩn hoặc điểm số.

Tiếp theo theo manifest: PRINT013–016, ánh sáng normal, khoảng45cm, giấy lệch trái khoảng15° (planned -15); mặt thật ngoài khung. Cần xác nhận bố trí trước đo.
