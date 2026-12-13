# Test PAD — block LIVE thứ ba

Điều kiện khai báo trước đo: ánh sáng low, 60 cm, +15° (quay phải nhẹ). Khoảng cách/góc/ánh sáng do người thử xác nhận, chưa đo độc lập.

| Trial | Frame | Final | LIVE đầu từ frame đủ quality (ms) |
|---|---:|---|---:|
| T01_P01_009 | 185 | LIVE | 326.0 |
| T01_P01_010 | 198 | LIVE | 345.0 |
| T01_P01_011 | 187 | LIVE | 522.0 |
| T01_P01_012 | 166 | LIVE | 364.0 |

Block: 4 lượt, final {'LIVE': 4}; FPS tổng hợp 22.961, inference p95 5.119 ms, pipeline p95 35.288 ms.
Lũy kế **12/80** lượt: {'LIVE': 12}. BPCER 0/12; BPNRR 0/12. APCER/APNRR N/A: chưa thử tấn công trong run này.

Đã replay Temporal Decision đầy đủ 2148 frame, đối chiếu từng prefix/final. Fingerprint khớp cấu hình pilot khóa; SHA256 CSV/manifest không đổi khi lập báo cáo. Giữ cả frame UNKNOWN/quality skip trong JSON, không chỉ lưu frame thành công.

Chỉ passive+temporal PAD của P01; không đo danh tính, active challenge hoặc cấp quyền. Không đổi code/model/checkpoint/preprocessing/ngưỡng; không lưu raw webcam ảnh/video. Không suy kết luận accuracy/chống giả mạo chung từ số lượt nhỏ này.

Tiếp theo: T01_P01_013–016, ánh sáng normal, khoảng 45 cm, quay trái nhẹ khoảng 15° (planned -15). Cần xác nhận đã đổi điều kiện trước khi đo.
