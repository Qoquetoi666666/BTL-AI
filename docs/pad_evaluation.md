# Đánh giá Face Anti-Spoofing theo TEST.md

**Trạng thái chính thức: `NOT_EVALUATED` — 0 trial mới tuân thủ protocol đã chạy.**
Tài liệu căn cứ toàn bộ [TEST.md](../TEST.md), giữ nguyên file yêu cầu. Phạm vi
chỉ PAD trên Ubuntu/webcam với **P01**, không đánh giá danh tính, quyền điều khiển,
cử chỉ hoặc phần cứng. Chưa cần người thứ hai, Jetson hoặc màn hình thứ hai.

## Đánh giá hiện trạng từ bằng chứng exploratory

| Bằng chứng | Có thể kết luận | Chưa thể kết luận |
|---|---|---|
| [Replay 180952](evidence/stage3-replay-trials.json) | 104 quan sát passive LIVE trên kịch bản mang nhãn replay là điểm yếu PAD; challenge bắt đầu tại 52.894 giây, chỉ ACTIVE 6.991 giây, chưa PASSED/FAILED | Không gọi đây là PAD chặn thành công hoặc challenge từ chối một lượt đầy đủ |
| [Đối chứng người thật](evidence/stage3-live-control.json) | Phiên 190252 có 701 passive LIVE/7 UNCERTAIN/0 SPOOF nhưng challenge bị hủy do quality/context; retry 190646 có 852 passive LIVE, ba PASSED và 269 LIVE tổng hợp | Không quy lỗi thao tác khi chưa có bằng chứng; ba lần hoàn tất cùng phiên không là ba test độc lập |
| [Replay PLAY được xác nhận](evidence/stage3-replay-confirmed.json) | Một video/cấu hình có 985 PAD SPOOF; 60 PNG offline đều SPOOF | Chưa khắc phục ca 104 LIVE cũ; 60 ảnh không phải 60 trial. Mẫu đầu có phần mặt dưới người cầm ở rìa, không tự gán ground truth cho mọi track |
| [Phone photo](evidence/stage3-phone-photo-retries.json) | Phiên cuối có 330 SPOOF, 2 UNCERTAIN sau các retry thiếu chất lượng/ngữ cảnh và một lỗi GUI | Không loại các retry bất lợi rồi báo accuracy của frame như trial accuracy |
| [Printed photo](evidence/stage3-printed-photo.json) | 449 SPOOF, một UNCERTAIN với ảnh không kính; người dùng xác nhận SPOOF | Bối cảnh mặt thật lộ ngắn khi chuẩn bị được giữ lại; không suy ra hiệu quả mọi ảnh in |
| [Capture nhãn replay nhưng đã PAUSE](evidence/stage3-replay-private-capture.json) | Dữ liệu chẩn đoán: màn hình tĩnh/tạm dừng và mặt thật lọt vào, một PNG có PAD score | Không đưa vào T04 như replay liên tục; giữ nhãn vận hành và thủ tục thực tế riêng |

Các phiên trên kéo dài 20–90 giây, có thử lại và dữ liệu được xem để chẩn đoán;
chưa có manifest giao thức test cố định/trial ID/nhãn điều kiện đầy đủ. Không cắt
log thành nhiều đoạn để hồi tố thành 80 trial. Lưu chúng làm **exploratory**, tách
khỏi pilot/validation và test chính thức mới.

## Hai protocol phải tách biệt

| Protocol | Đơn vị và mục đích | Đầu ra sử dụng |
|---|---|---|
| Passive PAD chính | Một trình diện P01 trong 5–10 giây, reset mỗi trial; T01–T04, 20 trial/loại | PAD LIVE/SPOOF/UNKNOWN/NO_FACE/ERROR, ever-live và non-response theo chính sách đã freeze |
| Full liveness tương tác phụ | Phiên đủ dài cho ổn định PAD và challenge ngẫu nhiên; thời hạn challenge hiện tối đa 35 giây | PASSED/LIVE tổng hợp, hủy vì quality/context, deadline và thời gian hoàn tất |

Không dùng cửa sổ 5–10 giây để ngầm yêu cầu hoàn tất mọi challenge rồi coi hết
phiên là PAD SPOOF. Không trộn hai protocol vào cùng APCER/BPCER. Bộ test passive
không gate theo SFace/member; người thật P01 phải được đánh giá PAD dù chưa đăng ký.
Mô-đun [PassivePAD](../src/vision/passive_pad.py) cho phép adapter không danh tính;
[LivenessChecker](../src/vision/liveness.py) hiện thuộc demo có gate danh tính nên
chỉ dùng cho protocol phụ khi nêu rõ phụ thuộc đó.

