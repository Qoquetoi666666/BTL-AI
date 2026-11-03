# BTL AI — nhận diện thành viên và điều khiển động cơ bằng cử chỉ

Triển khai tuần tự theo [AGENTS.md](AGENTS.md) và [ảnh đề bài](docs/de_bai_goc/image.png).
**Bước 0 đã nghiệm thu; bước 1 đã có mã phát hiện nhiều mặt và theo dõi ID.**
Bước 1 còn chờ thử webcam ba người. Chưa có nhận dạng danh tính, liveness, cử chỉ hay SPI.
Giao diện luôn `LOCKED / DENY`; giao thức thầy để
`NOT_CONFIGURED`. Không có lệnh động cơ.

Phần mềm đã có kiểm thử tự động; benchmark từ terminal Ubuntu đã đọc được webcam
**640×480, 30.062 FPS**. Preview đã hoàn thành 60 giây, **29.762 FPS**, camera đóng sạch.
Kết quả bước 1 nằm trong [báo cáo riêng](docs/stage1_report.md), hướng dẫn thử tại [stage1.md](docs/stage1.md).
Sau sửa tracking, phiên webcam hai người 60 giây đạt **22.446 FPS**, giữ ID 1/2;
người dùng đã xác nhận hai ID ổn định và bám đúng người trong phiên này.
Xem [kết quả đã chạy](docs/test_report.md) và [tiến độ](docs/progress.md).

## Cài đặt

Đã kiểm thử bằng Python **3.12.15**, OpenCV 4.13.0.92, NumPy 2.4.2,
PyYAML 6.0.3 trên Ubuntu 26.04 LTS x86_64, CPU. **118/118 test tự động đạt.** Python hệ thống ban đầu là 3.14.4;
chưa dùng Python đó để xác nhận toàn bộ chương trình. Phụ thuộc được khóa trong
`requirements-laptop.txt`; kiểm thử dùng `unittest` có sẵn trong Python.

Nếu máy có `uv`, chạy tại thư mục dự án:

```bash
UV_CACHE_DIR=/tmp/btl-ai-uv-cache uv venv --python python3 --no-python-downloads .venv
UV_CACHE_DIR=/tmp/btl-ai-uv-cache uv pip install --python .venv/bin/python --only-binary :all: -r requirements-laptop.txt
```

Trong workspace hiện tại, `.venv` và các thư viện **đã được cài**; có thể chạy
ngay các lệnh bên dưới. Không cần tạo lại môi trường.

