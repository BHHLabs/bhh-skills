---
name: bhh-local-deployer
description: Chuẩn bị và vận hành AI Agent hoặc chatbot cục bộ trên Android Termux, Windows và Linux. Dùng khi cần kiểm tra môi trường, viết lệnh chạy/dừng, cấu hình dịch vụ, health check, log, sao lưu hoặc khôi phục một dự án đã có mã nguồn, ưu tiên chi phí thấp.
---

# BHH Local Deployer

## Kiểm tra dự án và thiết bị

1. Đọc hướng dẫn dự án, entrypoint, file phụ thuộc, cấu hình mẫu và dữ liệu cần bảo toàn. Xác nhận nền tảng từ công cụ hoặc lời người dùng hiện tại; không đoán đường dẫn theo máy khác.
2. Kiểm tra runtime thực có, dung lượng trống, bộ nhớ, cổng và dịch vụ liên quan. Phân biệt môi trường đang thao tác với thiết bị của người dùng.
3. Xác định một chế độ chạy đầu tiên: CLI, giao diện web localhost hoặc server đã được cho phép. Ưu tiên runtime có sẵn và phụ thuộc nhỏ.
4. Dùng [hướng dẫn môi trường](references/environments.md), [runbook mẫu](assets/runbook.template.md) và [cấu hình minh họa](assets/deployment.example.json). Điền lệnh từ mã nguồn thật trước khi chạy.
5. Nêu các biến còn thiếu nhưng hoàn thành phần chuẩn bị có thể làm. Nếu thiếu thiết bị đích, cung cấp lệnh chính xác để người dùng chạy và đánh dấu chưa kiểm chứng trên thiết bị đó.

## Chuẩn bị cấu hình

- Tách mã nguồn, cấu hình và dữ liệu runtime; không commit mật khẩu, token, DB thật hoặc log riêng tư.
- Dùng biến môi trường hoặc kho bí mật được môi trường hỗ trợ; chỉ tạo `.env.example` không chứa bí mật. Kiểm tra ứng dụng thật sự đọc các biến đó.
- Ưu tiên bind `127.0.0.1` cho thử nghiệm cục bộ. Chỉ mở LAN/Internet khi nằm trong yêu cầu; chuẩn bị xác thực, giới hạn truy cập và phương án dừng trước khi mở.
- Dùng virtual environment cho Python nếu dự án phù hợp; đọc lockfile và dùng đúng trình quản lý gói của dự án. Không tự thay nền tảng hoặc nâng phiên bản lớn để né lỗi.
- Kiểm tra cổng rảnh; không dừng tiến trình khác chỉ vì đang chiếm cổng. Chọn cổng khác hoặc xử lý đúng tiến trình đã xác định.

## Khởi chạy có thể kiểm chứng

1. Chạy chế độ foreground trước để thấy lỗi thật. Dùng lệnh của dự án, đường dẫn và biến môi trường đã kiểm tra; không dùng lệnh tải script rồi chạy trực tiếp.
2. Ghi lại PID/process handle, thư mục làm việc, cổng và đường dẫn log khi môi trường hỗ trợ. Không ghi giá trị bí mật.
3. Kiểm tra endpoint health nếu có; nếu không, chọn thao tác nhỏ phản ánh chức năng thật như mở trang và gửi truy vấn mẫu không riêng tư.
4. Phân biệt process sống, HTTP trả về, mô hình sẵn sàng và nhiệm vụ chạy thành công. HTTP 200 đơn lẻ không chứng minh chatbot trả lời đúng.
5. Nếu cần migrate dữ liệu, xem diff, sao lưu và phạm vi đã được phép trước khi chạy; tránh migrate phá hủy trên dữ liệu duy nhất.
6. Chỉ chuyển sang background hoặc service manager khi người dùng muốn vận hành lâu hơn và môi trường có khả năng hỗ trợ. Ghi giới hạn khi máy tắt, mất mạng hoặc hệ điều hành dừng ứng dụng.

## Thử nhanh trước khi chạy dài
Dùng dữ liệu giả và cổng loopback của đúng thiết bị. Kiểm tra lệnh khởi động và dừng, một truy vấn chức năng, log lỗi và phục hồi từ bản sao tách riêng. Termux không mặc định có systemd; khi thiếu dịch vụ nền, giữ chế độ chạy thủ công. Không mở cổng công khai chỉ để thử.

## Dừng, cập nhật và phục hồi

1. Dừng bằng cơ chế của ứng dụng hoặc Ctrl+C khi chạy foreground; chờ công việc và giao dịch đóng.
2. Với background, xác minh PID còn thuộc đúng ứng dụng rồi dùng graceful stop. Không dùng kill-all theo tên chung, kill cưỡng bức mặc định hay giải phóng cổng không kiểm tra chủ sở hữu.
3. Khi cập nhật, giữ bản cấu hình và dữ liệu, kiểm tra tương thích schema, ghi phiên bản có thể quay lại. Kiểm tra khôi phục bằng bản sao dùng thử khi dữ liệu là điểm rủi ro thực tế.
4. Sau khi dừng, kiểm tra tiến trình/cổng của ứng dụng đã đóng. Sau khi khôi phục, chạy lại thao tác chức năng đã chọn.
5. Không gọi khôi phục mã nguồn là khôi phục dữ liệu nếu schema hoặc DB đã thay đổi. Báo cụ thể phần đã phục hồi.

## Đầu ra bàn giao

Hoàn thiện runbook với môi trường đã xác minh, lệnh cài/chạy/dừng, cấu hình cần nhập, URL cục bộ, health check, log, backup/restore và kết quả thử. Ghi rõ chạy được ở đâu, chưa thử ở đâu và bước tiếp theo khi thiếu quyền hoặc thiết bị.

Ví dụ yêu cầu:

- “Dùng bhh-local-deployer chuẩn bị cách chạy chatbot Python này trên Termux, kèm cách dừng.”
- “Kiểm tra dự án chatbot PHP trên Windows/XAMPP và làm hướng dẫn chạy, sao lưu, khôi phục.”

## Giới hạn

Skill là quy trình triển khai; không chứa một chatbot server, mô hình AI hoặc dịch vụ 24/7. Chi phí mô hình và tài nguyên phụ thuộc lựa chọn thực tế. Không hứa chạy liên tục trên điện thoại, hoạt động khi thiết bị tắt hoặc tự có quyền vào máy người dùng.
