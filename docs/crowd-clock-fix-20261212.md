# Kiểm tra webcam và sửa mốc thời gian challenge — 12/12/2026

Hai lượt đầu của luồng crowd đã đo với riêng người dùng, không có outsider,
ảnh/video giả mạo hoặc nhiều người thật. Chỉ lưu log, không ghi ảnh/video.
Chưa có TRUE trong hai lượt này; không sửa hoặc loại các kết quả đó.

| Lượt | Thời gian | Frame | FPS | TRUE | PENDING | UNKNOWN |
|---|---:|---:|---:|---:|---:|---:|
| C01 | 60,086 s | 921 | 15,328 | 0 | 252 | 669 |
| C01_R001 | 90,035 s | 1275 | 14,161 | 0 | 1271 | 4 |

C01 có 562 frame INSUFFICIENT_CONTEXT; challenge thường bị hủy. Lượt đo lại
người dùng lùi xa hơn: 1275/1275 raw PAD LIVE, 1271 frame nhận xuan_huan, bốn
frame ổn định danh tính ban đầu. Challenge hoàn tất bảy bước nhưng policy
khóa vì sai hợp đồng thời hạn, sau đó yêu cầu xác thực lại đúng cơ chế an toàn.
Những frame có tương quan này không phải các lượt độc lập hoặc accuracy.

## Lỗi tích hợp được tái lập

Frame đầu tiên PASSED của C01_R001 là frame 672: timestamp nhận frame
`3237010 ms`, deadline checker xuất `3247052 ms`. Policy yêu cầu deadline không
vượt timestamp nguồn + TTL 10000 ms = `3247010 ms`; chênh 42 ms. Checker dùng
thời điểm sau suy luận cho challenge, trong khi policy/luồng legacy dùng mốc
nhận frame. Vì vậy một challenge hợp lệ bị INVALID_LIVENESS_DEADLINE; token bị
chặn tiếp bằng REAUTH_REQUIRED. Policy không bị nới để bỏ qua lỗi này.

Sửa riêng TrackLivenessChecker: đưa timestamp nhận frame vào ActiveChallenge,
giữ kiểm tra độ cũ bằng đồng hồ sau inference. Deadline cố định từ bằng chứng
nguồn, không trượt theo frame mới. Nếu bằng chứng hết hạn trong thời gian xử
lý, xuất EXPIRED và thu hồi quyền thay vì nâng deadline hoặc làm crash phiên.
Mô hình, preprocessing, crop, quality gate, PAD/recognition threshold, temporal
veto, TTL và AuthorizationPolicy đều giữ nguyên.

## Kiểm thử trước/sau và giới hạn

Năm regression dùng ActiveChallenge/TemporalDecision/AuthorizationPolicy thật,
pose số học và PAD giả lập, không dùng chúng làm trial người thật:

- Trước sửa: hai test tái lập deadline dư 42 ms và vi phạm bound thất bại đúng
  lỗi đã quan sát. [Log trước sửa](evidence/crowd-clock-20261212-before-tests.txt).
- Sau sửa: delay 42 ms cho VERIFIED rồi ARMED khi đủ bằng chứng; deadline
  không trượt khi delay thay đổi; hết hạn đúng biên xử lý thành EXPIRED;
  deadline bị bơm vẫn bị policy từ chối; SPOOF sau xác thực vẫn veto/thu hồi.
- [Toàn bộ 676 test PASS](evidence/crowd-clock-20261212-tests.txt). Đây là kiểm
  chứng phần mềm, chưa chứng minh TRUE qua webcam trên bản sửa. Cần phiên mới
  với fingerprint mới trước khi tuyên bố sửa xong về thực nghiệm.

Log gốc hai lượt tại `logs/private/20261212T011940-038d3b30.*` và
`logs/private/20261212T012318-e6d68c99.*`. Setup và review riêng trong
`reports/crowd_self_pilot_20261212T011906656235Z/`; không chỉnh plan/fingerprint
hoặc CSV PAD 80 lượt cũ. Sau thay đổi runtime tạo run mới, không ghi đè lượt cũ.
FALSE outsider, nhiều người thật, cử chỉ, attack và camera IP chưa được đo ở đây.
