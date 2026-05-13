# 06 - Threat Model Document Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local threat model document generator.
- Validate model inputs for assets, actors, data flows, assumptions, and controls.
- Generate STRIDE-style defensive review prompts.
- Prioritize findings with transparent ratings.
- Write redacted JSON and Markdown reports.
- Test model validation, scoring, redaction, and output files.

## 🧠 Layman Explanation

This capstone is a security review secretary. It reads an approved description of a small Python app, checks whether the description is complete, asks structured "what could go wrong?" questions, and writes a document a team can review.

It does not attack anything. It does not scan a server. It does not prove a vulnerability. It turns design notes into a careful defensive checklist.

> Mental model: the generator organizes the conversation; humans still own the security decisions.

## 🌍 Why This Matters

This capstone creates strong portfolio evidence for secure development, application security foundations, DevOps collaboration, and technical writing. It combines structured data modeling, local file handling, redaction, risk prioritization, and `unittest` coverage.

The project also teaches professional humility. Security tooling should clearly say what it knows, what it assumes, and what still needs human review.

## 📚 Concept Walkthrough

| Component | Responsibility | Safety Rule |
|---|---|---|
| Loader | Read approved local JSON | Enforce file size and local path boundaries |
| Validator | Check model completeness | Report missing assets, owners, flows, and controls |
| Analyzer | Generate review findings | Use STRIDE prompts without exploit instructions |
| Prioritizer | Sort work queue | Keep scoring transparent and deterministic |
| Reporter | Write JSON and Markdown | Redact sensitive text and separate facts from assumptions |
| Tests | Prove behavior | Use local fixtures and deterministic inputs |

The input model is intentionally small. A beginner should be able to inspect every field and explain why it exists.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


MAX_MODEL_BYTES = 1_000_000
RATING_SCORES = {"low": 1, "medium": 2, "high": 3}
BOUNDARY_CONTROLS = {"validation", "authentication", "authorization"}


@dataclass(frozen=True)
class Asset:
    asset_id: str
    name: str
    classification: str
    owner: str


@dataclass(frozen=True)
class Actor:
    name: str
    trust_level: str


@dataclass(frozen=True)
class DataFlow:
    flow_id: str
    source: str
    destination: str
    data: str
    crosses_trust_boundary: bool
    controls: tuple[str, ...]


@dataclass(frozen=True)
class ThreatFinding:
    finding_id: str
    category: str
    scenario: str
    impact: str
    likelihood: str
    confidence: str
    control: str
    next_step: str


@dataclass(frozen=True)
class ThreatModel:
    app_name: str
    owner: str
    assets: tuple[Asset, ...]
    actors: tuple[Actor, ...]
    data_flows: tuple[DataFlow, ...]
    assumptions: tuple[str, ...]


def ensure_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("model path must stay inside the approved workspace")
    return resolved


def redact(text: str) -> str:
    redacted = re.sub(r"(?i)(token|secret|password|api_key)=\S+", r"\1=[REDACTED]", text)
    redacted = re.sub(r"(?i)bearer\s+[a-z0-9._-]+", "Bearer [REDACTED]", redacted)
    return redacted[:900] + ("...[TRUNCATED]" if len(redacted) > 900 else "")


def redact_payload(value: object) -> object:
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, list):
        return [redact_payload(item) for item in value]
    if isinstance(value, dict):
        return {str(key): redact_payload(item) for key, item in value.items()}
    return value


def load_model(path: Path, workspace: Path | None = None) -> ThreatModel:
    if workspace is not None:
        path = ensure_inside_workspace(workspace, path)
    if path.stat().st_size > MAX_MODEL_BYTES:
        raise ValueError("model file is too large for this training tool")
    data = json.loads(path.read_text(encoding="utf-8"))
    return ThreatModel(
        app_name=str(data["app_name"]),
        owner=str(data["owner"]),
        assets=tuple(Asset(**item) for item in data.get("assets", [])),
        actors=tuple(Actor(**item) for item in data.get("actors", [])),
        data_flows=tuple(
            DataFlow(
                flow_id=str(item["flow_id"]),
                source=str(item["source"]),
                destination=str(item["destination"]),
                data=str(item["data"]),
                crosses_trust_boundary=bool(item["crosses_trust_boundary"]),
                controls=tuple(str(control).lower() for control in item.get("controls", [])),
            )
            for item in data.get("data_flows", [])
        ),
        assumptions=tuple(str(item) for item in data.get("assumptions", [])),
    )


