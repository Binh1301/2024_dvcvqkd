# Ibrahim Algorithm1: binary cloud blockage and UAV comparison

Thí nghiệm được bổ sung trực tiếp vào các module hiện có. Không dùng chương trình
mô phỏng độc lập thay thế project, không vẽ trước quỹ đạo. Kết quả cũ được bảo vệ
bằng hash; mã nguồn trước khi sửa nằm trong `backup/source_before_changes.zip`.

## Chạy và tái lập

Từ `paper_uav_hap_cvqkd/`, dùng Python trong môi trường project:

```powershell
# Chạy lại trong một thư mục MỚI; sinh dữ liệu và xuất tất cả GIF.
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --binary-experiment --output results/cloud_avoidance_replay_new
# Chỉ vẽ dữ liệu hiện tại, không chạy lại mô phỏng:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --binary-experiment --render-only
# Có thể chọn một nhóm xuất:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --binary-experiment --render-only --section trajectory
# Kiểm tra toàn bộ dữ liệu/GIF:
.\.venv\Scripts\python.exe -X utf8 -B results/cloud_avoidance_experiment/verify.py
```

`--simulate-only` bỏ bước vẽ; `--preview-only` chỉ vẽ PNG. `--section` nhận
`cloud`, `trajectory`, `metrics`, `all`. Thêm `--signals-per-slot N` khi có số
tín hiệu phát thực tế mỗi slot. Không ghi đè dữ liệu đã tồn tại khi chạy mô phỏng mới.
Giữ cờ `--binary-experiment`: nhánh không có cờ này là giao diện tái lập lịch sử
theo suy hao, không phải thí nghiệm mask mới.

## Mã nguồn và cấu hình

| File | Thay đổi |
|---|---|
| `src/ibrahim_cloud.py` | Thêm hàm lưu chuỗi từ CloudSimulator có sẵn và tạo ba mask theo ngưỡng cố định |
| `src/uav_cloud_aware.py` | Thêm snapshot/sequence binary; chọn ứng viên theo M và gate dữ liệu thực tế sau di chuyển |
| `scripts/make_uav_cloud_aware_gif.py` | Bổ sung chế độ binary experiment, CSV/NPZ, GIF và hình thống kê |
| `configs/cloud_avoidance_experiment.json` | Ba mức coverage và cấu hình xuất mới |
| `tests/test_cloud_avoidance_experiment.py` | 14 test mới cho luồng binary, hình học, thời gian, fallback, palette và tái lập |

Không thay đổi `P(v)`, LCE, `E_min`, mã năng lượng hoặc các tham số vật lý gốc.
Các hàm sinh Gaussian/cập nhật/wrapping/blur/normalize cũ cũng được giữ nguyên;
verifier so sánh AST với bản sao lưu và replay đúng 1001 khung.

## Mô hình mây

Dùng `src/ibrahim_cloud.py::CloudSimulator`, tham chiếu PDF Ibrahim et al. (2024),
Section IV-A trang9, Algorithm1 trang10 (trang in1377–1378). Đây là module gốc
đã có trong repo, khác với bản đồ frozen-flow16km dùng ở GIF trước.

Giữ nguyên Gaussian fine + Gaussian coarse nội suy tuần hoàn, sau đó:

`G_next = (1-p)*AdvectPeriodic(G) + P*noise_fine + P*Interp(noise_coarse)`.

Chỉ G thô tham gia truy hồi. Mask, Gaussian blur và normalization không đưa ngược
vào truy hồi. Lưới50×50, miền mây2000×2000m,40m/ô; vận tốc(-5,0)m/s,dt1s,
dịch(-0.125,0) pixel/slot với nội suy tuyến tính tuần hoàn. Không dịch mask bằng
nội suy và không cộng thêm dịch gió khi đọc frame vốn đã cập nhật.

Giữ `u=5`, `p=0.002`, `P=0.05`, sigma blur1ô, radius4ô, normalization
reference-minmax và seed20261111 từ `configs/ibrahim_cloud_demo.json`.
Các giá trị này là lựa chọn minh họa đã có của project, không phải tham số số học
được bài báo công bố đầy đủ. Không nhận là mô phỏng khí tượng đã hiệu chuẩn.

Ba scenario dùng **một chuỗi Gaussian nền duy nhất**. Chỉ ngưỡng mask khác nhau:

`gamma_s = quantile(G_ref, 1-target_s)`; `M_s(t)=1{G(t)>gamma_s}`.

G_ref là frame0 trước blur. Ngưỡng được giữ cố định suốt1000s. M chỉ có0/1.
Trong một scenario, bốn thuật toán đọc đúng cùng M tại cùng thời điểm mô phỏng.

Trường liên tục được lưu riêng: I là blurred noise đã normalize bằng các cận
của frame tham chiếu; `CLWC = L0*I`, với L0=0.1g/m³ lấy từ cấu hình attenuation
có sẵn. Đây là **phép đổi đơn vị minh họa**, chưa được hiệu chuẩn thành CLWC thực.
CLWC và I dùng chung giữa ba scenario; chỉ mask thay đổi. Màu xanh liên tục có
thể xuất hiện ngoài M=1 do blur; không suy M từ CLWC>0.