Harness sử dụng policy `last_frame_v1`: final decision dùng nhãn frame
cuối của cửa sổ đo, không thêm smoothing; `valid_processed=true` chỉ cho final
LIVE/SPOOF. Cờ `ever_accepted_live` giữ true nếu từng có passive LIVE hợp lệ với
đúng một mặt, kể cả cuối trial UNKNOWN/ERROR. Đây là **classifier acceptance
proxy**, chưa đo quyền điều khiển thực tế; không gọi nó là motor authorization.
Nếu bất kỳ frame đo nào có nhiều mặt, trial bị contamination/MULTI_FACE và kết
luận UNKNOWN, nhưng giữ sticky ever-live và lỗi đã xảy ra. UNKNOWN/NO_FACE/ERROR
hiện tại không tạo chấp nhận LIVE mới và không được tự tính là SPOOF đúng.
Protocol full challenge ghi riêng combined LIVE; không trộn hai mẫu số.

## Nguồn cấu hình cần đóng băng

- Mã đang được rà soát tại HEAD `e452c21277625e2b8d895008cd0ce99e03f10a96`;
  đây chưa phải manifest official mới. Khi freeze phải ghi commit và trạng thái
  mã thực sự chạy, hash config/model/protocol, camera và môi trường.
- [MiniFASNetV2 manifest](../models/public_models/pad_manifest.json): Apache 2.0,
  SHA256 `b32929adc2d9c34b9486f8c4c7bc97c1b69bc0ea9befefc380e4faae4e463907`.
  Input 80×80 BGR float32 NCHW, pixel 0–255; class 1 sau softmax là live-score.
- [Cấu hình hiện có](../config/liveness.yaml): live-score cao hơn nghĩa giống
  LIVE hơn, không phải xác suất đã hiệu chỉnh; LIVE ≥0.9, SPOOF ≤0.2, còn lại
  UNCERTAIN. Crop scale 2.7/min 2.0; ngưỡng chất lượng và xử lý không chấm điểm
  phải nằm trong manifest. Giữ model/threshold hiện tại khi xây harness.
- Webcam yêu cầu 640×480/30 FPS, thực nhận và FPS_processed phải đo riêng. Log
  cũ là CPU OpenCV; không tuyên bố GPU/TensorRT hoặc hiệu năng Jetson.

`preview`/`benchmark` hiện có chỉ chạy nguồn webcam ở stage 0, không phải bộ đo
PAD. FPS liveness có embedding/challenge/UI và có thể thêm PNG I/O, không thể
thay FPS passive-only. Cần ghi riêng inference_ms và pipeline_ms, loại warm-up,
đồng hồ monotonic, số frame thực xử lý và các percentile từ dữ liệu thật.

## Kế hoạch SOLO và CLI đánh giá

T01 LIVE, T02 PRINT, T03 PHONE_PHOTO, T04 REPLAY_VIDEO đều dùng chính P01. Ảnh in
và điện thoại đã có; screen_photo trên màn hình khác là mở rộng đang hoãn, không
chặn bốn nhóm/80 trial cơ bản. Video gốc quay người thật không tự là spoof: T04
phải trình chiếu qua điện thoại, PLAY liên tục, mặt thật ngoài khung.

1. Chạy **pilot 5/loại = 20 trial** để kiểm tra log, countdown, reset, điều kiện
   và quy tắc quyết định; dữ liệu pilot không tính vào official.
2. Freeze protocol/manifest. Phân bổ điều kiện ánh sáng, khoảng cách, góc và
   source_id trước khi xem kết quả; thu phiên/nguồn mới tách khỏi dữ liệu tune.
3. Chạy **official 20/loại = 80 trial**; một trial là một trình diện, không phải
   một frame. Chỉ cần P01 tự chạy countdown; không cần outsider hoặc người bấm hộ.
4. Giữ mọi lần lỗi/mất mặt/MULTI_FACE và retry có liên kết; không ghi đè trial ID.
   Không chấm trường hợp mặt thật/ảnh lẫn nhau như đúng thủ tục T04.
5. Tái tính báo cáo từ trials.csv, bao gồm non-response và metric theo từng loại.

CLI đã được triển khai. Các unit test dùng metadata tổng hợp, không phải trial
PAD thực tế; hiện chưa chạy pilot/official mới. Từ thư mục dự án:

```bash
bash scripts/eval_pad.sh plan --phase pilot --output reports/pad_pilot --seconds 8
bash scripts/eval_pad.sh trial --run-dir reports/pad_pilot --countdown 8
bash scripts/eval_pad.sh report --run-dir reports/pad_pilot
```

