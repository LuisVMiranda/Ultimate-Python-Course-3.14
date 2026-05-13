from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModuleCard:
    name: str
    responsibility: str
    risk_boundary: str
    proof: str


def build_capstone_plan() -> list[ModuleCard]:
    return [
        ModuleCard("money.py", "Parse and quantize money values", "No float money math", "Decimal unit tests"),
        ModuleCard("ledger.py", "Load fictional CSV transactions", "Reject missing IDs and bad amounts", "Fixture tests"),
        ModuleCard("reconcile.py", "Compare ledger and statement references", "Findings are review prompts", "Mismatch tests"),
        ModuleCard("audit.py", "Create hash-linked audit events", "Tamper-evident, not tamper-proof", "Chain validation tests"),
        ModuleCard("report.py", "Write minimized JSON summaries", "No raw account labels or private notes", "Leak tests"),
        ModuleCard("cli.py", "Expose safe local commands", "No live services or secrets", "CLI smoke tests"),
    ]


def render_plan(cards: list[ModuleCard]) -> str:
    lines = ["Fintech capstone module plan", ""]
    for card in cards:
        lines.append(f"- {card.name}: {card.responsibility}")
        lines.append(f"  Boundary: {card.risk_boundary}")
        lines.append(f"  Proof: {card.proof}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(render_plan(build_capstone_plan()))