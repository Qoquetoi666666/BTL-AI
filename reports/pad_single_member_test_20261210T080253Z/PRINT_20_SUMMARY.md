# Test PAD — đủ 20 lượt ảnh in

**40/80 lượt đã đo**: đủ 20 người thật và 20 ảnh in. Ảnh in final: 17 SPOOF, 3 UNKNOWN (001,006,008); người thật final:19 LIVE,1 UNKNOWN (013). PHONE_PHOTO/REPLAY_VIDEO chưa đo.

| Lượt ảnh in | Ánh sáng | Khoảng cách khai báo | Góc khai báo | Final |
|---|---|---:|---:|---|
| T02_P01_001–T02_P01_004 | normal | 60.0cm | 0.0° | {'UNKNOWN': 1, 'SPOOF': 3} |
| T02_P01_005–T02_P01_008 | bright | 60.0cm | -15.0° | {'SPOOF': 2, 'UNKNOWN': 2} |
| T02_P01_009–T02_P01_012 | low | 60.0cm | 15.0° | {'SPOOF': 4} |
| T02_P01_013–T02_P01_016 | normal | 45.0cm | -15.0° | {'SPOOF': 4} |
| T02_P01_017–T02_P01_020 | normal | 80.0cm | 15.0° | {'SPOOF': 4} |

| Chỉ số ảnh in | Tử số/mẫu số | Tỷ lệ |
|---|---|---:|
| APCER ảnh in (binary) | 0/17 | 0.00% |
| APNRR ảnh in | 3/20 | 15.00% |
| Từng temporal LIVE khi giả mạo | 0/20 | 0.00% |

Không có frame passive LIVE hoặc thời điểm temporal LIVE trong20 lượt ảnh in. Đây là các lớp phân loại riêng, không phải phép đo quyền điều khiển. UNKNOWN không được đổi thành SPOOF đúng. APCER ảnh điện thoại/replay và APCER tổng hợp ba nhóm còn N/A, không suy ra 0 từ nhóm chưa thử.

Người thật: BPCER0/19 chỉ binary, BPNRR1/20=5%; lượt013 từng LIVE nhưng final UNKNOWN vẫn giữ non-response.

Ảnh in: FPS17.877, PAD inference p953.468ms, pipeline p9530.360ms. Block017–020: FPS18.763. FPS gồm acquisition/UI/I/O; pipeline không gồm các phần đó/decision. Cửa sổ trial8s khác độ trễ lần quyết định đầu tính từ host arrival, không phải sensor-to-command.

## Chất lượng và lỗi còn lại

