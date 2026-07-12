from datetime import date, timedelta

import pytest

from pawpal_system import Pet, Scheduler, Task


def test_add_task_adds_it_to_pet():
    pet = Pet(name="Mochi", species="dog")
    task = Task(description="Morning walk", category="walk", time=30, priority="high")

    pet.add_task(task)

    assert task in pet.get_tasks()


# --- Recurring tasks ---


@pytest.mark.parametrize("frequency", ["one-time", "monthly"])
def test_mark_complete_non_recurring_marks_complete_and_returns_none(frequency):
    task = Task(description="Vet visit", category="health", time=60, priority="high", frequency=frequency)

    result = task.mark_complete()

    assert result is None
    assert task.completion_status is True


@pytest.mark.parametrize(
    "frequency, expected_delta",
    [("daily", timedelta(days=1)), ("weekly", timedelta(weeks=1))],
)
def test_mark_complete_recurring_creates_next_occurrence(frequency, expected_delta):
    task = Task(description="Feeding", category="feeding", time=10, priority="high", frequency=frequency)
    original_id = task.id

    next_task = task.mark_complete()

    assert next_task is not None
    assert next_task.id != original_id
    assert next_task.completion_status is False
    assert next_task.due_date == date.today() + expected_delta


def test_mark_complete_late_completion_resumes_from_original_due_date():
    original_due = date.today() - timedelta(days=5)
    task = Task(
        description="Feeding", category="feeding", time=10, priority="high",
        frequency="daily", due_date=original_due,
    )

    next_task = task.mark_complete()

    assert next_task.due_date == original_due + timedelta(days=1)


def test_complete_task_appends_next_occurrence_to_pet():
    pet = Pet(name="Mochi", species="dog")
    task = Task(description="Feeding", category="feeding", time=10, priority="high", frequency="daily")
    pet.add_task(task)

    next_task = pet.complete_task(task.id)

    assert next_task in pet.get_tasks()
    assert len(pet.get_tasks()) == 2


def test_complete_task_one_time_does_not_add_new_task():
    pet = Pet(name="Mochi", species="dog")
    task = Task(description="Vet visit", category="health", time=60, priority="high", frequency="one-time")
    pet.add_task(task)

    result = pet.complete_task(task.id)

    assert result is None
    assert len(pet.get_tasks()) == 1


# --- Sorting ---


def test_sort_tasks_orders_by_priority_then_duration():
    scheduler = Scheduler()
    low = Task(description="Play", category="play", time=10, priority="low")
    high_long = Task(description="Walk", category="walk", time=40, priority="high")
    high_short = Task(description="Feed", category="feeding", time=5, priority="high")

    ordered = scheduler.sort_tasks([low, high_long, high_short])

    assert ordered[0] is high_short
    assert ordered[1] is high_long
    assert ordered[2] is low


def test_sort_tasks_unknown_priority_sorts_last():
    scheduler = Scheduler()
    known = Task(description="Feed", category="feeding", time=10, priority="low")
    unknown = Task(description="Mystery", category="misc", time=1, priority="urgent")

    ordered = scheduler.sort_tasks([unknown, known])

    assert ordered[0] is known
    assert ordered[1] is unknown


def test_sort_by_time_returns_tasks_in_chronological_order():
    scheduler = Scheduler()
    afternoon = Task(description="Groom", category="grooming", time=30, priority="low", fixed_time="14:00")
    morning = Task(description="Feed", category="feeding", time=10, priority="low", fixed_time="08:00")
    midday = Task(description="Walk", category="walk", time=20, priority="low", fixed_time="12:30")

    ordered = scheduler.sort_by_time([afternoon, morning, midday])

    assert ordered == [morning, midday, afternoon]


def test_sort_by_time_handles_unpadded_hours():
    scheduler = Scheduler()
    early = Task(description="Breakfast", category="feeding", time=10, priority="high", fixed_time="9:00")
    later = Task(description="Lunch", category="feeding", time=10, priority="high", fixed_time="10:00")

    ordered = scheduler.sort_by_time([later, early])

    assert ordered[0] is early
    assert ordered[1] is later


