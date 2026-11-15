# Phase 1 — Phân tích khoảng transmittance và thiết kế phân cụm

## Kết quả và phạm vi

**Đã hoàn thành phân tích proxy mô hình; chưa thực hiện ước lượng transmittance từ phép đo.** Không tìm thấy mẫu Alice–Bob ghép cặp hoặc chuỗi hiện thực transmittance tức thời phù hợp cấu hình. Nguồn tốt nhất hiện có là các moment có điều kiện đã lưu cho receiver lịch sử 0,30 m, cùng suy hao mây và ba đường đi minh họa.

Bộ kết quả gồm 9.000 bản ghi thô, 156 cấu hình phân cụm và 136.032 phép gán bản ghi vào cụm. Mỗi đường đi có 1.000 khoảng thời gian, được xét lại trong ba kịch bản A/B/C; không coi chúng là 9.000 gói đo độc lập. Lưới 2.601 nút là kiểm kê không gian riêng, không phải tín hiệu đã truyền.

**Khuyến nghị J=1 làm mốc đối chiếu.** Chưa đủ căn cứ chốt số cụm cho phép đo vì thiếu độ ổn định quang học trong gói và sai số bộ ước lượng. J=3/J=5 là thiết kế dự kiến để phân tích độ nhạy, không phải nghiệm tối ưu finite-size. Không đọc bảng key yield hoặc best-J trước đây để chọn J.

## 1. Kiểm kê nguồn dữ liệu

| Quantity/data | Trạng thái | Cách dùng |
|---|---|---|
| Instantaneous/sub-channel eta_i đúng setup | Không có | Không tự gán bằng T_eff |
| Paired Alice–Bob quadratures / T_hat_i | Không có | Estimator và uncertainty chưa triển khai |
| E[eta], E[sqrt(eta)], M0 theo vị trí | Có | Stored retained-law moments, không normalize lại |
| T_eff(q)=E[sqrt(eta)]² | Có | Effective-channel proxy, không phải realization |
| Cloud A(dB), tau=10^(-A/10) | Có,1000frames | Cloud factor không phải total optical eta |
| Cloud-attenuated conditional moments | Có từ cumulative diagnostic | Dùng như mô hình external-loss minh họa |
| Optimizer trajectories đúng setup | Không có ở worktree/path lịch sử đã biết | Dùng ba đường minh họa đã lưu, không giả làm DP/Greedy |

Tái sử dụng [cumulative diagnostic](../cumulative_clustering_20261114/report_vi.md) và [spatial diagnostic](../spatial_channel_20261114/report_vi.md): CSV/NPZ `per_slot_channels`, moment nguồn và metadata đã lưu. Không chạy lại producer QKD, bộ sinh mây hoặc bộ tối ưu UAV.

Cấu hình: receiver 0,30 m, HAP 20 km, UAV 1 km, channel noise 0,0136 SNU, detector noise 0,005 SNU, nguồn MB cố định kế thừa. **Không áp dụng cho target receiver 0,55 m.** Các cột mây thẳng đứng là mô hình tham chiếu chưa hiệu chuẩn, không phải truy vết tia HAP–UAV đã xác nhận. Giữ nguyên nhãn source evidence/security và paper readiness.

Các nguồn khác đã kiểm nhưng không dùng được:

- `verified_ensembles.npz` chứa xác suất/biên độ nguồn phát, không có mẫu Bob ghép cặp.
- `hap_uav_fso_pdf_diagnostic/samples.npz` có 10.000 mẫu nhưng khẩu độ, chùm tia và moment khác setup 0,30 m.
- Sampler chuẩn hóa trên các trạng thái active không trùng luật retained gốc có phần khối lượng thiếu khoảng 1e-10, và không có quá trình thời gian quang học đã hiệu chuẩn. Không tự sinh mẫu sub-slot bằng luật khác.

[data_availability.json](data_availability.json) ghi chi tiết nguồn phù hợp, normalization và trường thiếu. Moment có sẵn không đồng nghĩa mô hình vật lý/bảo mật được chứng nhận.

## 2. Thời gian gói và bộ ước lượng

Bước 1 s của UAV/mây **chưa phải độ dài gói quang học gần tĩnh được xác minh**. Tương quan AR(1) của mây là 300 s; 40 m / (5 m/s) = 8 s chỉ là thời gian trôi qua một ô. Không dùng hai đại lượng này làm coherence time của scintillation/pointing/transmittance. Thiếu động lực học dưới 1 s phù hợp nên giữ nguyên độ phân giải thô.

