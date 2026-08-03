from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import List, Optional, Tuple
from uuid import uuid4

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


@dataclass
class Task:
    description: str
    category: str
    time: int
    priority: str
    frequency: str = "one-time"
    fixed_time: Optional[str] = None
    completion_status: bool = False
    pet_name: Optional[str] = None
    due_date: Optional[date] = None
    id: str = field(default_factory=lambda: str(uuid4()))

    def mark_complete(self) -> Optional["Task"]:
        """Mark this task as completed. If it recurs (daily/weekly), return a
        fresh instance for the next occurrence anchored to this task's own
        due_date (or today, if it had none); otherwise return None."""
        self.completion_status = True
        anchor = self.due_date if self.due_date is not None else date.today()
        if self.frequency == "daily":
            next_due = anchor + timedelta(days=1)
        elif self.frequency == "weekly":
            next_due = anchor + timedelta(weeks=1)
        else:
            return None

        return Task(
            description=self.description,
            category=self.category,
            time=self.time,
            priority=self.priority,
            frequency=self.frequency,
            fixed_time=self.fixed_time,
            pet_name=self.pet_name,
            due_date=next_due,
        )

    def conflicts_with(self, other_task: "Task") -> bool:
        """Check whether this task's fixed time window overlaps another's."""
        if not self.fixed_time or not other_task.fixed_time:
            return False

        self_start = datetime.strptime(self.fixed_time, "%H:%M")
        self_end = self_start + timedelta(minutes=self.time)
        other_start = datetime.strptime(other_task.fixed_time, "%H:%M")
        other_end = other_start + timedelta(minutes=other_task.time)

        return self_start < other_end and other_start < self_end


