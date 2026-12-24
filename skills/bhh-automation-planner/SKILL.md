---
name: bhh-automation-planner
description: "Design bounded workflow automations with dependencies, cost controls and approval gates. Use for API, MCP, webhook and business workflow planning. / Thiet ke quy trinh tu dong hoa, phu thuoc, chi phi va phe duyet."
---
# Automation Planner / Lập kế hoạch tự động hóa

## English
- Identify trigger, inputs, authorized tools, outputs, owners and failure conditions. Separate read-only steps from external writes. Use mock data first; budget defaults to zero.
- Describe a directed acyclic workflow using `assets/example.json`. Each step has an ID, dependencies, effect (read/write), approval flag and estimated cost in one declared currency. Run `python scripts/check.py assets/example.json` to validate the plan. This is a structural check, not a workflow engine or authorization system.
- For each external write, require an authorized approval and idempotency strategy. After uncertain timeout reconcile before retry; cap retries and execution time. Keep secrets outside prompts, plans and logs. Verify connectors and actual permissions; never infer them from the plan.
- Deliver the workflow, sample inputs, observed test results and a runbook including stop/recovery. Never claim a scheduled or external action occurred unless confirmed.

## Tiếng Việt
- Xác định kích hoạt, đầu vào, công cụ được phép, đầu ra, người phụ trách và điều kiện lỗi. Tách đọc với ghi bên ngoài. Thử dữ liệu giả trước; mặc định ngân sách bằng 0.
- Lập đồ thị không chu trình theo `assets/example.json`: ID, phụ thuộc, loại đọc/ghi, cờ duyệt và chi phí dự kiến cùng một tiền tệ. Chạy `python scripts/check.py assets/example.json` để kiểm tra cấu trúc, không phải bộ thực thi hoặc hệ thống cấp quyền.
- Mọi thao tác ghi ngoài cần phê duyệt hợp lệ và chống ghi trùng. Timeout chưa rõ kết quả phải đối soát trước thử lại; giới hạn lượt thử và thời gian. Không đưa bí mật vào prompt, kế hoạch hoặc log. Kiểm tra quyền kết nối thực tế.
- Bàn giao quy trình, dữ liệu mẫu, kết quả quan sát và hướng dẫn dừng/khôi phục. Không báo đã lên lịch hoặc thao tác ngoài khi chưa xác nhận.

## Cost and dependency gate / Cổng chi phí và phụ thuộc
Use integer minor units and a single currency; “unknown” is not zero. Confirm approval against the actual operation, not the approval flag. The validator checks graph reachability in topological order, including long dependency chains; no steps run. / Không xem cờ phê duyệt là quyền thật; đo chi phí trước mỗi thao tác.

Python 3.10+; standard library only. Use `python3` if needed. / Không cần API trả phí cho bộ kiểm tra.
