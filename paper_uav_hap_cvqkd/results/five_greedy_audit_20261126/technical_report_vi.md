# Rà soát kỹ thuật 5 thuật toán UAV cloud-aware greedy

Ngày 2026-11-26. **Chẩn đoán trên mô hình hiện có; chưa phải kết quả QKD/publication được chứng nhận.**
Nguồn yêu cầu: attachment 47b2add7-47b6-4e7d-b443-f6e076667ef7. Giữ nguyên kết quả cũ.

## 1. Sai khác tham số năng lượng: nguyên nhân đã truy được

`src/uav_algorithm_animation.py::power` đang dùng W=100 N, rho=1.225 kg/m³,
R=0.5 m, Omega=400 rad/s, solidity=0.05, d0=0.3, k=0.1, delta=0.012,
A=pi R², Utip=200 m/s. Kết quả từ chính hàm này:

- P(0)=1370.252157017746 W.
- P_min=933.234372365439 W; v_me=21.559495175596 m/s.
- Cả 5 policy dùng E_budget=240000 J, dt=1 s, vmax=35 m/s, q0=(300,400) m.
- 175 P(0)=239794.127478 J; 257 P_min=239841.233698 J: cả hai đều dưới 240000 J.

Bộ 168.484218/125.990760/10.211690 trong yêu cầu **không khớp** mã và log;
chưa tìm thấy cấu hình nguồn tạo ra bộ đó. Không suy ra lại hệ số vật lý chỉ từ ba số.
Phép so sánh dùng bộ công suất nhỏ với số slot của bộ lớn là trộn tham số.
`audit/old_energy_audit.json` kiểm tra toàn bộ 12 mission cũ: cùng ngân sách ban đầu,
E_slot đúng hàm LCE cũ, cập nhật năng lượng đúng, tổng E_used+E_remaining sai lệch dưới 1e-7 J.
Không xác nhận được lỗi bảo toàn năng lượng được nghi ngờ. Không sửa số liệu cũ.
Nhánh mới bảo toàn hàm P(v) và mọi hệ số; bảng dưới là chẩn đoán theo bộ hiện có,
không thay thế xác nhận cấu hình bộ công suất nhỏ còn thiếu.

## 2. Định nghĩa toán học và thay đổi có chủ ý

Miền 2000×2000 m, tâm (1000,1000), lưới mây 50×50, gió (-5,0) m/s,
UAV/HAP/screen=1/20/2 km. Giữ generator ứng viên cũ: hover + 5 bán kính ×16 hướng
(vmax/4,vmax/2,3vmax/4,vmax,v_me) + một điểm hướng tâm; 82 đề xuất, có thể trùng.
Đây là tìm kiếm trên tập hữu hạn, **không phải mọi vị trí của đĩa liên tục**.

F_k gồm ứng viên trong miền, d<=vmax dt và E<=E_remaining. Mask được lấy tại
giao điểm tia UAV–HAP với screen: p=q+(center-q)/19. M_k là frame đã chuyển động;
không cộng thêm gió khi lấy mẫu. Với policy di chuyển, eligible=C_k nếu có Clear,
nếu không thì eligible=F_k. F_k rỗng thì dừng; không dừng chỉ vì đang Blocked.
Stationary chỉ được chọn hover, kể cả có ứng viên di chuyển khả thi khác.

| Policy | Hàm mục tiêu trong tập eligible |
|---|---|
| Stationary | q_next=q0; E=dt P(0) |
| CA-DG | min D(q) |
| CA-EG | min dt P(||q-q_k||/dt) |
| CA-EDG | min D/D_ref + lambda E/E_ref; lambda=1 |
| AEG | min D/D_ref + lambda_k E/E_ref |

