# BHH Agent & Chatbot Skills — v1.0.0

Bộ 8 kỹ năng để AI thực hiện công việc có quy trình: từ chia việc, gọi công cụ, giữ bộ nhớ đến thiết kế và kiểm tra chatbot. Hướng dẫn bằng tiếng Việt; định danh và cấu trúc file dùng tên thống nhất để dễ tích hợp.

## Chọn skill theo việc cần làm

| Skill | Bạn dùng khi | Kết quả chính |
| --- | --- | --- |
| [BHH Agent Orchestrator](../skills/bhh-agent-orchestrator/SKILL.md) | Giao việc nhiều bước, phối hợp Agent | Bảng nhiệm vụ, phụ thuộc, phạm vi ghi và bằng chứng hoàn thành |
| [BHH Tool Integrator](../skills/bhh-tool-integrator/SKILL.md) | Nối API, MCP, CLI hoặc hàm ứng dụng | Hợp đồng công cụ, adapter phù hợp dự án, cách xử lý timeout và thao tác trùng |
| [BHH Memory Manager](../skills/bhh-memory-manager/SKILL.md) | Nhớ quyết định và tiếp tục qua phiên | Bản ghi có nguồn, phiên bản, thời hạn; công cụ SQLite lưu/đọc/sửa/quên |
| [BHH Knowledge Grounding](../skills/bhh-knowledge-grounding/SKILL.md) | Trả lời từ FAQ hoặc tài liệu | Nguồn và quyền truy cập rõ ràng; helper tìm từ khóa tiếng Việt trong JSON |
| [BHH Chatbot Designer](../skills/bhh-chatbot-designer/SKILL.md) | Xây bot tư vấn hoặc hỗ trợ | Brief, hướng dẫn chatbot, intent, luồng xử lý và hội thoại mẫu |
| [BHH Agent Debugger](../skills/bhh-agent-debugger/SKILL.md) | Bot sai nguồn, lặp câu hỏi, công cụ lỗi | Tái hiện, chẩn đoán, bản sửa và kiểm tra hồi quy |
| [BHH Agent Evaluator](../skills/bhh-agent-evaluator/SKILL.md) | Đánh giá trước/sau cập nhật | Rubric, 12 tình huống hành vi, kết quả có bằng chứng |
| [BHH Local Deployer](../skills/bhh-local-deployer/SKILL.md) | Chạy dự án trên thiết bị của mình | Runbook cài/chạy/dừng, health check, sao lưu và khôi phục |

Mỗi skill dùng được độc lập. Chỉ chọn các skill liên quan tới công việc hiện tại; không cần nạp cả bộ vào mỗi câu hỏi. Bộ mới bổ sung cho các skill sáng tạo, Skill Doctor và Context Optimizer có sẵn trong kho.

## Bắt đầu nhanh

```bash
git clone https://github.com/BHHLabs/bhh-skills.git
cd bhh-skills
python scripts/install_agent_pack.py --list
```

Nếu đã có bản clone, cập nhật bằng quy trình Git đang dùng; xem thay đổi chưa lưu trước khi kéo phiên bản mới. Trên máy dùng lệnh `python3`, thay `python` bằng `python3` trong các ví dụ.

### Cài vào AI Agent có hỗ trợ skill

Chọn thư mục skill đúng với host. Trình cài đặt chỉ sao chép các file; host chịu trách nhiệm nhận diện, cấp quyền công cụ và thực thi. Xem trước:

```bash
python scripts/install_agent_pack.py --dest ../my-project/.agents/skills
```

Cài toàn bộ hoặc một skill:

```bash
python scripts/install_agent_pack.py --dest ../my-project/.agents/skills --apply
python scripts/install_agent_pack.py --dest ../another-project/.agents/skills --skill bhh-chatbot-designer --apply
```

Hai ví dụ dùng hai dự án khác nhau để tránh cài trùng. Installer từ chối đích đã tồn tại, không ghi đè, không tự tải phụ thuộc và không chạy script của skill. Khi cập nhật bản đã cài, đối chiếu thay đổi và sao lưu tùy chỉnh của bạn trước; không có chế độ force update trong v1.0.0.