`plan` không mở camera, tạo config/manifest và kế hoạch 5 trial/loại. `trial` chạy
đúng một lượt; có thể chọn `--trial-id` hoặc để lấy lượt kế tiếp, thêm `--notes`.
Mỗi lần reset state, log metadata/frame CSV, không ghi ảnh mặc định. Trước từng
trial, người thử phải đối chiếu manifest với ảnh/video thực, source_id, khoảng
cách/góc đã phân bổ; không chạy nếu thủ tục thực tế không khớp. Frame CSV chỉ có
metadata dự đoán, không phải pixels. `reports/` riêng tư và bị Git bỏ qua.

Sau đủ 20 lần thử pilot, review validation và ghi rõ quyết định trước khi freeze:

```bash
bash scripts/eval_pad.sh freeze --run-dir reports/pad_pilot --note 'Operator validation review; no test tuning'
bash scripts/eval_pad.sh plan --phase test --output reports/pad_test --validation reports/pad_pilot
bash scripts/eval_pad.sh trial --run-dir reports/pad_test --countdown 8
bash scripts/eval_pad.sh report --run-dir reports/pad_test
```

`freeze` lưu note/hash config/source; official cần pilot đã freeze, cùng thời
lượng và nguồn ảnh/video tách khỏi pilot, tạo 20/loại với ID mới và source_id cố
định trước test. Giữ mọi lần lỗi; `trial --repeat-of TRIAL_ID` tạo retry ID mới,
không ghi đè lượt gốc. Lượt bị gián đoạn có journal cần chạy `recover --run-dir
reports/pad_pilot` trước khi tiếp tục. `report` chỉ
tính từ CSV thực; không tạo DEMO ngẫu nhiên rồi cộng official. Thử full challenge
phụ bằng lệnh liveness 90 giây hiện có, không đưa vào dataset passive 8 giây.

## Metric hiện tại và điều kiện xuất báo cáo

| Kết quả formal | Giá trị hiện tại |
|---|---|
| Trial pilot mới / official mới | 0 / 0 |
| Official dự kiến | 80, chưa thu |
| APCER PRINT/PHONE_PHOTO/REPLAY_VIDEO, APCER_worst | `NOT_EVALUATED` / null |
| BPCER, ACER nội bộ, Attack_Accept_Rate, BonaFide_Denial_Rate | `NOT_EVALUATED` / null |
| APNRR/BPNRR, confusion/F1/accuracy, FPS/latency protocol mới | `NOT_EVALUATED` / null |

Khi có trial thật, công bố tử số/mẫu số, non-response của từng nhóm và cách
valid_processed được định nghĩa. Metric mẫu số 0 là N/A, không điền 0% hay 100%.
Không tạo biểu đồ confusion/latency giả khi chưa có dữ liệu. Báo cáo gốc tại
[REPORT.md](../REPORT.md) phân biệt rõ hiện trạng exploratory với đánh giá mới.

`report` đọc lại CSV, đối chiếu manifest và lịch frame, xuất `metrics.json`,
`REPORT.md` và PNG chỉ từ metadata có thật, quyền file 0600. Báo cáo pilot không
là official; giữ metric tất cả retry và nhóm planned-only riêng. Hoàn tất nghĩa
là đã thử đủ planned ID, gồm lỗi, không phải đạt accuracy. PAD inference chỉ
lấy frame có score; FPS dùng tổng frame/tổng thời gian đo, không lấy trung bình
FPS từng trial. p95 cần ít nhất 20 mẫu, p99 cần 100; thiếu mẫu là N/A.

## Đầu ra cần nghiệm thu

Đã chạy **380/380 test phần mềm PASS**, gồm 73 test mới cho bộ đánh giá,
không có test bị skip: [log](evidence/pad-evaluation-tests.txt). CLI `--help`,
`plan` và `report` trên run rỗng đã được chạy; status NOT_EVALUATED, 0 trial,
metric null và không tạo biểu đồ giả. Test model thật dùng ảnh đề bài minh họa,
không có ground truth thật/giả và không được tính vào 80 lượt. Chưa mở webcam
hay tự thu ảnh qua runner mới. Thư viện biểu đồ đã được cài và kiểm tra tương
thích trong `.venv` hiện tại.

Hợp đồng tích hợp FAS và trial schema; validator chống trùng ID/nhãn sai; unit
test metric với số đếm xác định; runner camera/reset/fail-closed; manifest bất
biến trong official; bảng 80 trial có nguồn gốc; báo cáo/biểu đồ từ dữ liệu thật.
Ảnh/video và embedding giữ riêng tư, Git bỏ qua; chỉ công bố số liệu lược dữ liệu.
Độ đa dạng một P01 không chứng minh tổng quát hóa qua danh tính hoặc đạt điểm 9.
