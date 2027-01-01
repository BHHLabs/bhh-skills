# BHH Hoạt Hình 2D/2.5D Việt v0.6.0

Dựng clip hoạt hình 2D hoặc 2.5D dọc bằng Python/Pillow/FFmpeg, có 5 bối cảnh mẫu đời sống Việt Nam, nhân vật nhất quán, chuyển động, phụ đề theo mốc và tùy chọn tạo giọng Việt offline bằng VieNeu-TTS Turbo/Nano hoặc KorvaTTS, hoặc nhập tệp giọng đọc đã được phép. Không cần API trả phí.

[SKILL.md](SKILL.md) · [Thông số timeline](references/timeline.md) · [Nguồn tham khảo](references/credit.md)

## Cài vào AI

Đọc [bảng tương thích và cách dùng đa nền tảng](references/platforms.md). Bộ Universal chứa cả hai thư mục skill để cài cùng, nhưng mỗi ZIP riêng vẫn dùng được. Sau khi giải nén, preflight cục bộ bằng `python scripts/preflight.py` để kiểm phụ thuộc; không tự tải model.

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

**Tạo giọng tự động (tùy chọn, không cần API):** cài thêm VieNeu-TTS v3 Turbo. Lần đầu cần Internet và cờ `--download-model` để tải mô hình; mặc định chỉ chạy offline từ cache. Không cài TTS nếu chỉ muốn dựng hình.

```bash
python -m pip install -r requirements-tts.txt
python scripts/voice.py --download-model --list-voices
python scripts/voice.py assets/mau-giong.json --out-dir voice-build --render
```

Trên Windows dùng `py -3` thay `python` và thêm `--font "C:/Windows/Fonts/arialbd.ttf"`. Trên máy yếu thử `--precision int8` chỉ khi CPU hỗ trợ VNNI. Dùng thư mục mới cho mỗi lần dựng. Kết quả gồm `voice.wav`, `timeline.json`, `clip.mp4`. Xem [hướng dẫn TTS](references/tts.md). Nếu có giọng ghi âm riêng thì vẫn dùng `render.py --audio voice.wav`. Chọn `--engine vieneu-nano` nếu muốn model nhẹ hoặc `--engine korva` sau khi cài `requirements-korva.txt`. Mỗi engine có danh sách tên giọng riêng. Miệng nhân vật chuyển động đúng lượt thoại; chưa lip-sync âm vị; không tạo nhạc tự động.

## Chế độ 2.5D

```bash
python scripts/render.py assets/mau-25d.json --out demo25d.mp4 --width 720 --fps 24
python scripts/voice.py assets/mau-25d.json --engine vieneu-nano --out-dir demo25d-voice --render
```

Thêm `"visual_mode":"2.5d"` vào dự án hoặc từng cảnh; điều chỉnh `camera` (pan/zoom) và `depth` cho nhân vật. Chế độ cũ vẫn mặc định 2D. 2.5D là mô phỏng độ sâu bằng các lớp đồ họa 2D (không phải mô hình 3D). Xem [timeline](references/timeline.md).

## Dựng bằng hình minh họa

Có sẵn bộ tranh chợ nổi nguyên bản từ công cụ tạo ảnh: nền, Nam và Mai với trạng thái idle/talk. Hỗ trợ ảnh do người dùng cung cấp hoặc asset của BHH Image Creator, PNG/JPEG/WebP, nền và lớp đạo cụ, ghép tại độ phân giải đầu ra. Không tự động gọi dịch vụ tạo ảnh. Đọc [quy trình hình ảnh](references/art.md).

```bash
python scripts/render.py assets/mau-art.json --validate
python scripts/render.py assets/mau-art.json --preview 1 --out art.png
python scripts/voice.py assets/mau-art.json --engine vieneu-nano --out-dir art-build --render --width 720
```

## Animation theo bộ frame

```bash
python scripts/render.py assets/mau-animation.json --out walk.mp4 --width 720 --fps 24
```

Mỗi nhân vật có thể có bộ frame đi, chạy, nhảy, vẫy tay hoặc động tác tự đặt tên. Kết hợp track hành động và keyframe vị trí/độ lớn/độ mờ. Xem [hướng dẫn chuyển động](references/motion.md). Bản mẫu chứa 4 pose đi bộ, không phải rig xương, không tự suy ra motion từ một ảnh.

## Kiểm thử

