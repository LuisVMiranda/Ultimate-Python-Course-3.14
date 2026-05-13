from dataclasses import dataclass, asdict
import json
import unittest


@dataclass(frozen=True)
class Resource:
    resource_id: str
    tags: dict[str, str]


@dataclass(frozen=True)
class TagDelta:
    key: str
    before: str | None
    after: str


@dataclass(frozen=True)
class PlanItem:
    resource_id: str
    action: str
    deltas: tuple[TagDelta, ...]
    reason: str


def build_plan(resources: list[Resource], desired_tags: dict[str, str]) -> list[PlanItem]:
    plan: list[PlanItem] = []
    for resource in sorted(resources, key=lambda item: item.resource_id):
        deltas = tuple(
            TagDelta(key=key, before=resource.tags.get(key), after=value)
            for key, value in sorted(desired_tags.items())
            if resource.tags.get(key) != value
        )
        if deltas:
            plan.append(PlanItem(resource.resource_id, "update", deltas, "desired tags differ"))
        else:
            plan.append(PlanItem(resource.resource_id, "no-op", (), "already matches desired tags"))
    return plan


def summarize_plan(plan: list[PlanItem]) -> dict[str, int]:
    return {
        "total": len(plan),
        "updates": sum(1 for item in plan if item.action == "update"),
        "no_ops": sum(1 for item in plan if item.action == "no-op"),
    }


def plan_to_json(plan: list[PlanItem]) -> str:
    return json.dumps([asdict(item) for item in plan], indent=2, sort_keys=True)


class DryRunPlanTests(unittest.TestCase):
    def test_plan_marks_updates_and_no_ops(self) -> None:
        resources = [
            Resource("vm-2", {"owner": "old"}),
            Resource("vm-1", {"owner": "platform", "env": "dev"}),
        ]
        plan = build_plan(resources, {"owner": "platform", "env": "dev"})
        self.assertEqual([item.resource_id for item in plan], ["vm-1", "vm-2"])
        self.assertEqual(plan[0].action, "no-op")
        self.assertEqual(plan[1].action, "update")
        self.assertEqual(summarize_plan(plan), {"total": 2, "updates": 1, "no_ops": 1})

    def test_plan_json_is_reviewable(self) -> None:
        plan = build_plan([Resource("bucket-1", {})], {"owner": "data"})
        encoded = plan_to_json(plan)
        self.assertIn('"resource_id": "bucket-1"', encoded)
        self.assertIn('"action": "update"', encoded)


if __name__ == "__main__":
    unittest.main()
