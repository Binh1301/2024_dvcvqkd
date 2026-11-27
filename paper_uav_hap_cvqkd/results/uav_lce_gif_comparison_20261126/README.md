# Bốn thuật toán UAV: mô phỏng LCE và bốn GIF đồng bộ

Đã dùng hai GIF nhúng trong `C:/Users/HP/Downloads/02.Hung_Demo.pptx` làm tham khảo
phong cách Matplotlib: CLWC xám, điểm màu và quỹ đạo tích lũy. Nội dung multi-agent
reinforcement learning của slide không được đưa vào mô phỏng này. Bốn đường bay
là bốn phương pháp độc lập, không có tương tác/né va chạm giữa các UAV.

## Tham số minh họa

| Tham số | Giá trị |
|---|---|
| Miền / tâm | 2000x2000m / (1000,1000)m |
| UAV / HAP | Cao1km /20km, HAP trên tâm |
| Điểm bắt đầu chung | (300,400)m, kế thừa bản minh họa trước |
| Delta t | 1s |
| Ngân sách / tốc độ tối đa | 240000J /35m/s |
| Lambda | 1 mặc định; thay bằng `--lambda` |
| Mây | Trường16km đã lưu, 40m/ô, gió(-5,0)m/s, không sinh lại |
| Độ cao màn mây | 2km, giả định minh họa để tính giao tia HAP-UAV |
| Blockage | A_cloud>=0.1dB; ngưỡng chẩn đoán, chưa xác nhận QKD availability |
| CLWC | Nguồn g/m3; nhân1000 để hiển thị mg/m3; cùng thang màu0..300 |
| Ứng viên | Cùng82 đề xuất: hover, nhiều bán kính/hướng, bán kínhv_me, điểm hướng tâm |
| Phá hòa | Chi phí nhỏ nhất trong1e-10, đổi hướng ít nhất, rồi thứ tự ứng viên |
| GIF | 10FPS; cùng258 khung t0..257s; playback25.8s |
| Kích thước | Bản đồ1200x1200; biểu đồ1200x800 |

## E_min từ lower convex envelope

