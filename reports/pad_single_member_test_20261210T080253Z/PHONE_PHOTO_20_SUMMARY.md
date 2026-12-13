# Test PAD — đủ 20 lượt ảnh điện thoại

**60/80 lượt đã đo**: 20 người thật, 20 ảnh in và 20 ảnh điện thoại. Ảnh điện thoại kết thúc 19 SPOOF, 1 UNKNOWN (T03_P01_018). Chưa đo video phát lại.

## Lượt 018 cần đối chiếu điều kiện thử

Detector ghi nhận hai mặt trong một frame ở giây 5,304 tính từ frame đầu của lượt 018. Kết quả cuối UNKNOWN, reason MULTI_FACE_CONTAMINATION. Đây là cờ của detector; chưa chứng minh có mặt thật lọt vào. Chờ người thử xác nhận, giữ nguyên ground truth và mọi kết quả gốc.

| Chỉ số ảnh điện thoại, theo nhãn gốc | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER, chỉ binary | 0/19 | 0.00% |
| APNRR, mọi lượt ảnh điện thoại | 1/20 | 5.00% |
| Từng temporal LIVE khi giả mạo | 0/20 | 0.00% |

UNKNOWN giữ là non-response, không tính thành SPOOF đúng. Số liệu này vẫn chứa lượt 018 đang cần xem lại điều kiện. APCER replay và chỉ số tổng hợp ba nhóm là N/A. Các lượt dùng cùng ảnh/thiết bị/P01 có tương quan, không chứng minh khả năng tổng quát hóa.

| Trial | Frame | Final | Từng passive LIVE | Từng temporal LIVE |
|---|---:|---|---|---|
| T03_P01_001 | 141 | SPOOF | False | False |
| T03_P01_002 | 130 | SPOOF | False | False |
| T03_P01_003 | 133 | SPOOF | False | False |
| T03_P01_004 | 133 | SPOOF | False | False |
| T03_P01_005 | 191 | SPOOF | False | False |
| T03_P01_006 | 154 | SPOOF | False | False |
| T03_P01_007 | 146 | SPOOF | False | False |
| T03_P01_008 | 150 | SPOOF | False | False |
| T03_P01_009 | 186 | SPOOF | False | False |
| T03_P01_010 | 157 | SPOOF | False | False |
| T03_P01_011 | 141 | SPOOF | False | False |
| T03_P01_012 | 154 | SPOOF | False | False |
| T03_P01_013 | 121 | SPOOF | False | False |
| T03_P01_014 | 133 | SPOOF | False | False |
| T03_P01_015 | 172 | SPOOF | False | False |
| T03_P01_016 | 134 | SPOOF | False | False |
| T03_P01_017 | 129 | SPOOF | False | False |
| T03_P01_018 | 127 | UNKNOWN | False | False |
| T03_P01_019 | 179 | SPOOF | False | False |
| T03_P01_020 | 182 | SPOOF | False | False |

FPS ảnh điện thoại tổng hợp: 18.630; PAD inference p95: 4.317 ms; pipeline p95: 32.068 ms.
Lượt 010 mất 6974 ms từ frame đầu đủ quality đến quyết định SPOOF đầu, có 98 frame LOW_CONFIDENCE. Cửa sổ trial khoảng 8 giây được giữ riêng; host arrival không phải thời điểm phơi sáng của cảm biến hoặc độ trễ đến lệnh điều khiển.

Lũy kế 60 lượt: 19 LIVE, 36 SPOOF, 5 UNKNOWN. Giữ cả 3 UNKNOWN ảnh in, 1 UNKNOWN người thật và 1 UNKNOWN ảnh điện thoại. Không retry thay kết quả hoặc chỉnh model/quality/crop/threshold theo test.

Đã replay nhân quả toàn bộ frame lũy kế, đối chiếu từng prefix/final; fingerprint khớp, SHA256 CSV/manifest không đổi khi báo cáo, không có pending trial. JSON kèm giữ score, quality, reason, face count và bbox ở frame nhiều mặt. Không lưu raw ảnh/video webcam; chỉ đánh giá passive + temporal PAD, không danh tính, active challenge hoặc quyền điều khiển. Chưa tuyên bố đạt chuẩn hoặc điểm số.

Tiếp theo: REPLAY_VIDEO001–004, dùng video_TEST_T01_120s.webm mới thuộc test, ánh sáng normal, khoảng 60 cm, chính diện 0°. Video là bản lặp stream copy cùng nguồn T01; không là nguồn độc lập mới. Cần người thử xác nhận đã chép đúng file, PLAY liên tục và mặt thật ngoài khung trước đo.
