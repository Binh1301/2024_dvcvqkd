# Channel clustering và cumulative finite-size dưới mây động

## Kết quả chính

Đã chạy thí nghiệm độc lập trên **1.000 cloud frames đã lưu**, ba đường đi minh họa và ba loại channel processing. Có **2.304 cấu hình so sánh**, **2.064 native rate evaluations duy nhất**, không có native-group numerical failure. Kết quả đầy đủ nằm trong [output/complete](output/complete/); các file ở output root giữ lại lần xuất đầu gặp lỗi renderer, không phải bộ export cuối.

**Với cutoff minh họa 0,1 dB, clustering không tăng key proxy so với J = 1** trên cả ba đường đi ở cấu hình tín hiệu cơ sở. Khi giữ lại kênh suy hao hơn (cutoff 0,5/1 dB hoặc không operational rejection), một số trường hợp có lợi ích rõ, nhưng J tốt nhất phụ thuộc đường đi, binning, số tín hiệu và phân bổ epsilon. Vì vậy không khuyến nghị một J chung cho paper từ thí nghiệm này.

Phạm vi bắt buộc: historical receiver **0,30 m**, fixed MB source, **illustrative vertical-column loss**. Đây không phải target 0,55 m, ray-traced HAP–UAV LOS, optimizer benchmark mới hoặc composable-security proof.

## 1. Dữ liệu, compatibility và preflight

- Clear-sky: [spatial diagnostic trước](../spatial_channel_20261114/report_vi.md), native51×51nodes, HAP(1000,1000,20000)m/UAV1000m. Aperture0,30m, xi_ch0,0136SNU, xi_det0,005SNU, beta0,95. Native moments lấy từ exacthistorical Phase5E Git snapshot; không dùng current0,55m hoặc các attenuatedSKR cũ tại noise0,0186.
- Fixed source: ensemble`b083ac8400f7e1068ec045f9882bd256cbbfdec50b64d66d8b7f2d84c05eb214`, VA1,358333319784304SNU, nu_raw0,3. C/w, PMF và amplitudes giữ nguyên qua mọi pooled block; không tối ưu/reselect source khi đổi J hoặc attenuation.
- Cloud: `ibrahim_continuous_attenuation_20261112`, CLWC/attenuation/tau có shape[1000,50,50], axes[t,y,x], seed20261111, dt1s, times0..999s, wind(-5,0)m/s, wavelength1550nm. Đã kiểm tau=10^(-A/10) trên dữ liệu lưu; không sinh lại Gaussian field.
- Cloud scope gốc là `ILLUSTRATIVE_UNCALIBRATED`, vertical reference columns tại zenith0. Không có cloud-layer altitude/ray-intersection geometry đủ để xác nhận physical HAP–UAV attenuation. Việc gán reference-column loss cho q là giả định minh họa được khai báo, **không tự gọi là physically matched ray**.
- Binary map0,1dB là classifier minh họa đã lưu, chưa QKD-calibrated. Dùng nó làm base operation rule và sensitivity0,5/1dB/no rejection; không chọn cutoff sau khi xem key để ép clustering có lợi.

Native kernels là các hàm Eq14/homodyne hiện có, được module`src.eq14_cloud_diagnostic.primitives()` cung cấp nguyên trạng. Không gọi `.evaluate()` hardcoded0,0186 của wrapper cũ và không thay bằng currentheterodyne model. Loader tổng cũ đã phát hiện source-hash drift và dừng; fixed payload sau đó được phục hồi **đúng hash lịch sử** từ Git, với PMF/amplitude digests, C/w/VA/ensemble kiểm lại. Không bỏ guard hoặc sửa source file gốc. Source vẫn `INSUFFICIENT_EVIDENCE`, security_valid=false.

Formal preflight tại tâm, edge-radius và corner-radius tái lập I_AB, chi_BE, rawSKR với residual0. Đã kiểm GH64/128 và Holevo80/110 digits trước khi tính group rates. [Preflight](output/preflight.json), [fixed source archive](output/input_archive/), [input manifest cuối](output/complete/input_manifest.json). Probe môi trường hiện tại import Torch thành công; không dùng log Win4551 cũ để tuyên bố môi trường hiện tại bị chặn. Thực thi dùng existing Torch-free numeric wiring, không thay application-control policy.

## 2. Đường đi và thời gian: minh họa, không phải optimizer output

Matched Phase6A optimizer trajectories không có trong current worktree/Git path đã biết. Theo yêu cầu task, dùng ba analytic paths cùngq0(1000,1000):

