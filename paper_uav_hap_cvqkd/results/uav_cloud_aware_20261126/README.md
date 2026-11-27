# Cloud-aware UAV trajectory comparison

Chương trình mới đưa mây vào **tập ứng viên được phép chọn** tại mỗi slot.
Stationary giữ nguyên vị trí. Ba thuật toán còn lại ưu tiên mọi điểm clear khả thi;
nếu không có điểm clear thì dùng toàn bộ tập khả thi, không dừng chỉ vì mây.
Quỹ đạo được sinh từ thuật toán, không vẽ trước. Kết quả cũ được giữ nguyên.

## Chạy chương trình

Từ thư mục `paper_uav_hap_cvqkd/`:

```powershell
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py
# Vẽ lại kết quả đã lưu, không chạy lại mô phỏng:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --render-only
# Thay lambda và dùng thư mục MỚI:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --lambda 0.5 --output results/cloud_aware_lambda05_new
# Chỉ xuất dữ liệu hoặc chỉ xuất ảnh kiểm tra:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --simulate-only --output results/cloud_aware_new
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --preview-only
.\.venv\Scripts\python.exe -X utf8 -B -m unittest tests.test_uav_cloud_aware tests.test_uav_lce_comparison tests.test_uav_algorithm_animation -v
.\.venv\Scripts\python.exe -X utf8 -B results/uav_cloud_aware_20261126/verify.py
```

Gói `UAV_Cloud_Aware_Source_Data_and_GIF.zip` có mã nguồn, requirements, mây đã lưu,
toàn bộ CSV/NPZ và GIF. Giải nén rồi xem README ở thư mục gốc của gói.
Không cần tải lại tài liệu hay lịch sử hội thoại. PillowWriter cần vài GB RAM trống.

## Điều kiện giữ nguyên

| Tham số | Giá trị |
|---|---|
| Miền và tâm | 2000×2000 m; (1000,1000) m |
| Vị trí đầu | (300,400) m, cùng cho bốn thuật toán |
| Ngân sách năng lượng | 240000 J mỗi thuật toán |
| Vận tốc tối đa / slot | 35 m/s / 1 s |
| UAV / HAP | 1 km / 20 km; HAP trên tâm |
| Màn mây | 2 km, giả định hình học minh họa kế thừa |
| Gió vật lý | (-5,0) m/s trên màn mây |
| Ngưỡng | A_cloud >= 0.1 dB là blocked, kể cả đúng bằng ngưỡng |
| Lambda | 1 mặc định; thay bằng --lambda |
| Mây | Dữ liệu frozen-flow 16×2 km đã lưu, seed nguồn 20261111, 40 m/ô |
| Năng lượng | Rotary-wing P(v) và LCE trước đó, không đổi tham số |
| Ứng viên | Cùng 82 đề xuất hữu hạn của bản trước |

82 đề xuất gồm hover, các bán kính/hướng, bán kính tại vận tốc công suất nhỏ nhất,
và điểm hướng tâm. Đây là tập ứng viên rời rạc kế thừa, không phải tối ưu trên
continuum mọi điểm trong hình tròn. Tất cả 82 điểm đều được kiểm tra biên, vận tốc,
năng lượng; chỉ những điểm khả thi vật lý được truy vấn mây. Mây không phải vật cản bay.

## Quy tắc chọn và thời gian

Tại t_k, tạo F_k theo giới hạn vật lý; truy vấn **b_k(q)** tại mọi q trong F_k.
Nếu C_k={q trong F_k: b_k(q)=0} khác rỗng thì A_k=C_k, ngược lại A_k=F_k.
Ba thuật toán lần lượt chọn min D, min E, min[normalize(D)+lambda*normalize(E)]
trong A_k. Min–max dùng chính A_k; khoảng giá trị bằng 0 thì chuẩn hóa bằng 0.
Phá hòa giữ nguyên: sai khác mục tiêu trong 1e-10, đổi hướng ít nhất, rồi ID nhỏ nhất.
Stationary chỉ chọn hover và không tránh mây.

Quyết định tại t_k dùng q_k và bản đồ t_k. Điểm khoanh vàng là đích q_(k+1)
được chọn trên bản đồ **t_k**; điểm UAV và vệt đã bay kết thúc tại q_k.
Đến frame sau, UAV mới tới q_(k+1) và mây đã dịch thêm một slot. Vì vậy đích clear
khi ra quyết định vẫn có thể bị che khi UAV tới. Không truy vấn t_(k+1), không
dự báo, không nhìn trước đường đi. `causal_access.json` lưu thời gian truy vấn.

Năng lượng E_min(d,dt)=dt*LCE(P)(d/dt), với các tốc độ không âm cùng hướng trên
đoạn nối. Dưới tiếp điểm 11.8106090831 m/s: hover trước rồi bay ở tốc độ tiếp điểm;
trên tiếp điểm: bay đều. Hover vẫn tốn 1370.252157 W. Không tính gia tốc, quay đầu,
cất/hạ cánh hay năng lượng thông tin; không tối ưu loitering 2D bất kỳ.
Thời gian clear được tích phân sau khi có toàn bộ quỹ đạo, theo đúng lịch hover/bay
và các giao ô mây, có thể là số giây lẻ. Không tính thêm thời gian sau Mission Completed.