Mỗi bản ghi đại diện [k,k+1), k=0,…,999, tổng thời gian 1.000 s. CSV lưu ID, thời gian đầu/cuối, vị trí thực và vị trí lookup, khoảng cách/zenith, mây, rejection và số tín hiệu. Các trường `eta_instantaneous`, `T_hat`, `estimation_sd` để trống.

[Ruppert, §3.1–3.3](https://arxiv.org/pdf/2011.04386) cần gói đủ ngắn để transmittance gần cố định; hình minh họa ba cụm không quy định J=3 phổ quát. Phân cụm theo T ước lượng có thể gây selection bias. Bản arXiv 2020 tương ứng bài journal 2019.

Normalization nguồn là X_A=2Re(alpha), Var(X_A)=V_A≈1,35833 SNU; tổng phương sai covariance V=1+V_A≈2,35833. Không thay modulation variance bằng tổng V trong ước lượng gain. Thiếu mẫu Bob và hiệu chuẩn gain/SNU nên chưa triển khai estimator; công thức bất định Gaussian cũng chưa được chứng minh phù hợp MB rời rạc. Spread của proxy không phải sai số đo.

## 3. Đại lượng, tập con và số tín hiệu

Đại lượng phân cụm chính `T_eff_slot_proxy` là bình phương moment biên độ có điều kiện đã lưu. `mean_eta_slot_proxy` và hệ số truyền qua mây được thống kê riêng; không gọi chúng là eta_i hoặc T_hat.

- **A/static:** 51×51 nút, bước 40 m; khác lưới mây 50×50 ô. Số gói/tín hiệu là N/A.
- **A/trajectory:** proxy trời quang trên ba đường minh họa đã lưu, không phải nghiệm DP/Greedy.
- **B:** báo riêng accepted/rejected; bản ghi bị loại giữ proxy trời quang nền, không biến thành quan sát truyền qua bằng 0.
- **C:** giữ đầy đủ all-modeled, accepted và rejected. Cutoff 0,1 dB là quy tắc minh họa kế thừa, không phải ngưỡng mây đục hoặc ngưỡng QKD đã hiệu chuẩn.

Trọng số gồm: mỗi bản ghi bằng 1, số offered uses, hoặc số `eligible_key_signals`. Với C/all, trọng số eligible bằng 0 ở rejected tạo phân bố **có điều kiện theo key eligibility**. Thống kê không trọng số/theo offered và tập rejected vẫn giữ toàn bộ đuôi suy hao. Tổng trọng số bằng 0 được báo UNDEFINED, không điền T=0.

Kế thừa giả định minh họa 100.000 offered uses/interval, PE fraction 0,2: mỗi khoảng accepted có 20.000 PE và 80.000 eligible uses. Đây không phải xung/detector clicks đo được hoặc tham số nhiệm vụ mới được phê duyệt. Không tự thêm hao hụt detection/sifting. Bảo toàn offered = PE + eligible + rejected trong các bảng.

Không có proxy bằng 0; **không thể từ đó loại trừ eta_i=0 tức thời**. Luật trời quang có atom 0 do AoA, được ghi xác suất riêng nhưng thiếu hiện thực để đếm actual events. Erasure vận hành và physical zero được phân biệt.

## 4. Khoảng transmittance và phân bố

Các số dưới đây là proxy, không phải khoảng thực đo. Bảng dùng trọng số đều; số tín hiệu là giả định kế thừa.

| Source / path | Case / subset | Tmin | Tmax | Mean | Median | SD | CV | Coarse records | Eligible signals (assumed) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Static51x51nodes | A inventory | 0.22264575005 | 0.22346671314 | 0.223181609617 | 0.223196815898 | 0.000180021692838 | 0.000806615263448 | N/A (2601 nodes) | N/A |
| Stationary | A/all_modeled | 0.22346671314 | 0.22346671314 | 0.22346671314 | 0.22346671314 | 0 | 0 | 1000 | 80000000 |
| Stationary | B/accepted | 0.22346671314 | 0.22346671314 | 0.22346671314 | 0.22346671314 | 0 | 0 | 749 | 59920000 |
| Stationary | B/rejected | 0.22346671314 | 0.22346671314 | 0.22346671314 | 0.22346671314 | 0 | 0 | 251 | 0 |
| Stationary | C/all_modeled | 0.0304021864572 | 0.22346671314 | 0.196842574976 | 0.22346671314 | 0.0523258120712 | 0.265825683684 | 1000 | 59920000 |
| Stationary | C/accepted | 0.221081789717 | 0.22346671314 | 0.223463528996 | 0.22346671314 | 8.70850128366e-05 | 0.000389705708254 | 749 | 59920000 |
| Stationary | C/rejected | 0.0304021864572 | 0.216405051558 | 0.117403951227 | 0.11528536526 | 0.049830508679 | 0.424436385302 | 251 | 0 |
| Horizontal | A/all_modeled | 0.223203391524 | 0.22346671314 | 0.223334595256 | 0.223337613203 | 9.36419781016e-05 | 0.000419290070105 | 1000 | 80000000 |
| Horizontal | B/accepted | 0.223203391524 | 0.22346671314 | 0.223333778776 | 0.223337613203 | 9.51398817422e-05 | 0.000425998620825 | 865 | 69200000 |
| Horizontal | B/rejected | 0.223229039919 | 0.223466054113 | 0.223339826774 | 0.223318523493 | 8.3218460556e-05 | 0.000372609138987 | 135 | 0 |
| Horizontal | C/all_modeled | 0.0316055661791 | 0.22346671314 | 0.208722126354 | 0.223298120617 | 0.0408145583126 | 0.195544952639 | 1000 | 69200000 |
| Horizontal | C/accepted | 0.220437652314 | 0.22346671314 | 0.223327489649 | 0.223337613203 | 0.000159613175936 | 0.000714704563182 | 865 | 69200000 |
| Horizontal | C/rejected | 0.0316055661791 | 0.217075581235 | 0.115139613387 | 0.107002344519 | 0.0470617823411 | 0.408736671566 | 135 | 0 |
| Circle | A/all_modeled | 0.223197473444 | 0.22346671314 | 0.22333438457 | 0.223334979959 | 9.36040783504e-05 | 0.000419120766069 | 1000 | 80000000 |
| Circle | B/accepted | 0.223197473444 | 0.22346671314 | 0.223331080166 | 0.223347488385 | 9.83417846903e-05 | 0.000440340791873 | 618 | 49440000 |
| Circle | B/rejected | 0.223200761231 | 0.223466054113 | 0.223339730437 | 0.223321156376 | 8.51133320757e-05 | 0.000381093556033 | 382 | 0 |
| Circle | C/all_modeled | 0.0109487171145 | 0.22346671314 | 0.170081779594 | 0.223218516836 | 0.0754327006927 | 0.443508416203 | 1000 | 49440000 |
| Circle | C/accepted | 0.219244293042 | 0.22346671314 | 0.223322903385 | 0.223347488385 | 0.000196300145942 | 0.00087899692762 | 618 | 49440000 |
| Circle | C/rejected | 0.0109487171145 | 0.216363802581 | 0.0839482337754 | 0.0645268325402 | 0.0537646058198 | 0.64044951754 | 382 | 0 |

[transmittance_statistics.csv](transmittance_statistics.csv) chứa thêm P1/P5/P25/P50/P75/P95/P99, mean, median, population SD, CV, Tmax−Tmin, 100(Tmax−Tmin)/Tmax và các phiên bản có trọng số. Quantile dùng nghịch đảo CDF thực nghiệm có trọng số, giữ nguyên giá trị trùng nhau. SD không phải bất định đo.

Các đại lượng khác được giữ riêng:

| Path | C all mean-eta proxy range | C all physical cloud-factor range |
|---|---|---|
| Stationary | 0.0312992389684 .. 0.230060363122 | 0.13604794213 .. 1 |
| Horizontal | 0.0325381183104 .. 0.230060363122 | 0.141434661873 .. 1 |
| Circle | 0.0112715639467 .. 0.230060363122 | 0.0490410857781 .. 1 |

Không cắt đuôi hoặc xóa outlier. Whisker boxplot P5–P95 chỉ là quy ước hiển thị; điểm ngoài vẫn được vẽ và lưu. CDF có đuôi 0/1 và bước nhảy cho phân bố hằng; các đường trùng nhau có thể do phân bố hằng hoặc biến thiên rất nhỏ trên thang hiển thị.

## 5. Ranh giới và chất lượng phân cụm

EW chia đều khoảng quan sát của từng tập con, bin cuối chứa Tmax. EF dùng quantile theo eligible uses cho accepted, offered uses cho all-modeled. Không chia các quan sát giống nhau để ép cân số lượng. Nếu quantile nội bộ bằng Tmax, giữ bin điểm cuối [Tmax,Tmax]; dữ liệu hoàn toàn hằng chỉ có một bin.

Ví dụ Stationary C, EF J=3 cho hai nhóm thực tế: 252 bản ghi dưới Tmax và 748 tại Tmax. Tập accepted có 1 dưới Tmax và 748 tại Tmax. Số bin hiệu dụng có thể nhỏ hơn J yêu cầu.

Radial dùng ba vùng bán kính toàn miền quanh hình chiếu HAP, với mốc 0; 471,404520791; 942,809041582; 1.414,213562373 m. Không phải equal-area hoặc T bins. Đường minh họa chỉ tới bán kính khoảng 800 m nên vùng ngoài trống; không dùng nút tĩnh để lấp.

### EW J=3 — kiểm kê nút tĩnh

| Bin | Interval | Native nodes | Packages/signals |
|---|---|---:|---|
| 1 | [0.22264575005030587, 0.22291940441347738) | 228 | N/A |
| 2 | [0.22291940441347738, 0.22319305877664886) | 1068 | N/A |
| 3 | [0.22319305877664886, 0.22346671313982036] | 1305 | N/A |

### Horizontal C all-modeled — EW J=3

| Bin | Exact proxy interval | Coarse records | Eligible signals (assumed) |
|---|---|---:|---:|
| 1 | [0.03160556617914498, 0.09555928183270344) | 49 | 0 |
| 2 | [0.09555928183270344, 0.1595129974862619) | 56 | 0 |
| 3 | [0.1595129974862619, 0.22346671313982036] | 895 | 69200000 |

Các bin thấp vẫn có bản ghi nhưng không có eligible uses theo quy tắc loại hiện hành. Đây không tự trở thành một protocol giữ tất cả bản ghi.

### Horizontal C accepted — EW J=3

| Bin | Exact proxy interval | Coarse records | Eligible signals (assumed) |
|---|---|---:|---:|
| 1 | [0.22043765231443468, 0.22144733925622992) | 2 | 160000 |
| 2 | [0.22144733925622992, 0.22245702619802513) | 0 | 0 |
| 3 | [0.22245702619802513, 0.22346671313982036] | 863 | 69040000 |

### Horizontal C accepted — EF J=3

| Bin | Exact proxy interval | Coarse records | Eligible signals (assumed) |
|---|---|---:|---:|
| 1 | [0.22043765231443468, 0.22325337809315984) | 238 | 19040000 |
| 2 | [0.22325337809315984, 0.22340082844101836) | 317 | 25360000 |
| 3 | [0.22340082844101836, 0.22346671313982036] | 310 | 24800000 |

### So sánh các phương án trên Horizontal C accepted

| Method | J | Effective / nonempty | Tmin | Tmax | Min. signals/bin | Max. within-bin proxy variation (%) | Empty | Assessment |
|---|---:|---|---:|---:|---:|---:|---:|---|
| equal_width | 1 | 1 / 1 | 0.220437652314 | 0.22346671314 | 69200000 | 1.35548636431 | 0 | No measurement uncertainty; provisional |
| equal_width | 2 | 2 / 2 | 0.220437652314 | 0.22346671314 | 160000 | 0.214752840485 | 0 | No measurement uncertainty; provisional |
| equal_width | 3 | 3 / 2 | 0.220437652314 | 0.22346671314 | 0 | 0.214752840485 | 1 | No measurement uncertainty; provisional |
| equal_width | 5 | 5 / 2 | 0.220437652314 | 0.22346671314 | 0 | 0.214752840485 | 3 | No measurement uncertainty; provisional |
| equal_width | 10 | 10 / 3 | 0.220437652314 | 0.22346671314 | 0 | 0.117834827247 | 7 | No measurement uncertainty; provisional |
| equal_width | 20 | 20 / 4 | 0.220437652314 | 0.22346671314 | 0 | 0.0663139688736 | 16 | No measurement uncertainty; provisional |
| equal_frequency | 1 | 1 / 1 | 0.220437652314 | 0.22346671314 | 69200000 | 1.35548636431 | 0 | No measurement uncertainty; provisional |
| equal_frequency | 2 | 2 / 2 | 0.220437652314 | 0.22346671314 | 32800000 | 1.29002786411 | 0 | No measurement uncertainty; provisional |
| equal_frequency | 3 | 3 / 3 | 0.220437652314 | 0.22346671314 | 19040000 | 1.25045899312 | 0 | No measurement uncertainty; provisional |
| equal_frequency | 5 | 5 / 5 | 0.220437652314 | 0.22346671314 | 11520000 | 1.23911164213 | 0 | No measurement uncertainty; provisional |
| equal_frequency | 10 | 10 / 10 | 0.220437652314 | 0.22346671314 | 160000 | 0.214752840485 | 0 | No measurement uncertainty; provisional |
| equal_frequency | 20 | 17 / 17 | 0.220437652314 | 0.22346671314 | 160000 | 0.214752840485 | 0 | No measurement uncertainty; provisional |
| radial | 3 | 3 / 2 | 0.220437652314 | 0.22346671314 | 0 | 1.31359359994 | 1 | Spatial grouping; outer zone unvisited |

Spread/SD là của tag proxy. Chất lượng moment được mô tả thêm bằng đại lượng suy ra Var(sqrt(eta)), gồm phần nội tại và phần giữa các bản ghi; không thay bằng Var(sqrt(mean eta)) hoặc phương sai estimator. Giữ nguyên giới hạn khối lượng retained gốc. [cluster_boundaries.csv](cluster_boundaries.csv) ghi số tín hiệu, tỷ trọng và mô tả moment; uncertainty/coverage của eta thật là N/A. Chưa tính/xuất effective transmittance, excess noise hoặc key cấp cụm.

### Khuyến nghị

**J=1** trên Horizontal C accepted làm mốc ban đầu: **[0.22043765231443468, 0.22346671313982036]**. Không khẳng định kênh đồng nhất hoặc J=1 tối ưu bảo mật/finite-size.

EW J=3 có 2/0/863 bản ghi, không tạo ba nhóm được lấp tốt. EF J=3 có 238/317/310 và cân số tín hiệu hơn, nhưng thiếu sai số estimator để xác nhận các ranh giới gần nhau phân biệt được. Vì vậy `validated_multicluster_J=null`.

Giữ EW/EF J=3 làm thiết kế dự kiến; **EF J=5** là phương án chi tiết hơn, EW J=5 làm đối chứng độ nhạy. [recommendation.json](recommendation.json) lưu ranh giới chính xác. Cụm ít hơn tích lũy nhiều tín hiệu; cụm nhiều hơn có thể giảm dao động nhưng chia nhỏ mẫu ước lượng. Chưa tính finite-size nên không kết luận key yield tốt nhất. Cờ sparse dưới 10 bản ghi chỉ mô tả, không chứng nhận đủ mẫu bảo mật.

## 6. Khoảng cách, mây và phân cụm bán kính

[distance_diagnostic.csv](distance_diagnostic.csv) kiểm đẳng thức suy hao thụ động:

```text
-10 log10(T_eff_cloud) = -10 log10(T_eff_clear) + A_cloud(dB).
```

Stationary có khoảng cách 19 km không đổi nhưng proxy dưới mây biến thiên khoảng 0,0304–0,22347. Horizontal/Circle chỉ thay đổi khoảng cách khoảng 16,835 m; biên độ suy hao hiệu dụng trời quang khoảng 0,00512/0,00524 dB, so với suy hao mây 8,494/13,094 dB. **Trong mô hình minh họa này, mây chi phối biến thiên.** Đây chưa phải kiểm chứng nhân quả cho liên kết khí quyển thực.

Phân cụm bán kính không theo được mây thay đổi theo thời gian ở cùng vị trí. Không giả định nó tương đương phân cụm T; các bảng ghi phân bố thực gặp theo vùng và vùng ngoài trống.

## 7. Trả lời Q1–Q7

1. **Tmin/Tmax vật lý hoặc ước lượng?** Chưa xác định từ phép đo/hiện thực phù hợp. Khoảng proxy được tách theo đại lượng, đường đi và tập con; không áp dụng cho target 0,55 m.
2. **Trời quang và mây động khác nhau?** Biến thiên trời quang nhỏ; mây tạo đuôi suy hao rộng. Acceptance làm khoảng retained hẹp lại nên phải báo cả all và accepted.
3. **Ranh giới J=3 chính xác?** Các bảng trên và CSV/JSON lưu độ chính xác round-trip binary64, không sao chép các mốc hình minh họa trong tài liệu.
4. **Số gói/tín hiệu?** Đã xuất số bản ghi thô và tín hiệu mô phỏng kế thừa, chưa có gói đo thực. Số đếm và phép gán bảo toàn; nút tĩnh không có số tín hiệu.
5. **J=3 có được biện minh?** Chưa xác nhận cho phép đo: EW có bin trống/thưa; EF cân số đếm hơn nhưng thiếu uncertainty/coherence.
6. **Nhóm bán kính có tương tự?** Không thể giả định dưới mây động; cùng bán kính vẫn có biến thiên theo thời gian rộng.
7. **Cần gì cho phương pháp Ruppert thực?** Mẫu Alice/Bob ghép cặp đã hiệu chuẩn, timestamps/basis/ID mẫu công khai; gain/SNU/vacuum/phương sai nguồn; coherence hoặc mô hình quang học sub-slot đúng setup; kiểm chứng độ dài gói; uncertainty và selection bias phù hợp MB. Liên kết thực còn cần hình học tia mây/cutoff đã hiệu chuẩn.

## 8. Hình, kiểm chứng và ranh giới dừng

| Figure | Quantity/scope | PNG | PDF |
|---|---|---|---|
|1|Time evolution củaeffectiveproxy,cloudloss vàrejection;khônginstantaneouseta|[PNG](figures/fig01_transmittance_time.png)|[PDF](figures/fig01_transmittance_time.pdf)|
|2|Coarse-record histogram vàassumedoffered/PE/eligible/rejecteduses|[PNG](figures/fig02_histogram_packages_signals.png)|[PDF](figures/fig02_histogram_packages_signals.pdf)|
|3|Coarse-record / eligible-weighted empirical CDF|[PNG](figures/fig03_empirical_CDF.png)|[PDF](figures/fig03_empirical_CDF.pdf)|
|4|Effective proxy versus link distance; color: cloud loss|[PNG](figures/fig04_transmittance_link_distance.png)|[PDF](figures/fig04_transmittance_link_distance.pdf)|
|5|Clear/all/accepted/rejected proxy distributions|[PNG](figures/fig05_clear_cloud_distributions.png)|[PDF](figures/fig05_clear_cloud_distributions.pdf)|

Có 5 cặp PNG 600 dpi/PDF, nhãn bằng tiếng Anh. Mã: [run.py](run.py), [plots.py](plots.py), [test_design.py](test_design.py), [config.json](config.json); nguồn/hash: [input_manifest.json](input_manifest.json). [commands.md](commands.md) ghi lệnh kiểm tra và tái lập vào thư mục mới.

Kiểm thử tập trung: **13 passed, 0 failed/errors/skipped**, lần cuối 4,14 s; [tests.xml](tests.xml) ghi chi tiết. [artifact_verification.json](artifact_verification.json) xác nhận 17 hash đầu vào, 510 file cũ không đổi, 9.000 bản ghi, 191 dòng thống kê, 156 cấu hình, 812 dòng ranh giới và 136.032 phép gán. [review.md](review.md) là review độc lập mã/dữ liệu, không phê duyệt báo cáo cuối hoặc bảo mật.

[verification.json](verification.json) ghi bàn giao; [output_manifest.json](output_manifest.json) niêm phong SHA-256. Niêm phong loại chính manifest/verification để tránh hash vòng và bỏ cache Python/pytest. Báo cáo đã được kiểm UTF-8; lỗi ASCII trên đường pipe PowerShell được sửa trước bàn giao, không ảnh hưởng dữ liệu số/hình.

**Dừng đúng Phase 1:** không tính effective channel/noise/SKR/Holevo/key cấp cụm, không tối ưu finite-size, không sinh lại mây/quỹ đạo hoặc chạy paper-mode. Giữ nguyên physics/security code, rotor, paper.yaml và dữ liệu lịch sử; không commit/push. Full repository suite chưa chạy. Coherence và sai số đo chưa được xác nhận; không nâng publication readiness.

Parent project vẫn NOT_READY_FOR_PUBLICATION_SCALE_RUNS. Hash frozen spec hiện tại khác expected lịch sử trong AGENTS; khác biệt có sẵn được ghi trong verification, không sửa/khôi phục spec và không thực hiện công việc nhạy cảm mô hình hoặc publication bị chặn.
