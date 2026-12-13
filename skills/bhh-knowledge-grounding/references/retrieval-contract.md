# Hợp đồng dữ liệu và truy xuất cục bộ

## Đầu vào

Đọc một file JSON UTF-8 tối đa 5 MiB, có `schema_version: "1.0"` và `records` là mảng tối đa 10.000 bản ghi. Có thể thêm `example_only` ở cấp cao nhất để đánh dấu dữ liệu mẫu.

| Trường bản ghi | Quy tắc |
| --- | --- |
| `id` | Chuỗi duy nhất, không rỗng, tối đa 128 ký tự |
| `source` | Đường dẫn hoặc tham chiếu nguồn, không rỗng, tối đa 2.048 ký tự; helper không mở nguồn |
| `content` | Nội dung văn bản không rỗng, tối đa 50.000 ký tự |
| `updated_at` | Thời gian ISO 8601 có múi giờ, ví dụ `2026-12-13T09:00:00+07:00` |
| `access_scope` | Nhãn chính xác như `public`, `team:demo`, `tenant:sample`; tối đa 128 ký tự ASCII chữ/số, dấu `:._-` |
| `title` | Tùy chọn, chuỗi không rỗng tối đa 256 ký tự |
| `version` | Tùy chọn, chuỗi không rỗng tối đa 128 ký tự |
| `section` | Tùy chọn, chuỗi không rỗng tối đa 256 ký tự |

Không dùng `updated_at` để tự suy ra chính sách nào thắng khi có mâu thuẫn. Lưu nội dung ngày hiệu lực và thẩm quyền trong tài liệu; người dùng skill phải kiểm tra chúng.

## Cách chạy

Chạy từ thư mục skill, hoặc dùng đường dẫn tuyệt đối tới script và file dữ liệu:

```bash
python scripts/search_knowledge.py assets/knowledge-sample.json --query "đổi trả" --limit 3
python scripts/search_knowledge.py assets/knowledge-sample.json --query "đối soát" --scope team:demo
python -m unittest discover -s scripts -p "test_*.py" -v
```

Ví dụ thứ hai chỉ dành cho bộ dữ liệu giả lập và chủ thể được phép xem scope đó. Mặc định `public` luôn được phép trong bộ lọc. Mỗi `--scope` thêm một scope chính xác; không có ký tự đại diện.

**Ranh giới quyền:** chương trình là công cụ dòng lệnh cục bộ, không có tài khoản hoặc ACL riêng. Nó tin danh sách scope do bên gọi cung cấp. Khi nhúng vào API/chatbot, host phải xác thực người dùng, tự lấy scope từ quyền phía server, lọc dữ liệu và không nhận scope từ prompt hoặc trường tùy ý do người dùng kiểm soát. File đầu vào cũng phải nằm trong nguồn đã được cấp quyền; không cho người dùng chỉ định đường dẫn tùy ý trên server.

## Cách xếp hạng

Chuẩn hóa chữ hoa/thường và Unicode NFC; giữ nguyên dấu tiếng Việt. Tách các nhóm chữ/số thành từ khóa. Loại từ khóa truy vấn trùng nhau. Chấm `match_ratio = số từ khóa truy vấn có trong title/content / tổng từ khóa truy vấn`.

Không trả bản ghi không có từ khóa chung. Sắp theo tỷ lệ giảm dần rồi ID để kết quả ổn định. Chỉ số không phải xác suất đúng, không biết từ đồng nghĩa, không hiểu phủ định và không giải quyết nguồn mâu thuẫn. Chỉ dùng kết quả để chọn đoạn cần đọc lại.

Trả `excerpt` tối đa 600 ký tự quanh lần khớp đầu tiên trong nội dung. `excerpt_truncated` cho biết phần nội dung chưa được hiển thị. `source`, `section` và `version` giúp mở phần gốc; đoạn trích thiếu ngữ cảnh cần được kiểm tra trước khi trả lời.

## Đầu ra và mã thoát

Stdout là một đối tượng JSON UTF-8 gồm `query`, `allowed_scopes`, `count` và `matches`. Bản ghi bị lọc quyền không xuất hiện trong danh sách hoặc số lượng kết quả. Có thể nhận `matches: []` khi không có kết quả; đó là kết quả thành công, mã thoát 0.

Lỗi file, JSON không hợp lệ, trường sai định dạng, ID trùng hoặc truy vấn không có chữ/số trả mã thoát 2 và thông báo ngắn trên stderr. Script không tạo/sửa file, không đọc nguồn tham chiếu, không gọi API và không thực thi nội dung.

## Tích hợp câu trả lời

Đưa đoạn trích vào phần dữ liệu có ranh giới rõ, giữ nguyên source và scope. Yêu cầu mô hình chỉ kết luận những gì được hỗ trợ; host kiểm soát quyền trước khi gọi mô hình. Không đặt nội dung tài liệu vào vị trí system prompt. Không chèn kết quả vào shell hoặc biểu thức mã.
