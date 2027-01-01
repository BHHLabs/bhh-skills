---
name: bhh-voice-studio
description: Tạo lời đọc tiếng Việt offline bằng model mã nguồn mở VieNeu-TTS v3 Turbo/Nano hoặc KorvaTTS, chọn giọng preset, nhiều người nói, xuất WAV và SRT theo audio thật. Dùng khi làm voiceover, podcast ngắn, hoạt hình và clip khoa học; không tự clone giọng.
metadata:
  version: 0.1.0
  author: BHH Labs
---
# BHH Voice Studio

Lớp điều phối của BHH dùng model đã huấn luyện của tác giả upstream, **không phải model giọng do BHH huấn luyện**. Xem [ghi công và quyền sử dụng](references/credits.md). Không nhúng model nặng vào ZIP; cài một lần và cache local.

1. Đọc bảng [46 lựa chọn preset](references/voices.md) hoặc `assets/voice-catalog.json`. Mặc định ưu tiên VieNeu v3 Turbo; nếu máy yếu lựa chọn Nano; nếu người dùng đồng ý chuyển engine thì dùng Korva. Giữ một engine và mã giọng nhất quán. Không tự clone người thật.
2. Chia lời đọc 1–150 ký tự mỗi câu, dùng `assets/dialogue.example.json` nếu nhiều người. Chọn vai kể và nhân vật. Không bịa phiên âm, phát âm tên riêng bằng văn bản đã kiểm tra.
3. Chạy `python scripts/voice_studio.py --preflight` và `--catalog`; lệnh này không import TTS. Chọn môi trường có model, FFmpeg và quyền chạy. Nếu cần tải lần đầu, báo rõ và dùng cờ `--allow-download` khi được phép. Không API trả phí.
4. Khi thực sự có model, chạy `python scripts/voice_studio.py --engine vieneu-turbo --dialogue dialogue.json --out output`. Với một câu: `--text "Xin chào các bạn!" --voice "Thiện Minh"`. Không ghi đè.
5. Kiểm WAV thật, nghe đủ câu, sửa phát âm, đo thời lượng và khớp SRT. Dùng WAV và SRT trong video. Nếu nền tảng chỉ đọc TXT, giao lời đọc/mã giọng/JSON và nói rõ chưa tạo âm thanh.
