# Test PAD — block LIVE thứ tư

Điều kiện khai báo trước đo: ánh sáng normal, 45 cm, -15° (quay trái nhẹ). Khoảng cách/góc/ánh sáng do người thử xác nhận, chưa đo độc lập.

| Trial | Frame | Final | Từng temporal LIVE | LIVE đầu từ frame đủ quality (ms) |
|---|---:|---|---|---:|
| T01_P01_013 | 199 | UNKNOWN | True | 276.0 |
| T01_P01_014 | 133 | LIVE | True | 290.0 |
| T01_P01_015 | 144 | LIVE | True | 294.0 |
| T01_P01_016 | 193 | LIVE | True | 364.0 |

Block: 4 lượt, final {'UNKNOWN': 1, 'LIVE': 3}; FPS tổng hợp 20.831, inference p95 4.124 ms, pipeline p95 30.493 ms.
Lũy kế **16/80** lượt: {'LIVE': 15, 'UNKNOWN': 1}. BPCER 0/15; BPNRR 1/16 = 6.25%. APCER/APNRR N/A: chưa thử tấn công trong run này.

## Lượt không phản hồi được giữ nguyên

T01_P01_013 final UNKNOWN, reason INSUFFICIENT_CONTEXT. Lý do raw của 199 frame: {'INSUFFICIENT_CONTEXT': 160, 'LIVE_THRESHOLD_MET': 39}. Quality/context cuối frame và trạng thái temporal lưu đầy đủ trong JSON kèm.
Đã từng temporal LIVE không được đổi final UNKNOWN thành LIVE. Đây vẫn là một non-response người thật trong BPNRR; sticky ever_accepted_live phục vụ metric riêng, không chứng minh quyền điều khiển. Không chạy retry để thay kết quả, không đổi khoảng cách/gate/ngưỡng trong block.

Đã replay Temporal Decision đầy đủ 2817 frame, đối chiếu từng prefix/final. Fingerprint khớp cấu hình pilot khóa; SHA256 CSV/manifest không đổi khi lập báo cáo. Giữ frame UNKNOWN/quality skip trong JSON.

Chỉ passive+temporal PAD của P01; không đo danh tính, active challenge hoặc cấp quyền. Không đổi code/model/checkpoint/preprocessing/ngưỡng; không lưu raw webcam ảnh/video. Không suy kết luận accuracy/chống giả mạo chung từ số lượt nhỏ này.

Tiếp theo: T01_P01_017–020, ánh sáng normal, khoảng 80 cm, quay phải nhẹ khoảng 15° (planned +15). Cần xác nhận đã đổi điều kiện trước khi đo.
