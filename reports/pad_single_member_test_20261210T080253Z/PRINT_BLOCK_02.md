# Test PAD — block ảnh in thứ hai

T02_P01_005–008: ánh sáng bright, khoảng 60 cm, giấy lệch trái khoảng15° (planned -15). Điều kiện do người thử xác nhận trước đo, không đo độc lập. Giấy cùng nguồn mới trong run test; chưa có file/hash gốc để kiểm chứng độc lập nguồn.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T02_P01_005 | 133 | SPOOF | False | False |
| T02_P01_006 | 133 | UNKNOWN | False | False |
| T02_P01_007 | 151 | SPOOF | False | False |
| T02_P01_008 | 146 | UNKNOWN | False | False |

Block final: {'SPOOF': 2, 'UNKNOWN': 2}; FPS 17.518, PAD inference p95 5.149 ms, pipeline p95 34.757 ms.

| Chỉ số ảnh in (lũy kế 8 lượt) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER ảnh in (binary) | 0/5 | 0.00% |
| APNRR (mọi ảnh in) | 3/8 | 37.50% |
| Từng temporal LIVE khi giả mạo | 0/8 | 0.00% |

Lũy kế **28/80** lượt: {'LIVE': 19, 'UNKNOWN': 4, 'SPOOF': 5}. PHONE_PHOTO và REPLAY_VIDEO chưa đo nên APCER hai nhóm N/A. BPNRR người thật vẫn 1/20 = 5%; BPCER binary 0/19.

## Quality và non-response

- T02_P01_005: scored 37/133; raw reasons {'LOW_QUALITY': 96, 'SPOOF_THRESHOLD_MET': 37}; quality reasons {'BLUR': 96, 'LOW_CONFIDENCE': 7}; face counts {1: 133}.
- T02_P01_006: scored 0/133; raw reasons {'LOW_QUALITY': 133}; quality reasons {'SMALL_FACE': 132, 'BLUR': 75, 'LOW_CONFIDENCE': 4}; face counts {1: 133}.
- T02_P01_007: scored 54/151; raw reasons {'SPOOF_THRESHOLD_MET': 54, 'LOW_QUALITY': 97}; quality reasons {'SMALL_FACE': 97}; face counts {1: 151}.
- T02_P01_008: scored 0/146; raw reasons {'LOW_QUALITY': 146}; quality reasons {'BLUR': 13, 'SMALL_FACE': 144, 'LOW_CONFIDENCE': 6}; face counts {1: 146}.

UNKNOWN giữ là non-response, không đổi thành SPOOF đúng. Cờ quality có thể chồng nhau, không cộng thành frame độc lập. Không chạy retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo kết quả test.

Đã replay nhân quả toàn bộ 4692 frame lũy kế, đối chiếu từng prefix/final; fingerprint code/config/model/environment khớp. SHA256 CSV/manifest không đổi khi tạo báo cáo; không có pending trial.

Chỉ passive+temporal PAD của một P01; không đánh giá danh tính/challenge/quyền điều khiển, không lưu raw ảnh/video webcam. Chưa kết luận accuracy chung, đạt chuẩn hoặc mốc điểm.

Tiếp theo theo manifest: PRINT 009–012, ánh sáng low, khoảng60cm, giấy lệch phải khoảng15° (planned +15). Giữ giấy cố định và mặt thật ngoài khung; đợi xác nhận trước đo.
