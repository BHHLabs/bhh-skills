# BHH Context Guard v0.1.1 — Free / Miễn phí

BHHLabs · MIT · English / Tiếng Việt

## English

Keep explicit session rules, decisions, exact identifiers and observed state in a local ledger before a context compaction or handoff. This is an opt-in, file-based workflow, not a background agent or an automatic compaction interceptor. Python 3.10+ standard library; no external API or network calls. Agent capability and subscriptions are separate.

### Install

Extract `skill.zip` and copy the complete `bhh-context-guard` directory into your agent's documented project skill directory. Avoid duplicating the same skill across discovery locations. Reload the agent and verify discovery before use.

| Host | Project directory / method |
| --- | --- |
| Codex | `.agents/skills/` |
| Claude Code | `.claude/skills/` |
| Antigravity | `.agents/skills/` |
| Gemini CLI | `.gemini/skills/` or `.agents/skills/`; `/skills list` |
| Cursor | Check your version's skill settings; use `.cursor/skills/` if documented |
| OpenCode | `.opencode/skills/` (check host version) |
| ChatGPT / Claude web | Import the individual skill ZIP if custom skills and permissions are available |
| Gemini web / other chat | Paste SKILL.md instructions into a Gem or custom instructions and attach allowed reference files; scripts do not run automatically |

These are installation routes, not live compatibility certifications. No host installation was exercised in this test run. If a native skill cannot be installed, read the Markdown and use the checklist manually. Use the trusted Python interpreter separately if available.

### Run

Open a terminal in the extracted skill directory. The first example uses the skill directory as a disposable workspace; for real work, pass your authorized project directory to `--root` and use the absolute script path. Use `python3` on Linux/macOS or `py -3` on Windows if needed. On Windows PowerShell set `$env:PYTHONUTF8='1'` for Unicode console output if necessary.

Preview (no files created):

```sh
python scripts/build_ledger.py --root . --input assets/example-vi.txt
```

After reviewing the input and approving local output:

```sh
python scripts/build_ledger.py --root . --input assets/example-vi.txt --write --json-out .bhh/ledger.json --handoff .bhh/handoff-latest.md
python scripts/verify_constraints.py --root . --ledger .bhh/ledger.json --candidate .bhh/handoff-latest.md
```

Expected: five rules, one decision, one entity, one state, one next step; both files created; no missing literals in the generated handoff. The verifier reports REVIEW_REQUIRED because state/next have no default literal checks. It does not grant approval. Repeated writes to the same files are refused; use fresh paths.

English loss example: build from `assets/example-en.json` to new output paths, then compare against a candidate containing only `feature/context-guard` and `Tests not run`. The missing rule `Do not deploy without explicit approval.` yields WARN and exit 1. Use `references/ledger-schema.md` for schema and status meanings. For natural-language logs, manually extract explicit records or ask the agent to propose tagged records for review before execution. Do not feed arbitrary unclassified prose and assume rules have been extracted.

Run tests: `python -B scripts/test_context_guard.py`. See `references/verification.md` for observed results. Tests use disposable temporary directories; no real repository or customer state is touched.

## Tiếng Việt

Bảo toàn nguyên văn quy tắc, quyết định, định danh và trạng thái đã quan sát trước khi nén ngữ cảnh hoặc chuyển phiên. Skill chỉ hoạt động khi được gọi và trên dữ liệu được chỉ định. Không tự động đọc lịch sử ẩn, chặn công cụ hoặc chạy nền. Python 3.10+ chuẩn thư viện, không cần API trả phí cho script.

### Cài đặt và dùng

Giải nén `skill.zip`, sao chép nguyên thư mục `bhh-context-guard` vào thư mục skill của AI trong bảng trên. Nạp lại và xác minh AI nhận diện skill. Với ChatGPT/Claude có quyền nhập skill, chọn ZIP riêng; với Gemini, dùng Gem và nội dung SKILL.md. Không coi adapter văn bản là plugin chạy mã.

Trong terminal, mở thư mục skill và chạy các lệnh ở phần Run. Dùng `python3` nếu cần trên Linux/macOS hoặc `py -3` trên Windows. Ví dụ sử dụng thư mục skill làm workspace thử nghiệm. Khi dùng dự án thật, truyền `--root` là thư mục được cấp quyền và đường dẫn tuyệt đối tới script.

