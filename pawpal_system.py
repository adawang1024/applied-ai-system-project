from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Task:
    title: str
    category: str
    duration_minutes: int
    priority: str
    recurrence: str = "one-time"
    fixed_time: Optional[str] = None
    completed: bool = False

    def mark_complete(self) -> None:
        pass

    def conflicts_with(self, other_task: "Task") -> bool:
        pass


@dataclass
class Pet:
    name: str
    species: str
    age: Optional[int] = None
    notes: str = ""
    tasks: List[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        pass

    def edit_task(self, task_id, updates) -> None:
        pass

    def remove_task(self, task_id) -> None:
        pass

    def get_tasks(self) -> List[Task]:
        pass


@dataclass
class Owner:
    name: str
    preferences: dict = field(default_factory=dict)
    pets: List[Pet] = field(default_factory=list)

    def add_pet(self, pet: Pet) -> None:
        pass

    def get_pets(self) -> List[Pet]:
        pass


class Scheduler:
    def __init__(self, available_minutes: int = 0, start_time: str = "08:00"):
        self.available_minutes = available_minutes
        self.start_time = start_time

    def generate_plan(self, tasks: List[Task], available_minutes: int, start_time: str):
        pass

    def sort_tasks(self, tasks: List[Task]) -> List[Task]:
        pass

    def filter_by_time(self, tasks: List[Task], available_minutes: int) -> List[Task]:
        pass

    def explain_plan(self, plan) -> str:
        pass
