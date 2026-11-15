# Biến thiên không gian và phân cụm kênh HAP–UAV CV-QKD

## Kết luận chính

Lookup clear-sky lịch sử cho thấy **T_eff giảm tối đa 0,367376% từ tâm tới góc**; range/mean là **0,367845%**. Effective excess noise xi_eff biến thiên **0,024386% so với tâm**. Có 294 nhóm bán kính chính xác, với các giá trị trong mỗi nhóm bằng nhau ở binary64. Đây là tính chất của dataset đã radial-deduplicate, không phải chứng nhận vật lý độc lập.

**Đề nghị bắt đầu bằng J = 3–5, kèm J = 1 làm đối chứng.** J = 3 giữ khoảng 82–83% và J = 5 giữ 92–93% spatial variance của T khi dùng mean của các node trong mỗi bin. Chưa có dữ liệu signal allocation để xác định J tối ưu finite-size. Chưa có căn cứ ưu tiên J = 20/30 chỉ vì muốn mô tả mức biến thiên clear-sky nhỏ này.

Phạm vi: **historical receiver aperture 0,30 m**, channel noise 0,0136 SNU và detector noise 0,005 SNU. **Không phải target 0,55 m hiện tại.** Không chạy lại channel/SKR/Holevo, cloud hoặc optimizer; không sửa QKD/Z/w, finite-size equations hay các kết quả cũ. Source/security/publication labels giữ nguyên.

## Repository và nguồn dữ liệu

Nhánh lúc bắt đầu: `feat/cloud-11-11`; HEAD `add6401a063a2a027a7da2b0e7b934f79dd7b6c4`; tracked worktree sạch. Các file Phase5E/6A không còn tại đường dẫn cũ. Đã đọc Git objects từ commit `965d93f94207895c1ce85d02576ef9388108bc19`, đường dẫn lịch sử:

`uav_cvqkd_optimization/results/phase5d_full_target_radial_2proc_PHASE5E_20261108/`.

Không checkout hoặc restore vào source cũ. Archive mới ở [output/source_archive](output/source_archive/). Chỉ chấp nhận LF/CRLF recovery nếu SHA256 khớp chính xác manifest lịch sử; không sửa manifest. Root package hash khớp `7b3f3b4fe7a4cd9c9f046aa456f3a1a4e4b8cf83c327f09e0fba23c28831bfa7`, theo receipt cùng commit. Binary NPZ giữ nguyên byte.

Đã kiểm 294 sealed geometry records, mỗi record 212 candidate rows (179 MB, 33 Uniform), và hai family argmax đã lưu. **Không tính lại 62.328 evaluations.** CSV/NPZ, geometry và stored scalar identities khớp. Archive lưu context/winner subset và source code chỉ để đọc; toàn bộ candidate records gốc vẫn truy xuất được qua Git. [Source manifest](output/source_archive/git_source_manifest.json) ghi Git blob IDs, hashes và newline recovery.

Current frozen-spec hash `df83ea63af3b475ecca03a44d22d3240ab24d695ff0ebef31f0cd6747db78c15` khác historical expected hash trong AGENTS. File được giữ nguyên; postprocessing này không mở model/security/publication gates.

## Geometry, grid và định nghĩa

- HAP = (1000, 1000, 20000) m; UAV altitude = 1000 m; miền ngang [0, 2000] × [0, 2000] m. Vertical separation = 19000 m.
- Native lookup: **51 × 51 = 2601 nodes**, bước 40 m, gồm boundary nodes. Nó khác **50 × 50 cloud cells** kích thước 40 × 40 m. Không bỏ node hoặc nội suy sang 2500 cell centers.
- Receiver diameter 0,30 m; full-angle divergence 35 µrad; pointing jitter 1,561 µrad/axis; position jitter 0,10 m/axis; wavelength 1550 nm. Metadata dùng zero boresight, isotropic pointing, AO/phase OFF và các atmospheric/turbulence profiles cố định.
- xi_ch = 0,0136 SNU; xi_det = 0,005 SNU; beta = 0,95. Measurement/reconciliation: homodyne 1D Gaussian-effective / reverse-asymptotic. Những conventions này không phải composable-security proof cho MB-QAM.

