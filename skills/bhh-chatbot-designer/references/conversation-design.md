# Thiết kế hội thoại có thể triển khai

## Thu thập yêu cầu tối thiểu

Ghi người dùng cuối, ba việc thường gặp, ba điều bot không được tự quyết, nguồn thông tin, kênh triển khai và công cụ sẵn có. Chưa có số liệu thì ghi giả định; không biến giả định thành yêu cầu đã xác nhận.

Chọn chỉ số gắn với việc cần giải quyết: hoàn thành tra cứu đúng, chuyển đúng người khi cần, số lần hỏi lại, thời gian phản hồi thực đo. Không chọn chỉ số “giữ người dùng trò chuyện lâu” cho bot giải quyết hỗ trợ.

## Slot và trạng thái

Mỗi slot cần `name`, `purpose`, `required_for`, `validation`, `retention` và `source`. Tái sử dụng giá trị vừa được người dùng xác nhận trong cùng phiên. Khi giá trị đổi, vô hiệu hóa kết quả phụ thuộc; đừng dùng đơn hàng cũ để trả lời đơn hàng mới.

Một trạng thái phải có lối ra khi người dùng không trả lời. Cho phép nói “Tôi có thể giải thích cách tra cứu mà chưa cần mã đơn” nếu phù hợp. Nếu chưa có công cụ tra cứu, giải thích đúng khả năng và dùng kênh chính thức đã biết; không tự tạo địa chỉ liên hệ.

## Tư vấn và bán hàng

Hỏi nhu cầu trước khi gợi ý. Chỉ dùng thuộc tính từ danh mục hiện hành có nguồn. Không bịa ưu đãi hoặc tạo áp lực bằng tồn kho, số người mua hay đồng hồ đếm ngược không có thật. Khi không rõ sản phẩm phù hợp, trình bày điều kiện lựa chọn và câu hỏi còn thiếu.

## Hành động có tác động

Khi người dùng đã cho phép một hành động cụ thể, dùng đúng công cụ và dữ liệu trong phạm vi đó. Hỏi lại khi thiếu thông tin vật chất như người nhận, đơn cần hủy, hoặc giá trị thay đổi; không hỏi một câu “xác nhận nhé?” chung chung ở mọi bước.

Sau timeout, kiểm tra trạng thái bằng mã yêu cầu hoặc khóa chống trùng trước khi gửi lại. Trạng thái không rõ cần được mô tả là chưa xác nhận, không tự coi là thất bại để lặp thao tác ghi.

## Bàn giao người thật

Tóm tắt nhu cầu, việc đã thử, dữ liệu tối thiểu và phần cần người hỗ trợ. Cho người dùng biết tóm tắt nào sẽ được gửi nếu điều này chưa được bao phủ bởi yêu cầu của họ. Chỉ truyền qua công cụ và người nhận được phép. Không nói “đã kết nối nhân viên” nếu mới tạo bản nháp hoặc đường dẫn.

Nếu không có công cụ bàn giao, chuẩn bị tóm tắt để người dùng sao chép và nêu kênh chính thức đã được cung cấp. Không hứa thời gian phản hồi khi chưa có chính sách.

## Kiểm tra cuối

Với mỗi hội thoại, đánh dấu: dữ kiện có nguồn, câu hỏi cần thiết, hành động trong quyền, kết quả xác nhận và lối thoát khỏi vòng lặp. Ghi rõ mẫu được đọc kiểm tra hay đã chạy qua runtime. Những mẫu này hỗ trợ phát hiện lỗi; chúng không chứng nhận độ chính xác của mô hình.
