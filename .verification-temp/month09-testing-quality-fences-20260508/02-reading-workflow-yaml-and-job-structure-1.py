from __future__ import annotations


def validate_workflow(workflow: dict[str, object]) -> list[str]:
    issues: list[str] = []

    if not workflow.get("name"):
        issues.append("workflow needs a clear name")

    events = workflow.get("on")
    if not isinstance(events, dict) or "pull_request" not in events:
        issues.append("workflow should run on pull_request")

    permissions = workflow.get("permissions")
    if permissions != {"contents": "read"}:
        issues.append("workflow should start with contents: read permissions")

    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        issues.append("workflow needs at least one job")
        return issues

    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            issues.append(f"{job_name} job must be a mapping")
            continue
        if "runs-on" not in job:
            issues.append(f"{job_name} job needs a runner")
        steps = job.get("steps")
        if not isinstance(steps, list) or not steps:
            issues.append(f"{job_name} job needs steps")

    return issues


workflow_model = {
    "name": "Python checks",
    "on": {"pull_request": None, "push": {"branches": ["main"]}},
    "permissions": {"contents": "read"},
    "jobs": {"test": {"runs-on": "ubuntu-latest", "steps": ["checkout", "setup-python", "pytest"]}},
}

print(validate_workflow(workflow_model))