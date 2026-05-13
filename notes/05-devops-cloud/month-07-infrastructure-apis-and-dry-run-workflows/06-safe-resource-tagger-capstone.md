# 06 - Safe Resource Tagger Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a safe resource tagger with dry-run and apply modes.
- Validate mutation scope, approval, batching, and evidence output.
- Use a fake provider client to test update behavior.
- Explain how the same design could later wrap a real cloud SDK.

## 🧠 Layman Explanation

This capstone is a controlled maintenance tool. It looks at fake cloud resources, decides which tags should change, writes a dry-run plan, and only applies the update when the operator gives a clear approval token.

The project is intentionally careful. A portfolio-worthy DevOps tool is not impressive because it changes many resources quickly. It is impressive because it changes the right resources, explains itself, and leaves evidence.

> Mental model: a safe tagger treats apply mode as a reviewed operation, not a shortcut.

## 🌍 Why This Matters

Resource tags help teams track ownership, environment, cost, compliance, and cleanup work. Missing or inconsistent tags are common in real organizations. A safe tagger is a realistic junior DevOps portfolio project because it combines cloud concepts, data modeling, safety checks, testing, and operator handoff.

| Capstone Part | Professional Signal | Safety Rule |
|---|---|---|
| Request validation | Understands mutation scope | Reject broad or protected changes |
| Dry-run plan | Supports review | Show before and after values |
| Approval gate | Prevents accidental apply | Require explicit token |
| Fake provider client | Tests without credentials | No live accounts needed |
| Bounded batches | Respects provider limits | Keep update pressure controlled |
| Evidence bundle | Supports handoff | Redact account IDs |

## 📚 Concept Walkthrough

The capstone follows the whole month:

1. Define a `TaggerRequest`.
2. Validate service, mode, resource IDs, desired tags, and batch size.
3. Build a plan from fake current resources.
4. Write dry-run evidence.
5. In apply mode, require `APPROVE-TAG-UPDATE`.
6. Update only planned `update` items.
7. Write final evidence and tests.

In real life, the fake client adapter would be replaced with an AWS, Azure, Google Cloud, or internal platform adapter. The validation, planning, approval, result, and evidence layers should remain familiar.

## 💻 Code Example

This script builds and tests a safe resource tagger. It writes only inside `.verification-temp`.

