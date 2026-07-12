# PawPal+ (Module 2 Project)

You are building **PawPal+**, a Streamlit app that helps a pet owner plan care tasks for their pet.

## Scenario

A busy pet owner needs help staying consistent with pet care. They want an assistant that can:

- Track pet care tasks (walks, feeding, meds, enrichment, grooming, etc.)
- Consider constraints (time available, priority, owner preferences)
- Produce a daily plan and explain why it chose that plan

Your job is to design the system first (UML), then implement the logic in Python, then connect it to the Streamlit UI.

## What you will build

Your final app should:

- Let a user enter basic owner + pet info
- Let a user add/edit tasks (duration + priority at minimum)
- Generate a daily schedule/plan based on constraints and priorities
- Display the plan clearly (and ideally explain the reasoning)
- Include tests for the most important scheduling behaviors

## Getting started

### Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Suggested workflow

1. Read the scenario carefully and identify requirements and edge cases.
2. Draft a UML diagram (classes, attributes, methods, relationships).
3. Convert UML into Python class stubs (no logic yet).
4. Implement scheduling logic in small increments.
5. Add tests to verify key behaviors.
6. Connect your logic to the Streamlit UI in `app.py`.
7. Refine UML so it matches what you actually built.

## 🖥️ Sample Output

Terminal output from running `python main.py`:

```
Today's Schedule
========================================
08:00-08:10: Feeding (priority: high, pet: Mochi)
08:10-08:40: Morning walk (priority: high, pet: Mochi)
08:40-08:55: Litter box cleaning (priority: medium, pet: Whiskers)
Skipped due to time constraints:
- Playtime (priority: low, 20 min)
```

## 🧪 Testing PawPal+

```bash
python -m pytest
```

The suite (`tests/test_pawpal.py`) covers:

- **Task creation** — adding a task attaches it to the right pet.
- **Recurring tasks** — `mark_complete()` returns `None` for one-time/unrecognized frequencies but marks them done; for `"daily"`/`"weekly"` it returns a fresh next-occurrence `Task` with the correct `due_date`, including the late-completion case where the next date is computed from the task's own prior `due_date` rather than today. Also covers `Pet.complete_task()` auto-appending (or not appending, for one-time tasks) the next occurrence.
- **Sorting** — `sort_tasks()` orders by priority then duration, with unknown priorities sorting last; `sort_by_time()` orders fixed-time tasks chronologically, including unpadded hour formats (`"9:00"`).
- **Conflict detection** — `conflicts_with()` boundary behavior (back-to-back vs. overlapping), `check_conflicts()` flagging duplicate fixed times, and graceful (non-crashing) handling of a malformed `fixed_time` value.
- **Scheduling** — `filter_by_time()` greedy budget selection, `generate_plan()` not starting a fixed task before the scheduler's `start_time`, skipping a fixed task that conflicts with an earlier one instead of silently shifting it, and a documented current limitation where single-cursor flexible placement can't backtrack to fill an earlier gap.

Sample test output:

```
================================================= test session starts ==================================================
platform win32 -- Python 3.11.9, pytest-9.0.3, pluggy-1.6.0
rootdir: C:\Users\HUAWEI\Desktop\pawpal
plugins: anyio-4.9.0
collected 20 items                                                                                                      

tests\test_pawpal.py ....................                                                                         [100%]

================================================== 20 passed in 0.07s ==================================================
```

**Confidence Level:** ⭐⭐⭐⭐☆ (4/5) — all 20 tests pass and core logic (recurrence, sorting, conflict detection, budget-fitting) is well covered, including edge cases like late completions and malformed input. Docked one star because scheduling is a greedy, single-pass placement (documented in `test_generate_plan_flexible_task_blocked_by_earlier_longer_flexible_task` as a known limitation, not a bug) and there's no automated end-to-end test of the Streamlit UI itself.

## 📐 Smarter Scheduling

| Feature | Method(s) | Notes |
|---------|-----------|-------|
| Task sorting | `Scheduler.sort_tasks()`, `Scheduler.sort_by_time()` | `sort_tasks()` orders tasks by priority (high → medium → low), then duration as a tiebreaker. `sort_by_time()` orders fixed-time tasks chronologically by `fixed_time` (`"HH:MM"`); it assumes every task passed in already has one set. |
| Filtering | `Scheduler.filter_by_time()`, `Owner.filter_tasks()` | `filter_by_time()` greedily splits priority-sorted tasks into `selected`/`skipped` based on the day's `available_minutes` budget. `Owner.filter_tasks(completion_status=, pet_name=)` filters tasks across all pets by either or both (e.g., "Mochi's incomplete tasks"). |
| Conflict handling | `Task.conflicts_with()`, `Scheduler.check_conflicts()` | `conflicts_with()` checks whether two tasks' fixed-time windows overlap. `check_conflicts()` runs that check over every pair of fixed-time tasks before scheduling and returns a human-readable warning string; it never raises — an invalid `fixed_time` format produces a warning instead of crashing the program. |
| Recurring tasks | `Task.mark_complete()`, `Pet.complete_task()` | `mark_complete()` marks a task done and, for `"daily"`/`"weekly"` frequency, returns a fresh `Task` for the next occurrence with `due_date` set to `date.today() + timedelta(days=1)` or `+ timedelta(weeks=1)`. `Pet.complete_task(task_id)` calls it and automatically appends that next occurrence to the pet's task list. |

`Scheduler.generate_plan()` ties these together with a two-pass approach: fixed-time tasks are anchored to their exact slots in chronological order first (via `sort_by_time()`), then flexible tasks fill the gaps before, between, and after them in priority order (via `sort_tasks()` + `filter_by_time()`) — so a flexible task can never be placed on top of a fixed one.

## 📸 Demo Walkthrough

Describe your app in numbered steps so a reader can follow along without watching a video:

1. <!-- Describe this step -->
2. <!-- Describe this step -->
3. <!-- Describe this step -->
4. <!-- Describe this step -->
5. <!-- Add more steps as needed -->

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or link to a demo video here -->
