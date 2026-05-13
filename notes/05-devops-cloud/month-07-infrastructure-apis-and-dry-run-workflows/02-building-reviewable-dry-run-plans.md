# 02 - Building Reviewable Dry-Run Plans

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain dry-run plans in everyday language.
- Compare current resource tags with desired tags.
- Build a reviewable change plan without applying changes.
- Mark no-op resources so automation stays idempotent.

## 🧠 Layman Explanation

A dry-run plan is a shopping list for a change. It says what would be bought, skipped, or changed before money leaves your account. In infrastructure work, the plan says which resources would be updated before the script has permission to update them.

The plan should be readable by a human and precise enough for a program. A teammate should be able to answer, "Which resources change, which tags change, and which resources are already correct?"

> Mental model: dry-run output is not a preview decoration; it is the review contract.

## 🌍 Why This Matters

Professional infrastructure teams use plans to reduce surprise. Tools such as Terraform popularized plan-before-apply workflows, but the same principle applies to small Python scripts. If a Python tool cannot explain what it will change, it is not ready to change shared infrastructure.

| Plan Field | Purpose | Review Question |
|---|---|---|
| Resource ID | Identifies target | Is this resource in scope? |
| Action | Shows update or no-op | Is the script avoiding unnecessary writes? |
| Before | Shows current value | Is the current state understood? |
| After | Shows desired value | Is the target state approved? |
| Reason | Explains the decision | Can another operator trust the plan? |

## 📚 Concept Walkthrough

Planning tag updates is a comparison problem:

1. Read the current tags for each resource.
2. Compare each desired tag key with the current value.
3. Record an `update` when values differ or are missing.
4. Record a `no-op` when all desired values already match.
5. Sort the plan so repeated runs produce stable output.

The plan must not call an update method. A dry-run function that mutates state is not a dry run.

## 💻 Code Example

This example builds a dry-run plan from current fake resources.

```python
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
```

## ⚠️ Common Mistakes

- Printing only "3 resources will change" without showing which fields change.
- Treating resources that are already correct as failures.
- Producing plans in random order, which makes review diffs noisy.
- Hiding missing current values instead of showing `before: null`.

## 💡 Reminder

A useful dry run should let someone approve or reject the change without reading the source code.

## 🧼 Clean-Code Lens

- Keep plan items immutable with frozen data classes.
- Sort resources and tag keys for stable output.
- Use explicit actions such as `update` and `no-op`.
- Return structured data before formatting JSON.
- Avoid provider-specific names in the planning core.

## 🧪 Practice Tasks

1. Add an `ignored` action for resources that have a `locked=true` tag.
2. Add a summary count for total tag deltas.
3. Write a short text summary from the same plan data.
4. Explain why stable ordering helps code review and incident review.

## ✅ Knowledge Check

1. What question should a dry-run plan answer?
2. Why does the example include `no-op` items?
3. Which function converts plan data into JSON?
4. Why should planning code avoid update calls?
5. What makes a plan reviewable by a teammate?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: what would change, before, after, resource id
  WATCH: idempotency, already correct resources, stable ordering
  CONSIDER: plan_to_json, structured data before text
  WATCH: dry-run must not mutate provider state
END
```

## 🔗 Resources

- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Terraform plan workflow documentation](https://developer.hashicorp.com/terraform/cli/commands/plan)

## 🧭 Takeaways

- Dry-run plans are review contracts.
- No-op entries prove the tool understands idempotency.
- Stable structured output makes infrastructure changes easier to inspect.
