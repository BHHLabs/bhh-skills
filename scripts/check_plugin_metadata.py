"""Static checks for the multi-agent Community plugin."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
def load(path):
    return json.loads((root / path).read_text(encoding="utf-8"))

manifests = [load(p) for p in ("plugin.json", ".antigravity-plugin/plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")]
assert {m["name"] for m in manifests} == {"bhh-skills-community"}
assert len({m["version"] for m in manifests}) == 1
assert all(m["description"] for m in manifests)
catalog = load("skills-catalog.json")
expected = {s["entrypoint"] for s in catalog["skills"]}
actual = {p.relative_to(root).as_posix() for p in (root / "skills").glob("*/SKILL.md")}
assert actual == expected
assert len(expected) == catalog["count"] == len(catalog["skills"])
assert "skills/bhh-agent-pro/SKILL.md" not in actual
for p in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
    m = load(p)
    assert m["name"] == "bhh-labs"
    assert len(m["plugins"]) == 1
    assert m["plugins"][0]["name"] == manifests[0]["name"]
assert load(".claude-plugin/marketplace.json")["plugins"][0]["source"]["repo"] == "BHHLabs/bhh-skills"
assert load(".agents/plugins/marketplace.json")["plugins"][0]["source"]["url"] == "https://github.com/BHHLabs/bhh-skills.git"
print(f"Static plugin checks passed: {len(actual)} skills, 4 manifests, 2 marketplaces")
