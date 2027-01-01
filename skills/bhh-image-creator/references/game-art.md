# Tài nguyên hình ảnh cho mọi thể loại game

Không mặc định dựa trên một game, IP, engine, góc nhìn hay độ phân giải cụ thể. Đọc tài liệu thiết kế hoặc loader của dự án nếu có; nếu chưa có, đề xuất thông số phác thảo và hỏi đúng một thông tin nếu bắt buộc.

## Chọn dạng hình theo mục tiêu

- Pixel art 2D: side-scroll, platformer, fighting, top-down RPG, metroidvania, roguelike; chọn độ phân giải gốc, bảng màu, anchor, số khung và tỉ lệ pixel.
- Minh họa 2D/2.5D: nhân vật, chân dung, turnaround, sprite pose, cảnh nền, lớp foreground/midground/background, map và hiệu ứng. Giữ tỉ lệ phối cảnh nhất quán.
- Isometric/3D concept: góc nhìn, ánh sáng, silhouette, model sheet, texture, UV reference, vật liệu; ảnh concept không phải mesh 3D, rig hoặc texture PBR đã kiểm chứng.
- Game UI: HUD, inventory, menu, icon, button states, typography, thanh HP, bản đồ nhỏ, safe area PC/mobile. Nếu có hệ UI hiện tại, giữ component, tỉ lệ và logic.
- VFX: đòn đánh, ánh sáng, lửa, nước, particle sheet; chọn blend và alpha theo engine. Không coi một frame là animation hoàn chỉnh.
- Environment: tileset, tilemap, parallax, interior/exterior, modular props; kiểm seam và kích thước ô nếu cần.

## Quy trình

1. Chốt engine/định dạng đích nếu cần (Unity, Godot, Unreal, web HTML/Canvas, Roblox, custom engine, v.v.), góc nhìn, phong cách, kích thước, ID và pivot.
2. Lập bảng tài nguyên và pose/action cần tạo. Dùng ảnh được phép hoặc công cụ tạo ảnh có quyền; không lấy sprite/game screenshot trái phép. Chọn từng bộ nhỏ kiểm chất lượng trước.
3. Kiểm tra alpha thật, lề và bounding box, đúng hướng và tỷ lệ, không chữ lỗi hoặc chi tiết trùng. Không ép sprite thành ảnh chính diện. Nếu cần animation, thống nhất pose, thứ tự khung, nhịp, pivot và bóng.
4. Sprite modular tùy chọn: đầu, thân/tay, chân hoặc bộ phận khác chỉ khi game thực sự cần. Ghi rõ tên/crop; không áp dụng bố cục cố định. Xác nhận lưới trước khi cắt.
5. Manifest sprite: `assets/sprites.example.json`, tọa độ left/top/right/bottom, không trùng tên, vùng crop không giao nhau, alpha không chạm biên. Quy đổi x4/x3/x2/x1 chỉ dùng khi người dùng cần bộ nhiều tỉ lệ; x4 là nguồn, không phóng bừa. Pixel art dùng nearest neighbor.
6. Với bộ game đầy đủ, phối hợp BHH Game Asset Studio. Không hứa build/nhập engine nếu chưa có loader và chưa chạy. Với 3D, nêu rõ có ảnh concept hay mesh/texture đã được render qua công cụ 3D phù hợp.

Kiểm tra kích thước, alpha, tên, pivot và hình ảnh thực tế; báo chính xác asset thiếu. Không tự phát hành hoặc dùng mô hình trả phí.
