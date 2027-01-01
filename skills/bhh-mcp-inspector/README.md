# BHH MCP Inspector v0.1.0 (Community)

Offline inspection of MCP tool catalog snapshots. Python 3.10+ standard library only. No API, server connection or execution of target tools.

## Quick start / Cách dùng

    python scripts/inspect_mcp.py examples/current.json
    python scripts/inspect_mcp.py examples/current.json --baseline examples/previous.json
    python -m unittest discover -s scripts -v

Input: redacted tools/list result (object with tools array) or JSON-RPC 2.0 success envelope. Max 1 MiB, 1000 tools per file. Duplicate JSON keys and numbers that parse to nonfinite floats (including exponent overflow) are rejected throughout the input. Success-envelope IDs must be strings or JSON integer tokens (not null, booleans, containers, decimal or exponent tokens). Basic checks: unique nonempty names, object inputSchema with type object, optional outputSchema with type object, properties object, required string array, boolean risk hints. This is not full JSON Schema validation. Exit 0 = no findings, 1 = review needed (including drift), 2 = malformed input. JSON output uses tool indices, fixed codes and counts, not raw descriptions or secrets. Compare complete snapshots from the same verified server. Pagination blocks comparison. Full tool definitions are hashed; semantic equivalence is not inferred.

Tiếng Việt: kiểm tra tĩnh danh mục công cụ MCP đã xuất và loại bỏ bí mật. Phát hiện tên trùng, cấu trúc schema lỗi, gợi ý quyền cần xem xét và thay đổi giữa hai bản. Không kết nối server, không chạy tool, không tự cấp quyền. Các cảnh báo không phải chứng nhận an toàn. Windows/macOS/Termux cần kiểm thử riêng.

See [scope](references/scope.md). MIT; BHHLabs.