Nếu không dùng `uv`, tạo môi trường bằng Python 3.11 trở lên (ưu tiên 3.12 để
khớp lần đã kiểm thử), rồi cài bằng pip:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary :all: -r requirements-laptop.txt
```

Chỉ cài `opencv-python` trong môi trường này. Không cài chồng
`opencv-python-headless` vì preview cần GUI; hướng dẫn chính thức giải thích
[cách chọn gói OpenCV](https://pypi.org/project/opencv-python/).

## Chạy từng bước

**Đang thực hiện bước 1**, chạy trực tiếp từ terminal Ubuntu:

```bash
bash scripts/run.sh faces --seconds 60
```

Model YuNet và giấy phép đã có trong `models/public_models/`; không cần tải lại
trong workspace này. Nếu thiếu model khi sao chép dự án, chạy
`.venv/bin/python -m tools.download_models`. Tool tải từ nguồn OpenCV Zoo cố định
và kiểm SHA256; model hỏng bị từ chối khi khởi động.

Nhờ ba người đã đồng ý tham gia đứng trong hình; thử ra/vào và di chuyển chậm.
Quan sát số mặt, bbox, ID và cờ `UNCERTAIN`. Mọi mặt vẫn `UNKNOWN/LOCKED` vì chưa
đăng ký danh tính. ID chỉ là tracking hình học, không phải thành viên nhóm.
Không có giới hạn một mặt; `Faces` là số detection và `Tracks` gồm cả track mất
dấu giữ ngắn hạn. Đo đường xử lý có AI không mở cửa sổ bằng
`bash scripts/run.sh faces --seconds 60 --headless`.

**Các lệnh bước 0 vẫn dùng được** để kiểm tra hồi quy hoặc đo baseline:

1. Kiểm tra môi trường và thiết bị:

   ```bash
   bash scripts/run.sh doctor
   ```

2. Kiểm tra phần mềm (camera giả, không bật webcam):

   ```bash
   bash scripts/test.sh
   ```

3. Mở hình webcam từ terminal trong phiên desktop laptop:

   ```bash
   bash scripts/run.sh preview --seconds 60
   ```

   Thử di chuyển trước camera và thay đổi ánh sáng. Quan sát hình cập nhật;
   nhấn **Q** hoặc **Esc** để thoát, rồi mở lại để kiểm tra camera được giải phóng.
   Chương trình tự kết thúc sau thời lượng đo, cộng thời gian khởi động/warm-up.
   Preview có phản chiếu để dễ thao tác; không sửa frame gốc từ `VideoSource`.

4. Đo baseline không có model, không vẽ giao diện:

   ```bash
   bash scripts/run.sh benchmark --seconds 10
   ```

   Hoặc `.venv/bin/python -m tools.benchmark --seconds 10`.
   Mỗi phiên lưu một báo cáo `.json` và log sự kiện `.jsonl` trong `logs/private/`.
   File được đặt tên theo UTC và ID riêng; không ghi đè lần thử trước.
   Không tự lưu ảnh hay video webcam.

5. Đối chiếu W01–W05 trong `docs/test_plan.md`, ghi kết quả và log vào
   `docs/test_report.md`. Khi webcam đạt, lưu checkpoint Git và tiếp tục
   **bước 1: phát hiện mọi khuôn mặt và theo dõi ID**. Bước 0 đã đạt trong workspace này.

Các script dùng đường dẫn dự án nên gọi được từ thư mục khác. Khi chạy module
`python -m ...` trực tiếp, đứng tại thư mục gốc dự án.

## Cấu hình và đọc kết quả

Sửa duy nhất [config/laptop.yaml](config/laptop.yaml) để chọn camera ID, backend,
kích thước, FPS yêu cầu, warm-up và thư mục log. Có thể tạo bản sao YAML rồi dùng
`bash scripts/run.sh preview --config /duong/dan/local.yaml`.
Cấu hình thiếu/sai khóa hoặc số âm/NaN bị từ chối thay vì âm thầm dùng mặc định.
Đường dẫn log tương đối được tính từ thư mục gốc dự án.

Chế độ `faces` dùng riêng [config/faces.yaml](config/faces.yaml): ngưỡng model,
độ nét, mặt nhỏ, IoU và thời gian giữ track mất dấu tập trung tại đây. Ngưỡng khởi
đầu chưa hiệu chỉnh bằng dữ liệu thực tế của nhóm. Mỗi frame có audit `face_frame`
với hình học/ID, không lưu ảnh hoặc embedding. Báo cáo `vision` có số detection
lớn nhất, số frame xử lý và p50/p95 xử lý; đây không phải chỉ số độ chính xác.

Tracker có cửa sổ phục hồi ID hiển thị **300 ms**, yêu cầu IoU ít nhất **0.5** và
khớp rõ ràng. Mỗi lần mất detection vẫn tăng `continuity_epoch`; phục hồi ID không
giữ quyền xác thực. Nếu bổ sung xác thực, phải gắn trạng thái vào cặp
`(track_id, continuity_epoch)`, không chỉ track ID. Tranh chấp/giao nhau vẫn bị từ
chối phục hồi. Phát lại log cũ bằng
`.venv/bin/python -m tools.replay_tracks logs/private/SESSION.jsonl --config config/faces.yaml`.

`camera.reported` là thông số driver; `actual_frame_sizes` lấy từ ảnh đã đọc;
`measured_fps = frames_read / measured_seconds` dùng đồng hồ monotonic và loại
frame warm-up. `read_latency_ms.p50/p95` đo thời gian gọi `read()`, không phải độ
trễ camera → lệnh. FPS preview bao gồm chi phí vẽ; dùng chế độ benchmark để lấy
baseline. Timestamp frame là lúc host nhận ảnh sau `read()`, không phải lúc sensor
chụp. Cách gọi camera dựa trên
[API VideoCapture của OpenCV](https://docs.opencv.org/4.13.0/d8/dfe/classcv_1_1VideoCapture.html).

Trạng thái `completed` chỉ nghĩa phiên đọc đã chạy hết thời lượng; không có nghĩa
AI hoặc cổng nghiệm thu đã đạt. Camera lỗi trả exit code **1**, cấu hình/lỗi khởi
chạy **2**, Ctrl+C **130**; kết quả lỗi không tự tạo FPS bằng 0 hay số liệu thành công.

## Khi webcam chưa mở được

Chạy trên terminal laptop, đóng ứng dụng đang dùng camera và kiểm tra:

```bash
ls -l /dev/video*
v4l2-ctl --list-devices
v4l2-ctl --device /dev/video0 --all
```

`v4l2-ctl` là công cụ chẩn đoán tùy chọn, không phải phụ thuộc Python. Trong lần
kiểm tra này, `/dev/video0` là **Video Capture**, `/dev/video1` là **Metadata Capture**;
không đổi sang video1 chỉ vì nó tồn tại. Nếu cần, thử `backend: v4l2` trong bản sao
config. Không dùng `sudo` hoặc đổi quyền thiết bị để che lỗi. Trong sandbox có thể
không thấy thiết bị dù laptop có webcam; cần chạy tại phiên desktop có quyền truy
cập camera. Với máy headless, dùng `benchmark`; `preview` cần GUI.

Preview tự chọn font hệ thống nếu wheel OpenCV trỏ tới thư mục `cv2/qt/fonts`
không tồn tại, áp dụng sau khi import cv2 ở cả chương trình và tiến trình kiểm tra
GUI. Trên Ubuntu có plugin xcb và DISPLAY, chương trình dùng xcb qua XWayland
nếu người dùng chưa chọn `QT_QPA_PLATFORM`. Không sửa thư viện hay cấu hình hệ thống.
Nếu không có font phù hợp, chương trình báo rõ thay vì lặp cảnh báo Qt; có thể
chọn thư mục font riêng bằng `QT_QPA_FONTDIR` trước khi chạy.

Nếu camera/driver bị treo ngay trong `VideoCapture.read()`, bản bước 0 chưa có
watchdog cưỡng bức; xem lỗi đã biết trong báo cáo. Khi lỗi đọc được trả về, chương
trình đóng nguồn và kết thúc; không tái dùng frame cũ, không tự nối lại.

## Cấu trúc và lộ trình

```text
config/           Cấu hình laptop và giao thức thầy chưa cung cấp
src/camera/       VideoSource, WebcamSource
src/core/         Hợp đồng Frame
src/vision/       YuNet detector, FaceTracker và FacePipeline
src/ui/           Overlay khóa điều khiển
src/session.py    Warm-up, phép đo, dọn tài nguyên
src/app.py        CLI preview / benchmark / doctor
tools/            Doctor, benchmark, test runner
tests/            Unit và integration bằng nguồn giả
docs/             Đề gốc, kiến trúc, test, tiến độ và kết quả
scripts/          Lệnh khởi động và kiểm thử
```

Sau webcam: nhiều mặt/tracking → đăng ký `member_001` và `UNKNOWN` → liveness →
quyền theo track → tay/pose/cử chỉ của đúng người → MockTransport → Jetson/SPI →
STM32/động cơ. Mỗi bước phải có kiểm thử, log, lỗi đã biết và commit trước bước kế.
Chi tiết: [kiến trúc](docs/architecture.md).

Chưa có bộ cử chỉ, byte, pin SPI hoặc PWM chính thức; không suy đoán các giá trị
đó. `logs/`, `outputs/`, dữ liệu khuôn mặt và model private được bỏ khỏi Git.
Giữ ảnh đề gốc nguyên trạng; dữ liệu webcam không được đưa lên repository công khai.