D_ref=2828.427124746190 m; E_ref=1370.252157017746 J.
E_ref là max đầu mút của đường P(v) hiện tại, được kiểm tra trên 10001 điểm;
đây là kiểm tra số, không phải interval certificate cho một họ hàm P khác.
Hai chuẩn hóa cố định cho mọi slot/policy/scenario; không min-max theo eligible.
Phá hòa dùng chung: objective trong tolerance tuyệt đối 1e-10, sau đó D nhỏ nhất
trong tolerance 1e-10 m, cuối cùng candidate ID nhỏ nhất. EG không giả định hover tốt nhất.

AEG dùng rho=E_before/E_budget trước quyết định và
lambda_k=min(10,lambda0/max(rho,0.1)). Với lambda0=1, rho=1/.5/.2/.1 cho lambda=1/2/5/10.
Lambda0=.3 có trần thực tế 3 khi rho<=.1; lambda0=3 chạm 10 khi rho<=.3.
Không áp dụng diễn giải “10% thì lambda=10” cho mọi lambda0.

Nhánh cũ dùng **dt LCE(P)(d/dt)** với hover-first/tangent-flight ở vận tốc thấp,
min-max theo tập eligible và phá hòa theo đổi hướng. Nhánh mới dùng **dt P(d/dt)**
vận tốc không đổi theo đúng công thức mới trong yêu cầu. Đây là thay đổi lớp hành động,
không phải sửa hệ số vật lý. Nhánh cũ và test cũ được giữ để tái lập.
Không gọi E mới là nghiệm năng lượng toàn cục trên mọi profile vận tốc.

## 3. Chỉ số thời gian và giới hạn của clear-time

Tại t_k: UAV ở q_k, chọn q_(k+1) bằng **M_k**. Di chuyển trên [t_k,t_(k+1)]
và trừ đúng một lần E_slot. Sau khi đã sinh xong quỹ đạo mới đánh giá liên kết
ở **M_(k+1)(q_(k+1))**, tại thời điểm đến. Hàng state slot j nhận trạng thái thực tế
M_j(q_j); hàng quyết định k có arrival_slot=k+1. State ban đầu j=0 không cộng slot,
năng lượng hoặc thời gian Clear; không cộng thêm sau kết thúc.

Mỗi slot hoàn tất được gán dt nếu endpoint Clear: **endpoint-slot proxy**.
Đây không phải tích phân trạng thái mây trên toàn đường bay, không giả định có thêm
một giây truyền sau khi đến mà không tốn năng lượng. Nếu cần service time liên tục,
phải bổ sung sampling/integration trong slot và mô hình thu tín hiệu. Selected Clear
không thay thế actual Clear. Không dùng map tương lai trong lựa chọn.

## 4. Kết quả chính: 15 trường hợp

| Mây | Policy | Slot / s | E dùng (J) | E còn (J) | Clear | Blocked | Clear (%) |
|---|---|---|---|---|---|---|---|
| light | Stationary | 175 | 239794.127 | 205.873 | 175 | 0 | 100.000 |
| light | CA-DG | 180 | 239273.174 | 726.826 | 180 | 0 | 100.000 |
| light | CA-EG | 257 | 239841.234 | 158.766 | 255 | 2 | 99.222 |
| light | CA-EDG | 257 | 239841.234 | 158.766 | 255 | 2 | 99.222 |
| light | AEG | 257 | 239841.234 | 158.766 | 255 | 2 | 99.222 |
| medium | Stationary | 175 | 239794.127 | 205.873 | 93 | 82 | 53.143 |
| medium | CA-DG | 184 | 239395.133 | 604.867 | 137 | 47 | 74.457 |
| medium | CA-EG | 256 | 239247.267 | 752.733 | 218 | 38 | 85.156 |
| medium | CA-EDG | 256 | 239270.354 | 729.646 | 218 | 38 | 85.156 |
| medium | AEG | 256 | 239268.984 | 731.016 | 219 | 37 | 85.547 |
| heavy | Stationary | 175 | 239794.127 | 205.873 | 14 | 161 | 8.000 |
| heavy | CA-DG | 181 | 239848.484 | 151.516 | 7 | 174 | 3.867 |
| heavy | CA-EG | 256 | 239268.814 | 731.186 | 10 | 246 | 3.906 |
| heavy | CA-EDG | 256 | 239268.814 | 731.186 | 10 | 246 | 3.906 |
| heavy | AEG | 256 | 239268.814 | 731.186 | 10 | 246 | 3.906 |

