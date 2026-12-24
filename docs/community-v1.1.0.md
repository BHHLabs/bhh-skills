# BHH Skills Community v1.1.0 — 25/12/2026
Free update; 17 existing names and folder locations remain unchanged. Education packages are preserved separately. This is an update of the GitHub source and local tools, not a claim that every hosted agent has been tested.

## Changes / Thay đổi theo skill

| Skill | Version | Improvement |
|---|---|---|
| Developer Workflow | 1.0.1 | Reject duplicate normalized paths, control characters and trailing Windows path ambiguities; check callers and rollback. |
| Agent Debugger | 1.0.1 | Add controlled comparison for nondeterministic model failures and retry-after-write regression. |
| Skill Doctor | 0.2.0 | Scan literal bundled resource paths, bound metadata lengths, handle unresolved link cycles. |
| Local Deployer | 1.0.1 | Add real loopback and stop/restore checklist; no assumption of systemd on Termux. |
| Automation Planner | 1.0.1 | Replace repeated DAG scans with a topological queue; check long dependency chains and cycles. |
| Agent Orchestrator | 1.0.1 | Track source revision/owner; stop stale handoffs from overwriting newer work. |
| Tool Integrator | 1.0.1 | Distinguish request IDs from provider idempotency keys, reconcile cancellation after writes. |
| Agent Evaluator | 1.0.1 | Fix comparison conditions; distinguish not-run from observed outcomes, preserve valid-use cases. |
| Chatbot Designer | 1.0.1 | Define session identity, correction, cancellation and unresolved write handling. |
| Memory Manager | 1.0.1 | Check optimistic versions using a disposable DB; prefer minimal key retrieval and restore on a copy. |
| Knowledge Grounding | 1.0.1 | A title-only keyword match is not evidence of the body; verify original sources and permissions. |
| Context Optimizer | 0.2.0 | Deduplicate entire serialized records, retaining distinct source revisions, request IDs and scopes. |
| Context Guard | 0.1.1 | Optional `--require-checked` exit gate for incomplete literal coverage; default exit behavior preserved. |
| Creative Brief | 1.0.1 | Clarify unresolved rights vs confirmed rights; separate draft timelines from rendered durations. |
| Creative Director | 0.1.0-alpha.1 | Restore missing manifest/motion docs and offline planner, budget/state/reconciliation and hash preflight. |
| Image Creator | 0.1.0-alpha.1 | Restore PNG inspection and x4→x3/x2/x1 sprite export; validate alpha, crop bounds, names, overlap and ZIP. |
| Video Creator | 0.1.0-alpha.1 | Restrict helpers to local files; stream signatures include codec extra-data; decode temporary MP4 before non-overwriting output. |

## Verification / Kiểm chứng
Baseline: 56 local skill tests passed; two skill folders had missing documented resources (Creative Director and Image Creator). All 17 SKILL.md files were reviewed. After the update:
- 17/17 static skill validations; four plugin manifests and two marketplaces consistent; eight-agent-pack structure passes.
- 105 unittest cases passed, zero skipped, in Linux/Python 3.12.16 with PyYAML 6.0.3, Pillow 13.0.0 and local FFmpeg. Includes 17 repository tests plus 88 skill tests.
- Image export uses a transparent synthetic two-sprite fixture, not any game's artwork. Video test concatenates two synthetic silent color clips and decodes the result. No music generation, provider calls or billing.
- The planner test uses a 10,000-step chain; checks cycle detection and invalid prerequisites. No performance multiplier claimed.
- Skill Doctor scan: 0 errors and 0 missing references across all 17. Two heuristic warnings remain: the context guard's extensionless LICENSE is unscanned; the doctor regex itself matches its remote-execution heuristic. These are not confirmed vulnerabilities.

Reproduce in a trusted local checkout: install PyYAML and Pillow in the existing development environment, ensure FFmpeg/ffprobe available, then:
```bash
python -B scripts/verify_community.py
```
The command reports structure, unit tests and skipped tests; it does not install skills or invoke an AI API. Actual model behavior, provider integration and fresh Windows/macOS runs were not tested here; Creative tools still alpha. Never infer authority, budget or licenses from a local preflight result.
