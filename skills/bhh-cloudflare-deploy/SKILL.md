---
name: bhh-cloudflare-deploy
description: "Chuẩn bị, triển khai và rà lỗi website trên Cloudflare Pages hoặc Workers Static Assets, kể cả không cần GitHub; cấu hình domain HTTPS, Worker API, D1/KV, admin, Access, DNS, preview và rollback. Dùng khi trọng tâm là triển khai Cloudflare, không thay skill thiết kế website hoặc local deploy."
metadata:
  version: "1.0.0"
  scope: "cloudflare-web-deployment"
---

# BHH Cloudflare Deploy

1. Xác định tài khoản/dự án/domain được phép, trạng thái website, stack, nơi build và dữ liệu cần bảo toàn. Đọc tài liệu Cloudflare hiện hành: [nguồn](references/deploy.md). Không mặc định giao diện dashboard, gói miễn phí, version CLI hoặc giới hạn còn giống lần trước.
2. Chọn đường triển khai: website tĩnh mới → Workers Static Assets theo khuyến nghị hiện hành; Pages dự án hiện có → giữ Pages, Direct Upload/Git theo cấu hình dự án. Backend PHP/MySQL không chạy trực tiếp như Worker; cần backend phù hợp hoặc host riêng. API CRUD/admin cần Worker server-side và DB/permission thật, không dựa vào ẩn đường dẫn hoặc mật khẩu trong JS.
3. Build local trước. Kiểm thư mục publish bằng `python scripts/preflight.py assets/demo --method pages-dashboard` hoặc mode tương ứng. Helper chỉ quét tên tệp nhạy cảm thường gặp, symlink, kích thước/số tệp và index.html; không upload, không đọc nội dung, không cấp quyền hoặc chứng minh không có secret. Xem kỹ diff build, nội dung bundle và .gitignore; không upload source thừa.
4. Nếu có admin: dùng quyền xác thực server/Access và kiểm mỗi API nhạy cảm. Tách môi trường preview và production, dùng dữ liệu giả, bind DB khác, tạo secret bằng cơ chế Cloudflare, không dán token vào chat, HTML/JS hoặc repo. Backend public read có CORS phù hợp; admin write cần auth, CSRF khi dùng cookie, validation, parameterized query, chống gửi lặp. Không dùng trang admin công khai không bảo vệ.
5. Kiểm preview thực, domain và HTTPS trước khi production. Chỉ deploy/migrate/đổi DNS khi đã được người dùng cấp quyền đúng mục tiêu; không xóa MX/TXT/mail hay thay nameserver ngoài yêu cầu. Giữ sơ đồ record cũ và đường rollback. Nếu thiếu quyền, bàn giao chính xác bước dashboard/CLI cần thực hiện. Không mua hoặc nâng cấp gói.
6. Sau deploy thật, mở URL mới, kiểm HTTP/HTTPS, route, asset, API health, auth và chức năng chính với fixture. Ghi deployment ID/version, phiên bản cấu hình và DB migration. Rollback code không tự rollback dữ liệu D1/KV; ghi riêng phương án dữ liệu và kiểm backup trước thao tác có rủi ro.
7. Bàn giao URL đã kiểm, môi trường, file/folder cần upload, ràng buộc, ảnh/bằng chứng không có secret, kiểm tra thực tế và phần chưa làm. Không báo thành công từ màn hình preview/local nếu chưa xác minh production.

Xây giao diện web → Web Studio; kiểm lỗi giao diện đã tồn tại → Web QA; chạy local Windows/Linux/Termux → Local Deployer nếu các skill có sẵn.
