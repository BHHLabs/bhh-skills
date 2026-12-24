# BHH Skills 📚
**Thư viện AI Skill miễn phí, do BHH Labs phát triển tại Việt Nam.**

[🌐 Mở website](https://bhhlabs.github.io/bhh-skills/) · [🎓 Chọn cấp học & môn](https://bhhlabs.github.io/bhh-skills/subject-guide.html) · [🧰 Skill cộng đồng](https://bhhlabs.github.io/bhh-skills/skills.html) · [💬 Góp ý](https://github.com/BHHLabs/bhh-skills/issues)

Free AI skill instructions for education, software development, agent workflows, knowledge and creativity. Vietnamese-first, with English navigation.

## BHH Giáo dục v0.2.1 — FREE PREVIEW

Chọn đúng cấp học và vai trò. Mỗi gói có hướng dẫn, tệp SKILL.md, TXT để dán vào chat, ZIP riêng cho Claude, danh mục môn, nguồn tham chiếu và ca thử. **8 gói • 4 cấp • 45 phiên bản skill theo cấp học.**

| Cấp học | Người dạy | Người học |
| --- | --- | --- |
| Tiểu học (lớp 1–5) | [Giáo viên · 6 skill](education/bhh-giao-duc-v0.2.1/BHH-tieu-hoc-teacher-v0.2.1.zip?raw=true) | [Học sinh · 4 skill](education/bhh-giao-duc-v0.2.1/BHH-tieu-hoc-student-v0.2.1.zip?raw=true) |
| THCS (lớp 6–9) | [Giáo viên · 6 skill](education/bhh-giao-duc-v0.2.1/BHH-thcs-teacher-v0.2.1.zip?raw=true) | [Học sinh · 5 skill](education/bhh-giao-duc-v0.2.1/BHH-thcs-student-v0.2.1.zip?raw=true) |
| THPT (lớp 10–12) | [Giáo viên · 6 skill](education/bhh-giao-duc-v0.2.1/BHH-thpt-teacher-v0.2.1.zip?raw=true) | [Học sinh · 5 skill](education/bhh-giao-duc-v0.2.1/BHH-thpt-student-v0.2.1.zip?raw=true) |
| Đại học | [Giảng viên · 7 skill](education/bhh-giao-duc-v0.2.1/BHH-dai-hoc-teacher-v0.2.1.zip?raw=true) | [Sinh viên · 6 skill](education/bhh-giao-duc-v0.2.1/BHH-dai-hoc-student-v0.2.1.zip?raw=true) |

### Bắt đầu trong 3 bước
1. [Vào trang chọn môn](https://bhhlabs.github.io/bhh-skills/subject-guide.html), chọn cấp, lớp, môn/học phần, vai trò và công việc.
2. Tải và giải nén gói phù hợp. Cài **một** skill theo nền tảng hoặc dán nguyên SKILL.md vào chat mới.
3. Sao chép câu lệnh mẫu trên website và gửi cho AI. Đối chiếu đầu ra với chương trình/học liệu và yêu cầu của trường.

[Hướng dẫn sử dụng 6 nền tảng](education/bhh-giao-duc-v0.2.1/HUONG-DAN-MON-HOC.md) · [Nguồn Bộ GD&ĐT](education/bhh-giao-duc-v0.2.1/NGUON.md) · [Kiểm tra SHA-256](education/bhh-giao-duc-v0.2.1/SHA256SUMS.txt) · [Bản cũ v0.2.0](education/bhh-giao-duc-v0.2.0/)

> Bản thử miễn phí; đã kiểm tra cấu trúc ZIP, chưa thử hành vi trên tất cả ứng dụng. Không khẳng định được Bộ GD&ĐT chứng nhận. Không đăng dữ liệu cá nhân, điểm hoặc bài thật của người học lên issue.

## BHH Community v1.3.0 · 22 skill miễn phí

22 skill Community: giữ 18 skill đã có, thêm bốn bản Community độc lập; các plugin cá nhân và kho Pro không thay đổi. Cách cài plugin dành cho nhóm này, không tự cài các gói giáo dục. / The community installation commands below do not automatically install the education packs.

**Cập nhật 25/12/2026:** [BHH Viết Như Người: 12 quy tắc, hướng dẫn sử dụng](skills/bhh-viet-nghiem-ngat/README.md) · [Tải ZIP](downloads/BHH-Viet-Nhu-Nguoi-v1.0.0.zip?raw=true) · [Nhật ký v1.3.0](docs/community-v1.3.0.md) · [Nhật ký v1.2.0](docs/community-v1.2.0.md) · [Kiểm thử 17 skill cũ](docs/community-v1.1.0.md) · [Kiểm tra 22 skill](scripts/verify_community.py). Các công cụ Creative vẫn ở giai đoạn alpha.

## Install as a plugin / Cài đặt plugin đa AI Agent

**Antigravity · Claude Code · Codex · other Agent Skills hosts**

- Antigravity: `agy plugin install https://github.com/BHHLabs/bhh-skills`
- Claude Code: `/plugin marketplace add BHHLabs/bhh-skills` then `/plugin install bhh-skills-community@bhh-labs`
- Codex: `codex plugin marketplace add BHHLabs/bhh-skills` then install from the BHH Labs source in the desktop Plugins Directory.
- Other agents: `npx skills add BHHLabs/bhh-skills` (select supported agent and skills).

**[Full installation guide / Hướng dẫn Anh–Việt](docs/multi-agent-install.md)**

Host-specific manifests and repository marketplaces use the same 22 skill folders. Native installations have not been independently tested here; these are documented installation routes, not official marketplace listings. / Manifest dùng chung 22 thư mục skill. Chưa xác minh cài đặt trực tiếp từng Agent, không phải listing chính thức.

## Community expansion v1.0.0 — Free / Miễn phí

Three new standalone bilingual skills, licensed under the existing MIT license. / Ba skill song ngữ độc lập, miễn phí theo giấy phép MIT hiện có.

[See all 22 skills / Xem toàn bộ 22 skill](#all-22-community-skills--danh-mục-22-skill-miễn-phí).

[Quick start / Hướng dẫn](docs/community-expansion.md) · [CI / Kiểm thử](https://github.com/BHHLabs/bhh-skills/actions/workflows/community-expansion.yml)

## Donate / Ủng hộ tự nguyện

If these free tools help you, consider supporting future development. Donations are optional and unlock no features. Verify the recipient in your banking app before transferring. / Nếu bộ công cụ hữu ích, bạn có thể ủng hộ để duy trì phát triển. Hoàn toàn tự nguyện, không khóa tính năng. Hãy kiểm tra tên người nhận trong ứng dụng ngân hàng trước khi chuyển.

- Bank / Ngân hàng: **Techcombank**
- Account number / Số tài khoản: **10106868888**
- Suggested transfer note / Nội dung gợi ý: **BHH Skills Donate**

## BHH Agent & Chatbot Skills — v1.0.1

Bộ 8 skill mới bằng tiếng Việt cho điều phối Agent, kết nối công cụ, quản lý bộ nhớ, chatbot theo tài liệu, thiết kế hội thoại, sửa lỗi, kiểm thử và vận hành cục bộ.

**[Hướng dẫn sử dụng bộ skill](docs/agent-chatbot-pack.md)** · **[Ví dụ yêu cầu tiếng Việt](docs/agent-chatbot-examples.md)** · **[Danh mục phiên bản](agent-chatbot-pack.json)**

Có công cụ Python chạy cục bộ để lưu bộ nhớ, tìm tài liệu và cài bộ skill. Đây là bộ quy trình và tài nguyên cho AI sử dụng; khả năng truy cập công cụ, mô hình và chạy nền phụ thuộc môi trường thực tế.


## All 22 Community skills / Danh mục 22 skill miễn phí

[Development / Lập trình](#development--lập-trình) · [Agents & automation / Agent và tự động hóa](#agents--automation--agent-và-tự-động-hóa) · [Knowledge & chatbot / Tri thức và chatbot](#knowledge--chatbot--tri-thức-và-chatbot) · [Creative / Sáng tạo](#creative--sáng-tạo)

All entries below link to existing public SKILL.md files. The catalog is bilingual; individual legacy skills may have instructions in one language. Alpha denotes early-stage components, not a production guarantee. / Mọi mục bên dưới đều trỏ đến SKILL.md công khai hiện có. Danh mục song ngữ; một số skill cũ có hướng dẫn nội bộ bằng một ngôn ngữ. Alpha là giai đoạn thử nghiệm, không phải chứng nhận production.

### Development / Lập trình

| Skill | Version | English | Tiếng Việt |
| --- | --- | --- | --- |
| [BHH Developer Workflow](skills/bhh-developer-workflow/SKILL.md) | 1.0.1 | Change plans, code review and test evidence | Lập kế hoạch sửa code, kiểm duyệt và kiểm thử |
| [BHH Agent Debugger](skills/bhh-agent-debugger/SKILL.md) | 1.0.1 | Reproduce, diagnose, fix and verify agent defects | Tái hiện, chẩn đoán, sửa lỗi và kiểm tra hồi quy |
| [BHH Skill Doctor](skills/bhh-skill-doctor/SKILL.md) | 0.2.0 | Read-only static audit of agent skills | Rà soát tĩnh cấu trúc và rủi ro skill |
| [BHH Local Deployer](skills/bhh-local-deployer/SKILL.md) | 1.0.1 | Local setup, start/stop and recovery runbooks | Cài đặt, chạy/dừng và khôi phục cục bộ |
| [BHH Code Loop Community](skills/bhh-code-loop-community/SKILL.md) | 1.0.0 | Measured code optimization and regression testing | Tối ưu mã nguồn có đo lường, kiểm thử hồi quy |
| [BHH Web Studio Community](skills/bhh-web-studio-community/SKILL.md) | 1.0.0 | Responsive web design, implementation and user-flow checks | Thiết kế web responsive và kiểm thử luồng người dùng |

### Agents & automation / Agent và tự động hóa

| Skill | Version | English | Tiếng Việt |
| --- | --- | --- | --- |
| [BHH Automation Planner](skills/bhh-automation-planner/SKILL.md) | 1.0.1 | Workflow dependency, budget and approval checks | Kiểm tra phụ thuộc, ngân sách và phê duyệt |
| [BHH Agent Orchestrator](skills/bhh-agent-orchestrator/SKILL.md) | 1.0.1 | Task planning, delegation and verified completion | Điều phối nhiệm vụ và xác minh hoàn thành |
| [BHH Tool Integrator](skills/bhh-tool-integrator/SKILL.md) | 1.0.1 | API/MCP/CLI integration and write reconciliation | Tích hợp API/MCP/CLI và đối soát thao tác ghi |
| [BHH Agent Evaluator](skills/bhh-agent-evaluator/SKILL.md) | 1.0.1 | Behavioral evaluation and evidence rubric | Đánh giá hành vi, tiêu chí và bằng chứng |

### Knowledge & chatbot / Tri thức và chatbot

| Skill | Version | English | Tiếng Việt |
| --- | --- | --- | --- |
| [BHH Chatbot Designer](skills/bhh-chatbot-designer/SKILL.md) | 1.0.1 | Vietnamese chatbot design and conversation flows | Thiết kế chatbot tiếng Việt và luồng hội thoại |
| [BHH Memory Manager](skills/bhh-memory-manager/SKILL.md) | 1.0.1 | Local SQLite memory with provenance and versions | Bộ nhớ SQLite có nguồn gốc và phiên bản |
| [BHH Knowledge Grounding](skills/bhh-knowledge-grounding/SKILL.md) | 1.0.1 | Source-grounded answers and local keyword search | Trả lời có nguồn và tìm kiếm từ khóa cục bộ |
| [BHH Context Optimizer](skills/bhh-context-optimizer/SKILL.md) | 0.2.0 | Context deduplication and agent checkpoints | Giảm trùng lặp ngữ cảnh và lưu mốc công việc |
| [BHH Context Guard](skills/bhh-context-guard/SKILL.md) | 0.1.1 | Rule and state ledgers, handoff and literal constraint checks | Bảo toàn quy tắc, trạng thái, bàn giao và kiểm tra ràng buộc nguyên văn |
| [BHH Stock Watch Community](skills/bhh-stock-watch-community/SKILL.md) | 1.0.0 | Vietnam stock market monitoring with dated, cited evidence | Theo dõi chứng khoán Việt Nam, dữ liệu có thời điểm và nguồn |

### Creative / Sáng tạo

| Skill | Version | English | Tiếng Việt |
| --- | --- | --- | --- |
| [BHH Creative Brief](skills/bhh-creative-brief/SKILL.md) | 1.0.1 | Shot timelines, captions and declared rights | Phân cảnh, caption và trạng thái quyền sử dụng |
| [BHH Creative Director](skills/bhh-creative-director/SKILL.md) | 0.1.0-alpha.1 | Scene planning, budget and artifact checks | Điều phối sản xuất sáng tạo, ngân sách, kiểm tra đầu ra |
| [BHH Image Creator](skills/bhh-image-creator/SKILL.md) | 0.1.0-alpha.1 | Image production and sprite export | Tạo ảnh và xuất tài nguyên sprite |
| [BHH Video Creator](skills/bhh-video-creator/SKILL.md) | 0.1.0-alpha.1 | Video production and local media QA | Sản xuất video và kiểm tra media cục bộ |
| [BHH Viết Như Người](skills/bhh-viet-nghiem-ngat/SKILL.md) | 1.0.0 | Natural writing and editing with 12 strict rules | Viết tự nhiên, biên tập và rà lỗi theo 12 quy tắc |
| [BHH Novel Creator Community](skills/bhh-novel-creator-community/SKILL.md) | 1.0.0 | Novel outlining, chapter drafts and continuity checks | Lập đề cương, viết chương và kiểm tra tính liên tục |

[Download repository ZIP / Tải toàn bộ kho ZIP](https://github.com/BHHLabs/bhh-skills/archive/refs/heads/main.zip) · [Browse folders / Xem thư mục](skills/) · [JSON catalog / Danh mục máy đọc](skills-catalog.json)

Copy only the required complete skill folder to a compatible host. Check its dependencies and the host's permission settings. / Sao chép toàn bộ thư mục của skill cần dùng vào môi trường tương thích; kiểm tra thư viện và quyền truy cập. ZIP của cả kho không phải gói cài một skill.

[Community expansion verification / Kiểm thử ba skill mới](https://github.com/BHHLabs/bhh-skills/actions/runs/49111624691): Windows Server 2022, Ubuntu 24.04 and macOS 15 — passed with Python 3.12. This does not certify every host or legacy skill. / Ba môi trường đã đạt kiểm thử cho ba skill mới, không phải chứng nhận mọi AI Agent hoặc toàn bộ skill cũ.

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
