# Scope / Phạm vi

Protocol reference: https://modelcontextprotocol.io/specification/2025-11-25/server/tools
Risk hints: https://blog.modelcontextprotocol.io/posts/2026-03-16-tool-annotations/

Accept a JSON object with `tools` array (the tools/list result), or a JSON-RPC 2.0 success envelope containing that object. One snapshot per file. A nonempty nextCursor means incomplete pagination. Compare the same server and complete pages only; the script cannot authenticate server identity. Hash entire tool definitions with sorted JSON keys; array order is retained, so hashes detect changes, not semantic equivalence. No network, subprocess or tool calls. Unknown schema keywords and external references are not evaluated. Findings contain indices and fixed codes, not raw content; hashes are not confidentiality guarantees. Redact secrets before input. Explicitly selected regular local files only, no links; this is not an OS sandbox and assumes files are not replaced during inspection.

Risk hints default to readOnly=false, destructive=true, idempotent=false, openWorld=true. These are conservative review signals, never permission or proof of behavior. The parser validates only the limited structural subset described in README. Missing annotations are permitted by MCP; warnings reflect review policy rather than protocol violations. A clean report is not a security guarantee.
