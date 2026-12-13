# Kiểm tra theo môi trường

## Android / Termux

Xác nhận đang ở Termux bằng môi trường shell và lời người dùng. Chỉ chạy `pkg` trong Termux; không áp dụng đường dẫn `/data/data/com.termux` lên Linux máy chủ. Giữ mã và DB trong thư mục ứng dụng có quyền phù hợp; dùng thư mục chia sẻ cho tệp xuất nếu đã được phép.

Kiểm tra `python --version`, `node --version` hoặc `php --version` theo runtime thực của dự án. Nếu thiếu gói, lập danh sách tối thiểu rồi cài trong phạm vi được yêu cầu. Khi gặp Permission denied, kiểm tra đường dẫn, chủ sở hữu, biến TMPDIR và thông báo lỗi trước; không dùng chmod toàn thư mục hoặc quyền root để thử may rủi.

Chạy foreground và thử localhost trước. Nếu thiết bị phải hoạt động lâu, xem cấu hình pin và cơ chế tiến trình của thiết bị; không hứa tmux hoặc khóa đánh thức ngăn mọi lần ứng dụng bị dừng. Android có Doze/App Standby: [tài liệu Android](https://developer.android.com/training/monitoring-device-state/doze-standby).

## Windows / PowerShell

Kiểm tra `Get-Command python`, `Get-Command node` hoặc `Get-Command php` theo dự án. Dùng cú pháp PowerShell và đường dẫn có dấu cách được quote đúng. Với Python có thể dùng trực tiếp `.venv\Scripts\python.exe` để tránh phụ thuộc activation policy; không tắt bảo vệ hệ thống chỉ để kích hoạt môi trường.

Nếu dự án dùng XAMPP, xác định Apache/PHP/MariaDB thật đang cài và đường dẫn DocumentRoot. Kiểm tra driver DB và cấu hình ứng dụng; không mặc định mật khẩu root rỗng hoặc cổng 80/3306 chưa bị dùng. Không chép toàn bộ dữ liệu DB thô khi server đang ghi.

## Linux

Đọc entrypoint và lockfile trước khi cài. Dùng Python venv hoặc môi trường dự án, không cài gói vào Python hệ thống một cách mặc định. Nếu cần systemd, kiểm tra nó thực sự có mặt và quyền user/system service; container hoặc shell tạm thời có thể không hỗ trợ.

## Chế độ chỉ có chat

Không nói đã cài runtime, khởi động server hay kiểm tra cổng. Hoàn thành runbook từ file người dùng cung cấp, ghi rõ các chỗ cần kết quả lệnh thật. Chỉ yêu cầu phần log tối thiểu và nhắc che bí mật khi log có thể chứa chúng.