Giữ công thức attenuation/transmittance đã có:1550nm,N=100cm^-3,slab0.5km.
Lưu cả relative thickness I và độ dày slab vật lý0.5km. Không tự biến I thành
đường đi quang hay thay tham số slab. Suy hao là bản đồ tham chiếu thẳng đứng,
không phải tích phân3D đầy đủ qua mây thay đổi theo độ cao.

## Coverage thực tế

| Scenario | Mục tiêu ở G_ref | Trung bình0–257s | Trung bình0–1000s | Tại1000s |
|---|---:|---:|---:|---:|
| Cloud-Light |20%|3.86155%|1.97834%|0.48%|
| Cloud-Medium |50%|51.29364%|52.60675%|51.96%|
| Cloud-Heavy |80%|97.12357%|97.95612%|98.48%|

Tại frame0 đạt20%/50%/80%. Các giá trị trung bình là trung bình các snapshot
đều1s, có tính frame0. Biến động lớn ở Light/Heavy là kết quả của luật noise và
nội suy đang giữ nguyên: std của G từ1.17465 ởt0 xuống khoảng0.40450 ởt300.
Không thay p/P, không chuẩn hóa lại Gaussian và không tính lại ngưỡng mỗi frame
để ép coverage. Vì vậy không mô tả ba môi trường là có coverage trung bình đúng
20%/50%/80%; các mức này chỉ là nhãn calibration ở frame tham chiếu.

## Hình học, thuật toán và thời gian

Miền UAV2000×2000m, tâm(1000,1000), đầu(300,400),UAV1km,HAP20km,màn mây2km.
Giữ240000J,35m/s,dt1s,lambda1. Giao tia:
`q_cloud = q_UAV + (1/19)*(q_HAP_xy-q_UAV)`; đọc cell bằng floor(q_cloud/40).
Tọa độ UAV không được dùng trực tiếp làm chỉ số cell. Hình quỹ đạo chiếu pixel
mây về mặt phẳng tọa độ UAV; GIF trường mây dùng tọa độ vật lý trên màn mây.

Giữ82 đề xuất hữu hạn hiện có, không phải tối ưu trên continuum mọi điểm trong
hình tròn. Kiểm tra biên,vận tốc và năng lượng trước. Với ba thuật toán di động,
nếu có điểm Clear khả thi thì chỉ xét chúng; nếu không, fallback toàn bộ tập
khả thi. Stationary chỉ hover. Không dừng vì mây và không xem bản đồ tương lai.

DG chọn minD; EG chọn minE; EDG chọn min(D_norm+lambda*E_norm). Chuẩn hóa trên
chính tập eligible của slot, khoảng giá trị0 thì chuẩn hóa0. Phá hòa giữ nguyên:
objective trong1e-10, đổi hướng ít nhất, rồi ID nhỏ nhất. Năng lượng LCE vẫn dùng
các tốc độ không âm cùng hướng, hover trước rồi bay; không tính gia tốc/loitering2D.

Ứng viên được đánh giá bằng M_k. Sau khi di chuyển, liên kết thực được đọc từ
M_(k+1) tại q_(k+1). Trong quy ước lấy mẫu theo slot này, một slot hoàn tất được
tínhdt nếu endpoint thực Clear, ngược lại0. Đây không phải tích phân liên tục
trạng thái mây trên toàn bộ đoạn bay như bản demo trước. Quy tắc lấy mẫu này
được ghi trong config. Không cộng thời gian ở trạng thái đầu hoặc sau khi dừng.

`QKD_available=1-M` là **giả thiết binary communication availability** của nghiên
cứu. M=1 làm valid signals=0, không cho phép cập nhật PE/key data, không cộng
clear time, dù T_cloud vẫn dương. Không tuyên bố mọi mây thực tế làm T=0.
Các cờ PE/key là điều kiện cho phép thu thập, chưa phải dữ liệu QKD hoặc khóa đã tạo.

## Số slot của từng thuật toán

| Scenario |Stationary|CA-DG|CA-EG|CA-EDG|
|---|---:|---:|---:|---:|
|Light|175|180|257|252|
|Medium|175|186|256|252|
|Heavy|175|181|256|251|

Mỗi slot1s. Dừng khi phương án cho phép không còn đủ năng lượng; có thể còn
một phần năng lượng dư. Không cộng free-hover sau dừng. Đây là một realization,
không phải kết luận thuật toán nào tốt nhất.

## GIF, PNG và dữ liệu

- `cloud_field/cloud_field_light.gif`, `cloud_field_medium.gif`, `cloud_field_heavy.gif`:
  hai panel CLWC và mask, cùng mốc0..1000s lấy mỗi10s, gồm0/300/1000s.
- `cloud_field_comparison.gif`: bản sao byte-for-byte của GIF medium để cung cấp
  tên file hai-panel mặc định; không ngụ ý gộp ba kịch bản thành một trường mới.