`python -m unittest discover -s tests -v` (chạy từ thư mục skill). Trên Linux, 13 ca kiểm thử đạt, render mẫu MP4 9 giây 720×1280 / 24 FPS, 216 khung H.264. Ghép audio đã thử bằng WAV im lặng, từ chối audio lệch thời lượng và ghi đè. Chưa thử cài trên Windows/macOS. Bản 0.2.0: 21 ca kiểm thử skill đạt (8 ca TTS dùng tín hiệu fixture đo timing). Đã chạy thật VieNeu-TTS 3.9.2 v3 Turbo ONNX INT8 ngoại tuyến với preset Thiện Minh và Trúc Ly; 2 lời thoại tạo WAV mono 48 kHz, xuất MP4 H.264/AAC 360×640, 24 FPS, 100 khung, 4,167 giây. FFprobe xác nhận thời lượng khớp và âm thanh không im lặng. Chưa nghiệm thu nghe chủ quan hoặc căn từng từ.

**Bản 0.3.0:** 31 ca kiểm thử skill đạt. Thử thật trên Linux, CPU và cache ngoại tuyến với ba engine: Turbo INT8 (2 câu, 4,083 giây), Nano (2 câu, 6 giây, 2.5D 720×1280, 144 khung) và Korva (2 câu, 6 giây, 2.5D 360×640, 144 khung). Tất cả MP4 H.264/AAC 24 FPS, WAV mono 48 kHz sau chuẩn hóa, tín hiệu không rỗng. Thử thiếu cache cũng từ chối tải tự động. Các model không được đóng gói. Chưa kiểm nghe chất lượng phát âm chủ quan, chưa thử chạy model Windows/macOS.

## Ghi công

Tham khảo [Hoạt hình 2D Việt của Lương Việt Hoàng](https://github.com/lvhoang90/hoat-hinh-2d-viet) (MIT). BHH viết renderer độc lập; không đóng gói mã, hình, nhạc, phông hoặc mô hình giọng của dự án tham khảo. Xem [ghi công](references/credit.md).

**Bản 0.4.0:** đã dựng MP4 thật từ bộ tranh nền/nhân vật idle/talk, Nano offline, 720×1280, 24 FPS, 144 khung, 6 giây, H.264/AAC 48 kHz. Kiểm tra preflight alpha, đường dẫn, file tài nguyên và preview. Chưa phải rig hay lip-sync âm vị.

**Bản 0.5.0:** 48 ca test skill đạt, dựng clip đi bộ 4 pose trên tranh thật 720×1280, 24 FPS, 168 khung, 7 giây, H.264 không tiếng; giữ ba engine TTS ở bản trước, thêm tắt telemetry theo tài liệu ONNX Runtime. Chưa chạy lại TTS sau thay đổi này; không tuyên bố âm thanh của clip thử.

**Bản 0.5.2:** màn hình sạch: tiêu đề chỉ xuất hiện 2,5 giây đầu theo thời gian toàn phim (có thể chọn 2–3 giây hoặc 0), không số cảnh, huy hiệu, thanh tiến trình hay dòng thương hiệu tự động, phụ đề ở phía dưới. Đã dựng lại mẫu 2.5D với WAV có sẵn: 720×1280, 24 FPS, 144 khung, 6 giây, H.264/AAC. Kiểm khung 0,3 và 3,5 giây; không tạo giọng mới. 54 ca test skill đạt. Bổ sung subtitle_style tùy chọn và preflight; có gói Universal cài cả hai skill.

## Danh mục giọng tích hợp

[Xem 46 preset theo engine](references/voices.md). Chạy `python scripts/voice_catalog.py --engine vieneu-turbo` để đọc trực tiếp danh mục, không cần tải model. Nếu dựng WAV, phải có engine và cache hợp lệ như hướng dẫn TTS.

## v0.6.0 — phim chuyển động

[Tiêu chuẩn phim](references/film-standards.md), [prompt phim](assets/PROMPT-VIDEO.txt), [prompt hỏi người xem](assets/PROMPT-TUONG-TAC.txt). 16:9 có nền ngang/sprite; 24/25/30/60/120fps; require_motion/require_audio, dissolve, mouth_track, đạo cụ gắn vào nhân vật. Thử clip tranh cũ + WAV VieNeu đã có: 540×960, 60fps, 245 khung, 4,083 giây, H.264/AAC, xem khung đầu/giữa/cuối; không tạo giọng mới. 120fps kiểm bằng fixture ngắn trong Linux, không phải 120 drawing/giây.
