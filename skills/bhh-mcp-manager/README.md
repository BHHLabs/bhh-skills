# BHH MCP Manager Community v0.1.0

MCP connection registry and read-only diagnostic client by BHH Labs. Python 3.10+ standard library only, MIT. No paid API is required by the Manager. Servers/providers may have their own requirements or fees.

**Trạng thái:** bản thử nghiệm chuẩn bị phát hành, chưa phát hành GitHub. Chỉ chạy probe với server/lệnh đã được người dùng tin cậy và cho phép.

## Tính năng

| Chức năng | Thực hiện |
|---|---|
| Registry | Kiểm tra cấu hình JSON, liệt kê alias và transport không kết nối |
| STDIO | Mở đúng một tiến trình đã chọn, trao đổi JSON-RPC qua stdin/stdout, dừng trực tiếp tiến trình |
| Streamable HTTP | POST JSON hoặc SSE phản hồi theo request, session và protocol header; kết nối loopback hoặc HTTPS đã duyệt |
| Kiểm tra | initialize → notifications/initialized → ping → tools/list; tối đa 32 trang |
| MCP Inspector | Cùng mã parser/report v0.1.0 đã vá; kiểm schema, tên trùng, risk hints, drift |
| Bảo mật | Không tools/call, không tự cấp quyền, không OAuth, không tự cài server, không trả raw log/token/tool metadata mặc định |

## Chạy nhanh ở Windows 11

Giải nén ZIP, mở PowerShell tại thư mục `bhh-mcp-manager`. Dùng Python 3.10 trở lên đã cài:

```powershell
py -3 --version
py -3 scripts/mcp_manager.py --config examples/servers.json list
py -3 scripts/mcp_manager.py --config examples/servers.json probe demo-stdio
py -3 -m unittest discover -s scripts -v
```

Nếu máy không có lệnh `py`, dùng `python` trỏ đến Python 3.10+.

### Android / Termux

Sau khi giải nén ZIP vào vùng làm việc của Termux, chạy trong thư mục skill:

```sh
pkg install python
python --version
python scripts/mcp_manager.py --config examples/servers.json list
python scripts/mcp_manager.py --config examples/servers.json probe demo-stdio
python -m unittest discover -s scripts -v
```

Không cần pip install cho runtime chính. Termux có thể yêu cầu cấp quyền truy cập bộ nhớ nếu giải nén từ thư mục Download; giữ code/config trong thư mục home Termux khi có thể. Chưa chạy nghiệm thu trên thiết bị Windows/Termux thật.

## Thử Streamable HTTP tại máy

Mở terminal A:

```sh
python scripts/demo_server.py --http --port 8765
```

Terminal B:

```sh
python scripts/mcp_manager.py --config examples/servers.json probe demo-http
```

Đổi terminal A sang `python scripts/demo_server.py --http --sse --port 8765` để thử SSE. Dừng server bằng Ctrl+C. Server demo chỉ bind 127.0.0.1. Kết quả ví dụ có 2 tool và 2 trang; đây là hai tool demo, không phải GitHub/Notion thật.

## Thêm kết nối của riêng bạn

Chỉnh **bản sao** `examples/servers.json` để tạo registry cá nhân. Cú pháp:

```json
{
  "version": 1,
  "servers": {
    "local-python": {
      "transport": "stdio",
      "command": "@python",
      "args": ["server.py"],
      "cwd": "../my-approved-server",
      "env_allow": ["MY_SERVER_TOKEN"]
    },
    "localhost-mcp": {
      "transport": "http",
      "url": "http://127.0.0.1:8765/mcp"
    },
    "remote-mcp": {
      "transport": "http",
      "url": "https://example.invalid/mcp",
      "token_env": "MCP_ACCESS_TOKEN"
    }
  }
}
```

Đây là mẫu cấu hình; `server.py`, thư mục và example.invalid không được cung cấp và phải thay bằng server thật. `cwd` tính từ vị trí file config; relative executable paths tính từ cwd. `@python` dùng cùng trình thông dịch. Trên Windows, chỉ định executable thật hoặc `node.exe` + đường dẫn entrypoint server đã cài, không dùng .cmd/.bat/.ps1.

- Đặt các token cần thiết bằng biến môi trường trong terminal riêng. Không dán token vào chat, URL, file JSON hay args.
- `env_allow` chỉ chuyển biến môi trường đã liệt kê ngoài những biến hệ thống cần thiết; không phải sandbox.
- `--allow-remote` bắt buộc với host không phải IP loopback; từ xa phải dùng HTTPS.
- GitHub, filesystem, SQLite, Ollama và BHH Lang cần MCP server hoặc bridge hợp lệ đã cài và được cấp quyền. Manager không tự biến dịch vụ thường thành MCP, không tự kết nối với tài khoản ChatGPT hoặc cài các connector.

## So sánh với Inspector

```sh
python scripts/mcp_manager.py --config examples/servers.json probe demo-stdio --baseline previous.json --same-server
```

Chỉ sử dụng baseline đã duyệt, đã loại bí mật, cùng server và đủ trang. Nếu cơ chế loại bí mật khác nhau, drift có thể bị ảnh hưởng. Bản manager không tự xác thực danh tính server chỉ bằng trường serverInfo.

Xuất snapshot cục bộ (chỉ khi cần; có rủi ro chứa bí mật):

```sh
python scripts/mcp_manager.py --config examples/servers.json probe demo-stdio --snapshot-out current.json --allow-raw-snapshot
```

Không ghi đè file có sẵn. Trên POSIX file mới dùng quyền 0600; trên Windows dùng ACL thư mục hiện có. Rà bí mật rồi mới chia sẻ. Không xuất bản raw mặc định.

## Kiểm thử

```sh
python -m unittest discover -s scripts -v
python -m compileall -q scripts
```

Tùy chọn: nếu đã cài Python MCP SDK tương thích (kiểm với 1.29.0), có thể chạy ba ca liên thông độc lập:

```sh
python -m unittest discover -s tests -v
```

Suite SDK sẽ skip nếu SDK không có. Runtime chính không phụ thuộc SDK hoặc httpx. Xem [phạm vi và giới hạn](references/scope.md).
