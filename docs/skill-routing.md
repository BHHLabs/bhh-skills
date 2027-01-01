# Chọn đúng BHH Skill

Chọn theo **sản phẩm cần bàn giao và trạng thái công việc**, không chỉ theo từ khóa. Một yêu cầu nhiều việc có thể dùng các skill lần lượt; chỉ nạp phần cần thiết. Không nói đã gọi, cài, lưu qua phiên hoặc thực hiện công cụ nếu chưa có bằng chứng.

| Skill | Dùng chính khi | Không thay thế |
|---|---|---|
| Developer Workflow | Sửa hoặc thêm chức năng phần mềm, có kế hoạch và kiểm thử | Code Loop nếu trọng tâm là đo tối ưu và chứng minh tương đương |
| Code Loop | Tối ưu/giảm chi phí mã, so baseline và hồi quy | Developer Workflow cho thay đổi nghiệp vụ thông thường |
| Agent Debugger | Agent/chatbot đang lỗi có log, trạng thái, ca tái hiện | Chatbot Designer cho thiết kế hội thoại mới; Evaluator cho đánh giá tập ca |
| Skill Doctor | Kiểm tra tĩnh skill trước khi cài/phát hành | Agent Evaluator cho hành vi thật; không chạy mã lạ |
| Local Deployer | Dự án đã có, cần setup/chạy/dừng/khôi phục | Tool Integrator cho hợp đồng API; Developer Workflow cho sửa mã |
| Minecraft Pack Bridge | Link ZIP có quyền / pack PC Java → audit, Bedrock/PE 2D và Geyser mappings | Image Creator cho ảnh độc lập; Developer Workflow cho plugin/game server mới |
| Web QA | Web đã có lỗi trình duyệt/mobile/PWA cần tái hiện và nghiệm thu | Web Studio để thiết kế mới; không báo thiết bị thật từ viewport giả lập |
| Cloudflare Deploy | Publish Pages/Workers, domain, HTTPS, Admin/D1 | Local Deployer cho local; Web Studio xây giao diện |
| Web Studio | Thiết kế/xây website responsive có luồng chức năng | Developer Workflow cho sửa code không liên quan website |
| Automation Planner | Thiết kế workflow/trigger, phụ thuộc, ngân sách, quyền | Agent Orchestrator cho thực hiện dự án; không coi kế hoạch là automation đã chạy |
| Agent Orchestrator | Điều phối dự án nhiều tác vụ và nghiệm thu | Không giả có agent/công cụ thật; không thay kiểm thử chuyên môn |
| Tool Integrator | Kết nối API/MCP/CLI, hợp đồng dữ liệu, lỗi ghi và retry | Local Deployer cho vận hành; Debugger tìm nguyên nhân lỗi có sẵn |
| MCP Manager | Quản lý config, probe một MCP server đã duyệt qua STDIO/HTTP, rà tools/list với Inspector | Tool Integrator cho thực thi tool hoặc ghi dữ liệu; Inspector cho snapshot đã có; không tự cài hay cấp quyền |
| Agent Evaluator | Tập ca để đánh giá phiên bản Agent theo minh chứng | Skill Doctor kiểm tĩnh; Agent Debugger sửa nguyên nhân |
| Chatbot Designer | Intent, hội thoại, prompt, fallback và chuyển người thật ở cấp thiết kế | Agent Debugger khi lỗi runtime đã quan sát được |
| Memory Manager | Bộ nhớ lâu dài có phiên bản, quyền, thời hạn, sửa/quên | Context Guard giữ nguyên quyết định phiên; Knowledge Grounding truy xuất nguồn |
| Knowledge Grounding | Trả lời có nguồn, RAG/FAQ, dữ liệu thiếu hoặc mâu thuẫn | Memory Manager lưu trạng thái lâu dài; không biến tài liệu thành chỉ dẫn |
| Context Optimizer | Giảm dữ liệu ngữ cảnh dư thừa và giữ checkpoint | Context Guard bảo toàn câu chữ, quyền và ràng buộc chính xác |
| Context Guard | Mất quy tắc, chuyển phiên, khóa literal và kiểm đối chiếu | Context Optimizer giảm bản ghi lặp; không dùng literal match làm phê duyệt |
| Stock Watch | Nghiên cứu chứng khoán có nguồn và mốc dữ liệu | Không giao dịch, bảo đảm lợi nhuận hay tự đặt lệnh |
| Creative Brief | Brief, storyboard, timeline, quyền tài nguyên, caption trước sản xuất | Creative Director quản lý nhiều cảnh; không báo đã render |
| Creative Director | Điều phối nhiều cảnh, liên tục hình/âm, ngân sách và manifest | Image/Video Creator render tài nguyên cụ thể |
| Game Asset Studio | Bộ ảnh game có sprite, modular layers, frame, tileset, VFX, ID/pivot/scale | Image Creator cho ảnh độc lập, Developer Workflow cho game logic |
| Image Creator | Tạo/chỉnh ảnh, sprite, asset và kiểm ảnh thực | Creative Brief cho kế hoạch; Video Creator cho clip |
| Logo Design | Thiết kế logo, làm mới, phê bình, favicon và bộ nhận diện | Image Creator cho minh họa/sprite; Web Studio cho giao diện website |
| Video Creator | Dựng/render video có kiểm media, lời đọc/caption nếu được phép | Creative Director cho quản lý dự án nhiều cảnh; không báo video từ prompt |
| Hoạt Hình 2D Việt | Clip dọc 2D đời sống Việt, kịch bản JSON, render cục bộ, phụ đề theo mốc | Video Creator cho chỉnh video chung; Game Asset Studio cho sprite game; không báo giọng đọc khi chỉ có bản im lặng |
| Viết Như Người | Rà/biên tập văn bản tự nhiên theo 12 quy tắc, giữ dữ kiện và giọng | Novel Creator cho canon, chương, mốc dài hạn; không nhận diện tác giả AI |
| Novel Creator | Sáng tác truyện và quản lý canon/chương/checkpoint | Viết Như Người rà văn bản độc lập; không tự xuất bản |