def validate_model(model: ThreatModel) -> list[str]:
    findings: list[str] = []
    if not model.app_name.strip():
        findings.append("model: missing app name")
    if not model.owner.strip():
        findings.append("model: missing owner")
    if not model.assets:
        findings.append("assets: at least one asset is required")
    if not model.actors:
        findings.append("actors: at least one actor is required")
    if not model.data_flows:
        findings.append("data_flows: at least one data flow is required")
    if not model.assumptions:
        findings.append("assumptions: at least one assumption is required")

    asset_ids = set()
    for asset in model.assets:
        if asset.asset_id in asset_ids:
            findings.append(f"asset {asset.asset_id}: duplicate asset ID")
        asset_ids.add(asset.asset_id)
        if not asset.owner.strip():
            findings.append(f"asset {asset.asset_id}: missing owner")

    flow_ids = set()
    for flow in model.data_flows:
        if flow.flow_id in flow_ids:
            findings.append(f"flow {flow.flow_id}: duplicate flow ID")
        flow_ids.add(flow.flow_id)
        controls = set(flow.controls)
        if flow.crosses_trust_boundary:
            missing = sorted(BOUNDARY_CONTROLS - controls)
            if missing:
                findings.append(f"flow {flow.flow_id}: missing trust-boundary controls: {', '.join(missing)}")
        if "secret" in flow.data.lower() and "redaction" not in controls:
            findings.append(f"flow {flow.flow_id}: secret-like data needs redaction control")
    return findings


def make_finding(index: int, category: str, scenario: str, control: str, impact: str, likelihood: str, confidence: str) -> ThreatFinding:
    return ThreatFinding(
        finding_id=f"T{index:03d}",
        category=category,
        scenario=scenario,
        impact=impact,
        likelihood=likelihood,
        confidence=confidence,
        control=control,
        next_step=f"Review or test control: {control}",
    )


def analyze_model(model: ThreatModel) -> list[ThreatFinding]:
    findings: list[ThreatFinding] = []
    counter = 1
    for flow in model.data_flows:
        controls = set(flow.controls)
        if flow.crosses_trust_boundary and "authentication" not in controls:
            findings.append(make_finding(counter, "Spoofing", f"{flow.source} may send data to {flow.destination} without a documented authentication control.", "authentication", "high", "medium", "medium"))
            counter += 1
        if flow.crosses_trust_boundary and "authorization" not in controls:
            findings.append(make_finding(counter, "Elevation of Privilege", f"{flow.destination} may process data from {flow.source} without a documented authorization control.", "authorization", "high", "medium", "medium"))
            counter += 1
        if "validation" not in controls:
            findings.append(make_finding(counter, "Tampering", f"{flow.data} may reach {flow.destination} without documented validation.", "validation", "medium", "medium", "medium"))
            counter += 1
        if any(asset.classification in {"confidential", "restricted"} for asset in model.assets) and "redaction" not in controls:
            findings.append(make_finding(counter, "Information Disclosure", f"Reports or logs around {flow.flow_id} may expose sensitive model details.", "redaction", "medium", "medium", "low"))
            counter += 1
        if "rate limit" not in controls and flow.crosses_trust_boundary:
            findings.append(make_finding(counter, "Denial of Service", f"{flow.source} may repeatedly call {flow.destination} without a documented rate limit.", "rate limit", "medium", "low", "low"))
            counter += 1
    return prioritize_findings(findings)


def priority_score(finding: ThreatFinding) -> int:
    return RATING_SCORES[finding.impact] * 3 + RATING_SCORES[finding.likelihood] * 2 + RATING_SCORES[finding.confidence]


def prioritize_findings(findings: list[ThreatFinding]) -> list[ThreatFinding]:
    return sorted(findings, key=lambda item: (-priority_score(item), item.finding_id))


