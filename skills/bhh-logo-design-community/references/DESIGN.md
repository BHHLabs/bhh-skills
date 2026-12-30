# Quy tắc thiết kế và kiểm thử

## Bản sắc
Wordmark phù hợp tên ngắn, khác biệt; monogram cho tên dài; biểu tượng cho favicon và app; combination cho thương hiệu mới; mascot/huy hiệu chỉ dùng khi phù hợp ngữ cảnh và có phiên bản giản lược. Tên dài và tiếng Việt cần kiểm dấu, khoảng cách chữ, đường cơ sở. Không ép chữ vào hình tròn chỉ để vừa.

## Cấu trúc
- Vẽ bằng viewBox hợp lý, ví dụ 0 0 256 256 cho biểu tượng; tránh giả gốc SVG bằng ảnh nhúng. Chọn đường cong có ít điểm điều khiển, tránh khe nhọn và nét quá mảnh.
- Cân bằng thị giác: hình tròn/nhọn đôi khi cần vượt đường căn một chút; cân bằng khối đặc/rỗng dựa vào mắt, không áp dụng tỷ lệ vàng máy móc.
- Bản đơn sắc vẫn phải diễn đạt ý tưởng. Giữ chỗ trống thực sự, tránh vẽ miếng trắng giả lỗ rỗng.
- Xuất bản cuối dùng chữ đã chuyển đường nét từ font có quyền dùng; lưu bản chỉnh sửa có font kèm nguồn riêng nếu được phép. Không tự nhận font có giấy phép nếu chưa kiểm.

## Kiểm bằng mắt
So sánh cùng kích thước với 2–4 dấu tham khảo hợp pháp, không chép. Lật ngang, thu nhỏ, xem trắng đen và nền ứng dụng. Rà dấu tiếng Việt, độ bám vùng an toàn của app icon, căn quang học và nét bị dính ở 16 px. Tách icon maskable riêng nếu làm PWA; thử mặt nạ tròn/vuông bo thực tế. Không thêm chữ dài vào icon nhỏ.

## Kích thước và biến thể đề xuất (đổi theo yêu cầu)
- Favicon: SVG biểu tượng nhỏ, PNG 16/32/48; ICO nếu renderer hỗ trợ thật.
- App/PWA: PNG 192/512; maskable riêng, phần quan trọng nằm trong vòng tròn an toàn 80% cạnh theo chuẩn icon maskable; kiểm trên môi trường đích.
- Avatar: 512×512; ảnh bìa độc lập nếu yêu cầu.
- Web: SVG ngang/dọc, PNG nền trong suốt; bộ màu HEX/RGB; không bịa CMYK/Pantone chưa quy đổi bằng profile thực.
- Quy chuẩn: khoảng trống theo đơn vị hình trong logo, mức tối thiểu dựa trên kiểm ảnh thật, màu nền cho phép và cách không dùng.

## Mẫu brief
Tên | Mục đích | Người xem | Định vị | Nơi dùng | Điều cần giữ | Điều cần tránh | Phương án được chọn.
