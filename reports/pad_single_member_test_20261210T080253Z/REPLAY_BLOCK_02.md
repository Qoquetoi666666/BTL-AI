# Test PAD — block video phát lại thứ hai

T04_P01_005–008: cùng video_TEST_T01_120s.webm thuộc nguồn test giữ riêng; bright/60cm/-15°. Người thử xác nhận trước đo đã PLAY lại từ giây 0, chuyển động liên tục, mặt thật ngoài khung; chờ xác nhận sau block. Log số liệu không kiểm chứng độc lập điều kiện.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T04_P01_005 | 126 | SPOOF | False | False |
| T04_P01_006 | 151 | SPOOF | False | False |
| T04_P01_007 | 143 | SPOOF | False | False |
| T04_P01_008 | 153 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 17.823, PAD inference p95 5.863 ms, pipeline p95 47.723 ms.

| Chỉ số replay (8 lượt lũy kế, nhãn gốc) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER REPLAY_VIDEO, binary | 0/7 | 0.00% |
| APNRR REPLAY_VIDEO | 1/8 | 12.50% |
| Từng temporal LIVE khi giả mạo | 0/8 | 0.00% |

Lũy kế **68/80** lượt: {'LIVE': 19, 'UNKNOWN': 6, 'SPOOF': 43}. UNKNOWN giữ nguyên trong non-response. T03_P01_018 vẫn UNKNOWN/MULTI_FACE và PROTOCOL_UNVERIFIED vì người thử không nhớ rõ; không xóa hoặc tự relabel. Metric tự động theo nhãn gốc phải đọc cùng giới hạn điều kiện này.
Các lượt replay001–004 được người thử xác nhận sau block đều phát chuyển động liên tục và mặt thật ngoài khung. Lượt001 UNKNOWN vẫn giữ, không đổi thành SPOOF đúng. Block005–008 đang chờ xác nhận tương tự.

## Frame và quality

- T04_P01_005: scored 74/126; raw reasons {'LOW_QUALITY': 52, 'SPOOF_THRESHOLD_MET': 74}; quality reasons {'SMALL_FACE': 52}; face counts {1: 126}.
- T04_P01_006: scored 151/151; raw reasons {'SPOOF_THRESHOLD_MET': 144, 'INCONCLUSIVE_SCORE': 7}; quality reasons {}; face counts {1: 151}.
- T04_P01_007: scored 143/143; raw reasons {'SPOOF_THRESHOLD_MET': 139, 'INCONCLUSIVE_SCORE': 4}; quality reasons {}; face counts {1: 143}.
- T04_P01_008: scored 153/153; raw reasons {'SPOOF_THRESHOLD_MET': 153}; quality reasons {}; face counts {1: 153}.

Đã replay nhân quả toàn bộ 10676 frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi; không pending trial.
Quality flag có thể chồng nhau. Không retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo test. Chỉ passive+temporal PAD của P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Một video/điện thoại lặp lại không chứng minh tổng quát hóa hoặc đạt chuẩn/điểm.

Tiếp theo theo manifest: REPLAY_VIDEO009–012, low/60cm/+15°. Dùng cùng video test, phát lại từ giây0 để đủ thời lượng cho block; chuyển động liên tục, mặt thật ngoài; chờ xác nhận bố trí trước đo.
