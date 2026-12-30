---
name: bhh-game-asset-studio
description: "Vẽ và đóng gói tài nguyên hình ảnh game 2D/2.5D: sprite nhân vật tách đầu/tóc/thân/tay/chân, animation các frame, NPC/quái/boss, vũ khí, vật phẩm, icon kỹ năng, VFX, tileset, map và UI. Thiết kế đồng bộ style, pivot, ID và xuất PNG x1–x4/atlas theo engine; không viết logic game hoặc cam kết model 3D."
metadata:
  version: "1.0.0"
  scope: "game-art-production-and-export"
---

# BHH Game Asset Studio

## 1. Chốt hợp đồng asset
- Đọc loader/importer và asset mẫu hợp lệ của game trước khi tạo, hoặc ghi giả định nếu là dự án mới. Chốt engine (Unity/Godot/Phaser/custom), camera (ngang/top-down/isometric), kích thước hiển thị, pixel art hay anime HD, palette, độ dày nét, nguồn sáng, pivot, hướng nhìn, khung animation, ID và thư mục. Không lấy kích cỡ concept làm kích cỡ sprite trong game.
- Chọn nhóm tài nguyên trong [hướng dẫn game art](references/art-pipeline.md): nhân vật/part, hoạt ảnh, vật phẩm, VFX, tileset/map, nền/parallax, UI. Không tự mở rộng danh sách. Dùng [brief mẫu](assets/brief.md) nếu cần đồng bộ nhiều nhóm.

## 2. Tạo hình thật
- Lập mẫu gốc và danh sách asset theo ID, góc nhìn, khớp, kích thước và trạng thái. Duyệt một mẫu đủ đại diện trước khi làm cả loạt nếu chi phí hoặc chỉnh lại lớn.
- Dùng công cụ tạo/chỉnh ảnh thật khả dụng, tôn trọng quyền và ngân sách. Không tự dùng API trả phí, không tải asset riêng tư ra dịch vụ chưa được phép. Nếu không có công cụ tạo ảnh, nói rõ, chỉ cung cấp brief/prompt hoặc thực hiện xử lý ảnh người dùng cung cấp; pixel art vẽ bằng mã chỉ khi phù hợp với nhu cầu thực tế. Không lấy hình học tạm thay asset đã yêu cầu.
- Nhân vật modular: tách đầu, tóc trước/sau nếu cần, áo/thân, tay, chân, vũ khí và hiệu ứng, cùng tỉ lệ/khớp. Pose và góc xoay nhất quán. Không cắt thành part tùy tiện từ ảnh nguyên người; lưu pivot và thứ tự vẽ thực nghiệm. Một mẫu ghép lại được mới nhân rộng.
- Hoạt ảnh: chọn idle, walk/run, jump, attack, skill, hurt, death theo game. Chốt thời lượng từng frame, loop và hướng. Giữ anchor chân/tâm, không nhảy frame do trim. VFX tách riêng khỏi thân, phân vai charge/projectile/hit/loop/finish, tránh che gameplay.
- Kiểm alpha thật, nhận diện asset ở kích thước thực, màu, silhouette, seam tileset, sự nhất quán giữa frame; xem lại preview chuyển động nếu có công cụ. Không đoán các pivot từ ảnh thiếu bằng chứng.

## 3. Đóng gói
- Khi source là PNG x4 đã chuẩn hóa, mỗi ID có canvas chia hết cho 4 và pivot xác định, dùng `python scripts/pack.py assets/spec.example.json --out output-new` từ thư mục skill. Pillow cần có sẵn; đọc [định dạng](references/export.md). Helper xuất folder theo nhóm / x1,x2,x3,x4 / 1.png, 2.png… và manifest. x4 100%, x3 75%, x2 50%, x1 25%. Pixel art nearest, HD Lanczos, giữ canvas và alpha; không tự làm mờ pixel hoặc scale từ bản nhỏ.
- Không thay đổi ảnh gốc. Phân biệt pixel/frame/part/pivot, atlas packing và dữ liệu animation hoặc collision của engine; helper chỉ đóng gói ảnh rời và pivot, không tạo engine animation, rig, atlas, collision hay model 3D. Với atlas, dùng công cụ thật của engine và kiểm import.
- Kiểm file, số lượng, ID, kích thước, SHA, nhìn trực tiếp bản render; chạy thử một asset trong loader đích nếu được phép. Nêu phần chưa kiểm trong game, không gọi ảnh concept là asset tích hợp thành công.

Vẽ ảnh độc lập không theo hợp đồng game → Image Creator; logo/thương hiệu → Logo Design; game logic → Developer Workflow hoặc skill game thích hợp nếu có.