| Mây | Policy | L (m) | v TB (m/s) | D TB (m) | E/slot (J) | q cuối (m) |
|---|---|---|---|---|---|---|
| light | Stationary | 0.00 | 0.0000 | 921.95 | 1370.252 | (300.00, 400.00) |
| light | CA-DG | 927.65 | 5.1536 | 65.44 | 1329.295 | (1000.00, 1000.00) |
| light | CA-EG | 5540.79 | 21.5595 | 86.54 | 933.234 | (1017.37, 999.41) |
| light | CA-EDG | 5540.79 | 21.5595 | 86.54 | 933.234 | (1017.37, 999.41) |
| light | AEG | 5540.79 | 21.5595 | 86.54 | 933.234 | (1017.37, 999.41) |
| medium | Stationary | 0.00 | 0.0000 | 921.95 | 1370.252 | (300.00, 400.00) |
| medium | CA-DG | 1279.39 | 6.9532 | 134.78 | 1301.061 | (1000.00, 1000.00) |
| medium | CA-EG | 5546.11 | 21.6645 | 156.73 | 934.560 | (991.11, 992.58) |
| medium | CA-EDG | 5552.37 | 21.6890 | 156.83 | 934.650 | (980.08, 991.75) |
| medium | AEG | 5551.21 | 21.6844 | 156.86 | 934.644 | (984.11, 991.79) |
| heavy | Stationary | 0.00 | 0.0000 | 921.95 | 1370.252 | (300.00, 400.00) |
| heavy | CA-DG | 943.98 | 5.2153 | 78.28 | 1325.130 | (1000.00, 1000.00) |
| heavy | CA-EG | 5550.80 | 21.6828 | 104.79 | 934.644 | (999.62, 1001.74) |
| heavy | CA-EDG | 5550.80 | 21.6828 | 104.79 | 934.644 | (999.62, 1001.74) |
| heavy | AEG | 5550.80 | 21.6828 | 104.79 | 934.644 | (999.62, 1001.74) |

Tất cả Stationary kết thúc `NO_FEASIBLE_HOVER`; các policy di chuyển kết thúc
`NO_FEASIBLE_ACTION`. Không cần dùng hết chính xác 240000 J: phần dư không đủ
cho hành động tiếp theo trong tập ứng viên. Giới hạn nhiệm vụ chung 1000 slot;
không mission chính nào chạm giới hạn này. Chi phí triển khai ban đầu bằng 0 cho mọi
policy (giả định đã ở trên không), hover vẫn trả P(0). Chưa tính acceleration,
turn energy, takeoff/landing, communication electronics hoặc yêu cầu quay về.

| Mây | Policy | Selected Clear | Đến nơi Blocked | P(actual Blocked given selected Clear) |
|---|---|---|---|---|
| light | Stationary | 175 | 0 | 0.000% |
| light | CA-DG | 180 | 0 | 0.000% |
| light | CA-EG | 257 | 2 | 0.778% |
| light | CA-EDG | 257 | 2 | 0.778% |
| light | AEG | 257 | 2 | 0.778% |
| medium | Stationary | 94 | 3 | 3.191% |
| medium | CA-DG | 150 | 13 | 8.667% |
| medium | CA-EG | 237 | 20 | 8.439% |
| medium | CA-EDG | 237 | 20 | 8.439% |
| medium | AEG | 237 | 19 | 8.017% |
| heavy | Stationary | 14 | 2 | 14.286% |
| heavy | CA-DG | 9 | 2 | 22.222% |
| heavy | CA-EG | 17 | 7 | 41.176% |
| heavy | CA-EDG | 17 | 7 | 41.176% |
| heavy | AEG | 17 | 7 | 41.176% |

