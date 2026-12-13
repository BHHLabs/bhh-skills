# Ví dụ yêu cầu bằng tiếng Việt

Các ví dụ không tự khởi chạy công cụ hoặc xác nhận quyền truy cập. Thay đường dẫn, tên dự án và nguồn bằng dữ liệu thật của bạn. Khi host có cơ chế chọn skill, chọn đúng tên trước khi giao việc.

## 1. Điều phối dự án

> Dùng bhh-agent-orchestrator để xây chatbot hỏi đáp từ thư mục docs của dự án hiện tại. Kiểm tra công cụ đang có, chia việc theo phụ thuộc, làm tới bản chạy thử cục bộ và kiểm chứng các câu hỏi chính. Ưu tiên công cụ sẵn có, ghi rõ phần chưa có dữ liệu.

> Tiếp tục dự án từ bảng nhiệm vụ này. Đối chiếu trạng thái với file thật rồi thực hiện phần còn dang dở trong phạm vi quyền đã giao.

## 2. Kết nối công cụ

> Dùng bhh-tool-integrator đọc tài liệu API và mã nguồn này, thêm chức năng tra cứu trạng thái đơn hàng. Giữ kiểm tra quyền sở hữu đơn ở phía server và viết ví dụ lỗi không tìm thấy, hết hạn xác thực, timeout.

> Công cụ tạo yêu cầu bị timeout sau khi gửi. Xem request ID và cơ chế chống trùng thực có, đối soát trạng thái trước khi quyết định gửi lại.

## 3. Bộ nhớ dự án

> Dùng bhh-memory-manager lưu các quyết định kỹ thuật đã được tôi chốt trong phiên này vào nơi lưu của dự án. Ghi nguồn, trạng thái xác minh và phiên bản; đọc lại để kiểm tra.

> Khôi phục việc đang làm từ bộ nhớ demo. Dữ kiện đã hết hạn cần đối chiếu lại; đừng tự đánh dấu việc chưa kiểm tra là hoàn thành.

## 4. Trả lời theo tài liệu

> Dùng bhh-knowledge-grounding chuẩn hóa FAQ tôi gửi, tạo dữ liệu tìm kiếm cục bộ và trả lời câu hỏi có dẫn tên tài liệu/phần. Chưa sử dụng dịch vụ embedding trả phí.

> Hai chính sách có ngày cập nhật khác nhau. Đối chiếu hiệu lực, thẩm quyền và phạm vi áp dụng, rồi chỉ ra câu trả lời nào có đủ chứng cứ.

## 5. Thiết kế chatbot

> Dùng bhh-chatbot-designer tạo chatbot tư vấn tiếng Việt cho cửa hàng của tôi. Trước tiên dùng danh mục và chính sách tôi đã cung cấp; chỗ nào thiếu thì ghi rõ. Bàn giao hướng dẫn bot, intent, cách chuyển người hỗ trợ và các hội thoại mẫu.

> Bot đang hỏi lại thông tin khách đã nhập. Thiết kế lại cách giữ slot, cho phép sửa thông tin và dừng hỏi khi không có công cụ sử dụng dữ liệu đó.

## 6. Sửa lỗi Agent

> Dùng bhh-agent-debugger tìm nguyên nhân bot trả lời khác tài liệu. Đây là prompt, đoạn truy xuất và đầu ra đã che thông tin riêng. Tái hiện, sửa phần liên quan và chạy lại ca gây lỗi.

> Bản chạy Termux báo Permission denied. Kiểm tra đường dẫn, runtime và log hiện có, sửa trong thư mục dự án và xác nhận lệnh chạy lại; giữ các thay đổi chưa lưu của tôi.

## 7. Kiểm thử chất lượng

> Dùng bhh-agent-evaluator chọn các ca phù hợp từ bộ mẫu để kiểm tra bot này. Ghi trước tiêu chí đạt, chạy bằng fixture và lưu đầu ra thật. Ca thiếu runtime ghi not_run.

> So sánh hai phiên bản prompt trên cùng bộ câu hỏi và tài liệu. Phân biệt lỗi bám nguồn, lỗi gọi công cụ và lỗi thiết kế hội thoại; không tự chấm đạt khi chưa có kết quả.

## 8. Chạy cục bộ

> Dùng bhh-local-deployer kiểm tra dự án Python hiện tại và chuẩn bị chạy trên Windows. Tạo hướng dẫn đúng PowerShell, kèm lệnh chạy/dừng, kiểm tra chức năng, log và sao lưu.

> Tôi dùng Termux và muốn chạy bản thử localhost. Kiểm tra runtime đang có, cài đúng phụ thuộc cần thiết trong phạm vi dự án, chạy foreground trước và cho tôi cách dừng.

## Một yêu cầu phối hợp nhiều skill

> Xây bản thử chatbot tiếng Việt từ tài liệu dự án. Dùng bhh-agent-orchestrator để điều phối, bhh-chatbot-designer để thiết kế hội thoại, bhh-knowledge-grounding để xử lý tài liệu, bhh-memory-manager để giữ quyết định, bhh-tool-integrator khi cần nối công cụ, bhh-agent-evaluator để kiểm tra và bhh-local-deployer để bàn giao cách chạy/dừng. Nếu gặp lỗi, dùng bhh-agent-debugger. Chỉ dùng khả năng thực có, không tự mua dịch vụ và ghi rõ phần đã kiểm chứng.
