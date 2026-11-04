# Báo cáo đánh giá Face Anti-Spoofing

**Trạng thái: `NOT_EVALUATED`. Trial mới tuân thủ giao thức: 0/80 official,
0/20 pilot.** Đây là đánh giá hiện trạng và kế hoạch theo [TEST.md](TEST.md),
chưa phải báo cáo kết quả bộ test 80 lượt. Không suy ra 0% lỗi từ việc chưa đo.

## Mục tiêu và phạm vi

Chỉ đánh giá PAD trên Ubuntu/webcam, một người **P01**: người thật, ảnh in,
ảnh điện thoại và video phát lại. Không chấm face recognition, auth, cử chỉ,
SPI/STM32 hoặc điểm số môn học. Không cần outsider hay máy tính thứ hai để chạy
bốn nhóm T01–T04. Screen_photo trên màn hình khác đang hoãn, ngoài bộ cơ bản.

## Pipeline và cấu hình hiện có

Ảnh webcam → YuNet detection/chất lượng → crop vùng quanh mặt → MiniFASNetV2
→ live-score → nhãn passive. Challenge quay đầu ngẫu nhiên là lớp phụ riêng;
passive LIVE không đồng nghĩa đã hoàn tất challenge hoặc được cấp quyền.

Model pretrained Apache 2.0, 1.743.581 bytes; [manifest có nguồn và SHA256](models/public_models/pad_manifest.json).
Live-score là softmax class 1, cao hơn nghiêng về LIVE, không phải xác suất đã
hiệu chỉnh. Ngưỡng hiện có LIVE ≥0.9, SPOOF ≤0.2, còn lại UNCERTAIN; crop 2.7/min
2.0 theo [config](config/liveness.yaml). Đầu vào PAD 80×80 BGR float32, không căn
chỉnh theo SFace và không huấn luyện lại encoder. Webcam yêu cầu 640×480/30 FPS;
CPU OpenCV từ log exploratory, chưa benchmark GPU.

HEAD đã rà soát: `e452c21277625e2b8d895008cd0ce99e03f10a96`. Đây chưa là manifest
official; cần freeze mã/config/model/hash, chính sách gộp frame và non-response
trước test mới. Bộ đánh giá passive phải độc lập gate danh tính của demo.

## Bằng chứng exploratory: có thành công và có điểm yếu

| Trường hợp | Quan sát có bằng chứng | Giới hạn |
|---|---|---|
| Replay 180952 | **104 passive LIVE**; challenge ACTIVE muộn 6.991 giây, chưa PASSED/FAILED — [log](docs/evidence/stage3-replay-trials.json) | Điểm yếu PAD chưa khắc phục; không được mô tả là đã chặn một attempt đầy đủ |
| Người thật đối chứng | Phiên 898 frame có 701 passive LIVE/7 UNCERTAIN/0 SPOOF nhưng không hoàn tất challenge vì quality/context. Retry có 852 passive LIVE, ba PASSED/269 LIVE tổng hợp — [log](docs/evidence/stage3-live-control.json) | Không quy lỗi người thử; frame hoặc lần pass cùng phiên không là trial độc lập |
| Replay PLAY xác nhận | 985 PAD SPOOF, 60 PNG offline SPOOF cùng cấu hình — [log](docs/evidence/stage3-replay-confirmed.json) | Một video/thiết bị; chi tiết phần mặt người cầm ở rìa mẫu đầu được giữ lại |
| Phone photo | 330 SPOOF, 2 UNCERTAIN ở phiên cuối — [log](docs/evidence/stage3-phone-photo-retries.json) | Giữ cả các retry thiếu dữ liệu/lỗi, không chỉ chọn phiên đẹp |
| Printed photo | 449 SPOOF, 1 UNCERTAIN — [log](docs/evidence/stage3-printed-photo.json) | Ảnh P01 không kính; mặt thật lộ khi chuẩn bị được ghi theo xác nhận người dùng |
| Replay nhãn sai thủ tục | Video PAUSE/ảnh tĩnh có lẫn mặt thật — [log](docs/evidence/stage3-replay-private-capture.json) | Không đưa vào T04 như replay liên tục |

Đây là các phiên 20–90 giây chẩn đoán, chưa có protocol trial 5–10 giây bất biến
và trial CSV chính thức. Không hồi tố frame thành trial hoặc lấy mọi command
DENY của demo để chứng minh PAD không nhận nhầm giả thành thật.

## Dataset và test protocol mới

Theo TEST.md: pilot 5/loại, sau đó official 20/loại với P01, giữ pilot/validation
khỏi official. Trình diện có source_id, nhãn do người thử nhập trước, điều kiện
phân bổ trước, countdown/reset giữa trial. Ghi cả lỗi, no-face, UNKNOWN và retry.
Ảnh/video test phải tách khỏi nguồn dùng để tune; không chỉnh model/ngưỡng trên
official. Một người và một điện thoại không chứng minh hiệu quả trên người lạ.

Protocol chính đánh giá **passive PAD**, mỗi trial 5–10 giây (CLI mặc định
8 giây). Policy `last_frame_v1` dùng nhãn frame cuối, không thêm smoothing;
valid_processed chỉ true khi final LIVE/SPOOF. Sticky `ever_accepted_live` ghi
bất kỳ single-face passive LIVE hợp lệ, là proxy classifier acceptance, **không
đo quyền điều khiển**. Nhiều mặt trong bất kỳ frame đo nào làm trial contamination/
UNKNOWN, vẫn giữ sticky/lỗi. Protocol tương tác
PAD + challenge cần thời lượng đủ (challenge hiện tối đa 35 giây), báo cáo riêng;
không trộn hai mẫu số. Final decision, valid_processed và cách ghi ever-live phải
được chốt trên pilot/validation rồi freeze trong manifest.