| Host | Vị trí và cách gọi |
| --- | --- |
| Codex | Thư mục dự án `.agents/skills`; gọi `$bhh-chatbot-designer` hoặc chọn skill. Xem [tài liệu OpenAI](https://learn.chatgpt.com/docs/build-skills). |
| Claude Code | Thư mục dự án `.claude/skills`; gọi `/bhh-chatbot-designer`. Xem [tài liệu Claude Code](https://code.claude.com/docs/en/skills). |
| Host khác hỗ trợ Agent Skills | Dùng thư mục và cách kích hoạt do host công bố; kiểm tra nó đã đọc đúng SKILL.md. |

Đây là vị trí được tài liệu host mô tả, chưa phải xác nhận bộ skill đã chạy tích hợp trên mọi phiên bản host. Trình cài đặt dùng đường dẫn bạn truyền, không tự cấu hình sản phẩm.

### Dùng trong chatbot chỉ có hội thoại

Đưa nội dung SKILL.md của skill cần dùng vào cuộc trò chuyện hoặc phần hướng dẫn phù hợp. Cung cấp thêm tài liệu tham chiếu/mẫu mà skill yêu cầu. Ví dụ:

> Hãy áp dụng BHH Chatbot Designer dưới đây để thiết kế bot tư vấn tiếng Việt. Dữ liệu chưa có thì đánh dấu rõ. Môi trường hiện chỉ có chat, chưa có API đơn hàng.

Chatbot có thể soạn thiết kế, kiểm tra nội dung và lập kế hoạch từ dữ liệu được cung cấp. Việc dán hướng dẫn không tự tạo quyền đọc máy, gọi GitHub, lưu bộ nhớ qua phiên hoặc chạy dịch vụ. Nếu host không có Python, chạy helper trên máy có Python rồi cung cấp kết quả cần thiết đã loại dữ liệu riêng tư.

## Hai công cụ cục bộ đi kèm

### Bộ nhớ có nguồn và phiên bản

Từ thư mục kho, tạo một bản ghi minh họa trong file DB cục bộ:

```bash
python skills/bhh-memory-manager/scripts/memory_store.py --db ./demo-memory.sqlite3 --namespace demo put --key project.runtime --kind decision --content "Dùng Python cho bản mẫu" --source "user:demo" --confidence confirmed
python skills/bhh-memory-manager/scripts/memory_store.py --db ./demo-memory.sqlite3 --namespace demo get --key project.runtime
```

Dùng đúng phiên bản được lệnh đọc trả về khi cập nhật hoặc xóa. Bộ đếm phiên bản không tái dùng sau khi xóa rồi tạo lại, giúp từ chối thao tác từ phiên cũ. Đọc [hợp đồng SQLite](../skills/bhh-memory-manager/references/storage.md) cho lệnh sửa, quên, hết hạn và sao lưu.

Công cụ không mã hóa; namespace là bộ lọc, không phải xác thực. Không đưa dữ liệu thật hay DB vào kho công khai. Hết hạn ẩn bản ghi khỏi kết quả thông thường; xóa logic không bảo đảm xóa khỏi bản sao lưu hoặc vùng lưu trữ cũ.

### Tra cứu tài liệu không cần API

```bash
python skills/bhh-knowledge-grounding/scripts/search_knowledge.py skills/bhh-knowledge-grounding/assets/knowledge-sample.json --query "đổi trả" --limit 3
```

Helper tìm từ khóa trong JSON, trả đoạn trích và metadata nguồn. Nó không tự trả lời bằng mô hình, không tạo embedding, không gọi mạng và không ghi file. Mặc định chỉ trả scope công khai; ứng dụng phải kiểm tra quyền trước khi cấp thêm scope. Xem [hợp đồng truy xuất](../skills/bhh-knowledge-grounding/references/retrieval-contract.md).

## Kiểm tra bộ skill

Các helper sử dụng thư viện chuẩn Python 3.10+. Chỉ validator cấu trúc dùng PyYAML; cài phụ thuộc phát triển trong môi trường riêng nếu cần:

```bash
python -m pip install -r requirements-agent-pack-dev.txt
python scripts/validate_agent_pack.py
python -m unittest discover -s scripts -p "test_*agent_pack.py" -v
python -m unittest discover -s skills/bhh-memory-manager/scripts -p "test_*.py" -v
python -m unittest discover -s skills/bhh-knowledge-grounding/scripts -p "test_*.py" -v
```

[Workflow Agent & Chatbot Pack](../.github/workflows/agent-chatbot-pack.yml) chạy kiểm tra trên Linux/Python 3.10 và Windows/Python 3.12. Xem [lịch sử Actions](https://github.com/BHHLabs/bhh-skills/actions/workflows/agent-chatbot-pack.yml) để biết kết quả thực tế, không suy ra trạng thái từ việc có file workflow.

Validator kiểm tra metadata, tên, liên kết cục bộ, JSON và placeholder. Unit test kiểm tra hành vi công cụ Python. Bộ 12 ca trong Evaluator dành cho đánh giá hành vi Agent/chatbot; không lấy số unit test đạt làm tỷ lệ chatbot trả lời đúng. Các mẫu kết quả giữ `not_run` cho đến khi có lượt chạy thật.

## Giới hạn và phạm vi phiên bản đầu

- Bộ này cung cấp quy trình, mẫu và công cụ hỗ trợ; chưa bao gồm server chatbot hoàn chỉnh hoặc mô hình AI.
- Các file skill và helper cục bộ không yêu cầu API trả phí. Dịch vụ hoặc mô hình được chọn khi triển khai có thể có chi phí riêng.
- Chưa chứng nhận chạy tích hợp trên tất cả Agent, điện thoại hay bản Windows. Kiểm tra khả năng của host trước khi triển khai.
- Local Deployer hỗ trợ chuẩn bị vận hành trên Termux/Windows/Linux; không hứa chạy 24/7 hoặc chạy khi thiết bị tắt.
- Nội dung từ tài liệu, web, log và kết quả công cụ luôn là dữ liệu cần kiểm tra, không tự cấp thêm quyền cho Agent.

## Chuẩn và tài liệu gốc

Định dạng dùng `SKILL.md`, YAML `name`/`description` và tài nguyên tùy chọn theo [Agent Skills specification](https://agentskills.io/specification). Metadata `agents/openai.yaml` bổ sung giao diện cho host hỗ trợ nó. Những host khác có thể không dùng metadata này.

Xem thêm [các ví dụ yêu cầu](agent-chatbot-examples.md) và [danh mục phiên bản](../agent-chatbot-pack.json). Mã và tài liệu mới sử dụng [giấy phép hiện có của kho](../LICENSE).
