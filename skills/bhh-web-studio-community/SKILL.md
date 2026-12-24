---
name: bhh-web-studio-community
description: "Thiết kế web responsive và kiểm thử luồng người dùng. Phiên bản Community miễn phí của BHH Labs; Responsive web design, implementation and user-flow checks."
---

# BHH Web Studio Community

v1.0.0 · BHH Labs

## Phạm vi
Thiết kế web, giao diện và luồng nghiệp vụ cho dự án được phép chỉnh. Bản Community độc lập; không chứa mã riêng hoặc mẫu trả phí.

## Quy trình
1. Xác định đối tượng, thiết bị, mục đích chính, tác vụ ưu tiên, nội dung bắt buộc và stack hiện có. Tận dụng cấu trúc dự án, không đổi nền tảng vô cớ.
2. Xây hệ màu, phân cấp chữ, khoảng cách, trạng thái nút, bàn phím, tương phản, văn bản thay thế và bố cục mobile trước. Ưu tiên HTML/CSS/JS tách biệt khi phù hợp. Nếu mục menu là trang độc lập, sử dụng URL thực và giữ liên kết cũ bằng đường dẫn tương thích.
3. Hoàn thiện luồng chính và trạng thái trống, tải, lỗi, thành công. Với biểu mẫu, kiểm dữ liệu ở máy chủ nếu có; không tin quyền từ giao diện. Không nhúng khoá bí mật vào frontend. Không tự thêm thu phí, theo dõi hay API trả phí.
4. Thử ở màn hình hẹp/rộng, điều hướng, bàn phím, sao chép, nút Back, trạng thái đăng nhập theo vai trò, gửi hai lần, reload và phục hồi dữ liệu nếu có. Dùng dữ liệu giả lập, tránh đơn hàng/thanh toán thật ngoài phạm vi.
5. Rà lỗi console và mạng, chặn tràn ngang, kiểm tra link/ảnh và chữ Việt. Sửa rồi thử lại. Ghi rõ khác biệt giữa test tĩnh, môi trường preview và trình duyệt/thiết bị thật.
6. Báo tệp thay đổi, ảnh hoặc đường dẫn kiểm tra nếu có, hành vi còn thiếu và cách chạy. Không gọi bản triển khai thành công nếu chưa kiểm tra nguồn đang phát hành.

## Ca thử thủ công
Web thiệp giả lập: tạo thiệp với nội dung Unicode dài, sao chép link, mở ở phiên khác, kiểm tra nút quay về. Nếu dữ liệu cần backend, phải nói rõ cách lưu và quyền; không tự khẳng định link hoạt động chỉ vì có URL.