Các identities dưới đây chỉ được đối chiếu với stored scalars:

```text
T_eff = mh²
N_out = (m1 − T_eff) VA + xi_ch m1 + xi_det M0
xi_eff = N_out / T_eff
```

M0, m1, mh là retained-law moments đã lưu; không renormalize mass hoặc bỏ fading-variance term. xi_ch/xi_det được kiểm giống nhau tại mọi geometry. **xi_eff và N_out không bị giả định hằng**: chúng phụ thuộc moments và VA. Selected VA thực tế cố định ở 1,358333319784304 SNU, nên spatial comparison được điều kiện hóa trên cùng modulation.

R_asy là **raw signed best-MB finite-catalog SKR**, đơn vị bits/use, không phải bits/s hoặc optimum liên tục/toàn cục. nu_raw = 0,3 và nu_repo = 42,5 nu_raw = 12,75 ở mọi node. VA/nu là modulation decisions, không phải physical channel parameters. Uniform winners có VA và effective noise khác; không suy ra hai physical channels khác nhau.

### Omega thực sự có nghĩa gì?

**Producer được chọn không định nghĩa scalar noise omega(q).** omega_noise để trống và gắn UNAVAILABLE; không tạo map/curve giả.

- Symplectic Omega là ma trận commutation cố định, không phải scalar noise.
- `source['w']` là source-moment quantity của modulation, không phải noise omega.
- `wL_m`, `w_eff_m`, `w_eq_m` là beam radii (m). wL biến thiên 0,333693129..0,334609630 m và được báo cáo riêng.
- Candidate `W` là Bob quadrature variance = 1 + T_eff VA + N_out; không tự gọi nó là thermal-environment omega.

Nếu tác giả muốn thermal-noise omega, cần chốt định nghĩa, normalization, input/output referring và vai trò detector noise trước. Không tự đưa một convention mới vào dataset.

## Thống kê và tâm–cạnh–góc

Mean/std dùng **equal-weight native nodes**, population SD (ddof = 0), không phải area-integral hoặc signal-weighted statistics. Đầy đủ columns: [parameter_statistics.csv](output/parameter_statistics.csv).

Mẫu số: max departure/center = 100 max|a(q) − a(center)| / |a(center)|; range/mean = 100(max − min)/|mean|; range/min = 100(max − min)/|min|. Signed center departures cũng được lưu. Denominator bằng 0 được để trống/undefined; omega-noise không có thống kê số.

