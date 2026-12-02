"""Run the ADR 0001 validator, report SARIF and reject errors/new warnings."""
import json
import os
import subprocess
from pathlib import Path


def main():
    result = subprocess.run(
        [os.environ["VALIDATOR"], "validate", "structure", "-o", "json", "skills"],
        capture_output=True, text=True, timeout=60, check=False,
    )
    assert result.returncode in (0, 1, 2), result.stderr
    data = json.loads(result.stdout)
    reports = data["skills"]
    assert reports, "no skill reports"
    assert len(reports) == len(list(Path("skills").glob("*/SKILL.md")))
    root = Path.cwd().resolve()
    # Baseline to reduce: exact existing file/message, never a global exemption.
    baseline = ("skills/authoring-dataverse-plugin-scenarios/SKILL.md",
                "SKILL.md body is 5638 tokens (spec recommends < 5000)")
    findings, blocked, diagnosed = [], 0, 0
    for report in reports:
        for item in report["results"]:
            if item["level"] not in ("warning", "error"):
                continue
            diagnosed += 1
            path = (Path(report["skill_dir"]) / item.get("file", "SKILL.md")).resolve()
            relative = path.relative_to(root).as_posix()
            message, level = item["message"], item["level"]
            blocked += level == "error" or (relative, message) != baseline
            findings.append({
                "ruleId": "skill-structure", "level": level,
                "message": {"text": message},
                "locations": [{"physicalLocation": {
                    "artifactLocation": {"uri": relative}, "region": {"startLine": 1},
                }}],
            })
            print(f"{relative}: {level}: {message}")
    assert diagnosed == data["errors"] + data["warnings"], "inconsistent report"
    sarif = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0", "runs": [{
            "tool": {"driver": {"name": "skill-validator", "rules": [{
                "id": "skill-structure", "shortDescription": {"text": "Skill structure"},
            }]}}, "results": findings,
        }],
    }
    Path("results.sarif").write_text(json.dumps(sarif))
    return int(blocked > 0)


if __name__ == "__main__":
    raise SystemExit(main())
