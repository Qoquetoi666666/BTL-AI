# Nhãn Huấn tự động, không yêu cầu quay đầu

Theo yêu cầu mới, chế độ này hiển thị **TRUE khi khớp Huấn và passive PAD LIVE
ổn định**, không chạy chuỗi quay đầu. FALSE vẫn cần nonmatch và PAD LIVE ổn
định; SPOOF cần bằng chứng PAD âm đủ chắc. Chưa đủ chất lượng, mặt khuất,
crop chứa mặt khác, gray-zone hoặc veto vẫn PENDING/UNKNOWN. Không ép mọi
khuôn mặt phải thuộc một trong ba nhãn.

```bash
bash scripts/crowd_huan_auto.sh --seconds 90
```

Chỉ `xuan_huan` thuộc allowlist của chế độ này. Giữ ngưỡng nhận dạng, checkpoint
MiniFASNetV2/SFace/YuNet, preprocessing 80×80 BGR và quality/context gate. Giữ
candidate phục hồi ID 500 ms đã được tách [ở giai đoạn trước](crowd-huan-only-20261213.md).
Mỗi khi mất mặt, identity/PAD phải lập bằng chứng mới theo epoch.

## TRUE ở đây có ý nghĩa gì

Đây là **nhãn hiển thị tự động**, không phải VERIFIED/ARMED và chưa cấp quyền
động cơ. `AuthorizationPolicy` không được tạo hoặc gọi trong chế độ này;
mọi track được ghi LOCKED, `can_control=false`, không deadline quyền. Dòng
`NO CONTROL` và `TU DONG ... NO HEAD TURNS` hiển thị trên giao diện; TRUE không
được vẽ màu xanh VERIFIED. Không dùng nhãn này làm quyền toàn cục cho cử chỉ.

Chế độ cũ `scripts/crowd_huan_only.sh` giữ nguyên challenge + policy; TRUE ở
chế độ cũ vẫn là xác thực đầy đủ. Log mới có `crowd_label_mode=automatic_passive`
và `active_challenge_enabled=false`; không cộng hai định nghĩa TRUE thành một
chỉ số. Công cụ replay authorization từ chối log automatic để tránh so sai.

## Kiểm tra và bằng chứng

[716 regression đạt](evidence/crowd-huan-auto-20261213-tests.txt): nhãn tự động
không tạo challenge, không tạo policy điều khiển, mất camera vẫn khóa; ảnh
khớp Huấn vẫn SPOOF khi PAD đủ bằng chứng; mất bằng chứng của ảnh khôi phục
chặn trùng danh tính. Quality thấp, score gray, veto, hết hạn hoặc epoch cũ
không được TRUE. Mặc định có challenge vẫn qua các kiểm thử cũ.

Replay nhân quả bảy log cũ, giữ detector/identity/raw PAD/timestamp gốc và chỉ
đổi cơ chế challenge/ý nghĩa nhãn. Không suy luận ảnh, không sửa ground truth:

| Nguồn đã có | TRUE xác thực cũ | TRUE hiển thị tự động | Bằng chứng giữ nguyên |
|---|---:|---:|---|
| Hai người, `20261213T052621-724d9003` | 54 | 769 | FALSE 935; UNKNOWN 200; ảnh/điện thoại chưa xác nhận hiện diện |
| Mặt thật + ảnh tĩnh, `20261212T063048-c2d66fb5` | 206 | 602 | Ảnh ID 2: SPOOF 573, UNKNOWN 81, TRUE 0 |

Đây là thay đổi định nghĩa nhãn, **không phải tăng accuracy hoặc cấp quyền
nhiều hơn**. Thời gian đến TRUE đầu trong replay lần lượt 372 ms và 445 ms từ
frame lưu đầu, dùng đồng hồ host arrival; không phải camera-to-command hoặc
cam kết độ trễ trên máy khác. Giữ nguyên veto của hai score âm cuối lượt hai
người. Không dùng majority LIVE để bỏ bằng chứng này. Mẫu ảnh tĩnh trên chỉ
thuộc một người/một nguồn đã dùng; chưa chứng minh chống mọi replay/print.

Lượt webcam mới `20261213T053608-4720aa47` đo 90 giây nhưng **2.702/2.702 frame
không phát hiện mặt**. Không có nhãn track hoặc quyền; lỗi runtime 0, camera
đóng sạch. Không dùng lượt này làm minh chứng TRUE/FALSE/SPOOF hoặc tính accuracy.
Người dùng đã được nhắc trở lại webcam; chưa có lượt có người được xác nhận
trên bản automatic tại thời điểm lập báo cáo.

[JSON nguồn, hash, toàn bộ bảy replay và giới hạn](evidence/crowd-huan-auto-20261213-summary.json).
Chưa tính APCER, BPCER, APNRR, BPNRR hoặc FAR mới; không đánh tráo no-face thành
thành công. Tất cả log cũ giữ nguyên hash. Giai đoạn này không chụp thêm ảnh/video.

Công cụ chạy lại:

```bash
.venv/bin/python -m tools.replay_automatic_crowd \
  logs/private/20261213T052621-724d9003.jsonl \
  logs/private/20261212T063048-c2d66fb5.jsonl \
  --output /tmp/crowd_auto_replay_new.json
```

Đường dẫn output phải mới, không đè log gốc. Công cụ kiểm tra cấu hình PAD
khớp checkpoint/crop/threshold nguồn và từ chối thiếu bằng chứng, không dựng
score thay thế. Dữ liệu test PAD 80 lượt, gallery gốc và ảnh riêng tư không đổi.
