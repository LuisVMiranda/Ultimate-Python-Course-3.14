from dataclasses import dataclass


AUDIENCE_WORDS = ("learner", "developer", "student", "team", "user", "maintainer")
PURPOSE_WORDS = ("helps", "tracks", "organizes", "generates", "checks", "summarizes")


@dataclass(frozen=True)
class ReadmeOpeningReview:
    project_name: str
    problems: tuple[str, ...]

    @property
    def ready_for_revision(self) -> bool:
        return not self.problems


def review_opening(project_name: str, opening: str) -> ReadmeOpeningReview:
    lowered = opening.lower()
    problems: list[str] = []
    if project_name.lower() not in lowered:
        problems.append("opening does not name the project")
    if not any(word in lowered for word in AUDIENCE_WORDS):
        problems.append("opening does not identify an audience")
    if not any(word in lowered for word in PURPOSE_WORDS):
        problems.append("opening does not explain a useful purpose")
    if "production ready" in lowered or "expert" in lowered:
        problems.append("opening uses an inflated claim")
    return ReadmeOpeningReview(project_name=project_name, problems=tuple(problems))


opening = (
    "Study Ledger helps Python learners track practice sessions, evidence, "
    "and next actions in a small local JSON file."
)
review = review_opening("Study Ledger", opening)
print(review.ready_for_revision)
print(review.problems)
