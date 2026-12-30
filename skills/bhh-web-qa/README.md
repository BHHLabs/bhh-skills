# BHH Web QA v1.0.0

Kiểm responsive và lỗi nạp của website đã có, tách khỏi xây giao diện mới. [SKILL.md](SKILL.md) chứa quy trình; Playwright là phụ thuộc tùy chọn, dùng browser có sẵn nếu không có.

## Thử bằng fixture an toàn
Từ thư mục skill, terminal 1: `python -m http.server 8765 --bind 127.0.0.1 --directory assets`. Terminal 2: `python scripts/smoke.py assets/smoke.example.json --out qa-result`. Nếu Chromium hệ thống được hỗ trợ, có thể chỉ định `--chromium /đường/dẫn/chromium`. Cài đặt Playwright/browser chỉ khi được phép; không cần API trả phí. Dừng server bằng Ctrl+C. Kết quả gồm JSON trên terminal và screenshot từng khổ; exit 0 khi mọi smoke pass, 1 khi phát hiện lỗi, 2 khi cấu hình hoặc runtime không chạy được. Không overwrite thư mục đã có. Không chạy với web chưa xem xét hoặc có dữ liệu thật.

Kiểm thử cơ bản: `python -m unittest discover -s scripts -p "test*.py"`. Helper chỉ thực hiện smoke local; không chứng minh form, đăng nhập, âm thanh, PWA, WCAG hay an toàn sản xuất. Xem [nguồn và giới hạn](references/browser.md).

Kiểm trình duyệt thật nếu Chromium đã cài: `python scripts/smoke_integration.py`. Test này khởi chạy fixture loopback tốt và lỗi, không truy cập production.