- `trajectory/uav_trajectory_cloud_light.gif`, `...medium.gif`, `...heavy.gif`:
  bốn phương pháp2×2, cùng trạng thái mây/thời gian trong mỗi scenario.
- `metrics/remaining_energy.gif`, `distance_to_center.gif`, `accumulated_clear_time.gif`,
  `cloud_blockage_status.gif`: ba scenario, cùng frame với GIF quỹ đạo.
- GIF quỹ đạo/chỉ tiêu có133 khung ở10FPS, lấy mỗi2s và thêm các mốc kết thúc
  nhiệm vụ,0..257s. Mọi trạng thái1s vẫn được lưu CSV/NPZ; playback là trình bày
  tăng tốc, không phải1giây video=1giây mô phỏng.
- Mây/Gaussian/binary đều là kết quả mô hình thực. Chỉ dùng nearest pixel để vẽ
  mask; không nội suy nhãn binary. Xám trên biểu đồ status nghĩa là đã kết thúc,
  không phải một giá trị thứ ba của mask.
- `figures/`: PNG mây ở0/300/1000s, so sánh quỹ đạo, chỉ tiêu và ảnh QA.
- `config/`: tham số, nguồn/hash, seed, ngưỡng cố định và frame xuất.
- `logs/`: test, exact replay, kiểm tra toàn bộ quyết định, GIF và provenance.

CSV chính trong `data/`:

| File | Nội dung |
|---|---|
|`cloud_statistics.csv`|3003 dòng scenario/time,target/actual coverage,CLWC g/m³ và ngưỡng cố định|
|`uav_trajectory.csv`|2608 trạng thái thực của12missions: vị trí,năng lượng,candidate Clear lúc quyết định,blockage thực,availability và clear time|
|`algorithm_summary.csv`|12 dòng tổng hợp slot,năng lượng,khoảng cách,blockage và thời gian Clear|
|`candidate_decisions.csv`|213856 ứng viên,tọa độ,d,D,E,chuẩn hóa,score,feasibility,mask và lựa chọn|
|`channel_inputs.csv`|Giao tia,cell,CLWC,thickness,A,T_cloud,hình học và trường QKD còn pending|
|`decisions.csv`|Tập eligible,số Clear,lựa chọn và fallback của từng lần quyết định|

Trường `candidate_blocked` để trống khi ứng viên không khả thi nên chưa truy vấn;
không được hiểu là Clear. Trong NPZ cache ứng viên,255 có cùng nghĩa này; mask
vật lý vẫn chỉ0/1. `candidate_clear_at_decision` ở dòng trạng tháik dùng quyết
địnhk-1; `actual_link_blocked` dùng bản đồk. Có71 lần hai trạng thái khác nhau.

`data/cloud_fields.npz` lưu Gaussian chung,blur,I,CLWC,A,T,masks,ngưỡng,tọa độ.
Ba `*_simulation.npz` lưu các quyết định/trạng thái vẽ; các phần sau khi dừng
chỉ giữ nguyên quỹ đạo và chỉ tiêu cuối, không thêm hoạt động.

## Kiểm tra và giới hạn

74test có phạm vi đã qua, gồm14test mới và regression cloud/attenuation/energy/UAV.
Exact replay1001frames,2596bước bay,2608quyết định,213856ứng viên:
0vi phạm clear-first,674fallback,318lựa chọn đổi vì unfiltered best bị che.
Không bảo đảm tránh toàn bộ mây: chỉ biết mask hiện tại, vận tốc/tập ứng viên hạn chế.
GIF quỹ đạo dùng ScientificPillowWriter kế thừa PillowWriter với palette khóa,
giữ nguyên màu xanh dương/đỏ/xanh lá của thuật toán và vòng chọn vàng. Kiểm tra
pixel màu cụ thể bổ sung cho kiểm tra sai số RGB trung bình; bản adaptive-palette
ban đầu bị lệch màu đã được giữ trong `attempts/adaptive_palette_trajectory/`.

Chưa có cấu hình số tín hiệu phát mỗi slot: blocked lưu0,Clear để trống số tín
hiệu thay vì bịa giá trị; số slot/thời gian hợp lệ vẫn được tính đầy đủ.
PDF kênh đầy đủ,T_total,clustering và finite-size key còn PENDING, không đưa vào
objective. Chưa thực hiện PE/key generation hay chứng nhận bảo mật QKD.
Full repository suite NOT_RUN. Không thay frozen/security model hoặc chạy
training/test-data/heldout/publication evaluation,không phê duyệt baseline/threshold.
Mâu thuẫn frozen-hash và các chặn khoa học/lifecycle trước vẫn giữ nguyên.

`attempts/initial_raw_CLWC/` giữ lần ghép dữ liệu ban đầu trước khi nối nền CLWC
với trường blur/normalize theo yêu cầu. Kết quả giao nằm ở `data/` và các thư mục
GIF hiện tại. Tất cả735file kết quả trước thí nghiệm được giữ nguyên; verifier cũ
gắn hash nguồn cũ cần dùng nguồn đã lưu/backup khi tái lập, không sửa receipts cũ.
