# Test PAD — block video phát lại thứ tư

T04_P01_013–016: cùng video_TEST_T01_120s.webm thuộc nguồn test giữ riêng; normal/45cm/-15°. Người thử xác nhận trước đo đã PLAY lại từ giây 0, chuyển động liên tục, mặt thật ngoài khung; chờ xác nhận sau block. Log số liệu không kiểm chứng độc lập điều kiện.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T04_P01_013 | 133 | SPOOF | False | False |
| T04_P01_014 | 136 | SPOOF | False | False |
| T04_P01_015 | 138 | SPOOF | False | False |
| T04_P01_016 | 131 | SPOOF | False | False |

Block final: {'SPOOF': 4}; FPS 16.775, PAD inference p95 3.720 ms, pipeline p95 32.170 ms.

| Chỉ số replay (16 lượt lũy kế, nhãn gốc) | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER REPLAY_VIDEO, binary | 0/15 | 0.00% |
| APNRR REPLAY_VIDEO | 1/16 | 6.25% |
| Từng temporal LIVE khi giả mạo | 0/16 | 0.00% |

Lũy kế **76/80** lượt: {'LIVE': 19, 'UNKNOWN': 6, 'SPOOF': 51}. UNKNOWN giữ nguyên trong non-response. T03_P01_018 vẫn UNKNOWN/MULTI_FACE và PROTOCOL_UNVERIFIED vì người thử không nhớ rõ; không xóa hoặc tự relabel. Metric tự động theo nhãn gốc phải đọc cùng giới hạn điều kiện này.
Replay001–012 đã được người thử xác nhận sau từng block: video chuyển động liên tục và mặt thật ngoài. Lượt001 UNKNOWN vẫn giữ, không tính là SPOOF đúng. Block013–016 chờ xác nhận tương tự.

## Frame và quality

- T04_P01_013: scored 44/133; raw reasons {'NO_FACE': 17, 'LOW_QUALITY': 72, 'SPOOF_THRESHOLD_MET': 44}; quality reasons {'SMALL_FACE': 15, 'LOW_CONFIDENCE': 72}; face counts {0: 17, 1: 116}.
- T04_P01_014: scored 132/136; raw reasons {'SPOOF_THRESHOLD_MET': 132, 'LOW_QUALITY': 4}; quality reasons {'LOW_CONFIDENCE': 4}; face counts {1: 136}.
- T04_P01_015: scored 138/138; raw reasons {'SPOOF_THRESHOLD_MET': 138}; quality reasons {}; face counts {1: 138}.
- T04_P01_016: scored 127/131; raw reasons {'SPOOF_THRESHOLD_MET': 127, 'LOW_QUALITY': 4}; quality reasons {'LOW_CONFIDENCE': 4}; face counts {1: 131}.

Đã replay nhân quả toàn bộ 11744 frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi; không pending trial.
Quality flag có thể chồng nhau. Không retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo test. Chỉ passive+temporal PAD của P01, không danh tính/challenge/quyền điều khiển, không raw ảnh/video webcam. Một video/điện thoại lặp lại không chứng minh tổng quát hóa hoặc đạt chuẩn/điểm.

Tiếp theo theo manifest: REPLAY_VIDEO017–020, normal/80cm/+15°. Dùng cùng video test, phát lại từ giây0 để đủ thời lượng cho block; chuyển động liên tục, mặt thật ngoài; chờ xác nhận bố trí trước đo.