# --- Conflicts ---


@pytest.mark.parametrize(
    "second_fixed_time, expected_conflict",
    [
        ("08:30", False),  # back-to-back: second starts exactly when first ends
        ("08:15", True),   # overlapping windows
    ],
)
def test_conflicts_with_boundary(second_fixed_time, expected_conflict):
    first = Task(description="Walk", category="walk", time=30, priority="high", fixed_time="08:00")
    second = Task(description="Feed", category="feeding", time=15, priority="high", fixed_time=second_fixed_time)

    assert first.conflicts_with(second) is expected_conflict


def test_check_conflicts_flags_duplicate_times():
    scheduler = Scheduler()
    first = Task(description="Walk", category="walk", time=30, priority="high", fixed_time="09:00")
    second = Task(description="Grooming", category="grooming", time=20, priority="high", fixed_time="09:00")

    warnings = scheduler.check_conflicts([first, second])

    assert "overlaps" in warnings
    assert first.description in warnings
    assert second.description in warnings


def test_check_conflicts_reports_malformed_fixed_time_as_warning_not_crash():
    scheduler = Scheduler()
    good = Task(description="Walk", category="walk", time=30, priority="high", fixed_time="08:00")
    bad = Task(description="Feed", category="feeding", time=15, priority="high", fixed_time="not-a-time")

    warnings = scheduler.check_conflicts([good, bad])

    assert "invalid fixed_time format" in warnings


# --- Scheduling ---


def test_filter_by_time_greedy_selection_skips_task_that_no_longer_fits():
    scheduler = Scheduler(available_minutes=20)
    first = Task(description="Walk", category="walk", time=15, priority="high")
    second = Task(description="Feed", category="feeding", time=10, priority="high")

    selected, skipped = scheduler.filter_by_time([first, second])

    assert selected == [first]
    assert skipped == [second]


def test_generate_plan_does_not_start_fixed_task_before_scheduler_start_time():
    scheduler = Scheduler(available_minutes=60, start_time="08:00")
    early_fixed = Task(description="Walk", category="walk", time=15, priority="high", fixed_time="07:00")

    plan = scheduler.generate_plan([early_fixed])

    entry = plan["scheduled"][0]
    # documents current behavior: a fixed task earlier than start_time gets
    # pushed to start_time instead of honoring its own fixed_time
    assert entry["start"] == "08:00"


def test_generate_plan_skips_conflicting_fixed_task_instead_of_silently_shifting():
    scheduler = Scheduler(available_minutes=120, start_time="08:00")
    first = Task(description="Walk", category="walk", time=30, priority="high", fixed_time="08:00")
    second = Task(description="Groom", category="grooming", time=30, priority="high", fixed_time="08:15")

    plan = scheduler.generate_plan([first, second])

    scheduled_tasks = [entry["task"] for entry in plan["scheduled"]]
    assert first in scheduled_tasks
    assert second not in scheduled_tasks
    assert second in plan["skipped"]


def test_generate_plan_flexible_task_blocked_by_earlier_longer_flexible_task():
    scheduler = Scheduler(available_minutes=120, start_time="08:00")
    long_flex = Task(description="Long play", category="play", time=50, priority="high")
    fixed = Task(
        description="Vet appointment", category="health", time=15, priority="high", fixed_time="08:20"
    )
    short_flex = Task(description="Quick feed", category="feeding", time=10, priority="medium")

    plan = scheduler.generate_plan([long_flex, fixed, short_flex])

    scheduled_order = [entry["task"].description for entry in plan["scheduled"]]
    short_flex_entry = next(e for e in plan["scheduled"] if e["task"] is short_flex)

    # short_flex (10 min) would have fit in the 08:00-08:20 gap before the fixed
    # appointment, but the single-cursor placement has no backtracking, so it's
    # stuck behind long_flex and ends up scheduled after both other tasks
    assert scheduled_order.index(fixed.description) < scheduled_order.index(short_flex.description)
    assert short_flex_entry["start"] != "08:00"
