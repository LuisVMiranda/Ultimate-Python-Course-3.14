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
