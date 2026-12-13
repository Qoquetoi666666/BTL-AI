# Test PAD — block video phát lại đầu tiên

T04_P01_001–004: video_TEST_T01_120s.webm thuộc nguồn test giữ riêng; normal/60cm/chính diện 0°. Người thử xác nhận trước đo đã PLAY đúng file từ đầu, chuyển động liên tục, mặt thật ngoài khung. Chờ xác nhận sau block; log số liệu không chứng minh độc lập điều kiện phát lại.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T04_P01_001 | 130 | UNKNOWN | False | False |
| T04_P01_002 | 172 | SPOOF | False | False |
| T04_P01_003 | 182 | SPOOF | False | False |
| T04_P01_004 | 184 | SPOOF | False | False |

Block final: {'UNKNOWN': 1, 'SPOOF': 3}; FPS 20.819, PAD inference p95 4.510 ms, pipeline p95 33.166 ms.

| Chỉ số replay, theo nhãn gốc | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER REPLAY_VIDEO, binary | 0/3 | 0.00% |
| APNRR REPLAY_VIDEO | 1/4 | 25.00% |
| Từng temporal LIVE khi giả mạo | 0/4 | 0.00% |

Lũy kế **64/80** lượt: {'LIVE': 19, 'UNKNOWN': 6, 'SPOOF': 39}. UNKNOWN giữ nguyên trong non-response. T03_P01_018 vẫn UNKNOWN/MULTI_FACE, điều kiện PROTOCOL_UNVERIFIED vì người thử không chắc/không nhớ mặt thật có lọt vào hay không; không xóa hoặc tự relabel. Mọi metric tự động theo nhãn gốc phải đọc cùng giới hạn điều kiện này.

## Frame và quality

- T04_P01_001: scored 2/130; raw reasons {'NO_FACE': 48, 'LOW_QUALITY': 80, 'SPOOF_THRESHOLD_MET': 2}; quality reasons {'SMALL_FACE': 80, 'LOW_CONFIDENCE': 5}; face counts {0: 48, 1: 82}.
- T04_P01_002: scored 122/172; raw reasons {'LOW_QUALITY': 50, 'SPOOF_THRESHOLD_MET': 118, 'INCONCLUSIVE_SCORE': 4}; quality reasons {'SMALL_FACE': 50}; face counts {1: 172}.
- T04_P01_003: scored 182/182; raw reasons {'SPOOF_THRESHOLD_MET': 180, 'INCONCLUSIVE_SCORE': 2}; quality reasons {}; face counts {1: 182}.
- T04_P01_004: scored 184/184; raw reasons {'INCONCLUSIVE_SCORE': 11, 'SPOOF_THRESHOLD_MET': 173}; quality reasons {}; face counts {1: 184}.

Đã replay nhân quả toàn bộ 10103 frame lũy kế, khớp từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi; không pending trial.
Quality flag có thể chồng nhau. Không retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo test. Chỉ passive+temporal PAD của P01, không danh tính/challenge/quyền điều khiển, không lưu raw ảnh/video webcam. Một video/điện thoại lặp lại không chứng minh tổng quát hóa hoặc đạt chuẩn/điểm.

Tiếp theo theo manifest: REPLAY_VIDEO005–008, bright/60cm/-15°. Dùng cùng video test, phát lại từ giây0 để đủ thời lượng cho block; chuyển động liên tục, mặt thật ngoài; chờ xác nhận bố trí trước đo.