Tái sử dụng P(v) rotary-wing đã có, theo Eq6/TableI của
[Zeng, Xu và Zhang](https://arxiv.org/pdf/1804.02238). Không thay đổi mô hình cũ.
Mô hình mới dùng:

`E_min(d,dt) = dt * LCE(P)(d/dt)`, trên miền tốc độ `[0,vmax]`.

Với bộ tham số hiện tại, LCE là đoạn thẳng từ `(0,P(0))` tới tiếp điểm v_t,
rồi bằng P(v) trên nhánh lồi. v_t được giải từ
`v_t*P'(v_t)=P(v_t)-P(0)`. Kết quả v_t=11.8106090831m/s, khác với tốc độ
công suất nhỏ nhất v_me=21.5594951756m/s. Hover vẫn tốn1370.252157W.
Ví dụ ở8.75m/s và1s: LCE cho1134.346602J, còn tốc độ không đổi cho1149.160491J.
Mã không thay LCE bằng P(d/dt).

Giả thiết đường đi của bài toán năng lượng là **các tốc độ cùng hướng, không âm
trên đoạn nối hai vị trí**, cho phép time-sharing. Dưới v_t, lịch đạt LCE là hover
trước rồi bay ở v_t; trên v_t là bay tốc độ không đổi. CSV lưu đủ thời gian hover,
thời gian bay và tốc độ bay. Năng lượng và thời gian liên lạc được tính theo chính
lịch này. Đây không phải bài toán minimum-energy cho mọi quỹ đạo2D loitering;
chưa tính gia tốc, quay đầu, cất/hạ cánh, điện tử và năng lượng truyền thông.

Kiểm tra bằng tiếp tuyến/nhánh lồi,20001 nút hỗ trợ dưới P(v), và các bài toán
quy hoạch tuyến tính time-sharing độc lập. Đây là kiểm chứng phần mềm/numerical,
không phải chứng nhận interval hay hiệu chuẩn UAV thực tế. `energy_model.json`
và `power_lower_convex_envelope.csv` lưu kết quả cụ thể.

Cấu hình mặc định được mô phỏng lại với LCE. Các hành động được chọn đều nằm ở
nhánh P(v) hoặc hover nên quỹ đạo/chỉ tiêu trùng bản MP4 trước; các ứng viên tốc độ
thấp vẫn có năng lượng LCE khác. Không chỉnh quỹ đạo hoặc tham số để ép khác biệt.

## Các GIF

1. `UAV_Trajectory_Comparison.gif`: CLWC xám bằng imshow; điểm bắt đầu vuông vàng,
   tâm sao đỏ; Stationary đen, Distance-Greedy xanh dương, Energy-Greedy đỏ, EAD
   xanh lá. Nét đứt cùng màu; trạng thái Active/Mission Completed theo từng phương pháp.
2. `Remaining_Energy_Comparison.gif`: năng lượng còn lại, đơn vịJ.
3. `Distance_to_Center_Comparison.gif`: D tính từ tọa độ thực của quỹ đạo.
4. `Communication_Time_Comparison.gif`: thời gian không bị che tích lũy, đơn vịs.

Tất cả dùng FuncAnimation và PillowWriter, cùng danh sách khung và100ms/khung.
Mỗi giây vật lý tương ứng một khung mặc định, nên playback10x thời gian vật lý.
Có thể dùng `--frame-stride 2` để giảm RAM/dung lượng. Sau khi dừng, vị trí/quỹ đạo
giữ lại và các chỉ tiêu được giữ ở giá trị cuối, không tính thêm hoạt động.

## Liên lạc và đầu vào QKD tương lai

Mây không tham gia chọn vị trí hoặc ràng buộc bay. Quỹ đạo được tạo hoàn chỉnh
trước khi đánh giá liên lạc. Giao tia trên màn mây2km được tính từ HAP20km/UAV1km;
tọa độ tham chiếu của mây là x_screen+5t. Tích phân thời gian clear thực hiện chính
xác trên các đoạn cắt ô của lịch hover/bay. Vì vậy tổng clear có thể là số giây lẻ.
Đoạn bị che đóng góp0 thời gian; hoàn thành nhiệm vụ cũng không đóng góp thêm.

`channel_inputs.csv` lưu vị trí, thời gian, giao tia, CLWC, suy hao mây, T_cloud,
trạng thái blockage, khoảng cách link và góc thiên đỉnh tại từng vị trí thực.
T_cloud vẫn dương, không bị đặt0 theo biến binary. Các cột clear-channel PDF,
T_total, cluster_id và finite-size key để trống với trạng thái PENDING. Không dùng
T_cloud làm toàn bộ kênh, không bịa PDF hoặc số khóa khi mô hình xác nhận chưa có.

## Mã nguồn, dữ liệu và chạy lại

- `src/uav_lce_comparison.py`: LCE, lịch hover/bay, thuật toán và hạch toán clear.
- `src/uav_algorithm_animation.py`: mô hình công suất/khởi tạo ứng viên kế thừa, giữ nguyên.
- `scripts/make_uav_lce_gifs.py`: đọc mây, xuất CSV/NPZ, bốn FuncAnimation/PillowWriter.
- `simulation.npz`, `cloud_reference.npz`: dữ liệu số để vẽ lại không chạy mô phỏng.
- `trajectory_metrics.csv`, `candidate_evaluations.csv`, `channel_inputs.csv`,
  `final_summary.csv`: dữ liệu đọc được, phân biệt khoảng cách di chuyển với D.
- `tests.log`, `test_scope.json`, `verification.json`: kiểm tra đã thực thi.
- `protected_previous_mp4.json`: hash bảo vệ toàn bộ gói MP4 trước.

Từ `paper_uav_hap_cvqkd/`:

```powershell
# Đã có kết quả: chỉ xuất lại GIF từ dữ liệu đã lưu.
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_lce_gifs.py --render-only
# Mô phỏng mới với lambda khác, thư mục mới.
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_lce_gifs.py --lambda 0.5 --output results/uav_lce_lambda05_new
# Tham số khác có thể khai báo: --energy --v-max --dt --start-x --start-y --cloud-data.
# Tách mô phỏng và vẽ nếu cần.
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_lce_gifs.py --simulate-only --output results/uav_lce_new
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_lce_gifs.py --render-only --gif trajectory
.\.venv\Scripts\python.exe -X utf8 -B -m unittest tests.test_uav_lce_comparison tests.test_uav_algorithm_animation -v
```

Nguồn mây cố định seed20261111; ứng viên/phá hòa xác định, không dùng RNG hay
thông tin tương lai. Không sinh lại Gaussian, không sửa kết quả MP4/mây cũ, không
training/test/heldout/publication evaluation hoặc tính khóa hữu hạn. Full repository
test suite NOT_RUN; kiểm thử có phạm vi ghi riêng. Frozen-hash discrepancy và các
giới hạn security/lifecycle hiện tại vẫn giữ nguyên.