Mẫu số chỉ gồm **hành động đã thực hiện** có selected Clear; loại hàng dừng.
Mẫu số bằng 0 được ghi undefined/ô trống, không gán 0. Baseline cũng được thống kê.
`data/algorithm_summary.csv` chứa toàn bộ chỉ tiêu, lambda mean/max và reason;
`data/slot_energy.csv`, `data/adaptive_lambda.csv` lưu từng slot.

## 5. Trước và sau: không quy chênh lệch cho một nguyên nhân duy nhất

| Mây | Policy | Slot cũ | Slot mới | Clear cũ | Clear mới |
|---|---|---|---|---|---|
| light | Stationary | 175 | 175 | 175 | 175 |
| light | CA-DG | 180 | 180 | 180 | 180 |
| light | CA-EG | 257 | 257 | 257 | 255 |
| light | CA-EDG | 252 | 257 | 252 | 255 |
| light | AEG | — | 257 | — | 255 |
| medium | Stationary | 175 | 175 | 93 | 93 |
| medium | CA-DG | 186 | 184 | 137 | 137 |
| medium | CA-EG | 256 | 256 | 227 | 218 |
| medium | CA-EDG | 252 | 256 | 199 | 218 |
| medium | AEG | — | 256 | — | 219 |
| heavy | Stationary | 175 | 175 | 14 | 14 |
| heavy | CA-DG | 181 | 181 | 7 | 7 |
| heavy | CA-EG | 256 | 256 | 64 | 10 |
| heavy | CA-EDG | 251 | 256 | 16 | 10 |
| heavy | AEG | — | 256 | — | 10 |

CA-EG/CA-EDG/AEG trùng toàn bộ quỹ đạo trong Light và Heavy của seed chính;
Medium: 218/218/219 slot Clear. Không khẳng định AEG tốt nhất. Heavy EG giảm từ
64 xuống 10 Clear: phải giữ kết quả này. Quy tắc phá hòa mới kéo các hướng cùng
năng lượng về tâm, trong khi quy tắc heading cũ bay tới vùng khác. Đồng thời có thay
đổi constant-speed/LCE và normalization; chưa có ablation cô lập từng thay đổi,
nên không kết luận nhân quả chỉ từ bảng trước/sau.

Thời gian hoạt động khác nhau do cùng ngân sách và khác công suất, không phải
khác horizon đặt trước. `audit/common_horizon_metrics.csv` còn so sánh tại cùng
175 s để tách thời lượng hoạt động khỏi phơi nhiễm môi trường theo thời gian.
Không đồng nhất số slot hoạt động, thời gian Clear và số bit khóa.

## 6. Lambda và độ nhạy

Lambda=1 là hệ số chuẩn hóa bằng nhau theo yêu cầu, **không bảo đảm ảnh hưởng
cận biên bằng nhau**. Với tâm ở giữa miền, D/D_ref<=0.5 cho vị trí hợp lệ;
E_min/E_ref khoảng 0.681. Thay đổi D giữa các ứng viên gần nhau thường nhỏ hơn
thay đổi E/E_ref: nhiều lambda cho cùng argmin và EDG/AEG có thể giống EG.
Không chọn lambda riêng theo kết quả tốt nhất của từng kịch bản.

