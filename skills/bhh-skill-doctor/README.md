# BHH Skill Doctor v0.1.1

A read-only static review tool for AI agent skills. It checks basic SKILL.md metadata, local Markdown links, suspicious instruction patterns and potential secrets. It does not run target code or send data over the network.

## Quick start

Use Python 3.10+ in a trusted virtual environment. Install PyYAML from a trusted package source (the scanner itself requires no AI API).

    python -m pip install PyYAML
    python scripts/doctor.py /path/to/skill --json
    python -m unittest discover -s scripts -v

Exit codes: 0 no findings, 1 warnings, 2 errors. See SKILL.md for agent instructions. Copy the complete skill directory into the skill location supported by your agent; platform-specific installation has not been verified.

Limitations: heuristic checks can miss threats or flag harmless examples; this is not a sandbox, a full YAML schema validator, or a security certification. Unrecognized file types, large files and symlinks are reported or skipped. Do not run untrusted code.

## Tiếng Việt

Công cụ kiểm tra tĩnh Skill AI, phát hiện metadata lỗi, liên kết thiếu, dấu hiệu lệnh nguy hiểm và thông tin bí mật. Chạy các lệnh ở trên trong môi trường Python đáng tin cậy. Không chạy mã nguồn của Skill đích, không cần API AI. Kết quả chỉ là cảnh báo sơ bộ, không bảo đảm an toàn tuyệt đối.

Born in Vietnam. Built for the World.

## v0.1.1 / Nâng cấp

- Enforce name (64), description (1024) and optional compatibility (500) character limits, following https://agentskills.io/specification.
- Reject duplicate YAML mapping keys, non-string keys and YAML merge keys using a SafeLoader subclass; this is a conservative local policy, not a full specification validator.
- Preserve existing checks, output schema and exit codes; add eight regression tests.
- Kiểm tra giới hạn độ dài metadata, từ chối khóa YAML trùng và khóa merge. Giữ nguyên giao diện CLI và các kiểm tra cũ.
