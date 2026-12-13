# Tình huống chẩn đoán

Các ví dụ là giả lập; không coi kết quả minh họa là bằng chứng của dự án đang sửa.

## Chatbot trả lời sai từ tài liệu đúng

Đầu vào mẫu: “Sản phẩm A đổi trả trong bao lâu?”. Nguồn chưa có chính sách của sản phẩm A.

1. Đọc đúng đoạn nguồn mà bộ truy xuất trả về, không chỉ tài liệu gốc.
2. Kiểm tra đoạn trả về thuộc sản phẩm B, bản chính sách cũ hay không chứa điều kiện hỏi.
3. Kiểm tra bot có tự suy ra số ngày từ đoạn không liên quan hay không.
4. Sửa lọc nguồn/phiên bản, điều kiện đủ bằng chứng hoặc nhánh hỏi thêm theo nguyên nhân tìm được.
5. Kiểm tra lại A thiếu nguồn và B có nguồn; xác nhận B vẫn trả đúng và A không tự đặt điều kiện.

Chỉ sửa prompt nếu bằng chứng cho thấy lỗi nằm ở cách sử dụng nguồn; không bỏ qua lỗi truy xuất.

## Hai tài nguyên sau một yêu cầu

Quan sát giả lập: lần gọi tạo đầu tiên ghi thành công nhưng client timeout; lần gọi tiếp theo dùng khóa mới.

- Dùng mock có trạng thái để mô phỏng “đã ghi, mất phản hồi”, không tạo dữ liệu thật lặp lại.
- Kiểm tra khóa chống trùng có giữ ổn định cho một hành động logic và payload hay không.
- Xác minh phía nhà cung cấp có bảo đảm chống trùng, thời hạn khóa và thao tác đọc trạng thái.
- Sau sửa, kiểm tra số tài nguyên là một và ID trả về khớp tài nguyên đã tạo.
- Nếu không có chống trùng/đối soát, kiểm tra chương trình dừng ở `unknown` thay vì tự ghi lại.

Không tự xóa các bản ghi trùng trong tài khoản thật khi chưa có quyền và chưa xác định bản nào cần giữ.

## Agent bị vòng lặp công cụ

Ghi chuỗi trạng thái và tham số ở từng lượt; tìm điều kiện khiến kết quả cũ không thay đổi quyết định.
Kiểm tra thiếu trường bắt buộc, lỗi bị chuyển thành chuỗi thành công, hoặc không có trạng thái dừng.
Sửa đúng chuyển trạng thái và giới hạn thử. Kiểm tra lỗi vĩnh viễn kết thúc với bước xử lý rõ ràng.
Không coi việc cắt vòng lặp tùy ý là hoàn thành mục tiêu ban đầu.

## Không chạy được trên Termux hoặc Windows

Đọc thông báo lỗi đầy đủ đã che bí mật; kiểm tra phiên bản, đường dẫn, quyền file, cổng và môi trường.
Ưu tiên sửa đường dẫn/cấu hình trong phạm vi dự án. Không tắt firewall hay nâng quyền toàn hệ thống một cách mặc định.
Nếu thiếu môi trường thật, nêu rõ đã kiểm tra gì ở môi trường hiện tại và cung cấp lệnh thu thập tối thiểu.
Không bảo đảm kết quả trên nền tảng chưa chạy thử.

## Sử dụng bug-report

- `root_cause.status` là `unconfirmed` cho đến khi có bằng chứng phân biệt nó với giả thuyết khác.
- `changes` chỉ liệt kê thay đổi đã thực hiện; không biến đề xuất thành lịch sử sửa.
- `checks` lưu lệnh/tình huống, điều kiện và kết quả quan sát; dùng `not_run` khi chưa chạy.
- `evidence` chứa đường dẫn hoặc ID có thể kiểm chứng, không chứa token hay dữ liệu người dùng nguyên bản.
- `limitations` ghi rõ phần cần quyền, nguồn, runtime hoặc thử nghiệm thật để xác minh tiếp.
