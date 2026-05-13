# Month 06: Long-Running Tasks and Responsiveness

## 🎯 Month Goal

By the end of this month, learners should be able to keep a desktop application responsive while it performs slow local work. They will learn how to split work into small chunks, schedule UI updates with Tkinter, communicate safely from worker threads, report progress, support cancellation, and finish with a batch processor UI that can run a demo, run tests, or open the GUI only when explicitly requested.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Event-loop pressure and small chunks | Explain why slow callbacks freeze desktop apps. |
| 2 | Scheduled UI work | Use Tkinter `after()` to process bounded work without blocking the interface. |
| 3 | Worker threads and queues | Move slow local work away from the UI thread while keeping communication safe. |
| 4 | Progress, cancellation, tests, and capstone | Build and verify a responsive batch processor UI. |

## 📚 Lessons

1. `01-why-desktop-apps-freeze.md`
2. `02-using-after-for-small-scheduled-work.md`
3. `03-worker-threads-and-safe-message-queues.md`
4. `04-progress-cancellation-and-user-trust.md`
5. `05-testing-responsive-task-logic.md`
6. `06-batch-processor-ui-capstone.md`

## 🧪 Capstone

Build a **batch processor UI** that can:

- Load fictional local task records.
- Process records through a testable batch core.
- Report progress and status messages.
- Keep UI updates on the Tkinter thread.
- Use a worker thread for slow work.
- Support cancellation with a cooperative stop flag.
- Run deterministic tests without opening a window.
- Launch the desktop app only with an explicit `--show` flag.

## 🧼 Quality Gates

- The learner can explain why blocking the event loop freezes the UI.
- The learner can choose between chunking, `after()`, and a worker thread.
- The learner can use `queue.Queue` to move messages between worker code and UI code.
- The learner can report progress without touching Tkinter widgets from a worker thread.
- The learner can write cancellation logic that leaves partial work understandable.
- The learner can test task logic without relying on a real window.

## 🔗 Core References

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Python 3.14 `queue` documentation](https://docs.python.org/3.14/library/queue.html)
- [Python 3.14 `concurrent.futures` documentation](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)