| Parameter | Min | Max | Mean | Population SD | Absolute range | Max departure / center (%) | Range / mean (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| radial_m | 0 | 1414.213562 | 780.380896 | 290.4117603 | 1414.213562 | N/A | 181.2209358 |
| distance_m | 19000 | 19052.55888 | 19018.23337 | 11.52025879 | 52.55888326 | 0.2766257014 | 0.2763604917 |
| zenith_deg | 0 | 4.256806676 | 2.35144247 | 0.8742858227 | 4.256806676 | N/A | 181.0295905 |
| T_eff | 0.2226457501 | 0.2234667131 | 0.2231816096 | 0.0001800216928 | 0.0008209630895 | 0.3673760078 | 0.3678453126 |
| xi_ch | 0.0136 | 0.0136 | 0.0136 | 0 | 0 | 0 | 0 |
| xi_det | 0.005 | 0.005 | 0.005 | 8.67361738e-19 | 0 | 0 | 0 |
| xi_eff_selectedVA | 0.0764365698 | 0.07645521415 | 0.07644858434 | 4.128199715e-06 | 1.864434692e-05 | 0.02438597175 | 0.02438808656 |
| N_out_selectedVA | 0.01701827741 | 0.01708519541 | 0.01706191885 | 1.468336095e-05 | 6.691799342e-05 | 0.3916723913 | 0.3922067267 |
| M0 | 0.9999999999 | 0.9999999999 | 0.9999999999 | 1.051310359e-12 | 4.769740158e-12 | 4.769740159e-10 | 4.769740159e-10 |
| mean_eta | 0.2291987618 | 0.2300603631 | 0.2297611196 | 0.0001889398096 | 0.0008616012857 | 0.3745109649 | 0.3749987323 |
| mean_sqrt_eta | 0.4718535261 | 0.4727226599 | 0.4724209704 | 0.0001905481918 | 0.0008691337996 | 0.1838570209 | 0.1839744326 |
| beam_wL_m | 0.333693129 | 0.3346096298 | 0.3340110737 | 0.000200885254 | 0.0009165007804 | 0.2746537764 | 0.2743923339 |
| beam_weff_m | 0.3345668707 | 0.3354882204 | 0.3348864963 | 0.0002019477862 | 0.0009213497616 | 0.2753858323 | 0.2751229959 |
| beam_weq_m | 0.3725066352 | 0.3733081242 | 0.3727846087 | 0.0001756577402 | 0.0008014889925 | 0.2151609977 | 0.215000559 |
| VA_catalog | 1.35833332 | 1.35833332 | 1.35833332 | 0 | 0 | 0 | 0 |
| nu_raw_catalog | 0.3 | 0.3 | 0.3 | 0 | 0 | 0 | 0 |
| R_asy_catalog | 0.004893349598 | 0.00495533779 | 0.004933919139 | 1.356522877e-05 | 6.198819221e-05 | 1.250937773 | 1.256368223 |
| W_Bob_variance | 1.319445418 | 1.320627478 | 1.320216936 | 0.0002592128202 | 0.001182059512 | 0.08950741463 | 0.08953524837 |
| omega_noise | N/A | N/A | N/A | N/A | N/A | N/A | N/A |

Nine recorded locations: [center_edges_corners.csv](output/center_edges_corners.csv). Four edge midpoints match; four corners match.

| Location | r (m) | Link (m) | Zenith (deg) | T_eff | xi_eff (SNU) | N_out (SNU) | R_asy (bits/use) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Center | 0 | 19000 | 0 | 0.2234667131 | 0.07645521415 | 0.01708519541 | 0.00495533779 |
| Edge midpoint (4 symmetric nodes) | 1000 | 19026.29759 | 3.012787504 | 0.2230555273 | 0.07644565894 | 0.01705162676 | 0.004924442474 |
| Corner (4 symmetric nodes) | 1414.213562 | 19052.55888 | 4.256806676 | 0.2226457501 | 0.0764365698 | 0.01701827741 | 0.004893349598 |

Full comparison: [clustering_comparison.csv](output/clustering_comparison.csv). Within-bin relative range uses the minimum as denominator.

| Method | J | Max T range/min (%) | Max xi range/min (%) | Min .. max grid points/bin | Empty | Sparse (1 to 9) | T spatial variance explained (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| equal_width | 1 | 0.3687306357 | 0.02439191995 | 2601 .. 2601 | 0 | 0 | 0 |
| equal_width | 2 | 0.1840489704 | 0.01234319977 | 660 .. 1941 | 0 | 0 | 60.64895462 |
| equal_width | 3 | 0.1225631323 | 0.008268223838 | 228 .. 1305 | 0 | 0 | 82.38479513 |
| equal_width | 5 | 0.07245927688 | 0.004972289104 | 84 .. 788 | 0 | 0 | 93.33972812 |
| equal_width | 10 | 0.03625183809 | 0.002487708753 | 24 .. 408 | 0 | 0 | 98.2902656 |
| equal_width | 20 | 0.01798979637 | 0.001246760227 | 12 .. 212 | 0 | 0 | 99.57979583 |
| equal_width | 30 | 0.01209145431 | 0.0008386269145 | 4 .. 144 | 0 | 2 | 99.81604704 |
| equal_width | 50 | 0.007077449187 | 0.0004902823427 | 0 .. 96 | 3 | 3 | 99.93388819 |
| equal_frequency | 1 | 0.3687306357 | 0.02439191995 | 2601 .. 2601 | 0 | 0 | 0 |
| equal_frequency | 2 | 0.2457359484 | 0.01600330065 | 1296 .. 1305 | 0 | 0 | 68.37095106 |
| equal_frequency | 3 | 0.2049968928 | 0.01328040207 | 860 .. 872 | 0 | 0 | 83.04560391 |
| equal_frequency | 5 | 0.171956002 | 0.01109238566 | 512 .. 529 | 0 | 0 | 92.28043198 |
| equal_frequency | 10 | 0.1300940699 | 0.008346428246 | 248 .. 268 | 0 | 0 | 97.51445805 |
| equal_frequency | 20 | 0.09209283854 | 0.00587909337 | 116 .. 140 | 0 | 0 | 99.23710825 |
| equal_frequency | 30 | 0.06971710345 | 0.004437590918 | 76 .. 96 | 0 | 0 | 99.64197314 |
| equal_frequency | 50 | 0.05411849223 | 0.003437646846 | 40 .. 60 | 0 | 0 | 99.84937873 |

## Đối xứng bán kính

Nhóm theo integer r² = (x − 1000)² + (y − 1000)², không làm tròn để ép khớp. Có 294 nhóm, mọi within-group range bằng 0. Mean absolute discrepancy trên các cặp node phân biệt cũng bằng 0 cho T_eff, xi_eff, N_out, R_asy và beam wL. Singleton tại tâm không có cặp: pairwise mean để trống, không thêm self-pairs. [Exact groups](output/radial_exact_groups.csv).

**Sự bằng nhau được thừa kế từ radial deduplication.** Physical assumptions hỗ trợ cách biểu diễn này là fixed altitudes, distance/zenith chỉ phụ thuộc r, zero boresight, isotropic jitter và atmosphere không phụ thuộc azimuth. Không chứng nhận đối xứng cho mọi scenario thời tiết/phần cứng.

Kiểm thêm 120 occupied bands rộng 10 m: max within-band T spread = 9,1805389802746e-6, xi spread = 2,041015627618492e-7. Các bán kính trong một band không hoàn toàn bằng nhau; chênh lệch đó không phải bằng chứng phá đối xứng. [Approximate bands](output/radial_approximate_10m_bands.csv).

Cloud realization và LOS intersection phụ thuộc vị trí/thời gian nói chung sẽ phá radial symmetry. Không gộp dynamic blockage theo bán kính clear-sky, hoặc trộn blocked zero-transmission states vào phân bố T của task này.

## Phân cụm và finite-size feasibility

Có 16 configurations: J = 1, 2, 3, 5, 10, 20, 30, 50, cho equal-width và equal-frequency. Intervals nằm trong actual observed range, theo [lower, upper), riêng bin cuối bao gồm upper endpoint. Equal-frequency dùng linear empirical quantiles, không chia các node có T giống nhau chỉ để cân số lượng; duplicate edges bị loại và effective J được ghi rõ.

Mọi interval/count/T/noise spread: [cluster_intervals.csv](output/cluster_intervals.csv). Mọi node assignment: [grid_cluster_assignments.csv](output/grid_cluster_assignments.csv). Empty bins có 0 points và numeric spreads để trống. Sparse = 1–9 grid points là quy ước chẩn đoán, **không phải finite-size/security criterion**.

Equal-width cho worst-bin homogeneity tốt hơn nhưng populations không đều. Equal-frequency cân số node tốt hơn, đổi lại T spread trong một số bins lớn hơn. J = 5: worst-bin T spread/min = 0,07246% và 0,17196%, populations = 84–788 và 512–529, tương ứng equal-width/equal-frequency. Không suy point counts thành thời gian hoặc tín hiệu UAV thu được.

Metric `T_spatial_variance_explained_percent` dùng within-bin node means để tính 100(1 − SSE/SST) của **spatial quantization**. Không thay T trong QKD model và không đo explained variance của SKR/security/key yield. J = 3 giữ 82,38%/83,05%; J = 5 giữ 93,34%/92,28%. Vì thế 3–5 bins capture phần lớn sự biến thiên vốn nhỏ của T, nhưng chưa chứng minh key yield được bảo toàn khi gộp states.

### Trả lời các câu hỏi chọn J

- **20/30 cụm có quá mịn không?** Chưa có căn cứ cần tới chúng chỉ từ clear-sky homogeneity hiện thấy. Equal-width J = 30 có 2 sparse bins; J = 50 có 3 empty và 3 sparse bins. Không khẳng định 20/30 luôn thừa nếu sau này có tolerance/security requirement chặt hơn.
- **3–5 cụm có đủ làm khởi điểm không?** Có, như diagnostic range; so thêm J = 1. J = 5 mô tả khoảng 92–93% spatial T variance. Đây không phải phê duyệt finite-size channel pooling.
- **J nào cho trade-off homogeneity/signal accumulation tốt nhất?** Chưa xác định. Equal-frequency chỉ cân point counts; UAV có thể không ghé nhiều bins hoặc bị cloud block ở đó.

Matched Phase6A trajectories không còn trong worktree và không có trong Git history tại đường dẫn đã biết. Không tái dựng từ chat. Clear-sky metadata không chứa fs/m0/epsilon hoặc actual per-slot visitation/blockage. Các mobility results khác không tự trở thành matched trajectories của lookup này.

Per-cluster valid signals phải tính từ actual path/protocol, chẳng hạn n_j = sum_k m0 z_k 1{q_k thuộc bin j}, không phải grid-point count. Cần thêm:

1. Matched q_k, t_k, dt, stopping time và exact-node/off-grid mapping đã kiểm.
2. Actual z_k và signal accounting, không double-count erasure.
3. fs, valid allocation hoặc m0 có provenance; epsilon và cách phân bổ security budget giữa blocks.
4. Quy tắc parameter estimation, representatives/postselection, raw contributions và aggregation được xem xét về security.
5. So sánh actual signal allocation, accumulated key proxy và sensitivity theo J trên cùng dữ liệu/information policy.

Existing penalty per signal giảm khi n tăng, nên chia nhiều blocks có thể bất lợi. Nhưng chưa giả định n_j = n_total/J hoặc epsilon_j = epsilon/J. **Không có bảng per-cluster finite-size penalty hoặc optimum J giả** trong deliverable này; proxy/công thức hiện có không bị sửa.

## Hình và dữ liệu

| Hình | Nội dung | PDF | PNG600dpi |
|---|---|---|---|
|1|Spatial T_eff, xi_eff, N_out, R_asy; omega-noise unavailable|[PDF](output/figures/fig01_spatial_channel_maps.pdf)|[PNG](output/figures/fig01_spatial_channel_maps.png)|
|2|Radial variation của bốn đại lượng có dữ liệu|[PDF](output/figures/fig02_radial_channel_variation.pdf)|[PNG](output/figures/fig02_radial_channel_variation.png)|
|3|J = 5, 10, 20, 30, cả hai binning policies|[PDF](output/figures/fig03_channel_clusters.pdf)|[PNG](output/figures/fig03_channel_clusters.png)|
|4|Worst-bin variations, population median/min–max, empty/sparse counts|[PDF](output/figures/fig04_intra_cluster_variation.pdf)|[PNG](output/figures/fig04_intra_cluster_variation.png)|

Colorbars dùng actual min/max: màu tương phản không đồng nghĩa variation vật lý lớn. Figure3 dùng normalized bin rank riêng trong mỗi panel, không phải T hay một bin ID chung. Figure4 population band là min–max range, không phải confidence interval.

Các file chính: [2601 positions](output/grid_positions.csv), [statistics](output/parameter_statistics.csv), [clustering comparison](output/clustering_comparison.csv), [histogram](output/transmission_histogram.csv), [percentiles](output/transmission_percentiles.csv), [source archive](output/source_archive/), [output manifest](output/output_manifest.json), [independent review](review.md), [verification](verification.json).

## Thực thi và validation

[commands.md](commands.md) ghi discovery/extraction/run/test/validation và các lỗi ban đầu đã sửa. Runner: [run.py](run.py); tests: [test_diagnostic.py](test_diagnostic.py). Runner từ chối nếu output đã tồn tại. Cosmetic/table refinements chỉ đọc derived CSV của task, không tính lại channel hoặc SKR.

Final focused suite: **11 passed in 2,08 s, 0 failed/errors/skips**. Independent review kiểm tests, hashes, 16 assignments, source identities và ảnh. Full project suite **NOT_RUN**; không suy focused pass thành full repository/security pass. Không import Torch/native quantum DLL.

Current source/config/docs được kiểm lại bằng protected hashes và Git diff trong verification receipt. Chỉ thư mục diagnostic mới được thêm; không sửa original models, parent state/spec/config/results, không commit/push hoặc nâng lifecycle.
