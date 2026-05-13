from dataclasses import dataclass


@dataclass(frozen=True)
class ConceptAnswer:
    concept: str
    plain: str
    formal: str
    example: str
    boundary: str


def format_answer(answer: ConceptAnswer) -> str:
    sections = [
        f"Concept: {answer.concept}",
        f"Plain answer: {answer.plain}",
        f"Formal term: {answer.formal}",
        f"Small example: {answer.example}",
        f"Boundary: {answer.boundary}",
    ]
    return "\n".join(sections)


answer = ConceptAnswer(
    concept="dictionary",
    plain="A dictionary is a lookup table where a name points to a value.",
    formal="Python dictionaries are mutable mappings from hashable keys to values.",
    example="A fictional help desk script can map ticket IDs to ticket status strings.",
    boundary="This answer does not prove deep performance knowledge; it covers beginner usage.",
)

print(format_answer(answer))