## Đọc hình đúng tọa độ

Mỗi phương pháp có một bản đồ CLWC xám và một bản đồ binary phóng to quanh UAV.
Các trục là tọa độ UAV. Pixel màn mây được chiếu qua tia HAP–UAV về tọa độ này:
q_screen=(1-alpha)q+alpha*q_center, alpha=(2000-1000)/(20000-1000).
Tra cứu trường tham chiếu tại x_screen+5*t. Cả hình và lựa chọn dùng cùng hình học;
không nội suy nhãn binary, không wrap hay bịa pixel ngoài miền lưu.
Gió vật lý vẫn là 5 m/s; tốc độ biên mây trên tọa độ UAV chịu hệ số phép chiếu.

- Nền xanh nhạt: vùng binary blocked; nền gần trắng: clear.
- Chấm xanh lá/đỏ: ứng viên khả thi clear/blocked tại t_k.
- Dấu cộng đen: vị trí hiện tại; vòng vàng: đích được chọn.
- Dấu × xám: lựa chọn của cùng mục tiêu nếu bỏ qua mây.
- Vòng nét đứt: bán kính di chuyển v_max*dt = 35 m.
- Vuông vàng: điểm đầu; sao đỏ: tâm; nét đứt màu: quỹ đạo đã bay.
- QKD Clear*/Blocked*: chỉ trạng thái diagnostic cloud gate tại vị trí hiện tại.

GIF chính `UAV_Cloud_Aware_Comparison.gif` cập nhật mỗi slot; 258 khung nguồn,
1600×1100 px, 10 FPS, playback nhanh gấp10 thời gian vật lý.
GIF `Cloud_Avoidance_Decision_Closeup.gif` phát chậm một cửa sổ quyết định có thật;
không thay đổi quỹ đạo hay dữ liệu. Xem `render_receipt.json` để biết các slot chính xác.

## Dữ liệu và kết quả quan sát

- `candidate_evaluations.csv`: mọi ứng viên của mọi lần ra quyết định, điều kiện
  khả thi, attenuation, b, eligible, D/E, chuẩn hóa, điểm số, lựa chọn và unfiltered best.
  b=255 tại ứng viên không khả thi nghĩa là **không truy vấn**, không phải clear/blocked.
- `decisions.csv`: tập chọn và lý do từng slot, cả lần cuối hết năng lượng.
- `trajectory_metrics.csv`: mọi trạng thái thực, năng lượng, khoảng cách, profile,
  blockage và thời gian clear tích lũy. Không thêm hoạt động giả sau khi dừng.
- `avoidance_events.csv`: quyết định chọn clear thay cho unfiltered best bị che.
- `channel_inputs.csv`: tọa độ/giao tia, CLWC, A_cloud, T_cloud, khoảng cách/góc link;
  PDF/T_total/cluster/finite-key để trống, trạng thái PENDING.
- `simulation.npz`: dữ liệu vẽ; phần sau khi dừng chỉ giữ vị trí/năng lượng/chỉ tiêu cuối.
- `cloud_reference.npz`: bản sao chính xác các trường nguồn cần dùng, không sinh lại.
- `final_summary.csv`, `summary.json`: chỉ tiêu của kịch bản này.
- `tests.log`, `verification.json`, provenance và receipt: bằng chứng kiểm tra.
- `initial_generation/`: lần xuất ban đầu được giữ lại trước khi bổ sung cột tọa độ CSV;
  kết quả dùng để giao nằm ở thư mục hiện tại, không dùng thư mục này để vẽ.

Kịch bản mặc định có 237 quyết định thay unfiltered best bị che bằng một điểm clear,
16 slot fallback, 0 vi phạm clear-first. Các số này là kiểm tra logic của một kịch bản,
không phải chứng nhận tối ưu hay xếp hạng thuật toán tổng quát. Không bảo đảm tránh
hết mây: UAV bị giới hạn vận tốc, tập ứng viên hữu hạn và chỉ biết bản đồ hiện tại.
EG có thể đổi hướng mà vẫn giữ cùng mức năng lượng nhỏ nhất; không gọi đó là tăng
năng lượng nếu số liệu không tăng. Khoảng cách và chi phí tăng cụ thể có trong CSV.
Clear-first theo snapshot cũng không bảo đảm tổng thời gian clear luôn tăng.

Ngưỡng 0.1 dB chỉ minh họa. T_cloud vật lý vẫn dương; chưa có chứng nhận QKD availability,
PDF kênh đầy đủ, clustering, SKR hoặc finite-size key. Không dùng các đại lượng đó trong
lựa chọn vị trí và không bịa kết quả khóa. Bộ kiểm thử có phạm vi riêng; full repo suite NOT_RUN.
Không sửa mô hình frozen/security/production, không training/heldout/publication evaluation,
không phê duyệt baseline hay threshold. Các chặn khoa học/lifecycle trước vẫn giữ nguyên.
