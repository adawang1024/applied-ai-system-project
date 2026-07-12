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

Terminal output from running `python main.py` (in a real terminal, the Priority column is color-coded red/high, yellow/medium, green/low — a plain code block can't render that):

```
📅 Today's Schedule
╭─────────┬───────┬────────────────────────┬────────────┬──────────╮
│ Start   │ End   │ Task                   │ Priority   │ Pet      │
├─────────┼───────┼────────────────────────┼────────────┼──────────┤
│ 07:30   │ 08:00 │ 🐾 Morning walk        │ high       │ Mochi    │
│ 08:00   │ 08:10 │ 🍽️ Feeding             │ high       │ Mochi    │
│ 08:10   │ 08:25 │ 🧼 Litter box cleaning │ medium     │ Whiskers │
╰─────────┴───────┴────────────────────────┴────────────┴──────────╯

⏭️  Skipped (didn't fit in available time)
╭─────────────────────────┬────────────┬────────────┬──────────╮
│ Task                    │ Priority   │ Duration   │ Pet      │
├─────────────────────────┼────────────┼────────────┼──────────┤
│ 💊 Vet appointment      │ high       │ 45 min     │ Mochi    │
│ 🐾 Evening walk         │ medium     │ 20 min     │ Mochi    │
│ 🧼 Grooming appointment │ medium     │ 30 min     │ Whiskers │
│ 🧸 Playtime             │ low        │ 20 min     │ Whiskers │
╰─────────────────────────┴────────────┴────────────┴──────────╯

⏰ Fixed-Time Tasks, Sorted Chronologically
╭────────┬─────────────────────────┬──────────╮
│ Time   │ Task                    │ Pet      │
├────────┼─────────────────────────┼──────────┤
│ 08:00  │ 🍽️ Feeding              │ Mochi    │
│ 10:00  │ 🧼 Grooming appointment │ Whiskers │
│ 14:00  │ 💊 Vet appointment      │ Mochi    │
│ 18:30  │ 🐾 Evening walk         │ Mochi    │
╰────────┴─────────────────────────┴──────────╯

📋 Incomplete Tasks
╭─────────────────────────┬──────────╮
│ Task                    │ Pet      │
├─────────────────────────┼──────────┤
│ 💊 Vet appointment      │ Mochi    │
│ 🍽️ Feeding              │ Mochi    │
│ 🐾 Evening walk         │ Mochi    │
│ 🧼 Grooming appointment │ Whiskers │
│ 🧸 Playtime             │ Whiskers │
╰─────────────────────────┴──────────╯

🐕 Mochi's Tasks
╭────────────────────┬────────────╮
│ Task                │ Status     │
├────────────────────┼────────────┤
│ 🐾 Morning walk     │ ✅ done    │
│ 💊 Vet appointment  │ 🕓 pending │
│ 🍽️ Feeding          │ 🕓 pending │
│ 🐾 Evening walk     │ 🕓 pending │
╰────────────────────┴────────────╯
```

### Formatting features (`main.py`)

| Feature | Library / function | Notes |
|---------|--------------------|-------|
| Structured tables | [`tabulate`](https://pypi.org/project/tabulate/) (`tablefmt="rounded_outline"`) | Every CLI section (schedule, skipped tasks, fixed-time list, incomplete tasks, per-pet tasks) is rendered as a bordered table instead of raw `print()` lines. `tabulate` measures column width by *visible* characters, so it lines up correctly even with ANSI color codes inside a cell. |
| Color-coded priority | [`colorama`](https://pypi.org/project/colorama/), `priority_label()` | Maps `"high"`/`"medium"`/`"low"` to red/yellow/green via a `PRIORITY_COLOR` dict, so priority is readable at a glance without reading the text. |
| Color-coded completion status | `colorama`, `status_label()` | Renders `completion_status` as `✅ done` (green) or `🕓 pending` (yellow). |
| Emoji by task category | `task_label()`, `CATEGORY_EMOJI` dict | Prefixes each task's description with an emoji looked up by `category` (`walk` 🐾, `feeding` 🍽️, `health` 💊, `grooming` 🧼, `enrichment` 🧸), with a `📌` fallback for anything uncategorized. |
| Section headers | `colorama`, `section()` | Prints each section title in bold cyan (`Style.BRIGHT` + `Fore.CYAN`) so the different tables are easy to tell apart while scrolling. |
| Windows-safe output | `colorama.init(autoreset=True)`, `sys.stdout.reconfigure(encoding="utf-8")` | `colorama.init()` translates ANSI codes for Windows consoles that don't support them natively, and resetting stdout to UTF-8 avoids a crash on Windows locales (e.g. `cp936`/GBK) that can't otherwise encode emoji. |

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

## ✨ Features

- **Priority-based sorting** — tasks are ordered high → medium → low, with shorter tasks breaking ties within the same priority.
- **Sorting by time** — fixed-time tasks (vet visits, appointments) are ordered chronologically by their `fixed_time`.
- **Time-budget filtering** — tasks are greedily fit into the day's available minutes; anything that doesn't fit is skipped and listed separately instead of silently dropped.
- **Conflict warnings** — overlapping fixed-time tasks are flagged with a human-readable warning naming both tasks, their pets, and their times, before a plan is even generated.
- **Conflict-aware plan generation** — if two fixed-time tasks still overlap when building the schedule, the later one is skipped from the plan rather than silently shifted to a different start time.
- **Daily & weekly recurrence** — completing a recurring task automatically creates its next occurrence, anchored to that task's own due date (not just "today"), so completing one late doesn't drift the whole recurring schedule forward.
- **Owner-level task filtering** — view tasks for one specific pet, or only completed/incomplete ones, across every pet an owner has.

## 📐 Smarter Scheduling

| Feature | Method(s) | Notes |
|---------|-----------|-------|
| Task sorting | `Scheduler.sort_tasks()`, `Scheduler.sort_by_time()` | `sort_tasks()` orders tasks by priority (high → medium → low), then duration as a tiebreaker. `sort_by_time()` orders fixed-time tasks chronologically by `fixed_time` (`"HH:MM"`); it assumes every task passed in already has one set. |
| Filtering | `Scheduler.filter_by_time()`, `Owner.filter_tasks()` | `filter_by_time()` greedily splits priority-sorted tasks into `selected`/`skipped` based on the day's `available_minutes` budget. `Owner.filter_tasks(completion_status=, pet_name=)` filters tasks across all pets by either or both (e.g., "Mochi's incomplete tasks"). |
| Conflict handling | `Task.conflicts_with()`, `Scheduler.check_conflicts()` | `conflicts_with()` checks whether two tasks' fixed-time windows overlap. `check_conflicts()` runs that check over every pair of fixed-time tasks before scheduling and returns a human-readable warning string; it never raises — an invalid `fixed_time` format produces a warning instead of crashing the program. |
| Recurring tasks | `Task.mark_complete()`, `Pet.complete_task()` | `mark_complete()` marks a task done and, for `"daily"`/`"weekly"` frequency, returns a fresh `Task` for the next occurrence with `due_date` anchored to this task's own prior `due_date` (falling back to `date.today()` only if it had none), plus `timedelta(days=1)` or `timedelta(weeks=1)` — so a late completion doesn't drift the schedule forward from today. `Pet.complete_task(task_id)` calls it and automatically appends that next occurrence to the pet's task list. |

`Scheduler.generate_plan()` ties these together with a two-pass approach: fixed-time tasks are anchored to their exact slots in chronological order first (via `sort_by_time()`), then flexible tasks fill the gaps before, between, and after them in priority order (via `sort_tasks()` + `filter_by_time()`) — so a flexible task can never be placed on top of a fixed one.

## 📸 Demo Walkthrough

### UI features

The Streamlit app (`app.py`) is organized into three sections:

- **Owner & Pets** — set the owner's name, then add one or more pets (name + species). Added pets show up in a table immediately.
- **Tasks** — pick a pet, then add a task with a title, category, duration, priority (`low`/`medium`/`high`), and frequency (`one-time`/`daily`/`weekly`). Optionally check "Fixed appointment time" to give it a specific `HH:MM` (e.g., a vet visit). Tasks appear in a table sorted by priority and duration, using `Scheduler.sort_tasks()`.
- **Build Schedule** — enter the day's available minutes and a start time, then click **Generate schedule**. This runs `Scheduler.check_conflicts()` and `Scheduler.generate_plan()` and displays the results as success/warning banners and tables (see below).

### Example workflow

1. Enter an owner name and click **Add pet** to add "Mochi" (dog).
2. Add a task for Mochi: "Morning walk," 30 minutes, high priority, one-time.
3. Add a second task with a fixed time: "Vet appointment," 45 minutes, high priority, fixed at `14:00`.
4. Set available minutes (e.g., 60) and a start time (e.g., `07:30`), then click **Generate schedule**.
5. Review the **Conflicts** banner, then the **Plan** table of scheduled tasks and any **Skipped** tasks that didn't fit.

### Key Scheduler behaviors shown

- **Sorting** — flexible tasks are ordered by priority then duration (`sort_tasks()`); fixed-time tasks are ordered chronologically (`sort_by_time()`), regardless of the order they were entered in.
- **Conflict warnings** — if two fixed-time tasks overlap (e.g., two appointments both at `14:00`), a specific warning naming both tasks, their pets, and times is shown *before* the plan, via `check_conflicts()`.
- **Budget-aware scheduling** — tasks that don't fit in the available minutes are placed in a separate "skipped" table instead of silently dropped, via `filter_by_time()`.
- **Recurrence** — completing a `"daily"`/`"weekly"` task creates its next occurrence automatically (`Pet.complete_task()`), anchored to that task's own due date.

### Sample CLI output

`main.py` builds the same scenario end-to-end without the UI — two pets, mixed one-time/fixed-time/recurring tasks added out of chronological order — and prints the results of scheduling, chronological sorting, and owner-level filtering:

```
$ python main.py
Today's Schedule
========================================
07:30-08:00: Morning walk (priority: high, pet: Mochi)
08:00-08:10: Feeding (priority: high, pet: Mochi)
08:10-08:25: Litter box cleaning (priority: medium, pet: Whiskers)
Skipped due to time constraints:
- Vet appointment (priority: high, 45 min)
- Evening walk (priority: medium, 20 min)
- Grooming appointment (priority: medium, 30 min)
- Playtime (priority: low, 20 min)

Fixed-Time Tasks, Sorted Chronologically
========================================
08:00 - Feeding (Mochi)
10:00 - Grooming appointment (Whiskers)
14:00 - Vet appointment (Mochi)
18:30 - Evening walk (Mochi)

Incomplete Tasks
========================================
- Vet appointment (Mochi)
- Feeding (Mochi)
- Evening walk (Mochi)
- Grooming appointment (Whiskers)
- Playtime (Whiskers)

Mochi's Tasks
========================================
- Morning walk [done]
- Vet appointment [pending]
- Feeding [pending]
- Evening walk [pending]
```

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or link to a demo video here -->