| Policy | lambda hoặc lambda0 | Light: slot / Clear | Medium: slot / Clear | Heavy: slot / Clear |
|---|---|---|---|---|
| CA-EDG | 0.1 | 252 / 252 | 252 / 203 | 252 / 16 |
| CA-EDG | 0.3 | 257 / 255 | 256 / 218 | 256 / 10 |
| CA-EDG | 1.0 | 257 / 255 | 256 / 218 | 256 / 10 |
| CA-EDG | 3.0 | 257 / 255 | 256 / 219 | 256 / 10 |
| CA-EDG | 10.0 | 257 / 255 | 256 / 219 | 256 / 10 |
| AEG | 0.3 | 257 / 255 | 256 / 219 | 256 / 10 |
| AEG | 1.0 | 257 / 255 | 256 / 219 | 256 / 10 |
| AEG | 3.0 | 257 / 255 | 256 / 219 | 256 / 10 |

Các lambda0 cao không bảo đảm cải thiện link: lambda chỉ cân bằng hai mục tiêu
tức thời sau clear-first, không dự báo mây. Toàn bộ 24 sensitivity run và quỹ đạo
ở `sensitivity/`; kết quả chính vẫn lambda=1, lambda0=1.

## 7. Kiểm tra mây: coverage, tương quan, tính liên tục

| Scenario | Coverage0 (%) | TB 0..1000 (%) | TB 0..257 (%) | Min (%) | Max (%) |
|---|---|---|---|---|---|
| Cloud-Light | 20.00 | 1.97834 | 3.86155 | 0.40 | 20.00 |
| Cloud-Medium | 50.00 | 52.60675 | 51.29364 | 47.00 | 57.28 |
| Cloud-Heavy | 80.00 | 97.95612 | 97.12357 | 80.00 | 99.84 |

Cùng raw G cho Light/Medium/Heavy, chỉ khác gamma cố định frame0; kiểm tra
M=(G>gamma) trước blur khớp từng cell/frame. Không ép coverage từng frame,
không CLWC>0 hoặc A>=0.1 dB. Continuous CLWC/A/T được giữ riêng; mask Blocked
là giả định không thu dữ liệu, không khẳng định transmittance vật lý bằng 0.

std(G) tại t=0/300/1000: 1.174654/0.404498/0.418732; tương quan x cách 1 ô
(40 m): 0.287405/0.920324/0.924641; x cách 5 ô (200 m):
0.022639/0.537222/0.491345. Pearson hai frame liên tiếp tại 300/1000:
0.987834/0.988279; increment RMS tương ứng 0.063890/0.065887.
Toàn bộ frame và spatial y/advected correlation/noise residual ở
`audit/gaussian_diagnostics.csv`. Không có tương quan lag1 cho frame0.

Recursion dùng tham số không đổi nhưng realization chưa được chứng minh khởi tạo
từ phân phối bất biến: phương sai đầu kỳ lớn và suy giảm, cùng diffusion do
fractional linear advection và noise mới, làm coverage cố định trôi mạnh.
Không gọi toàn bộ chuỗi này là stationary về phân phối chỉ vì code update không
đổi theo thời gian. Giữ nguyên hiện tượng để báo cáo, không thay noise/blur/wind.
Raw field có fine Gaussian trên lưới; các thống kê rời rạc không chứng minh liên tục
hoặc khả vi trên không-thời gian. Blur chỉ làm trơn nhánh cường độ; mask trước blur
vẫn nhị phân, rời rạc theo ô/thời gian. CLWC-unit adapter chưa được hiệu chuẩn khí tượng.

## 8. Hai seed bổ sung, cùng realization cho mọi policy trong từng seed

