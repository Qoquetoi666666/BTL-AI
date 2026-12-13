# Test PAD — block LIVE đầu tiên

Đã đo **4/80** lượt test theo lịch; cả 4 final LIVE. Chưa đo 60 lượt tấn công, chưa kết luận accuracy hoặc khả năng chống giả mạo của bộ test mới.

| Trial | Frame | Final | LIVE đầu từ frame đủ quality (ms) |
|---|---:|---|---:|
| T01_P01_001 | 139 | LIVE | 328.0 |
| T01_P01_002 | 180 | LIVE | 317.0 |
| T01_P01_003 | 189 | LIVE | 332.0 |
| T01_P01_004 | 196 | LIVE | 289.0 |

FPS tổng hợp: 21.948; PAD inference p95: 4.592 ms; pipeline p95: 31.430 ms.
BPCER 0/4; BPNRR 0/4. APCER/APNRR N/A vì chưa đo tấn công. Mẫu nhỏ, cùng một người và một điều kiện, không suy diễn hiệu quả chung.

Đã đối chiếu toàn bộ frame với Temporal Decision, kiểm tra fingerprint và SHA256 dữ liệu gốc không đổi. JSON kèm giữ cả nhãn UNKNOWN ở cấp frame và các lý do bỏ score; final LIVE không có nghĩa mọi frame đều LIVE.

Nguồn LIVE: người thử xác nhận chỉ mặt thật, giấy/điện thoại ngoài khung. Khoảng cách/góc/ánh sáng theo người thử khai báo, chưa đo độc lập. Giữ nguyên model/checkpoint/preprocessing/threshold. Không kiểm tra danh tính, active challenge hoặc cấp quyền.

Block tiếp theo theo manifest: T01_P01_005–008, ánh sáng bright, 60 cm, -15°; cần người thử xác nhận bố trí xong trước khi đo.
