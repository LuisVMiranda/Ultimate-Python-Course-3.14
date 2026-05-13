# 01 - Infrastructure APIs And Mutation Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain infrastructure APIs and mutation boundaries in everyday language.
- Distinguish read-only inventory calls from update calls.
- Validate whether a tag-change request is narrow enough to review.
- Model safe infrastructure change requests with Python data classes.

## 🧠 Layman Explanation

An infrastructure API is like a control panel for cloud resources. Some buttons only show information. Other buttons change the system. A dry-run workflow is the habit of writing down exactly which buttons would be pressed before pressing them.

The boundary is the fence around the change. A safe boundary says which account, region, service, resource IDs, and fields are allowed. Without that fence, a script that was meant to fix ten development resources could accidentally touch hundreds of production resources.

> Mental model: a mutation script should be guilty until its scope, plan, approval, and evidence prove it is safe.

## 🌍 Why This Matters

DevOps and platform teams often need to tag resources, rotate settings, update policies, or clean old infrastructure. Those tasks are useful, but they can break production or hide audit evidence if written casually.

| API Action | Plain Meaning | Safety Concern |
|---|---|---|
| List | Show resources | May expose private names |
| Describe | Show details | May reveal owners or network clues |
| Plan | Explain intended change | Must be complete and reviewable |
| Update | Modify resource state | Needs approval and narrow scope |
| Delete | Remove resource | Requires stronger controls than this month teaches |

This month focuses on tag updates because they are realistic, useful, and safer than deleting or replacing infrastructure.

## 📚 Concept Walkthrough

A safe mutation workflow usually has these stages:

1. Load a narrow request.
2. Validate account, region, service, and resource IDs.
3. Compare current state with desired state.
4. Produce a dry-run plan.
5. Ask a human or pipeline gate to approve the plan.
6. Apply only the planned changes.
7. Save evidence that shows what happened.

The important design choice is separation. Inventory code should not secretly update resources. Planning code should not require credentials that can mutate production. Apply code should not run unless the plan and approval match.

## 💻 Code Example

This example models a tag-change request and rejects broad update scope. It does not contact any provider.

```python
from dataclasses import dataclass
import unittest


ALLOWED_SERVICES = {"compute", "storage", "database"}
PROTECTED_TAGS = {"billing_code", "security_owner"}


@dataclass(frozen=True)
class TagChangeRequest:
    account_alias: str
    region: str
    service: str
    resource_ids: tuple[str, ...]
    desired_tags: dict[str, str]
    mode: str = "dry-run"


def validate_tag_change_request(request: TagChangeRequest) -> list[str]:
    issues: list[str] = []
    if request.mode not in {"dry-run", "apply"}:
        issues.append("mode must be dry-run or apply")
    if request.service not in ALLOWED_SERVICES:
        issues.append("service is not supported")
    if not request.account_alias or " " in request.account_alias:
        issues.append("account alias must be compact")
    if not request.region or " " in request.region:
        issues.append("region must be compact")
    if not request.resource_ids:
        issues.append("at least one resource id is required")
    if len(request.resource_ids) > 10:
        issues.append("resource scope is too broad for beginner automation")
    if "*" in request.resource_ids:
        issues.append("wildcard resource ids are not allowed")
    if not request.desired_tags:
        issues.append("at least one desired tag is required")
    protected_changes = sorted(set(request.desired_tags) & PROTECTED_TAGS)
    if protected_changes:
        issues.append(f"protected tags require a separate change process: {', '.join(protected_changes)}")
    return issues


def describe_scope(request: TagChangeRequest) -> str:
    return (
        f"{request.mode} {request.service} tag change in "
        f"{request.account_alias}/{request.region} for {len(request.resource_ids)} resources"
    )


class MutationBoundaryTests(unittest.TestCase):
    def test_narrow_request_is_valid(self) -> None:
        request = TagChangeRequest(
            account_alias="dev-platform",
            region="us-east-1",
            service="compute",
            resource_ids=("vm-101", "vm-102"),
            desired_tags={"owner": "platform"},
        )
        self.assertEqual(validate_tag_change_request(request), [])
        self.assertIn("2 resources", describe_scope(request))

    def test_broad_request_is_rejected(self) -> None:
        request = TagChangeRequest(
            account_alias="prod main",
            region="us east 1",
            service="compute",
            resource_ids=("*",),
            desired_tags={"billing_code": "private"},
            mode="apply-now",
        )
        issues = validate_tag_change_request(request)
        self.assertGreaterEqual(len(issues), 4)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Treating all API calls as equally safe.
- Allowing wildcard resource IDs in mutation tools.
- Combining plan and apply behavior in one hidden branch.
- Updating protected tags without a stronger approval process.
- Logging full production identifiers into casual terminal output.

## 💡 Reminder

Read-only automation can be broad; mutation automation should be narrow, explicit, and reviewable.

## 🧼 Clean-Code Lens

- Represent change requests as structured data.
- Keep validation separate from provider calls.
- Use allowlists for services and modes.
- Reject wildcards before any client is created.
- Keep protected tag rules visible and easy to audit.

## 🧪 Practice Tasks

1. Add a `network` service to `ALLOWED_SERVICES`.
2. Add a rule that rejects tag values longer than 40 characters.
3. Write one sentence explaining why `billing_code` is protected.
4. Create a valid request for three storage resources.

## ✅ Knowledge Check

1. What is the difference between a read-only API call and a mutation API call?
2. Why are wildcard resource IDs dangerous in infrastructure automation?
3. Which function rejects unsupported services and protected tags?
4. Why should tag-change requests be represented as structured data?
5. What extra controls would you expect for delete operations?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: list/describe versus update/delete
  WATCH: wildcard, broad scope, production accident
  CONSIDER: validate_tag_change_request, allowlist, protected tags
  WATCH: stronger approval, backup, separate process for deletes
END
```

## 🔗 Resources

- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [AWS Tag Editor documentation](https://docs.aws.amazon.com/tag-editor/latest/userguide/tagging.html)
- [Terraform configuration style guide](https://developer.hashicorp.com/terraform/language/style)

## 🧭 Takeaways

- Infrastructure APIs can inspect or change real systems.
- Mutation scripts need narrow boundaries before they need clever code.
- A dry-run-first design starts with clear request validation.
