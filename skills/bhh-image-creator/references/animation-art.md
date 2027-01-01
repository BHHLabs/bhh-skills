# Hình ảnh đồng nhất cho hoạt hình 2D/2.5D

Dùng khi tạo tranh minh họa, nhân vật, đạo cụ hoặc sprite cho phim. Nếu skill BHH Hoạt Hình 2D/2.5D Việt đã có, xuất bộ ảnh theo manifest để renderer nhận trực tiếp.

1. Chốt art direction, chiều dọc/ngang, shot list, màu chủ đạo và continuity sheet. Nhân vật cần định danh, trang phục, khuôn mặt, vóc dáng và tỉ lệ; dùng ảnh tham chiếu nếu công cụ hỗ trợ, không trông chờ seed.
2. Tạo nền **không có nhân vật** và đủ chỗ đặt chân; tránh chữ, watermark, khung thừa. Đối với parallax tách foreground, midground, background, đạo cụ.
3. Vẽ mỗi nhân vật và pose trên alpha thật. Tạo trạng thái miệng nghỉ/nói cùng khung, pivot chân, kích thước, hướng và silhouette. Chỉ thay vùng được yêu cầu; không đổi cả trang phục/nhân dạng. Nếu cần đi/chạy/nhảy/vẫy tay, tạo chuỗi pose có cùng pivot và canvas, ví dụ 4–8 khung đi bộ đủ bước chạm đất/chuyển chân, kiểm khác biệt bàn chân; đặt tên walk-1, walk-2..., không đổi trang phục. Nếu tool chỉ tạo ảnh tĩnh, ghi rõ sprite pose và không hứa chuyển động tự nhiên.
4. Kiểm tra ảnh thực tế ở nền sáng và tối, tỷ lệ, mắt/tay/chân, phối cảnh, crop, khoảng trống cho phụ đề. Không chấp nhận checkerboard vẽ vào ảnh. Nếu có công cụ tạo ảnh tốt, không thay bằng hình khối sơ sài. Khi chưa có công cụ, báo rõ hoặc dùng ảnh được phép.
5. Ghi nguồn, phiên bản, giấy phép/quyền sử dụng và ghi công. Dùng `scripts/prepare_animation_assets.py INPUT.json OUTPUT_DIR` với [mẫu](../assets/animation.example.json) để chuẩn hóa manifest, kiểm alpha và sao chép an toàn. Không tự chỉnh ảnh gốc.
6. Bàn giao nền, nhân vật (idle/talk), đạo cụ, foreground, preview, JSON ánh xạ tài nguyên. Trong dự án hoạt hình, dùng trường `assets`, `background_asset`, `sprite`, `talk_sprite` `animations`, `action_track`, `keyframes` và `layers`; xem [skill hoạt hình](https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-hoat-hinh-2d-viet/SKILL.md).

Mỗi nền/pose là một ảnh độc lập có quyền sử dụng. Không tự clone danh tính/giọng người thật hay chuyển tài sản riêng tư sang dịch vụ ngoài trái phép.
