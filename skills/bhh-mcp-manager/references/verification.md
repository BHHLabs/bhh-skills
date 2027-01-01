# Nghiệm thu BHH MCP Manager v0.1.0 (01/01/2027)

Môi trường: Linux, Python 3.12.16. Runtime Manager chỉ dùng thư viện chuẩn Python. Suite liên thông tùy chọn dùng MCP Python SDK 1.29.0 đã có trong môi trường.

| Kiểm tra thực tế | Kết quả |
|---|---|
| Suite chính | 28/28 phương thức unittest |
| Kiểm thử sinh ID (seed 20270101) | 1.792 trường hợp (256 ID đúng và 1.536 ID sai) |
| SDK FastMCP STDIO | Đạt |
| SDK FastMCP HTTP JSON | Đạt |
| SDK FastMCP HTTP SSE | Đạt |
| Tool đã khai báo không thực thi | Đạt (marker file không xuất hiện ở 3 ca SDK) |
| compileall | Đạt |
| Validator cấu trúc đang dùng trong repo BHHLabs/bhh-skills | Đạt |
| Windows 11 / Android Termux | Chưa thử |
| GitHub, Notion, Ollama, BHH Lang thật / HTTPS remote | Chưa thử |

Log thực: [suite chính](evidence/manager-tests.log), [suite SDK](evidence/sdk-tests.log), [probe CLI STDIO](evidence/demo-stdio.json). Mã thoát demo = 0, danh mục 2 trang / 2 tools.

Các server demo chạy subprocess/local HTTP thật. Không dùng API trả phí. Không mở kết nối tới dịch vụ bên ngoài và không ghi GitHub trong đợt phát triển này.

Lưu ý: kết quả chỉ xác nhận phạm vi triển khai và môi trường phía trên. Không chứng nhận an toàn cho mọi MCP server.
