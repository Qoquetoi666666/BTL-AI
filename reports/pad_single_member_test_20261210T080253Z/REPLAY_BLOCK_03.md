# Test PAD — block video phát lại thứ ba

T04_P01_009–012: cùng video_TEST_T01_120s.webm thuộc nguồn test giữ riêng; low/60cm/+15°. Người thử xác nhận trước đo đã PLAY lại từ giây 0, chuyển động liên tục, mặt thật ngoài khung; chờ xác nhận sau block. Log số liệu không kiểm chứng độc lập điều kiện.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T04_P01_009 | 130 | SPOOF | False | False |
| T04_P01_010 | 132 | SPOOF | False | False |
| T04_P01_011 | 136 | SPOOF | False | False |
| T04_P01_012 | 132 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 16.517, PAD inference p95 4.893 ms, pipeline p95 37.957 ms.

| Chỉ số replay (12 lượt lũy kế, nhãn gốc) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER REPLAY_VIDEO, binary | 0/11 | 0.00% |
| APNRR REPLAY_VIDEO | 1/12 | 8.33% |
| Từng temporal LIVE khi giả mạo | 0/12 | 0.00% |

Lũy kế **72/80** lượt: {'LIVE': 19, 'UNKNOWN': 6, 'SPOOF': 47}. UNKNOWN giữ nguyên trong non-response. T03_P01_018 vẫn UNKNOWN/MULTI_FACE và PROTOCOL_UNVERIFIED vì người thử không nhớ rõ; không xóa hoặc tự relabel. Metric tự động theo nhãn gốc phải đọc cùng giới hạn điều kiện này.
Replay001–008 đã được người thử xác nhận sau từng block: video chuyển động liên tục và mặt thật ngoài. Lượt001 UNKNOWN vẫn giữ, không tính là SPOOF đúng. Block009–012 chờ xác nhận tương tự.

## Frame và quality

- T04_P01_009: scored 130/130; raw reasons {'SPOOF_THRESHOLD_MET': 129, 'INCONCLUSIVE_SCORE': 1}; quality reasons {}; face counts {1: 130}.
- T04_P01_010: scored 132/132; raw reasons {'SPOOF_THRESHOLD_MET': 129, 'INCONCLUSIVE_SCORE': 3}; quality reasons {}; face counts {1: 132}.
- T04_P01_011: scored 136/136; raw reasons {'SPOOF_THRESHOLD_MET': 130, 'INCONCLUSIVE_SCORE': 6}; quality reasons {}; face counts {1: 136}.
- T04_P01_012: scored 132/132; raw reasons {'SPOOF_THRESHOLD_MET': 132}; quality reasons {}; face counts {1: 132}.

Đã replay nhân quả toàn bộ 11206 frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi; không pending trial.
Quality flag có thể chồng nhau. Không retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo test. Chỉ passive+temporal PAD của P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Một video/điện thoại lặp lại không chứng minh tổng quát hóa hoặc đạt chuẩn/điểm.

Tiếp theo theo manifest: REPLAY_VIDEO013–016, normal/45cm/-15°. Dùng cùng video test, phát lại từ giây0 để đủ thời lượng cho block; chuyển động liên tục, mặt thật ngoài; chờ xác nhận bố trí trước đo.
