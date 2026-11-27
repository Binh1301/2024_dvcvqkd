# Validation report — dự báo mask mây một bước

**CURRENTLY_VERIFIED_PASS** cho chẩn đoán phần mềm; không phải chứng nhận QKD.

## Cơ chế đã sửa

Với giao điểm tia HAP–UAV p(q), dùng duy nhất mask hiện tại M_k và vận tốc
v=(-5,0) m/s để dự báo: M_pred(p)=M_k((p-v*dt) mod L), dt=1 s.
Lưới50×50 trên2000×2000m có dx=dy=40m; dịch chính xác -5m=-0.125pixel theo x.
Mask được biểu diễn bằng các ô nhị phân tịnh tiến dưới pixel; không làm tròn pixel,
không nội suy nhãn rồi threshold, không tạo Gaussian mới hoặc thay đổi coverage/hình dạng.
Điều kiện periodic giữ nguyên từ CloudSimulator. Trong GIF, các ô mask dự báo
được dịch bằng extent hình học; tile chỉ để hiển thị periodic, không tạo realization.

Tập F vẫn dùng nguyên vận tốc, năng lượng và miền hoạt động. Bốn policy di chuyển
chỉ chọn trong F∩PredictedClear nếu có; nếu không thì fallback toànF. Stationary
chỉ hover. P(v),E=dtP(d/dt),Ebudget240kJ,vmax35m/s,D_ref,E_ref,lambda EDG=1,
lambda0 AEG=1 và quy tắc phá hòa giữ nguyên. Bốn module vật lý/mây byte-identical,
định nghĩa objective/lambda AST-identical với backup. Không MPC hoặc dự báo nhiều bước.
Selector từ chối future snapshot thật hoặc prediction có horizon khác một slot.

## Ba trạng thái và thời gian

- Current candidate: M_k(p(q_candidate)), trước di chuyển.
- Predicted candidate: M_pred(p(q_candidate)), dùng để lọc.
- Actual communication: M_(k+1)(p(q_(k+1))) từ **frame thực đã lưu**, đánh giá sau
  khi đã sinh quỹ đạo. Dự báo không thay thế actual field.

Mỗi hành động kéo dài đúng1s; arrival_slot=decision_slot+1. State0 không cộng
service/energy, sau kết thúc không cộng thêm. Clear-time vẫn là endpoint-slot
proxy như trước, chưa là tích phân truyền thông liên tục hoặc số bit khóa.
CSV candidates có blocked=current, predicted_blocked=forecast; 255 chỉ có nghĩa
ứng viên không khả thi nên không được lấy mẫu. decisions lưu selected/unfiltered
current,predicted và actual arrival riêng. Trajectory actual_blocked là frame thực.

## Kết quả và sự kiện thật

| Mây | Policy | Slot cũ / mới | Actual Clear cũ / mới | Pred Clear → Actual Blocked |
|---|---|---|---|---|
| light | Stationary | 175 / 175 | 175 / 175 | 0 / 175 |
| light | CA-DG | 180 / 180 | 180 / 180 | 0 / 180 |
| light | CA-EG | 257 / 257 | 255 / 256 | 1 / 257 |
| light | CA-EDG | 257 / 257 | 255 / 256 | 1 / 257 |
| light | AEG | 257 / 257 | 255 / 256 | 1 / 257 |
| medium | Stationary | 175 / 175 | 93 / 93 | 3 / 94 |
| medium | CA-DG | 184 / 183 | 137 / 127 | 14 / 141 |
| medium | CA-EG | 256 / 256 | 218 / 205 | 33 / 238 |
| medium | CA-EDG | 256 / 256 | 218 / 205 | 33 / 238 |
| medium | AEG | 256 / 256 | 219 / 205 | 33 / 238 |
| heavy | Stationary | 175 / 175 | 14 / 14 | 2 / 14 |
| heavy | CA-DG | 181 / 181 | 7 / 7 | 2 / 9 |
| heavy | CA-EG | 256 / 256 | 10 / 9 | 7 / 16 |
| heavy | CA-EDG | 256 / 256 | 10 / 9 | 7 / 16 |
| heavy | AEG | 256 / 256 | 10 / 9 | 7 / 16 |

Có 15 lần loại best-current-Clear vì dự báo đến nơi Blocked và chọn
PredictedClear khác. Lưu data/anticipatory_avoidance_events.csv. Trong realization
này có 0 sự kiện thuộc loại toàn82hiện tạiClear rồi đổi lựa chọn;
không dựng thêm mây để tạo cảnh đó. Test kiểm soát riêng với82/82Clear đã xác nhận
selector chuyển từ distance-best dự báoBlocked sang ứng viênPredictedClear.
GIF quay chậm dùng sự kiện thật trong Cloud-Medium tại slot211, không phải fixture.

Dự báo dịch chuyển không dự báo innovation Gaussian hoặc deformation thực tế.
Do đó có false-Clear và kết quả một số kịch bản giảm; không điều chỉnh trường mây
để làm đẹp kết quả, không khẳng định dự báo một bước luôn tốt hơn current-only.
Giả định biết mask hiện tại chính xác; chưa mô phỏng lỗi/độ trễ đo đạc.

## Bằng chứng kiểm thử

- 108 scoped tests PASS, giữ94test cũ và thêm14test dự báo: vận tốc/dấu dịch chuyển,
  subpixel/ray projection, bảo toàn coverage/shape bằng lưới kiểm tra5m, periodic,
  clear-first/fallback,Stationary,vận tốc/năng lượng,actual recheck,cùng realization,
  deterministic replay và future-frame/horizon rejection.
- 3376 actions/3391 decisions/278062 candidates
  kiểm tra độc lập; zero PredictedClear-first violations; energy error tối đa
  1.444e-11 J. Final-source replay khớp toàn bộ quỹ đạo,
  năng lượng,predicted labels và selected IDs.
- 1286 tệp kết quả cũ giữ nguyên SHA256. Primary cloud
  SHA256 5614af01e04ec742b556b78904da7b583e0e5b480b6f488b88670c391cf70a0b; không thay Gaussian/CLWC/masks hoặc sinh seed mới.
- 12GIF duy nhất, tổng 2381 frame được giải mã,
  kiểm tra timing và36sample PNG/GIF. Main trajectory:258frame cho t=0..257s,
  một frame mỗi slot; closeup14frame,2FPS; cloud101frame cho0..1000s. Không t=0-only.

Full repository suite NOT_RUN; finite-size key/full-channel/PE NOT_RUN. Frozen hash
discrepancy và toàn bộ security/lifecycle blockers giữ nguyên; không training,
held-out/final-test/publication evaluation hoặc official baseline/threshold approval.
