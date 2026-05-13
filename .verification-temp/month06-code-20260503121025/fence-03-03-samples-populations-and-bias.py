from __future__ import annotations

from dataclasses import dataclass
from collections import Counter


SURVEY_ROWS = [
    {"segment": "Starter", "satisfaction": 4, "completed_on_mobile": True},
    {"segment": "Starter", "satisfaction": 5, "completed_on_mobile": True},
    {"segment": "Starter", "satisfaction": 3, "completed_on_mobile": False},
    {"segment": "Pro", "satisfaction": 4, "completed_on_mobile": True},
    {"segment": "Pro", "satisfaction": 4, "completed_on_mobile": False},
    {"segment": "Enterprise", "satisfaction": 5, "completed_on_mobile": False},
]


@dataclass(frozen=True)
class SampleAudit:
    row_count: int
    segment_counts: dict[str, int]
    small_segments: tuple[str, ...]
    mobile_share: float
    caveats: tuple[str, ...]


def audit_sample(rows: list[dict[str, object]], minimum_segment_size: int = 3) -> SampleAudit:
    if not rows:
        raise ValueError("Sample audit requires at least one row.")

    segments: list[str] = []
    mobile_count = 0
    for row in rows:
        segment = str(row["segment"]).strip()
        if not segment:
            raise ValueError("Segment cannot be blank.")
        score = int(row["satisfaction"])
        if score < 1 or score > 5:
            raise ValueError("Satisfaction must be between 1 and 5.")
        segments.append(segment)
        if bool(row["completed_on_mobile"]):
            mobile_count += 1

    counts = Counter(segments)
    small = tuple(sorted(segment for segment, count in counts.items() if count < minimum_segment_size))
    caveats = []
    if small:
        caveats.append("Some segments are too small for confident comparison.")
    if mobile_count == 0 or mobile_count == len(rows):
        caveats.append("Survey device mix is one-sided; collection channel may affect results.")
    caveats.append("Survey respondents may not represent all customers.")

    return SampleAudit(
        row_count=len(rows),
        segment_counts=dict(sorted(counts.items())),
        small_segments=small,
        mobile_share=round(mobile_count / len(rows), 3),
        caveats=tuple(caveats),
    )


if __name__ == "__main__":
    audit = audit_sample(SURVEY_ROWS)
    print(audit)
