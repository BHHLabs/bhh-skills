# Community expansion / Bộ mở rộng miễn phí v1.0.0

## English
Use Git and Python 3.10+. Clone the public repository and enter one of the three skill directories. Run `python -B scripts/check.py assets/example.json` and `python -B scripts/test_check.py`. On Linux/macOS use `python3` if necessary. On Windows use PowerShell and `python` or `py -3`. A valid example returns JSON with ok=true and exit code 0. Invalid input exits 1. No dependencies, network calls or API key for these checks.

Copy an entire skill directory into your assistant's documented skill location, or provide its SKILL.md and sample to an assistant that cannot load skills. Ask it to plan a software change, design an approval-aware workflow or prepare a short-video brief. Keep real secrets and customer data out of examples. The validators check plan metadata only; they do not execute commands, verify authorization or render media.

## Tiếng Việt
Cài Git và Python 3.10 trở lên. Clone kho công khai, vào thư mục skill cần dùng. Chạy `python -B scripts/check.py assets/example.json` và `python -B scripts/test_check.py`. Linux/macOS dùng python3 nếu cần; Windows dùng PowerShell với python hoặc py -3. Mẫu hợp lệ trả ok=true và mã thoát 0; lỗi trả 1. Công cụ kiểm tra không cần mạng, thư viện ngoài hay khóa API.

Sao chép toàn bộ thư mục skill vào vị trí mà AI Agent hỗ trợ, hoặc cung cấp SKILL.md và mẫu cho AI không hỗ trợ nạp skill. Yêu cầu AI lập kế hoạch sửa code, thiết kế quy trình có duyệt hoặc chuẩn bị brief video ngắn. Không đưa bí mật và dữ liệu thật vào mẫu. Công cụ chỉ kiểm tra metadata, không chạy lệnh, cấp quyền hoặc render video.

## Verification / Xác minh
Four developer, seven automation and five creative cases (16 subtests), plus three CLI examples. CI runs on Windows, Ubuntu and macOS with Python 3.12. See Actions for actual status per commit. Native host integrations and production systems remain unverified. / 16 tình huống kiểm tra và ba ví dụ CLI; xem trạng thái thực tế trên Actions. Chưa xác minh tích hợp AI Agent thực tế hay hệ thống production.

MIT license / Giấy phép MIT; no purchase required / không cần mua.
