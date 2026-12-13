# Kết quả PAD với P01 — 10/12/2026

Run `pad_pilot_20261210T071701_b088a361`. Đã thử **20/20 ID kế hoạch**, giữ **9 retry**, tổng **29 attempt / 4387 frame**. Hoàn tất lịch thử không có nghĩa đã đạt accuracy hoặc validation.

Phạm vi: passive MiniFASNetV2 + temporal_negative_latch. Giữ nguyên checkpoint, preprocessing, quality gate và threshold. Không train; không kiểm tra danh tính, active challenge hay cấp quyền.

## Kết quả mọi attempt (giữ cả lỗi chất lượng)

| Loại | Attempt | LIVE | SPOOF | UNKNOWN | NO_FACE | ERROR |
|---|---:|---:|---:|---:|---:|---:|
| Người thật | 6 | 5 | 0 | 1 | 0 | 0 |
| Ảnh in | 7 | 0 | 5 | 2 | 0 | 0 |
| Ảnh điện thoại | 6 | 0 | 5 | 0 | 1 | 0 |
| Video phát lại | 10 | 0 | 10 | 0 | 0 | 0 |

## Điều kiện video và mẫu số

**5 lượt video gốc T04_P01_001–005 có điều kiện chưa xác minh**: người thử xác nhận có lúc video dừng hoặc mặt thật lọt vào nhưng không nhớ lượt nào. Cả 5 kết quả SPOOF vẫn có trong CSV và thống kê toàn bộ; không dùng chúng để khẳng định 5 replay đúng quy trình.

**5 retry T04_P01_001_R001–005_R001** dùng video 120 giây lặp cùng nguồn. Người thử xác nhận sau phiên: video chuyển động liên tục, mặt thật ngoài khung; cả 5 là SPOOF, chưa từng passive/temporal LIVE. Đây là xác nhận của người thử, không phải kiểm chứng độc lập bằng video lưu.

Thống kê thứ hai gồm **24 attempt theo điều kiện người thử khai báo**, loại riêng 5 video gốc khỏi mẫu số; giữ đủ 4 non-response và mọi retry khác. Không xóa hay đổi ground truth của bất kỳ dòng nào.

| Chỉ số | Mọi 29 attempt (theo nhãn gốc) | 24 attempt sau xét điều kiện |
|---|---|---|
| APCER ảnh in (binary) | 0/5 = 0.00% | 0/5 = 0.00% |
| APCER ảnh điện thoại (binary) | 0/5 = 0.00% | 0/5 = 0.00% |
| APCER replay (binary) | 0/10 = 0.00% | 0/5 = 0.00% |
| BPCER (binary) | 0/5 = 0.00% | 0/5 = 0.00% |
| APNRR (giả mạo không phản hồi) | 3/23 = 13.04% | 3/18 = 16.67% |
| BPNRR (người thật không phản hồi) | 1/6 = 16.67% | 1/6 = 16.67% |
| Từng temporal LIVE khi giả mạo | 0/23 = 0.00% | 0/18 = 0.00% |
| Người thật chưa từng temporal LIVE | 1/6 = 16.67% | 1/6 = 16.67% |

APCER/BPCER chỉ tính lượt trả LIVE/SPOOF. Non-response không được tính là SPOOF đúng; không suy diễn accuracy 100% từ các tỷ lệ binary bằng 0. Không quan sát attack LIVE trong các lượt đã đo không chứng minh không thể lọt giả mạo.

## Hiệu năng

| Đại lượng | Toàn bộ | Sau xét điều kiện |
|---|---:|---:|
| FPS xử lý tổng hợp | 18.832 | 19.339 |
| PAD inference p95 (ms, chỉ frame có score) | 4.553 | 4.527 |
| Pipeline p95 (ms, không acquisition/UI/I/O/decision) | 35.619 | 35.312 |
| Temporal decision p95 (ms) | 0.517 | 0.515 |
| Cửa sổ trial trung bình (ms) | 8032.890 | 8034.262 |