## Kết quả formal chưa được đo

| Nhóm | Trial official dự kiến | Trial hợp lệ đã thu | APCER/BPCER |
|---|---:|---:|---|
| T01 — LIVE | 20 | 0 | BPCER `NOT_EVALUATED` |
| T02 — PRINT | 20 | 0 | APCER `NOT_EVALUATED` |
| T03 — PHONE_PHOTO | 20 | 0 | APCER `NOT_EVALUATED` |
| T04 — REPLAY_VIDEO | 20 | 0 | APCER `NOT_EVALUATED` |

APCER_worst, ACER nội bộ, Attack_Accept_Rate, BonaFide_Denial_Rate, APNRR/BPNRR,
confusion/precision/recall/F1/accuracy, FPS_processed và latency p95 đều **null /
NOT_EVALUATED** theo protocol mới. Không có biểu đồ số liệu formal khi chưa có
trial thật. Khi đo phải ghi tử số/mẫu số, phân biệt non-response và metric của
classifier với metric ever-accept. UNKNOWN/NO_FACE/ERROR không được tự tính là
SPOOF đúng; tỷ lệ lỗi mẫu số 0 là N/A. Số test phần mềm không phải mẫu số PAD.

Các FPS exploratory gồm 9.989 ở một đối chứng liveness/capture và 16.236 ở một
replay/capture: chúng có embedding, challenge, UI/I/O nên không thay kết quả
inference PAD-only của bộ test mới. [Nguồn đối chứng](docs/evidence/stage3-live-control.json),
[nguồn replay](docs/evidence/stage3-replay-confirmed.json).

## Thực hiện tiếp và khả năng chạy lại

Kiểm tra phần mềm ngày 04/11/2026: **380/380 test PASS**, không bỏ qua test;
[log đầy đủ](docs/evidence/pad-evaluation-tests.txt). Có kiểm tra công thức metric,
giữ LIVE thoáng qua, reset/cleanup, CSV/manifest/recovery, adapter YuNet/PAD thật
trên ảnh minh họa `EXAMPLE_ONLY`, và xuất PNG bằng matplotlib. Đã chạy CLI
`--help`, `plan` và `report` trên run rỗng: 0 trial, mọi metric null, không tạo
biểu đồ giả. Đây là kiểm tra công cụ, không phải 380 mẫu thực nghiệm PAD.
Chưa chạy webcam bằng runner mới; P01 cần thực hiện lượt pilot bên dưới.

CLI `scripts/eval_pad.sh` đã triển khai: `plan` tạo config/manifest mà không mở
camera; `trial` chạy một lượt với countdown/reset; `report` tính lại CSV;
`freeze` ghi review note/hash validation trước official. Kiểm thử phần mềm bằng
metadata tổng hợp không phải trial PAD thực; chưa thu pilot/official mới. Giao diện:

```bash
bash scripts/eval_pad.sh plan --phase pilot --output reports/pad_pilot --seconds 8
bash scripts/eval_pad.sh trial --run-dir reports/pad_pilot --countdown 8
bash scripts/eval_pad.sh report --run-dir reports/pad_pilot
bash scripts/eval_pad.sh freeze --run-dir reports/pad_pilot --note 'Operator validation review; no test tuning'
bash scripts/eval_pad.sh plan --phase test --output reports/pad_test --validation reports/pad_pilot
```

Trước mỗi lượt, đối chiếu manifest/source_id với ảnh/video, khoảng cách và góc
thực; giữ source_id đã phân bổ trước test. Mọi frame/trial CSV là metadata, không
tự lưu ảnh; reports riêng tư, Git bỏ qua. Retry phải giữ lượt gốc và ID mới;
`trial --repeat-of TRIAL_ID` tạo retry. Nếu bị gián đoạn, dùng `recover --run-dir`
với thư mục run để giữ lại ERROR trước khi chạy tiếp.

Report sinh từ CSV mới mỗi lần, đối chiếu manifest/frame và giữ metric của mọi
attempt cùng planned-only riêng. Pilot không được gọi là official. Đủ planned
ID, kể cả lỗi, chỉ nghĩa đã hoàn tất thu lượt. File `metrics.json`, report và PNG
0600 chỉ chứa metadata; không vẽ dữ liệu giả khi chưa có trial. PAD inference và
pipeline timing tách riêng, FPS dùng tổng frame/thời lượng thực; p95 cần ≥20
mẫu, p99 ≥100, còn thiếu là N/A.

Sau pilot/validation, thu 80 trial official bằng cùng pipeline/config và xuất
bảng theo từng tấn công, confusion (positive=SPOOF), biểu đồ lỗi/latency nếu đủ
mẫu. Giữ dữ liệu ảnh/video riêng tư; chỉ công bố báo cáo tổng hợp. Chi tiết
đánh giá, gaps và yêu cầu runner nằm tại [docs/pad_evaluation.md](docs/pad_evaluation.md).

## Kết luận hiện trạng

Pipeline đã có bằng chứng chạy được và phân biệt một số trình diện của P01,
nhưng đã quan sát passive PAD chấp nhận replay và một phiên người thật không
hoàn tất challenge. Chưa có số liệu trial formal để kết luận APCER/BPCER hoặc đạt
các mục tiêu trong TEST.md. Cần hoàn thiện bộ đánh giá và thu tập test mới có
protocol đóng băng; không tuyên bố chính xác 100% hoặc đảm bảo mốc điểm.
