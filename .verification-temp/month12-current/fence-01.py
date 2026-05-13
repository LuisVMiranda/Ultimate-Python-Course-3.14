from dataclasses import dataclass, asdict
import json


@dataclass(frozen=True)
class CapstoneBrief:
    app_name: str
    target_user: str
    user_task: str
    allowed_sources: list[str]
    success_criteria: list[str]
    non_goals: list[str]
    top_risks: list[str]


def build_brief() -> CapstoneBrief:
    return CapstoneBrief(
        app_name="Support Knowledge Assistant",
        target_user="support agents handling common account questions",
        user_task="draft a grounded first response from approved help notes",
        allowed_sources=["billing-policy", "login-help", "refund-rules"],
        success_criteria=[
            "answer cites at least one approved source",
            "unsupported questions return a refusal",
            "no raw private customer data is stored in monitoring events",
            "evaluation suite passes known grounding and privacy cases",
        ],
        non_goals=[
            "no live customer actions",
            "no autonomous refunds",
            "no external API dependency in the learning prototype",
        ],
        top_risks=[
            "hallucinated policy details",
            "prompt injection inside user questions",
            "logging sensitive text",
        ],
    )


def export_brief(brief: CapstoneBrief) -> str:
    return json.dumps(asdict(brief), indent=2)


if __name__ == "__main__":
    print(export_brief(build_brief()))