- T02_P01_001: final UNKNOWN; scored 0/152; raw reasons {'LOW_QUALITY': 152}; quality reasons {'BLUR': 152, 'LOW_CONFIDENCE': 1}; face counts {1: 152}.
- T02_P01_002: final SPOOF; scored 88/132; raw reasons {'LOW_QUALITY': 44, 'SPOOF_THRESHOLD_MET': 88}; quality reasons {'BLUR': 44}; face counts {1: 132}.
- T02_P01_003: final SPOOF; scored 89/141; raw reasons {'LOW_QUALITY': 52, 'SPOOF_THRESHOLD_MET': 89}; quality reasons {'BLUR': 47, 'SMALL_FACE': 5}; face counts {1: 141}.
- T02_P01_004: final SPOOF; scored 125/133; raw reasons {'LOW_QUALITY': 8, 'SPOOF_THRESHOLD_MET': 125}; quality reasons {'BLUR': 8}; face counts {1: 133}.
- T02_P01_005: final SPOOF; scored 37/133; raw reasons {'LOW_QUALITY': 96, 'SPOOF_THRESHOLD_MET': 37}; quality reasons {'BLUR': 96, 'LOW_CONFIDENCE': 7}; face counts {1: 133}.
- T02_P01_006: final UNKNOWN; scored 0/133; raw reasons {'LOW_QUALITY': 133}; quality reasons {'SMALL_FACE': 132, 'BLUR': 75, 'LOW_CONFIDENCE': 4}; face counts {1: 133}.
- T02_P01_007: final SPOOF; scored 54/151; raw reasons {'SPOOF_THRESHOLD_MET': 54, 'LOW_QUALITY': 97}; quality reasons {'SMALL_FACE': 97}; face counts {1: 151}.
- T02_P01_008: final UNKNOWN; scored 0/146; raw reasons {'LOW_QUALITY': 146}; quality reasons {'BLUR': 13, 'SMALL_FACE': 144, 'LOW_CONFIDENCE': 6}; face counts {1: 146}.
- T02_P01_009: final SPOOF; scored 25/152; raw reasons {'LOW_QUALITY': 127, 'SPOOF_THRESHOLD_MET': 25}; quality reasons {'SMALL_FACE': 127, 'LOW_CONFIDENCE': 65}; face counts {1: 152}.
- T02_P01_010: final SPOOF; scored 112/151; raw reasons {'SPOOF_THRESHOLD_MET': 112, 'LOW_QUALITY': 39}; quality reasons {'SMALL_FACE': 39}; face counts {1: 151}.
- T02_P01_011: final SPOOF; scored 36/130; raw reasons {'LOW_QUALITY': 94, 'SPOOF_THRESHOLD_MET': 36}; quality reasons {'SMALL_FACE': 59, 'BLUR': 65}; face counts {1: 130}.
- T02_P01_012: final SPOOF; scored 155/159; raw reasons {'SPOOF_THRESHOLD_MET': 155, 'LOW_QUALITY': 4}; quality reasons {'SMALL_FACE': 4}; face counts {1: 159}.
- T02_P01_013: final SPOOF; scored 124/132; raw reasons {'SPOOF_THRESHOLD_MET': 124, 'LOW_QUALITY': 8}; quality reasons {'BLUR': 8}; face counts {1: 132}.
- T02_P01_014: final SPOOF; scored 155/155; raw reasons {'SPOOF_THRESHOLD_MET': 155}; quality reasons {}; face counts {1: 155}.
- T02_P01_015: final SPOOF; scored 132/133; raw reasons {'SPOOF_THRESHOLD_MET': 132, 'LOW_QUALITY': 1}; quality reasons {'LOW_CONFIDENCE': 1}; face counts {1: 133}.
- T02_P01_016: final SPOOF; scored 136/136; raw reasons {'SPOOF_THRESHOLD_MET': 136}; quality reasons {}; face counts {1: 136}.
- T02_P01_017: final SPOOF; scored 44/140; raw reasons {'LOW_QUALITY': 96, 'SPOOF_THRESHOLD_MET': 44}; quality reasons {'SMALL_FACE': 96, 'LOW_CONFIDENCE': 2}; face counts {1: 140}.
- T02_P01_018: final SPOOF; scored 155/157; raw reasons {'SPOOF_THRESHOLD_MET': 155, 'LOW_QUALITY': 2}; quality reasons {'SMALL_FACE': 2}; face counts {1: 157}.
- T02_P01_019: final SPOOF; scored 146/146; raw reasons {'SPOOF_THRESHOLD_MET': 146}; quality reasons {}; face counts {1: 146}.
- T02_P01_020: final SPOOF; scored 131/159; raw reasons {'SPOOF_THRESHOLD_MET': 131, 'LOW_QUALITY': 28}; quality reasons {'SMALL_FACE': 28}; face counts {1: 159}.

Ba UNKNOWN ảnh in do quality không đủ, giữ nguyên. Các flag quality có thể chồng nhau nên không cộng thành số frame độc lập. Không retry để thay kết quả và không hạ quality gate hoặc threshold dựa vào test.
Đã replay nhân quả toàn bộ 6442 frame lũy kế của40 lượt, đối chiếu từng prefix/final; fingerprint code/config/model/environment khớp. SHA256 CSV/manifest không đổi khi báo cáo; không pending trial.
MộtP01, cùng giấy in, lặp theo5 điều kiện do người thử khai báo; chưa đo độc lập distance/angle/lux. File/hash nguồn giấy thiếu, độc lập với pilot chỉ được người thử xác nhận. Không raw ảnh/video webcam, không train/model/threshold/preprocessing changes. Không danh tính/challenge/quyền điều khiển và không tuyên bố đạt chuẩn/điểm.

Tiếp theo: PHONE_PHOTO T03_P01_001–004, ảnh test giữ riêng T01, normal/60cm/chính diện0°. Cần chép đúng file test mới vào điện thoại, xác nhận ảnh đúng người thử và ảnh tĩnh, mặt thật ngoài khung trước đo.
