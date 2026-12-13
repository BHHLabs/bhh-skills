# bhh-skills
Open-source AI agent skills and developer tools. Build smarter, automate workflows, and empower everyone. Born in Vietnam, built for the world. 🇻🇳


## Community expansion v1.0.0 — Free / Miễn phí

Three new standalone bilingual skills, licensed under the existing MIT license. / Ba skill song ngữ độc lập, miễn phí theo giấy phép MIT hiện có.

| Skill | English | Tiếng Việt |
| --- | --- | --- |
| [Developer Workflow](skills/bhh-developer-workflow/) | Change plans, code review and test evidence | Kế hoạch sửa code, kiểm thử, bàn giao |
| [Automation Planner](skills/bhh-automation-planner/) | Workflow dependencies, budget and approval checks | Phụ thuộc, ngân sách, phê duyệt |
| [Creative Brief](skills/bhh-creative-brief/) | Shot timelines, captions and declared rights | Phân cảnh, caption, trạng thái quyền sử dụng |

[Quick start / Hướng dẫn](docs/community-expansion.md) · [CI / Kiểm thử](https://github.com/BHHLabs/bhh-skills/actions/workflows/community-expansion.yml)

## Donate / Ủng hộ tự nguyện

If these free tools help you, consider supporting future development. Donations are optional and unlock no features. Verify the recipient in your banking app before transferring. / Nếu bộ công cụ hữu ích, bạn có thể ủng hộ để duy trì phát triển. Hoàn toàn tự nguyện, không khóa tính năng. Hãy kiểm tra tên người nhận trong ứng dụng ngân hàng trước khi chuyển.

- Bank / Ngân hàng: **Techcombank**
- Account number / Số tài khoản: **10106868888**
- Suggested transfer note / Nội dung gợi ý: **BHH Skills Donate**

## BHH Agent & Chatbot Skills — v1.0.0

Bộ 8 skill mới bằng tiếng Việt cho điều phối Agent, kết nối công cụ, quản lý bộ nhớ, chatbot theo tài liệu, thiết kế hội thoại, sửa lỗi, kiểm thử và vận hành cục bộ.

**[Hướng dẫn sử dụng bộ skill](docs/agent-chatbot-pack.md)** · **[Ví dụ yêu cầu tiếng Việt](docs/agent-chatbot-examples.md)** · **[Danh mục phiên bản](agent-chatbot-pack.json)**

Có công cụ Python chạy cục bộ để lưu bộ nhớ, tìm tài liệu và cài bộ skill. Đây là bộ quy trình và tài nguyên cho AI sử dụng; khả năng truy cập công cụ, mô hình và chạy nền phụ thuộc môi trường thực tế.


## Available skills

| Skill | Version | Purpose |
| --- | --- | --- |
| [BHH Skill Doctor](skills/bhh-skill-doctor/) | 0.1.0 | Read-only static audit of agent skills |
| [BHH Image Creator](skills/bhh-image-creator/) | alpha | Image production and sprite export |
| [BHH Video Creator](skills/bhh-video-creator/) | alpha | Video production and local media QA |
| [BHH Creative Director](skills/bhh-creative-director/) | alpha | Scene planning, budget and artifact checks |
| [BHH Context Optimizer](skills/bhh-context-optimizer/) | 0.1.0 | Context deduplication and agent checkpoints |
| [BHH Agent Orchestrator](skills/bhh-agent-orchestrator/) | 1.0.0 | Task planning, delegation and verified completion |
| [BHH Tool Integrator](skills/bhh-tool-integrator/) | 1.0.0 | API/MCP/CLI integration and write reconciliation |
| [BHH Memory Manager](skills/bhh-memory-manager/) | 1.0.0 | Local SQLite memory with provenance and versions |
| [BHH Knowledge Grounding](skills/bhh-knowledge-grounding/) | 1.0.0 | Source-grounded answers and local keyword search |
| [BHH Chatbot Designer](skills/bhh-chatbot-designer/) | 1.0.0 | Vietnamese chatbot design and conversation flows |
| [BHH Agent Debugger](skills/bhh-agent-debugger/) | 1.0.0 | Reproduce, diagnose, fix and verify agent defects |
| [BHH Agent Evaluator](skills/bhh-agent-evaluator/) | 1.0.0 | Behavioral cases, evidence and evaluation rubric |
| [BHH Local Deployer](skills/bhh-local-deployer/) | 1.0.0 | Local setup, start/stop and recovery runbooks |

[![Skill Doctor CI](https://github.com/BHHLabs/bhh-skills/actions/workflows/skill-doctor.yml/badge.svg)](https://github.com/BHHLabs/bhh-skills/actions/workflows/skill-doctor.yml)

## English — Quick start

Install Git and Python 3.10 or newer. Clone the repository:

```bash
git clone https://github.com/BHHLabs/bhh-skills.git
cd bhh-skills/skills/bhh-skill-doctor
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install PyYAML==6.0.2
.\.venv\Scripts\python.exe scripts/doctor.py "D:\MySkills\example" --json
.\.venv\Scripts\python.exe -m unittest discover -s scripts -v
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install PyYAML==6.0.2
python scripts/doctor.py /path/to/skill --json
python -m unittest discover -s scripts -v
```

Replace the example target with an existing skill directory containing SKILL.md. The optional --json flag returns structured findings. Exit codes: 0 = no findings, 1 = warnings, 2 = errors. No AI API key is needed for standalone scanning.

## AI agent integration

Copy the entire bhh-skill-doctor directory (not the .venv directory) into the appropriate skill directory of your own project. Install Python and PyYAML in the trusted environment accessible to the agent, then restart or reload the agent. Do not grant unrestricted permissions.

| Agent | Project skill location | Documentation |
| --- | --- | --- |
| Codex | .agents/skills/bhh-skill-doctor/ | [Official docs](https://developers.openai.com/api/reference/cli) |
| Claude Code | .claude/skills/bhh-skill-doctor/ | [Official docs](https://code.claude.com/docs/en/skills) |
| Gemini CLI | .gemini/skills/bhh-skill-doctor/ | [Official docs](https://geminicli.com/docs/cli/using-agent-skills/) |
| OpenCode | .opencode/skills/bhh-skill-doctor/ | [Official docs](https://opencode.ai/docs/skills) |
| Kiro | Use the Agent Steering & Skills interface | [Official docs](https://kiro.dev/docs/skills/) |

Example prompt: "Use bhh-skill-doctor to audit /path/to/skill. Run the trusted scanner, report its findings, and do not execute the target skill's scripts."

In Gemini CLI, use /skills list to check discovery. For other agents, check the skill list or use the documented invocation mechanism. Agent authentication, model access, shell permissions and installation vary by platform.

**Verification status:** GitHub Actions [run #1](https://github.com/BHHLabs/bhh-skills/actions/runs/48960646884) completed successfully across Windows, Linux and macOS with Python 3.10 and 3.12. The agent installation instructions above follow documented conventions; live agent execution has not been verified. Cursor, Antigravity and ChatGPT installation are not yet verified.

## Tiếng Việt — Hướng dẫn sử dụng

1. Cài Git và Python 3.10 trở lên.
2. Clone kho mã nguồn bằng lệnh ở phần Quick start.
3. Tạo môi trường ảo và cài PyYAML theo hệ điều hành.
4. Thay đường dẫn ví dụ bằng thư mục Skill cần kiểm tra, chứa SKILL.md.
5. Chạy doctor.py để quét; thêm --json nếu muốn kết quả JSON.
6. Chạy unittest để kiểm tra chính công cụ.
7. Nếu dùng AI Agent, sao chép toàn bộ thư mục Skill (không sao chép .venv) vào vị trí tương ứng trong bảng trên, rồi mở lại Agent.

Lệnh mẫu cho AI: "Dùng bhh-skill-doctor kiểm tra thư mục Skill này. Chạy bộ quét đáng tin cậy, báo cáo lỗi và cách khắc phục. Không thực thi script của Skill đích."

Mã thoát: 0 = không phát hiện vấn đề; 1 = cảnh báo; 2 = lỗi. Nếu Python không tìm thấy yaml, cài PyYAML vào đúng môi trường Python đang sử dụng. Nếu không tìm thấy SKILL.md, kiểm tra lại đường dẫn thư mục và tên file.

## Extended AI ecosystem / Mo rong he sinh thai AI

Copy the complete `bhh-skill-doctor` folder into the destination below (exclude .venv and __pycache__). These locations are documented by the respective projects, not live compatibility certifications.

| Additional agent | Destination | Documentation |
| --- | --- | --- |
| GitHub Copilot (VS Code) | `.github/skills/` | [VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) |
| Google Antigravity App / CLI / IDE | `.agents/skills/` | [Antigravity](https://antigravity.google/docs/skills/) |
| Amp | `.agents/skills/` | [Amp](https://ampcode.com/docs/customize/skills) |
| Cursor | `~/.cursor/skills/` | [Cline's interoperability guide](https://github.com/cline/skills) |
| Cline | `~/.cline/skills/` | [Cline skills](https://github.com/cline/skills) |
| Pi | `~/.pi/agent/skills/` | [Interoperability guide](https://github.com/cline/skills) |
| Roo Code | `.roo/skills/` | [Roo](https://roocodeinc.github.io/Roo-Code/features/skills/) |
| Kilo Code | `.kilo/skills/` | [Kilo](https://github.com/Kilo-Org/kilocode/blob/main/packages/kilo-docs/pages/customize/skills.md) |
| Qwen Code | `.qwen/skills/` | [Qwen](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) |
| TRAE | `.trae/skills/` | [Community guide; verify your version](https://github.com/trae-community/trae-skills) |

Paths without ~ are relative to your target project. A shared .agents/skills/ installation can serve several compatible agents; avoid duplicate copies.

### Universal fallback / Cach dung cho AI khac

For DeepSeek, Grok, Mistral Le Chat, Perplexity, Windsurf, or any assistant whose native skill support has not been verified here, use the standalone Python scanner described above. Provide the assistant with SKILL.md and the redacted JSON findings, then request a manual review. If the assistant cannot execute Python, run the scanner yourself. This does not install a native skill or prove agent compatibility. Never upload confidential target files or secrets.

### Verify each integration / Kiem tra tich hop

1. Open the target project, reload the agent and confirm skill discovery.
2. Ask it to use bhh-skill-doctor to inspect a disposable test skill with a missing local reference.
3. Confirm the agent actually invokes the trusted doctor.py and reports missing-reference, without executing target code.
4. Record agent version, OS, exit code and redacted output. If discovery or execution fails, mark the integration unverified.

All new agent integrations remain runtime-unverified. The existing six successful Python CI jobs are evidence of scanner portability only.

## Security and limitations / Bảo mật và giới hạn

The scanner does not execute target scripts or send target contents to a network service. Its checks are heuristic and limited; a clean result is not a security guarantee. Review untrusted skills manually before installation. Do not share real secrets in issue reports.

Bộ quét không thực thi mã của Skill đích và không gửi nội dung đích qua mạng. Cảnh báo có thể sai hoặc bỏ sót nguy cơ; cần kiểm tra thủ công. Không đăng token hoặc mật khẩu thật trong báo cáo lỗi.

See [detailed skill documentation](skills/bhh-skill-doctor/README.md).

## Creative Studio Alpha

Copy each complete creative skill folder into your agent's supported skill directory. Python 3.10+; image scripts need Pillow, video scripts need FFmpeg/ffprobe. Director: `python -m unittest discover -s skills/bhh-creative-director/scripts -v`. External generation requires actual tool access; no bundled provider API adapters. Shotcraft is an optional upstream dependency, not a bundled fork. Runtime integrations remain unverified.

Tiếng Việt: Sao chép từng thư mục skill đầy đủ vào AI Agent tương thích. Các script xử lý media chạy cục bộ; API tạo ảnh/video và Shotcraft chưa được kiểm thử tích hợp.