@dataclass
class Pet:
    name: str
    species: str
    age: Optional[int] = None
    breed: Optional[str] = None
    notes: str = ""
    tasks: List[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        """Add a task to this pet's task list."""
        task.pet_name = self.name
        self.tasks.append(task)

    def edit_task(self, task_id: str, updates: dict) -> None:
        """Apply attribute updates to the task matching task_id."""
        task = next((t for t in self.tasks if t.id == task_id), None)
        if task is None:
            raise ValueError(f"No task found with id {task_id}")
        for key, value in updates.items():
            setattr(task, key, value)

    def complete_task(self, task_id: str) -> Optional[Task]:
        """Mark the given task complete. If it recurs (daily/weekly), automatically
        add the next occurrence to this pet's task list and return it."""
        task = next((t for t in self.tasks if t.id == task_id), None)
        if task is None:
            raise ValueError(f"No task found with id {task_id}")

        next_task = task.mark_complete()
        if next_task is not None:
            self.add_task(next_task)
        return next_task

    def remove_task(self, task_id: str) -> None:
        """Remove the task matching task_id from this pet's task list."""
        self.tasks = [t for t in self.tasks if t.id != task_id]

    def get_tasks(self) -> List[Task]:
        """Return this pet's list of tasks."""
        return self.tasks


@dataclass
class Owner:
    name: str
    preferences: dict = field(default_factory=dict)
    pets: List[Pet] = field(default_factory=list)

    def add_pet(self, pet: Pet) -> None:
        """Add a pet to this owner's list of pets."""
        self.pets.append(pet)

    def get_pets(self) -> List[Pet]:
        """Return this owner's list of pets."""
        return self.pets

    def get_all_tasks(self) -> List[Task]:
        """Return every task across all of this owner's pets."""
        tasks = []
        for pet in self.pets:
            tasks.extend(pet.get_tasks())
        return tasks

    def filter_tasks(
        self, completion_status: Optional[bool] = None, pet_name: Optional[str] = None
    ) -> List[Task]:
        """Return tasks across all pets matching the given completion status and/or pet name."""
        tasks = self.get_all_tasks()
        if completion_status is not None:
            tasks = [t for t in tasks if t.completion_status == completion_status]
        if pet_name is not None:
            tasks = [t for t in tasks if t.pet_name == pet_name]
        return tasks


class Scheduler:
    def __init__(self, available_minutes: int = 0, start_time: str = "08:00"):
        self.available_minutes = available_minutes
        self.start_time = start_time

    def sort_tasks(self, tasks: List[Task]) -> List[Task]:
        """Sort tasks by priority, then by duration as a tiebreaker."""
        return sorted(
            tasks,
            key=lambda t: (PRIORITY_ORDER.get(t.priority, len(PRIORITY_ORDER)), t.time),
        )

    def sort_by_time(self, tasks: List[Task]) -> List[Task]:
        """Sort fixed-time tasks chronologically by their fixed_time (HH:MM). Assumes every task passed in has a fixed_time set."""
        return sorted(tasks, key=lambda t: datetime.strptime(t.fixed_time, "%H:%M"))

    def filter_by_time(self, tasks: List[Task]) -> Tuple[List[Task], List[Task]]:
        """Split tasks into those that fit in available_minutes and those that don't."""
        selected = []
        skipped = []
        remaining = self.available_minutes

        for task in tasks:
            if task.time <= remaining:
                selected.append(task)
                remaining -= task.time
            else:
                skipped.append(task)

        return selected, skipped

    def generate_plan(self, tasks: List[Task]) -> dict:
        """Build a scheduled/skipped plan for the day. Fixed-time tasks are
        anchored chronologically first; flexible tasks fill the gaps around
        them by priority, so a flexible task can never land on a fixed one.
        A fixed task whose window conflicts with an earlier fixed task is
        skipped rather than silently pushed to a different start time."""
        sorted_tasks = self.sort_tasks(tasks)
        selected, skipped = self.filter_by_time(sorted_tasks)

        candidate_fixed = self.sort_by_time([t for t in selected if t.fixed_time])
        flexible_tasks = [t for t in selected if not t.fixed_time]

        fixed_tasks = []
        for task in candidate_fixed:
            if any(task.conflicts_with(accepted) for accepted in fixed_tasks):
                skipped.append(task)
            else:
                fixed_tasks.append(task)

        plan = []
        current_time = datetime.strptime(self.start_time, "%H:%M")
        next_flexible = 0

        def place_flexible_until(deadline):
            """Place flexible tasks in priority order starting at current_time,
            stopping before any task would run past deadline (None = no limit)."""
            nonlocal current_time, next_flexible
            while next_flexible < len(flexible_tasks):
                task = flexible_tasks[next_flexible]
                end_time = current_time + timedelta(minutes=task.time)
                if deadline is not None and end_time > deadline:
                    break
                plan.append(
                    {"task": task, "start": current_time.strftime("%H:%M"), "end": end_time.strftime("%H:%M")}
                )
                current_time = end_time
                next_flexible += 1

        for task in fixed_tasks:
            fixed_start = datetime.strptime(task.fixed_time, "%H:%M")
            place_flexible_until(fixed_start)

            start_time = max(current_time, fixed_start)
            end_time = start_time + timedelta(minutes=task.time)
            plan.append(
                {"task": task, "start": start_time.strftime("%H:%M"), "end": end_time.strftime("%H:%M")}
            )
            current_time = end_time

        place_flexible_until(None)

        return {"scheduled": plan, "skipped": skipped}

    def check_conflicts(self, tasks: List[Task]) -> str:
        """Lightweight conflict check over raw fixed_time tasks (no plan needed).
        Never raises: a malformed fixed_time value is reported as a warning
        instead of crashing the program. Returns '' if there's nothing to flag."""
        warnings = []
        fixed_tasks = [t for t in tasks if t.fixed_time]

        for i in range(len(fixed_tasks)):
            for j in range(i + 1, len(fixed_tasks)):
                a, b = fixed_tasks[i], fixed_tasks[j]
                try:
                    overlaps = a.conflicts_with(b)
                except ValueError:
                    warnings.append(
                        f"Warning: couldn't check '{a.description}' vs '{b.description}' "
                        f"— invalid fixed_time format."
                    )
                    continue

                if overlaps:
                    warnings.append(
                        f"Warning: '{a.description}' ({a.pet_name}, {a.fixed_time}) overlaps "
                        f"'{b.description}' ({b.pet_name}, {b.fixed_time})."
                    )

        return "\n".join(warnings)

    def explain_plan(self, plan: dict) -> str:
        """Render a plan dict into a human-readable schedule summary."""
        lines = []
        for entry in plan["scheduled"]:
            task = entry["task"]
            lines.append(
                f"{entry['start']}-{entry['end']}: {task.description} "
                f"(priority: {task.priority}, pet: {task.pet_name})"
            )

        if plan["skipped"]:
            lines.append("Skipped due to time constraints:")
            for task in plan["skipped"]:
                lines.append(
                    f"- {task.description} (priority: {task.priority}, {task.time} min)"
                )

        return "\n".join(lines)