```python
from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


APPROVAL_TOKEN = "APPROVE-TAG-UPDATE"
ALLOWED_SERVICES = {"compute", "storage", "database"}
PROTECTED_TAGS = {"billing_code", "security_owner"}


@dataclass(frozen=True)
class TaggerRequest:
    account_alias: str
    account_id: str
    region: str
    service: str
    resource_ids: tuple[str, ...]
    desired_tags: dict[str, str]
    mode: str = "dry-run"
    batch_size: int = 5
    approval_token: str | None = None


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


@dataclass(frozen=True)
class ApplyResult:
    resource_id: str
    status: str
    message: str


class FakeTagProvider:
    def __init__(self, resources: dict[str, dict[str, str]], missing_on_update: set[str] | None = None) -> None:
        self.resources = resources
        self.missing_on_update = missing_on_update or set()
        self.update_calls: list[str] = []

    def list_resources(self, resource_ids: tuple[str, ...]) -> list[Resource]:
        return [
            Resource(resource_id, dict(self.resources[resource_id]))
            for resource_id in resource_ids
            if resource_id in self.resources
        ]

    def update_tags(self, resource_id: str, tags: dict[str, str]) -> None:
        if resource_id in self.missing_on_update or resource_id not in self.resources:
            raise KeyError(resource_id)
        self.resources[resource_id].update(tags)
        self.update_calls.append(resource_id)


def reset_output(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def mask_identifier(value: str) -> str:
    return "***" if len(value) < 4 else f"***{value[-4:]}"


def validate_request(request: TaggerRequest) -> list[str]:
    issues: list[str] = []
    if request.mode not in {"dry-run", "apply"}:
        issues.append("mode must be dry-run or apply")
    if request.service not in ALLOWED_SERVICES:
        issues.append("unsupported service")
    if not request.account_id.isdigit():
        issues.append("account_id must be numeric before masking")
    if not request.resource_ids:
        issues.append("at least one resource id is required")
    if len(request.resource_ids) > 20:
        issues.append("resource scope is too broad")
    if "*" in request.resource_ids:
        issues.append("wildcard resource ids are not allowed")
    if not request.desired_tags:
        issues.append("desired tags are required")
    if set(request.desired_tags) & PROTECTED_TAGS:
        issues.append("protected tags require a separate workflow")
    if request.batch_size < 1 or request.batch_size > 10:
        issues.append("batch_size must be between 1 and 10")
    if request.mode == "apply" and request.approval_token != APPROVAL_TOKEN:
        issues.append("apply mode requires explicit approval token")
    return issues


def build_plan(resources: list[Resource], desired_tags: dict[str, str]) -> list[PlanItem]:
    plan: list[PlanItem] = []
    for resource in sorted(resources, key=lambda item: item.resource_id):
        deltas = tuple(
            TagDelta(key, resource.tags.get(key), value)
            for key, value in sorted(desired_tags.items())
            if resource.tags.get(key) != value
        )
        action = "update" if deltas else "no-op"
        plan.append(PlanItem(resource.resource_id, action, deltas))
    return plan


def chunked(items: list[PlanItem], batch_size: int) -> list[list[PlanItem]]:
    return [items[index:index + batch_size] for index in range(0, len(items), batch_size)]


def apply_plan(provider: FakeTagProvider, plan: list[PlanItem], batch_size: int) -> list[ApplyResult]:
    results: list[ApplyResult] = []
    for batch in chunked([item for item in plan if item.action == "update"], batch_size):
        for item in batch:
            tags = {delta.key: delta.after for delta in item.deltas}
            try:
                provider.update_tags(item.resource_id, tags)
            except KeyError:
                results.append(ApplyResult(item.resource_id, "failed", "resource missing during apply"))
            else:
                results.append(ApplyResult(item.resource_id, "updated", f"{len(tags)} tag changes applied"))
    for item in plan:
        if item.action == "no-op":
            results.append(ApplyResult(item.resource_id, "skipped", "already matched desired tags"))
    return sorted(results, key=lambda item: item.resource_id)


def summarize(plan: list[PlanItem], results: list[ApplyResult]) -> dict[str, int]:
    return {
        "planned_updates": sum(1 for item in plan if item.action == "update"),
        "planned_no_ops": sum(1 for item in plan if item.action == "no-op"),
        "applied_updates": sum(1 for item in results if item.status == "updated"),
        "skipped": sum(1 for item in results if item.status == "skipped"),
        "failed": sum(1 for item in results if item.status == "failed"),
    }


def write_evidence(output_dir: Path, request: TaggerRequest, plan: list[PlanItem], results: list[ApplyResult]) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(plan, results)
    payload: dict[str, object] = {
        "metadata": {
            "account_alias": request.account_alias,
            "account_id": mask_identifier(request.account_id),
            "region": request.region,
            "service": request.service,
            "mode": request.mode,
        },
        "summary": summary,
        "plan": [asdict(item) for item in plan],
        "results": [asdict(item) for item in results],
    }
    (output_dir / "tagger-evidence.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    (output_dir / "handoff.txt").write_text(
        f"{request.mode} tagger run: updates={summary['applied_updates']}; failed={summary['failed']}\n",
        encoding="utf-8",
    )
    return payload


def run_tagger(request: TaggerRequest, provider: FakeTagProvider, output_dir: Path) -> dict[str, object]:
    issues = validate_request(request)
    if issues:
        raise ValueError("; ".join(issues))
    resources = provider.list_resources(request.resource_ids)
    plan = build_plan(resources, request.desired_tags)
    results: list[ApplyResult] = []
    if request.mode == "apply":
        results = apply_plan(provider, plan, request.batch_size)
    return write_evidence(output_dir, request, plan, results)


class SafeResourceTaggerTests(unittest.TestCase):
    def test_dry_run_writes_plan_without_updates(self) -> None:
        root = Path(".verification-temp") / "safe-resource-tagger-dry-run"
        reset_output(root)
        provider = FakeTagProvider({"vm-1": {"owner": "old"}, "vm-2": {"owner": "platform"}})
        request = TaggerRequest("dev-platform", "123456789012", "us-east-1", "compute", ("vm-1", "vm-2"), {"owner": "platform"})
        payload = run_tagger(request, provider, root)
        self.assertEqual(provider.update_calls, [])
        self.assertEqual(payload["summary"]["planned_updates"], 1)
        self.assertEqual(payload["metadata"]["account_id"], "***9012")

    def test_apply_requires_approval_and_updates_only_needed_resource(self) -> None:
        root = Path(".verification-temp") / "safe-resource-tagger-apply"
        reset_output(root)
        provider = FakeTagProvider({"vm-1": {"owner": "old"}, "vm-2": {"owner": "platform"}})
        blocked = TaggerRequest("dev", "123456789012", "us-east-1", "compute", ("vm-1",), {"owner": "platform"}, mode="apply")
        with self.assertRaises(ValueError):
            run_tagger(blocked, provider, root)
        approved = TaggerRequest(
            "dev",
            "123456789012",
            "us-east-1",
            "compute",
            ("vm-1", "vm-2"),
            {"owner": "platform"},
            mode="apply",
            approval_token=APPROVAL_TOKEN,
        )
        payload = run_tagger(approved, provider, root)
        self.assertEqual(provider.update_calls, ["vm-1"])
        self.assertEqual(payload["summary"]["applied_updates"], 1)
        self.assertEqual(payload["summary"]["skipped"], 1)

    def test_partial_failure_is_reported(self) -> None:
        root = Path(".verification-temp") / "safe-resource-tagger-partial"
        reset_output(root)
        provider = FakeTagProvider({"vm-1": {"owner": "old"}, "vm-2": {"owner": "old"}}, missing_on_update={"vm-2"})
        request = TaggerRequest(
            "dev",
            "123456789012",
            "us-east-1",
            "compute",
            ("vm-1", "vm-2"),
            {"owner": "platform"},
            mode="apply",
            approval_token=APPROVAL_TOKEN,
            batch_size=1,
        )
        payload = run_tagger(request, provider, root)
        self.assertEqual(payload["summary"]["applied_updates"], 1)
        self.assertEqual(payload["summary"]["failed"], 1)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Making apply mode easier to run than dry-run mode.
- Letting protected tags change through a beginner tool.
- Writing evidence only when every update succeeds.
- Assuming a resource still exists because it appeared in the plan.
- Turning a fake-client capstone into a real-cloud tool before the safety contract is tested.

## 💡 Reminder

A safe resource tagger is a planning and evidence tool first, and an update tool second.

## 🧼 Clean-Code Lens

- Keep request validation upfront.
- Keep fake provider behavior behind a small adapter.
- Keep plan, apply, summary, and evidence functions separate.
- Use batch size limits before provider calls.
- Sort results for stable review.
- Test dry-run, apply, approval rejection, and partial failure.

## 🧪 Practice Tasks

1. Add support for a `network` service and update the tests.
2. Add a `change_ticket` field to `TaggerRequest`.
3. Write a summary text line for planned updates in dry-run mode.
4. Add a test that rejects wildcard resource IDs.
5. Draft a README paragraph explaining how a real SDK adapter would fit.

## ✅ Knowledge Check

1. Why does the capstone use fake provider clients?
2. Which function rejects broad scope and missing approval?
3. Why does dry-run mode write evidence even though it does not update resources?
4. How does the capstone report partial failure?
5. Which layer should change first when adapting this project to a real cloud provider?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: no credentials, local tests, provider adapter
  WATCH: validate_request, wildcard, protected tags, approval token
  CONSIDER: plan evidence, review before apply
  WATCH: summary failed count, ApplyResult status
  WATCH: replace FakeTagProvider adapter, preserve validation and plan logic
END
```

## 🔗 Resources

- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [AWS Tag Editor documentation](https://docs.aws.amazon.com/tag-editor/latest/userguide/tagging.html)
- [Terraform apply documentation](https://developer.hashicorp.com/terraform/cli/commands/apply)

## 🧭 Takeaways

- The capstone turns dry-run, approval, idempotency, batching, and evidence into one coherent tool.
- Fake clients make mutation workflows testable without live infrastructure.
- Professional infrastructure automation is measured by control, clarity, and safe handoff.