def build_report_payload(model: ThreatModel, validation_findings: list[str], threat_findings: list[ThreatFinding]) -> dict[str, object]:
    return {
        "generated_by": "training-threat-model-document-generator",
        "scope_note": "Approved local design description only; findings are defensive review prompts, not proof of exploitation.",
        "app_name": model.app_name,
        "owner": model.owner,
        "summary": {
            "assets": len(model.assets),
            "actors": len(model.actors),
            "data_flows": len(model.data_flows),
            "assumptions": len(model.assumptions),
            "validation_findings": len(validation_findings),
            "threat_findings": len(threat_findings),
        },
        "assets": [asdict(asset) for asset in model.assets],
        "actors": [asdict(actor) for actor in model.actors],
        "data_flows": [asdict(flow) for flow in model.data_flows],
        "assumptions": list(model.assumptions),
        "validation_findings": validation_findings,
        "threat_findings": [asdict(finding) | {"priority_score": priority_score(finding)} for finding in threat_findings],
    }


def write_reports(payload: dict[str, object], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    redacted_json = redact_payload(payload)
    (output_dir / "threat-model.json").write_text(json.dumps(redacted_json, indent=2, sort_keys=True), encoding="utf-8")

    summary = payload["summary"]
    findings = payload["threat_findings"]
    validation = payload["validation_findings"]
    if not isinstance(summary, dict) or not isinstance(findings, list) or not isinstance(validation, list):
        raise TypeError("report payload has invalid shape")

    lines = [
        f"# Threat Model: {redact(str(payload['app_name']))}",
        "",
        str(payload["scope_note"]),
        "",
        "## Summary",
        "",
        f"- Owner: {redact(str(payload['owner']))}",
        f"- Assets: {summary['assets']}",
        f"- Actors: {summary['actors']}",
        f"- Data flows: {summary['data_flows']}",
        f"- Validation findings: {summary['validation_findings']}",
        f"- Threat findings: {summary['threat_findings']}",
        "",
        "## Data Flows",
        "",
    ]
    flows = payload["data_flows"]
    if isinstance(flows, list) and flows:
        for flow in flows:
            if isinstance(flow, dict):
                controls = ", ".join(str(item) for item in flow.get("controls", []))
                lines.append(
                    f"- `{flow['flow_id']}` {redact(str(flow['source']))} -> "
                    f"{redact(str(flow['destination']))}: {redact(str(flow['data']))}. Controls: {redact(controls)}"
                )
    else:
        lines.append("- No data flows documented.")
    lines.extend([
        "",
        "## Validation Findings",
        "",
    ])
    lines.extend(f"- {redact(str(item))}" for item in validation) if validation else lines.append("- No model completeness findings.")
    lines.extend(["", "## Threat Review Findings", ""])
    if findings:
        for finding in findings:
            if isinstance(finding, dict):
                lines.append(
                    f"- `{finding['finding_id']}` `{finding['category']}` score={finding['priority_score']}: "
                    f"{redact(str(finding['scenario']))} Control: {redact(str(finding['control']))}. Next: {redact(str(finding['next_step']))}"
                )
    else:
        lines.append("- No threat prompts were generated from the supplied model.")
    lines.extend(["", "## Review Notes", "", "- Confirm assumptions with the owning team.", "- Link implemented controls to tests or code review evidence.", "- Revisit this model when entry points, assets, roles, or data flows change."])
    (output_dir / "threat-model.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="threat-model-doc", suggest_on_error=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    workspace = Path(args.workspace)
    model_path = Path(args.model)
    output_dir = Path(args.output_dir)
    model = load_model(model_path, workspace)
    validation_findings = validate_model(model)
    threat_findings = analyze_model(model)
    write_reports(build_report_payload(model, validation_findings, threat_findings), output_dir)
    return 1 if validation_findings or threat_findings else 0


class ThreatModelDocumentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month07-capstone")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "workspace"
        self.output = self.base / "out"
        self.workspace.mkdir(parents=True)
        self.output.mkdir(parents=True)
        self.model_path = self.workspace / "model.json"
        self.model_path.write_text(
            json.dumps(
                {
                    "app_name": "Training Notes App",
                    "owner": "web team",
                    "assets": [{"asset_id": "A1", "name": "private notes", "classification": "restricted", "owner": "web team"}],
                    "actors": [{"name": "logged-in user", "trust_level": "authenticated"}],
                    "data_flows": [
                        {
                            "flow_id": "DF1",
                            "source": "browser form",
                            "destination": "Python notes handler",
                            "data": "note text and secret=abc123",
                            "crosses_trust_boundary": True,
                            "controls": ["validation"],
                        }
                    ],
                    "assumptions": ["Users may only access their own notes."],
                }
            ),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        if self.base.exists():
            shutil.rmtree(self.base)

    def test_validation_finds_missing_boundary_controls(self) -> None:
        model = load_model(self.model_path, self.workspace)
        findings = validate_model(model)
        joined = "\n".join(findings)
        self.assertIn("authentication", joined)
        self.assertIn("authorization", joined)
        self.assertIn("redaction", joined)

    def test_analyzer_generates_prioritized_findings(self) -> None:
        model = load_model(self.model_path, self.workspace)
        findings = analyze_model(model)
        categories = {finding.category for finding in findings}
        self.assertIn("Spoofing", categories)
        self.assertIn("Elevation of Privilege", categories)
        self.assertGreaterEqual(priority_score(findings[0]), priority_score(findings[-1]))

    def test_reports_are_written_and_redacted(self) -> None:
        exit_code = main(["--workspace", str(self.workspace), "--model", str(self.model_path), "--output-dir", str(self.output)])
        self.assertEqual(exit_code, 1)
        markdown = (self.output / "threat-model.md").read_text(encoding="utf-8")
        json_report = (self.output / "threat-model.json").read_text(encoding="utf-8")
        self.assertIn("Threat Model", markdown)
        self.assertIn("[REDACTED]", markdown)
        self.assertIn("[REDACTED]", json_report)

    def test_path_must_stay_inside_workspace(self) -> None:
        outside = self.base / "outside.json"
        outside.write_text("{}", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_model(outside, self.workspace)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        raise SystemExit(main())
```

Run this as a normal script. With no arguments, it runs embedded tests. With CLI arguments, it reads an approved local model JSON file and writes redacted threat-model reports.

## ⚠️ Common Mistakes

- Turning the generator into a scanner or exploit tester.
- Accepting model files from outside the approved workspace.
- Writing findings as confirmed vulnerabilities without evidence.
- Forgetting to redact secrets from model descriptions.
- Hiding missing model sections because the output looks cleaner.
- Leaving scoring rules unexplained.

## 💡 Reminder

The capstone is complete when it produces a reviewable artifact that is honest about scope, evidence, assumptions, findings, and next steps.

## 🧼 Clean-Code Lens

- Keep loading, validation, analysis, scoring, reporting, CLI parsing, and tests separate.
- Use dataclasses for structured model records.
- Enforce local workspace boundaries before reading files.
- Keep scoring simple, transparent, and deterministic.
- Write reports that support human review instead of replacing it.

## 🧪 Practice Tasks

1. Add support for a `decisions` section with owner and status.
2. Add a model rule that every restricted asset must appear in at least one data flow.
3. Add a `--fail-on-high` CLI option for CI-style review.
4. Add a Markdown table for assets and data flows.
5. Write a portfolio README that explains what the tool does not do.

## ✅ Knowledge Check

1. Why does the capstone use local JSON instead of inspecting a live app?
2. Why does the analyzer generate prompts instead of confirmed vulnerabilities?
3. Why is redaction applied before writing reports?
4. Why does path boundary checking matter?
5. What makes this capstone useful portfolio evidence?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: authorization, deterministic fixtures, no scanning, safe training
END

CHECK 2
BEGIN
  CONSIDER: evidence limits, design review, human confirmation
END

CHECK 3
BEGIN
  CONSIDER: model sensitivity, secrets, private architecture, sharing boundary
END

CHECK 4
BEGIN
  CONSIDER: workspace scope, path traversal, approved files only
END

CHECK 5
BEGIN
  CONSIDER: structured data, validation, reports, tests, security communication
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
- [OWASP Threat Modeling Process](https://owasp.org/www-community/Threat_Modeling_Process)

## 🧭 Takeaways

- A threat model document generator is defensive documentation tooling.
- Strong security reports separate validation gaps, threat prompts, assumptions, and next steps.
- Tests make the capstone credible by proving redaction, scoring, output, and boundary behavior.