```text
Stationary: q(t) = (1000,1000).
Horizontal: q(t) = (1000+800 sin(2 pi t/1000),1000).
Circle: q(t) = (1000+400 sin(2 pi t/1000),1400-400 cos(2 pi t/1000)).
```

Max sampled speed dưới6m/s; không đánh giá energy feasibility hoặc gọi chúng là SKR-Greedy/Energy-Aware/DP. Clear moments query tại nearest40m native node; actual q và lookup q lưu riêng, max query offset28,284m. Cloud raster dùngfloor(q/40), upper boundary2000→49; centers20+40i. Đây là spatial sampling proxy, không ray tracing.

Framek lấy tại left boundaryt=k của interval[k,k+1), k0..999. Kframes có durationKseconds, không lấy999s làmdenominator cho1000frames. Nguồn chỉ có một conditional value mỗi1s; đây là coarse oracle channel-tag experiment, **không phải thực thi package-level estimated CSI của papers**.

## 3. A/B/C và loại transmittance

| Scenario | Channel moments | Operational rule |
|---|---|---|
| A | Clear moments | Bỏ qua mây; giữ mọi slot |
| B | Clear moments | Reuse binary0,1dB mask; rejected slots không có eligible key signals |
| C | tau-scaled moments | Giữ positive physicaltau; reject riêng theo cutoff0,1dB; sensitivity0,5/1/no rejection |

Tất cả trường hợp dùng cùng frames, paths, modulation và duration cho một comparison. Original cloudtau luôn dương (full map minimum≈0,02811); crossing một operational cutoff không làm physical channel thành zero transmission. Rejected slots **bị loại khỏi pooled key dataset**, không đưa vào như samplesη=0. Có thể retained nhưng group key bằng0; đó cũng không phải physicalzero.

Không có instantaneousη_clear samples. Mỗi slot có stored conditionalm1=Eη,mh=E√η,M0. NativeT_eff=mh² không được dùng như instantaneous realization. Clustering tag là conditional slot meanη, khác group-effectiveT_f.

Giả định mới duy nhất về coupling: synthetic cloudloss là một externalpassive loss, baselineconditionalfading law không đổi khi biếtA. Đây là **conditional-independence benchmark**, không phải jointweather model đãcalibrate. VớiC:

```text
m1_k = tau_k m1_clear(q_lookup)
mh_k = sqrt(tau_k) mh_clear(q_lookup)
N_base,k = xi_ch m1_k + xi_det M0_k
```

Detector term nằm sau cloudloss nên **không nhân tau thêm lần nữa**. Không tự thêm cloud-induced excess-noise process mà artifact không cung cấp. Giữ nguyên retained-law massdefect~1e-10/M0<1 từsource, không renormalize và không gọi đó là normalizedphysical-law certificate.

## 4. Signal-weighted clustering và native grouped rates

J = 1, 2, 3, 5, 10, 20, 30, 50 là số bins **yêu cầu** cho retained channel tags, không phải equal-area geography. Quy ước [lower,upper), bin cuối đóng phải; không split tied tags. Duplicate quantile edges bị loại và effective/nonempty bins được ghi riêng. Với fs/PE đồng nhất trong mỗi run, equal-frequency slots cũng là signal frequency; không suy grid-point counts thành signal counts.

Ví dụ: Stationary C không rejection, equal-frequency requested J = 20 thực tế chỉ có **6 bins**; equal-width J = 20 có đủ20bins. Stationary C0,1dB/equal-frequency requested J = 50 chỉ còn **1 bin** do quantiles trùng. Đồng hạng ở nhiều requested J có thể do cùng một actual partition, không phải nhiều cách chia block độc lập có cùng chất lượng.

Moment aggregation theo eligible signal weights:

```text
mh_j = sum(w_k mh_k)/sum(w_k); m1_j = sum(w_k m1_k)/sum(w_k)
T_f,j = mh_j²
variance_j = m1_j - T_f,j
N_out,j = variance_j VA + xi_ch m1_j + xi_det mean(M0)_j
xi_f,j = N_out,j / T_f,j.
```