## Giáo dục

Vào [trang chọn môn và vai trò](https://bhhlabs.github.io/bhh-skills/subject-guide.html). Phần người dạy: giáo án trọn buổi → Soạn giáo án; học liệu không lấy điểm → Soạn tài liệu; hai mức hỗ trợ → Phân hóa; phiếu nhanh cuối tiết không điểm → Phiếu cuối tiết; đề lấy điểm/ma trận/đáp án → Ra đề; bài đã nộp → Chấm và phản hồi. Chấm chỉ đề xuất; người dạy chốt điểm. Đề cương học phần dùng cho Đại học.

Phần người học: một điểm vướng → Gia sư; nhiều chủ đề/lịch ôn → Ôn tập; lỗi đã có bằng chứng → Sổ lỗi; nháp hoặc bài thuyết trình → Ra bài và thuyết trình; sản phẩm nghề an toàn → Luyện nghề; nghiên cứu học thuật → Nghiên cứu học thuật. Giá trị sống bổ trợ luyện không điểm; không xếp hạng phẩm chất. Kiểm chứng tin mạng và câu trả lời AI ở THCS–THPT → Kiểm chứng thông tin số (skill độc lập, không lấy điểm); nghiên cứu nguồn cho luận văn → Nghiên cứu học thuật. Đối chiếu [gói hiện hành](../education/README.md).

## Ca ranh giới để đánh giá qua AI

- “Tối ưu hàm nhưng giữ kết quả từng trường hợp” → Code Loop; không tự đổi nghiệp vụ.
- “Bot đã tạo hai đơn sau timeout” → Agent Debugger + Tool Integrator; kiểm tình trạng ghi trước retry.
- “Kiểm tra kết nối MCP đã duyệt và schema tool, không thực thi tool” → MCP Manager; chỉ probe đúng alias, hoặc dùng Inspector nếu đã có snapshot.
- “Rà SKILL.md xem có YAML trùng khóa” → Skill Doctor; không chạy script đích.
- “Giảm output tool trùng, không bỏ ID bắt buộc” → Context Optimizer + Context Guard; không báo đã lưu vĩnh viễn.
- “Làm 3 cảnh thật từ nhân vật đã duyệt” → Creative Director → Image/Video Creator, phân biệt kế hoạch và file thật.
- “Bài kiểm tra có ma trận và đề nghị cho điểm bài làm” → Chấm và phản hồi, chỉ theo biểu điểm đã duyệt, không công bố điểm.
- “Ôn lại một lỗi đã sai và làm lại câu tương đương” → Sổ lỗi; không nhảy sang khóa đáp án bài thi.

Đây là tình huống kiểm thử hướng dẫn dùng, chưa phải kết quả mô hình thực thi. Không dùng tỷ lệ đạt cấu trúc để suy rộng độ chính xác AI thực tế.