Các lượt người thật có LIVE: độ trễ quyết định đầu tiên tính từ host arrival của frame đầu đủ quality: n=5, min=296.0 ms, median=317.0 ms, max=4296.0 ms. Không phải sensor-to-command. `decision_latency_ms` gốc khoảng 8 giây là thời gian cửa sổ trial, không phải lần quyết định đầu.

## Non-response và lỗi còn lại

- T01_P01_001: UNKNOWN; 180/180 frame thiếu context dù mặt đủ nét. Mặt lớn và sát mép trên khiến crop tối thiểu 2.0 không vừa hình. Retry hướng dẫn lùi/đứng giữa thành LIVE; không hạ gate hoặc sửa crop.
- T01_P01_004 cuối LIVE nhưng quyết định đầu mất 4296 ms từ frame đủ quality đầu tiên: 69/140 frame INSUFFICIENT_CONTEXT làm đứt chuỗi ổn định. 71 frame có score đều LIVE; không có SPOOF hoặc veto. Cần cải thiện bố trí/cảnh báo crop trước đo; không thể coi độ trễ đã ổn định chỉ vì final LIVE.
- T03_P01_001: NO_FACE; 152/152 frame không phát hiện mặt. Sau hướng dẫn phóng ảnh/đặt điện thoại vào giữa, retry SPOOF; giữ lượt NO_FACE.
- T02_P01_004 và 005: UNKNOWN vì SMALL_FACE/LOW_QUALITY. Sau đưa giấy gần hơn, hai retry SPOOF; giữ cả hai UNKNOWN.
- Các replay retry đầu vẫn nhiều frame LOW_QUALITY dù cuối trial SPOOF. Chưa chứng minh đã giải quyết blur/quality theo mọi điều kiện.

## Kiểm tra tính toàn vẹn và giới hạn

Đã replay nhân quả toàn bộ 4387 frame bằng Temporal Decision gốc, đối chiếu từng prefix và trạng thái cuối. Fingerprint code/config/model/environment khớp; không pending trial; SHA256 các CSV, manifest và sidecar không đổi khi lập báo cáo. Xem measurement_integrity_checks.json.

Bộ regression phần mềm gần nhất cùng mã nguồn: 640/640 PASS, ghi trong docs/evidence/collection-quality-tests.txt. Đợt này chỉ đo webcam và kiểm tra tính toàn vẹn, không sửa thuật toán; không coi unit test thay thế thử nghiệm thật.

- One participant P01, one webcam, correlated repeated presentations and reused source media.
- Pilot only. Formal 80-trial test NOT_EVALUATED; no cross-person or domain-generalization claim.
- Planned 60 cm, normal lighting and zero angle were not physically measured; setup guidance changed position/size.
- Phone photo/replay original media are E/V sources; paper source hash unavailable and may have been reused from earlier pilot.
- 120-second replay helper repeats the original clip by stream copy; it is not a new independent source.
- Unknown/no-face are retained nonresponses, not correct spoof classifications. Retries do not erase failures.
- Only passive PAD plus temporal classifier; identity, active challenge, authorization and motor commands not evaluated.
- No model/checkpoint/preprocessing/threshold/quality/temporal parameters changed; no retraining.
- No webcam raw images/video saved. Timing starts at host arrival, not sensor exposure.
- This series is not a controlled before/after ablation against the historical pilot.

Dữ liệu chi tiết: reviewed_metrics.json (hai cách thống kê, từng trial, lý do, timing và SHA256); metrics.json/REPORT.md là báo cáo tự động toàn bộ theo nhãn gốc. Các snapshot trước đó là lịch sử, không phải số liệu kết thúc.

Bước tiếp theo: chốt quy trình/thiết lập hình ổn định và thu bộ test độc lập theo TEST.md khi có nguồn mới; không dùng lại pilot này làm test chính thức hoặc tự đổi ngưỡng để có kết quả đẹp.
