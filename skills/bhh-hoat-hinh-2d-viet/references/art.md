# Dựng hoạt hình từ ảnh minh họa thật

Phối hợp [BHH Image Creator](https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-image-creator/SKILL.md) để tạo nền, nhân vật và đạo cụ bằng công cụ tạo ảnh hợp lệ. Nếu user muốn tranh đẹp, không dùng hình khối mẫu thay ảnh thật khi có công cụ phù hợp. Giữ ảnh gốc, nguồn, giấy phép và đặc điểm nhân vật; không tự tải ảnh game hoặc gửi tư liệu riêng tư đến nhà cung cấp ngoài.

## Bộ ảnh cho một dự án

- Nền và cảnh theo shot, không chữ; bố trí chỗ đặt chân và phụ đề.
- Nhân vật PNG/WebP alpha thật, cùng tỉ lệ, hướng, pivot chân; idle/talk cùng vị trí. Tạo pose riêng nếu cần động tác khác; một sprite không tự có rig hay nhiều khung chạy.
- Đạo cụ, lớp gần/xa dùng ảnh riêng, có alpha nếu không là nền. Kiểm thực tế trên nền sáng/tối. Các tham chiếu là file tương đối trong thư mục dự án, không URL.
- Dùng ảnh đủ độ phân giải, ưu tiên 720/1080 cho khung dọc. Renderer ghép tại độ phân giải đầu ra, nhưng ảnh nguồn quá nhỏ vẫn có thể bị phóng.

## JSON

Mở [mẫu hoạt hình bằng tranh](../assets/mau-art.json). `assets` ánh xạ ID ảnh tới đường dẫn PNG/JPEG/WebP tương đối; tối đa 48 ảnh, mỗi ảnh 20 MB/16M pixel, tổng 80 MB/40M pixel. Không chấp nhận đường dẫn ra ngoài thư mục, ảnh nhiều khung, sprite hoàn toàn không alpha/không có pixel nhìn thấy.

`actors`: ngoài màu cũ có `sprite`, `talk_sprite` tùy chọn và `sprite_height` 60–350 (đơn vị khung chuẩn 360×640). Nếu có talk sprite, giai đoạn đang nói sẽ chuyển nhanh giữa trạng thái idle/talk theo cue, không phải lip-sync âm vị. Nếu không có, nhân vật vẫn là ảnh tĩnh có chuyển động vị trí/camera.

`scenes`: `setting:"custom"`, `background_asset` trỏ tới nền. Có thể giữ các setting cũ. `layers`: tối đa 20, mỗi layer có asset, role (background/behind/front), x/y (pivot chân), target_x (tiến dần theo thời gian), height, depth (-1..1), opacity (0..1). Tách thành lớp để tạo parallax. Cảnh ảnh tùy chỉnh có thể trộn với cảnh code cũ.

## Thực thi

```bash
python scripts/render.py assets/mau-art.json --validate
python scripts/render.py assets/mau-art.json --preview 1 --out preview.png
python scripts/voice.py assets/mau-art.json --engine vieneu-nano --out-dir art-build --render --width 720
```

Cài TTS, tải model lần đầu nếu đồng ý theo [tts.md](tts.md). Thư mục đầu ra tự sao chép ảnh được tham chiếu để timeline chạy độc lập. Không ghi đè ảnh/clip gốc. Xem hình đầu/giữa/cuối, hiệu ứng chuyển động, chữ phụ đề và nghe toàn bộ trước bàn giao. Bản mẫu chợ nổi là tranh nguyên bản tạo bằng công cụ hình ảnh, không sử dụng IP hoặc sprite game bên ngoài.

Ngang 16:9: nền ngang và sprite alpha; dùng bố cục riêng, không kéo giãn khung dọc. Ba sprite mouth_poses phải cùng thiết kế; hỗ trợ attachment_track cho đạo cụ.
