# Test PAD — block LIVE thứ hai

Điều kiện khai báo trước đo: ánh sáng bright, 60 cm, -15° (quay trái nhẹ). Khoảng cách/góc/ánh sáng do người thử xác nhận, chưa đo độc lập.

| Trial | Frame | Final | LIVE đầu từ frame đủ quality (ms) |
|---|---:|---|---:|
| T01_P01_005 | 135 | LIVE | 298.0 |
| T01_P01_006 | 185 | LIVE | 305.0 |
| T01_P01_007 | 193 | LIVE | 363.0 |
| T01_P01_008 | 195 | LIVE | 362.0 |

Block: 4 lượt, final {'LIVE': 4}; FPS tổng hợp 22.065, inference p95 4.630 ms, pipeline p95 32.484 ms.
Lũy kế **8/80** lượt: {'LIVE': 8}. BPCER 0/8; BPNRR 0/8. APCER/APNRR N/A: chưa thử tấn công trong run này.

Đã replay Temporal Decision đầy đủ 1412 frame, đối chiếu từng prefix/final. Fingerprint đúng cấu hình pilot khóa; SHA256 CSV/manifest không đổi khi lập báo cáo. Giữ cả các frame UNKNOWN/quality skip trong JSON, không chỉ lưu frame thành công.

Chỉ passive+temporal PAD của P01; không đo danh tính, active challenge hoặc cấp quyền. Không đổi code/model/checkpoint/preprocessing/ngưỡng; không lưu raw webcam ảnh/video. Không suy kết luận accuracy/chống giả mạo chung từ số lượt nhỏ này.

Tiếp theo: T01_P01_009–012, ánh sáng low, khoảng 60 cm, quay phải nhẹ khoảng 15° (planned +15). Cần xác nhận đã đổi điều kiện trước khi đo.
