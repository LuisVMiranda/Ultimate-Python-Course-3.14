# 03 - Approval Gates, Idempotency, And Apply Mode

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain approval gates and idempotency in everyday language.
- Require an explicit approval token before apply mode runs.
- Apply only planned tag updates with a fake provider client.
- Verify that repeated runs avoid unnecessary writes.

## 🧠 Layman Explanation

An approval gate is like the final confirmation screen before sending a bank transfer. It slows the process down on purpose because the action has consequences.

Idempotency means doing the same operation again does not keep changing things. If the tag is already correct, the script should not write it again. In infrastructure work, idempotency reduces noise, cost, rate-limit pressure, and accidental churn.

> Mental model: apply mode should be boring because the plan already explained the change.

## 🌍 Why This Matters

Many production accidents happen when an automation path quietly switches from preview to action. Professional tools make that transition explicit. They also avoid needless updates because every provider call can create logs, alerts, version history, charges, or throttling.

| Safety Habit | Why It Exists | Python Design Move |
|---|---|---|
| Approval token | Prevents accidental apply | Require a specific value |
| Plan reuse | Avoids hidden scope changes | Apply from plan items |
| Idempotency | Avoids repeated writes | Skip no-op items |
| Fake client tests | Protects live accounts | Simulate provider behavior |
| Clear result records | Supports review | Return structured results |

## 📚 Concept Walkthrough

Apply mode should not rediscover scope casually. A safer sequence is:

1. Build or load a reviewed plan.
2. Check that apply mode has an explicit approval token.
3. Skip `no-op` plan items.
4. Update only resources listed as `update`.
5. Record success or failure for each attempted resource.

This lesson uses a fake provider client. The shape mirrors real SDK work, but it avoids credentials and production resources.

## 💻 Code Example

This example applies planned tag updates only after approval.

```python
from dataclasses import dataclass
import unittest


APPROVAL_TOKEN = "APPROVE-TAG-UPDATE"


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


@dataclass(frozen=True)
class ApplyResult:
    resource_id: str
    status: str
    message: str


class FakeTagClient:
    def __init__(self, tags_by_id: dict[str, dict[str, str]]) -> None:
        self.tags_by_id = tags_by_id
        self.update_calls: list[str] = []

    def update_tags(self, resource_id: str, tags: dict[str, str]) -> None:
        if resource_id not in self.tags_by_id:
            raise KeyError(resource_id)
        self.tags_by_id[resource_id].update(tags)
        self.update_calls.append(resource_id)


def require_approval(mode: str, approval_token: str | None) -> None:
    if mode == "dry-run":
        return
    if mode != "apply":
        raise ValueError("mode must be dry-run or apply")
    if approval_token != APPROVAL_TOKEN:
        raise PermissionError("apply mode requires explicit approval token")


def apply_plan(client: FakeTagClient, plan: list[PlanItem], approval_token: str | None) -> list[ApplyResult]:
    require_approval("apply", approval_token)
    results: list[ApplyResult] = []
    for item in plan:
        if item.action == "no-op":
            results.append(ApplyResult(item.resource_id, "skipped", "already matches desired tags"))
            continue
        tags = {delta.key: delta.after for delta in item.deltas}
        try:
            client.update_tags(item.resource_id, tags)
        except KeyError:
            results.append(ApplyResult(item.resource_id, "failed", "resource missing during apply"))
        else:
            results.append(ApplyResult(item.resource_id, "updated", f"{len(tags)} tag changes applied"))
    return results


class ApprovalAndApplyTests(unittest.TestCase):
    def test_apply_requires_approval(self) -> None:
        client = FakeTagClient({"vm-1": {}})
        plan = [PlanItem("vm-1", "update", (TagDelta("owner", None, "platform"),))]
        with self.assertRaises(PermissionError):
            apply_plan(client, plan, approval_token=None)

    def test_apply_skips_no_ops_and_updates_only_needed_resources(self) -> None:
        client = FakeTagClient({"vm-1": {"owner": "platform"}, "vm-2": {}})
        plan = [
            PlanItem("vm-1", "no-op", ()),
            PlanItem("vm-2", "update", (TagDelta("owner", None, "platform"),)),
        ]
        results = apply_plan(client, plan, APPROVAL_TOKEN)
        self.assertEqual([result.status for result in results], ["skipped", "updated"])
        self.assertEqual(client.update_calls, ["vm-2"])
        self.assertEqual(client.tags_by_id["vm-2"]["owner"], "platform")


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Letting `--apply` be the default behavior.
- Applying from live discovery after someone reviewed an older plan.
- Updating resources that already match the desired state.
- Treating failed updates as successful because the script reached the end.

## 💡 Reminder

Approval gates are not bureaucracy; they are a guardrail between planning and mutation.

## 🧼 Clean-Code Lens

- Keep approval checks tiny and obvious.
- Apply from structured plan items.
- Return one result per resource.
- Separate provider client behavior from approval policy.
- Test skipped, updated, and failed paths.

## 🧪 Practice Tasks

1. Add a rule that refuses to apply an empty plan.
2. Add a result status for unsupported plan actions.
3. Write a test for a missing resource.
4. Explain why approval tokens should not be secret credentials.

## ✅ Knowledge Check

1. What does idempotency mean in this tag-update workflow?
2. Why should apply mode require an explicit approval token?
3. Which resources does `apply_plan` skip?
4. Why does the fake client record `update_calls`?
5. What should happen when a resource disappears between plan and apply?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: same run repeated, no extra change
  WATCH: approval token, apply mode, no-op skip
  CONSIDER: update_calls for test evidence
  WATCH: missing resource becomes failed result, not hidden success
END
```

## 🔗 Resources

- [Official Python 3.14 exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Terraform apply documentation](https://developer.hashicorp.com/terraform/cli/commands/apply)

## 🧭 Takeaways

- Apply mode should be explicit and testable.
- Idempotent tools skip resources that already match the desired state.
- Fake clients let you prove mutation behavior without touching real infrastructure.
