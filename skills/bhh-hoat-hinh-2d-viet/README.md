# BHH Hoạt Hình 2D Việt v0.2.0

Dựng clip hoạt hình 2D dọc bằng Python/Pillow/FFmpeg, có 5 bối cảnh mẫu đời sống Việt Nam, nhân vật nhất quán, chuyển động, phụ đề theo mốc và tùy chọn tạo giọng Việt offline bằng VieNeu-TTS hoặc nhập tệp giọng đọc đã được phép. Không cần API trả phí.

[SKILL.md](SKILL.md) · [Thông số timeline](references/timeline.md) · [Nguồn tham khảo](references/credit.md)

## Cài vào AI

1. Tải ZIP của skill, giải nén và giữ nguyên cả thư mục `bhh-hoat-hinh-2d-viet/`. Không chỉ sao chép SKILL.md nếu cần dựng MP4.
2. Chọn theo ứng dụng:
   - **Codex:** đặt thư mục vào `.agents/skills/` của dự án; mở lại Codex, gọi `$bhh-hoat-hinh-2d-viet`.
   - **Claude Code:** đặt vào `.claude/skills/` của dự án; mở lại, gọi `/bhh-hoat-hinh-2d-viet`.
   - **ChatGPT or Claude Web:** nếu tài khoản hỗ trợ upload skill, tải ZIP riêng. Không có chức năng cài skill thì dán SKILL.md và cung cấp các tệp cần thiết trong chat. Việc dựng phụ thuộc môi trường có Python, Pillow và FFmpeg.
   - **Gemini Apps:** dùng SKILL.md như hướng dẫn cho Gem; Gem không tự chạy script renderer. Gemini CLI dùng thư mục local tương thích.

Không cần mua tài khoản hay khóa API để dùng renderer standalone. Cách cài theo ứng dụng chưa được nghiệm thu thật trên mọi ứng dụng. Tham khảo [hướng dẫn chung trên website](https://bhhlabs.github.io/bhh-skills/install.html).

## Chạy trực tiếp trên máy tính

Cài Python 3.10+, FFmpeg có libx264 và ffprobe trong PATH. Giải nén ZIP và mở terminal **trong thư mục skill**.

### Windows PowerShell

```powershell
py -3 --version
ffmpeg -version
ffprobe -version
py -3 -m pip install -r requirements.txt
py -3 scripts/render.py assets/mau.json --validate
py -3 scripts/render.py assets/mau.json --preview 4 --font "C:/Windows/Fonts/arialbd.ttf" --out preview.png
py -3 scripts/render.py assets/mau.json --font "C:/Windows/Fonts/arialbd.ttf" --width 720 --fps 24 --out demo.mp4
```

Nếu máy không có Arial Bold ở đường dẫn trên, chọn TTF/OTF Unicode tiếng Việt đã cài và thay đường dẫn. Nếu lệnh `py` không có, dùng `python` khi đã xác nhận Python 3.

### Linux/macOS

```bash
python3 --version
ffmpeg -version
ffprobe -version
python3 -m pip install -r requirements.txt
python3 scripts/render.py assets/mau.json --validate
python3 scripts/render.py assets/mau.json --preview 4 --out preview.png
python3 scripts/render.py assets/mau.json --width 720 --fps 24 --out demo.mp4
```

Mặc định dùng Noto Sans Bold ở đường dẫn Linux. Nếu thiếu font hoặc dùng macOS, thêm `--font "/đường/dẫn/font.ttf"` vào lệnh preview/render. Dùng tên tệp mới khi chạy lại vì renderer không ghi đè.

## Câu lệnh thử

> Dùng BHH Hoạt Hình 2D Việt dựng clip 9:16, 15 giây, chuyện bạn nhỏ ra chợ nổi quên giỏ. Nhân vật giữ nguyên ngoại hình, có 3 cảnh nối tiếp và phụ đề Việt. Tự chạy renderer, kiểm khung và thời lượng bằng FFprobe; nếu chưa có giọng được phép thì ghi rõ là bản không tiếng.

### Giọng đọc

**Tạo giọng tự động (tùy chọn, không cần API):** cài thêm VieNeu-TTS v3 Turbo. Lần đầu cần Internet để tải mô hình; sau khi có cache có thể chạy offline. Không cài TTS nếu chỉ muốn dựng hình.

```bash
python -m pip install -r requirements-tts.txt
python scripts/voice.py --list-voices
python scripts/voice.py assets/mau-giong.json --out-dir voice-build --render
```

Trên Windows dùng `py -3` thay `python` và thêm `--font "C:/Windows/Fonts/arialbd.ttf"`. Trên máy yếu thử `--precision int8` chỉ khi CPU hỗ trợ VNNI. Dùng thư mục mới cho mỗi lần dựng. Kết quả gồm `voice.wav`, `timeline.json`, `clip.mp4`. Xem [hướng dẫn TTS](references/tts.md). Nếu có giọng ghi âm riêng thì vẫn dùng `render.py --audio voice.wav`. Chưa lip-sync âm vị; không tạo nhạc tự động.

## Kiểm thử

`python -m unittest discover -s tests -v` (chạy từ thư mục skill). Trên Linux, 13 ca kiểm thử đạt, render mẫu MP4 9 giây 720×1280 / 24 FPS, 216 khung H.264. Ghép audio đã thử bằng WAV im lặng, từ chối audio lệch thời lượng và ghi đè. Chưa thử cài trên Windows/macOS. 21 ca kiểm thử skill đạt (8 ca TTS dùng tín hiệu fixture đo timing). Đã chạy thật VieNeu-TTS 3.9.2 v3 Turbo ONNX INT8 ngoại tuyến với preset Thiện Minh và Trúc Ly; 2 lời thoại tạo WAV mono 48 kHz, xuất MP4 H.264/AAC 360×640, 24 FPS, 100 khung, 4,167 giây. FFprobe xác nhận thời lượng khớp và âm thanh không im lặng. Chưa nghiệm thu nghe chủ quan hoặc căn từng từ.

## Ghi công

Tham khảo [Hoạt hình 2D Việt của Lương Việt Hoàng](https://github.com/lvhoang90/hoat-hinh-2d-viet) (MIT). BHH viết renderer độc lập; không đóng gói mã, hình, nhạc, phông hoặc mô hình giọng của dự án tham khảo. Xem [ghi công](references/credit.md).
