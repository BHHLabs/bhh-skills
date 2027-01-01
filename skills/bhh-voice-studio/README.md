# BHH Voice Studio v0.1.0

BHH điều phối giọng mô hình mở VieNeu-TTS, Nano và KorvaTTS, không thay trọng số hay giả nhận quyền tác giả. Gói gồm mã điều phối, danh mục 46 preset theo 3 engine, ví dụ, hướng dẫn và test. Model/cache không nằm trong ZIP.

## Cài đặt offline-first

Python 3.10+, FFmpeg; Linux/Windows/macOS có thể cài theo phụ thuộc upstream, chưa nghiệm thu bản Studio trên Windows/Termux.
```sh
python -m pip install -r requirements-vieneu.txt
python scripts/voice_studio.py --engine vieneu-turbo --catalog
python scripts/voice_studio.py --engine vieneu-turbo --preflight
```
Nếu thiếu model và người dùng cho phép lần đầu tải:
```sh
python scripts/voice_studio.py --engine vieneu-turbo --allow-download --list-voices
```
Sau đó, bỏ cờ download và chạy:
```sh
python scripts/voice_studio.py --engine vieneu-turbo --dialogue assets/dialogue.example.json --out voice-output
```
Máy yếu dùng `--engine vieneu-nano` và thay preset phù hợp. Korva: cài `requirements-korva.txt`, dùng `--engine korva` và mã ví dụ `gia_bao` hoặc `khanh_vy`. Nếu đã chọn nhất quán, không tự đổi giọng. Python CLI không gọi TTS API; cờ offline và tắt telemetry không có nghĩa mọi phụ thuộc đã được đo không mạng. Nếu cần bảo đảm, kiểm trong môi trường mạng bị hạn chế. Chưa nghiệm thu model runtime của Studio v0.1.0 sau thay đổi kiểm soát telemetry.

Đầu ra: voice.wav, lines/ từng câu, subtitles.srt, report.json. Thời gian SRT đo số mẫu WAV thật, có nghỉ 0,2 giây. WAV chuẩn hóa mono 48kHz để dựng phim; chất lượng gốc phụ thuộc model, không cải thiện bằng nâng sample rate. Một lần chỉ dùng một engine.

## Với Gemini/AI web

Tạo chat mới, đính kèm `BHH-Voice-Studio-Gemini.txt`, yêu cầu đọc và dùng quy trình BHH Voice Studio. Nếu đã có ZIP và môi trường chạy, mới thực thi code. TXT không chứa model, không tự cài được mô hình trên Gemini Apps. AI phải nói rõ phần đã chạy/không thể chạy.

## Nghiệm thu

`python -m unittest discover -s tests -v`. Các fixture sóng âm dùng **chỉ** để kiểm timestamp và lỗi, không phải lời nói được tạo thực tế. Demo VieNeu/Korva cũ dùng model riêng trước đây, không phải kết quả chạy Studio mới.
