# Manifest contract / Hợp đồng dự án
Copy assets/project.example.json and change it to fit the authorized task. Use integer **minor units** in one declared currency (VND units, USD cents). Never put an unknown price equal to zero; do not submit a paid job until price and permission are known.
- schema_version 1.0, currency, budget, duration_ms; scenes each with unique id, positive duration_ms, input_version, estimate and state.
- planned: no actual_cost/job_id. submitted/unknown: stable job_id and estimate; block new work until reconciliation. failed/rendered/verified: confirmed actual_cost (0 only if confirmed). New logical job gets a new ID.
- verified: artifact relative to --root (default manifest parent), SHA-256, artifact_input_version equal to input_version, qa_reviewed true. Script checks paths and file hashes, not visual quality; human/agent must actually inspect media.
Run python scripts/plan.py assets/project.example.json. Exit 0 means local preflight passed, not provider authorization. Exit 1 means fix validation, budget or pending reconciliation.
