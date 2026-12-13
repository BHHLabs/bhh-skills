# Verification / Kết quả xác minh

Actual run: Linux x86_64, Python 3.13.5, 2026-12-13. Command: `PYTHONUTF8=1 python -B scripts/test_context_guard.py`.

Initial run: 23 tests, 1 failure and 4 errors caused by tagged text starting with `[` being misclassified as JSON. Corrected input discriminator; reran the entire suite: 23 passed, zero failures/errors/skips. See bundled `test-results.txt` for exact final unittest output.

- Vietnamese fixture: 5 rules retained, 9 total entries, JSON and Markdown actually written in a temporary workspace; verifier found no missing literal.
- English loss fixture: missing deploy approval rule reported, CLI exit 1.
- Unclassified/empty/missing input: draft, no invented rules.
- Other tests: literal case, forbidden literal, semantic disclaimer, invalid schema, duplicates/provenance, conflicting decisions preserved, traversal, sensitive paths, symlink, explicit write approval, no overwrite.

Only Linux/Python 3.13.5 was actually tested. Python 3.10+ is the implementation target; Windows, macOS and native agent integrations remain untested. No long-horizon LLM benchmark was run. These tests verify deterministic tools, not model behavior or semantic constraint preservation.

Đã chạy thật 23/23 trên Linux sau khi sửa lỗi phân loại đầu vào. Chưa chạy Windows, macOS, từng AI Agent hoặc benchmark dài hạn. Không suy diễn kết quả kiểm thử script thành chứng nhận AI tuân thủ quy tắc.
