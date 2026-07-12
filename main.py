import sys

from colorama import Fore, Style
from colorama import init as colorama_init
from tabulate import tabulate

from pawpal_system import Owner, Pet, Task, Scheduler

# Emoji output requires UTF-8; the default console encoding on some Windows
# locales (e.g. GBK) can't represent them and would raise UnicodeEncodeError.
sys.stdout.reconfigure(encoding="utf-8")
colorama_init(autoreset=True)

CATEGORY_EMOJI = {
    "walk": "🐾",
    "feeding": "🍽️",
    "health": "💊",
    "grooming": "🧼",
    "enrichment": "🧸",
}
DEFAULT_EMOJI = "📌"

PRIORITY_COLOR = {
    "high": Fore.RED,
    "medium": Fore.YELLOW,
    "low": Fore.GREEN,
}


def task_label(task: Task) -> str:
    """Task description prefixed with an emoji for its category."""
    return f"{CATEGORY_EMOJI.get(task.category, DEFAULT_EMOJI)} {task.description}"


def priority_label(priority: str) -> str:
    """Priority name color-coded red/yellow/green for high/medium/low."""
    color = PRIORITY_COLOR.get(priority, Fore.WHITE)
    return f"{color}{priority}{Style.RESET_ALL}"


def status_label(completion_status: bool) -> str:
    """Completion status as a color-coded emoji indicator."""
    if completion_status:
        return f"{Fore.GREEN}✅ done{Style.RESET_ALL}"
    return f"{Fore.YELLOW}🕓 pending{Style.RESET_ALL}"


def section(title: str) -> None:
    print(f"\n{Style.BRIGHT}{Fore.CYAN}{title}{Style.RESET_ALL}")


owner = Owner(name="Ada")

mochi = Pet(name="Mochi", species="dog")
whiskers = Pet(name="Whiskers", species="cat")

owner.add_pet(mochi)
owner.add_pet(whiskers)

mochi.add_task(
    Task(description="Morning walk", category="walk", time=30, priority="high")
)
# Fixed-time tasks below are added out of chronological order (14:00, then 08:00,
# then 18:30) to demonstrate Scheduler.sort_by_time().
mochi.add_task(
    Task(
        description="Vet appointment",
        category="health",
        time=45,
        priority="high",
        fixed_time="14:00",
    )
)
mochi.add_task(
    Task(
        description="Feeding",
        category="feeding",
        time=10,
        priority="high",
        fixed_time="08:00",
    )
)
mochi.add_task(
    Task(
        description="Evening walk",
        category="walk",
        time=20,
        priority="medium",
        fixed_time="18:30",
    )
)
whiskers.add_task(
    Task(description="Litter box cleaning", category="grooming", time=15, priority="medium")
)
whiskers.add_task(
    Task(
        description="Grooming appointment",
        category="grooming",
        time=30,
        priority="medium",
        fixed_time="10:00",
    )
)
whiskers.add_task(
    Task(description="Playtime", category="enrichment", time=20, priority="low")
)

# Mark a couple of tasks complete so filter_tasks() has something to distinguish.
mochi.get_tasks()[0].mark_complete()  # Morning walk
whiskers.get_tasks()[0].mark_complete()  # Litter box cleaning

tasks = owner.get_all_tasks()

scheduler = Scheduler(available_minutes=60, start_time="07:30")
plan = scheduler.generate_plan(tasks)

section("📅 Today's Schedule")
if plan["scheduled"]:
    print(
        tabulate(
            [
                [entry["start"], entry["end"], task_label(entry["task"]), priority_label(entry["task"].priority), entry["task"].pet_name]
                for entry in plan["scheduled"]
            ],
            headers=["Start", "End", "Task", "Priority", "Pet"],
            tablefmt="rounded_outline",
        )
    )
else:
    print("No tasks scheduled.")

if plan["skipped"]:
    section("⏭️  Skipped (didn't fit in available time)")
    print(
        tabulate(
            [
                [task_label(t), priority_label(t.priority), f"{t.time} min", t.pet_name]
                for t in plan["skipped"]
            ],
            headers=["Task", "Priority", "Duration", "Pet"],
            tablefmt="rounded_outline",
        )
    )

section("⏰ Fixed-Time Tasks, Sorted Chronologically")
fixed_time_tasks = [t for t in tasks if t.fixed_time is not None]
print(
    tabulate(
        [[t.fixed_time, task_label(t), t.pet_name] for t in scheduler.sort_by_time(fixed_time_tasks)],
        headers=["Time", "Task", "Pet"],
        tablefmt="rounded_outline",
    )
)

section("📋 Incomplete Tasks")
print(
    tabulate(
        [[task_label(t), t.pet_name] for t in owner.filter_tasks(completion_status=False)],
        headers=["Task", "Pet"],
        tablefmt="rounded_outline",
    )
)

section("🐕 Mochi's Tasks")
print(
    tabulate(
        [[task_label(t), status_label(t.completion_status)] for t in owner.filter_tasks(pet_name="Mochi")],
        headers=["Task", "Status"],
        tablefmt="rounded_outline",
    )
)
