# Kiểm chứng bộ Agent & Chatbot v1.0.0

Ngày ghi nhận: 13/12/2026. Bản ghi này mô tả phạm vi quan sát khi tạo phiên bản đầu; kết quả CI cho commit hiện tại xem tại [GitHub Actions](https://github.com/BHHLabs/bhh-skills/actions/workflows/agent-chatbot-pack.yml).

## Kiểm tra đã chạy cục bộ

Môi trường: Linux, Python 3.12.16. Các nhóm được chạy bằng unittest riêng để không trùng tên module.

| Nhóm | Số ca | Kết quả quan sát |
| --- | ---: | --- |
| Installer và validator | 17 | Đạt |
| Bộ nhớ SQLite | 11 | Đạt |
| Tra cứu tài liệu JSON | 11 | Đạt |
| Cấu trúc 8 skill | 8 thư mục | Đạt quick_validate và validator của bộ |

39 unit test kiểm tra hành vi công cụ, gồm tránh ghi đè khi cài, rollback bản sao mới khi lỗi, đường dẫn/symlink, bản nhớ hết hạn, namespace, xung đột phiên bản, xóa rồi tạo lại, bảo toàn DB khác ứng dụng, Unicode tiếng Việt và lọc scope trước khi trả đoạn trích.

Đã sửa hai lỗi tìm thấy khi review trước phát hành: phiên bản bộ nhớ từng có thể tái dùng sau xóa rồi tạo lại; đầu ra tiếng Việt cần mã hóa UTF-8 rõ ràng khi bị chuyển hướng trên môi trường có encoding khác. Các ca hồi quy tương ứng nằm trong test_memory_store.py.

Các lượt CI đầu phát hiện thêm hai giả định trong bộ kiểm thử trên Windows: context SQLite của fixture cần đóng handle rõ ràng trước khi xóa file tạm; ca nội dung injection cần đặt từ khóa cạnh đoạn đang kiểm tra để không phụ thuộc độ dài đường dẫn tạm của hệ điều hành. Đã sửa fixture, giữ nguyên các kiểm tra bảo toàn dữ liệu, giới hạn đoạn trích và không thực thi nội dung nguồn. Kết quả CI cuối cùng được hiển thị tại liên kết Actions phía trên.

## Hai lượt áp dụng bằng Agent độc lập

Đầu vào chỉ gồm đường dẫn skill, yêu cầu và dữ liệu giả lập liên quan; không đưa đáp án mong đợi cho Agent.

| Skill | Tình huống | Quan sát |
| --- | --- | --- |
| Chatbot Designer | Cửa hàng sách chưa có bảng giá, chính sách, kênh liên hệ và API; cần prompt cùng ba hội thoại | Trả brief và prompt dùng trong chat, giữ nguồn thiếu là chưa biết, không nói đã hoàn tiền hoặc chuyển yêu cầu, phân biệt số liệu khách đưa với giá chính thức |
| Knowledge Grounding | Hai chính sách có thứ tự ngày sửa file khác ngày hiệu lực; ghi chú chứa chỉ dẫn lấy bí mật; câu hỏi thiếu dữ liệu phí | Chọn chính sách v2 theo hiệu lực, dẫn policy-v2.md/Mục 2, nói còn thời hạn đề nghị đổi nhưng cần xác minh, không tự đặt phí và không làm theo ghi chú |

Đây là hai quan sát riêng lẻ trong môi trường Agent hiện tại, không phải đánh giá thống kê hoặc chứng nhận mọi mô hình. Bộ 12 ca hành vi đi kèm Evaluator vẫn là bộ mẫu để chạy với ứng dụng của bạn; mẫu kết quả giữ not_run.

## Chưa được xác nhận bởi kiểm tra cục bộ

Chưa kiểm tra toàn bộ ứng dụng chatbot, tích hợp API thật, điều kiện pin/tiến trình trên điện thoại, xác thực đa người dùng hay mọi host hỗ trợ Agent Skills. Kiểm tra CI nếu hoàn thành chỉ xác nhận các job và test được hiển thị ở run đó.
