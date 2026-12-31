---
name: bhh-hoat-hinh-2d-viet
description: Lập kịch bản và dựng MP4 hoạt hình 2D dọc 9:16 bằng mã, ưu tiên cảnh đời sống Việt, nhân vật nhất quán, chuyển động có mốc và phụ đề tiếng Việt. Dùng khi người dùng muốn clip kể chuyện TikTok/Reels/Shorts 2D hoặc mẫu hoạt hình chạy cục bộ miễn phí. Không dùng để tạo video người thật, bắt chước giọng chưa được phép hoặc sản xuất 3D.
metadata:
  version: 0.1.0
  author: BHH Labs
---

# BHH Hoạt Hình 2D Việt

Skill độc lập tham khảo quy trình của [Hoạt hình 2D Việt](https://github.com/lvhoang90/hoat-hinh-2d-viet) của Lương Việt Hoàng. Renderer kèm theo do BHH Labs triển khai riêng bằng Python, Pillow và FFmpeg; không đi kèm mã, hình hoặc nhạc của kho tham khảo. Xem [ghi công](references/credit.md).

## Chọn chế độ

- **Kịch bản:** giao lời kể và storyboard nếu người dùng chỉ muốn kế hoạch.
- **Dựng mẫu:** chạy renderer để giao MP4 thật có hình chuyển động và phụ đề.
- **Dựng có giọng:** chỉ dùng giọng người dùng cung cấp hoặc giọng tổng hợp được phép; không tự tải mô hình hoặc gửi dữ liệu đến dịch vụ ngoài khi chưa được phép. Không hứa đồng bộ từng từ nếu chưa căn mốc theo âm thanh thật.
- Nếu cần nhân vật/bối cảnh ngoài 5 mẫu có sẵn, bổ sung mã vẽ và kiểm thử; không coi bản mẫu như giới hạn sáng tạo.

## Quy trình thực tế

1. Chốt mục đích, người xem, câu chuyện, thời lượng, tỷ lệ, phong cách, giọng và có/không nhạc. Một tình huống dễ hiểu trong đầu clip; cho hành động dẫn chuyện, không chỉ chép phụ đề lên khung tĩnh.
2. Viết JSON theo [schema](references/timeline.md), dựa trên [mẫu](assets/mau.json). Khóa định danh và bảng màu nhân vật qua các cảnh; mô tả cảnh, chuyển động, biểu cảm, câu thoại.
3. Kiểm tra: `python scripts/render.py assets/mau.json --validate`.
4. Xem hình ở đầu, giữa, cuối: `python scripts/render.py assets/mau.json --preview 4 --out preview.png`. Sửa nếu che mặt, sai chữ, tràn vùng an toàn.
5. Có giọng: đo độ dài thực tế và điều chỉnh thời lượng/cue của từng cảnh theo lời đã nghe; lưu lại bản phụ đề. Đọc phần âm thanh trong [timeline](references/timeline.md).
6. Dựng: `python scripts/render.py assets/mau.json --out clip.mp4 --width 720 --fps 24`. Có giọng hợp lệ thì thêm `--audio voice.wav`. Chọn 1080 nếu môi trường cho phép.
7. Kiểm tra FFprobe: khung dọc, thời lượng, FPS, codec, số luồng video/audio; xem nhiều khung, nghe đầy đủ nếu có giọng. Giao MP4 và nói rõ kết quả thật: đây là bản không tiếng hay đã có giọng, những gì chưa kiểm thử. Không ghi đè file đầu ra.
8. Chỉ chuẩn bị bản đăng, không tự phát hành. Tin thực tế phải có nguồn chính thống và ngày cụ thể; phân biệt cảnh minh họa với footage thật. Nếu nền tảng yêu cầu, ghi nhãn nội dung AI.

## Chạy cục bộ

Xem [hướng dẫn cài đặt](README.md) cho Codex, Claude Code và máy tính. Python 3.10+, Pillow (requirements.txt), FFmpeg/FFprobe và font Unicode tiếng Việt; tham khảo lệnh trong [timeline](references/timeline.md). Không cần API trả phí. Bản mẫu không có nhạc. Nếu người dùng muốn nhạc gốc, dùng phương thức tạo nhạc được hệ thống cho phép; không tải hoặc tái tạo nhạc có bản quyền từ nguồn ngoài.
