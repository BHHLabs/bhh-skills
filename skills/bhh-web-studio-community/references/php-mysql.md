# PHP và MySQL/MariaDB

## Nền tảng
- Kiểm `php -v`, extension PDO MySQL, bộ máy DB, hosting và mức hỗ trợ tại [PHP supported versions](https://www.php.net/supported-versions.php). Có thể phát triển/test trên môi trường cũ để tương thích, nhưng không coi phiên bản hết hỗ trợ là cấu hình an toàn để mở Internet. Lập kế hoạch nâng cấp và kiểm thử, không tự nâng hệ thống đang chạy.
- Static Pages không thực thi PHP. Dùng Apache/Nginx/PHP-FPM hoặc hosting PHP phù hợp; XAMPP để thử local. Không mở mạng công cộng mặc định.
- Nếu có dự án PHP/Laravel, giữ stack và style code hiện tại, kiểm Composer/PHP requirements, tài liệu phiên bản cụ thể.

## Thiết kế dữ liệu và luồng
- Tách public webroot, config/env nằm ngoài public root; không commit thông tin kết nối DB. Schema utf8mb4, khoá chính/ngoại, unique khi phù hợp; transaction cho thay đổi nhiều bước, sao lưu trước migration.
- PDO prepared statements/bind giá trị nhập; whitelist tên cột/sắp xếp vì placeholder không bind identifier. [PDO prepare](https://www.php.net/manual/en/pdo.prepare.php).
- Validate server-side; thoát HTML bằng htmlspecialchars theo ngữ cảnh; CSRF token phù hợp, session strict mode/cookie flags phù hợp HTTPS, đổi session ID sau đăng nhập; [session management](https://www.php.net/manual/en/features.session.security.management.php).
- Mật khẩu dùng [password_hash](https://www.php.net/manual/en/function.password-hash.php) và [password_verify](https://www.php.net/manual/en/function.password-verify.php), không lưu plaintext. Quyền truy cập theo tài nguyên và vai trò kiểm tại server, không chỉ ẩn nút. 
- Upload giới hạn dung lượng, kiểm MIME thật/đuôi, tên tạo bởi server, ngăn thực thi và directory traversal; lỗi không lộ bí mật. Không gửi info nhạy cảm tới dịch vụ thứ ba.
- Giao diện mua hàng: đơn, địa chỉ, giá, tồn kho, thanh toán thử nghiệm tách riêng; giá do server tính, chống gửi lặp. Không tạo giao dịch thật.

## Nghiệm thu
`php -l` từng tệp PHP là kiểm cú pháp, không phải xác nhận luồng. Dùng DB giả để thử tạo/sửa, từ chối quyền, SQL input, CSRF, XSS output, double submit, reload, backup/rollback; nếu không có DB/PHP, ghi rõ chưa chạy. Bàn giao schema/migration, tệp cấu hình ví dụ không bí mật và hướng dẫn chạy.

## Danh sách và phân trang
Với danh sách có trang số, truy vấn COUNT và trang dữ liệu dùng cùng điều kiện lọc/quyền; sort whitelist với ID làm khóa phụ, giới hạn page size, bind LIMIT/OFFSET bằng PDO::PARAM_INT. Với cursor, xác minh token và quyền ở mỗi request, dùng thứ tự có khóa duy nhất; không giả tổng số trang. Xem [logic phân trang](pagination.md).
