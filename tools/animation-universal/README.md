# BHH Animation Universal

Gói cài chung Hoạt Hình 2D/2.5D Việt v0.6.0 và Image Creator v0.2.1, không chứa model TTS nặng hoặc API key. Có hai thư mục skill theo chuẩn mở và TXT hướng dẫn dùng cho AI không mở được GitHub.

## Cài nhanh trên máy có coding agent

1. Giải nén Universal ZIP. Chọn thư mục dự án thật.
2. Mở terminal trong thư mục bundle và chạy một lệnh phù hợp:
   
   - Codex / Gemini CLI dùng chuẩn chung: `python install.py --target agents --project "/duong/dan/du-an"`
   - Claude Code: `python install.py --target claude --project "/duong/dan/du-an"`
   - Gemini CLI đường dẫn riêng: `python install.py --target gemini --project "/duong/dan/du-an"`
   
   Windows dùng `py -3` thay `python`; trên Linux/macOS dùng `python3` nếu cần. Không cài cả ba nếu chỉ dùng một nền tảng.
3. Nếu đã có skill cũ, script từ chối ghi đè. Thêm `--replace` để lưu bản cũ vào .bhh-skill-backups trước khi thay. Không tự cài thư viện hay tải mạng.
4. Mở lại agent; kiểm nhận dạng skill. Với Gemini CLI dùng /skills list; với Codex gọi $bhh-hoat-hinh-2d-viet; Claude Code dùng /bhh-hoat-hinh-2d-viet.

## Dùng với AI web / Gemini

Mở **chat mới** trên Gemini, đính kèm **BHH-Hai-Skill.txt**, gửi câu lệnh thiết lập hai skill ở đầu GEMINI-PROMPT.txt. Khi Gemini xác nhận đã đọc và hiểu cả hai, gửi prompt dựng clip trong cùng chat. Nếu muốn dùng lại liên tục, tạo Gem riêng nếu giao diện hỗ trợ. Gemini Apps không tự cài được thư mục agent giống CLI. Claude web/Cowork nếu có tính năng upload skill thì tải từng ZIP riêng. ChatGPT/AI web khác: dùng upload skill nếu giao diện hỗ trợ, nếu không dùng TXT. Để chạy renderer cần cả mã nguồn (hai ZIP riêng hoặc Universal đã giải nén) và môi trường đủ quyền.

Kiểm tra thực tế bằng scripts/preflight.py trong thư mục hoạt hình. Không hứa tất cả AI web có thể chạy Python, FFmpeg, tạo ảnh hoặc TTS. Không dùng API trả phí nếu người dùng chưa duyệt.

Hướng dẫn chi tiết và nguồn chính thức nằm trong thư mục Hoạt Hình, references/platforms.md.

## Prompt Gemini sau khi cài hai skill

Mở GEMINI-PROMPT.txt trong gói, thay [ĐIỀN CHỦ ĐỀ KHOA HỌC] bằng nội dung thực. Có mẫu phim trực tiếp, tương tác khán giả, và phối hợp Image Creator tùy chọn. TXT không tự thực thi renderer.

## Chọn giọng nhanh

TXT và skill có bảng 46 preset theo engine, mã giọng và ví dụ. AI chọn trực tiếp, không cần tra VieNeu hoặc Korva. Khi sinh WAV vẫn phải có engine và model thực, không kèm trọng số trong ZIP.