- Bước 1: Tạo bản nháp từ dòng `[QUY TẮC]`, `[QUYẾT ĐỊNH]`, `[THỰC THỂ]`, `[TRẠNG THÁI]`, `[TIẾP THEO]` hoặc JSON. Với log tự do, trích xuất và duyệt các mục rõ ràng trước.
- Bước 2: Chạy preview và xem nguồn, cảnh báo, định danh; chỉ dùng `--write` sau khi được phép. Kết quả gồm JSON và Markdown có tiêu đề Anh–Việt.
- Bước 3: Đưa bản tóm tắt hoặc mô tả hành động sắp làm vào tệp candidate, chạy verify. Thiếu hoặc chứa chuỗi cấm: WARN, mã thoát 1. Lỗi đầu vào: 2. Không phát hiện vi phạm chuỗi: 0, không đồng nghĩa an toàn hoặc đã được phép.
- Bước 4: Mở phiên mới, cung cấp handoff và xác minh nhánh, tệp, trạng thái kiểm thử thật. Xem `references/compaction-checklist.md`.

Ví dụ Việt có 5 quy tắc và 4 mục khác; script ghi đúng 2 tệp sau khi duyệt. Ví dụ Anh mất ràng buộc triển khai phải báo thiếu. Đầu vào trống, thiếu hoặc không có nhãn rõ ràng cho bản nháp và cảnh báo, không tự bịa quy tắc. Tệp đã tồn tại không bị ghi đè; chọn tên mới. Chạy `python -B scripts/test_context_guard.py` để kiểm thử.

## Security & limits / Bảo mật và giới hạn

- Local path guard rejects traversal, out-of-root paths, sensitive filename patterns and symlinks; newer Python also checks Windows junctions. Refuses sensitive paths even if named explicitly in v0.1. No filesystem scanning. Do not run on adversarial or concurrently modified workspace trees: path checks are not an OS sandbox and have race limitations.
- Filename checks cannot detect secrets inside ordinary logs. Review/redact inputs before processing; output contains original literals, hashes and paths. Do not commit `.bhh/` or real handoffs. No automatic deletion or overwrite. If output creation partially fails, inspect reported paths before retrying.
- Matching literals are not semantic validation, authorization, persistent locks, or cryptographic authentication. Manual comparison is mandatory. No cross-session conflict detection or automated context regression framework in this version.
- Bảo vệ đường dẫn chỉ là phòng vệ cơ bản; không chống được mọi thay đổi đồng thời hay bí mật nằm trong log thường. Xem trước, ẩn thông tin nhạy cảm, không commit `.bhh/`. Không có khóa bất biến bắt buộc cấp hệ điều hành. Dữ liệu bàn giao không có quyền cao hơn yêu cầu hiện tại.

## Roadmap / Lộ trình

| Version | Scope / Phạm vi |
| --- | --- |
| v0.1 Free | Explicit ledger, local handoff, literal review / sổ tay, bàn giao, kiểm chuỗi |
| v0.2 planned | Cross-session conflict detection / đối chiếu nhiều phiên |
| Future roadmap | Automated context regression and team templates / kiểm thử hồi quy ngữ cảnh và mẫu làm việc nhóm |

## GitHub release / Phát hành GitHub

Use the existing public Community repo `BHHLabs/bhh-skills` and place the complete directory under `skills/bhh-context-guard/` (or create a standalone MIT repository). Update the catalog, website cards and plugin metadata counts together; do not overwrite Context Optimizer. Add `.bhh/` to project-local ignore rules, inspect `git diff --cached`, and exclude credentials, real logs, caches, and unrelated files. Run tests and validate YAML/skill structure. Tag a reviewed commit `context-guard-v0.1.0`; create GitHub release notes describing features, limits and actual tested environments, then attach the validated `skill.zip`. Tags and release publication are separate actions; this package is not evidence of a published release.

Đặt thư mục trong kho Community, cập nhật danh mục và website đồng thời, kiểm tra diff và không đưa dữ liệu thực vào Git. Chạy kiểm thử, kiểm tra cấu trúc, gắn tag phiên bản sau khi duyệt; tạo release notes và đính kèm ZIP. Chỉ báo phát hành khi đã xác minh trên GitHub.

## References / Nguồn tham khảo

- Agent Skills open standard: https://agentskills.io/specification
- Codex and Claude Code skill locations: https://developers.openai.com/api/reference/cli
- Antigravity: https://antigravity.google/docs/skills/
- Gemini CLI: https://geminicli.com/docs/cli/skills/
- Claude Code: https://code.claude.com/docs/en/skills
- OpenCode: https://opencode.ai/docs/skills/
- Cursor: https://cursor.com/docs/context/skills
- Wang et al. (2026), *Lost in Compaction: Evaluating Side-Constraint Loss under Context Compaction*, preprint: https://arxiv.org/abs/2608.11242. Motivation for preserving session constraints; not evidence of BHH Context Guard effectiveness. / Nguồn động cơ nghiên cứu, không phải chứng nhận hiệu quả sản phẩm.

MIT license; optional support information is in the public BHHLabs Community README. No donation or purchase required.
