# Tình huống điều phối

Các ví dụ dưới đây là giả lập, không phản ánh tác vụ hoặc tài khoản thật.

## Dự án có hai phần độc lập

Yêu cầu mẫu: tạo chatbot FAQ từ một tài liệu, có giao diện chạy cục bộ.
Cho phép đọc tài liệu, tạo mã và chạy thử cục bộ trong thư mục dự án.

- Giao một agent phân tích nguồn và tạo tập câu hỏi; giao agent khác xây giao diện từ hợp đồng dữ liệu đã thống nhất.
- Tách vùng ghi `knowledge/` và `ui/`; agent điều phối sở hữu file cấu hình chung.
- Chờ tập câu hỏi và giao diện hoàn thành trước bước tích hợp.
- Chỉ kết luận bot trả lời đúng FAQ sau khi chạy các câu hỏi với bản nguồn cụ thể.

Nếu chỉ có một agent, thực hiện tuần tự cùng tiêu chí. Không giả báo đã giao hai tiến trình.

## Hai agent cần sửa cùng file

Chọn một người sở hữu file và chuyển phần đề xuất của người còn lại thành bản vá riêng.
Nếu đã có hai thay đổi, đọc diff và giải quyết theo mục tiêu; không ghi đè cả file bằng bản trả về cuối cùng.
Chỉ kiểm tra lại các hành vi có thể chịu ảnh hưởng của phần tích hợp.

## Tiếp tục từ task-board

1. Kiểm tra `example_only`; không dùng file ví dụ làm trạng thái công việc thật.
2. Đối chiếu `goal`, `scope` và `authorization` với yêu cầu hiện tại.
3. Kiểm tra tài nguyên đầu vào còn tồn tại và bằng chứng cũ còn áp dụng.
4. Nếu việc ghi bên ngoài chưa rõ kết quả, đối soát trước khi chạy tiếp.
5. Mở lại việc `done` chỉ khi có bằng chứng nó không còn thỏa tiêu chí.

## Tạo tài nguyên bị timeout

Ví dụ: công cụ tạo một bản ghi trả timeout, chưa biết phía đích đã tạo hay chưa.
Lưu request ID nếu có; truy vấn bằng ID hoặc khóa chống trùng và so sánh payload.
Nếu đã có đúng tài nguyên, ghi nhận kết quả và kiểm chứng; không tạo bản thứ hai.
Nếu chưa chắc chắn do dữ liệu phía đích cập nhật chậm, dùng khoảng chờ hữu hạn theo tài liệu dịch vụ.
Hết giới hạn mà vẫn không rõ, ghi `needs_verification` và nêu cách kiểm tra tiếp.

## Không có công cụ hoặc quyền bị chặn

Hoàn thiện nội dung, hợp đồng, bản vá hoặc hướng dẫn có thể kiểm tra được trong phạm vi hiện tại.
Nêu chính xác hành động chưa làm được và điều cần để tiếp tục.
Không bịa ID, log hoặc liên kết; không thay quyền, tìm tài khoản khác hay đổi kênh để vượt lệnh chặn.

## Các trường quan trọng trong mẫu

| Trường | Cách dùng |
|---|---|
| `example_only` | Đổi thành `false` sau khi thay toàn bộ dữ liệu ví dụ bằng dữ liệu tác vụ thật |
| `scope` | Nêu tài nguyên được tác động và giới hạn; không tự cấp thêm quyền |
| `authorization` | Ghi nguồn yêu cầu để đối chiếu, không lưu token hoặc coi như giấy phép vĩnh viễn |
| `capabilities` | Ghi khả năng đã quan sát, không suy đoán từ tên môi trường |
| `depends_on` | Chỉ chứa ID việc có thật; không tạo vòng phụ thuộc |
| `evidence` | Chứa đường dẫn, ID hoặc kết quả kiểm tra đã quan sát, tránh bí mật |
| `next_action` | Nêu bước cụ thể để tiếp tục hoặc gỡ chặn |