Đây là cách dùng cấu trúc PDF Eq20–21 của [Hosseinidehaj et al.](https://arxiv.org/pdf/2002.03476), giữ noise convention hiện có. Không thay bằng mean(T_eff,k), không average raw SKR để tạo pooled R. Mỗi group rate được tính bằng kernel gốc với fixed source. Native MI dùng Gaussian-effective likelihood tại T_f và N_out, **không phải MI của full pooled fading-mixture likelihood**. Total variance tách thành within-slot floor và between-slot component; coarse mean tags không tách được intrinsic fading trong mỗi slot.

[Ruppert et al.](https://arxiv.org/pdf/2011.04386) nghiên cứu shortpackages vàước lượng channel từrevealedsignals; clustering trênestimatedtags có thể gâybias. Ởđây tags/moments làoracle từsimulation, PE chỉ làbookkeeping, không tạoconfidenceintervals. Xem [literature_notes.md](literature_notes.md) về Eq/symbol/trusted-detector khác nhau; Ruppert journal2019/arXiv2020 được phân biệt.

## 5. Finite-size surrogate và security-budget allocation

Predeclared analyst settings: fs1e5uses/s, PEfraction0,2, dt1s, epsilon_proxy3e-8. Đây là **assumptions minh họa**, không phải physicalmission defaults được tự khôi phục. Signals mỗi slot:

```text
emitted = fs dt
rejected = emitted (1-z)
retained_before_PE = emitted z
PE_disclosed = PE_fraction emitted z
eligible_key = (1-PE_fraction) emitted z.
```

Tổng emitted = retained + rejected; retained = PE + eligible. n_j là tổng số channel uses đủ điều kiện theo slot assignment và signal settings minh họa, không phải occupied grid nodes hoặc detector clicks đã đo. Ngoài PE và operational cutoff, benchmark không mô phỏng thêm detection/sifting losses. Tau làm đổi channel moments/rates, không tự nhân lần nữa vào n của một homodyne use đã giữ lại.

Primary allocation: epsilon_j = (n_j/n_total) epsilon_proxy; secondary: chia đều giữa nonempty clusters. Empty clusters có epsilon0, key0, không tính log(0). Tổng epsilon được kiểm cho từng counterfactual run; không cộng key từ các scenario/strategies thành một actual secret key.

Existing `finite_key` được nạp nguyên văn vàhash-checked từarchive, dùng:

```text
ell_j = max(0,n_j R_j - 7 sqrt(n_j log2(2/epsilon_j)))
ell_total = sum_j ell_j; rate = ell_total/(K dt).
```

Raw signedR vàrawcontribution vẫn lưu kể cảâm. Không clipR trước penalty; `max(0,...)` làexistingproxy. Emptyclusters có0key; mỗi slot chỉ thuộc mộtcluster. `sum_penalty_bits` cộng cáccorrections chưaclip, kể cảclusterkhông ra key; không nhầm nó với netloss sauclipping.

Structuralcomposableformula trong [Hosseinidehaj PDFEq1–2](https://arxiv.org/pdf/2002.03476) gồm n_j[betaI_j−chi_PE,j]−sqrt(n_j)Delta_AEP,j vàhashterm. GM/heterodyne,trusteddetection,PEconfidencebounds,smoothing/hash/correctnessbudgets vàBobdigitizationd khác nativehomodyneMB/untrustednoise. Không gán d=log2(256), không thaythiếuquantitiesbằngproxy vàkhông gọi proxy này làcomposablebound.

## 6. Kết quả định lượng

### Base settings: A/B/C at 0.1 dB operational cutoff

| Path | Scenario | Retained slots | Valid signals | J1 key (bits) | J1 rate (bits/s) | Best requested J (EW / EF) |
|---|---|---:|---:|---:|---:|---|
| Stationary | A | 1000 | 80000000 | 77236.47 | 77.24 | all (tie; smallest1) / all (tie; smallest1) |
| Stationary | B | 749 | 59920000 | 20681.06 | 20.68 | all (tie; smallest1) / all (tie; smallest1) |
| Stationary | C | 749 | 59920000 | 20644.84 | 20.64 | 1 / all (tie; smallest1) |
| Horizontal | A | 1000 | 80000000 | 76440.00 | 76.44 | 1 / 1 |
| Horizontal | B | 865 | 69200000 | 45351.68 | 45.35 | 1 / 1 |
| Horizontal | C | 865 | 69200000 | 45268.46 | 45.27 | 1 / 1 |
| Circle | A | 1000 | 80000000 | 76438.74 | 76.44 | 1 / 1 |
| Circle | B | 618 | 49440000 | 0.00 | 0.00 | all (tie; smallest1) / all (tie; smallest1) |
| Circle | C | 618 | 49440000 | 0.00 | 0.00 | all (tie; smallest1) / all (tie; smallest1) |

### Explicit J comparison (bits), fixed base signal settings

| Path | Scenario / cutoff | Method | J1 | J3 | J5 | J10 | J20 |
|---|---|---|---:|---:|---:|---:|---:|
| Stationary | A/no rejection | EW | 77236.47 | 77236.47 | 77236.47 | 77236.47 | 77236.47 |
| Stationary | A/no rejection | EF | 77236.47 | 77236.47 | 77236.47 | 77236.47 | 77236.47 |
| Stationary | B/0.1dB | EW | 20681.06 | 20681.06 | 20681.06 | 20681.06 | 20681.06 |
| Stationary | B/0.1dB | EF | 20681.06 | 20681.06 | 20681.06 | 20681.06 | 20681.06 |
| Stationary | C/0.1dB | EW | 20644.84 | 20458.86 | 20458.86 | 20458.86 | 20458.86 |
| Stationary | C/0.1dB | EF | 20644.84 | 20644.84 | 20644.84 | 20644.84 | 20644.84 |
| Stationary | C/no rejection | EW | 0.00 | 0.00 | 3726.17 | 18326.34 | 18652.83 |
| Stationary | C/no rejection | EF | 0.00 | 0.00 | 0.00 | 0.00 | 18535.29 |
| Horizontal | A/no rejection | EW | 76440.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Horizontal | A/no rejection | EF | 76440.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Horizontal | B/0.1dB | EW | 45351.68 | 0.00 | 0.00 | 0.00 | 0.00 |
| Horizontal | B/0.1dB | EF | 45351.68 | 0.00 | 0.00 | 0.00 | 0.00 |
| Horizontal | C/0.1dB | EW | 45268.46 | 44884.03 | 44884.03 | 44884.03 | 0.00 |
| Horizontal | C/0.1dB | EF | 45268.46 | 0.00 | 0.00 | 0.00 | 0.00 |
| Horizontal | C/no rejection | EW | 0.00 | 10641.14 | 39184.80 | 44150.04 | 44321.55 |
| Horizontal | C/no rejection | EF | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Circle | A/no rejection | EW | 76438.74 | 0.00 | 0.00 | 0.00 | 0.00 |
| Circle | A/no rejection | EF | 76438.74 | 0.00 | 0.00 | 0.00 | 0.00 |
| Circle | B/0.1dB | EW | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Circle | B/0.1dB | EF | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Circle | C/0.1dB | EW | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Circle | C/0.1dB | EF | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Circle | C/no rejection | EW | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Circle | C/no rejection | EF | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

### Continuous-loss cutoff sensitivity (equal-width, base signals)

| Path | C cutoff | Retained slots | J1 key (bits) | Best J / ties | Best key (bits) | Gain (bits) |
|---|---|---:|---:|---|---:|---:|
| Stationary | 0.1dB | 749 | 20644.84 | 1 | 20644.84 | 0.00 |
| Stationary | 0.5dB | 764 | 18900.33 | 2 | 20734.83 | 1834.50 |
| Stationary | 1.0dB | 790 | 0.00 | 5 | 20405.27 | 20405.27 |
| Stationary | none | 1000 | 0.00 | 20 | 18652.83 | 18652.83 |
| Horizontal | 0.1dB | 865 | 45268.46 | 1 | 45268.46 | 0.00 |
| Horizontal | 0.5dB | 874 | 44090.31 | 2;3 | 45430.14 | 1339.83 |
| Horizontal | 1.0dB | 885 | 32475.63 | 5 | 45327.01 | 12851.38 |
| Horizontal | none | 1000 | 0.00 | 20 | 44321.55 | 44321.55 |
| Circle | 0.1dB | 618 | 0.00 | all (tie; smallest1) | 0.00 | 0.00 |
| Circle | 0.5dB | 628 | 0.00 | all (tie; smallest1) | 0.00 | 0.00 |
| Circle | 1.0dB | 651 | 0.00 | all (tie; smallest1) | 0.00 | 0.00 |
| Circle | none | 1000 | 0.00 | all (tie; smallest1) | 0.00 | 0.00 |

### One-factor sensitivities: Horizontal, C no rejection, equal-width

| Setting | fs (uses/s) | PE fraction | Duration (s) | Valid signals | Epsilon allocation | Best J / ties | Best key (bits) |
|---|---:|---:|---:|---:|---|---|---:|
| base | 100000 | 0.2 | 1000.0 | 80000000 | proportional | 20 | 44321.55 |
| fs_10000 | 10000 | 0.2 | 1000.0 | 8000000 | proportional | all (tie; smallest1) | 0.00 |
| fs_1000000 | 1000000 | 0.2 | 1000.0 | 800000000 | proportional | 10 | 2485088.07 |
| PE_0.1 | 100000 | 0.1 | 1000.0 | 90000000 | proportional | 20 | 69059.60 |
| PE_0.5 | 100000 | 0.5 | 1000.0 | 50000000 | proportional | all (tie; smallest1) | 0.00 |
| K_250 | 100000 | 0.2 | 250.0 | 20000000 | proportional | all (tie; smallest1) | 0.00 |
| K_500 | 100000 | 0.2 | 500.0 | 40000000 | proportional | all (tie; smallest1) | 0.00 |
| epsilon_equal_nonempty | 100000 | 0.2 | 1000.0 | 80000000 | equal_nonempty | 5 | 27172.52 |

Trong cùng path/scenario/cutoff/setting, tổng eligible n **không đổi theo J**. Clustering không tạo thêm signals. Gain nếu có đến từ việc thay đổi pooled fading/noise/R, xử lý riêng các strong/weak blocks, cân đối với penalties lớn hơn và per-block zero clipping. Không quy gain cho tăng total accumulation khi n_total cố định.

Không so gain giữa hai cutoff như một clustering-only ablation: retention và n_total cũng thay đổi. Ví dụ C không rejection/equal-width J20 cho18652,83bits và44321,55bits ở Stationary/Horizontal, vẫn thấp hơn C0,1dB/J1 tương ứng20644,84bits và45268,46bits. C0,5dB/J2 nhỉnh hơn base, nhưng đây là sensitivity của cả operation rule và grouping, chưa phải policy tối ưu được calibrate hay khuyến nghị triển khai.

Ở base0,1 dB, retained loss range hẹp; between-slot variance còn rất nhỏ so với intrinsic floor khoảng6,59e-3. Zoom trong Fig6 không có nghĩa giảm variance lớn. C không rejection giữ range tau rộng hơn; clustering có thể giảm between-slot fading đáng kể và thu key từ strong-channel blocks, nhưng không tạo lại một fading-free ideal channel.

Fs/PE sensitivity giữ nguyên conditional channel, calibration và detector behavior. PE nhỏ hơn chỉ tăng eligible counts trong oracle experiment; **không phải khuyến nghị PE fraction**, vì estimation uncertainty không được tính. K250/500 dùng prefix của cùng frames/paths; không rescale trajectory để tune gain.

## 7. Trả lời bảy câu hỏi

1. **Clear-sky có cần clustering không?** Không thấy lợi ích proxy ở cấu hình cơ sở; J = 1 tối ưu hoặc đồng hạng. Biến thiên không gian nhỏ, trong khi chia block có thể làm mất key.
2. **Binary cloud blockage có tăng key nhờ clustering không?** Không ở cutoff cơ sở 0,1 dB. Erasures làm giảm n nhưng không tạo thêm nhiều channel heterogeneity trong retained clear-sky dataset.
3. **Continuous attenuation có đủ variation không?** Có ở các sensitivity giữ lại nhiều kênh suy hao; không thể suy điều đó cho retained set sau cutoff 0,1 dB. Một attenuation map biến thiên rộng chưa đủ để kết luận clustering có ích sau rejection.
4. **J = 1, 3, 5, 10, 20 khác nhau bao nhiêu?** Các bảng trên và CSV lưu số thực đã tính. J = 1 không thua ở base; C không rejection có trường hợp J = 20 chuyển từ zero sang key dương. Không có quy luật J càng lớn càng tốt.
5. **J nào cho key cao nhất trên mỗi path?** Base C: Stationary và Horizontal chọn J = 1; Circle có nhiều J đồng hạng zero. C không rejection/equal-width: Stationary và Horizontal chọn J = 20; Circle vẫn đồng hạng zero. Fs hoặc epsilon allocation thay đổi có thể làm đổi J tốt nhất. Phải đọc cả all-ties và effective bins, không chỉ requested J.
6. **Lợi ích đến từ đâu?** Với cùng retained dataset, n_total cố định. Lợi ích liên quan giảm between-slot fading/noise và xử lý riêng strong/weak blocks; penalties và small blocks chống lại nó. Chưa có ablation hoặc security proof để tách toàn bộ cơ chế nhân quả trong thực nghiệm.
7. **Những phần nào còn approximate?** Reference-column loss, nearest spatial queries, conditional independence, oracle 1-s tags, retained-law moments, source evidence, Gaussian-effective homodyne DM rates, PE bookkeeping và finite-size proxy. DM proof, actual PE confidence bounds, calibrated ray/cutoff và target 0,55 m chưa được thiết lập.

**Chưa khuyến nghị channel clustering cho paper như một cải thiện security/mission đã chứng minh.** Kết quả cho thấy lợi ích proxy có điều kiện trong sensitivity và không có lợi ích ở base. Cần dữ liệu calibrated, physically matched và DM security validation trước quyết định đó.

## 8. Hình và artifacts

| Figure | Nội dung/điều kiện | PNG | PDF |
|---|---|---|---|
|1|Baillustrativepaths;A(dB),conditionalmeaneta;positive-but-rejectedpoints|[PNG](output/complete/figures/fig01_cloud_channel_time.png)|[PDF](output/complete/figures/fig01_cloud_channel_time.pdf)|
|2|HorizontalC;row1cutoff0,1,row2no-rejection;slotmeanhist vàEW/EFbounds|[PNG](output/complete/figures/fig02_retained_histogram_bins.png)|[PDF](output/complete/figures/fig02_retained_histogram_bins.pdf)|
|3|Horizontal,base,J5equal-width;Tf vàtotal/betweenvariance mỗi cluster|[PNG](output/complete/figures/fig03_cluster_effective_moments.png)|[PDF](output/complete/figures/fig03_cluster_effective_moments.pdf)|
|4|HorizontalC0,1dB,base;eligiblecountsJ3/5/10/20,cảhai binningmethods|[PNG](output/complete/figures/fig04_signals_per_cluster.png)|[PDF](output/complete/figures/fig04_signals_per_cluster.pdf)|
|5|Top:A/B/Cbase,3paths;bottom:Ccutoff sensitivityEW;khôngretune|[PNG](output/complete/figures/fig05_key_yield_vs_J.png)|[PDF](output/complete/figures/fig05_key_yield_vs_J.pdf)|
|6|BaseA/B/C,3paths;weightedwithin-binvariance vàsumproxycorrections/n|[PNG](output/complete/figures/fig06_variance_penalty_tradeoff.png)|[PDF](output/complete/figures/fig06_variance_penalty_tradeoff.pdf)|

Files: [per-slotCSV](output/complete/per_slot_channels.csv), [NPZ](output/complete/per_slot_channels.npz), [all-settings clusterstatistics](output/complete/cluster_statistics.csv), [K-specific assignments](output/complete/cluster_assignments.csv), [allcomparisons](output/complete/finite_size_comparison.csv), [bestJ/allties](output/complete/best_cluster_counts.csv), [config](config.json), [manifest](output/complete/input_manifest.json), [verification](verification.json), [independent review](review.md).

## 9. Execution history và kiểm thử

Numerical stage đầu đã hoàn tất, nhưng renderer lỗi MathText vì sqrt thiếu braces. [Mã đã thực thi](execution_history/initial_run.py) và [lỗi renderer](execution_history/render_error.json) được giữ lại. Independent review yêu cầu thêm audit per-cluster cho mọi sensitivity/horizon, thay vì chỉ base. Đã bổ sung records đầy đủ và K-specific assignments, cùng regression tests RED→GREEN. [resume.py](resume.py) dùng **native cache-only** và dừng khi thiếu state. Bốn CSV numerical gốc tái lập byte-identical; không tính lại2.064native evaluations. Initial compute wall time không được checkpoint trước lỗi nên để null; không dùng thời gian resume làm native benchmark.

Sau đó chỉ chỉnh nonnegative/all-zero axes của Fig5 và tái xuất từ saved CSV; [render revision manifest](output/complete/render_revision_manifest.json) phân biệt các producer/hashes. Kết quả numerical không đổi.

[commands.md](commands.md) ghi entrypoints và validation scope. Final combined scoped suite: **24 passed in3,84s,0failed/errors/skips** (13newcases và11spatial regressions). [Artifact verification](artifact_verification.json) kiểm2.304configurations,24.997cluster rows,422.448assignments,18.000slot rows và450protected files không đổi. Full repository suite **NOT_RUN**; không sửa models/source/config/results cũ, không cloud regeneration, optimizer hoặc commit/push. Frozen-spec mismatch và NOT_READY lifecycle giữ nguyên. Coordinator đã kiểm final render revision sau visual QA của reviewer; numerical CSVs vẫn byte-identical.