| Mây | Policy | Clear 20261111 | Clear 20261112 | Clear 20261113 | TB | SD mẫu |
|---|---|---|---|---|---|---|
| Cloud-Light | Stationary | 175 | 175 | 175 | 175.00 | 0.00 |
| Cloud-Light | CA-DG | 180 | 173 | 147 | 166.67 | 17.39 |
| Cloud-Light | CA-EG | 255 | 252 | 234 | 247.00 | 11.36 |
| Cloud-Light | CA-EDG | 255 | 252 | 234 | 247.00 | 11.36 |
| Cloud-Light | AEG | 255 | 252 | 234 | 247.00 | 11.36 |
| Cloud-Medium | Stationary | 93 | 59 | 132 | 94.67 | 36.53 |
| Cloud-Medium | CA-DG | 137 | 77 | 41 | 85.00 | 48.50 |
| Cloud-Medium | CA-EG | 218 | 225 | 226 | 223.00 | 4.36 |
| Cloud-Medium | CA-EDG | 218 | 225 | 226 | 223.00 | 4.36 |
| Cloud-Medium | AEG | 219 | 225 | 226 | 223.33 | 3.79 |
| Cloud-Heavy | Stationary | 14 | 0 | 0 | 4.67 | 8.08 |
| Cloud-Heavy | CA-DG | 7 | 4 | 11 | 7.33 | 3.51 |
| Cloud-Heavy | CA-EG | 10 | 65 | 28 | 34.33 | 28.04 |
| Cloud-Heavy | CA-EDG | 10 | 65 | 28 | 34.33 | 28.04 |
| Cloud-Heavy | AEG | 10 | 65 | 28 | 34.33 | 28.04 |

Đây là ba seed chẩn đoán tổng cộng, không phải held-out/final-test hay đánh giá
publication. Chỉ trình bày TB/SD mô tả; không dùng ba seed để tuyên bố ưu thế thống
kê. Ngưỡng từng seed được cố định từ frame0 theo cùng quy tắc, không điều chỉnh
theo policy. Raw/mask/CLWC/A, seed/config/hash, full trajectory được lưu ở `seed_checks/`.

## 9. Kiểm thử và bảo toàn

- CURRENTLY_VERIFIED_PASS: 94 scoped unit tests, gồm 20 test mới; test cũ được giữ.
- CURRENTLY_VERIFIED_PASS: 3377 actions, 3392 decisions,
  278144 candidates, zero clear-first violations; speed, budget,
  objective/tie/normalization/lambda/arrival và các CSV được đối chiếu từ NPZ.
- Bảo toàn 976 tệp kết quả cũ, gồm 735 tệp lịch sử
  và 241 tệp của gói binary gần nhất. Hai module vật lý/LCE byte-identical với backup;
  mọi định nghĩa cũ của generator mây AST-identical.
- 11 GIF duy nhất được giải mã toàn bộ frame, kiểm tra timing, 33 sample PNG-vs-GIF,
  palette trắng và 5 màu policy. Alias medium là bản sao hash-identical.
- Full repository suite NOT_RUN; xem `logs/unit_tests.log`, `audit/independent_verification.json`.

## 10. Mức sẵn sàng cho manuscript

Đã có thuật toán hữu hạn xác định, logger và test để rà soát/reproduce. Chưa đủ cơ sở
gọi bộ kết quả này publication-ready: cần thống nhất nguồn bộ công suất đang tranh
chấp; làm rõ stationarity/coverage và hiệu chuẩn nếu muốn tuyên bố khí tượng;
đánh giá độ nhạy lưới hướng/bán kính, cơ học chuyển hướng và nhiều seed có protocol;
ablation công bằng tách normalization/tie/action cost; xác lập đóng góp AEG khi nhiều
policy cho cùng quỹ đạo. Chưa rà soát novelty đầy đủ trong văn liệu.
Giả định biết chính xác mask hiện tại tại mọi ứng viên; chưa mô phỏng lỗi hoặc
độ trễ cảm biến/bản đồ.

Chưa có signal rate, full-channel/PE/finite-size key; không tạo signal count hoặc key
bits cho các slot Clear, không dùng finite-size trong lựa chọn. Không suy ra secure-key
availability từ mask. Frozen-spec SHA hiện tại khác historical expected; giữ nguyên
blocker, E2 INCONCLUSIVE, strict Phase B false, UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS và Objective C USER_STOPPED. Không training,
test/held-out/publication evaluation, official baseline selection hoặc threshold approval.
