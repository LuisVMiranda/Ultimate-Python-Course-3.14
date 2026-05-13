# Month 05: Scheduling and Recurring Jobs

## 🎯 Month Goal

Build Python automation that can run on a repeatable schedule, record what happened, avoid duplicate side effects, and produce a daily report runner that is safe to test without waiting for real clock time.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Scheduling mental models, clocks, and triggers | Explain when a job should run and why clock assumptions matter. |
| 2 | Dates, times, time zones, and next-run planning | Calculate the next scheduled run with aware datetimes. |
| 3 | Job state, idempotency, and missed runs | Make recurring automation safe to rerun. |
| 4 | Daily report runner capstone | Generate a repeatable daily Markdown and JSON report from local inputs. |

## 📚 Lessons

1. `01-scheduling-mental-models-clocks-and-triggers.md`
2. `02-dates-times-time-zones-and-next-run-planning.md`
3. `03-recurring-job-state-and-idempotency.md`
4. `04-output-folders-run-logs-and-missed-runs.md`
5. `05-testing-scheduled-automation-with-simulated-time.md`
6. `06-daily-report-runner-capstone.md`

## 🧪 Capstone

Create a daily report runner that reads local task events, decides whether today needs a report, writes a Markdown summary plus a JSON run ledger, and skips duplicate work unless the input changed. The capstone uses injected clock values so learners can test scheduling logic without depending on the real time of day.

## 🧼 Quality Gates

- Learner can explain the difference between a schedule, a trigger, a job, a run, and a run ledger.
- Learner can use aware datetimes for repeatable next-run planning.
- Learner can keep recurring jobs idempotent and safe to rerun.
- Learner can write small reports without exposing private local paths or raw sensitive records.
- Learner can test schedule decisions by passing simulated times into pure functions.

## 🔗 Core References

- [Official Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 `zoneinfo` documentation](https://docs.python.org/3.14/library/zoneinfo.html)
- [Official Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
