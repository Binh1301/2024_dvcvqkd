# Chuyển benchmark HAP–UAV sang PC Windows

## Chuẩn bị và cài đặt

Dùng Git, Windows PowerShell và [CPython 3.12.10 x64](https://www.python.org/downloads/release/python-31210/).
Phiên bản này nằm trong preflight đã khóa của panel CPU. Chọn thư mục clone
ngắn vì wheel PyTorch chứa đường dẫn lồng sâu. Bản clone thưa chỉ lấy thư mục
benchmark trên nhánh công khai. Không cài hoặc chạy mã trong dự án lịch sử.

Giữ cả thư mục chuyển máy trên USB riêng. Hai tệp bắt buộc là
uav_benchmark_training_snapshot.zip và SHA256SUMS.txt. So mã băm ZIP với
mã do người tạo cung cấp qua kênh tin cậy. Tệp checksum đi cùng ZIP giúp phát hiện lỗi sao chép. Nếu cả hai tệp bị thay
thế, hãy dùng mã băm nhận qua kênh độc lập để xác minh nguồn. Chỉ nạp dữ liệu pickle
và wheel của chính bạn. Đổi D:\UAV thành vị trí USB thực tế.

~~~powershell
$pc = Join-Path $HOME 'UAVpc'
git clone --filter=blob:none --sparse --single-branch --branch migration/pc-training https://github.com/Binh1301/2024_dvcvqkd.git $pc
if ($LASTEXITCODE) { throw 'Clone failed' }
Set-Location $pc
git sparse-checkout set hap-uav-planning-benchmark
git rev-parse HEAD
Set-Location .\hap-uav-planning-benchmark
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
$zip = 'D:\UAV\uav_benchmark_training_snapshot.zip'
Get-FileHash -Algorithm SHA256 -LiteralPath $zip
.\restore_snapshot.ps1 -Snapshot $zip
.\setup_pc.ps1 -Device cpu
.\.venv\Scripts\python.exe -B -X utf8 check_environment.py --integrity --smoke
.\resume_training.ps1 -Study all -Device cpu -DryRun
~~~

Nếu cần, thêm -PythonExe với đường dẫn python.exe 3.12.10 cho hai script đầu.
Restore dùng thư mục staging, kiểm tra SHA-256, từ chối đường dẫn thoát khỏi
thư mục và từ chối ghi đè. Chạy restore và setup một lần trước khi tiếp tục.
Tùy chọn --integrity kiểm tra bản sao nguyên trạng. Sau khi có thêm tiến độ,
dùng -DryRun để kiểm tra trạng thái hiện hành. Để kiểm tra CPU sâu hơn trên
bản sao ban đầu, lệnh sau chạy trong thư mục tạm. Nó khôi phục mốc 79.000,
đối chiếu 488 bước với mốc 79.488 rồi kiểm tra nạp lại. Một PC khác có thể
cho sai khác số học. Giữ nguyên bản sao nếu phép đối chiếu thất bại.

~~~powershell
.\.venv\Scripts\python.exe -B -X utf8 check_environment.py --device cpu --reference
~~~

## PyTorch và CUDA

Chọn một cấu hình setup trước khi chạy tiếp. CPU dùng wheel Windows ngoại
tuyến đi kèm. Tùy chọn auto thử CUDA khi tìm thấy nvidia-smi rồi kiểm tra cấp
phát tensor. Nếu không khả dụng, auto dùng CPU. Tùy chọn cuda báo lỗi khi
không sử dụng được GPU. Hai lựa chọn CUDA cần Internet và driver tương thích.
Đối chiếu [hướng dẫn PyTorch](https://pytorch.org/get-started/locally/) và
chọn cu130 hoặc cu132 cho phiên bản 2.13.0 đã ghim. Chạy một trong hai lệnh
setup dưới đây thay cho dòng setup CPU ở trên.

~~~powershell
nvidia-smi
.\setup_pc.ps1 -Device auto -CudaIndex cu130
# Hoac yeu cau CUDA bat buoc
.\setup_pc.ps1 -Device cuda -CudaIndex cu130
.\.venv\Scripts\python.exe -B -c "import torch; print(torch.__version__,torch.version.cuda,torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
.\resume_training.ps1 -Study extended -Device auto -DryRun
~~~

Thiết bị khi resume chỉ chọn backend có sẵn trong venv. Cài bản CPU rồi chọn
auto sẽ tiếp tục trên CPU. Trong huấn luyện, pc_device.py chuyển mạng của
A2C, DQN, PPO, D3QN, SAC và RankNet sang GPU, gồm cả các mạng đích và critic
tương ứng. Khởi tạo giữ RNG CPU. Đầu ra quay lại CPU với đồ thị gradient còn
nguyên. Các phép chọn hành động, dữ liệu replay, chuẩn hóa, tính loss, nhiệt độ
SAC, môi trường, thời tiết, vật lý, CV-QKD và các planner chạy CPU. Suy luận
để đánh giá và đo thời gian vẫn chạy CPU. Chi phí truyền dữ liệu có thể lấn át
lợi ích GPU. Không đổi batch, seed, learning rate, lịch tính hay ngân sách.
Thiết bị được ghi ở private/launches. Không bảo đảm khớp từng bit khi đổi máy,
driver hoặc backend. Checkpoint gốc lưu RNG Torch CPU và NumPy/Python. Không
có RNG CUDA trong schema gốc. Xem việc đổi backend là Partial resume.

## Quyền ghi và tiếp tục công việc

1. Có thể cài đặt, kiểm tra và chạy -DryRun khi laptop còn chạy. Không cho
   laptop và PC ghi cùng experiment, kể cả khi dùng hai bản sao khác nhau.
2. Với A2C, đối chiếu checkpoint.json và trạng thái PAUSED trên laptop. Đảm
   bảo không có controller extended hay tác vụ tự khởi động lại. Giữ panel
   CPU trên laptop nếu chỉ chuyển huấn luyện extended. Panel CPU có roster và
   checkpoint riêng. Bản CPU trên PC khi đó chỉ là bản lưu.
3. Khi chuyển cả panel CPU, chờ chủ máy xác nhận laptop đã nhả quyền ghi,
   các worker đã kết thúc hoặc đã tạm dừng an toàn và tác vụ tự khởi động đã
   được vô hiệu trên laptop. Không tắt cưỡng bức worker. Chụp gói mới theo
   hướng dẫn bên dưới. Nếu laptop chạy tiếp sau thời điểm chụp, không dùng
   mốc cũ cho panel này. Không khôi phục lại một gói cũ lên PC đã có tiến độ.
4. Chỉ thêm -ConfirmHandoff sau khi hoàn tất bàn giao cho study đã chọn.
   Khóa tệp ngăn controller trùng trong cùng bản làm việc. Khóa cục bộ không
   đồng bộ giữa các máy. Không chạy trực tiếp autoresume hoặc controller cũ
   trên PC do có ràng buộc đường dẫn và tác vụ Windows của laptop.

~~~powershell
# Chay toan bo extended sau khi laptop nha quyen ghi extended
.\resume_training.ps1 -Study extended -Device cpu -ConfirmHandoff
# Neu da cai CUDA, co the chon -Device auto hoac -Device cuda
~~~

Trong PowerShell khác, theo dõi tiến độ tại cùng thư mục.

~~~powershell
.\.venv\Scripts\python.exe -B -X utf8 -m hap_benchmark.cli status --run runs/20261226_extended_01
Get-Content .\runs\20261226_extended_01\training\a2c\pilot\lr0.0001_terminal\training_log.jsonl -Tail 5 -Wait
~~~

Khi đã chuyển cả hai study và chưa có bản nào chạy, chọn **một** trong
các lệnh sau. Chế độ all hoàn tất panel CPU trước rồi mới chạy extended để
tránh trộn phép đo thời gian. Panel CPU giữ nguyên số worker từ pilot.

~~~powershell
.\resume_training.ps1 -Study cpu-panel -Device cpu -ConfirmHandoff
# Hoac tuan tu ca hai study
.\resume_training.ps1 -Study all -Device auto -ConfirmHandoff
~~~

Sau mất điện, trở lại thư mục cũ và chạy lại cùng lựa chọn. Không clone lại,
không restore lại và không chạy hai lệnh resume song song.

~~~powershell
Set-Location (Join-Path $HOME 'UAVpc\hap-uav-planning-benchmark')
Set-ExecutionPolicy -Scope Process Bypass
.\resume_training.ps1 -Study extended -Device cpu -DryRun
.\resume_training.ps1 -Study extended -Device cpu -ConfirmHandoff
~~~

Mốc cam kết của RL là checkpoint.json trỏ tới một trong hai tệp luân phiên.
Runner đọc đúng mã băm, producer, config, scenario, optimizer, trạng thái
môi trường, rollout, replay, n-step, RNG và offset log. Không có scheduler
learning rate riêng. Không tự chọn theo mtime hoặc tự lùi về checkpoint cũ
khi pointer lỗi. RankNet tiếp tục từ epoch đã lưu có best model và normalizer.
Mission chỉ được bỏ qua khi receipt, identity và tệp liên quan khớp. Với các
mission cũ, pc_cpu.py đối chiếu root, coverage và hash tại máy mới, giữ nguyên
định danh đã ghi và chỉ ánh xạ đường dẫn khi đọc tape. Nếu kiểm tra thất bại,
giữ log, không xóa pointer, sửa hash hay chạy lại từ đầu.

## Chụp lại từ laptop khi bàn giao

Mở PowerShell ở thư mục chứa pc_snapshot.py trên nhánh migration. Script dành
cho đúng nguồn gốc A2C đang dừng ở 79.488 và panel CPU đã khóa, trước khi
chuyển quyền ghi. Nó kiểm tra byte của release, pilot và các producer, dùng
handle cho phép worker đổi tên tệp nguyên tử, bỏ tệp tạm và đòi hỏi hai lần
kiểm kê nhất quán. Nó không gửi tín hiệu cho tiến trình. Ví dụ dùng lại bộ
wheel đã tải ở thư mục làm việc cục bộ. Nếu bỏ -Packages, setup cần Internet.

~~~powershell
$src = Join-Path $HOME 'Documents\GitHub\hap-uav-planning-benchmark'
$dep = Join-Path $HOME 'Documents\GitHub\hap-uav-cvqkd'
$base = Join-Path $HOME 'Documents\UAV-PC-20261227'
$new = Join-Path $base ('handoff-' + (Get-Date -Format yyyyMMdd-HHmmss))
& "$src\.venv\Scripts\python.exe" -B -X utf8 .\pc_snapshot.py --benchmark $src --release $dep --packages "$base\packages" --out $new
if ($LASTEXITCODE) { throw 'Snapshot incomplete' }
Get-Content "$new\SHA256SUMS.txt"
~~~

Chuyển nguyên thư mục mới, đối chiếu mã băm mới và restore vào bản clone
chưa có kết quả. Nếu extended đã chạy trên PC, giữ nguyên bản đó. Chỉ dùng
một clone riêng cho panel CPU và chỉ chọn cpu-panel ở bản mới. Nếu panel CPU
đã hoàn tất trên laptop, giữ kết quả cuối ở đó và không khởi chạy lại panel.

## Nguồn và giới hạn

Wheel hap_uav_cvqkd-0.1.0rc1 có SHA-256
66fc1bacfe7d4b5b6417091e39a7f152bd2081075b9e4dd062e488259baa3a2e.
Manifest của 190 tệp release và 90 tệp cài đặt được kiểm tra độc lập. Bản
release gốc chưa có commit. Không phụ thuộc vào thư mục GitHub của laptop.
RankNet gốc nằm trong ZIP để giữ dấu vân tay online. Bản .py.in công khai chỉ
khác đường dẫn bảo vệ release. Trình chạy PC dùng vendor/release. Protocol
thực tế nằm trong runs/20261226_extended_01/resolved_protocol.json, giữ nguyên
byte kể cả locator lịch sử. Thiết kế công khai dùng đường dẫn tương đối.
Không có dataset hoặc checkpoint trong commit. Stage 2 không tự chạy. Chỉ
pipeline gốc mới được đóng băng extended và mở evaluation sau khi đủ điều kiện.
Không dùng Stage 4 hay held-out lịch sử để kiểm tra chuyển máy.
