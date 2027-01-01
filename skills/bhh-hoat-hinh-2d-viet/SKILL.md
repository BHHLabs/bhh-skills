---
name: bhh-hoat-hinh-2d-viet
description: Lập kịch bản và dựng MP4 hoạt hình 2D hoặc 2.5D dọc 9:16 hoặc ngang 16:9 bằng mã và bộ ảnh minh họa, ưu tiên cảnh đời sống Việt, nhân vật nhất quán, animation theo pose, keyframe và chuyển động có mốc, giọng tổng hợp tiếng Việt offline và phụ đề. Dùng khi người dùng muốn clip kể chuyện TikTok/Reels/Shorts 2D hoặc mẫu hoạt hình chạy cục bộ miễn phí. Không dùng để tạo video người thật, bắt chước giọng chưa được phép hoặc sản xuất 3D.
metadata:
  version: 0.6.0
  author: BHH Labs
---

# BHH Hoạt Hình 2D/2.5D Việt

Skill độc lập tham khảo quy trình của [Hoạt hình 2D Việt](https://github.com/lvhoang90/hoat-hinh-2d-viet) của Lương Việt Hoàng. Renderer kèm theo do BHH Labs triển khai riêng bằng Python, Pillow và FFmpeg; không đi kèm mã, hình hoặc nhạc của kho tham khảo. Xem [ghi công](references/credit.md).

## Khả năng nền tảng

Đọc [hướng dẫn đa nền tảng](references/platforms.md) nếu trợ lý không truy cập GitHub hoặc không nhận dạng được skill. Dùng TXT nếu chỉ đọc hướng dẫn, ZIP nếu cần mã. Chạy preflight nếu có shell; không tự tải model, không khai báo đã cài/chạy nếu chưa có bằng chứng.

## Chọn chế độ

- **Kịch bản:** giao lời kể và storyboard nếu người dùng chỉ muốn kế hoạch.
- **Dựng mẫu:** chạy renderer để giao MP4 thật có hình chuyển động và phụ đề.
- **Dựng có giọng:** dùng VieNeu-TTS v3 Turbo/Nano hoặc KorvaTTS ngoại tuyến qua `scripts/voice.py`, hoặc nhập giọng hợp lệ. Chọn trực tiếp từ [danh mục 46 preset theo engine](references/voices.md) hoặc assets/voice-catalog.json, kiểm mã bằng scripts/voice_catalog.py; không cần tra website. Chỉ dùng preset được phép; không clone giọng. Cài mô hình riêng khi người dùng đồng ý tải lần đầu, không gọi API trả phí.
- Nếu cần nhân vật/bối cảnh ngoài 5 mẫu có sẵn, bổ sung mã vẽ và kiểm thử; không coi bản mẫu như giới hạn sáng tạo.

## Quy trình thực tế

1. Chốt mục đích, người xem, câu chuyện, thời lượng, tỷ lệ, phong cách, giọng và có/không nhạc. Một tình huống dễ hiểu trong đầu clip; cho hành động dẫn chuyện, không chỉ chép phụ đề lên khung tĩnh. Đọc [tiêu chuẩn phim và tương tác](references/film-standards.md), dùng require_motion=true, hỏi người xem nếu yêu cầu.
2. Nếu có công cụ hình ảnh hợp lệ, dùng [BHH Image Creator](https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-image-creator/SKILL.md) tạo nền, sprite idle/talk, đạo cụ; cân nhắc ảnh người dùng cung cấp, giữ continuity. Đọc [quy trình ảnh](references/art.md). Chọn 2D hoặc 2.5D (lớp nền/nhân vật/gần camera, không phải 3D). Viết JSON theo [schema](references/timeline.md), dựa trên [mẫu code](assets/mau.json) hoặc [mẫu bằng tranh](assets/mau-art.json). Khóa định danh và bảng màu nhân vật qua các cảnh; mô tả cảnh, chuyển động, biểu cảm, câu thoại. Nếu cần tay/chân chuyển động thật, vẽ bộ frame riêng và khai báo animations/action_track/keyframes theo [quy trình chuyển động](references/motion.md), không chỉ tween một ảnh.
3. Kiểm tra: `python scripts/render.py assets/mau.json --validate`.
4. Xem hình ở đầu, giữa, cuối: `python scripts/render.py assets/mau.json --preview 4 --out preview.png`. Sửa nếu che mặt, sai chữ, tràn vùng an toàn.
5. Có giọng: khai báo `voices` và `dialogue`, cài engine theo [hướng dẫn TTS](references/tts.md), chỉ thêm `--download-model` khi được phép tải lần đầu, chạy `python scripts/voice.py assets/mau-giong.json --out-dir voice-build --render`. Script sinh từng câu, đo WAV thật, tăng thời lượng nếu cần và tạo cue theo câu. Xem [hướng dẫn TTS](references/tts.md). Phải nghe lại toàn bộ, kiểm lỗi đọc và phần kết; miệng chọn closed/mid/open theo biên độ WAV trong mouth_track và đúng lượt nói, không gọi đây là lip-sync âm vị.
6. Dựng: `python scripts/render.py assets/mau.json --out clip.mp4 --width 720 --fps 24`. Có giọng thì đặt require_audio=true và thêm `--audio voice.wav`. FPS 24/25/30/60/120, ngang `--aspect 16:9 --width 1280` cần nền ngang và sprite. FPS xuất không phải số drawing mới.
7. Không chèn nhãn đánh số cảnh (01/06, Bước 1…), không thêm huy hiệu góc màn hình hay thanh tiến trình. Chỉ giữ tiêu đề mở đầu ở 2–3 giây đầu và phụ đề tiếng Việt sạch ở phía dưới. Dùng title_seconds=2.5 (mặc định), 0 để tắt hẳn khi người dùng chọn bỏ tiêu đề; không viết watermark lên video. Chuyển cảnh cut hoặc dissolve ngắn theo schema, không trộn phụ đề cũ. Kiểm tra FFprobe: tỷ lệ, số khung, thời lượng, FPS, codec, số luồng video/audio; xem nhiều khung, nghe đầy đủ nếu có giọng. Giao MP4 và nói rõ kết quả thật: đây là bản không tiếng hay đã có giọng, những gì chưa kiểm thử. Không ghi đè file đầu ra.
8. Chỉ chuẩn bị bản đăng, không tự phát hành. Tin thực tế phải có nguồn chính thống và ngày cụ thể; phân biệt cảnh minh họa với footage thật. Nếu nền tảng yêu cầu, ghi nhãn nội dung AI.

## Chạy cục bộ

Xem [hướng dẫn cài đặt](README.md) cho Codex, Claude Code và máy tính. Python 3.10+, Pillow (requirements.txt), FFmpeg/FFprobe và font Unicode tiếng Việt; tham khảo lệnh trong [timeline](references/timeline.md). Không cần API trả phí. Bản mẫu không có nhạc. Nếu người dùng muốn nhạc gốc, dùng phương thức tạo nhạc được hệ thống cho phép; không tải hoặc tái tạo nhạc có bản quyền từ nguồn ngoài.

Mẫu [prompt phim](assets/PROMPT-VIDEO.txt) và [prompt hỏi người xem](assets/PROMPT-TUONG-TAC.txt).
