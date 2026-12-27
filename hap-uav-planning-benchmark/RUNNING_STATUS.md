# Trạng thái chạy và phạm vi

Bản ghi cố định tại thời điểm đóng gói nằm trong training_status.json sau khi
khôi phục. Đọc experiment_manifest.json để xem từng ID, seed huấn luyện và
trạng thái. checkpoint_manifest.json chứa SHA-256, số bước và thành phần trạng
thái. Các tệp này mô tả thời điểm sao lưu. Dùng lệnh bên dưới để xem tiến độ mới.

## Stage 1 extended

Pilot A2C đầu tiên tạm dừng. Bốn biến thể thử nghiệm của mỗi thuật toán dùng
hai learning rate và hai reward. Huấn luyện cuối dùng ba seed với cấu hình
do giai đoạn phát triển chọn. Quy tắc RL lấy checkpoint cuối ngân sách, không
chọn seed có kết quả tốt nhất. RankNet dùng ba lần huấn luyện riêng, tối đa
50 epoch mỗi lần và patience 5. Các lượt smoke và 16 mission EACEG để tính
thống kê huấn luyện được theo dõi riêng.

~~~powershell
.\.venv\Scripts\python.exe -B -X utf8 -m hap_benchmark.cli status --run runs/20261226_extended_01
Get-Content .\runs\20261226_extended_01\training\a2c\pilot\lr0.0001_terminal\training_log.jsonl -Tail 5
~~~

Ưu tiên checkpoint.json và progress.json của từng learner. Heartbeat cấp run
có thể cũ khi tiến trình bị tạm dừng. Các mã định danh chính thức của 2.160
mission chỉ được sinh sau khi qua kiểm tra đóng băng. Không tạo trước plan.csv
hoặc protocol.lock.json. Stage 2 chờ xác minh hoàn tất extended. Yêu cầu
lịch sử được lưu riêng ở private/history và không tự thực thi trên PC.

## Panel CPU độc lập

Panel đã khóa sau 10 mission pilot. Có 80 mission mỗi phương pháp cho EACEG,
LTR-EACEG V1, Beam, MCTS và CEM. Chỉ receipt hợp lệ mới được tính hoàn thành.
Trạng thái đang chạy trên laptop có thể đã tiến xa hơn ZIP. Không dùng hai bản
sao để tiếp tục cùng một panel.

~~~powershell
.\.venv\Scripts\python.exe -B -X utf8 -m cpu_benchmark.status
Get-Content .\results\cpu_advanced_planning_benchmark\progress.json -Raw | ConvertFrom-Json |
    Select-Object time_vn,phase,completed,pending,active_workers
~~~

Sau mất điện, dùng lại lệnh resume của [hướng dẫn chuyển máy](MIGRATION_TO_PC.md).
Các số liệu trước lần ghi bền vững gần nhất được giữ lại. Tác vụ đang tính
trong RAM có thể phải thực hiện lại từ checkpoint đã xác nhận.
