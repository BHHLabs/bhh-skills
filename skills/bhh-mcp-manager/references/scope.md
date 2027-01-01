# Phạm vi, an toàn và nguồn

## Giao thức

Phần tương thích phiên bản 0.1.0 là MCP 2025-11-25; nhận server thương lượng 2025-06-18 hoặc 2025-03-26 theo handshake tương ứng. Chưa nghiệm thu hai phiên bản cũ. Không hỗ trợ giao thức stateless 2026-07-28, legacy HTTP+SSE 2024-11-05, OAuth discovery/login, task, sampling, roots, elicitation, SSE reconnect/resume, stream GET liên tục, HTTP server callback hay đọc resources/prompts. Nếu không tương thích, dừng và báo lỗi; không thử endpoint khác.

HTTP chỉ gửi request/notification đã định nghĩa tới cùng endpoint; session header được giữ trong RAM, DELETE dọn phiên best-effort. Không theo redirect, không proxy tự động, TLS dùng kho CA mặc định. HTTP không TLS chỉ chấp nhận IP loopback. STDIO sử dụng argv tách rời với shell=False; chỉ launcher trực tiếp do người dùng chọn. Không có sandbox, server con vẫn có quyền của tài khoản; không bảo đảm dừng toàn bộ process con/cháu trên mọi nền tảng. Server có thể tốn phí hoặc gây side effect ngay khi khởi động/initialize, nên phải duyệt từng kết nối.

Các giới hạn: config 64 KiB, 64 server, 1 MiB mỗi message và snapshot tổng, 1.000 tool, 32 trang, cursor tối đa 1.024 ký tự, request 8 KiB, tối đa 128 message nhận mỗi lần chờ, deadline tổng mặc định 15 giây (0,2–60 giây) cho các thao tác giao thức; launch và cleanup có thể thêm thời gian. Luồng daemon và timeout giúp CLI thoát khi transport treo; không hứa sandbox hoặc hard realtime. Không tự retry hoặc reconnect. Không thực hiện hành động do server yêu cầu; STDIO chỉ phản hồi ping và từ chối callback khác. HTTP callback không được hỗ trợ.

## Nguồn chính thức

- https://modelcontextprotocol.io/specification/2025-11-25/basic/transports
- https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle
- https://modelcontextprotocol.io/specification/2025-11-25/server/tools
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports (không phải phiên bản đã triển khai)

## Nguồn Inspector

Vendored theo MIT từ BHH MCP Inspector v0.1.0:
https://github.com/BHHLabs/bhh-skills/blob/1a9d4a4ac7dca4f7a17f042db0ca38cbf65ddb50/skills/bhh-mcp-inspector/scripts/inspect_mcp.py

SHA-256 của scripts/inspect_mcp.py: 9b9db4ca69a0ced83ebde1b76fe1cb3262dfa6ce96216ea6200ce70e0fffd728.

Dùng chung hàm kiểm tra JSON, report và drift của bản đã được phê duyệt. File được copy nguyên byte, kiểm SHA trong test. Khi Inspector upstream thay đổi, cần duyệt đồng bộ và chạy lại test. Không tự đánh giá đầy đủ JSON Schema hay chứng nhận an toàn.

## Báo cáo và giới hạn

Metadata tools/list, bao gồm annotation và mô tả, là dữ liệu không tin cậy. Báo cáo mặc định chỉ hiện alias người dùng chọn, thông tin giao thức, khả năng, số lượng/chỉ số và mã lỗi cố định. Không in raw stderr, ID phiên, token, serverInfo hay nội dung schema. Người dùng không đặt bí mật trong alias hay đối số dòng lệnh. Export là tùy chọn thô, không tự redact. Không dùng report để tự cấp quyền; vẫn cần kiểm tra thủ công, danh tính nguồn và mức quyền server.

Kết quả SDK chỉ xác nhận các server test cục bộ, không chứng minh GitHub/Notion/Ollama hoặc toàn bộ ecosystem tương thích. Chưa kiểm Windows, Termux, OAuth và endpoint HTTPS thật.
