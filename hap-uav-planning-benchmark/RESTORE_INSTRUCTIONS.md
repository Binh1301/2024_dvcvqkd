# Khôi phục riêng trên Windows

Chỉ dùng ZIP của chính bạn và kiểm tra SHA-256 qua kênh tin cậy trước khi nạp pickle.
Giữ ZIP và SHA256SUMS.txt cùng thư mục ngoài Git. Dùng Python 3.12.10 x64.
Mở PowerShell tại thư mục hap-uav-planning-benchmark trong bản clone mới.

~~~powershell
Set-ExecutionPolicy -Scope Process Bypass
$zip = 'D:\UAV\uav_benchmark_training_snapshot.zip'
Get-FileHash -Algorithm SHA256 -LiteralPath $zip
.\restore_snapshot.ps1 -Snapshot $zip
.\setup_pc.ps1 -Device cpu
.\.venv\Scripts\python.exe -B -X utf8 check_environment.py --integrity --smoke
.\resume_training.ps1 -Study extended -Device cpu -DryRun
~~~

Dùng -Sha256 để truyền trực tiếp mã băm tin cậy. Script từ chối ghi đè.
Sau khi đã chạy tiếp, dùng resume_training.ps1 trên cùng bản PC.
Không khôi phục lại ZIP cũ. Xem MIGRATION_TO_PC.md về quyền ghi độc quyền,
CUDA, cách cập nhật snapshot và panel CPU tách biệt. Không kích hoạt Stage 2.
