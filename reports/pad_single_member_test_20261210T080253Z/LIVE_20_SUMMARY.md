# Test PAD — đủ 20 lượt người thật

**20/80 lượt đã đo**, gồm đủ 20 LIVE theo kế hoạch. Kết quả cuối: 19 LIVE, 1 UNKNOWN (T01_P01_013). Chưa đo PRINT/PHONE_PHOTO/REPLAY_VIDEO trong run test này.

| Lượt | Ánh sáng | Khoảng cách khai báo | Góc khai báo | Final |
|---|---|---:|---:|---|
| T01_P01_001–T01_P01_004 | normal | 60.0 cm | 0.0° | {'LIVE': 4} |
| T01_P01_005–T01_P01_008 | bright | 60.0 cm | -15.0° | {'LIVE': 4} |
| T01_P01_009–T01_P01_012 | low | 60.0 cm | 15.0° | {'LIVE': 4} |
| T01_P01_013–T01_P01_016 | normal | 45.0 cm | -15.0° | {'UNKNOWN': 1, 'LIVE': 3} |
| T01_P01_017–T01_P01_020 | normal | 80.0 cm | 15.0° | {'LIVE': 4} |

BPCER = 0/19 = 0.00% (chỉ kết quả nhị phân). BPNRR = 1/20 = 5.00% (gồm UNKNOWN). APCER/APNRR = N/A vì chưa đo tấn công.
Cả 20 lượt từng có thời điểm temporal LIVE, nhưng lượt 013 cuối UNKNOWN vẫn phải giữ là non-response. Đây là acceptance của bộ phân loại, không phải xác nhận danh tính, challenge hoặc quyền điều khiển.

## Block cuối 017–020

| Trial | Frame | Final | LIVE đầu từ frame đủ quality (ms) |
|---|---:|---|---:|
| T01_P01_017 | 177 | LIVE | 314.0 |
| T01_P01_018 | 193 | LIVE | 342.0 |
| T01_P01_019 | 189 | LIVE | 286.0 |
| T01_P01_020 | 195 | LIVE | 366.0 |

Block cuối: FPS 23.478, PAD inference p95 4.571 ms, pipeline p95 32.482 ms.
Tổng 20 lượt: FPS 22.256, PAD inference p95 4.636 ms, pipeline p95 32.460 ms. FPS bao gồm acquisition/UI/I/O; pipeline không gồm các phần đó và decision. LIVE đầu tính từ host arrival, không phải sensor-to-command; cửa sổ trial khoảng 8 giây được giữ riêng.

## Lỗi còn lại và tính toàn vẹn

T01_P01_013 có 160/199 frame INSUFFICIENT_CONTEXT; mặt đủ nét nhưng crop scale tối thiểu 2.0 không vừa khung. Không hạ ngưỡng/crop hoặc dùng sticky LIVE để đổi kết quả cuối. Xem LIVE_BLOCK_04.md và JSON chẩn đoán.
Đã replay nhân quả 3571 frame, đối chiếu từng prefix và final bằng Temporal Decision gốc. Fingerprint code/config/model/environment khớp; các SHA256 CSV/manifest không đổi khi tạo báo cáo. Không sửa ground truth hoặc xóa UNKNOWN. Không retry thay kết quả.

Một P01, mỗi điều kiện 4 lượt tương quan; chưa đo độc lập khoảng cách/góc/lux. Giữ nguyên MiniFASNetV2/checkpoint/preprocessing/quality/threshold/policy, không train. Không lưu raw webcam ảnh/video. Không dùng genuine-only để tuyên bố chống giả mạo hoặc đạt chuẩn/điểm.

Tiếp theo theo manifest: PRINT T02_P01_001–004, dùng tờ ảnh in mới người thử đã khai báo, ánh sáng normal, 60 cm, chính diện 0°. Tờ giấy trong khung, mặt thật ngoài suốt lượt. Nguồn file/hash giấy chưa có nên độc lập nguồn giấy chỉ dựa khai báo; cần xác nhận sẵn sàng trước đo.
